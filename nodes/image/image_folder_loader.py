# nodes/image/image_folder_loader.py
# Image Folder Loader (TJ)
#
# One node that walks through the images of a folder in name order. Press Start on the node and the
# workflow runs once per image, from start_at to end_at, then stops by itself; Stop ends it after the
# current image. Every image keeps its own size (nothing is resized or batched).
#
# The node loads the image at the position kept in the hidden `current` widget. The front end
# (web/image_folder_loader_tj.js) moves `current` to the next image after each finished run and
# queues the workflow again, the same way Queue Loop (TJ) does.

from __future__ import annotations

import os
import re

import numpy as np
import torch
from aiohttp import web
from PIL import Image, ImageOps

import folder_paths
import server

from ...core.tj_api import _vgc_check_path, _vgc_local_only

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
_NATURAL = re.compile(r"(\d+)")


def _natural_key(path, root=""):
    """Name order with numbers as numbers (1, 2, 10); the folder part counts too, so a sub-folder's images stay together."""
    rel = os.path.relpath(path, root) if root else os.path.basename(path)
    return [[int(part) if part.isdigit() else part for part in _NATURAL.split(piece.lower())]
            for piece in rel.replace("\\", "/").split("/")]


def _resolve_folder(folder):
    """Folder text -> absolute path. A relative path is taken from ComfyUI's input folder."""
    folder = str(folder or "").strip().strip('"')
    if not folder or "\x00" in folder:
        return None
    if not os.path.isabs(folder):
        folder = os.path.join(folder_paths.get_input_directory(), folder)
    return os.path.realpath(folder)


def list_images(folder, include_subfolders=False, depth=1):
    """Image file paths of a folder in name order (natural: 1, 2, 10), or an error text.
    With include_subfolders the folders below it are read too, `depth` levels down (1 = the direct sub-folders)."""
    real = _resolve_folder(folder)
    if real is None:
        return [], "No folder set"
    problem = _vgc_check_path(real)
    if problem:
        return [], problem
    if not os.path.isdir(real):
        return [], f"Folder not found: {real}"
    max_depth = max(1, min(int(depth or 1), 20)) if include_subfolders else 0
    found = []
    for root, dirs, files in os.walk(real):
        level = 0 if root == real else len(os.path.relpath(root, real).split(os.sep))
        if level >= max_depth:
            dirs[:] = []                      # do not go deeper
        found.extend(os.path.join(root, f) for f in files if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS)
    found.sort(key=lambda p: _natural_key(p, real))
    return found, None


def image_range(count, start_at, end_at):
    """1-based (first, last) of the images to run; end_at 0 means up to the last image."""
    first = max(1, int(start_at))
    last = count if int(end_at) <= 0 else min(int(end_at), count)
    return first, last


def _load(path):
    """Same conversion as ComfyUI's Load Image: RGB float image [1,H,W,3] and a mask (1 where transparent)."""
    with Image.open(path) as opened:
        opened.seek(0)
        img = ImageOps.exif_transpose(opened)
        if img.mode == "I":
            img = img.point(lambda v: v * (1 / 255))
        arr = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
        if "A" in img.getbands():
            mask = 1.0 - np.asarray(img.getchannel("A")).astype(np.float32) / 255.0
        else:
            mask = np.zeros((arr.shape[0], arr.shape[1]), dtype=np.float32)
    return torch.from_numpy(arr)[None, ...], torch.from_numpy(mask)[None, ...]


class TJ_ImageFolderLoader:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "folder": ("STRING", {"default": "", "multiline": False,
                                      "tooltip": "Folder with the images. A relative path starts from ComfyUI's input folder."}),
                "start_at": ("INT", {"default": 1, "min": 1, "max": 1000000, "step": 1,
                                     "tooltip": "First image to run (1 = the first one in name order)."}),
                "end_at": ("INT", {"default": 0, "min": 0, "max": 1000000, "step": 1,
                                   "tooltip": "Last image to run. 0 = up to the last image of the folder."}),
                "current": ("INT", {"default": 0, "min": 0, "max": 1000000, "step": 1,
                                    "tooltip": "Image loaded on the next run. Start fills it in and moves it on; 0 = start_at."}),
                "include_subfolders": ("BOOLEAN", {"default": False, "label_on": "Subfolders: read", "label_off": "Subfolders: skip",
                                                   "tooltip": "Also read the images inside the folders below this one."}),
                "subfolder_depth": ("INT", {"default": 1, "min": 1, "max": 20, "step": 1,
                                            "tooltip": "How many folder levels down to read (1 = the direct sub-folders). Only used when subfolders are read."}),
            },
            "optional": {
                "get_name": ("STRING", {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False, "label_on": "Auto Set ON", "label_off": "Auto Set OFF"}),
                "setnode_name": ("STRING", {"default": "ImageFolder"}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "INT", "INT")
    RETURN_NAMES = ("image", "mask", "filename", "current_index", "total_count")
    FUNCTION = "load"
    CATEGORY = " ✨ TJ_Node/Image"
    OUTPUT_NODE = False
    DESCRIPTION = ("Runs the images of a folder one by one in name order. Start runs the workflow once per image from start_at to end_at "
                   "and stops at the end; Stop ends it after the current image. filename is the file name without its extension.")

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        return True

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def load(self, folder, start_at, end_at, current=0, include_subfolders=False, subfolder_depth=1, get_name="(none)", auto_set=False, setnode_name="ImageFolder"):
        files, error = list_images(folder, include_subfolders, subfolder_depth)
        if error:
            raise ValueError(error)
        if not files:
            raise ValueError(f"No images in {_resolve_folder(folder)}")
        first, last = image_range(len(files), start_at, end_at)
        if first > last:
            raise ValueError(f"start_at {int(start_at)} is past the end: the folder has {len(files)} images.")
        position = int(current) if first <= int(current) <= last else first
        path = files[position - 1]
        image, mask = _load(path)
        name = os.path.splitext(os.path.basename(path))[0]
        info = {"position": position, "first": first, "last": last, "total": len(files), "name": name}
        return {"ui": {"tj_image_folder": [info]}, "result": (image, mask, name, position, last - first + 1)}


@server.PromptServer.instance.routes.post("/tj_node/image_folder/count")
async def image_folder_count(request):
    """Image count (and the first names) of a folder, for the count shown on the node."""
    blocked = _vgc_local_only(request)
    if blocked is not None:
        return blocked
    try:
        data = await request.json()
        files, error = list_images(data.get("folder"), bool(data.get("subfolders")), data.get("depth", 1))
        if error:
            return web.json_response({"success": False, "error": error})
        return web.json_response({"success": True, "count": len(files),
                                  "names": [os.path.basename(f) for f in files[:3]]})
    except Exception as e:
        return web.json_response({"success": False, "error": str(e)})


NODE_CLASS_MAPPINGS = {"TJ_ImageFolderLoader": TJ_ImageFolderLoader}
NODE_DISPLAY_NAME_MAPPINGS = {"TJ_ImageFolderLoader": "Image Folder Loader (TJ)"}
