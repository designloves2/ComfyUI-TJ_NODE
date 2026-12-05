"""
Camera Control (TJ) - turns the 3D camera panel's state into an English camera prompt.
Spec: TJ_CameraPanel_spec_v1.4.md. The prompt is assembled only here; web/tj_camera_panel.js
previews it through POST /tj/camera/preview. The image is passed through untouched.
Phrases: nodes/utility/data/camera_phrases.json (missing / broken -> the defaults below).
"""

import json
import os
import random

import numpy as np
from PIL import Image

import folder_paths
from comfy_execution.graph_utils import ExecutionBlocker

_PHRASES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "camera_phrases.json")

DEFAULT_PHRASES = {
    "view": {
        "0": "a front-facing view",
        "45": "a right front three-quarter view, facing toward screen-right",
        "90": "a right side profile view, facing toward screen-right",
        "135": "a right rear three-quarter view, facing toward screen-right",
        "180": "a back-facing view",
        "225": "a left rear three-quarter view, facing toward screen-left",
        "270": "a left side profile view, facing toward screen-left",
        "315": "a left front three-quarter view, facing toward screen-left",
    },
    "height": {
        "ground": "with the camera low to the ground",
        "waist": "with the camera at waist height",
        "seated": "with the camera at seated eye level",
        "standing": "with the camera at standing eye level",
        "above": "with the camera above head height",
        "overhead": "with the camera straight overhead",
    },
    "angle": {
        "low": "a low angle looking up",
        "eye": "an eye-level angle looking straight on",
        "high": "a high angle looking down",
        "overhead": "a top-down angle looking straight down",
    },
    "lateral": {
        "center": "",
        "left": "positioned slightly left of center",
        "right": "positioned slightly right of center",
        "shoulder": "positioned just behind the shoulder of a person in the foreground",
    },
    "distance": {
        "ecu": "an extreme close-up",
        "cu": "a close-up",
        "mcu": "a medium close-up",
        "waist": "a waist-up shot",
        "knee": "a knee-up shot",
        "full": "a full-length shot of the entire body or object",
        "wide": "a wide shot showing the surroundings",
    },
    "frame_pos": {
        "none": "",
        "left": "The subject is placed in the left third of the frame.",
        "center": "The subject is centered in the frame.",
        "right": "The subject is placed in the right third of the frame.",
    },
    "lens": {
        "none": "",
        "24": "a 24mm wide-angle lens",
        "35": "a 35mm lens",
        "50": "a 50mm lens",
        "85": "an 85mm lens",
        "135": "a 135mm telephoto lens",
    },
    "focus": {
        "none": "",
        "eyes": "Sharp focus on the eyes, with the background softly blurred.",
        "subject": "The subject is sharp, with the background softly blurred.",
        "deep": "Both the subject and the background are sharp.",
    },
    "template": "The image is {distance} showing {view} of the subject, taken {height} at {angle}{lateral}{lens}.",
    "subject": "The subject is the one shown in the reference image, with the same identity and appearance. "
               "The viewpoint, distance and framing follow the camera description.",
}

DEFAULT_STATE = {"version": 1, "azimuth": 0, "subject_heading": 0, "height": "standing", "angle": "eye",
                 "lateral": "center", "distance": "waist", "frame_pos": "none", "lens": "50", "focus": "none"}

# allowed angles per camera height; the first one is that height's default
ANGLES = {"ground": ("low", "eye"), "waist": ("eye", "low", "high"), "seated": ("eye", "low", "high"),
          "standing": ("eye", "low", "high"), "above": ("high", "eye"), "overhead": ("high",)}


# numbers written after the phrases when show_values is on: turn_label(), elevation in degrees (+ = camera looking
# down) and distance on the panel's Z scale (1 = closest, 10 = farthest)
ELEVATIONS = {"low": -30, "eye": 0, "high": 45, "overhead": 90}
DISTANCE_Z = {"ecu": 1, "cu": 2.3, "mcu": 3.6, "waist": 5, "knee": 6.5, "full": 8, "wide": 10}


def turn_label(azimuth):
    """How far the subject is turned in front of the fixed camera, seen from above: 0-180 either way.
    azimuth 45-135 (facing screen-right) is counter-clockwise, 225-315 (screen-left) is clockwise."""
    if azimuth in (0, 180):
        return f"turned {azimuth}°"
    if azimuth < 180:
        return f"turned {azimuth}° counter-clockwise"
    return f"turned {360 - azimuth}° clockwise"


def load_phrases():
    """The JSON file merged over the defaults, so a missing or broken entry keeps working."""
    phrases = {k: (dict(v) if isinstance(v, dict) else v) for k, v in DEFAULT_PHRASES.items()}
    try:
        with open(_PHRASES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for key, value in data.items():
            if isinstance(phrases.get(key), dict) and isinstance(value, dict):
                phrases[key].update({k: v for k, v in value.items() if isinstance(v, str)})
            elif isinstance(phrases.get(key), str) and isinstance(value, str) and value.strip():
                phrases[key] = value
    except FileNotFoundError:
        pass
    except Exception as error:
        print(f"[TJ_CameraPanel] camera_phrases.json could not be read, using defaults: {error}")
    return phrases


def normalize_state(raw):
    """camera_state (JSON string or dict) -> a complete, valid state. Bad values fall back one by one."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else {}
        except ValueError:
            raw = {}
    if not isinstance(raw, dict):
        raw = {}
    state = dict(DEFAULT_STATE)
    for key in ("azimuth", "subject_heading"):
        try:
            state[key] = int(round(float(raw.get(key, state[key])) / 45.0)) * 45 % 360
        except (TypeError, ValueError, OverflowError):
            pass
    for key in ("height", "lateral", "distance", "frame_pos", "lens", "focus"):
        value = str(raw.get(key, state[key]))
        if value in DEFAULT_PHRASES[key]:
            state[key] = value
    allowed = ANGLES[state["height"]]
    state["angle"] = raw.get("angle") if raw.get("angle") in allowed else allowed[0]
    if state["distance"] == "wide" and state["focus"] == "eyes":
        state["focus"] = "subject"
    return state


def camera_sentences(state, reference, phrases=None, values=False):
    p = phrases or load_phrases()
    s = normalize_state(state)
    heading = 0 if reference else s["subject_heading"]
    lateral, lens = p["lateral"][s["lateral"]], p["lens"][s["lens"]]
    azimuth = (s["azimuth"] - heading) % 360
    angle_key = "overhead" if s["height"] == "overhead" else s["angle"]
    view, angle = p["view"][str(azimuth)], p["angle"][angle_key]
    distance = p["distance"][s["distance"]]
    if values:
        view = f"{view} ({turn_label(azimuth)})"
        angle = f"{angle} (elevation {ELEVATIONS[angle_key]}°)"
        distance = f"{distance} (distance {DISTANCE_Z[s['distance']]}/10)"
    first = p["template"].format(
        distance=distance,
        view=view,
        height=p["height"][s["height"]],
        angle=angle,
        lateral=f", {lateral}" if lateral else "",
        lens=f", using {lens}" if lens else "",
    )
    return " ".join(x for x in (first, p["frame_pos"][s["frame_pos"]], p["focus"][s["focus"]]) if x)


def build_prompts(state, reference, base_prompt="", values=False):
    """Returns (full_prompt, camera_prompt). In reference mode camera_prompt starts with the subject
    sentence, and full_prompt therefore contains it exactly once."""
    phrases = load_phrases()
    camera = camera_sentences(state, reference, phrases, values)
    if reference:
        camera = f"{phrases['subject']}\n\n{camera}"
    base = str(base_prompt or "").strip()
    return (f"{base}\n\n{camera}" if base else camera), camera


def _save_preview(image):
    """About 512px copy of the first frame in the temp folder, for the panel only."""
    array = np.clip(image[0].cpu().numpy() * 255.0, 0, 255).astype(np.uint8)
    picture = Image.fromarray(array[..., :3])
    picture.thumbnail((512, 512))
    folder = folder_paths.get_temp_directory()
    os.makedirs(folder, exist_ok=True)
    name = f"tj_camera_{random.randrange(16 ** 10):010x}.png"
    picture.save(os.path.join(folder, name), compress_level=1)
    return {"filename": name, "subfolder": "", "type": "temp"}


def _image_output_needed(prompt, unique_id):
    """True when the image output feeds an input that its node cannot run without."""
    if not prompt or unique_id is None:
        return False
    import nodes
    for node in prompt.values():
        for name, value in (node.get("inputs") or {}).items():
            if isinstance(value, list) and len(value) == 2 and str(value[0]) == str(unique_id) and value[1] == 0:
                cls = nodes.NODE_CLASS_MAPPINGS.get(node.get("class_type"))
                try:
                    if cls is not None and name in cls.INPUT_TYPES().get("required", {}):
                        return True
                except Exception:
                    pass
    return False


def _running_prompt(unique_id):
    """The queued prompt that contains this node. IS_CHANGED gets no PROMPT, so ask the queue."""
    try:
        from server import PromptServer
        for item in list(PromptServer.instance.prompt_queue.currently_running.values()):
            if str(unique_id) in item[2]:
                return item[2]
    except Exception:
        pass
    return None


class TJ_CameraPanel:
    CATEGORY = " ✨ TJ_Node/Utility"
    FUNCTION = "run"
    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("image", "full_prompt", "camera_prompt")
    OUTPUT_TOOLTIPS = ("The input image, unchanged.",
                       "base_prompt followed by the camera description.",
                       "The camera description only.")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {},
            "optional": {
                "image": ("IMAGE", {"tooltip": "Optional subject reference. Passed through unchanged; only its presence "
                                               "switches to reference mode. It is never analysed."}),
                "base_prompt": ("STRING", {"multiline": True, "default": "",
                                           "tooltip": "Your prompt: subject, scene, style."}),
                "camera_state": ("STRING", {"default": json.dumps(DEFAULT_STATE), "tooltip": "Filled by the 3D panel."}),
                "get_name": (["(none)"], {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False,
                                         "tooltip": "Registers the outputs as Set names based on setnode_name."}),
                "setnode_name": ("STRING", {"default": "Camera"}),
                "show_values": ("BOOLEAN", {"default": False,
                                             "tooltip": "Adds the numbers in parentheses: how far the subject is turned (clockwise / counter-clockwise), elevation in degrees, distance 1-10."}),
            },
            "hidden": {"prompt": "PROMPT", "unique_id": "UNIQUE_ID"},
        }

    @classmethod
    def VALIDATE_INPUTS(cls, get_name=None):
        return True  # get_name lists the Set names that exist in the browser

    @classmethod
    def IS_CHANGED(cls, unique_id=None, **kw):
        # Without an image the result depends on who consumes output 0, which the cache does not
        # see: a cached None would reach a newly connected node. (A linked input is present here.)
        if "image" in kw:
            return ""
        return f"image_needed={_image_output_needed(_running_prompt(unique_id), unique_id)}"

    def run(self, image=None, base_prompt="", camera_state="", get_name="(none)", auto_set=False,
            setnode_name="Camera", show_values=False, prompt=None, unique_id=None):
        full, camera = build_prompts(camera_state, image is not None, base_prompt, show_values is True)
        out = image
        ui = {}
        if image is None:
            if _image_output_needed(prompt, unique_id):
                out = ExecutionBlocker("Camera Control (TJ): connect an image first.")
        else:
            try:
                ui["tj_camera_preview"] = [_save_preview(image)]
            except Exception as error:
                print(f"[TJ_CameraPanel] preview could not be saved: {error}")
        return {"ui": ui, "result": (out, full, camera)}


def _register_route():
    try:
        from aiohttp import web
        from server import PromptServer
    except ImportError:
        return
    if getattr(PromptServer, "instance", None) is None:
        return

    async def preview(request):
        try:
            body = await request.json()
            state = normalize_state(body.get("state"))
            full, camera = build_prompts(state, bool(body.get("reference")), body.get("base_prompt", ""),
                                         body.get("values") is True)
        except Exception as error:
            return web.json_response({"ok": False, "detail": str(error)}, status=400)
        return web.json_response({"ok": True, "full_prompt": full, "camera_prompt": camera, "state": state})

    PromptServer.instance.routes.post("/tj/camera/preview")(preview)


_register_route()
