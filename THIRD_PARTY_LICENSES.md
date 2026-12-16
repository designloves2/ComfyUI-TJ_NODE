# Third-Party Licenses

TJ_NODE 에 통합된 서드파티 코드의 원저작권 고지입니다.
Copyright notices for third-party code integrated into TJ_NODE.

---

## capitan01R — ComfyUI-Krea2T-Enhancer / ComfyUI-Flux2Klein-Enhancer

`Enhanced KSampler (TJ)` (`nodes/sampling/enhanced_ksampler.py`) 의 증폭 로직은
아래 MIT 라이선스 프로젝트에서 유래했습니다.

The enhancement logic in `Enhanced KSampler (TJ)` is derived from these
MIT-licensed projects by **capitan01R**:

- **ComfyUI-Krea2T-Enhancer** — https://github.com/capitan01R/ComfyUI-Krea2T-Enhancer
  (Krea2 `txtfusion` tap-chunk amplification, patcher_extension wrapper)
- **ComfyUI-Flux2Klein-Enhancer** — https://github.com/capitan01R/ComfyUI-Flux2Klein-Enhancer
  (Klein conditioning operations: active scale / per-token whiten / norm equalize /
  per-Qwen3-layer-slice scaling)

```
MIT License

Copyright (c) 2026 capitan01R

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## hzwer — Practical-RIFE / Fannovel16 — ComfyUI-Frame-Interpolation

`Motion Smooth (TJ)` (`nodes/video/motion_smooth.py`) 의 RIFE 4.9 네트워크 구조(추론 경로만)는
Practical-RIFE 를 다시 쓴 것이며, 구조는 ComfyUI-Frame-Interpolation 의 형태를 따릅니다.
가중치(`rife49.pth`)는 포함하지 않으며 사용자가 따로 준비합니다.

The RIFE 4.9 network structure (inference path only) in `Motion Smooth (TJ)` is a rewrite of
Practical-RIFE, following the layout used by ComfyUI-Frame-Interpolation. The weights
(`rife49.pth`) are not included; the user supplies them. Both projects are MIT-licensed:

- **Practical-RIFE** (hzwer) — https://github.com/hzwer/Practical-RIFE
- **ComfyUI-Frame-Interpolation** (Fannovel16) — https://github.com/Fannovel16/ComfyUI-Frame-Interpolation

```
MIT License

Copyright (c) 2021 hzwer

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

```
MIT License

Copyright (c) 2023 Fannovel16

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
