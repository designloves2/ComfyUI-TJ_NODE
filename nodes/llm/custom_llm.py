# nodes/llm/custom_llm.py
# Custom LLM (TJ): one node for any OpenAI-compatible Chat Completions server (LM Studio, Ollama,
# llama.cpp, a gateway / proxy such as http://localhost:3000/v1), with optional images and
# user-managed system-prompt presets.
#
# The API key lives in this process's memory only (keyed by the normalised base URL): it is never
# a node input, never written to disk and never sent back to the page. The page sends it once
# through /tj_node/custom_llm/connect.

import asyncio
import base64
import inspect
import ipaddress
import json
import os
import queue
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from contextlib import contextmanager
from io import BytesIO

import numpy as np
import torch
from aiohttp import web
from PIL import Image

import comfy.model_management
import comfy.model_prefetch
import comfy.utils
from server import PromptServer

from ...core import local_guard, local_llm_idle
from ._llm_utils import (
    AESTHETIC_DESCRIPTORS, AESTHETIC_OPTIONS, LANGUAGE_INSTRUCTION, MODEL_FORMAT_INSTRUCTIONS, MODEL_FORMAT_OPTIONS,
    OUTPUT_ONLY_INSTRUCTION, CLIP_LOADER_TYPE_OPTIONS, DEFAULT_GGUF_MODEL, DEFAULT_MMPROJ_MODEL, DEFAULT_TEXT_ENCODER_MODEL, MMPROJ_NONE,
    TJ_LLM_CATEGORY, _HANDLER_CLASSES, _free_chat_handler, _free_comfy_vram, _free_llm, _generate_with_textgenerate,
    _is_bad_choice, _load_clip_from_text_encoder, _resolve_text_encoder_path, _strip_thinking_process_block,
    _strip_thinking_tags, _text_encoder_ggufs, _text_encoder_mmproj_options, _text_encoder_model_options,
    tensor_to_data_uri, MODEL_FORMAT_COMPLETE, MODEL_FORMAT_JSON_FIELD, extract_json_field,
)
from .llm_chat import chat_of
from .image_to_prompt import VISION_TASK_INSTRUCTIONS, VISION_TASK_OPTIONS, TJ_ImageToPrompt

_KEYS = {}  # normalised api base -> key (cache; persisted in customLLM/.env)
_PACK_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV_FILE = os.path.join(_PACK_ROOT, "customLLM", ".env")  # customLLM/ is git-ignored
PRESET_FILE = os.path.join(_PACK_ROOT, "customLLM", "system_prompts.json")
_preset_lock = threading.Lock()
NO_PRESET = "(custom)"
NO_CHOICE = "(none)"
PROGRESS_EVENT = "tj_llm_progress"

_SEED_PRESETS = [
    {"name": "Prompt enhancer", "text": "You rewrite the user's idea into one vivid, concrete, visual prompt for an image or video model. "
                                        "Keep every detail the user gave, add camera, lighting and mood, and answer with the prompt only."},
    {"name": "Translator (EN)", "text": "Translate the user's text into natural English. Answer with the translation only."},
    {"name": "Summarizer", "text": "Summarize the user's text in three short sentences. Answer with the summary only."},
]


# ── endpoint helpers (same behaviour as STUDIO_ONE's "Connect Custom") ───────────────────────

def _base(base_url):
    """Normalised API base URL, or raise. Public hosts must use HTTPS; plain HTTP is only for
    loopback and private-network addresses so a key never crosses the open internet unencrypted."""
    url = (base_url or "").strip().rstrip("/")
    for tail in ("/chat/completions", "/chat"):
        if url.endswith(tail):
            url = url[:-len(tail)]
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("API base URL must start with http:// or https:// (e.g. http://localhost:3000/v1)")
    if parts.scheme == "http":
        try:
            addrs = {ipaddress.ip_address(ai[4][0].split("%")[0])
                     for ai in socket.getaddrinfo(parts.hostname, parts.port or 80, proto=socket.IPPROTO_TCP)}
        except (OSError, ValueError) as exc:
            raise ValueError(f"cannot resolve {parts.hostname}: {exc}")
        if not addrs or not all(a.is_loopback or a.is_private or a.is_link_local for a in addrs):
            raise ValueError("Public endpoints require HTTPS; loopback and private LAN addresses may use HTTP.")
    return url


def _is_openrouter(base):
    """The host itself: a look-alike such as openrouter.ai.example.com must never get the OpenRouter key."""
    return urllib.parse.urlsplit(base).hostname == "openrouter.ai"


def _key_name(base):
    """Variable name in customLLM/.env: OPENROUTER_API_KEY for OpenRouter, LLM_KEY::<url> otherwise."""
    return "OPENROUTER_API_KEY" if _is_openrouter(base) else f"LLM_KEY::{base}"


def _read_env_file():
    values = {}
    try:
        with open(ENV_FILE, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    name, _, value = line.partition("=")
                    values[name.strip()] = value.strip()
    except OSError:
        pass
    return values


def _save_key(base, key):
    """Persist the key in customLLM/.env (git-ignored), creating the file on first use and
    replacing the old value when a different key is entered for the same endpoint."""
    try:
        values = _read_env_file()
        values[_key_name(base)] = key
        os.makedirs(os.path.dirname(ENV_FILE), exist_ok=True)
        with open(ENV_FILE, "w", encoding="utf-8") as fh:
            fh.write("# API keys saved by LLM (TJ). Git-ignored; do not share this file.\n")
            for name, value in values.items():
                fh.write(f"{name}={value}\n")
    except OSError as exc:
        print(f"[TJ_LLM] could not save key to {ENV_FILE}: {exc}")


def _key_for(base):
    key = _KEYS.get(base, "")
    if not key:
        key = _read_env_file().get(_key_name(base), "").strip()
        if not key and _is_openrouter(base):
            key = (os.environ.get("OPENROUTER_API_KEY") or os.environ.get("LLM_KEY") or "").strip()
        if key:
            _KEYS[base] = key
        else:
            key = local_llm_idle.basalt_key(base)       # read each time: the file or the address may change
    return key


def _open(base, path, payload=None, timeout=60):
    """The server's response to read from; every refusal is a RuntimeError with the server's own words."""
    key = _key_for(base)
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(base + path, headers=headers, method="GET" if payload is None else "POST",
                                 data=None if payload is None else json.dumps(payload).encode("utf-8"))
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            err = json.loads(exc.read().decode("utf-8")).get("error", "")
            detail = err.get("message", "") if isinstance(err, dict) else str(err)
            # Open Router puts the real reason of "Provider returned error" in error.metadata
            meta = err.get("metadata") if isinstance(err, dict) else None
            if isinstance(meta, dict):
                extra = [f"provider: {meta['provider_name']}"] if meta.get("provider_name") else []
                if meta.get("raw"):
                    extra.append(f"reason: {str(meta['raw'])[:500]}")
                if extra:
                    detail = f"{detail} ({'; '.join(extra)})"
        except (ValueError, AttributeError):
            pass
        hint = " - no key stored for this URL; type it in the key box and press Connect & test once (it is then saved in customLLM/.env)" if exc.code == 401 and not key else ""
        raise RuntimeError(f"HTTP {exc.code}: {detail or exc.reason}{hint}")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"cannot reach {base}: {exc.reason}")


def _request(base, path, payload=None, timeout=60):
    with _open(base, path, payload, timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _stream_chat(base, payload, progress, timeout=600):
    """_request(base, "/chat/completions") with the answer arriving piece by piece (to progress); Interrupt ends it at any time.
    Returns the same kind of reply."""
    lines, state = queue.Queue(), {"stop": False}

    def read():
        try:
            asked = {**payload, "stream": True}
            try:
                resp = _open(base, "/chat/completions", {**asked, "stream_options": {"include_usage": True}}, timeout)
            except RuntimeError as exc:
                if state["stop"] or not str(exc).startswith(("HTTP 400", "HTTP 422")):
                    raise
                resp = _open(base, "/chat/completions", asked, timeout)     # a server that does not know stream_options
            with resp:
                state["resp"] = resp
                for line in resp:
                    if state["stop"]:
                        return
                    lines.put(line)
        except Exception as exc:
            state["error"] = exc
        finally:
            lines.put(None)

    text, plain, usage, finish, thinking = [], [], {}, "stop", False
    threading.Thread(target=read, name="tj-llm-stream", daemon=True).start()
    try:
        while True:
            comfy.model_management.throw_exception_if_processing_interrupted()
            try:
                line = lines.get(timeout=0.2)
            except queue.Empty:
                continue
            if line is None:
                break
            line = line.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                if line and not line.startswith((":", "event:", "id:", "retry:")):
                    plain.append(line)                  # a server that answers in one piece all the same
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            if chunk.get("error"):
                return chunk
            usage = chunk.get("usage") or usage
            choice = (chunk.get("choices") or [{}])[0]
            finish = choice.get("finish_reason") or finish
            delta = choice.get("delta") or {}
            thought = delta.get("reasoning_content") or delta.get("reasoning")
            if isinstance(thought, str) and thought:
                progress.add(thought if thinking else "<think>" + thought)
                thinking = True
            piece = delta.get("content")
            if piece:
                progress.add("</think>" + piece if thinking else piece)
                thinking = False
                text.append(piece)
    finally:
        state["stop"] = True
        try:                                            # wakes the reader, and tells the server to stop writing
            state["resp"].fp.raw._sock.shutdown(socket.SHUT_RDWR)
        except (KeyError, AttributeError, OSError):
            pass
    if "error" in state:
        raise state["error"]
    if plain and not text:
        return json.loads("".join(plain))
    return {"choices": [{"message": {"content": "".join(text)}, "finish_reason": finish}], "usage": usage}


MAX_IMAGE_SLOTS = 16   # images + image_2 .. image_16 (web/custom_llm_tj.js shows them one by one)


def _fitted_size(height, width, max_px):
    """(height, width) with the long side at most max_px (downscale only; 0 = original)."""
    if max_px <= 0 or max(height, width) <= max_px:
        return height, width
    scale = max_px / max(height, width)
    return max(1, round(height * scale)), max(1, round(width * scale))


def _fit_frame(frame, max_px):
    """One [H, W, C] image resized to the long side limit, for the local backends."""
    height, width = _fitted_size(int(frame.shape[0]), int(frame.shape[1]), max_px)
    if (height, width) == (int(frame.shape[0]), int(frame.shape[1])):
        return frame
    return comfy.utils.common_upscale(frame[None].movedim(-1, 1), width, height, "lanczos", "disabled").movedim(1, -1)[0]


def _padded_batch(frames):
    """TextGenerate takes one batch: images of different sizes are centred on black, never cropped."""
    height = max(int(f.shape[0]) for f in frames)
    width = max(int(f.shape[1]) for f in frames)
    batch = torch.zeros((len(frames), height, width, 3), dtype=frames[0].dtype)
    for i, frame in enumerate(frames):
        top, left = (height - int(frame.shape[0])) // 2, (width - int(frame.shape[1])) // 2
        batch[i, top:top + frame.shape[0], left:left + frame.shape[1]] = frame[..., :3].cpu()
    return batch


def _image_part(frame, max_px):
    im = Image.fromarray((frame.cpu().numpy()[..., :3].clip(0.0, 1.0) * 255.0 + 0.5).astype(np.uint8))
    if max_px > 0 and max(im.size) > max_px:
        scale = max_px / max(im.size)
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    buf = BytesIO()
    im.save(buf, format="JPEG", quality=90)
    url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return {"type": "image_url", "image_url": {"url": url}}


def _reference_media_content(system, prompt, images, make_part):
    """User-message content for images. Plain (images, then the prompt) unless the system prompt
    asks for 'Reference Media' parts (e.g. model_format 'H3 Image R2I'): then every image is
    preceded by 'Reference Media: <Picture N>, aspect_ratio W:H' and the last text part carries the
    instruction as 'User Editing Instruction (JSON string)' plus 'User Aspect Ratio Selection: adaptive'.
    The ratio is that of each image as it reaches this node. images: a list of [H, W, C] frames."""
    count = len(images)
    if "Reference Media" not in (system or ""):
        return [make_part(i) for i in range(count)] + [{"type": "text", "text": prompt}]
    import math
    parts = []
    for i in range(count):
        height, width = int(images[i].shape[0]), int(images[i].shape[1])
        g = math.gcd(width, height) or 1
        parts.append({"type": "text", "text": f"Reference Media: <Picture {i + 1}>, aspect_ratio {width // g}:{height // g}"})
        parts.append(make_part(i))
    parts.append({"type": "text", "text": "User Editing Instruction (JSON string): " + json.dumps(prompt, ensure_ascii=False)
                  + "\nUser Aspect Ratio Selection: adaptive"})
    return parts


# ── system-prompt presets (a JSON file in this pack's customLLM folder) ──────────────────────

def load_presets():
    with _preset_lock:
        try:
            with open(PRESET_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            presets = [{"id": uuid.uuid4().hex[:8], **p} for p in _SEED_PRESETS]
            _write_presets(presets)
            return presets


def _write_presets(presets):
    os.makedirs(os.path.dirname(PRESET_FILE), exist_ok=True)
    tmp = PRESET_FILE + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(presets, f, ensure_ascii=False, indent=2)
    os.replace(tmp, PRESET_FILE)


def save_preset(name, text, preset_id=None):
    name = (name or "").strip()
    if not name or name == NO_PRESET:
        raise ValueError("preset name is empty")
    presets = load_presets()
    same = next((p for p in presets if p["name"].lower() == name.lower()), None)
    target = next((p for p in presets if p["id"] == preset_id), None) if preset_id else same
    if same and target is not same:
        raise ValueError(f"a preset named '{name}' already exists")
    with _preset_lock:
        if target is None:
            target = {"id": uuid.uuid4().hex[:8]}
            presets.append(target)
        target.update(name=name, text=text)
        _write_presets(presets)
    return presets


def delete_preset(preset_id):
    presets = [p for p in load_presets() if p["id"] != preset_id]
    with _preset_lock:
        _write_presets(presets)
    return presets


def _preset_text(name):
    return next((p["text"] for p in load_presets() if p["name"] == name), "")


class _Progress:
    """Sends tj_llm_progress websocket events (about every 0.7 s) and a console line every 10 s while a call runs."""

    def __init__(self, backend, model, call_id=""):
        self.backend, self.model = backend, model
        self.call_id = call_id or f"llm-{int(time.time() * 1000)}"
        self.started = self.last_sent = self.last_log = time.time()
        self.text, self.pending, self.out_tokens, self.in_tokens = "", "", 0, None

    def _phase(self):
        low = self.text.lower()
        return "thinking" if "<think" in low and "</think" not in low else "answer"

    def _send(self, phase, delta="", finish=None):
        elapsed = time.time() - self.started
        event = {"call_id": self.call_id, "backend": self.backend, "model": self.model, "phase": phase,
                 "input_tokens": self.in_tokens, "output_tokens": self.out_tokens, "chars": len(self.text),
                 "tok_per_sec": round(self.out_tokens / elapsed, 1) if elapsed > 0 and self.out_tokens else 0,
                 "elapsed_ms": int(elapsed * 1000), "delta": delta}
        if finish:
            event["finish_reason"] = finish
        PromptServer.instance.send_sync(PROGRESS_EVENT, event)
        self.last_sent = time.time()

    def start(self):
        self._send("prompt")

    def add(self, piece):
        self.text += piece
        self.out_tokens += 1
        self.pending += piece
        now = time.time()
        if now - self.last_sent >= 0.7:
            self._send(self._phase(), self.pending)
            self.pending = ""
        if now - self.last_log >= 10:
            self.last_log = now
            print(f"[TJ_LLM] … {now - self.started:.1f}s out={self.out_tokens}tok {self.out_tokens / (now - self.started):.1f}tok/s")

    def finish(self, text, finish_reason, usage):
        """usage: the backend's token counts (any may be missing); returns the normalised usage dict."""
        elapsed = time.time() - self.started
        self.in_tokens = usage.get("prompt_tokens", self.in_tokens)
        self.out_tokens = usage.get("completion_tokens", self.out_tokens)
        thinking = max(text.lower().rfind("</think>"), text.lower().rfind("</thinking>"))
        thinking_chars = text.index(">", thinking) + 1 if thinking >= 0 else 0
        speed = round(self.out_tokens / elapsed, 1) if elapsed > 0 and self.out_tokens else 0
        result = {"prompt_tokens": self.in_tokens, "completion_tokens": self.out_tokens,
                  "total_tokens": (self.in_tokens or 0) + self.out_tokens, "input_tokens": self.in_tokens,
                  "output_tokens": self.out_tokens, "tok_per_sec": speed, "elapsed_ms": int(elapsed * 1000),
                  "finish_reason": finish_reason, "thinking_chars": thinking_chars, "answer_chars": len(text) - thinking_chars}
        self.text = text
        self._send("done", self.pending, finish_reason)
        print(f"[TJ_LLM] backend={self.backend} model={self.model} in={self.in_tokens}tok out={self.out_tokens}tok "
              f"time={elapsed:.1f}s speed={speed}tok/s finish={finish_reason}")
        return result

    def fail(self, exc):
        self.text = str(exc)
        self._send("error", finish="error")


def compose_system(system, model_format=NO_CHOICE, aesthetic="", vision_task=NO_CHOICE, has_images=False):
    """The written system prompt plus the optional building blocks from nodes/llm/data (vision task, aesthetic, model format)."""
    parts = [system.strip()]
    if has_images and vision_task != NO_CHOICE:
        parts.append(VISION_TASK_INSTRUCTIONS.get(vision_task, "").strip())
    parts.append(AESTHETIC_DESCRIPTORS.get(aesthetic, ""))
    if model_format != NO_CHOICE and model_format in MODEL_FORMAT_INSTRUCTIONS:
        parts.append(MODEL_FORMAT_INSTRUCTIONS[model_format])
        if model_format not in MODEL_FORMAT_COMPLETE:  # full official prompts carry their own output rules
            parts += [LANGUAGE_INSTRUCTION, OUTPUT_ONLY_INSTRUCTION]
    return " ".join(p for p in parts if p)


# ── the node ─────────────────────────────────────────────────────────────────────────────────

BACKENDS = ["GGUF / llama.cpp", "ComfyUI TextGenerate", "Open Router", "Connect Custom"]
OPENROUTER_BASE = "https://openrouter.ai/api/v1"


EFFORT_DEFAULT = "(model default)"
EFFORTS = ["none", "minimal", "low", "medium", "high", "xhigh", "max"]      # every name in use; a model knows some of them
COMMON_EFFORTS = ["none", "low", "medium", "high"]                         # offered when a server does not say what its model knows
REASONING_EFFORT_INPUT = ([EFFORT_DEFAULT] + EFFORTS, {"default": EFFORT_DEFAULT,
    "tooltip": "Open Router / Connect Custom: how much the model thinks before it answers; none = no thinking. The list shows the levels "
               "the chosen model offers when the server tells them (Basalt, Open Router). More thinking also uses more of max_tokens."})
_MODEL_LISTS = {}      # Open Router's list of models, asked once per run of ComfyUI


def _model_entries(base, timeout=15, fresh=True):
    if not fresh and base in _MODEL_LISTS:
        return _MODEL_LISTS[base]
    listing = _request(base, "/models", None, timeout=timeout)
    entries = [m for m in (listing.get("data") or listing.get("models") or []) if isinstance(m, dict) and m.get("id")]
    if _is_openrouter(base):
        _MODEL_LISTS[base] = entries
    return entries


def _effort_levels(base, entries, model):
    """{"levels": [...], "default": "high" or "", "known": bool} of one model, from "reasoning" in the server's list of models."""
    entry = next((m for m in entries if m.get("id") == model), None)
    reasoning = (entry or {}).get("reasoning")
    if not isinstance(reasoning, dict):
        thinks = not (entry and _is_openrouter(base))           # Open Router says so for every model that thinks
        return {"levels": COMMON_EFFORTS if thinks else [], "default": "", "known": not thinks}
    listed = reasoning.get("supported_efforts")
    if isinstance(listed, list):
        return {"levels": [e for e in EFFORTS if e in listed], "default": str(reasoning.get("default_effort") or ""), "known": True}
    return {"levels": [e for e in COMMON_EFFORTS if e != "none" or not reasoning.get("mandatory")], "default": "", "known": False}


def _effort_requests(backend, effort):
    """What to add to the request, in the order to try."""
    if effort not in EFFORTS:
        return [{}]
    if backend == "Open Router":
        return [{"reasoning": {"enabled": False} if effort == "none" else {"effort": effort}}]
    if effort != "none":
        return [{"reasoning_effort": effort}]
    # "off" has two names (Ollama / OpenAI, llama.cpp / vLLM); a server that refuses one it does not know is asked without it
    return [{"reasoning_effort": "none", "chat_template_kwargs": {"enable_thinking": False}}, {"reasoning_effort": "none"}, {}]


def _http_chat(backend, api_base, model, system, prompt, images, context, max_tokens, temperature, max_image_px, effort=EFFORT_DEFAULT,
               thinking_room=False, history=(), stream_to=None):
    """Open Router / Connect Custom: OpenAI-style Chat Completions. Returns (text, usage, finish_reason).
    history: earlier messages of the conversation; stream_to: a _Progress that gets the answer while it is written.
    thinking_room: a chosen thinking level gets tokens of its own, for callers whose small max_tokens the user cannot raise."""
    base = _base(OPENROUTER_BASE if backend == "Open Router" else api_base)
    if not model.strip():
        raise ValueError("No model id set - press Connect & test and pick one.")
    content = prompt
    if images:
        content = _reference_media_content(system, prompt, images, lambda i: _image_part(images[i], max_image_px))
    messages = ([{"role": "system", "content": system}] if system else []) + list(history) + [{"role": "user", "content": content}]
    def within(tokens):
        return max(256, min(tokens, int(context) // 2)) if int(context) > 0 else tokens

    limit = within(int(max_tokens))
    payload = {"model": model.strip(), "messages": messages, "temperature": float(temperature), "max_tokens": limit}
    tries = _effort_requests(backend, effort)
    if thinking_room and effort in EFFORTS and effort != "none":
        room = within(int(max_tokens) + (6000 if effort in ("minimal", "low") else 16000))
        tries = [{**tries[0], "max_tokens": room}] + tries      # a server that refuses so many is asked with the usual limit
    with local_llm_idle.using(base):
        for i, extra in enumerate(tries):
            try:
                asked = {**payload, **extra}
                reply = _stream_chat(base, asked, stream_to) if stream_to else _request(base, "/chat/completions", asked, timeout=600)
                break
            except RuntimeError as exc:
                if i + 1 == len(tries) or not str(exc).startswith(("HTTP 400", "HTTP 422")):
                    raise
                if effort == "none" and not tries[i + 1]:
                    print(f"[TJ_LLM] {base} does not know how to turn thinking off ({exc}); asking without it")
    if isinstance(reply, dict) and reply.get("error"):
        err = reply["error"]
        raise RuntimeError(err.get("message") if isinstance(err, dict) else str(err))
    message = ((reply.get("choices") or [{}])[0]).get("message") or {}
    text = message.get("content")
    if isinstance(text, list):
        text = "".join(p.get("text", "") for p in text if isinstance(p, dict))
    finish = ((reply.get("choices") or [{}])[0]).get("finish_reason") or "stop"
    if not (text or "").strip() and finish == "length":
        raise RuntimeError(f"The model used all {extra.get('max_tokens', limit)} tokens before it began to answer, most likely for thinking. "
                           "Raise max_tokens or choose a lower reasoning_effort.")
    return (text or "").strip(), reply.get("usage") or {}, finish


def model_inputs(n_ctx=4096):
    """The model section shared by LLM (TJ) and Scene Maker (TJ); LLMSession consumes these values."""
    handler_options = ["Auto-detect"] + list(_HANDLER_CLASSES.keys()) if _HANDLER_CLASSES else ["NO_VISION_HANDLERS_AVAILABLE"]
    return {
        # GGUF / llama.cpp
        "gguf_model": (_text_encoder_ggufs(exclude_mmproj=True), {"default": DEFAULT_GGUF_MODEL}),
        "mmproj_file": (_text_encoder_mmproj_options(), {"default": DEFAULT_MMPROJ_MODEL}),
        "chat_handler": (handler_options, {"default": "Qwen2.5-VL" if "Qwen2.5-VL" in handler_options else handler_options[0],
                                           "tooltip": "Vision handler for the mmproj file. Qwen2.5-VL also works with Gemma 4 and Qwen3.5; Auto-detect falls back to LLaVA 1.5 for other names, which garbles their output."}),
        "n_gpu_layers": ("INT", {"default": -1, "min": -1, "max": 999}),
        "n_ctx": ("INT", {"default": n_ctx, "min": 512, "max": 131072, "step": 512,
                          "tooltip": "Minimum context size. Raised automatically when the prompt, images and answer need more (uses more VRAM)."}),
        # ComfyUI TextGenerate
        "text_encoder_name": (_text_encoder_model_options(), {"default": DEFAULT_TEXT_ENCODER_MODEL}),
        "clip_loader_type": (CLIP_LOADER_TYPE_OPTIONS, {"default": "Auto"}),
        # Open Router / Connect Custom
        "api_base": ("STRING", {"default": "http://localhost:3000/v1",
                                "tooltip": "Connect Custom: OpenAI-compatible base URL. Public hosts need https://; http:// only for localhost / LAN."}),
        "model": ("STRING", {"default": "gemini-3.7-flash",
                             "tooltip": "Open Router / Connect Custom model id (Open Router example: google/gemini-2.5-flash). Press 'Connect & test' to list the server's models."}),
        "context": ("INT", {"default": 0, "min": 0, "max": 2_000_000,
                            "tooltip": "Known context window; max_tokens is capped to half of it. 0 = unknown."}),
        "max_image_px": ("INT", {"default": 1024, "min": 0, "max": 8192,
                                 "tooltip": "Longest image edge the model receives, every backend (downscale only). 0 = original size."}),
    }


def _needed_n_ctx(system, prompt, images, max_tokens, max_image_px=0):
    """Rough context size a GGUF call needs, rounded up to 4096. Estimated before loading, so errs high:
    ~3.5 ASCII chars or 1 other char per token, 1 image token per 28x28 px (Qwen-VL), plus room for the answer."""
    text = f"{system or ''}{prompt or ''}"
    ascii_chars = sum(c < "" for c in text)
    tokens = ascii_chars / 3.5 + (len(text) - ascii_chars) + 512
    for frame in (images if images is not None else []):
        height, width = _fitted_size(int(frame.shape[0]), int(frame.shape[1]), max_image_px)
        tokens += min(max(height * width // 784, 1024), 16384)
    tokens += min(int(max_tokens), 8192)
    return min(int(-(-tokens // 4096) * 4096), 131072)


def _is_context_error(error):
    text = str(error)
    return "n_ctx" in text or "context window" in text


def _generation_prompt(llm, enable_thinking=None):
    """What the model's own chat template writes to open the answer ("" when the GGUF has no usable template)."""
    from llama_cpp.llama_chat_format import Jinja2ChatFormatter
    template = (llm.metadata or {}).get("tokenizer.chat_template")
    if not template:
        return ""
    kwargs = {} if enable_thinking is None else {"enable_thinking": enable_thinking}
    messages = [{"role": "user", "content": "x"}]
    try:
        with_opening, without = (Jinja2ChatFormatter(template=template, eos_token="", bos_token="", add_generation_prompt=flag)(messages=messages, **kwargs).prompt
                                 for flag in (True, False))
    except Exception as error:
        print(f"[TJ_LLM] could not read the model's chat template: {error}")
        return ""
    return with_opening[len(without):] if with_opening.startswith(without) else ""


def _turn_thinking_off(llm, handler):
    """Uses the enable_thinking switch of the model's own chat template."""
    opening = _generation_prompt(llm, False)
    if not opening or opening == _generation_prompt(llm, True):
        print("[TJ_LLM] disable_thinking: this model's chat template has no thinking switch, ignored")
        return
    if handler is not None:
        # vision handlers bring their own template without the switch: add the closed thinking block after its assistant header
        block = opening.split("\n", 1)[1] if "\n" in opening else ""
        if block:
            handler.CHAT_FORMAT = handler.CHAT_FORMAT + "{{ " + json.dumps(block) + " }}"
            if hasattr(handler, "_change_chat_template"):   # llama-cpp-python 0.4+ compiles the template beforehand
                handler._change_chat_template(handler.CHAT_FORMAT)
        return
    from llama_cpp.llama_chat_format import Jinja2ChatFormatter, chat_formatter_to_chat_completion_handler
    eos, bos = llm.token_eos(), llm.token_bos()
    formatter = Jinja2ChatFormatter(template=llm.metadata["tokenizer.chat_template"],
                                    eos_token=llm._model.token_get_text(eos) if eos != -1 else "",
                                    bos_token=llm._model.token_get_text(bos) if bos != -1 else "",
                                    stop_token_ids=[eos] if eos != -1 else None)
    llm.chat_handler = chat_formatter_to_chat_completion_handler(lambda **kw: formatter(**kw, enable_thinking=False))


def _mark_thinking_end(llm, text):
    """Some GGUFs (Qwen4) store </think> as a control token, which llama.cpp does not print: the thinking
    then runs straight into the answer. Puts the tag back so strip_thinking can find it."""
    end = llm.tokenize(b"</think>", add_bos=False, special=True)
    if "</think>" in text or len(end) != 1 or llm.detokenize(end):
        return text
    ids = [int(i) for i in llm.input_ids[:llm.n_tokens]]
    if end[0] not in ids:
        return text
    last = len(ids) - 1 - ids[::-1].index(end[0])
    answer = llm.detokenize(ids[last + 1:]).decode("utf-8", errors="ignore").strip()
    start = text.rfind(answer[:80]) if answer else -1   # the last token may be missing from the context
    return text if start < 0 else text[:start] + "</think>\n" + text[start:]


class LLMSession:
    """One backend configured from the model_inputs() values. A GGUF model stays loaded across
    generate() calls (Scene Maker asks several times) until close()."""

    def __init__(self, backend, clip=None, gguf_model="", mmproj_file=MMPROJ_NONE, chat_handler="Auto-detect", n_gpu_layers=-1,
                 n_ctx=4096, text_encoder_name="", clip_loader_type="Auto", api_base="", model="", context=0, max_image_px=1024,
                 temperature=0.7, strip_thinking=True, mtp=True, disable_thinking=False, reasoning_budget=-1,
                 repeat_penalty=1.0, present_penalty=0.0, top_p=0.95, top_k=40, reasoning_effort=EFFORT_DEFAULT):
        if backend not in BACKENDS:
            raise ValueError(f"unknown backend: {backend}")
        self.backend, self.clip = backend, clip
        self.gguf_model, self.mmproj_file, self.chat_handler = gguf_model, mmproj_file, chat_handler
        self.n_gpu_layers, self.n_ctx = n_gpu_layers, n_ctx
        self.text_encoder_name, self.clip_loader_type = text_encoder_name, clip_loader_type
        self.api_base, self.model, self.context, self.max_image_px = api_base, model, context, max_image_px
        self.temperature, self.strip_thinking, self.mtp = temperature, strip_thinking, mtp
        self.disable_thinking, self.reasoning_budget = disable_thinking, int(reasoning_budget)   # GGUF only, like the sampling values
        self.reasoning_effort = reasoning_effort         # Open Router / Connect Custom only
        self.sampling = {"repeat_penalty": float(repeat_penalty), "present_penalty": float(present_penalty),
                         "top_p": float(top_p), "top_k": int(top_k)}
        self.label = {"GGUF / llama.cpp": gguf_model, "ComfyUI TextGenerate": text_encoder_name}.get(backend, model.strip())
        self._llm = self._handler = None
        self._vision = False
        self.unload_after_call = False  # callers that ask several times in one node run (Scene Maker)
        self.thinking_room = False      # callers with small fixed token limits (Scene Maker)
        self.stream = False             # Open Router / Connect Custom: show the answer while it is written (LLM Chat); GGUF always does

    def _load_gguf(self, vision, seed):
        from llama_cpp import Llama
        if _is_bad_choice(self.gguf_model):
            raise FileNotFoundError("No .gguf model found in models/text_encoders. This backend needs a local model: put one there, or switch the backend to Open Router / Connect Custom (no local model needed).")
        model_path = _resolve_text_encoder_path(self.gguf_model)
        if not model_path or not os.path.isfile(model_path):
            raise FileNotFoundError(f"Selected GGUF not found: {model_path}")
        kwargs = {}
        if vision:
            if self.mmproj_file == MMPROJ_NONE or not _HANDLER_CLASSES:
                raise RuntimeError("Images with a GGUF model need an mmproj file and a vision chat handler.")
            mmproj_path = _resolve_text_encoder_path(self.mmproj_file)
            if not mmproj_path or not os.path.isfile(mmproj_path):
                raise FileNotFoundError(f"mmproj not found: {mmproj_path}")
            handler_cls, _ = TJ_ImageToPrompt._resolve_handler(None, self.chat_handler, self.gguf_model)
            self._handler = handler_cls(clip_model_path=mmproj_path, verbose=False)
            kwargs = {"chat_handler": self._handler, "logits_all": True, "n_batch": min(int(self.n_ctx), 2048), "n_ubatch": min(int(self.n_ctx), 2048)}  # image tokens use non-causal attention and must fit in one ubatch; the compute buffer grows with it (~1 GB per 1000)
        _free_comfy_vram()
        self._llm = Llama(model_path=model_path, n_gpu_layers=int(self.n_gpu_layers), verbose=False, n_ctx=int(self.n_ctx), seed=int(seed), **kwargs)
        self._vision = vision
        if self.disable_thinking:
            _turn_thinking_off(self._llm, self._handler)

    def _sampling_args(self):
        """Sampling values for create_chat_completion, under the names the installed llama-cpp-python knows."""
        known = inspect.signature(self._llm.create_chat_completion).parameters
        args = dict(self.sampling)
        if "present_penalty" not in known:
            args["presence_penalty"] = args.pop("present_penalty")
        if self.reasoning_budget >= 0 and not self.disable_thinking:
            if "reasoning_budget" not in known:
                print("[TJ_LLM] reasoning_budget needs a newer llama-cpp-python, ignored")
                return args
            gemma = "<|channel>" in (self._llm.metadata or {}).get("tokenizer.chat_template", "")
            start, end = ("<|channel>thought", "<channel|>") if gemma else ("<think>", "</think>")
            opened = self._handler is None and _generation_prompt(self._llm).rstrip().endswith(start)
            args.update(reasoning_budget=self.reasoning_budget, reasoning_start=start, reasoning_end=end, reasoning_start_in_prompt=opened)
        return args

    def _gguf(self, system, prompt, images, max_tokens, seed, progress, history=()):
        """n_ctx is the minimum: it grows when the input needs more, and once more if llama.cpp still says it is full."""
        needed = _needed_n_ctx(system, "".join(m["content"] for m in history) + prompt, images, max_tokens, self.max_image_px)
        if needed > int(self.n_ctx):
            print(f"[TJ_LLM] n_ctx {self.n_ctx} -> {needed} (auto, to fit the input and the answer)")
            self.close()
            self.n_ctx = needed
        try:
            return self._gguf_once(system, prompt, images, max_tokens, seed, progress, history)
        except (RuntimeError, ValueError) as error:
            if not _is_context_error(error) or progress.out_tokens or int(self.n_ctx) >= 131072:
                raise
            bigger = min(int(self.n_ctx) * 2, 131072)
            print(f"[TJ_LLM] context full, retrying with n_ctx {self.n_ctx} -> {bigger}")
            self.close()
            self.n_ctx = bigger
            return self._gguf_once(system, prompt, images, max_tokens, seed, progress, history)

    def _gguf_once(self, system, prompt, images, max_tokens, seed, progress, history=()):
        vision = bool(images)
        if self._llm is not None and vision and not self._vision:
            self.close()
        if self._llm is None:
            self._load_gguf(vision, seed)
        content = prompt
        if vision:
            content = _reference_media_content(system, prompt, images,
                                               lambda i: {"type": "image_url", "image_url": {"url": tensor_to_data_uri(_fit_frame(images[i], self.max_image_px))}})
        messages = ([{"role": "system", "content": system}] if system else []) + list(history) + [{"role": "user", "content": content}]
        pieces, finish = [], "stop"
        stream = self._llm.create_chat_completion(messages=messages, max_tokens=int(max_tokens), temperature=float(self.temperature),
                                                  seed=int(seed), stream=True, **self._sampling_args())
        try:
            for chunk in stream:
                comfy.model_management.throw_exception_if_processing_interrupted()  # Interrupt stops the generation
                choice = chunk["choices"][0]
                piece = (choice.get("delta") or {}).get("content") or ""
                if piece:
                    pieces.append(piece)
                    progress.add(piece)
                finish = choice.get("finish_reason") or finish
        finally:
            stream.close()
        # llama.cpp streams one chunk per token; n_tokens is prompt + generated tokens held in the context
        progress.in_tokens = max(0, self._llm.n_tokens - len(pieces))
        text = "".join(pieces)
        if not self.disable_thinking:
            text = _mark_thinking_end(self._llm, text)
        return text.strip(), finish

    def generate(self, prompt, system="", images=None, max_tokens=2000, seed=0, call_id="", history=()):
        """Returns (text, usage); sends tj_llm_progress events while it runs.
        history: the conversation before prompt, [{"role": "user" | "assistant", "content": text}, ...], user first and in turns.
        images: a [B, H, W, C] batch or a list of [H, W, C] frames of any sizes."""
        images = list(images) if images is not None else []
        progress = _Progress(self.backend, self.label, call_id)
        progress.start()
        usage, finish = {}, "stop"
        try:
            if self.backend == "GGUF / llama.cpp":
                text, finish = self._gguf(system, prompt, images, max_tokens, seed, progress, history)
            elif self.backend == "ComfyUI TextGenerate":
                if self.clip is None:
                    if _is_bad_choice(self.text_encoder_name):
                        raise FileNotFoundError("No text-encoder model found in models/text_encoders. This backend needs a local model: put one there, or switch the backend to Open Router / Connect Custom (no local model needed).")
                    self.clip = _load_clip_from_text_encoder(self.text_encoder_name, self.clip_loader_type)
                if history:                                       # TextGenerate takes one text, not messages
                    talk = "\n\n".join(("User: " if m["role"] == "user" else "Assistant: ") + m["content"] for m in history)
                    prompt = f"Our conversation so far:\n\n{talk}\n\nAnswer my next message, without a name in front of it:\n\n{prompt}"
                full_prompt = f"{system}\n\n{prompt}" if system else prompt
                batch = _padded_batch([_fit_frame(f, self.max_image_px) for f in images]) if images else None
                try:
                    text = str(_generate_with_textgenerate(self.clip, full_prompt, max_tokens, seed, image=batch, mtp=self.mtp)).strip()
                except TypeError as exc:
                    if "MTPHead" not in str(exc):
                        raise
                    # ComfyUI 0.41: an interrupted Qwen3.5 MTP run leaves a prefetch queue entry whose cleanup then
                    # fails on every later run until restart. Drop the stale queue and run again.
                    comfy.model_prefetch.PREFETCH_QUEUES.clear()
                    text = str(_generate_with_textgenerate(self.clip, full_prompt, max_tokens, seed, image=batch, mtp=self.mtp)).strip()
                if self.unload_after_call:
                    comfy.model_management.unload_all_models()
                    comfy.model_management.soft_empty_cache()
            else:
                text, usage, finish = _http_chat(self.backend, self.api_base, self.model, system, prompt, images, self.context, max_tokens, self.temperature, self.max_image_px,
                                                 self.reasoning_effort, self.thinking_room, history, progress if self.stream else None)
            usage = progress.finish(text, finish, usage)
        except Exception as exc:
            progress.fail(exc)
            raise
        if self.strip_thinking:
            text = _strip_thinking_process_block(_strip_thinking_tags(text)).strip()
        if not text:
            raise RuntimeError("The model returned no text.")
        return text, usage

    @contextmanager
    def several_calls(self):
        """Around all generate() calls of one node run: a local server of the Local LLM idle mode loads its model once, not for
        every call. Closes the session at the end."""
        try:
            with local_llm_idle.using(self.api_base if self.backend == "Connect Custom" else ""):
                yield self
        finally:
            self.close()

    def close(self):
        if self._llm is not None:
            _free_llm(self._llm)
        if self._handler is not None:
            _free_chat_handler(self._handler)
        self._llm = self._handler = None


def join_camera_info(prompt, camera_info):
    """The user prompt and the camera description go to the model as one user message."""
    camera = str(camera_info or "").strip()
    if not camera:
        return prompt
    return "\n\n".join(x for x in (str(prompt or "").strip(), camera) if x)


class TJ_CustomLLM:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "backend": (BACKENDS, {"default": "Connect Custom"}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            },
            "optional": {
                "system_preset": ([NO_PRESET] + [p["name"] for p in load_presets()], {"default": NO_PRESET,
                                  "tooltip": "Saved system prompts. Picking one fills system_prompt; edit, save or delete them with the buttons."}),
                "system_prompt": ("STRING", {"multiline": True, "default": "",
                                             "tooltip": "Used as written. When empty, the picked preset's text is used."}),
                "images": ("IMAGE", {"tooltip": "Optional images for a vision model (every frame is sent)."}),
                # more images, each at its own size; the panel shows the next slot when one is linked
                **{f"image_{i}": ("IMAGE",) for i in range(2, MAX_IMAGE_SLOTS + 1)},
                "clip": ("CLIP", {"tooltip": "TextGenerate backend: use this loaded text encoder instead of text_encoder_name."}),
                **model_inputs(),
                # all backends
                "max_tokens": ("INT", {"default": 2000, "min": 16, "max": 200_000}),
                "temperature": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 2.0, "step": 0.05}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "strip_thinking": ("BOOLEAN", {"default": True}),
                "cache_same_input": ("BOOLEAN", {"default": False,
                                                 "tooltip": "Off: ask the model every run. On: reuse the last answer while the inputs are unchanged."}),
                "get_name": (["(none)"], {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False, "tooltip": "켜면 2-출력을 setnode_name 기반 이름으로 자동 Set 등록."}),
                "setnode_name": ("STRING", {"default": "LLM"}),
                "mtp": ("BOOLEAN", {"default": True, "tooltip": "ComfyUI TextGenerate: speculative decoding for Qwen3.5 models that ship MTP weights (faster). Turn off if you get MTPHead errors."}),
                "model_format": ([NO_CHOICE] + MODEL_FORMAT_OPTIONS, {"default": NO_CHOICE,
                                 "tooltip": "Appends that model's prompt-format rules (plus 'English prose' and 'output only the prompt') to the system prompt."}),
                "aesthetic": (AESTHETIC_OPTIONS, {"default": AESTHETIC_OPTIONS[0], "tooltip": "Appends a visual-style description to the system prompt."}),
                "vision_task": ([NO_CHOICE] + VISION_TASK_OPTIONS, {"default": NO_CHOICE,
                                "tooltip": "Only used when images are connected: appends that image-analysis instruction to the system prompt."}),
                "camera_info": ("*", {"tooltip": "Link camera_prompt of Camera Control (TJ). It is added after the prompt "
                                                 "and sent as one user message."}),
                # GGUF / llama.cpp only; thinking is off by default, the other defaults are what llama.cpp used before these inputs existed
                "disable_thinking": ("BOOLEAN", {"default": True,
                                     "tooltip": "GGUF: the model answers without a thinking phase (faster). Needs a model whose chat template has a thinking switch, such as Qwen3.5, Qwen4 or Gemma 4."}),
                "reasoning_budget": ("INT", {"default": -1, "min": -1, "max": 32768,
                                     "tooltip": "GGUF: most tokens the model may spend on thinking before it must answer. -1 = no limit. Not used when disable_thinking is on."}),
                "repeat_penalty": ("FLOAT", {"default": 1.0, "min": 0.5, "max": 2.0, "step": 0.01,
                                   "tooltip": "GGUF: above 1.0 discourages repeating recent words. 1.0 = off; try 1.05 to 1.1 when a model loops."}),
                "present_penalty": ("FLOAT", {"default": 0.0, "min": -2.0, "max": 2.0, "step": 0.05,
                                    "tooltip": "GGUF: above 0 discourages any word already used. 0 = off."}),
                "top_p": ("FLOAT", {"default": 0.95, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "GGUF: nucleus sampling. 1.0 = off."}),
                "top_k": ("INT", {"default": 40, "min": 0, "max": 1000, "tooltip": "GGUF: pick from the K most likely tokens. 0 = off."}),
                "reasoning_effort": REASONING_EFFORT_INPUT,
            },
            "hidden": {"dynprompt": "DYNPROMPT", "unique_id": "UNIQUE_ID"},      # to find a connected LLM Chat (TJ)
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("text", "info")
    FUNCTION = "run"
    CATEGORY = TJ_LLM_CATEGORY

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        return True

    @classmethod
    def IS_CHANGED(cls, cache_same_input=False, **kw):
        return "" if cache_same_input else float("nan")

    def run(self, backend, prompt, system_preset=NO_PRESET, system_prompt="", images=None, clip=None,
            gguf_model="", mmproj_file=MMPROJ_NONE, chat_handler="Auto-detect", n_gpu_layers=-1, n_ctx=4096,
            text_encoder_name="", clip_loader_type="Auto", api_base="", model="", context=0, max_image_px=1024,
            max_tokens=2000, temperature=0.7, seed=0, strip_thinking=True, mtp=True, model_format=NO_CHOICE,
            aesthetic="", vision_task=NO_CHOICE, camera_info="", disable_thinking=True, reasoning_budget=-1,
            repeat_penalty=1.0, present_penalty=0.0, top_p=0.95, top_k=40, reasoning_effort=EFFORT_DEFAULT,
            dynprompt=None, unique_id=None, **kw):
        talk = chat_of(dynprompt, unique_id)
        if talk and talk.answered is not None:
            return (talk.answered, "")                          # a run of the whole workflow: nothing new was said
        prompt = join_camera_info(talk.prompt if talk else prompt, camera_info)
        slots = [images] + [kw.get(f"image_{i}") for i in range(2, MAX_IMAGE_SLOTS + 1)]
        frames = [frame for batch in slots if batch is not None for frame in batch]   # slot order = <Picture N>
        system = compose_system(system_prompt.strip() or _preset_text(system_preset), model_format, aesthetic, vision_task,
                                bool(frames))
        started = time.time()
        if talk:
            talk.tell("start")
        session = LLMSession(backend, clip, gguf_model, mmproj_file, chat_handler, n_gpu_layers, n_ctx, text_encoder_name,
                             clip_loader_type, api_base, model, context, max_image_px, temperature, strip_thinking, mtp,
                             disable_thinking, reasoning_budget, repeat_penalty, present_penalty, top_p, top_k, reasoning_effort)
        session.stream = talk is not None
        try:
            text, usage = session.generate(prompt, system, frames, max_tokens, seed, talk.id if talk else "", talk.history if talk else ())
        except BaseException as exc:
            if talk:
                talk.failed(exc)
            raise
        finally:
            session.close()
        if model_format in MODEL_FORMAT_JSON_FIELD:
            text = extract_json_field(text, MODEL_FORMAT_JSON_FIELD[model_format])
        info = f"{backend} · {session.label} · {int((time.time() - started) * 1000)} ms"
        if usage.get("total_tokens"):
            info += f" · {usage.get('prompt_tokens', '?')} in / {usage.get('completion_tokens', '?')} out tokens"
        if talk:
            talk.done(text, info, len(frames), usage.get("finish_reason") == "length")
        return (text, info)


# ── routes (loopback + same-origin only, like the other TJ routes) ──────────────────────────

def _guard(request):
    reason = local_guard.refusal(request)
    return None if reason is None else web.json_response({"ok": False, "error": reason}, status=403)


def _route(method, path):
    def deco(fn):
        async def handler(request):
            blocked = _guard(request)
            if blocked is not None:
                return blocked
            try:
                return await fn(request)
            except Exception as exc:
                return web.json_response({"ok": False, "error": str(exc)})
        getattr(PromptServer.instance.routes, method)("/tj_node/custom_llm" + path)(handler)
        return fn
    return deco


@_route("post", "/connect")
async def connect(request):
    """Remember the key (memory only) and test the endpoint: list its models, or fall back to a
    tiny chat when there is no /models route. Body: {base_url, api_key?, model?}."""
    data = await request.json()
    base = _base(data.get("base_url"))
    key = (data.get("api_key") or "").strip()
    if key:
        _KEYS[base] = key
        _save_key(base, key)
    model = (data.get("model") or "").strip()

    def test():
        started = time.time()
        try:
            ids = [m["id"] for m in _model_entries(base)]
            return {"ok": True, "models": ids[:200], "modelFound": (model in ids) if model and ids else None,
                    "ms": int((time.time() - started) * 1000)}
        except RuntimeError:
            if not model:
                raise
            reply = _request(base, "/chat/completions", {"model": model, "messages": [{"role": "user", "content": "ping"}],
                                                         "max_tokens": 8}, timeout=30)
            if not reply.get("choices"):
                raise RuntimeError(f"unexpected reply: {str(reply)[:120]}")
            return {"ok": True, "models": [], "modelFound": True, "ms": int((time.time() - started) * 1000),
                    "note": "no /models list; the test chat worked"}

    result = await asyncio.get_running_loop().run_in_executor(None, test)
    result["keyStored"] = bool(_key_for(base))
    return web.json_response(result)


@_route("post", "/efforts")
async def efforts(request):
    """The thinking levels of one model. Body: {base_url, model}. Open Router is only asked when its key is stored."""
    data = await request.json()
    base, model = _base(data.get("base_url")), (data.get("model") or "").strip()

    def ask():
        if _is_openrouter(base) and base not in _MODEL_LISTS and not _key_for(base):
            return []
        try:
            return _model_entries(base, timeout=6, fresh=False)
        except (RuntimeError, OSError, ValueError):
            return []                                           # not running, or no list: the common levels

    entries = await asyncio.get_running_loop().run_in_executor(None, ask)
    return web.json_response({"ok": True, **_effort_levels(base, entries, model)})


@_route("get", "/status")
async def status(request):
    return web.json_response({"ok": True, "keyStored": bool(_key_for(_base(request.query.get("base_url"))))})


@_route("get", "/presets")
async def presets(request):
    return web.json_response({"ok": True, "presets": load_presets()})


@_route("post", "/presets")
async def presets_save(request):
    data = await request.json()
    return web.json_response({"ok": True, "presets": save_preset(data.get("name"), data.get("text", ""), data.get("id"))})


@_route("post", "/presets/delete")
async def presets_delete(request):
    data = await request.json()
    return web.json_response({"ok": True, "presets": delete_preset(data.get("id"))})
