"""
TJ Node — Motion Smooth (TJ)

Keeps the frame count, fps and duration of a clip, and does two things to it:

1. Timing fix. Some clips have frames that sit slightly off their even time slots in a repeating
   pattern (uneven cadence → visible judder). For every frame we measure where it sits between its two
   neighbours (RIFE renders the in-between picture at several moments and the closest one wins), fit a
   repeating pattern per shot, and rebuild only the frames that are off — each one is re-rendered by
   RIFE at the moment it should have been. Frames that are on time are copied through untouched.
2. Motion blur. Every output frame is blended, in linear light, from three pictures taken a little
   before, at and a little after its moment — a short virtual shutter.

Frame-timing analysis idea: the public description of DenoMCP's "motion smooth" tool (a hint of the
principle only; no code was copied). The math here (spacing from per-phase positions, interpolation
weights) is derived independently. Model: RIFE 4.9 from Practical-RIFE by hzwer (MIT,
https://github.com/hzwer/Practical-RIFE); the inference structure follows Fannovel16's
ComfyUI-Frame-Interpolation (MIT). See THIRD_PARTY_LICENSES.md. Weights are not downloaded here.
"""
import glob
import json
import os

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import comfy.model_management
import comfy.utils
import folder_paths

WEIGHTS_NAME = "rife49.pth"
BIG_SIDE = 1440            # frames with a longer edge run RIFE's flow estimation at half scale
ANALYSIS_LONG = 384        # long edge of the pictures used to measure timing
CUT_SIZE = (128, 224)      # thumbnail used for scene-cut detection
CUT_MIN, CUT_SPIKE, CUT_LEAD, CUT_DROP = 24.0, 2.0, 1.4, 3.0   # frame difference on a 0..255 scale
HIST_MIN, HIST_SPIKE = 0.2, 2.0
PROBE = (0.0, 0.25, 0.5, 0.75, 1.0)
MIN_DEPTH = 0.25           # a frame whose match curve is flatter than this (still picture) is skipped
MIN_SHOT, MIN_SAMPLES = 12, 8
PERIODS = (2, 3, 4, 5, 6, 8)
MIN_PER_PHASE = 4
MIN_DEV, MIN_SIG, MAX_RESID = 0.10, 6.0, 0.8
RESID_CLIP = 0.5
MOTION_LOW = 0.02          # pixels that change less than this between neighbouring frames stay exactly as they are
MOTION_HIGH = 0.08         # ... and get the full blur once they change by this much
MIN_SHIFT = 0.10           # a frame off its slot by less than this is left alone
SHUTTER = 1 / 6            # blur at strength 1: samples this far (in frames) before and after the frame; strength above 1 lengthens it, up to 1/2


# ── RIFE 4.9 network (inference only) ───────────────────────────────────────────────────────

class _ResConv(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.conv = nn.Conv2d(c, c, 3, 1, 1, dilation=1, groups=1)
        self.beta = nn.Parameter(torch.ones((1, c, 1, 1)), requires_grad=True)
        self.relu = nn.LeakyReLU(0.2, True)

    def forward(self, x):
        return self.relu(self.conv(x) * self.beta + x)


def _conv(i, o, k=3, s=1, p=1):
    return nn.Sequential(nn.Conv2d(i, o, k, s, p, dilation=1, bias=True), nn.LeakyReLU(0.2, True))


class _IFBlock(nn.Module):
    def __init__(self, in_planes, c):
        super().__init__()
        self.conv0 = nn.Sequential(_conv(in_planes, c // 2, 3, 2, 1), _conv(c // 2, c, 3, 2, 1))
        self.convblock = nn.Sequential(*[_ResConv(c) for _ in range(8)])
        self.lastconv = nn.Sequential(nn.ConvTranspose2d(c, 4 * 6, 4, 2, 1), nn.PixelShuffle(2))

    def forward(self, x, flow=None, scale=1):
        x = F.interpolate(x, scale_factor=1.0 / scale, mode="bilinear", align_corners=False)
        if flow is not None:
            flow = F.interpolate(flow, scale_factor=1.0 / scale, mode="bilinear", align_corners=False) / scale
            x = torch.cat((x, flow), 1)
        tmp = self.lastconv(self.convblock(self.conv0(x)))
        tmp = F.interpolate(tmp, scale_factor=scale, mode="bilinear", align_corners=False)
        return tmp[:, :4] * scale, tmp[:, 4:5]


def _warp(image, flow):
    n, _, h, w = flow.shape
    horizontal = torch.linspace(-1.0, 1.0, w, device=flow.device, dtype=flow.dtype).view(1, 1, 1, w).expand(n, -1, h, -1)
    vertical = torch.linspace(-1.0, 1.0, h, device=flow.device, dtype=flow.dtype).view(1, 1, h, 1).expand(n, -1, -1, w)
    grid = torch.cat([horizontal, vertical], 1)
    flow = torch.cat([flow[:, 0:1] / ((w - 1.0) / 2.0), flow[:, 1:2] / ((h - 1.0) / 2.0)], 1)
    return F.grid_sample(image, (grid + flow).permute(0, 2, 3, 1), mode="bilinear", padding_mode="border", align_corners=True)


class _IFNet49(nn.Module):
    def __init__(self):
        super().__init__()
        self.block0 = _IFBlock(7 + 8, 192)
        self.block1 = _IFBlock(8 + 4 + 8, 128)
        self.block2 = _IFBlock(8 + 4 + 8, 96)
        self.block3 = _IFBlock(8 + 4 + 8, 64)
        self.encode = nn.Sequential(nn.Conv2d(3, 16, 3, 2, 1), nn.ConvTranspose2d(16, 4, 4, 2, 1))

    @torch.no_grad()
    def forward(self, img0, img1, timestep=0.5, scales=(8, 4, 2, 1)):
        img0, img1 = img0.clamp(0, 1), img1.clamp(0, 1)
        _, _, h, w = img0.shape
        ph, pw = ((h - 1) // 64 + 1) * 64, ((w - 1) // 64 + 1) * 64
        pad = (0, pw - w, 0, ph - h)
        img0, img1 = F.pad(img0, pad), F.pad(img1, pad)
        t = torch.full_like(img0[:, :1], float(timestep))
        f0, f1 = self.encode(img0), self.encode(img1)
        warped0, warped1, flow, mask = img0, img1, None, None
        for i, block in enumerate((self.block0, self.block1, self.block2, self.block3)):
            if flow is None:
                flow, mask = block(torch.cat((img0, img1, f0, f1, t), 1), None, scale=scales[i])
            else:
                fd, mask = block(torch.cat((warped0, warped1, _warp(f0, flow[:, :2]), _warp(f1, flow[:, 2:4]), t, mask), 1),
                                 flow, scale=scales[i])
                flow = flow + fd
            warped0, warped1 = _warp(img0, flow[:, :2]), _warp(img1, flow[:, 2:4])
        mask = torch.sigmoid(mask)
        return (warped0 * mask + warped1 * (1 - mask))[:, :, :h, :w]


# ── model loading ───────────────────────────────────────────────────────────────────────────

_cache = {}


def _find_weights():
    """rife49.pth in models/rife, in this pack's models folder, or in a ComfyUI-Frame-Interpolation install."""
    pack_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    custom_nodes = os.path.dirname(pack_root)
    candidates = [os.path.join(folder_paths.models_dir, "rife", WEIGHTS_NAME), os.path.join(pack_root, "models", WEIGHTS_NAME)]
    candidates += glob.glob(os.path.join(custom_nodes, "*", "ckpts", "rife", WEIGHTS_NAME))
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(f"{WEIGHTS_NAME} not found. Put the RIFE 4.9 weights (Practical-RIFE, MIT) in ComfyUI/models/rife/, "
                            f"or install ComfyUI-Frame-Interpolation, which keeps them in ckpts/rife/.")


def _load_model(device):
    path = _find_weights()
    key = (path, str(device))
    if key not in _cache:
        _cache.clear()
        state = torch.load(path, map_location="cpu", weights_only=False)
        state = {k.replace("module.", "", 1): v for k, v in state.items() if "attn_mask" not in k and "HW" not in k}
        model = _IFNet49()
        model.load_state_dict(state)
        _cache[key] = model.eval().to(device)
        print(f"[TJ_MotionSmooth] loaded {path}")
    return _cache[key]


# ── timing analysis ─────────────────────────────────────────────────────────────────────────

def _unlike(a, b):
    """Mean absolute difference of two [1,3,H,W] pictures on 0..255, each with its per-channel screen mean removed
    (a brightness change of the whole picture is not a timing difference)."""
    a = a - a.mean((2, 3), keepdim=True)
    b = b - b.mean((2, 3), keepdim=True)
    return float((a - b).abs().mean()) * 255.0


def _position(errors):
    """Moment (0..1) between the two neighbours at which the middle frame looks most like the interpolation."""
    k = int(np.argmin(errors))
    step = PROBE[1] - PROBE[0]
    if k == 0 or k == len(PROBE) - 1:
        return PROBE[k]
    left, mid, right = errors[k - 1], errors[k], errors[k + 1]
    if left >= right:   # the minimum lies between PROBE[k] and PROBE[k + 1]; slope from the steeper side
        slope = (left - mid) / step
        return float(np.clip((PROBE[k] + PROBE[k + 1]) / 2 - (right - mid) / (2 * slope), PROBE[k], PROBE[k + 1])) if slope > 0 else PROBE[k]
    slope = (right - mid) / step
    return float(np.clip((PROBE[k - 1] + PROBE[k]) / 2 + (left - mid) / (2 * slope), PROBE[k - 1], PROBE[k])) if slope > 0 else PROBE[k]


def _find_cuts(diff, hist):
    """Frame indices that start a new shot, from spikes in the frame difference and in the colour histogram."""
    def peak(x, i, offsets):
        values = [x[i + o] for o in offsets if 0 <= i + o < len(x)]
        return max(values) if values else 0.0
    found = set()
    for i in range(len(diff)):
        before, after = peak(diff, i, (-2, -1)), peak(diff, i, (1, 2))
        v = diff[i]
        jump = v > CUT_MIN and (v > CUT_SPIKE * max(before, after) or (v > CUT_LEAD * before and v > CUT_DROP * after)
                                or (v > CUT_LEAD * after and v > CUT_DROP * before))
        h = hist[i]
        colour = h > HIST_MIN and h > HIST_SPIKE * max(peak(hist, i, (-2, -1)), peak(hist, i, (1, 2)))
        if jump or colour:
            found.add(i + 1)
    return sorted(found)


def _fit_period(share, index, period):
    """Per-slot timing offsets for one repeating period, or None when it cannot be fitted.

    share[n] is where frame index[n] sits between its neighbours (0.5 = exactly in the middle). With slot gaps u_j
    (time from slot j to j+1, summing to the period), a frame in slot q has share u_{q-1} / (u_{q-1} + u_q).
    """
    index, share = np.asarray(index), np.asarray(share, dtype=float)
    groups = [np.where(index % period == q)[0] for q in range(period)]
    if any(len(g) < MIN_PER_PHASE for g in groups):
        return None
    slot_share = np.array([np.median(share[g]) for g in groups])
    residual = np.abs(share - slot_share[index % period])
    overall = np.median(share)
    clipped = lambda x: float(np.mean(np.minimum(x, RESID_CLIP)))
    v, v0 = clipped(residual), clipped(np.abs(share - overall))
    sigma = [1.4826 * np.median(residual[g]) for g in groups]
    significance = max(abs(slot_share[q] - overall) * np.sqrt(len(groups[q])) / max(sigma[q], 0.01) for q in range(period))
    rows = np.zeros((period + 1, period))
    for q in range(period):
        c = min(1.0, max(0.0, slot_share[q]))
        rows[q, (q - 1) % period] += 1 - c
        rows[q, q] -= c
    rows[period, :] = 1.0
    rhs = np.zeros(period + 1)
    rhs[period] = period
    singular = np.linalg.svd(rows, compute_uv=False)
    if singular[-1] < 0.05 * singular[0]:
        return None
    gaps = np.maximum(np.linalg.lstsq(rows, rhs, rcond=None)[0], 0)
    gaps = gaps * period / max(gaps.sum(), 1e-9)
    times = np.concatenate([[0.0], np.cumsum(gaps)[:-1]]) - np.arange(period)   # how far each slot's frame sits from its even time
    candidates = np.sort(times)
    low, high = candidates[period >> 1], candidates[(period - 1) >> 1]
    count = lambda o: int(np.sum(np.abs(times - o) >= MIN_SHIFT))
    offsets = times - (high if count(high) < count(low) else low)   # shift so that as many slots as possible are exactly on time
    spread = float(np.abs(offsets).max())
    se_scale = 1.2533 * 1.4826 * np.median(residual)
    return {"period": period, "slot_share": slot_share, "offsets": offsets, "spread": spread, "significance": float(significance),
            "v": v, "v0": v0, "se": [se_scale / np.sqrt(len(g)) for g in groups],
            "ok": spread >= MIN_DEV and significance >= MIN_SIG and v <= MAX_RESID * v0}


def _explains(small, big):
    """A shorter period explains a longer one when slots that differ by the shorter period share the same position."""
    p, big_p = small["period"], big["period"]
    for k in range(big_p):
        for k2 in range(k + p, big_p, p):
            if abs(big["slot_share"][k] - big["slot_share"][k2]) > max(0.05, 3.0 * np.hypot(big["se"][k], big["se"][k2])):
                return False
    return True


def _shot_plan(share, a, b):
    """For frames [a, b): {frame: (first source, second source, alpha)} for frames to re-render, and a short report."""
    info = {"start": a, "end": b}
    if b - a < MIN_SHOT:
        return {}, dict(info, rule="short")
    index = [i for i in range(a + 1, b - 1) if np.isfinite(share[i])]
    if len(index) < MIN_SAMPLES:
        return {}, dict(info, rule="static")
    values = [share[i] for i in index]
    fits = [f for f in (_fit_period(values, index, p) for p in PERIODS) if f]
    good = [f for f in fits if f["ok"]]
    if not good:
        return {}, dict(info, rule="regular")
    best = min(good, key=lambda f: f["v"])
    fit = next((g for g in fits if best["period"] % g["period"] == 0 and _explains(g, best)), best)
    if not fit["ok"]:
        return {}, dict(info, rule="regular")
    period, offsets = fit["period"], fit["offsets"]
    plan = {}
    for i in range(a + 1, b - 1):
        q = i % period
        if abs(offsets[q]) < MIN_SHIFT:
            continue
        if offsets[q] > 0:    # the frame is late: the right moment lies between the previous frame and this one
            prev = offsets[(q - 1) % period]
            num, den, pair = 1 - prev, 1 + offsets[q] - prev, (i - 1, i)
        else:                 # the frame is early: between this frame and the next one
            nxt = offsets[(q + 1) % period]
            num, den, pair = -offsets[q], 1 + nxt - offsets[q], (i, i + 1)
        if 0 < num < den:
            plan[i] = (pair[0], pair[1], num / den)
    shifts = {int(q): round(float(offsets[q]), 3) for q in range(period) if abs(offsets[q]) >= MIN_SHIFT}
    return plan, dict(info, rule="cadence", period=period, slot_offsets=shifts, moved=len(plan))


# ── colour ──────────────────────────────────────────────────────────────────────────────────

def _to_linear(x):
    return torch.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055).clamp(min=0) ** 2.4)


def _to_srgb(x):
    x = x.clamp(0, 1)
    return torch.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


# ── node ────────────────────────────────────────────────────────────────────────────────────

class TJ_MotionSmooth:
    CATEGORY = " ✨ TJ_Node/Video"
    FUNCTION = "run"
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("images", "report")
    DESCRIPTION = (
        "Smooths a clip without changing its frame count, fps or length. Frames that sit off their even time slots "
        "in a repeating pattern are re-rendered at the right moment (RIFE 4.9); frames that are on time are kept. "
        "motion_blur then blends every frame, in linear light, from short before/at/after samples."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "fix_timing": ("BOOLEAN", {"default": True,
                                           "tooltip": "Find frames that sit off their even time slots (repeating pattern, per shot) and re-render only those."}),
                "motion_blur": ("BOOLEAN", {"default": True,
                                            "tooltip": "Blend every frame from three moments around it (a short virtual shutter). Costs about 3x time."}),
                "blur_strength": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 3.0, "step": 0.1,
                                            "tooltip": "0 to 1 mixes the blur in (0 = sharp original, 1 = full blur). Above 1 the virtual shutter gets longer: 1.0 samples 1/6 of a frame before and after each frame, 3.0 = half a frame (strongest)."}),
            },
            "optional": {
                "get_name": ("STRING", {"default": "(none)"}),
                "auto_set": ("BOOLEAN", {"default": False,
                                         "tooltip": "Register the outputs as Set nodes named from setnode_name."}),
                "setnode_name": ("STRING", {"default": "MotionSmooth"}),
            },
        }

    @staticmethod
    def _shrink(frames, long_edge, device):
        """[B,H,W,C] -> [B,3,h,w] on the device, long edge at most long_edge."""
        out = []
        for start in range(0, frames.shape[0], 16):
            chunk = frames[start:start + 16, ..., :3].movedim(-1, 1).to(device)
            h, w = chunk.shape[2], chunk.shape[3]
            scale = long_edge / max(h, w)
            if scale < 1:
                chunk = F.interpolate(chunk, size=(max(8, round(h * scale)), max(8, round(w * scale))), mode="area")
            out.append(chunk)
        return torch.cat(out, 0)

    def _analyze(self, rgb, model, device):
        count = rgb.shape[0]
        cut = torch.cat([F.interpolate(rgb[s:s + 16, ..., :3].movedim(-1, 1).to(device), size=CUT_SIZE, mode="area")
                         for s in range(0, count, 16)], 0) * 255.0
        diff = [float((cut[i + 1] - cut[i]).abs().mean()) for i in range(count - 1)]
        bins = lambda x: torch.stack([torch.histc(x[c], bins=16, min=0, max=256) for c in range(3)]) / x[0].numel()
        hists = [bins(cut[i]) for i in range(count)]
        hist = [float((hists[i + 1] - hists[i]).abs().sum()) / 6 for i in range(count - 1)]
        bounds = [0] + [c for c in _find_cuts(diff, hist) if 0 < c < count] + [count]
        small = self._shrink(rgb, ANALYSIS_LONG, device)
        scales = (8, 4, 2, 1)
        cut_starts = set(bounds)
        share = [float("nan")] * count
        bar = comfy.utils.ProgressBar(count)
        for i in range(1, count - 1):
            comfy.model_management.throw_exception_if_processing_interrupted()
            bar.update(1)
            if i in cut_starts or (i + 1) in cut_starts:
                continue
            prev, cur, nxt = small[i - 1:i], small[i:i + 1], small[i + 1:i + 2]
            errors = [_unlike(prev, cur)]
            for t in PROBE[1:4]:
                errors.append(_unlike(model(prev, nxt, timestep=t, scales=scales), cur))
            errors.append(_unlike(nxt, cur))
            if max(errors[0], errors[4]) - min(errors) >= MIN_DEPTH:
                share[i] = _position(errors)
        return bounds, share

    def run(self, images, fix_timing, motion_blur, blur_strength=1.0, get_name="(none)", auto_set=False, setnode_name="MotionSmooth"):
        count = int(images.shape[0])
        motion_blur = bool(motion_blur) and float(blur_strength) > 0
        amount = min(1.0, float(blur_strength))                 # share of the blurred picture in the result
        reach = min(0.5, SHUTTER * max(1.0, float(blur_strength)))   # how far, in frames, the blur samples sit from the frame
        if count < 3 or not (fix_timing or motion_blur):
            return (images, json.dumps({"frames": count, "note": "nothing to do"}))
        device = comfy.model_management.get_torch_device()
        model = _load_model(device)
        rgb = images[..., :3]
        height, width = int(images.shape[1]), int(images.shape[2])
        scales = (16, 8, 4, 2) if max(height, width) > BIG_SIDE else (8, 4, 2, 1)

        bounds, share = self._analyze(rgb, model, device)
        plan, shots = {}, []
        for a, b in zip(bounds[:-1], bounds[1:]):
            if fix_timing:
                shot_plan, info = _shot_plan(share, a, b)
                plan.update(shot_plan)
            else:
                info = {"start": a, "end": b, "rule": "timing fix off"}
            shots.append(info)
        shot_of = {}
        for n, (a, b) in enumerate(zip(bounds[:-1], bounds[1:])):
            for i in range(a, b):
                shot_of[i] = n

        def load(i):
            return rgb[i:i + 1].movedim(-1, 1).to(device)

        def render(a, b, t):
            return model(load(a), load(b), timestep=t, scales=scales)

        corrected_cache = {}

        def corrected(i):
            if i not in corrected_cache:
                if i in plan:
                    a, b, alpha = plan[i]
                    corrected_cache[i] = render(a, b, alpha)
                else:
                    corrected_cache[i] = load(i)
            return corrected_cache[i]

        out = []
        bar = comfy.utils.ProgressBar(count)
        for i in range(count):
            comfy.model_management.throw_exception_if_processing_interrupted()
            cur = corrected(i)
            if motion_blur:
                has_prev = i > 0 and shot_of[i - 1] == shot_of[i]
                has_next = i < count - 1 and shot_of[i + 1] == shot_of[i]
                before = model(corrected(i - 1), cur, timestep=1 - reach, scales=scales) if has_prev else cur
                after = model(cur, corrected(i + 1), timestep=reach, scales=scales) if has_next else cur
                lin = _to_linear(cur)
                # like a 180 degree shutter: only what moves is smeared, still areas keep the original pixels
                moved = torch.zeros_like(cur[:, :1])
                if has_prev:
                    moved = torch.maximum(moved, (cur - corrected(i - 1)).abs().amax(1, keepdim=True))
                if has_next:
                    moved = torch.maximum(moved, (cur - corrected(i + 1)).abs().amax(1, keepdim=True))
                moved = F.avg_pool2d(F.max_pool2d(moved, 5, 1, 2), 9, 1, 4)   # widen to cover edges and ignore single noisy pixels
                weight = ((moved - MOTION_LOW) / (MOTION_HIGH - MOTION_LOW)).clamp(0, 1)
                frame = _to_srgb(lin + amount * weight * ((lin + _to_linear(before) + _to_linear(after)) / 3.0 - lin))
            else:
                frame = cur
            frame = frame.clamp(0, 1).movedim(1, -1)[0].cpu().to(images.dtype)
            if images.shape[-1] > 3:
                frame = torch.cat([frame, images[i, ..., 3:]], -1)
            out.append(frame)
            corrected_cache.pop(i - 1, None)
            bar.update(1)
        report = json.dumps({"frames": count, "shots": shots, "re_rendered": sorted(plan)}, ensure_ascii=False)
        print(f"[TJ_MotionSmooth] {count} frames, {len(plan)} re-rendered, {len(shots)} shot(s)")
        return (torch.stack(out, 0), report)


NODE_CLASS_MAPPINGS = {
    "TJ_MotionSmooth": TJ_MotionSmooth,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TJ_MotionSmooth": "Motion Smooth (TJ)",
}
