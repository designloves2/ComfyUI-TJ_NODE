"""
TJ Node — Film Grain (TJ)

Adds film grain to a clip, entirely with torch tensor maths on the GPU. Built to replace ComfyUI's
GLSLShader for this job: the shader path copies every frame to the CPU as float32 and reads back four
full-size float RGBA outputs per frame, which needs tens of GB of RAM for a long 2 MP clip. This node
works on a few frames at a time and writes each result straight into one output tensor, so memory stays
close to the size of the input.

The noise follows the grain shader Studio has been using: a PCG hash on a lattice, summed four times
into an approximate Gaussian, interpolated with a quintic curve in "smooth" mode or taken per cell in
"grainy" mode, scaled by amount * 0.15 and optionally weighted towards the shadows. With animated off and
seed 0 the pattern is the same fixed pattern as that shader (every frame identical); animated mixes the
frame number and the seed into the hash, so every frame gets its own grain.

The hash is written independently for this node.
"""

import torch

import comfy.model_management
import comfy.utils

_M = 0xFFFFFFFF
_MAX = float(0xFFFFFFFF)
_LUMA = (0.2126, 0.7152, 0.0722)
_TARGET_PIXELS = 24_000_000     # frames * pixels handled per chunk (keeps temporaries around a gigabyte)
_MAX_CHUNK = 16


def _pcg(v):
    """PCG hash on int64 tensors that hold uint32 values; every product stays below 2**63."""
    state = (v * 747796405 + 2891336453) & _M
    word = (((state >> ((state >> 28) + 4)) ^ state) * 277803737) & _M
    return (word >> 22) ^ word


def _salt(seed, frame, animated):
    """Per-frame offset mixed into every hash. Zero for the fixed pattern (animated off, seed 0)."""
    if not animated and seed == 0:
        return 0
    n = (int(seed) * 2654435761 + (int(frame) * 2246822519 if animated else 0) + 3266489917) & _M
    return int(_pcg(torch.tensor(n, dtype=torch.int64)).item())


class TJ_FilmGrain:
    CATEGORY = " ✨ TJ_Node/Video"
    FUNCTION = "run"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    DESCRIPTION = (
        "Film grain on the GPU with torch only. Works on a few frames at a time, so long, large clips need about "
        "as much memory as the clip itself. animated gives every frame its own grain."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "amount": ("FLOAT", {"default": 0.25, "min": 0.0, "max": 1.0, "step": 0.01,
                                     "tooltip": "Grain strength. 0 returns the input unchanged."}),
                "size": ("FLOAT", {"default": 0.1, "min": 0.01, "max": 3.0, "step": 0.01,
                                   "tooltip": "Grain size in pixels. Smaller is finer; below 1 each pixel gets its own value."}),
                "color": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01,
                                    "tooltip": "0 = monochrome grain, 1 = independent grain per colour channel."}),
                "lum_bias": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01,
                                       "tooltip": "0 = same grain everywhere, 1 = grain mostly in the shadows."}),
                "noise_mode": (["smooth", "grainy"], {"default": "smooth",
                                                      "tooltip": "smooth interpolates between lattice points; grainy uses one hard value per cell."}),
            },
            "optional": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFF,
                                 "tooltip": "Changes the grain pattern. 0 with animated off gives the fixed pattern of the old shader."}),
                "animated": ("BOOLEAN", {"default": True,
                                         "tooltip": "On: every frame gets different grain, like real film. Off: the same pattern on every frame."}),
                "get_name": ("STRING", {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False,
                                         "tooltip": "Register the output as a Set node named from setnode_name."}),
                "setnode_name": ("STRING", {"default": "FilmGrain"}),
            },
        }

    @staticmethod
    def _lattice(cells_x, cells_y):
        """hash2d of the four lattice corners around every pixel -> list of [H, W] int64 tensors."""
        xs = cells_x
        corners = []
        for dy in (0, 1):
            row = _pcg(cells_y + dy)[:, None]
            for dx in (0, 1):
                corners.append(_pcg(((xs + dx)[None, :] + row) & _M))
        return corners

    @staticmethod
    def _gauss(base, salt, offset):
        """toGaussian for a [H, W] base hash and [B, 1, 1] per-frame salt -> [B, H, W] float32."""
        total = None
        for k in range(4):
            h = _pcg((base[None] + salt + (offset + k)) & _M).float()
            total = h if total is None else total.add_(h)
        return total.div_(_MAX).sub_(2.0).mul_(0.7)

    def _noise(self, height, width, size, smooth, salt, channels, device):
        """Grain values [B, C, H, W] (C = 1 for monochrome, 4 = mono + R, G, B)."""
        xs = (torch.arange(width, device=device, dtype=torch.float32) + 0.5) / size
        ys = (torch.arange(height, device=device, dtype=torch.float32) + 0.5) / size
        ix, iy = xs.floor(), ys.floor()
        cx, cy = ix.to(torch.int64), iy.to(torch.int64)
        offsets = (0, 100, 200, 300)[:channels]
        out = []
        if smooth:
            fx, fy = xs - ix, ys - iy
            fx = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
            fy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
            corners = self._lattice(cx, cy)
            fx = fx[None, None, :]
            fy = fy[None, :, None]
            for off in offsets:
                a, b, c, d = (self._gauss(base, salt, off) for base in corners)
                top = a + (b - a) * fx
                bottom = c + (d - c) * fx
                out.append(top + (bottom - top) * fy)
        else:
            base = _pcg((cx[None, :] + _pcg(cy)[:, None]) & _M)
            for off in offsets:
                out.append(self._gauss(base, salt, off))
        return torch.stack(out, 1)

    def run(self, images, amount, size, color, lum_bias, noise_mode,
            seed=0, animated=True, get_name="(none)", auto_set=False, setnode_name="FilmGrain"):
        if float(amount) <= 0.0:
            return (images,)
        count, height, width = images.shape[0], images.shape[1], images.shape[2]
        device = comfy.model_management.get_torch_device()
        size = max(float(size), 0.01)
        color = min(max(float(color), 0.0), 1.0)
        bias = min(max(float(lum_bias), 0.0), 1.0)
        strength = float(amount) * 0.15
        smooth = noise_mode != "grainy"
        channels = 4 if color > 0 else 1
        chunk = int(max(1, min(_MAX_CHUNK, _TARGET_PIXELS // max(1, height * width))))

        out = torch.empty_like(images)
        bar = comfy.utils.ProgressBar(count)
        for start in range(0, count, chunk):
            comfy.model_management.throw_exception_if_processing_interrupted()
            end = min(count, start + chunk)
            frames = images[start:end].to(device=device, dtype=torch.float32)
            salt = torch.tensor([_salt(seed, f, animated) for f in range(start, end)],
                                dtype=torch.int64, device=device).view(-1, 1, 1)
            noise = self._noise(height, width, size, smooth, salt, channels, device)   # [B, C, H, W]
            mono = noise[:, 0:1].movedim(1, -1)                                         # [B, H, W, 1]
            if channels == 4:
                rgb = noise[:, 1:4].movedim(1, -1)
                grain = mono + (rgb - mono) * color
            else:
                grain = mono.expand(-1, -1, -1, 3)
            rgb_in = frames[..., :3]
            if bias > 0:
                luma = rgb_in[..., 0] * _LUMA[0] + rgb_in[..., 1] * _LUMA[1] + rgb_in[..., 2] * _LUMA[2]
                weight = 1.0 + (-luma) * bias                                           # mix(1, 1 - luma, bias)
                grain = grain * weight.unsqueeze(-1)
            frames[..., :3] = (rgb_in + grain * strength).clamp_(0.0, 1.0)
            out[start:end] = frames.to(device=out.device, dtype=out.dtype)
            del frames, noise, grain
            bar.update(end - start)
        return (out,)


NODE_CLASS_MAPPINGS = {
    "TJ_FilmGrain": TJ_FilmGrain,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TJ_FilmGrain": "Film Grain (TJ)",
}
