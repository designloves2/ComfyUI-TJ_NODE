# core/local_llm_idle.py
"""Local LLM idle mode: a local LLM server leaves the GPU while ComfyUI works, and gets its model back afterwards.

Right before ComfyUI executes a queued job (whoever sent it: the Run button, the API, a web app) every configured server on
this PC is looked at. A model that is loaded there is unloaded, and WAKE_AFTER seconds after the last job it is loaded again.
Nothing is done when no model is loaded. Usually one of the three runs at a time; more than one works too.

  Basalt     POST /v1/unload               /  POST /v1/load    (a new request can load the model in between; not /pause, which
                                                              refuses every other program until /wake)
  LM Studio  POST /api/v1/models/unload    /  .../load        (0.4 or newer; a new request can load a model in between)
  Ollama     POST /api/generate keep_alive 0  /  keep_alive N (a new request can load a model in between)

An answer that is being written is never cut off: the job waits for it. Trouble with a server never stops a job.
Off by default. The switch and the addresses are ComfyUI settings (web/local_llm_idle_tj.js), read from the settings file
before every job, so no page has to be open."""
import asyncio
import json
import logging
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from socket import create_connection
from urllib.parse import urlsplit

WAIT_FREE = 600.0       # the longest a job waits for an answer that is being written
WAKE_AFTER = 60.0
LOCAL = ("127.0.0.1", "localhost", "::1")
TAG = "[TJ_NODE] local LLM idle:"
EVENT = "tj_local_llm_idle"
SETTING = "TJ_NODE.LocalLLMIdle."
DEFAULT_URLS = {"basalt": "http://127.0.0.1:8080", "lmstudio": "http://127.0.0.1:1234", "ollama": "http://127.0.0.1:11434"}
URL_SETTINGS = {"basalt": "BasaltUrl", "lmstudio": "LMStudioUrl", "ollama": "OllamaUrl"}

_PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELD_FILE = os.path.join(_PACK, "customLLM", "local_llm_idle.json")      # git-ignored; survives a restart of ComfyUI
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # this PC only: never through a proxy


class Trouble(Exception):
    """A server that cannot be unloaded; the text is shown to the user."""


def clean_url(url):
    """scheme://host:port of an address on this PC, else "". Keys are sent there, so no other host is accepted."""
    try:
        u = urlsplit(str(url or "").strip())
        port = u.port or (443 if u.scheme == "https" else 80)
    except ValueError:
        return ""
    if u.scheme not in ("http", "https") or u.hostname not in LOCAL or u.username:
        return ""
    return f"{u.scheme}://{'[::1]' if u.hostname == '::1' else '127.0.0.1'}:{port}"


def listening(base):
    u = urlsplit(base)
    if not u.hostname:
        return False
    try:
        create_connection((u.hostname, u.port), timeout=0.4).close()     # a closed port costs 2 s on Windows without it
        return True
    except OSError:
        return False


def call(url, body=None, key="", timeout=30.0):
    """(HTTP status, answer as a dict); status 0 = nothing answers there."""
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode("utf-8"), headers=headers)
    try:
        with _opener.open(req, timeout=timeout) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except (OSError, ValueError):
        return 0, {}
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError:
        data = None
    return status, data if isinstance(data, dict) else {}


def _read_json(path):
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _first_line(path):
    path = str(path or "").strip().strip('"')
    if not path:
        return ""
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return f.readline(512).strip()
    except (OSError, ValueError):
        return ""


def saved_key(base):
    """The key LLM (TJ) saved for this server with Connect & test."""
    try:
        from ..nodes.llm.custom_llm import _read_env_file
        for name, value in _read_env_file().items():
            if name.startswith("LLM_KEY::") and clean_url(name[len("LLM_KEY::"):]) == base:
                return value
    except Exception:
        pass
    return ""


def read_settings():
    import folder_paths
    data = _read_json(os.path.join(folder_paths.get_user_directory(), "default", "comfy.settings.json"))
    return {"enabled": data.get(SETTING + "Enabled") is True,
            "urls": {n: data.get(SETTING + s, DEFAULT_URLS[n]) for n, s in URL_SETTINGS.items()},
            "basalt_key_file": data.get(SETTING + "BasaltKeyFile") or ""}


# ── the three servers ─────────────────────────────────────────────────────────────────────────
# loaded(base)          names of the loaded models, None when the server is not running; raises Trouble
# unload(base, old, begin)  (still busy, state to restore or None); called again until it is not busy; calls begin() when
#                       there is something to unload; raises Trouble
# load(base, state)     True when nothing is left to restore

def basalt_key(url):
    """Basalt's key for LLM (TJ) and Scene Maker (TJ), so that it need not be typed again: from the key file in this mode's settings or
    Studio's. "" unless url is the very address that file belongs to. The mode itself may be off."""
    base, settings = clean_url(url), read_settings()
    studio = _read_json(os.path.join(os.path.dirname(_PACK), "ComfyUI-TJ_NODE_STUDIO_ONE", "config_basalt.json"))
    if not base:
        return ""
    return ((_first_line(settings["basalt_key_file"]) if clean_url(settings["urls"]["basalt"]) == base else "")
            or (_first_line(studio.get("key_file")) if clean_url(studio.get("url")) == base else ""))


class Basalt:
    label = "Basalt"

    def __init__(self, settings):
        self.settings = settings

    def key(self, base):
        studio = os.path.join(os.path.dirname(_PACK), "ComfyUI-TJ_NODE_STUDIO_ONE", "config_basalt.json")
        cfg = _read_json(studio)
        return (_first_line(self.settings()["basalt_key_file"])
                or (_first_line(cfg.get("key_file")) if clean_url(cfg.get("url")) == base else "") or saved_key(base))

    def _refused(self, status):
        if status in (401, 403):
            raise Trouble("Basalt refused the API key. Set the key file in Settings > TJ_NODE > Local LLM idle mode.")

    def health(self, base):
        status, d = call(base + "/health", timeout=10.0)
        return d if status and d.get("service") == "basalt" else None

    def loaded(self, base):
        h = self.health(base)
        if h is None:
            return None
        self._refused(call(base + "/status", key=self.key(base), timeout=10.0)[0])
        return [str(h.get("model") or "model")] if h.get("loaded") else []

    def unload(self, base, old, begin):
        h = self.health(base)
        if h is None or not (h.get("loaded") or h.get("loading")):
            return False, old
        begin()
        status, d = call(base + "/v1/unload", {}, self.key(base), 120.0)
        if status == 0:
            return False, None
        self._refused(status)
        if status == 409:                        # an answer is being written: nothing has changed yet
            return True, old
        if status != 200:
            raise Trouble(f"Basalt could not unload its model (HTTP {status}).")
        # paused before we came: the user or another program did that, and wakes it again itself
        return False, old if old is not None else None if h.get("paused") else {"by": "unload"}

    def load(self, base, state):
        h = self.health(base)
        if h is None:                            # it was closed
            return True
        if state.get("by") == "unload":
            if h.get("paused"):                  # by another program since then, which wakes it again itself
                return True
            path, fine = "/v1/load", (0, 200, 409)      # 409: a request is running, so the model is back already
        else:                                    # paused: by this mode before it used /v1/unload, or a node needs it now
            path, fine = "/wake", (0, 200)              # 409: a request is still running
        status, _ = call(base + path, {}, self.key(base), 600.0)
        if status not in (0, 200, 409):
            logging.warning("%s Basalt %s answered HTTP %s", TAG, path, status)
        return status in fine


class LMStudio:
    label = "LM Studio"
    LMS = os.path.join(os.path.expanduser("~"), ".lmstudio", "bin", "lms.exe" if os.name == "nt" else "lms")

    def __init__(self, settings):
        pass

    def _instances(self, base):
        status, d = call(base + "/api/v1/models", key=saved_key(base), timeout=10.0)
        if status == 0:
            return None
        if status in (401, 403):
            raise Trouble("LM Studio refused the API token. Press Connect & test once in LLM (TJ) with this address and the token.")
        if status != 200 or not isinstance(d.get("models"), list):
            raise Trouble("LM Studio did not list its models. Version 0.4 or newer is needed.")
        return [(m["key"], i) for m in d["models"] for i in m.get("loaded_instances") or []]

    def _answering(self):
        """Only the command line tool tells whether a model is writing an answer."""
        if not os.path.isfile(self.LMS):
            return False
        try:
            out = subprocess.run([self.LMS, "ps", "--json"], capture_output=True, timeout=15, stdin=subprocess.DEVNULL,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
            return any(str(m.get("status") or "idle").lower() != "idle" for m in json.loads(out.decode("utf-8")))
        except (OSError, ValueError, AttributeError, TypeError, subprocess.SubprocessError):
            return False

    def loaded(self, base):
        found = self._instances(base)
        return None if found is None else [key for key, _ in found]

    def unload(self, base, old, begin):
        found = self._instances(base)
        if not found:
            return False, old
        state = {"models": list((old or {}).get("models") or [])}
        known = [m["model"] for m in state["models"]]
        state["models"] += [{"model": key, **(i.get("config") or {})} for key, i in found if key not in known]
        if self._answering():
            return True, state
        begin()
        for _, i in found:
            status, _d = call(base + "/api/v1/models/unload", {"instance_id": i["id"]}, saved_key(base), 60.0)
            if status not in (0, 200, 404):
                raise Trouble(f"LM Studio could not unload {i['id']} (HTTP {status}).")
        return False, state

    def load(self, base, state):
        found = self._instances(base)
        if found is None:
            return True
        there = [key for key, _ in found]
        for m in state.get("models") or []:
            if m["model"] in there:
                continue
            body = {k: v for k, v in m.items() if k in ("model", "context_length", "eval_batch_size", "flash_attention",
                                                       "num_experts", "offload_kv_cache_to_gpu") and v is not None}
            status, _ = call(base + "/api/v1/models/load", body, saved_key(base), 600.0)
            if status not in (0, 200):
                logging.warning("%s LM Studio could not load %s again (HTTP %s)", TAG, m["model"], status)
        return True


class Ollama:
    label = "Ollama"

    def __init__(self, settings):
        pass

    def _running(self, base):
        """The models in the VRAM; cloud models and models on the CPU do not count."""
        status, d = call(base + "/api/ps", timeout=10.0)
        if status == 0:
            return None
        if status != 200:
            raise Trouble(f"Ollama did not list its models (HTTP {status}).")
        return [m for m in d.get("models") or [] if m.get("size_vram")]

    @staticmethod
    def _keep_alive(expires):
        try:
            left = (datetime.fromisoformat(str(expires).replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
        except (ValueError, TypeError):
            return 300
        return -1 if left > 30 * 86400 else max(300, int(left))     # "forever" is a date centuries away

    def loaded(self, base):
        found = self._running(base)
        return None if found is None else [m["name"] for m in found]

    def unload(self, base, old, begin):
        found = self._running(base)
        if not found:
            return False, old
        state = {"models": list((old or {}).get("models") or [])}
        known = [m["model"] for m in state["models"]]
        state["models"] += [{"model": m["name"], "keep_alive": self._keep_alive(m.get("expires_at")),
                             "num_ctx": m.get("context_length")} for m in found if m["name"] not in known]
        begin()
        for m in found:           # a model that is answering goes when the answer is finished
            status, _ = call(base + "/api/generate", {"model": m["name"], "keep_alive": 0, "stream": False}, timeout=60.0)
            if status not in (0, 200, 404):
                raise Trouble(f"Ollama could not unload {m['name']} (HTTP {status}).")
        end = time.monotonic() + 3.0
        while self._running(base):
            if time.monotonic() >= end:
                return True, state
            time.sleep(0.2)
        return False, state

    def load(self, base, state):
        found = self._running(base)
        if found is None:
            return True
        there = [m["name"] for m in found]
        for m in state.get("models") or []:
            if m["model"] in there:
                continue
            body = {"model": m["model"], "keep_alive": m["keep_alive"], "stream": False}
            if m.get("num_ctx"):
                body["options"] = {"num_ctx": m["num_ctx"]}
            status, _ = call(base + "/api/generate", body, timeout=600.0)
            if status == 400:     # an embedding model does not generate
                status, _ = call(base + "/api/embed", {**body, "input": ""}, timeout=600.0)
            if status not in (0, 200):
                logging.warning("%s Ollama could not load %s again (HTTP %s)", TAG, m["model"], status)
        return True


# ── the hold ──────────────────────────────────────────────────────────────────────────────────

class LocalLLMIdle:
    def __init__(self, settings, idle, leave, free_now, notify=lambda data: None, held_file=HELD_FILE,
                 wait_free=WAIT_FREE, wake_after=WAKE_AFTER, step=1.0):
        self.settings, self.idle, self.notify = settings, idle, notify
        self.leave = leave             # (give_up) -> bool: ComfyUI's models are out of the VRAM, asked for between jobs
        self.free_now = free_now       # the same from inside a running node
        self.held_file, self.wait_free, self.wake_after, self.step = held_file, wait_free, wake_after, step
        self.servers = {"basalt": Basalt(settings), "lmstudio": LMStudio(settings), "ollama": Ollama(settings)}
        self.held = {n: h for n, h in _read_json(held_file).items() if n in self.servers and isinstance(h, dict)}
        self.lock = threading.Lock()   # one of: unloading for a job, loading again
        self.state_lock = threading.Lock()
        self.inside = threading.local()           # .name: the server this thread's using() is for
        self.coming = 0                # jobs that want the GPU now: loading again gives way to them
        self.chatting = False          # the running job is only a chat message: its server keeps its model for the next one
        self.used = time.monotonic()
        self.watcher = None
        self.told = {}                 # the last trouble shown per server, so a long queue does not repeat it
        self.now = {"state": "off"}    # what the line at the bottom of the page says

    def _base(self, name, cfg):
        url = str(cfg["urls"].get(name) or "").strip()
        if url and not clean_url(url):
            raise Trouble(f"{self.servers[name].label}: only an address on this PC can be used, for example {DEFAULT_URLS[name]}.")
        return clean_url(url)

    def _hold(self, name, entry):
        with self.state_lock:
            if self.held.get(name) == entry:
                return
            self.held = {**self.held, name: entry} if entry else {n: h for n, h in self.held.items() if n != name}
            try:
                os.makedirs(os.path.dirname(self.held_file), exist_ok=True)
                with open(self.held_file, "w", encoding="utf-8") as f:
                    json.dump(self.held, f, indent=1)
            except OSError as e:
                logging.warning("%s could not save %s: %s", TAG, self.held_file, e)

    def _say(self, state, name=None, **more):
        """unloading, waiting (for an answer), held, countdown, loading, in_use, loaded, retry, off"""
        self.now = {"state": state, "since": time.monotonic(), **more}
        if name:
            self.now.update(server=name, label=self.servers[name].label)
        self.notify(self.line())

    def line(self):
        now = dict(self.now)
        return {**now, "elapsed": round(time.monotonic() - now.pop("since", time.monotonic()), 1)}

    def _settle(self):
        """The line after something was done for a job or a node."""
        name = next(iter(self.held), None)
        if name:
            self._say("held", name)
        elif self.now["state"] not in ("off", "loaded"):
            self._say("off")

    def _trouble(self, name, text):
        if self.told.get(name) != text:
            self.told[name] = text
            logging.warning("%s %s", TAG, text)
            self.notify({"state": "trouble", "server": name, "text": text})

    def _free_one(self, name, cfg, cancelled, remember):
        server, told, began = self.servers[name], False, time.monotonic()
        try:
            base = self._base(name, cfg)
            if not base:
                return
            while True:
                entry = self.held.get(name)
                old = entry["state"] if entry and entry["base"] == base else None
                busy, state = server.unload(base, old, lambda: told or self._say("unloading", name))
                if remember and state is not None:
                    self._hold(name, {"base": base, "state": state})
                if not busy:
                    self.told.pop(name, None)
                    if state is not None and (told or state != old):
                        logging.info("%s %s is out of the VRAM (%.1f s)", TAG, server.label, time.monotonic() - began)
                    return
                if cancelled():
                    return
                if time.monotonic() - began >= self.wait_free:
                    raise Trouble(f"{server.label} is still writing an answer. The job starts anyway and may run short of VRAM.")
                if not told:
                    told = True
                    self._say("waiting", name)
                time.sleep(self.step)
        except Trouble as e:
            self._trouble(name, str(e))
        except Exception as e:                    # never a reason to stop a job
            logging.exception("%s %s", TAG, server.label)
            self._trouble(name, f"{server.label}: {type(e).__name__}. The job starts anyway.")

    def _free(self, cfg, cancelled=lambda: False, remember=True, names=None):
        names = names or list(self.servers)
        with ThreadPoolExecutor(len(names)) as pool:      # together: a closed port takes its whole timeout
            open_ = list(pool.map(lambda n: listening(clean_url(cfg["urls"].get(n))), names))
        for name, there in zip(names, open_):
            if there or not clean_url(cfg["urls"].get(name)):
                self._free_one(name, cfg, cancelled, remember)

    def _name_of(self, cfg, url):
        base = clean_url(url)
        return next((n for n in self.servers if base and clean_url(cfg["urls"].get(n)) == base), None) if cfg["enabled"] else None

    def before_job(self, cancelled=lambda: False, chat_url=None):
        """chat_url: where the job sends a chat message, when it does nothing else. ComfyUI then needs no VRAM."""
        cfg = self.settings()
        self.chatting = bool(chat_url) and (chat_url == OPEN_ROUTER or self._name_of(cfg, chat_url) is not None)
        if not cfg["enabled"]:
            return
        self.coming += 1
        try:
            if self.now["state"] == "loading":
                self._say("loading", self.now["server"], queue=True)
            with self.lock:
                self.used = time.monotonic()
                if not self.chatting:
                    self._free(cfg, cancelled)
                self._settle()
        finally:
            self.coming -= 1
            self.used = time.monotonic()
            self.watch()

    @contextmanager
    def using(self, url):
        """Around a node's own call to one of the servers: ComfyUI's models leave, the server answers, its model leaves again.
        Around several calls it does so once: the calls inside find the model there and leave it there."""
        cfg, base = self.settings(), clean_url(url)
        name = self._name_of(cfg, url)
        if name is None:
            yield
            return
        outer = getattr(self.inside, "name", None)        # per thread: a node runs in one
        try:
            self.inside.name = name
            with self.lock:
                if outer != name:
                    self.free_now()
                if name == "basalt":
                    health = self.servers[name].health(base)
                    if health and (health.get("paused") or not health.get("loaded")):
                        self._say("loading", name, queue=True)
                        if not self.servers[name].load(base, {} if health.get("paused") else {"by": "unload"}):
                            raise RuntimeError("Basalt could not take requests again for this node. See the ComfyUI console.")
            self._say("in_use", name)
            yield
        finally:
            self.inside.name = outer
            if outer != name and self.chatting:
                if name == "basalt" and (self.servers[name].health(base) or {}).get("loaded"):
                    self._hold(name, None)        # it is back already
                self._say("loaded", name)
            elif outer != name:
                with self.lock:                   # Basalt is unloaded again; a model the others loaded just for this is not kept
                    self._free(cfg, remember=name == "basalt", names=[name])
                    self._settle()

    def watch(self):
        with self.state_lock:
            if self.held and (self.watcher is None or not self.watcher.is_alive()):
                self.watcher = threading.Thread(target=self._watch, name="tj-local-llm-idle", daemon=True)
                self.watcher.start()

    def _watch(self):
        pause = 5 * self.step
        while True:
            time.sleep(self.step)
            with self.state_lock:
                if not self.held:
                    self.watcher = None
                    return
            try:
                if self.coming or not self.idle():
                    self.used = time.monotonic()
                    if self.now["state"] == "countdown":
                        self._settle()
                elif time.monotonic() - self.used >= self.wake_after or not self.settings()["enabled"]:
                    if self.restore():
                        pause = 5 * self.step
                    else:                          # what cannot load now is not started over and over
                        time.sleep(pause)
                        pause = min(2 * pause, 60 * self.step)
                elif self.now["state"] != "countdown":
                    self._say("countdown", next(iter(self.held)), seconds=round(self.wake_after - (time.monotonic() - self.used)))
            except Exception:
                logging.exception("%s", TAG)
                time.sleep(pause)

    def restore(self):
        """Every held server gets its model back; False when something is left for a later try."""
        with self.lock:
            give_way = lambda: self.coming > 0 or not self.idle()
            if give_way() or not self.leave(give_way):       # never two models at once: ours are out first
                return False
            for name, entry in list(self.held.items()):
                if give_way():
                    return False
                began = time.monotonic()
                try:
                    there = listening(entry["base"])
                    if there:
                        self._say("loading", name)
                    done = not there or self.servers[name].load(entry["base"], entry["state"])
                except Trouble as e:
                    self._trouble(name, str(e))
                    done = False
                if not done:
                    self._say("retry", name)
                    return False
                self._hold(name, None)
                self._say("loaded" if there else "off", name)
                logging.info("%s %s may use the GPU again (%.1f s)", TAG, self.servers[name].label, time.monotonic() - began)
            return True

    def status(self):
        cfg, out = self.settings(), {}
        for name, server in self.servers.items():
            row = {"label": server.label, "running": False, "models": [], "held": name in self.held, "error": ""}
            try:
                base = self._base(name, cfg)
                models = server.loaded(base) if base and listening(base) else None
                row.update(running=models is not None, models=models or [])
            except Trouble as e:
                row.update(running=True, error=str(e))
            out[name] = row
        return {"enabled": cfg["enabled"], "servers": out, "line": self.line()}


# ── ComfyUI ───────────────────────────────────────────────────────────────────────────────────

idle_mode = None
OPEN_ROUTER = "Open Router"
CHAT_HELPERS = {"LoadImage", "LoadImageOutput", "TJ_MultiImageLoader", "TJ_ImageFolderLoader", "TJ_CameraPanel"}     # no VRAM for these either


def chat_url(prompt, outputs):
    """The server of a job that is only LLM Chat (TJ) with its LLM (TJ), None for every other job."""
    todo, seen, url, chat = [str(o) for o in outputs or []], set(), None, False
    while todo:
        node_id = todo.pop()
        if node_id in seen:
            continue
        seen.add(node_id)
        node = prompt.get(node_id) or {}
        inputs = node.get("inputs") or {}
        if node.get("class_type") == "TJ_LLMChat":
            chat = True
        elif node.get("class_type") == "TJ_CustomLLM" and url is None:
            url = {"Open Router": OPEN_ROUTER, "Connect Custom": inputs.get("api_base")}.get(str(inputs.get("backend")))
            if not isinstance(url, str):
                return None
        elif node.get("class_type") not in CHAT_HELPERS:
            return None
        todo += [str(v[0]) for v in inputs.values() if isinstance(v, list) and len(v) == 2]
    return url if chat else None


def using(url):
    """with using(api_base): around a node's request to an LLM server that may be one of the idle mode's."""
    from contextlib import nullcontext
    return idle_mode.using(url) if idle_mode is not None else nullcontext()


def install():
    global idle_mode
    import comfy.model_management as mm
    import execution
    from aiohttp import web
    from server import PromptServer

    server = PromptServer.instance
    run = getattr(execution.PromptExecutor, "execute_async", None)
    if run is None:
        logging.warning("%s needs a newer ComfyUI", TAG)
        return
    stop = getattr(execution.PromptExecutor, "interrupt", None)

    def leave(give_up):
        """ComfyUI's own worker unloads, between jobs. Something that holds the worker back (a local LLM of another pack
        that runs inside ComfyUI) leaves the flag unread: then it is not the time to load another model."""
        queue = server.prompt_queue
        if not mm.current_loaded_models:
            return True
        queue.set_flag("unload_models", True)
        for _ in range(60):
            time.sleep(0.25)
            if give_up():
                return False
            if "unload_models" not in queue.get_flags(reset=False) and not mm.current_loaded_models:
                time.sleep(0.5)                       # the worker empties the CUDA cache right after
                return True
        return False

    def free_now():
        mm.unload_all_models()
        mm.soft_empty_cache()

    mode = LocalLLMIdle(read_settings, lambda: server.prompt_queue.get_tasks_remaining() == 0, leave, free_now,
                        lambda data: server.send_sync(EVENT, data))
    waiting, stopped = set(), set()

    async def execute_async(self, prompt, prompt_id, *args, **kwargs):
        waiting.add(prompt_id)
        try:
            outputs = kwargs.get("execute_outputs") or (args[1] if len(args) > 1 else None)
            await asyncio.to_thread(mode.before_job, lambda: prompt_id in stopped, chat_url(prompt, outputs))
        except Exception:
            logging.exception("%s", TAG)
        finally:
            waiting.discard(prompt_id)
        if prompt_id not in stopped:
            return await run(self, prompt, prompt_id, *args, **kwargs)
        stopped.discard(prompt_id)                    # Stop was pressed while it waited: let it start, then stop it properly
        task = asyncio.ensure_future(run(self, prompt, prompt_id, *args, **kwargs))
        await asyncio.sleep(0)
        stop(self, prompt_id)
        return await task

    def interrupt(self, prompt_id=None):
        stopped.update(waiting if prompt_id is None else waiting & {prompt_id})
        return stop(self, prompt_id)

    execution.PromptExecutor.execute_async = execute_async
    if stop is not None:
        execution.PromptExecutor.interrupt = interrupt

    @server.routes.get("/tj_node/local_llm_idle/line")
    async def local_llm_idle_line(request):
        return web.json_response(mode.line())

    @server.routes.get("/tj_node/local_llm_idle")
    async def local_llm_idle_status(request):
        return web.json_response(await asyncio.to_thread(mode.status))

    idle_mode = mode
    mode.watch()                                      # what a restart of ComfyUI left over


try:
    install()
except Exception:
    logging.exception("%s not installed", TAG)
