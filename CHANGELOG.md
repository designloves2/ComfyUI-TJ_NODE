# CHANGELOG

이 프로젝트의 주요 변경 사항을 기록합니다.
(Keep a Changelog 형식 / 날짜: YYYY-MM-DD)
---
## [Unreleased]

---
## [2.46.0] - 2027-01-01

### [Added]
- **LLM Chat (TJ)**: new node - a chat window for LLM (TJ). Connect the `text` output of LLM (TJ) to it with one wire (or by name with `get_name`); the model, system prompt and images are those of LLM (TJ). It remembers the conversation, and every message runs only the chat and its LLM. Answers from Open Router, Connect Custom and GGUF appear while they are written; Stop, Regenerate, Copy and Reset are in the panel. While a chat is connected, its messages are used instead of the `prompt` box. The conversation is saved in the workflow: press `Reset` before you share the file. / 새 노드: LLM (TJ)에 붙이는 채팅창입니다. LLM (TJ)의 `text` 출력을 선 하나로(또는 `get_name`으로 무선) 연결하면 됩니다. 모델, 시스템 프롬프트, 이미지는 LLM (TJ)의 것을 씁니다. 이전 대화를 기억하고, 메시지를 보낼 때 채팅과 연결된 LLM만 실행됩니다. 답은 쓰는 동안 바로 보입니다(TextGenerate 제외). 채팅이 연결되어 있고 대화가 있으면 `prompt` 칸 대신 채팅 메시지를 보냅니다. 대화는 워크플로우에 저장되니 파일을 공유하기 전에 `Reset`을 누르세요.
- **Local LLM idle mode**: a message of LLM Chat (TJ) no longer unloads the local LLM, so a conversation does not wait for the model each time. / LLM Chat (TJ)의 메시지를 보낼 때는 로컬 LLM을 내리지 않아, 대화할 때마다 모델이 올라오기를 기다리지 않습니다.

### [Fixed]
- **LLM (TJ)**: a new node no longer has a large blank space at the bottom; the height also follows when image slots are removed. / 새로 추가한 노드 아래에 큰 빈칸이 생기던 문제를 고쳤습니다. 이미지 칸이 줄어들 때도 높이가 맞춰집니다.
- **Local LLM idle mode**: its line at the bottom no longer covers the LLM speed lines of ONE STUDIO when several are shown. / 하단 상태 줄이 ONE STUDIO의 LLM 속도 줄 여러 개와 겹치지 않습니다.

---
## [2.45.0] - 2027-01-01

### [Added]
- **LLM (TJ), Scene Maker (TJ)**: new input `reasoning_effort` for Open Router and Connect Custom - how much the model thinks before it answers. The list shows the levels of the chosen model when the server tells them (Basalt, Open Router), for example `none / low / high / xhigh` for Qwen4 on Basalt. The default `(model default)` sends nothing new, so older workflows behave as before. / Open Router와 Connect Custom에서 추론 단계를 고르는 `reasoning_effort` 입력 추가. 서버가 알려 주면 고른 모델의 단계만 목록에 나옵니다. 기본값은 예전과 같습니다.
- **LLM (TJ), Scene Maker (TJ)**: the API key of Basalt is found by itself when its key file is set in Local LLM idle mode or in STUDIO ONE, so it need not be typed again. / Local LLM idle mode나 STUDIO ONE에 Basalt 키 파일이 지정돼 있으면 키를 다시 입력하지 않아도 됩니다.
- **Scene Maker (TJ)**: with a chosen thinking level each step gets extra tokens for thinking (its own limits are small and fixed). / 추론 단계를 고르면 단계마다 생각용 토큰을 더 줍니다.

### [Fixed]
- **Local LLM idle mode**: Basalt is now unloaded instead of paused, so other programs (for example OpenCode) can wake it while ComfyUI works. Before, their requests were refused with HTTP 503 until the mode loaded it again. If another program wakes it during a job, both share the VRAM. / Basalt를 일시정지하지 않고 모델만 내립니다. ComfyUI가 작업하는 동안에도 다른 앱이 Basalt를 깨워 쓸 수 있습니다. 그때는 VRAM을 함께 씁니다.
- **Scene Maker (TJ)** with Local LLM idle mode: the local LLM's model is loaded once per run, not for each of its up to 6 calls (about 30 s less per call with Basalt). / Local LLM idle mode에서 Scene Maker가 LLM을 부를 때마다 모델을 다시 올리지 않고 한 번만 올립니다.

### [Changed]
- With ComfyUI-TJ_NODE_STUDIO_ONE, v1.102.7 or newer of that pack is recommended: older versions still pause Basalt, which blocks other programs meanwhile. / ComfyUI-TJ_NODE_STUDIO_ONE과 함께 쓰면 그 팩은 v1.102.7 이상을 권장합니다. 그보다 낮으면 스튜디오 노드가 Basalt를 일시정지해 그동안 다른 앱이 쓰지 못합니다.
- Open Router / Connect Custom: a model that used all of `max_tokens` before it began to answer now gives an error that says so, and a request may take up to 10 minutes (was 3). / 생각하느라 `max_tokens`를 다 쓰면 이유를 알려 주는 오류가 나오고, 요청 대기 시간이 3분에서 10분으로 늘었습니다.

---
## [2.44.0] - 2027-01-01

### [Security]
- **Shortcut Launcher (TJ)**: a web page could make this PC open local files or programs through DNS rebinding while ComfyUI was running. The route now only answers a page opened as `127.0.0.1` / `localhost` on the PC itself and needs a header only our page sends. The unused route `/tj/shortcut/browse` is removed. / 악성 웹페이지가 DNS rebinding으로 PC의 파일·프로그램을 열게 할 수 있던 문제 수정. 이제 그 PC에서 `127.0.0.1`/`localhost`로 연 화면에서만 동작.
- **LLM (TJ), Scene Maker (TJ)**: the saved OpenRouter key was sent to any address that merely contained `openrouter.ai` (for example a look-alike in a shared workflow). It now goes to the host `openrouter.ai` only. / 주소에 `openrouter.ai`라는 글자만 있어도 저장된 OpenRouter 키를 보내던 문제 수정. 정확히 그 호스트일 때만 보냄.
- LLM, PromptDB, Asset Library, Video Grid Comparer and Image Folder Loader routes use the same stricter check (`core/local_guard.py`). / LLM, PromptDB, 에셋 라이브러리, Video Grid Comparer, Image Folder Loader 라우트도 같은 검사를 사용.

### [Changed]
- ComfyUI opened through a tunnel or another domain name: these functions now need that address in `"allowed_origins"` of `<ComfyUI user folder>/tj_reflib.json`, for example `{"allowed_origins": ["https://comfy.example.com"]}`. The error message shows the exact file and address. Shortcut Launcher does not work through a tunnel. / 터널이나 다른 도메인으로 ComfyUI를 열면 위 기능들은 그 주소를 `tj_reflib.json`의 `"allowed_origins"`에 넣어야 동작(오류 문구에 파일과 주소 표시). Shortcut Launcher는 터널로는 동작하지 않음.

---
## [2.43.0] - 2027-01-01

### [Added]
- Local LLM idle mode (Settings > TJ_NODE, default off): right before every queued job a model loaded in Basalt, LM Studio (0.4+) or Ollama on this PC is unloaded, and 1 minute after the queue has finished it is loaded again. Nothing is done when no model is loaded; an answer that is being written is finished first. LLM (TJ), Scene Maker (TJ) and Ollama LLM Loader (TJ) can still use that server inside a workflow. A line at the bottom center of the page shows the state (unloading, waiting, loading again in N s, loading). / 로컬 LLM 유휴 모드(설정 > TJ_NODE, 기본 꺼짐): 큐 작업이 실행되기 직전에 이 PC의 Basalt, LM Studio(0.4 이상), Ollama에 로드된 모델을 내리고, 큐가 끝나고 1분 뒤 다시 올림. 로드된 모델이 없으면 아무것도 하지 않고, 답변 중이면 끝난 뒤 시작. 상태(내리는 중, 대기, 다시 올리기까지 남은 시간, 올리는 중)는 화면 하단 가운데 한 줄로 표시.
- With ComfyUI-TJ_NODE_STUDIO_ONE, this mode needs v1.102.5 or newer of that pack. / ComfyUI-TJ_NODE_STUDIO_ONE과 함께 쓰려면 그 팩은 v1.102.5 이상이어야 함.

---
## [2.42.0] - 2026-12-23

### [Added]
- LLM (TJ), GGUF backend: `disable_thinking` (default **on**), `reasoning_budget` (-1 = no limit), `repeat_penalty`, `present_penalty`, `top_p`, `top_k`. The other defaults are what llama.cpp already used. / GGUF 백엔드에 생각 끄기(기본 켜짐), 생각 토큰 한도, 반복·등장 억제, top_p, top_k 추가. 나머지 기본값은 기존 동작과 같음.

### [Changed]
- LLM (TJ), GGUF: models with a thinking switch no longer think by default, also in workflows saved before this version. Turn `disable_thinking` off to get the old behavior. / 생각 스위치가 있는 모델은 이제 기본으로 생각하지 않음(예전 워크플로우 포함). 예전처럼 쓰려면 `disable_thinking`을 끄면 됨.

### [Fixed]
- LLM (TJ), GGUF: `strip_thinking` left the thinking text of Qwen4 in the answer, because its `</think>` is a control token that is not printed. / Qwen4의 생각 문장이 답에 남던 문제 수정.
- LLM (TJ): in workflows saved without named widget values, the last empty value could land in a newer input. / 위젯 이름이 저장되지 않은 예전 워크플로우에서 빈 값이 새 입력에 들어갈 수 있던 문제 수정.

---
## [2.41.0] - 2026-12-17

### [Added]
- Image Folder Loader (TJ): runs the images of a folder one by one in name order (1, 2, 10). Set `folder`, optionally `start_at` / `end_at` (0 = to the last image), press **Start**: the workflow runs once per image and stops by itself at the end; **Stop** ends it. Shows the image count on the node. `include_subfolders` (default off) also reads sub-folders, `subfolder_depth` (1-20, default 1 = the direct sub-folders) sets how many levels down. Outputs `image`, `mask`, `filename`, `current_index`, `total_count`; each image keeps its own size.
- Image Folder Loader (TJ): 폴더의 이미지를 이름순으로 하나씩 실행. `folder`, `start_at`/`end_at`(0=끝까지) 설정 후 Start 를 누르면 이미지마다 한 번씩 돌고 끝에서 자동 정지, Stop 으로 중단. 노드에 이미지 수 표시. `include_subfolders`(기본 꺼짐)로 하위 폴더 포함, `subfolder_depth`(1~20, 기본 1)로 내려갈 단계 수 설정.

---
## [2.40.0] - 2026-12-17

### [Added]
- Film Grain (TJ): film grain with torch maths only, on the GPU, a few frames at a time. Built to replace ComfyUI's GLSLShader for grain, which copies every frame to the CPU as float32 and reads back four full-size RGBA outputs per frame (about +3.9 GB of server RAM for 24 frames of 1920x1088, growing linearly). 240 frames of 1920x1088 take about 12-17 s and about 5.5 GB more RAM (the output tensor). Same noise as the Studio grain shader (PCG hash, quintic `smooth` or `grainy`, `amount` 0.15 scale, `color`, `lum_bias`); `animated` (default on) gives every frame its own grain, off with `seed` 0 gives the old fixed pattern. `amount` 0 returns the input unchanged; an alpha channel is kept as it is. / ComfyUI GLSLShader 대신 쓰는 GPU 필름 그레인(torch 연산만, 프레임을 몇 장씩 나눠 처리). 240프레임 1920x1088이 약 12~17초, 추가 RAM은 출력 크기만큼(약 5.5GB). 스튜디오 그레인 셰이더와 같은 노이즈, `animated`(기본 켬)는 프레임마다 다른 그레인.

---
## [2.39.0] - 2026-12-16

### [Added]
- Motion Smooth (TJ): keeps the frame count, resolution, fps and length. It finds frames that are off their time slot per scene and re-renders only those with RIFE 4.9, then adds motion blur only where things move (like a 180 degree shutter); still areas keep their original pixels. `blur_strength` 0-3 (default 1.0, 0 = no blur). Needs `rife49.pth` (searched in `models/rife/`, the pack's `models/`, and `custom_nodes/*/ckpts/rife/`). / 프레임 수·해상도·fps·길이를 그대로 두고, 장면마다 타이밍이 어긋난 프레임만 RIFE 4.9로 다시 만든 뒤 움직이는 곳에만 모션 블러를 더합니다(180° 셔터처럼, 움직임 없는 곳은 원본 픽셀 유지). `blur_strength` 0~3(기본 1.0, 0이면 블러 없음). `rife49.pth` 필요.

### [Fixed]
- LLM (TJ): a blank margin was left at the bottom of the node after loading a workflow, because the unused backend widgets were hidden after the height was fitted. The node now fits again after hiding them. / 워크플로우를 불러온 뒤 노드 하단에 빈 공간이 남던 문제 수정(안 쓰는 백엔드 위젯을 숨긴 뒤 높이를 다시 맞춤).

### [Docs]
- Qwen4-35B-A3B (QUASAR, architecture `qwen4exp`) needs `llama-cpp-python` 0.4.10 or newer (bundles a llama.cpp that knows the `qwen4` tokenizer); 0.4.7 fails with `unknown pre-tokenizer type: 'qwen4'`. Tested in LLM (TJ) with IQ2_S: about 96 tok/s, image input and the `Minimax H3 (Video)` format work. Build steps are in `LLAMA_GPU_SETUP.md`. / Qwen4 모델은 `llama-cpp-python` 0.4.10 이상이 필요합니다(0.4.7은 토크나이저 오류). LLM (TJ)에서 IQ2_S 시험: 약 96 tok/s, 이미지 입력과 H3 영상 형식 정상.

---
## [2.38.0] - 2026-12-15

### [Added]
- Multi Image Loader (TJ): `scale_method` `Pad` keeps the whole image and fills the rest with `pad_color` (full palette or hex code). / 잘리지 않게 여백을 채우는 `Pad`와 여백 색상 `pad_color`(전체 색 팔레트 / 헥사코드 입력).
- LLM (TJ): image slots grow as you connect them (`images`, `image_2` … `image_16`). Every image goes in one request at its own size, in slot order. / 이미지 슬롯이 연결할 때마다 늘어나고, 크기가 달라도 잘리지 않고 한 번에 전송.

### [Changed]
- LLM (TJ) / Scene Maker (TJ): `max_image_px` (long side, default 1024, 0 = original) now also applies to GGUF and ComfyUI TextGenerate. / 긴 변 제한이 로컬 백엔드에도 적용.

### [Fixed]
- LLM (TJ): Open Router / Custom showed `finish=stop` even when the answer was cut off; the server's reason (e.g. `length`) is shown now. / 종료 사유를 서버 값으로 표시.

---
## [2.37.0] - 2026-12-14

### [Fixed]
- Krea2 / LTX-2.5 GGUF loaders no longer flood the log with `[transformers] Accessing ...` warnings while looking for ComfyUI-GGUF. / GGUF 로더가 transformers 경고를 수백 줄 출력하던 문제 수정.
- LLM (TJ): an Open Router error now shows the provider name and its own reason, not only `Provider returned error`. / Open Router 오류에 업체 이름과 실제 사유를 표시.

---
## [2.36.0] - 2026-12-05

### [Added]
- Camera Control (TJ): `show_values` switch (off by default) adds `(turned N° clockwise / counter-clockwise)`, `(elevation N°)` and `(distance N/10)` to the camera sentence. / 켜면 카메라 문장에 각도와 거리 수치를 괄호로 추가(기본 꺼짐).

### [Changed]
- Camera Control (TJ): the H readout and the Subject list count 0-180° clockwise (CW) or counter-clockwise (CCW), seen from above. Saved values are unchanged. / 방향 각도를 시계(CW)·반시계(CCW) 0~180°로 표시.

---
## [2.35.0] - 2026-12-05

### [Changed]
- Camera Control (TJ): all text on the node is English. / 노드 안 글자를 모두 영어로.
- Camera Control (TJ): same panel as ONE STUDIO: the teal arc and V set the angle, a new orange bar and Y set the camera height. Changing the height keeps the chosen angle (it returns when the height allows it). The prompt box scrolls. / 하늘색 호는 앵글, 주황 세로 바는 높이. 높이를 바꿔도 고른 앵글 유지.

---
## [2.34.0] - 2026-12-05

### [Fixed]
- Camera Control (TJ): left and right were reversed in the view phrases; swapped. The panel's dropdown names match. / 방향 문구의 왼쪽·오른쪽이 반대여서 서로 바꿨고, 패널 드롭다운 이름도 맞춤.

---
## [2.33.0] - 2026-12-05

### [Changed]
- Camera Control (TJ): the view phrases name the side first (`a right front three-quarter view, facing toward screen-right`, `a left side profile view, ...`). / 방향 문구에 left/right를 명확히 넣음.

---
## [2.32.0] - 2026-12-05

### [Added]
- Camera Control (TJ): a 3D panel that turns camera azimuth / height / angle / distance / framing / lens / focus into an English camera prompt. The 3D scene and controls are those of ONE STUDIO's ANGLE panel (drag the ring / arc / rod). The optional image is only passed through and shown on the board in the middle. Phrases: `nodes/utility/data/camera_phrases.json`. / 3D 패널로 카메라 프롬프트를 만드는 노드.
- LLM (TJ): `camera_info` input. Its text is added after the user prompt and sent as one user message, with any `model_format`. / 카메라 문구를 사용자 프롬프트와 묶어 보냄.

---
## [2.31.0] - 2026-12-03

### [Changed]
- LLM (TJ) / Scene Maker, GGUF backend: `n_ctx` is now a minimum and grows automatically when the system prompt, images and answer need more (fixes `You MUST increase n_ctx`). / `n_ctx`는 최소값이 되고, 입력이 크면 자동으로 늘어납니다.

### [Added]
- Reference Asset Library: user-editable categories (add / rename / delete / reorder) via `/tj_node/reflib/categories*` routes; `etc` is fixed. / 에셋 라이브러리 카테고리 추가·이름변경·삭제·순서변경 API.
- Floating TJ menu: added RTX Deblur (TJ), Moss Image ONE STUDIO (TJ), Vertex Image ONE STUDIO (TJ). / 플로팅 메뉴에 누락된 3개 추가.

---
## [2.30.0] - 2026-12-01

### [Added]
- LLM (TJ): `model_format` entries `H3 Image T2I` and `H3 Image R2I` with the full official MiniMax H3 Image prompts (the same ones Studio One's prompt writer uses). They are sent as written (no extra language / output-only lines) and the node returns only `expanded_caption` from the JSON answer, so R2I writes `The face in <Picture 1> is <Subject 1>. ...`.
- LLM (TJ): when the system prompt asks for "Reference Media" parts (H3 Image R2I), each image is sent after a `Reference Media: <Picture N>, aspect_ratio W:H` line and the instruction as `User Editing Instruction (JSON string)` with `User Aspect Ratio Selection: adaptive`. Other prompts send the images unchanged, followed by the prompt.

---
## [2.29.0] - 2026-11-25

### [Added]
- `Node_Update.bat`: double-click to update the node pack (runs `git pull`, shows what changed, offers to install new Python packages). For users who cannot update through ComfyUI-Manager. `.gitattributes` keeps `*.bat` files on CRLF.
- Create SCAIL-2 Colored Mask (TJ): runs the core `SCAIL2ColoredMask` and adds `pose_mask_offset` / `reference_mask_offset` (grow or shrink the subject edge by N px, round, PyTorch only). `-1` trims leftover background around the person in either mode.
- Mask Color Fill (TJ): paints a MASK with a color into an IMAGE with `mask_offset`, `feather` and a SCAIL-2 style black/white background (`replacement_mode`, `use_as`).
- LLM (TJ): the API key is saved to `customLLM/.env` (git-ignored) when you press Connect & test, and read back automatically on every run and after a restart. Entering a different key for the same endpoint replaces the saved one. OpenRouter uses `OPENROUTER_API_KEY`.

### [Changed]
- LLM (TJ), Image to Prompt, Prompt Enhancer, TQD Score: the "no model found" error now says the GGUF / TextGenerate backend needs a local model and points to Open Router / Connect Custom, which need none.

### [Fixed]
- Reference Asset Library: `import soundfile` no longer stops the whole pack from loading on a clean install. The import is guarded (the audio-to-FLAC step reports "soundfile is not installed" when it runs) and `soundfile` is added to `requirements.txt`.
- Wan SCAIL Extend Sampler (TJ): `width` / `height` are rounded to a multiple of 32 (console note when changed). Other sizes made the mask and video latents differ by one cell: "size of tensor a (28) must match size of tensor b (29)".
- Wan SCAIL Extend Sampler (TJ): the frame readout follows a `target_total_frames` / `base_frames` / `previous_frame_count` / `extend_N_frames` input fed by another node (number nodes and reroutes live; computed sources after the next run, through the new `tj_wan_scail_plan` event), and its text wraps inside the node instead of running past it.
- Wan SCAIL Extend Sampler (TJ): replacement mode warns (console and node readout) when `pose_video_mask` / `reference_image_mask` are missing or their background does not match the mode. The toggle itself was already passed to the core node unchanged.

---
## [2.28.0] - 2026-11-18

### [Fixed]
- LLM (TJ): `Interrupt` now stops a running GGUF / llama.cpp generation (the streaming loop checks it every token).
- LLM (TJ): with images, the llama.cpp batch size is capped at 2048 instead of `n_ctx`. A large `n_ctx` made the compute buffer grow past VRAM and slowed generation to ~1 tok/s.
- Gemma 4 thinking-channel tokens (`<|channel>thought`, a lone `<channel|>`) are removed by `strip_thinking`.

### [Changed]
- LLM (TJ) / Scene Maker: the `chat_handler` default is now `Qwen2.5-VL` (Auto-detect picked LLaVA 1.5 for Gemma and garbled the output). Auto-detect now also picks `Qwen2.5-VL` for file names containing `gemma`. Saved workflows keep their value.
- `/extensions/*.js` is now sent with `Cache-Control: no-cache` instead of `no-store` (`core/extensions_cache.py`), so browsers keep the files and revalidate (304) instead of downloading them on every load.

---
## [2.27.0] - 2026-11-03

### [Added]
- LLM (TJ): `model_format`, `aesthetic`, `vision_task` inputs (shown above `api_base`) that append the entries from `nodes/llm/data/*.json` to the system prompt.
- LLM (TJ): live progress. GGUF / llama.cpp streams; every backend sends `tj_llm_progress` websocket events (phase, tokens, speed, finish reason) and prints a `[TJ_LLM]` summary line. `LLMSession.generate(..., call_id="")` returns the same fields in `usage`.

### [Fixed]
- A reply with a closing `</think>` but no opening tag now keeps only the text after the last `</think>`.

---
## [2.26.0] - 2026-10-23

### [Fixed]
- Reference library: spaces and hyphens in asset names and aliases become "_" so `@mentions` resolve (existing names change when the asset is edited).

---
## [2.25.0] - 2026-10-22

### [Fixed]
- LLM (TJ): GGUF with image input no longer crashes the backend on gemma models (`n_ubatch` is now raised to `n_ctx` when an mmproj is loaded).

---
## [2.24.0] - 2026-10-19

### [Added]

* **`mtp` 스위치(`LLM (TJ)`, `Scene Maker (TJ)`).** `ComfyUI TextGenerate` 백엔드에서만 보이는 켜짐/꺼짐 하나(기본 켬). 켜면 MTP 가중치가 있는
  Qwen3.5 모델을 예측 디코딩으로 더 빠르게 돌리고, 끄면 코어 `TextGenerate`의 `mtp = off`로 그 경로를 쓰지 않는다.
* **Qwen3.5 MTP 복구.** ComfyUI 0.41에서 생성을 취소(Interrupt)하면 이후 같은 모델 실행이 `cannot unpack non-iterable MTPHead object`로 계속 실패한다.
  `LLM (TJ)`는 이 오류를 만나면 남은 prefetch 대기열을 비우고 한 번 더 실행한다(재현이 되지 않아 효과는 확인하지 못함. 안 되면 ComfyUI 재시작).

### [Fixed]

* **`Scene Maker Result - pipe(TJ)`: 노드가 캔버스 밖으로 나갔다 돌아오면 크기가 리셋되고 아래에 투명한 영역이 생기던 문제.** 밖으로 나가면 숨겨진 칸의
  높이(0)를 사용자 조절로 오인해 저장하던 것을 막고, 말이 안 되는 저장 높이는 기본값으로 되돌린다.

---
## [2.23.0] - 2026-10-19

### [Added]

* **`PromptDBSave(TJ)`: `json_input` 슬롯.** 연결하면 model / seed / steps / cfg / sampler / scheduler / positive / negative 위젯이
  비활성화되고 JSON 값으로 저장한다. 형식은 STUDIO_ONE 이미지 노드의 `settings` 출력(`model, seed, steps, cfg, sampler, scheduler,
  positive_prompt, negative_prompt`)과 같고 `model`→model_name, `sampler`→sampler_name으로 매핑한다. `{}`/빈 문자열이면 "저장 안 함"으로
  건너뛰고, 잘못된 JSON은 오류로 알린다. JSON 목록은 이미지 개수와 같으면 이미지마다 한 줄씩 쓴다.
* **`PromptDBSave(TJ)`: 저장 상태 창.** 실행할 때마다 `저장 완료: N행 → 파일 (출처) 시각` / `저장 안 함: 사유`(BYPASS, 빈 JSON) /
  `오류: ...`를 노드 아래 상태 칸에 색으로 표시하고, 마지막 상태는 워크플로우와 함께 저장한다.
* **`Scene Maker Result - pipe(TJ)`: 필드별 높이 조절과 아코디언.** 칸 제목을 누르면(▾/▸) 접고 펼치며 노드 높이가 그만큼 줄고 늘고,
  접힘 상태는 워크플로우에 저장된다. 칸 오른쪽 아래 손잡이로 칸마다 높이를 따로 조절할 수 있다.
* **`Scene Maker (TJ)`: 레퍼런스 제안.** `suggest_references`(기본 켬)를 켜면 브리프 다음에 레퍼런스 계획 단계를 돌려, 샷에 필요한 인물·장소·소품·스타일
  레퍼런스를 `provided image` / `existing` / `missing`으로 나누고 `missing`에는 추천 이미지와 생성 프롬프트를 만든다. 샷 비트와 키프레임 프롬프트에는
  `@이름`으로 표기된다(Reference Asset Library의 `@별칭`과 같은 규칙). 새 입력 `existing_references`(이미 가진 레퍼런스, 한 줄에 하나), 새 출력
  `Reference plan` / `Reference plan JSON` / `Reference prompts`(missing 항목의 생성 프롬프트 리스트). `Scene Maker Result - pipe(TJ)`도 같은 출력 3개와
  `Reference plan` 칸을 추가.
* **TJ 런처 메뉴에 누락된 노드 22개 등록.** MiniMax H3 Prompt Queue, Free Text Encoder VRAM, MiniMax H3 Audio Lock / Latent Continuation /
  Save·Load Latent Checkpoint / Sequencer / Output / One-Take Sampler, TJ Studio ONE Text Output, LTX Director 계열(TJ 2.5) 6종, QWEN IMAGE 2.1 /
  ITDA / LTX 2.5 ONE STUDIO.

### [Fixed]

* **`Scene Maker Result - pipe(TJ)`: 노드를 키우면 줄일 수 없던 문제.** 패널의 최소 높이가 노드 높이를 따라가던 것을 고정값으로 바꿨다.
  마지막 칸을 접으면 제목이 반쯤 잘리던 것도 수정(노드가 패널 아래에 남기는 여백 20px 반영, 새 노드 기본 높이 보정).

---
## [2.22.0] - 2026-10-15

### [Changed]

* **`Scene Maker (TJ)`: 모델 부분을 `LLM (TJ)`로 교체.** `Model_Type` / `clip_name` 대신 `LLM (TJ)`와 같은 `backend`
  (GGUF / llama.cpp, ComfyUI TextGenerate, Open Router, Connect Custom)와 모델 설정, `temperature`, `strip_thinking`을 쓴다. API 키 칸과
  `Connect & test`도 같다. 공용 코드는 `LLMSession`(`custom_llm.py`)과 `web/tj_llm_model_ui.js`. 한 번 실행 안에서 gemma를 여러 번 부를 때
  메모리 오류가 나지 않도록 호출마다 모델을 내린다. 이전 `Scene Maker` 워크플로우는 모델 설정을 다시 골라야 한다.

---
## [2.21.0] - 2026-10-07

### [Fixed]

* **`LLM (TJ)` / TextGenerate: 텍스트 인코더 이름에 하위 폴더가 없어도 로드.** 기본값 `gemma4_e4b_it_fp8_scaled.safetensors`처럼 폴더가
  빠진 이름(또는 다른 설치에서 저장된 이름)은 `text_encoders` 안에서 파일 이름이 같은 항목으로 찾아 CLIPLoader에 넘긴다.
  이전에는 `LTX\` 같은 하위 폴더에 있으면 "filename not found"로 실패했다.

---
## [2.20.0] - 2026-10-07

### [Added]

* **Reference Asset Browser: `+ Add` 메뉴.** `Single Image` / `Images as a set (2-10)` / `Video` / `Audio` / `From Gallery` 5개 항목, 각각
  해당 확장자 파일만 선택 가능. 세트는 선택 순서대로 묶이고 2~10장만 허용(서버도 검사). `From Gallery`는 ONE STUDIO의 갤러리 선택창을
  그대로 열며 STUDIO_ONE이 없으면 비활성화.

---
## [2.19.0] - 2026-10-07

### [Changed]

* **Grid Relay 노드 5종 제거.** 파일 없이 등록 코드만 올라가 있던 `TJ_H3_GridRelay` 등을 `__init__.py`에서 삭제
  (새로 설치하면 import 오류가 나던 문제 수정).
* **첨부 한도 규칙(이미지 9 · 영상 3 · 오디오 3).** 에셋 슬롯(H3 Reference 에셋 모드, Project Save)과 Asset Browser 프로젝트 탭에서
  한도를 넘기는 에셋은 추가되지 않고 영어 경고가 나온다. 세트는 `set_mode`에 따라 이미지 N장 또는 영상 1개로 센다.
  서버 저장(`LIMIT_EXCEEDED`)도 같은 방식으로 센다.
* **에셋 라이브러리 기본 위치를 `ComfyUI-TJ_NODE/assetDB`로 고정.** 이전에는 STUDIO_ONE 폴더가 있으면 그 안에 만들었다.
  기존 라이브러리는 `ComfyUI-TJ_NODE_STUDIO_ONE/assetDB`를 이 폴더로 옮기면 된다. `assetDB/`는 git에서 제외.

---
## [2.18.0] - 2026-10-07

### [Added]

* **에셋 이름으로 `@` 호출.** 에셋 모드에서도 별칭이 없는 에셋을 라이브러리 이름(`@Hero`, 대소문자 무시)으로 쓸 수 있다
  (이름이 별칭 규칙에 맞고, 붙은 에셋·별칭과 겹치지 않을 때). 프로젝트 별칭이 우선, 없는 이름은 `UNKNOWN_ALIAS`.
  `@` 자동완성도 같은 규칙, 결과 보고 `attached[].mention`에 에셋별 토큰 표시.
* **`RTX VSR (TJ)` 크기 지정 확장.** `resize_type`에 `short edge` / `long edge` / `target dimensions (crop to fit)`와
  `edge`, `crop_anchor` 입력 추가.
* **Reference Asset Browser: 프로젝트 관리.** 에셋/프로젝트 탭 — 프로젝트 목록 | 라이브러리(클릭해서 추가) | 프로젝트 구성(별칭·순서)에서
  만들기·수정·삭제하고, 고른 프로젝트의 ID를 새 출력 `project_id`로 내보낸다(`Reference to Video`의 `project_id`에 연결). 두 탭의
  열 폭이 같고, 브라우저 UI 문구는 모두 영어.
* **Reference Asset Browser: 오디오/영상 트림 + 카드 표시.** 음악·음성 에셋은 파형 위에서 in/out 핸들을 끌어 구간을 정하고
  (입력칸과 양방향 동기화, `▶ 구간` 재생), 영상은 in/out + 소리 포함 여부. 구간을 저장한 카드에는 구간 막대와 `✂ in–out`이
  표시된다. `GET /tj_node/reflib/waveform/{id}` 추가. 프롬프트/시스템 프롬프트/정보창은 막대로 높이를 조절하고 기억하며,
  노드 높이는 마지막 위젯에 맞춰 자동 고정(`web/tj_box_resize.js`).
* **`LLM (TJ)`.** 백엔드 4개(`GGUF / llama.cpp`, `ComfyUI TextGenerate`, `Open Router`, `Connect Custom`)를 고르는
  범용 LLM 노드. `Connect Custom`/`Open Router`는 OpenAI 호환 Chat Completions 서버에 연결(공개 주소는 HTTPS만, HTTP는
  localhost/LAN만, `/models` 목록·테스트, 이미지 배치를 `image_url`로 전송, 생각 블록 제거). API 키는 서버 메모리에만
  보관(워크플로우에 저장 안 됨). **시스템 프롬프트 프리셋**: 목록에서 고르기 / 새로 저장 / 수정 저장 / 삭제
  (`customLLM/system_prompts.json`). 선택한 백엔드의 설정만 화면에 표시, 무선 Set/Get 지원. 출력 `text`, `info`.
* **Reference asset library + `MiniMax H3 Reference to Video (TJ)`.** 레퍼런스 이미지/영상/오디오를
  라이브러리 폴더(카테고리별 하위 폴더)로 **복사**해 등록하고 SQLite(`index.sqlite`)에는 루트
  기준 상대 경로만 저장 — 원본 경로가 사라지거나 바뀌어도 ID로 계속 재사용된다. 노드 3개:
  `Reference Asset Register (TJ)`(이미지/오디오/비디오 등록, 이미지 배치를 세트로 묶기),
  `Reference Project Save (TJ)`(프로젝트 만들기), `MiniMax H3 Reference to Video (TJ)`(프로젝트 또는
  에셋 슬롯 + 프롬프트의 `@12`/`@별칭` → `<Picture i>`/`<Video k>`/`<Audio j>` 치환 →
  매칭 검수(`off|warn|strict`) → 코어 `MiniMax H3 Reference to Video` 인코딩을 한 노드로,
  출력 positive/latent/snapshot/report). 같은 인물의 여러 장 세트는 영상 1개(`<Video k>`) 또는
  개별 이미지로 전달. VAE 인코딩 결과를 라이브러리 캐시에 보관해 같은 레퍼런스 재사용 시
  인코딩을 건너뜀. REST: `/tj_node/reflib/*`(목록/등록/이동/삭제/썸네일/프로젝트/resolve/
  번들 export·import/누락·해시 점검). 설명: `REFERENCE_LIBRARY.md`.
* **`Text Encode Qwen Image 2.1 (TJ)`.** `Batch to MinimaxH3 (TJ)` +
  `ModelSamplingFlux` + `Qwen Image 2.1 Cache` + `Text Encode Qwen Image 2.1`
  4-노드 서브그라프를 하나로 접은 노드. `ModelSamplingFlux`/`Qwen Image 2.1
  Cache`의 모든 위젯(범위/기본값/콤보 옵션)은 하드코딩 없이 코어 노드
  클래스에서 import 시점에 그대로 가져와 구성. 이미지 배치 → 레퍼런스 슬롯
  분배 로직은 `Batch to MinimaxH3 (TJ)`의 배치 정규화 알고리즘을 그대로
  재사용하며, 빈 슬롯은 검정 이미지 대신 bypass(미입력) 처리.
* **`Qwen Image 2.1 (T2I)` / `Qwen Image 2.1 (Edit)` model format.** Prompt
  Enhancer / Prompt Studio / Image to Prompt에 T2I용(관찰형 장문 프롬프트,
  포지션 문구·텍스트 필드·조명 문장 규칙 포함)과 편집용(속성 분리 원칙 —
  지시한 것만 강하게 바꾸고 나머지는 입력 그대로 보존, `<image1>`/`<image2>`
  다중 입력 참조) 두 포맷을 추가.
* **`build_layered_system_prompt()` — 언어 지시문 추가.** 모든 `model_format`
  출력의 서술 프로즈(prose)는 사용자 입력 언어와 무관하게 항상 영어로
  쓰도록 강제. `<d>` 대사, 온스크린 텍스트 등 "원문 그대로 옮겨 적으라"는
  포맷별 규칙(MiniMax H3, Ideogram4, Qwen Image 2.1 Edit 등)과 충돌하지
  않도록, verbatim 인용 필드는 이 지시에서 명시적으로 예외 처리.

---
## [2.17.0] - 2026-09-21

### [Added]

* **`Skin Retouch (TJ)`.** `VRGDG-SeedVR2-TensorRT-Studio`의
  `apply_skin_finishing()`/`apply_skin_microtexture()`(순수 PyTorch, 외부
  모델 없음)를 ComfyUI IMAGE 텐서로 감싼 어댑터. YCbCr 피부색 우도 마스크로
  피부 영역만 골라 톤/잡티/번들거림/피부결을 보정 — non-generative라 정체성은
  안 바뀜. STUDIO_ONE의 MiniMax H3 Postprocess 체인 Skin Retouch 단계용.
  `evenness`/`smoothing`/`redness`/`shine`(0-1), `blemish_mode`(off/subtle/
  strong), `preserve_marks`, `microtexture_strength`(0-3).

---
## [2.16.0] - 2026-09-21

### [Fixed]

* **GGUF 프롬프트 라이터 파이프라인 — 4단계 버그 체인.** STUDIO_ONE과 함께
  MiniMax H3 브리프 생성이 매번 빈 문자열/토막 문장만 나오는 문제를 추적한
  결과:
  1. `_resolve_text_encoder_path()` — `folder_paths.get_full_path()`와 flat
     join이 둘 다 실패하면(서브폴더 없이 basename만 전달된 경우) 등록된 모든
     `text_encoders` root를 basename 기준으로 재귀 검색하는 폴백 추가.
  2. `_text_encoder_ggufs()`/`_text_encoder_mmproj_options()` — 코어
     `"text_encoders"` 폴더 종류는 `.gguf`를 지원 확장자로 등록해 두지 않아
     항상 0개만 리턴했다. city96/ComfyUI-GGUF가 등록하는 `"clip_gguf"` 키를
     우선 조회하도록 교체(없으면 루트 직접 walk 폴백). 스캔 결과와 무관하게
     `DEFAULT_GGUF_MODEL`을 무조건 목록 맨 앞에 끼워 넣던 버그도 수정(실제
     있을 때만 앞으로).
  3. `create_chat_completion()`의 `stop` 리스트에 있던 `"</think>"` —
     하이브리드 씽킹 모델이 생각 블록을 닫는 순간 생성이 끊겨 실제 답변이
     나올 기회 자체가 없었다. 제거하고, 이 llama-cpp-python 빌드의 네이티브
     `reasoning_budget=0`(생각 블록을 토큰 소비 없이 즉시 강제로 닫음)으로
     교체.
  4. `_clean_output()`이 무조건 돌리던 `_extract_after_final_marker()`/
     `_extract_final_paragraph()` — "추론 몇 줄 + 답 한 문단"을 가정한
     단일-문단 정리 단계라, MiniMax H3처럼 정답 자체가 여러 문단(오프닝
     스타일+[Shot N]+Ambient sound:+Music:)인 포맷에서 마지막 한 문단만
     남기고 나머지를 통째로 날렸다. `preserve_paragraphs` 플래그를 추가해
     H3 포맷에서는 이 단계를 스킵하도록 배선.
* **`Minimax H3 (Video)` 프롬프트 규칙 강화.** ALWAYS-TRUE RULES에 우선순위
  규칙(명시적 지시 > 레퍼런스 역할 > 기본값)과 불필요한 창작 금지 규칙 추가,
  full-reference 시나리오에 레퍼런스 역할 배타성 + 오디오 환각 방지 규칙
  추가, 단어수 규칙에 패딩 금지 문구, 출력 규칙에 메타 언급 금지 추가.
* **Floating Launcher — 노드 존재 확인 캐싱.** `resolveRegisteredType()`가
  등록된 노드 타입 전체(수백 개)를 매 렌더(검색어 입력, 탭 전환, 패널 열기)
  마다 다시 스캔하고 있었다. 레지스트리가 60개+로 늘면서 체감 지연이 커져서,
  성공한 타입 매칭 결과와 정규화된 목록을 캐시하고 패널을 다시 열 때만
  무효화하도록 변경.

---
## [2.15.1] - 2026-09-15

### [Added]

* **`Video Resize (TJ)`.** STUDIO_ONE의 갤러리 전용 웹 "↔ Resize" 후처리
  툴을 그래프 노드로 이식. Long side/Short side/Ratio(센터크롭)/Mega
  Pixel/Width x Height(crop 또는 stretch) 5가지 모드, `comfy.utils.
  common_upscale` 재사용. TJ_NODE 컨벤션(무선 get/set, 런처, README) 맞춰
  보강.

### [Fixed]

* **`MiniMax H3 Audio Lock (TJ)` — `VHS_LoadVideo`의 AUDIO 출력(`LazyAudioMap`,
  dict가 아니라 `collections.abc.Mapping`)을 못 읽던 문제.** `_encode_audio()`가
  `isinstance(audio, dict)`만 확인해서 항상 "형식이 올바르지 않습니다" 에러가
  났다. dict가 아니면서 `Mapping`이면 `dict(audio)`로 변환하도록 수정.

---
## [2.15.0] - 2026-09-13

### [Added]

* **`RTX Deblur (TJ)` / `RTX Denoise (TJ)` / `RTX VSR (TJ)`.**
  STUDIO_ONE 전용이던 NVIDIA VFX SDK 필터 3종을 독립 노드로 분리. Deblur/
  Denoise는 해상도 불변, VSR만 배율/목표 해상도로 실제 업스케일. 레지스트리
  키를 `TJ_NODE_RTX*`(기존 `TJ_RTX*`가 아님)로 지어 STUDIO_ONE의 동일 이름
  노드와 `NODE_CLASS_MAPPINGS` 충돌을 피함 — 이후 모든 신규 TJ_NODE 키는
  `TJ_NODE_` 접두사 컨벤션으로 통일.
* **`KREA2 UNET GGUF LOADER (TJ)` / `KREA2 CLIP GGUF LOADER (TJ)`.**
  LTX25 CLIP GGUF LOADER와 같은 종류의 문제 — city96/ComfyUI-GGUF의
  아키텍처 허용 목록에 `krea2`가 없어 로드 전에 거부되던 것을 런타임에
  additively 추가. CLIP 로더는 파일이 실제로 선언한 `general.architecture`
  값을 읽어 그 값만 허용 목록에 추가(하드코딩 안 함).
* **Floating Launcher — ComfyUI Settings 토글.** Settings > TJ_NODE > Tools
  > "Show TJ_NODE floating launcher" (기본 켜짐, DENO 팩과 동일 패턴).

### [Fixed]

* **노드 크기가 새로고침/워크플로우 로드 시 사용자가 늘려둔 크기를 무시하고
  초기 크기로 되돌아가던 문제.** Multi Image Loader, MiniMax H3 Sequencer/
  One-Take Sampler/Audio Lock — `onConfigure`/redraw 경로에서 `node.setSize`가
  현재(복원된) 크기와 비교 없이 매번 새로 계산한 값으로 덮어썼다. 폭에 이미
  있던 `Math.max` 보존 로직을 높이에도 동일하게 적용.
* **Prompt Text (TJ) 크기 유실.** 자동저장 직전 레이아웃 패스가 `node.size`를
  일시적으로 축소시키는 문제 — 드래그로 실제 리사이즈했을 때만
  `properties.tj_saved_size`에 기록하고, `onConfigure`에서 지연 재적용.
* **Save & Preview Image (TJ) — 심각한 stale-cache 버그.** 노드를 복제하면
  `tj_snapshot_detached` 플래그가 한 번 세팅된 뒤로 실제 실행 결과를 영구히
  무시하고 예전 스냅샷만 계속 보여줬다. `onExecuted`가 진짜 실행 메시지를
  항상 우선 처리하도록 수정, 복제 감지(`owner_node_id`)를 `onDrawForeground`
  에서도 매 프레임 재확인하도록 보강(타이밍 레이스 대응).
* **Save & Preview Video (TJ) — 복제 감지 자체가 아예 없었음.** Image 노드와
  동일한 `owner_node_id` 패턴을 포팅.

---
## [2.14.1] - 2026-09-12

### [Fixed]

* **`LTX25 CLIP GGUF LOADER (TJ)` — 실제 원인 재진단 및 수정.**
  STUDIO_ONE이 보고한 4D/3D 텐서 크래시("Tensors must have same number of
  dimensions: got 4 and 3")가 gemma4 텍스트 인코더 GGUF 쪽 문제로
  오진단됐었음. 실제 제작자 패치(`ComfyUI-GGUF-ltx25-gemma4.patch`) 확인
  결과, 진짜 원인은 **LTX 2.5 확산 모델 GGUF**(`arch=ltxv`) 쪽 — raw BF16
  파라미터 3종(`audio/video_embeddings_connector.learnable_registers`,
  `keyframes_abs_pos_embedding`)이 GGMLOps를 안 거쳐서 dequant가 안 된 채로
  남아 embeddings connector의 `torch.cat`에서 rank mismatch로 죽었음.
  `gguf_sd_loader` 자체를 래핑해 강제 dequant하도록 수정, city96 `loader`/
  `nodes` 두 모듈 바인딩 모두에 재적용. 오진단 당시 추가했던 방어용
  `force_passthrough_gguf` 위젯은 제거(정상 케이스를 막고 있었음).

---
## [2.14.0] - 2026-09-11

### [Added]

* **`LTX25 CLIP GGUF LOADER (TJ)`.** city96/ComfyUI-GGUF가 `general.
  architecture=gemma4`를 거부(`TXT_ARCH_LIST`에 없음)하는 문제 — 런타임에
  `gemma4`를 additively 추가(`set.add`, 비파괴적, GGUF 팩 업데이트에도
  안 지워짐)해서 LTX 2.5 gemma4 텍스트 인코더 GGUF를 로드 가능하게 함.
  출력은 순정 CLIP(`type=ltxv`)이라 코어 `CLIPLoader`를 그대로 대체.

---
## [2.13.1] - 2026-09-05

### [Fixed]

* **`/tj_node/download_url` — SSRF 방어 강화.** 리다이렉트를 이용한
  프라이빗 IP 사전 검사 우회를 막는 `HTTPRedirectHandler` 추가, 다운로드
  크기 상한(64MB) 추가.

---
## [2.13.0] - 2026-09-02

### [Added]

* **MiniMax H3 독립 캔버스 노드 세트.** One-Take latent-continuation
  파이프라인을 올인원 스튜디오 노드 밖에서도 순수 그래프 배선만으로 쓸 수
  있게 분리 — `MiniMax H3 Prompt Queue (TJ)`, `MiniMax H3 Sequencer (TJ)`,
  `MiniMax H3 Audio Lock (TJ)`, `MiniMax H3 One-Take Sampler (TJ)`(듀레이션
  ↔ 프레임수 변환 헬퍼 + 선택적 tiled decode 내장), `MiniMax H3 Output (TJ)`.
* **`Free Text Encoder VRAM (TJ)`.** 유틸리티 노드.
* 여러 DOM 위젯이 낮은 줌/캔버스 전용 전환 후 안 숨는 문제, Save/Load Latent
  Checkpoint의 Windows mmap 파일 락, 체크포인트 로드/저장이 큐 재실행 간
  캐싱되던 문제(`IS_CHANGED` 누락), One-Take mask merge의 해상도 불일치
  가드 등 수정.

---
## [2.12.0] - 2026-08-28

### [Added]

* **`MiniMax H3 Latent Continuation (TJ)` + `Save/Load Latent Checkpoint
  (TJ)`.** MiniMax H3 클립 간 latent 레벨 연속성(One-Take) 지원 — 이전
  클립의 샘플링된 AV latent 꼬리를 다음 클립의 빈 latent 머리에 복사하고
  대응하는 `noise_mask`를 만든다. `NestedTensor.__getitem__`이 video/audio
  두 스트림에 같은 인덱스를 적용해버리는 함정과, 마스크 shape 불일치가
  `reshape_mask`에서 trilinear 보간되는 함정을 각각 unbind-후-개별-슬라이스,
  스트림별 정확한 T/H/W로 마스크 생성해서 회피. 체크포인트 노드는 클립 간
  raw latent를 safetensors 파일로 왕복 — STUDIO_ONE의 relay가 클립마다
  별도 큐를 넣어(VRAM 확보 위해 모델 언로드) 인메모리 경로가 없기 때문.
  실측: 두 클립 체이닝 후 겹침 구간이 float32 노이즈 수준으로 일치
  (video 4.77e-7, audio 1.19e-7), 비겹침 구간은 실제로 다름을 확인.

---
## [2.11.1] - 2026-08-14

### [Added]

* **`Ollama LLM Loader (TJ)` — `system_prompt_override` 입력 슬롯.** 시스템 프롬프트를
  다른 노드에서 받아 덮어쓸 수 있다. 연결하지 않으면 위젯 값을 쓰고, 연결했더라도 내용이
  비어 있으면 위젯 값을 유지한다 — 빈 문자열이 흘러들어와 시스템 프롬프트가 통째로
  사라지는 걸 막기 위해 "연결됨"이 아니라 "내용 있음"을 기준으로 판단한다.

### [Fixed]

* **`Multi Switch (TJ)` — 서브그래프 안에서 프루닝이 전혀 동작하지 않던 문제.**
  큐 훅이 최상위 `app.graph._nodes`만 훑어서 서브그래프에 중첩된 스위치를 찾지 못했고,
  그 결과 `hasSwitch`가 `false`가 되어 **프루닝 파이프라인 자체가 통째로 스킵**됐다.
  A/B 양쪽 브랜치가 모두 큐에 들어가면서, 스위치로 갈라 놓은 그래프가
  `DependencyCycleError`로 실패했다.
  * 스위치 탐색을 서브그래프까지 재귀적으로 내려가도록 변경.
  * 스위치 정보를 live 그래프가 아니라 `app.graphToPrompt()`가 이미 평탄화해 준 출력에서
    직접 읽도록 변경 — 중첩 노드의 합성 id(`247:249`)가 자연스럽게 처리된다.
  * 노드 조회를 합성 id를 해석하는 방식으로 교체(`:`로 나눠 서브그래프를 한 단계씩 내려감).

* **시스템 프롬프트 프리셋이 원격 접속에서 안 보이던 문제 — 저장 위치를 브라우저에서
  서버로 옮김.** 프리셋을 `localStorage`에 저장하고 있어서, 집 서버에서 등록해도 서버 IP로
  원격 접속하면 목록이 비어 있었다(저장 주체가 브라우저였으므로 다른 브라우저는 알 방법이
  없다). ComfyUI 내장 `/userdata` API를 사용해 서버의 user 디렉터리
  (`user/<user>/tj_node/ollama_system_prompts.json`)에 저장하도록 변경 — 프론트엔드가
  워크플로우·설정 저장에 쓰는 표준 경로라 원격에서도 그대로 동작한다.
  * PromptDB 라우트 방식(`_local_only` 가드)은 loopback 전용이라 이 용도에는 쓸 수 없어
    채택하지 않았다.
  * 기존에 브라우저에 저장돼 있던 프리셋은 팝업을 처음 열 때 서버로 **1회 자동 이전**된다.
  * `Refresh` 버튼은 이제 서버에서 목록을 다시 읽어온다(다른 기기에서 추가한 프리셋 가져오기).
  * `Export`/`Import`는 백업 및 다른 ComfyUI 서버로 이전하는 용도로 남는다.

### [Docs]

* **README 전면 갱신.** 문서에 아예 빠져 있던 노드 11개를 추가했다 —
  `Multi Switch (TJ)`, `Batch to MinimaxH3 (TJ)`, `Images Compare Sheet - Queue Loop (TJ)`,
  `Save Text File (TJ)`, `LED Display (TJ)`, `Video Grid Comparer (TJ)`,
  `Time Segment List (TJ)`, `Index LoRA Loader (TJ)`, `LTX2. TJ Sampler`,
  `Wan SCAIL Extend Sampler (TJ)`, `ZIT ControlNet (TJ)`.
  등록된 59개 노드 전부가 문서화된 상태가 되었다.
* v2.11.0에서 추가됐지만 README에 반영되지 않았던 PromptDB 기능(라이브러리 간 이동,
  이름 변경, 등록 목록 내보내기/가져오기, 썸네일 크기 분리, 메모를 카드 제목으로,
  정렬 토글, 상세보기 비율 유지/상단 기준 크롭)과 Enhanced KSampler의 Krea2 수정 사항을
  각 절에 추가했다.

---
## [2.11.0] - 2026-08-11

### [Added]

* **`Multi Switch (TJ)`.** 그룹 단위 A/B 스위치 노드. 선택 안 된 쪽에 연결된 상위 노드
  체인을 아예 실행 자체에서 빼버린다(단순 Bypass가 아니라, 큐 전송 직전 `app.queuePrompt`를
  가로채 prompt JSON에서 미선택 브랜치를 통째로 가지치기). 모델 로드처럼 무거운 노드가
  A/B 양쪽에 물려 있을 때 선택 안 된 쪽이 VRAM에 올라가는 걸 막는다. 그룹 최대 12개,
  Global/Per-Group 토글 모드 지원.
* **`Batch to MinimaxH3 (TJ)`.** 기존 `Batch to Multi Image Output(TJ)`의 파생 노드 —
  출력 상한을 64→12로 낮추고, 배치 수량을 초과하는 출력은 검정 이미지 대신 `None`을
  리턴하도록 바꿨다. `MiniMax H3 Reference to Video` 같은 Autogrow 계열 노드는 `None`을
  "그 슬롯 미연결"로 알아서 처리하므로, 배치 3장을 넣고 출력 9개를 연결해도 나머지
  6개는 조용히 빈 슬롯 취급된다.
* **PromptDB — 라이브러리 이동/이름변경/백업.** 카드를 다른 라이브러리로 이동(썸네일까지
  같이 이전), 등록된 라이브러리 이름 변경(파일은 그대로), 라이브러리 등록 목록을
  JSON으로 내보내기/가져오기(병합, 이름 충돌 시 자동 접미사) 추가.
* **PromptDB — 썸네일 사이즈 분리.** 갤러리 표시용 썸네일(기본 256px)과 엑셀에 실제로
  임베드되는 이미지(128px 캡, 업스케일 없음)를 독립적으로 조절 가능. 썸네일 교체 시에도
  크기를 직접 지정할 수 있게 필드 추가.
* **PromptDB — 메모를 카드 제목으로.** 메모 필드에 글이 있으면 썸네일 카드 하단에
  프롬프트 대신 메모를 표시(비어 있으면 기존처럼 프롬프트 표시). 검색 대상에도 메모 포함.
* **PromptDB — 정렬 토글.** 갤러리 오름차순/내림차순 정렬 버튼 추가.
* **Ollama LLM Loader (TJ) — 시스템 프롬프트 프리셋 백업.** 사용자 정의 프리셋이
  브라우저 localStorage에만 저장되어 다른 브라우저/PC로 못 옮기던 문제 — Export/Import
  버튼으로 JSON 파일로 내려받고 다른 환경에서 불러올 수 있다.

### [Fixed]

* **`Enhanced KSampler (TJ)` — Krea2 인핸스 기능이 ComfyUI 코어 업데이트 이후 깨지던 문제.**
  코어의 `comfy/ldm/krea2/model.py`가 `forward()`에 `ref_latents` 인자를 추가하면서
  `DIFFUSION_MODEL` wrapper가 7개 positional 인자로 호출되는데, `_krea2_wrapper`는
  6개까지만 받는 고정 시그니처라 `TypeError`가 났다. `*args, **kwargs`로 리팩터링해
  앞으로 코어가 인자를 더 추가해도 깨지지 않게 했다.
* **PromptDB — 상세보기 이미지가 정사각형으로 크롭되던 문제.** 2:3 같은 비율 이미지가
  1:1로 강제 크롭되어 보이던 것을 원본 비율 그대로(`object-fit: contain`) 표시하도록
  변경. 그리드 카드 썸네일 크롭 기준도 센터 → 상단으로 변경(인물 사진에서 얼굴이
  잘리는 문제 완화).
* **LLM 노드 공용 — 일부 GGUF/채팅 핸들러 조합이 `<|channel|>` 같은 채팅 템플릿 제어
  토큰을 소비하지 못하고 그대로 텍스트에 흘려보내던 문제.** `_strip_thinking_tags()`에
  방어적 정규식을 추가해 결과물에서 자동으로 제거되게 했다.
* **플로팅 런처 메뉴 동기화.** `Multi Switch (TJ)`, `Batch to MinimaxH3 (TJ)`가 등록
  누락되어 있던 것을 추가 — 전체 59개 노드가 메뉴와 1:1로 맞음.

---
## [2.10.2] - 2026-07-28

### [Changed]

* **`source_path` → `note`.** 아무도 채우지 않던 "원본 이미지 경로" 필드를, 사용자가
  아무거나 적어 넣는 자유 메모 칸으로 바꿨다. 엑셀 컬럼 라벨도 "원본 경로" → "메모"로
  변경(같은 컬럼, 같은 위치 — 기존 데이터는 그대로, 라벨만 다음 저장 때 자동 갱신).
  Save 입력은 여러 줄 입력으로, Bridge 출력은 와일드카드 타입으로 바뀌어 어디든
  연결할 수 있다.
* 헤더 자동 동기화(`_sync_headers`)를 기록 외에 **편집·삭제·썸네일 교체** 경로에도
  적용 — 갤러리에서만 다루는 워크북도 다음 쓰기 때 라벨이 갱신된다. 조회(`list_rows`)
  경로는 제외(읽기가 파일을 수정하면 안 되므로).

---
## [2.10.1] - 2026-07-28

### [Fixed]

* **접힌 출력이 실행을 깨뜨리던 문제 — Loader 출력을 2개로 고정.** 출력을 숨기면
  프론트엔드 `outputs` 배열에서 슬롯이 제거되면서 워크플로우에 직렬화되는 슬롯 인덱스가
  바뀌는데, 백엔드는 그 인덱스를 원래 `RETURN_TYPES` 기준으로 해석한다. 접힌 상태의
  `pipe`(화면상 슬롯 1)가 서버에서는 `negative_prompt` 로 읽혀
  `Return type mismatch: received_type(STRING) mismatch input_type(TJ_PROMPT_PIPE)` 로
  실행이 실패했다. 화면에서는 정상 연결로 보여서 원인을 찾기 어려운 형태였다.
  → `TJ_PromptDBLoader` 의 실제 출력을 `positive_prompt` / `pipe` 두 개로 고정하고
  접기 토글을 제거. 슬롯 번호가 항상 일치하므로 이 부류의 버그가 원천 차단된다.
  나머지 필드는 `PromptDBBridge(TJ)` 로 받는다.
* **Bridge 의 `sampler_name` / `scheduler` / `model_name` 타입.** 연결 대상인
  KSampler 의 `sampler_name`·`scheduler` 와 체크포인트 로더의 `ckpt_name` 은 COMBO
  입력인데 STRING 으로 선언해 두어 LiteGraph 가 연결을 거부했다 — 이 노드의 존재 이유인
  연결이 막혀 있었다. `core/tj_types.any_type` 와일드카드로 변경(백엔드의
  `received_type != input_type` 검사도 통과하며, 기존 STRING 소비자에도 그대로 붙는다).

---
## [2.10.0] - 2026-07-28

### [Added]

* **`PromptDBSave(TJ)` / `PromptDBLoader(TJ)` / `PromptDBBridge(TJ)`.** 프롬프트/설정값/결과
  이미지를 엑셀(xlsx)로 누적 기록하고 다시 불러오는 2노드 세트. Logger는 이미지 배치를
  받아 이미지당 한 행(썸네일 포함, ID 자동 증가, 파일 잠김 시 3회 재시도)을 추가. Loader는
  사진 라이브러리 앱 스타일의 썸네일 그리드로 행을 훑어보다가 클릭으로 선택(다음 실행에
  반영), 더블클릭으로 상세 팝업을 열어 값을 수정하고 저장(해당 행만 openpyxl로 부분
  업데이트, 전체 재작성 없음)하거나 그 행을 삭제할 수 있다. `TJ_PROMPT_PIPE` 소켓으로
  전체 필드를 한 번에 전달 가능. 컬럼 순서(`HEADERS`)는 두 노드가 공유하는 단일 소스.
  `openpyxl` 의존성 추가.
  * **Sampler/Scheduler 컬럼**을 기존 11개 컬럼 뒤에 추가 — 앞쪽 컬럼 위치가 밀리지
    않으므로 이전에 만든 워크북도 그대로 읽힌다(헤더는 다음 저장 때 자동 보강).
  * **자동 추출(`auto_extract`, 기본 켜짐).** `PROMPT`/`UNIQUE_ID` 히든 입력으로 실행
    중인 그래프를 받아 `images` 링크를 거슬러 올라가며 설정값을 채운다. 샘플러 판별은
    클래스 이름이 아니라 입력 구성(`seed`+`steps`+`cfg` 또는 `sampler_name`+`scheduler`)
    으로 하므로 서드파티 샘플러도 인식된다. 메인/리파이너가 섞여 있으면
    EmptyLatentImage에서 시작하는(denoise 1.0) 샘플러를 메인으로 보고 주 컬럼에 기록,
    리파이너는 `extra_settings`에 요약을 덧붙인다 — 리파이너 값이 주 컬럼에 들어가면
    행끼리 비교가 불가능해지기 때문. 연결된 입력 > 자동 추출 > 위젯 기본값 순으로 우선.
  * **`PromptDBBridge(TJ)` 추가.** `pipe` 하나를 받아 11개 필드로 분해하는 브릿지.
    Loader 출력을 2개(`positive_prompt`/`pipe`)로 유지한 채 캔버스를 가로지르는 선은
    하나만 쓰고, 값을 소비하는 위치 옆에서 펼친다. `pipe`를 통과 출력으로 다시 내보내
    체이닝도 가능. dict 가 아닌 값이 들어와도 예외 없이 기본값을 반환한다.
  * **무선 Set/Get 적용.** Save = `get_name`(IMAGE 수신) + `setnode_name`(송신),
    Loader/Bridge = `auto_set`(출력 전체를 `PDB_*` / `PDBB_*` 이름으로 발행).
    `get_name`은 위젯 선언만으로는 동작하지 않는다 — `TJ_NODE_attachGetReceiver` 를
    붙여야 타입 필터가 걸리고 실제 연결이 된다. 이를 위해 `utility_node_tj.js` 에
    3중 복제되어 있던 `attachTJGetReceiver` 를 `window.TJ_NODE_attachGetReceiver` 로
    노출해 재사용했다(4번째 복사 대신).
  * **위젯은 반드시 맨 뒤에 추가할 것.** ComfyUI 는 위젯 값을 순서대로 복원하므로
    중간 삽입은 기존 워크플로우의 값을 한 칸씩 밀어버린다(실제 발생:
    `positive_prompt=128`, `steps="euler"`, `auto_set=-1`).
  * **SAVE / BYPASS 토글.** BYPASS면 어떤 검증도 하지 않고 이미지를 그대로 반환한다
    (설정이 덜 된 경로 때문에 통과 실행이 실패하지 않도록 최우선으로 분기).
  * **Loader 출력 슬롯을 기본으로 접어둔다.** `positive_prompt`/`pipe`만 남기고 나머지는
    버튼으로 펼친다. 접기는 워크플로우 링크 복원이 끝난 뒤에 적용한다 — LiteGraph가
    직렬화된 링크를 슬롯 인덱스로 다시 붙이기 때문에, 그전에 순서를 바꾸면 엉뚱한
    소켓에 연결된다. 연결된 슬롯은 접어도 계속 보인다.
  * **상세 팝업에서 썸네일 수동 교체.** 이미지 선택 UI는 Multi Image Loader의 Add image
    방식(`/tj_node/list_dir_files` + `/tj_node/thumbnail`)을 따르되 **output 디렉터리로
    한정**한다. filename은 basename으로 축약하고 subfolder는 realpath+commonpath로
    검사해 폴더 밖을 가리킬 수 없게 했다. 교체 시 사이드카와 시트 임베드 이미지를 함께
    갱신한다.
  * **경로 샌드박스.** 이 노드가 읽고 쓰는 모든 xlsx는 `<custom_node>/promptDB` 안으로
    제한된다(하위 폴더는 허용). `realpath` 이후 `commonpath`로 검사하고, 경로 변수
    (`~`/`%VAR%`/`$VAR`), 점으로만 된 경로 요소, 제어문자, `.xlsx` 아닌 확장자를 거부.
    라이브러리 설정은 읽을 때·쓸 때 모두 재검증하고 루트 기준 상대경로로 저장한다.
  * **로컬 API에 동일 출처 검사 추가.** loopback 검사만으로는 사용자 브라우저에 열린
    악성 페이지의 CSRF를 막지 못한다(그 요청은 실제로 로컬에서 온다).
  * **인앱 파일 브라우저 / 입력창.** ComfyUI 임베디드 파이썬에는 tkinter가 없어
    네이티브 파일 대화상자를 쓸 수 없고, `window.prompt`는 await 이후 호출되면 Chrome이
    억제해 `null`을 반환한다(라이브러리 가져오기가 조용히 실패하던 원인). 둘 다 자체
    모달로 대체.
  * **썸네일을 라이브러리별로 분리** (`_tj_thumbnails_tmp/<워크북 이름>/`). 행 ID는
    워크북마다 1부터 다시 시작하므로, 폴더를 공유하면 같은 폴더의 다른 라이브러리
    썸네일을 덮어쓰거나 지우고 엉뚱한 이미지를 보여준다. 기존 파일은 소유가 명확한
    것만 자동 이관하고, 사이드카가 없으면 엑셀에 임베드된 이미지에서 복구한다.
  * openpyxl `read_only` 워크북을 닫지 않아 Windows에서 파일이 잠기던 문제 수정 —
    갤러리로 조회한 뒤 같은 파일에 저장하면 실패할 수 있었다.

* **`TQD Score Estimate (TJ)` — 실험적, 테스트 중.** 로컬 Vision-LLM(GGUF/llama.cpp 또는
  ComfyUI TextGenerate 백엔드, Image to Prompt/Prompt Studio와 동일한 인프라 재사용)으로
  이미지를 채점해 Krea2 LoRA 학습용 TQD 데이터셋(이미지+캡션+`tqd_scores.jsonl`)을
  `output_dir` 한 폴더에 만든다. 논문 "Beyond the Golden Data: Resolving the Motion-Vision
  Quality Dilemma via Timestep Selective Training" (arXiv:2603.25527) 의 Timestep-aware
  Quality Decoupling 개념을 이미지 도메인(motion→structure, visual→detail)에 적용한
  것으로, 실제 학습 코드는
  [designloves2/musubi-tuner-gui (tj-custom 브랜치)](https://github.com/designloves2/musubi-tuner-gui/tree/tj-custom)에서
  현재 테스트 중.
  * 배치를 한 번에 넣지 않고 이미지 1장씩 순차 채점(로컬 VRAM 보호), 완료마다 노드에
    즉시 미리보기+점수 표시(웹소켓 진행 이벤트, 이미지 사이에서만 하드 중단 가능).
  * `image_file`/`structure_score`/`detail_score` 3개 키만 있는 순수 JSON Lines로 저장 —
    krea2-trainer의 `_load_tqd_scores` 파서 계약(경로 없는 basename, `[0,1]` 범위, 중복
    stem 금지)과 정확히 일치하도록 검증.
  * 이미 채점된 이미지는 스킵(upsert), 이미지 수/점수 항목 수 불일치를 자동 검증해
    학습 시작 시 크래시로 이어지는 걸 미리 경고.
  * 파일명이 우연히 겹치지만 실제로는 다른 이미지면 perceptual 비교로 자동 번호를
    붙여 별도 저장(캡션/점수 레코드도 실제 저장된 이름을 따라감).
  * 채점 프롬프트는 LLM의 "관대함 편향"(기준점 없이 물으면 거의 항상 0.9+ 로 답하는
    경향)과, `mu = 0.5 + 0.5*(structure-detail)` 학습 공식이 필요로 하는 "두 축의 상대적
    격차"를 모두 고려해 설계 — 점수 구간표 + "두 축을 독립적으로 평가하라" 지시 포함.
  * 모델 백엔드/GGUF/mmproj/샘플링 설정은 노드 내 ⚙ 설정 팝업으로 이동, "Save as
    Default"로 이후 새로 만드는 노드에 자동 적용(로컬 브라우저 저장, 워크플로우에 이미
    저장된 값은 그대로 우선).

### [Fixed]

* **`imageio` / `imageio-ffmpeg` 의존성 누락.** Save & Preview Video 와 유틸리티
  폴백이 `imageio.v2.mimsave` 를 가드 없이 호출하는데, 둘 다 ComfyUI 자체 requirements
  에 없어서 클린 설치 환경에서는 `ModuleNotFoundError` 로 죽었다. mp4 인코딩에 필요한
  ffmpeg 바이너리를 제공하는 `imageio-ffmpeg` 와 함께 requirements/pyproject 에 추가.

---
## [2.9.2] - 2026-07-23

### [Fixed]

* **`/tj/shortcut/open` 원격/CSRF 코드 실행 취약점 (ltdrdata, Comfy-Org/ComfyUI-Manager#2924
  리뷰 지적)** — 클라이언트가 보낸 경로를 존재 여부만 확인하고 `os.startfile()`/`open`/
  `xdg-open`으로 바로 실행하던 라우트라, 인증 없는 원격 요청이나 다른 사이트의 CSRF로
  로컬 임의 파일/실행 파일을 띄울 수 있었다. `/tj/shortcut/open`, `/tj/shortcut/browse`
  양쪽에 루프백(loopback) + 동일 출처(Origin/Referer == Host) 가드를 추가해 원격 접근을
  완전히 차단(옵트인 불가). 로컬에서 숏컷을 열면 무엇을 열었는지/왜 막혔는지 토스트
  알림으로 표시.

### [Changed]

* **`✨ TJ_NODE SET` 플로팅 런처 레지스트리 최신화** — 실제 등록된 노드 대비 누락돼 있던
  `Save With Original Names (TJ)`, `Index LoRA Loader Counter (TJ)`, `Resolution (TJ)`,
  `Model Set Loader (TJ)`, `Index LoRA Loader (TJ)`, `LED Display (TJ)`,
  `Universal Calculator (TJ)`, `Video Grid Comparer (TJ)`, `Send (TJ)`, `Send Point (TJ)`,
  `Images Compare Sheet - Queue Loop (TJ)`, `Scene Maker Result - pipe(TJ)` 를 추가하고,
  카테고리가 없던 LoRA Analyzer 4종과 `Enhanced KSampler (TJ)` 를 위해 **LoRA**/**Sampling**
  탭을 신설. 실제 존재하지 않는 타입을 가리키던 `Z-Image ONE (TJ)`/`flux2 klein One (TJ)`
  항목은 제거.

---
## [2.9.1] - 2026-07-22

### [Fixed]

* **원격/고지연 환경에서 Multi Image Loader 파일 피커가 매우 느리던 문제(근본 원인
  재조치)** — 기존엔 썸네일이 원본 파일을 그대로(`/view`) 서빙하면서 캐시 무효화용
  타임스탬프(`t=Date.now()`)까지 붙어 있어, 열 때마다 원본 전체를 재다운로드하고
  있었다(2.9.0 의 `loading="lazy"`/타임아웃 완화는 증상만 줄였을 뿐 근본 해결은
  아니었음). 새 엔드포인트 `GET /tj_node/thumbnail` 을 추가해 실제로 작게 리사이즈한
  JPEG 을 서버 디스크에 캐시(경로+수정시각+크기 기준 키, 최대 8000개/300MB, 오래된
  것부터 정리)하고, `Cache-Control: public, max-age=31536000, immutable` 로 내려줘
  브라우저도 같은 폴더를 다시 열 때 네트워크 요청 자체를 만들지 않는다. 실측: 원본
  95KB → 썸네일 3KB(약 30배), 서버 캐시 히트 0.16s → 0.003s, 브라우저 캐시 히트
  389ms → 1ms.

---
## [2.9.0] - 2026-07-21

### [Added]

* **`KREA2 (Prompt Enhance)`** — `model_format` 목록 맨 앞에 추가 (Prompt Studio / Prompt
  Enhancer / Image to Prompt 공용). 이미지 분석·텍스트 교정 양쪽에서 쓰이므로, 사용자
  프롬프트 전용이던 원문 대신 **소스 중립** 문구(`the source may be the user's written
  prompt or an image you have just analyzed`)로 재작성. `User's Input:` 꼬리표와
  thinking-block 지시를 제거해 뒤따르는 시스템 지시문을 삼키거나 "Thinking Process"
  노출을 유발하던 문제도 함께 제거.
* LLM 노드들의 `clip_loader_type` 을 **ComfyUI CLIPLoader 에서 동적으로 조회**하도록 변경
  — 하드코딩 목록의 오타(`pixeldict`→`pixeldit`)를 고치고 `krea2`/`boogu` 를 추가. 새
  ComfyUI 가 타입을 추가해도 자동으로 따라간다. `krea` 가 포함된 파일명은 Auto 모드에서
  `krea2` 타입을 우선 시도.
* **`Save With Original Names (TJ)`** 신규 노드 — 배치의 각 이미지를 원본 파일명 그대로
  저장한다. `Multi Image Loader` 의 `FILENAMES` 출력(줄바꿈 구분)을 그대로 연결해 쓴다.
  저장 위치는 output 하위 지정 폴더로 격리, 확장자는 원본 유지/선택 가능, 동일 파일명은
  덮어쓰기/자동 번호 선택.
* **`Index LoRA Loader Counter (TJ)`** 신규 노드 — Index LoRA Loader 의 활성(= `[none]`
  이 아닌) LoRA 슬롯 개수를 **그래프 연결 없이** 실시간으로 추적한다. 캔버스에서 대상
  로더의 `lora_1..lora_20` 위젯을 JS 가 직접 읽어 세므로, Queue Loop 의 `queue_count`/
  `end_index` 에 연결해도 순환 의존성이 생기지 않는다(직접 연결 시
  `Queue Loop → Index LoRA Loader → Queue Loop` 순환으로 ComfyUI 가 실행을 거부하는
  것을 실제로 재현·확인함). 로더가 하나면 자동 인식, 여러 개면 드롭다운으로 선택.
* `Multi Image Loader (TJ)`

  * **출력 슬롯 `FILENAMES`** 추가 — 로드/선택된 이미지들의 원본 파일명(확장자 포함,
    줄바꿈 구분). `Save With Original Names (TJ)` 와 함께 사용해 원본과 같은 이름으로
    저장하는 용도.
  * 파일 피커에 **정렬**(이름/시간/종류 × 오름/내림, localStorage 저장) 추가. 폴더는
    파일과 동일한 기준으로 정렬하되 항상 최상위.
  * **폴더 북마크** — 상단 바에서 등록/이동/해제, input·output·download 탭 한정, 폴더가
    삭제되면 자동으로 목록에서 제거.
  * 로컬 업로드를 **이미지 파일로 제한**(클라이언트 필터 + 서버 확장자 검증 — 기존엔
    임의 파일이 업로드됐음).

### [Fixed]

* **원격/고지연 환경에서 Multi Image Loader 썸네일 로딩이 가끔 멈추는 문제** — 북마크
  유효성 검사를 세션당 1회로 제한하고 메인 콘텐츠 로딩 이후 유휴 시점에 실행하도록
  변경(썸네일 요청과 커넥션을 다투지 않게), 모든 목록 조회 요청에 타임아웃(응답 없으면
  "다시 시도" 버튼과 함께 오류 표시), 썸네일 이미지에 `loading="lazy"` 적용.
* **`Resolution (TJ)` 가 새로고침/워크플로우 재로드 시 1:1 로 초기화되던 문제** —
  `nodeCreated` 시점엔 저장된 위젯 값이 아직 복원되기 전이라 항상 기본값을 읽고
  있었음. `onConfigure`(위젯 값이 실제로 복원된 뒤) 에서 상태를 다시 읽어 UI 를
  재구성하도록 수정. "워크플로우 열기" 실경로로 검증.
* **`Queue Loop (TJ)` 가 연결된 입력을 무시하고 타이핑했던 값으로 Reset/Start 되던
  문제** — `queue_count`/`start_index`/`end_index`/`step` 이 다른 노드에 연결되어
  있어도 위젯의 예전 타이핑 값을 읽고 있었음. 연결된 원본 노드의 현재 값을
  **실행 없이 즉시** 읽어오도록 수정(Index LoRA Loader Counter, PrimitiveInt 등),
  알 수 없는 노드는 마지막 실행 결과값으로 폴백. 유휴 상태의 `ready` 표시도 연결된
  값이 바뀌면 계속 최신으로 갱신됨.
* `LoRA Analyzer` 4종(Krea2/Klein 4B·9B/Z-Image) — `use_original` 아래 UI(프리셋·조절·
  저장/블록 목록)를 **아코디언으로 접기/펴기** 가능하도록 변경, 상태는
  `node.properties` 에 저장되어 불러오기·새로고침 후에도 유지. 노드 크기 계산을
  `computeSize` 기반으로 바꿔, 접었다 펴는 과정에서 노드 높이가 수천 px 로 발산하던
  버그도 함께 해결.
* `Smart Show (TJ)`

  * 사용자가 조정한 노드 크기가 워크플로우 로드 중 임시 축소값으로 영구 손상되던
    문제 — 크기 저장을 실제 사용자 드래그 리사이즈(`resizing_node`)일 때만 하도록
    제한하고, 복원 시 직렬화된 `size` 대신 사용자 의도값(`saved_grid_size`)을
    우선하도록 수정.
  * Edit 모드 ON 상태에서 새 입력이 들어오면 편집 중이던 텍스트가 사라지던 문제 —
    편집 중에는 입력을 무시하도록 수정, 편집 내용이 `text_content` 위젯에 실시간
    동기화되지 않던 문제도 함께 해결.

### [Security]

* `list_dir_files` API — 폴더 존재 여부(`exists`)와 정렬용 메타데이터(수정시각·크기·
  확장자)를 추가로 반환. `upload_local` API 가 이미지 확장자가 아닌 파일을 거부하도록
  강화(기존엔 임의 파일이 업로드 가능했음).

---
## [2.8.3] - 2026-07-20

### [Added]

* `Send Point (TJ)` 에 **출력 On/Off 토글**(`output_enabled`)

  * OFF 로 두면 값을 내보내지 않고 **이 노드 이후 그래프의 실행을 차단**한다
    (`ExecutionBlocker` — 팩의 다른 게이트 노드와 동일한 방식)
  * OFF 상태에서는 **전달받은 값이 없어도 에러가 나지 않는다** → 아직 Send 하지 않은
    Send Point 를 꺼두면 워크플로우 전체가 멈추지 않는다
  * 저장된 값은 그대로 유지되어, 다시 켜면 즉시 사용된다

* `Send (TJ)` 타이틀 우측에 **`?` 버튼** — 클릭하면 우측에 **캐시 관리 팝업**

  * 파일 수 / 총 용량 / 가장 오래 미사용·최근 사용 시각 표시
  * 현재 자동 정리 기준(미사용 7일 · 총 1GB · 5000개) 안내
  * **부분 정리** — 자동 정리 규칙을 지금 즉시 적용
  * **전체 정리** — 캐시 전부 삭제 (확인 후 진행, 다시 Send 하면 복구)
  * API: `GET /tj_send_bridge/cache_info`, `POST /tj_send_bridge/cache_clean`

---
## [2.8.2] - 2026-07-20

### [Changed]

* `Send Bridge` 캐시 보관 정책 조정

  * 개수 상한 **500 → 5000** (실질 방어선은 용량이므로 넉넉하게)
  * 총 용량 상한 **1GB** 유지
  * **기간 만료 7일** 추가
  * 만료 기준은 '생성 후' 가 아니라 **'마지막 사용 후'** — 캐시 파일을 실제로 사용할
    때마다 mtime 을 갱신하므로, 저장해둔 워크플로우에서 계속 쓰는 이미지는 7일이
    지나도 삭제되지 않는다 (안 쓰는 것만 정리)
  * 어떤 규칙으로 정리하든 **최신 파일 1개는 항상 보존**

---
## [2.8.1] - 2026-07-20

### [Changed]

* `Send Bridge` 캐시 정리에 **총 용량 상한(1GB)** 추가

  * 기존에는 파일 **개수**(500개)만 제한해 용량을 보장하지 못했음 —
    고해상도 PNG 는 장당 수 MB 라 500개면 수 GB 가 될 수 있었다
  * 이제 개수와 총 용량 중 **어느 쪽이든 초과하면** 오래된 파일부터 정리하며,
    방금 저장한 최신 파일은 항상 보존한다
  * 참고: 영상은 원본 경로를 참조만 하고 복사하지 않으므로 이 폴더에 쌓이지 않는다
    (브리지 폴더는 이미지 텐서 캐시 전용)

---
## [2.8.0] - 2026-07-20

### [Added]

* **`Send (TJ)` / `Send Point (TJ)` 신규 노드 (Send Bridge)** — 하나의 캔버스 안에서
  서로 다른 워크플로우 그룹을 **큐 실행상 완전히 분리**하되 결과물만 전달

  * `Send Point` 는 실행 시 **자기 저장값만** 읽고 `Send` 를 그래프상 참조하지 않는다
    → 그룹A 를 재실행하지 않아도 그룹B 만 단독 큐 실행 가능
  * 전달은 큐 실행이 아니라 **API 한 번으로 값 복사** (연결이 아님)
  * `point_name` (고유 이름) 으로 `Send` 노드에 버튼이 생성됨. 이름이 비면 버튼 없음
    (노드 제목과 무관)
  * **타입별 미리보기**: IMAGE→이미지, VIDEO→플레이어, STRING→텍스트.
    수신 타입 라벨 표시 (`✅ IMAGE ← Send (TJ)`)
  * **영구 기억**: IMAGE/VIDEO 는 참조를, STRING 은 텍스트를 노드 위젯에 저장 →
    ComfyUI 재시작 / 워크플로우 재오픈 후에도 유지 + 미리보기 복원
    (LATENT 등 직렬화 불가 타입은 세션 한정)
  * **부분 실행**: 값이 없을 때 버튼을 누르면 전체 큐가 아니라 **그 Send 에 연결된
    상위 노드만** 실행 후 전달
  * 캐시는 `output/tj_send_bridge` (temp 는 ComfyUI 가 시작 시 삭제하므로 사용하지 않음)
  * CATEGORY: ` ✨ TJ_Node/Wireless` — 기존 Set/Get Registry 와 독립적으로 동작

### [Security]

원본 구현 검수에서 발견한 취약점을 편입 과정에서 수정:

* **임의 파일 쓰기 차단** — 클라이언트가 보낸 `sender_id` 가 저장 파일명에 그대로
  들어가 `../` 로 캐시 폴더 밖에 쓸 수 있었음. 파일명을 **내용 해시(content-addressed)**
  로 바꿔 클라이언트 입력이 경로에 전혀 들어가지 않도록 원천 차단 + 최종 경로
  realpath/commonpath 재검증
* **임의 파일 읽기 차단** — 아무 절대경로나 이미지 참조로 수용되어 `Send Point` 가
  임의 파일을 열 수 있었음. 참조는 브리지 폴더 또는 ComfyUI input/output/temp 내부로만
  해석 (검증된 `_tj_resolve_media_path` 재사용). 워크플로우에 주입된 조작 참조도 거부
* **경로 노출 제거** — API 응답/저장 참조에 절대경로를 넣지 않고
  파일명·상대경로·(filename, subfolder, type) 만 사용
* 라우트 등록을 `try/except` + 중복 가드로 감싸 실패해도 노드 로딩이 깨지지 않게 함

### [Fixed]

* **영상 전달이 매우 느리던 문제 (4.9초 → 1ms)** — VIDEO 객체 경로 탐색이
  `get_components()` 를 호출해 **영상 전체를 디코딩**하고 있었음.
  `get_stream_source()` 등 값싼 접근만 쓰는 `fast_video_source()` 로 대체
* **영상이 잘못된 파일로 해석되던 문제** — 위 디코딩 경로가 내장 메타데이터를 따라가
  실제 로드한 파일이 아닌 다른 파일을 반환했음
* 영상 파일이 이미지로 오분류되어 `Image.open()` 이 실패하던 문제 (확장자 기반 분류)
* 문자열이 불필요하게 세션 한정이던 문제 → 직렬화 가능하므로 영구 저장
* 워크플로우 재오픈 시 미리보기가 복원되지 않던 문제 — `nodeCreated` 는 위젯 값이
  복원되기 **전에** 호출되므로 `loadedGraphNode` / `afterConfigureGraph` 로 이동
* 영상 미리보기 하단에 큰 여백이 생기던 문제 (요소 높이를 px 로 고정)
* 새로 배치한 `Send Point` 노드가 과도하게 크던 문제 (400×200 → 210×58) —
  내부 슬롯을 단일행으로 바꿔 DOM 위젯 생성을 없애고 숨김 후 크기 재계산
* 같은 이미지를 보낼 때마다 캐시 파일이 중복 생성되던 문제 (25파일 43MB 중 고유 5개)
  → 내용 해시로 재사용, 500개 초과 시 오래된 파일 정리

---
## [2.7.0] - 2026-07-19

### [Fixed]

* **LLM/GGUF 노드 VRAM 처리 대폭 개선** (Prompt Studio / Image to Prompt / Prompt Enhancer / Scene Maker)

  * **vision 노드 재실행 시 clip 인코더가 CPU 로 fallback 해 수십~수백 배 느려지던 문제**
    (예: 654ms → 124초). 원인은 비전 chat handler 의 `_exit_stack` 이 `del` 로는
    닫히지 않아 clip/mtmd CUDA 컨텍스트가 완전히 해제되지 않던 것. 새 헬퍼
    `_free_chat_handler()` 가 `_exit_stack.close()` 를 명시적으로 호출해 해결 →
    재실행해도 clip 이 GPU 를 유지 (3회 연속 617/529/547ms 검증).
  * **실행 후 llama.cpp 모델 VRAM 이 해제되지 않던 문제**. `torch.cuda.empty_cache()`
    는 llama.cpp 의 자체 CUDA 컨텍스트에 무효 → `Llama.close()` 를 명시적으로 호출하도록
    `_free_llm()` 수정 (VRAM 이 baseline 으로 반납됨).

### [Added]

* GGUF 로드 직전 `_free_comfy_vram()` — ComfyUI 모델을 먼저 언로드해 VRAM 확보
  (이미지 생성 → LLM 전환 시 VRAM 충돌/로드 실패 방지).
* **`LLAMA_GPU_SETUP.md`** — llama-cpp-python GPU 빌드/설치 안내 (한/영). 왜 소스
  빌드가 필요한지, 사전 준비물, 문제 해결(temp 삭제·cublas 누락·VRAM 부족) 정리.

### [Changed]

* **`build_llama_gemma4.bat` 개선**

  * `pip install -e .`(editable) → **wheel 빌드 후 설치** 로 변경. editable 은 소스를
    `%TEMP%` 에 두어 Windows 가 temp 를 청소하면 `llama.dll not found` 로 깨졌음 —
    wheel 은 self-contained 라 재발 방지.
  * 임베디드 Python 경로를 스크립트 위치 기준 **자동 감지** (하드코딩 제거).
  * 빌드된 `.whl` 을 `wheels/` 에 보관 → 재빌드 없이 재설치 가능. `--no-deps` 로
    설치해 기존 numpy/torch 를 건드리지 않음.

---
## [2.6.9] - 2026-07-16

### [Fixed]

* `Resolution (TJ)` — Auto Set ON 시 **width 슬롯에만 화살표가 안 붙던 문제**

  * 프론트 버전에 따라 출력 라벨을 `name` / `label` / `localized_name` 중
    다른 필드에서 읽어, 한쪽 슬롯만 반영되던 현상 → **세 필드 모두 설정**
  * 화살표를 코어(`set_getnode_tj.js`)와 동일한 `▶` 로 통일
    (Multi Router 의 `▸` 와 코어의 `▶` 가 서로 달랐음)

---
## [2.6.8] - 2026-07-16

### [Fixed]

* `Resolution (TJ)` — Auto Set 이 **get_name 목록에 나타나지 않던 문제**

  * 원인 1: 코어의 `AUTO_SET_PROVIDER_TYPES` 에 `TJ_Resolution` **미등록**
    → Get 노드가 provider 로 인식조차 못 함. `set_getnode_tj.js` 에 추가
  * 원인 2: 등록 후 **Get / Multi Get 노드에 갱신 신호를 보내지 않음**
    → Multi Router 와 동일하게 `_syncWithSetNode` / `_rebuild` 호출 추가
  * 규약을 Multi Router(TJ) 기준으로 통일: 출력 라벨 `이름 ▸`,
    이름 중복은 캔버스 전체를 훑어 `_1`, `_2` … 로 회피

### [Removed]

* `Resolution (TJ)` 의 `setnode_name` 위젯 제거 — Auto Set 노드에는 불필요
  (해당 위젯은 Auto Set 없이 단일 슬롯을 지정하는 다른 성격의 노드용)

---
## [2.6.7] - 2026-07-16

### [Fixed]

* 하단 여백 재발 수정 (`Resolution (TJ)`, LoRA Analyzer 4종)

  * 2.6.6 의 "제한 재귀" 보정은 `setSize` 후 레이아웃 반영 전에 다시 측정해
    **같은 delta 를 반복 누적**하는 구조라 수렴하지 못했음
  * 반복 보정을 없애고 **한 번에 정확히 계산**하는 방식으로 변경:
    `overhead = 노드높이 − host높이` 를 실측 → `노드높이 = overhead + 콘텐츠높이`
  * 1 패스로 정확히 맞으므로 루프 자체가 불필요 → 프리즈도 구조적으로 불가

---
## [2.6.6] - 2026-07-16

### [Fixed]

* **캔버스 드래그 시 화면 프리즈** 수정 (`Resolution (TJ)`, LoRA Analyzer 4종)

  * 원인: 노드 높이 자동 보정의 무한 루프 —
    `ResizeObserver` 가 `host` 를 관찰 → `fitNode` 가 `setSize` → `host` 리사이즈 →
    RO 재발동 → … 수렴하지 못하면 영원히 반복되어 브라우저가 멈춤
  * `host` 관찰 제거로 피드백 고리를 끊고, 수렴은 `fitNode` 내부의
    **최대 6회 제한 rAF 재귀**가 담당하도록 변경 (무한 루프 구조적으로 불가)

---
## [2.6.5] - 2026-07-16

### [Added]

* `Resolution (TJ)` — **Auto Set (Wireless) 지원** (TJ 아이덴티티)

  * `auto_set` 토글 + `setnode_name` 위젯 추가
  * ON 시 `width` / `height` 출력이 Wireless Provider 로 자동 등록
    → `{이름}/width ▶`, `{이름}/height ▶`
  * Registry Name = Output Label = Get Selection Name 규칙 준수
  * 이름 중복 방지·fake-wire 복구는 기존 TJ 코어에 위임 (재구현 없음)

---
## [2.6.4] - 2026-07-16

### [Changed]

* `Resolution (TJ)` — 정보 표시 정리 (중복 제거)

  * 배수 버튼(8/16/32/64) 옆의 `비율 · MP` 표시 **제거** — 크기가 어차피 하단에 나옴
  * 하단 크기 라벨에 MP 를 함께 표시: `1360 × 2048 · 2.80 MP`

---
## [2.6.3] - 2026-07-16

### [Fixed]

* `Resolution (TJ)` — Custom Ratio 에서 **반대쪽 입력 필드가 갱신되지 않던 버그**

  * height 를 고치면 width 필드에 이전 값이 그대로 남아 있었음
    (미리보기·출력값은 정상이라 필드만 어긋남). width 수정 시에도 동일
  * 원인: 타이핑 중 필드가 튀는 걸 막으려고 입력 동기화를 **통째로** 껐던 것
  * 이제 **편집 중인 필드만** 제외하고 나머지는 실시간 갱신
  * 파생되는 쪽(자동 계산되는 값)은 스냅(8/16/32/64) 적용 —
    예: 2:3 에서 height 2048 입력 → width **1360**(16 배수)

---
## [2.6.2] - 2026-07-16

### [Changed]

* `Resolution (TJ)` — 비율별 대표 해상도를 **실제 생태계 버킷**으로 교체

  * 기존 수학적 progression 은 `1920×1088`, `1600×896` 같이 실제로 많이 쓰는
    사이즈를 만들어내지 못했음 (생태계 버킷은 정확한 비율이 아님 — 1920×1088 = 1.765)
  * LTX-2 / Z-Image / Klein / Flux / Krea2 / Qwen-Image / Ideogram 기준 값으로
    9개 비율 × 8개 해상도 **표를 하드코딩**
    - 16:9 → 832×464, 1280×720, 1344×752, 1536×864, **1600×896**, **1664×928**(Qwen),
      1792×1008, **1920×1088**(LTX-2/Flux)
    - 3:2 → 1248×832, 1344×896, 1536×1024(Ideogram), **1584×1056**(Qwen) …
    - 1:1 → 512² … **1328²**(Qwen), **1408²**(Flux) … 2048²
  * 세로 비율(9:16 / 2:3 / 3:4)은 가로 비율의 전치로 자동 생성

---
## [2.6.1] - 2026-07-16

### [Added]

* `Resolution (TJ)` — **비율별 대표 해상도 목록** 추가

  * 9개 비율 프리셋을 누르면 그 비율에서 자주 쓰는 **해상도 8개**가 목록으로 떠서
    바로 선택 가능 (클릭 시 하이라이트)
  * 기준값 512 / 768 / 1024 / 1280 / 1328 / 1408 / 1536 / 2048 을 각 비율에 적용
    (긴 변 = 기준값, 짧은 변은 비율 계산 후 16 배수 스냅)
    - 1:1 → 512×512 … 2048×2048
    - 16:9 → 1024×576, 1280×720, 1536×864, 2048×1152 …
    - 2:3 → 512×768, 688×1024, 1024×1536 …
  * 모드 3종으로 정리: **프리셋 목록** / Custom Ratio / Custom Resolution
    (모드별로 필요한 컨트롤만 표시)

---
## [2.6.0] - 2026-07-16

### [Added]

* `Resolution (TJ)` 신규 노드 — 비율/해상도 선택 DOM UI

  * 비율 프리셋 9종: 1:1, 16:9, 9:16, 2:1, 3:2, 2:3, 4:3, 3:4, 4:5 (도형 아이콘 포함)
  * **Custom Ratio** 모드: `RATIO [w] ⇄ [h]` + 기준 크기(512/768/1024/1536)
    → 한쪽 수치를 바꾸면 **나머지가 비율에 맞춰 자동 계산**
    (예: 2:3 에서 height 1536 입력 → width 1024 자동)
  * **Custom Resolution** 모드: WIDTH/HEIGHT 자유 입력 + 둘 사이 ⇄ 스왑
  * 스냅 8/16/32/64, 실시간 정보 표시 `2:3 · 1.57 MP`
  * 하단에 **비율대로 그려지는 미리보기 박스** + `1024 × 1536` 표기
  * 출력: `width`, `height` (INT)
  * TJ 브랜드 컬러(`#7612DA`) 적용, CATEGORY: ` ✨ TJ_Node/Utility`

---
## [2.5.5] - 2026-07-16

### [Fixed]

* LoRA Analyzer 4종 — **DOM 영역 하단 여백** 수정

  * 블록 수가 25/30/32 로 다른데도 4개 노드 높이가 **전부 동일**하고 하단에
    여백이 남던 문제: `node.computeSize()` 가 프론트 버전에 따라 DOM 위젯 높이를
    반영하지 못해 `wrap.scrollHeight` 가 0 → 고정 폴백(820)이 쓰이고 있었음
  * `computeSize` 의존을 제거하고, **실제 렌더된 host 높이와 콘텐츠 높이의 차이만큼
    노드를 보정**하는 방식으로 변경 (캔버스 줌 배율 보정 포함)
  * `ResizeObserver` 가 `wrap`(콘텐츠) + `host`(외곽) 를 함께 관찰해 delta≈0 으로 수렴

---
## [2.5.4] - 2026-07-16

### [Added]

* `Enhanced KSampler (TJ)` — `adv_text_scale` 추가 (Krea2 전용)

  * 원본 `Krea2T Enhancer Advanced` 의 `text_scale` 이식 — `txtmlp` 출력 전체 배율
  * `enhance_strength`(특정 청크 재가중)와 **독립 동작** → strength=0 이어도 단독 적용 가능
  * 범위 0.25~4.0 (기본 1.0)

### [Changed]

* `enhance_enabled` 를 `enhance_arch` **위로 이동**, OFF 시 enhance 관련 항목 **전부 숨김**

### [Fixed]

* `adv_late_layer_scale` 등 Klein 전용 노브가 krea2/zimage 에서도 계속 노출되던 문제
  — 최신 ComfyUI 프론트에서 `type="hidden"` 만으론 안 숨겨져 `hidden` 속성도 함께 세팅

---
## [2.5.3] - 2026-07-16

### [Fixed]

* `Enhanced KSampler (TJ)` — 노드 높이 자동 조정 제거

  * 옵션 표시가 바뀔 때마다 높이를 `computeSize` 로 되돌려서
    **latent preview 영역을 사용자가 늘릴 수 없던 문제** 수정
  * 이제 노드 크기는 **수동 조절**만 (옵션 표시/숨김은 그대로 동작)

---
## [2.5.2] - 2026-07-16

### [Changed]

* 미리보기 실패/미지원 표시의 **빨간 배경 → 검정**으로 변경 (`utility_node_tj.js`)

  * 여러 개가 동시에 뜨면 화면이 온통 빨개져 위압적이라는 피드백 반영
  * `Preview load failed` 배경 `#441111` → `#111111` (단일/그리드 미리보기 2곳)
  * `Unsupported Data Format` 패널 배경 `#220000` → `#111111`
  * 실패/로딩 배경을 동일하게 두고 **문구로 구분** (경고 문구 글자색은 유지)
  * Multi Image Loader 의 붉은 셀 하이라이트는 **삭제 선택 표시**라 그대로 둠

---
## [2.5.1] - 2026-07-16

### [Changed]

* `Enhanced KSampler (TJ)` UI 정리

  * `enhance_arch` 에서 `auto` / `off` 제거 → `krea2 / klein / zimage` 명시 선택
  * `enhance_arch` 바로 아래 **`enhance_enabled` 토글** 추가 (OFF = 표준 KSampler)
  * **선택한 아키텍처에 필요한 옵션만 표시** (JS 동적 표시) — Krea2 는 conditioning
    노브를 쓰지 않고, Z-Image 는 레이어 슬라이스가 없어 해당 노브 숨김
  * 모든 설정에 **영문 툴팁** 추가 (무엇을 조절하는지 설명)
  * 선택한 아키텍처와 실제 모델이 다르면 경고 후 증폭 생략(표준 KSampler)

---
## [2.5.0] - 2026-07-16

### [Added]

* `Enhanced KSampler (TJ)` 신규 노드 — 표준 KSampler + 프롬프트 반영 증폭 내장

  * `enhance_arch`: `auto / krea2 / klein / zimage / off` — **하나의 샘플러에서 골라 사용**
  * `auto` 는 모델 클래스로 아키텍처 자동 판별, 미매칭 시 표준 KSampler 로 안전 fallback
  * **Krea2**: MODEL 패치 — `txtfusion.forward` 런타임 교체, 12-tap→24청크 증폭 + 폭주 방지 클램프
  * **Klein**: CONDITIONING 연산 — Qwen3 3-레이어 슬라이스 스케일 + whiten/norm
  * **Z-Image**: CONDITIONING 연산 — 슬라이스 구조가 없어 아키텍처 중립 연산만 적용
  * 고급 노브 노출: `adv_active_scale`, `adv_per_token_whiten`, `adv_norm_equalize`,
    `adv_early/mid/late_layer_scale`(Klein 전용)
  * 출력에 `enhance_info` 추가 (감지/적용 아키텍처·강도 확인용)
  * 신규 CATEGORY: ` ✨ TJ_Node/Sampling`

### [Credits]

* 증폭 로직은 **capitan01R** 의 MIT 라이선스 프로젝트에서 이식했습니다.
  원저작권 고지는 `THIRD_PARTY_LICENSES.md` 및 소스 상단에 명시.

  * [ComfyUI-Krea2T-Enhancer](https://github.com/capitan01R/ComfyUI-Krea2T-Enhancer)
  * [ComfyUI-Flux2Klein-Enhancer](https://github.com/capitan01R/ComfyUI-Flux2Klein-Enhancer)

---
## [2.4.1] - 2026-07-16

### [Added]

* LoRA Analyzer — **아키텍처 불일치 경고** (`check_spec_fit`)

  * 4B/9B 처럼 구조만 다른 변형을 잘못 고르면 초과 블록이 조용히 버려져
    분석이 틀리게 나오던 문제를 방지
  * 예) Klein **9B LoRA 를 4B 노드**에 넣으면 키 64개가 무시됨 → 이제 감지·경고
  * 인식 블록이 0개면 "다른 아키텍처 LoRA일 수 있음" 안내
  * 경고는 노드 UI 상태줄 + `analysis_text` + 콘솔에 표시

---
## [2.4.0] - 2026-07-16

### [Added]

* **LoRA Analyzer 3종 신규 추가** — Krea2 와 동일한 UI/기능

  * `Klein 4B LoRA Analyzer (TJ)` — double 5 + single 20 = **25 블록**
  * `Klein 9B LoRA Analyzer (TJ)` — double 8 + single 24 = **32 블록**
  * `Z-Image LoRA Analyzer (TJ)` — layers **30** (Turbo/Base 공통)
  * 블록 수는 실제 LoRA 파일들로 교차 검증한 값
  * 카테고리: ` ✨ TJ_Node/Lora Analyzer`

### [Changed]

* LoRA Analyzer 공용 코어로 리팩터링 (중복 제거)

  * `nodes/lora/_lora_core.py` — 키 형식 무관 파서 + 효과 노름 + `BlockSpec`
  * `nodes/lora/_analyzer_base.py` — 노드 베이스 (ARCH 만 지정하면 동작)
  * Krea2 노드도 동일 코어 사용 (동작 동일)
* 지원 키 형식 확장: dot 표준 / kohya(`lora_down/up`) / **diffusers(`.lora.down.weight`)**
  / LoKr(`lokr_w1/w2`) / 단축형(`.A/.B`)
* Klein diffusers 네이밍(`transformer.transformer_blocks`,
  `transformer.single_transformer_blocks`) 별칭 자동 인식
* API 라우트 일반화: `/krea2analyzer/*` → `/tjlora/analyze`, `/tjlora/save_filtered`,
  `/tjlora/structure` (arch 파라미터)
* 프론트엔드 단일화: `web/krea2_analyzer.js` → `web/tj_lora_analyzer.js`
  (블록 수/섹션을 아키텍처별로 동적 렌더링, 섹션 토글 버튼 자동 생성)

### [Fixed]

* `use_original` 토글 라벨 i18n 적용 (하드코딩 한글 → 언어별 자동 전환)

---
## [2.3.7] - 2026-07-16

### [Added]

* `Krea2 LoRA Analyzer (TJ)` — `use_original` 토글 추가 (A/B 비교용)

  * 체크 시 내 블록 설정(config)은 UI에 **그대로 유지**하되, 큐 실행은
    필터 무시하고 **원본 LoRA(전체 ON·강도 1.0)**로 돌림
  * 원본 vs 내 조정본을 설정 손실 없이 즉시 오가며 비교 가능
  * 분석 텍스트에 현재 Mode(ORIGINAL/FILTERED) 표시

---
## [2.3.6] - 2026-07-16

### [Changed]

* `Krea2 LoRA Analyzer (TJ)` — impact 계산을 실제 효과 크기로 개선

  * 기존 `‖down‖·‖up‖`(상한)은 블록 간 차이가 뭉개져 40~60%로 평평하게 나옴
  * 실제 델타 `‖up @ down‖_F × (alpha/rank)` 로 변경 → 블록별 기여도가 또렷하게 분산
  * rank 공간 계산(`trace((uᵀu)(d dᵀ))`)이라 대형 mlp 도 빠름, kohya `alpha` 반영

---
## [2.3.5] - 2026-07-16

### [Changed]

* `Krea2 LoRA Analyzer (TJ)` — LoRA 키 형식 무관 분석/필터 지원

  * 기존엔 `diffusion_model.blocks.{N}....lora_A/B.weight`(dot) 한 형식만
    인식 → musubi-tuner 등에서 다른 옵션으로 학습하면 분석 0으로 실패
  * 이제 형식 자동 인식: **kohya**(`lora_unet_blocks_{N}_...lora_down/up`),
    **LoKr**(`lokr_w1/w2`), **단축형**(`.A/.B`), **dot 표준** 모두 지원
  * 블록 인덱스는 `blocks`/`layerwise_blocks`/`refiner_blocks` 를 `.`/`_`
    구분자 모두 허용하는 정규식으로 추출 (레이어 필터/부분 학습본도 정상)
  * `build_filtered_lora` 도 동일하게 형식 무관 처리 (down 쪽만 강도 스케일)

---
## [2.3.4] - 2026-07-16

### [Security]

* `Save & Preview Video (TJ)` read-side arbitrary file read 차단
  (ComfyUI-Manager 리뷰 지적사항)

  * `_tj_resolve_media_path()` 상대경로 분기가 `..` 를 거부하지 않아
    `../../../../etc/passwd` 등이 input/output/temp 루트 밖으로 빠져나가
    외부 파일로 인식 → temp 로 복사·노출되던 문제 수정
  * `..` 세그먼트 및 루트 밖 절대경로 거부, 최종 경로를
    `realpath` + `commonpath` 로 input/output/temp 내부인지 검증
  * `any_type` `video` 입력을 신뢰 불가 STRING 으로 취급

---
## [2.3.0] - 2026-07-14

### [Added]

* `Krea2 LoRA Analyzer (TJ)` 신규 노드 추가

  * Krea2 LoRA(`.safetensors`)를 32개 블록 단위로 분석 (Main 28 + TxtFusion Layerwise 2 + Refiner 2)
  * 블록별 기여도(impact) 시각화 — 임팩트 바 + 색상(파랑→빨강)
  * 블록별 ON/OFF + strength 조절 후 필터링된 LoRA 저장
  * 프리셋 저장/불러오기/삭제 (localStorage)
  * `🔍 Analyze` 버튼 — 워크플로우 실행 없이 API 직접 분석
  * 블록별 강도: 숫자 + 슬라이더 + `‹`/`›` 0.05 미세조정 + `⟲` 개별 리셋 (동기화)
  * Main/TxtF 토글 버튼, 최소 노드 폭 강제, TJ 브랜드 테마
  * 신규 CATEGORY: ` ✨ TJ_Node/Lora Analyzer`
  * 독립 파일 구조:

    * `nodes/lora/krea2_lora_analyzer.py`
    * `nodes/lora/__init__.py` (전용 API 라우트)
    * `web/krea2_analyzer.js`
  * **아이디어 출처(감사):** 블록 단위 LoRA 분석·필터링 아이디어는
    [comfyUI-Realtime-Lora](https://github.com/shootthesound/comfyUI-Realtime-Lora)
    에서 영감을 받음. **코드 미카피** — Krea2 LoRA 파일을 직접 분석해 처음부터 구현. 🙏

* `Universal Calculator (TJ)` 신규 노드 추가

  * 해상도(비율/메가픽셀) + 시간/프레임 통합 계산기
  * `0 = 빈칸(자동)` 규칙 — 원하는 칸만 입력하면 나머지 자동 계산
  * 비율 정수 표시(GCD 약분, 예: `2:3`) + 실시간 요약 패널
  * CATEGORY: ` ✨ TJ_Node/Utility`

### [Changed]

* `Prompt Enhancer (TJ)` / `Prompt Studio (TJ)`

  * Qwen3.5 계열의 "Thinking Process" 노출 대응 — assistant prefill로 non-thinking 출력 유도
  * `_strip_thinking_process_block()` 후처리 추가

### [Security]

* `Krea2 LoRA Analyzer` save 라우트 하드닝

  * 클라이언트 `save_path`를 loras 폴더 하위로 샌드박스 (commonpath 검증)
  * path traversal / 절대경로 / 타 드라이브 차단, `.safetensors` 확장자 강제

---
## [2.0.2] - 2026-06-11

### [Added]

* `Prompt Studio (TJ)`에 독립 입력 구조 추가

  * `get_name_prompt`

    * `raw_prompt_input` 전용 fake-wire 연결
  * `get_name_image`

    * `image` 전용 fake-wire 연결
  * 이미지 입력과 프롬프트 입력을 완전히 분리하여 사용 가능

### [Changed]

* `Prompt Studio (TJ)`

  * Prompt Enhancer / Image to Prompt 통합 구조 개선
  * 모드별 입력 처리 로직 분리
  * Prompt 입력과 Image 입력이 동시에 연결되어 있어도 각 모드는 자신의 입력만 사용하도록 변경

* `Z-Image Turbo (TJ)`

  * embedded get 연결 대상 수정
  * `get_name`이 `image` 입력 슬롯에만 연결되도록 변경
  * `global_prompt_input`은 STRING 입력으로 유지

### [Removed]

* `tj_cover_autoset_bridge.js` 제거

  * Cover AutoSet 우회 구조 제거
  * Native AutoSet Core 방식으로 통일

### [Fixed]

* `Save & Preview Image (TJ)`

  * dynamic get_name 검증 문제 수정
  * provider 값이 `(none)`으로 강제 리셋되며 발생하던 실행 오류 수정

* `Save & Preview Video (TJ)`

  * Video Preview 리사이즈 동기화 문제 수정
  * 노드 크기 변경 후 Preview 영역이 고정되던 문제 수정

* `Batch to Multi Image Output (TJ)`

  * embedded get_name provider reconnect 안정성 개선
  * provider scan 타이밍 문제로 인한 `(none)` 리셋 가능성 제거

* `Prompt Studio (TJ)`

  * seed 위젯 `control_after_generate` 지원 추가
  * ComfyUI Seed 증분 동작 정상화

* `Prompt Enhancer (TJ)`

  * seed 위젯 `control_after_generate` 지원 추가
  * Seed 증가 동작 정상화

* `Image to Prompt (TJ)`

  * seed 위젯 `control_after_generate` 지원 추가
  * Seed 증가 동작 정상화

* `utility_node_tj.js`

  * 구버전 embedded get receiver 로직 정리
  * provider scan 지연 시 `(none)` 강제 리셋 방지

* 전체 Fake-Wire Lifecycle

  * provider scan 실패를 provider 삭제로 판단하지 않도록 개선
  * reload-safe reconnect 안정성 향상
  * embedded get 노드들의 provider 유지 로직 통일

---

## [2.0.1] - 2026-06-11

### [Added]

* `Prompt Studio (TJ)` 신규 추가

  * `Auto / Prompt Enhancer / Image to Prompt` 모드 지원
  * 이미지 입력 자동 감지 기반 모드 전환
  * Prompt Enhancer / Image to Prompt UI 통합
  * 독립 파일 구조:

    * `tj_prompt_studio.py`
    * `web/tj_prompt_studio.js`

* `Prompt Show & Locker (TJ)` 추가

  * STRING 전용 Prompt 표시 노드
  * Show Any 스타일 Copy 버튼 기능 추가
  * Copy → Copied(0.8초) → Copy 복귀 애니메이션 지원
  * PAUSED 상태 전용 상태 메시지 UI 추가

* Rebels 기반 LLM 노드 TJ 리빌드

  * `Image to Prompt (TJ)`
  * `Prompt Enhancer (TJ)`
  * `Prompt Show & Locker (TJ)`

* LLM 공통 CATEGORY 추가

  * ` ✨ TJ_Node/LLM`

* TJ 테마 공통 적용

  * 배경색: `#000000`
  * 테마 컬러: `#7612DA`
  * 타이틀 텍스트: `#FFFFFF`

* `Time Segment List (TJ)` TJ Utility 카테고리 등록

  * CATEGORY:

    * ` ✨ TJ_Node/Utility`
  * TJ 컬러 테마 적용

### [Changed]

* `Image to Prompt (TJ)`

  * GGUF / llama.cpp backend 지원
  * ComfyUI TextGenerate backend 지원
  * `models/text_encoders` 경로 기반 모델 로딩 방식 적용
  * `mmproj_file` optional 지원 (`none` 가능)
  * `chat_handler` 기존 llama_cpp import 방식 유지
  * Advanced 설정 숨김/펼침 기능 추가
  * Advanced hide 시 노드 하단 여백 자동 축소
  * CLIP 연결 시 TextGenerate 모드 자동 전환 구조 적용

* `Prompt Enhancer (TJ)`

  * GGUF / llama.cpp backend 지원
  * ComfyUI TextGenerate backend 지원
  * `models/text_encoders` 기반 모델 로딩 구조 변경
  * `mmproj_file` 위젯 추가
  * Advanced 설정 숨김/펼침 기능 추가
  * CLIP 연결 시 TextGenerate 모드 자동 전환 구조 적용

* `Prompt Studio (TJ)`

  * Prompt Enhancer 모드:

    * 사용자 세로 크기 기억 및 복원
  * Image to Prompt 모드:

    * 기존 자동 높이 리셋 유지
  * 가로 크기 공통 유지 구조 적용

* `Prompt Show & Locker (TJ)`

  * 결과값 업데이트 시 사용자 노드 높이 유지
  * 초기 기본 노드 크기 유지
  * PAUSED 상태 메시지 자동 줄바꿈 적용
  * PAUSED 상태 메시지 TJ 보라색 컬러 적용

### [Removed]

* `tj_cover_autoset_bridge.js` 의존 제거
* LLM 노드 AutoSet 구조 제거

  * `auto_set`
  * `properties.auto_sets`
  * `syncGetNodesForAutoSets()`
* LLM 노드 AutoSet provider 등록 제거

  * 일반 `set_name / get_name` fake-wire 방식으로 변경

### [Fixed]

* `Show Any (TJ)` fake-wire reconnect 문제 수정

  * workflow reload 후 get_name 유지
  * provider scan 실패 시 `(none)` 강제 리셋 방지
  * fake-wire provider survival 개선

* `Scene Maker (TJ)` / `Z-Image Turbo (TJ)`

  * Cover AutoSet provider survival 문제 수정
  * provider cleanup 시 fake-wire 끊김 문제 수정
  * Multi Image Loader 방식 reconnect lifecycle 구조 적용

* `Image to Prompt (TJ)`

  * 메뉴 미등록 문제 수정
  * `VISION_TASK_OPTIONS` 참조 오류 수정

* `Prompt Show & Locker (TJ)`

  * PAUSED 상태에서 빈 데이터 downstream 출력 문제 수정
  * 큐 중단 UX 개선

* `Prompt Studio (TJ)`

  * 메뉴 등록 문제 수정
  * JS mode switching 구조 안정화
  * resize lifecycle 안정화

* `Time Segment List (TJ)`

  * JS 테마 누락 수정

---

## [2.0.0] - 2026-06-10

### [Added]

* TJ_NODE V2.0 개발 시작
* fake-wire 기반 wireless workflow 구조 확장
* Cover node rebuild 시스템 구축
* embedded get_name 구조 확장
* reload-safe reconnect lifecycle 구조 정리

### [Changed]

* `Scene Maker (TJ)` 리빌드
* `Z-Image Turbo (TJ)` 리빌드
* fake-wire provider lifecycle 구조 재정비

### [Fixed]

* workflow reload 시 get_name `(none)` 리셋 문제 수정
* provider cleanup 시 fake-wire 삭제 문제 수정
* reconnect lifecycle 안정화


# [2.0.0] - 2026-06-10

## [Added]

### TJ Cover System

* 외부 노드를 TJ_NODE 스타일로 확장 가능한 Cover 구조 추가
* 기존 노드를 직접 수정하지 않고:

  * Embedded Get/Set
  * Auto Set
  * TJ Theme
  * Widget Reorder
  * Output Label Sync
    적용 가능 구조 추가

### Smart Converter (TJ)

* 신규 Smart Converter (TJ) 노드 추가
* Any Type 입력 지원
* 출력 타입:

  * INT
  * FLOAT
  * STRING
  * TENSOR
* 문자열 숫자 자동 변환 지원
* dict/list/object 문자열 변환 지원
* 잘못된 타입 연결 방지 구조 추가
* TJ Set/Get 임베드 기능 추가
* 원하는 출력 타입 기준 auto set 지원

### Scene Maker (TJ)

* Keyframe Maker 기반 Scene Maker (TJ) 추가
* Embedded Get/Set 지원
* Auto Set ON/OFF 지원
* Translate 기능 추가
* 지원 언어:

  * KO
  * EN
  * JP
  * CN
* Clip 입력 override 기능 추가
* 버튼:

  * Refresh guide / summary
  * reuse brief as override(generated)
  * reuse Visual Beat as override(generated)

### Z-Image Turbo (TJ)

* Embedded Get/Set 지원
* Auto Set ON/OFF 지원
* Global Prompt Input 추가
* Positive Prompt Hide 기능 추가
* Negative Prompt Hide 기능 추가
* Textarea 사용자 리사이즈 지원
* 이미지 사이즈 표시 복구:

  * 자동:

    * width x height (ratio : mega size)
  * manual:

    * width x height (custom size)

### LTX2 TJ Sampler

* LTX2.3 Compact AV Sampler 기반 TJ 버전 추가
* 노드명:

  * LTX2. TJ Sampler
* Hide advanced settings 제거
* 모든 위젯 기본 표시
* Sigma 입력 시 기존 sigma widget hide 유지

### Preview / UI System

* Z-Image Turbo 초기 compact preview 사이즈 시스템 추가
* Preview visibility 제어 실험 구조 추가
* Preview draw 분리 파이프라인 연구 시작
* Separate preview rendering 구조 연구
* computeSize 기반 preview 영향 분석

---

## [Changed]

### TJ_NODE 공통 시스템

* CATEGORY 표기 통일:

  * " ✨ TJ_Node/Utility"
* TJ 컬러 시스템 공통 적용:

  * bgcolor: #000000
  * color: #7612DA
  * title_text: #FFFFFF

### Scene Maker (TJ)

* get_name 위젯 최상단 이동
* 위젯 레이아웃 전체 재정렬:

  * auto set
  * mode
  * translate
  * shot_count
  * seed
  * control after generate
  * text fields
  * buttons
* Placeholder 문구 수정:

  * product_brief_override → brief_override
  * shot_beats_override → Visual Beat_override

### Z-Image Turbo (TJ)

* widget 레이아웃 재배치
* batch size 위치 변경
* add lora 버튼 TJ 스타일 적용
* remove lora 버튼 red 스타일 적용
* preview 구조 수정 시도:

  * center-fit 구조 연구
  * node-size-independent preview 구조 연구
  * compact initial height 구조 적용
  * preview ON/OFF 구조 연구
  * node.imgs / node.images intercept 구조 연구
  * Save & Preview Image 방식 preview 비교 분석

### Auto Set System

* Auto Set 활성 시:

  * output name ▶ 표시 구조 추가
* OFF 시:

  * ▶ 제거

### Get / Set System

* Cover 노드에서도 TJ Set/Get 연결 가능 구조 추가
* get_name 리스트 연결 안정화 보강

### Preview Rendering

* Save & Preview Image (TJ) 스타일의 contain-center preview 구조 분석
* ComfyUI 기본 preview 구조 분석
* LiteGraph computeSize 영향 분석
* node.imgs / node.images 기반 preview resize 구조 분석

---

## [Removed]

### Z-Image Turbo (TJ)

* Preview ON/OFF widget 제거
* Experimental separated preview pipeline 롤백
* 강제 custom preview draw 구조 제거

### LTX2 TJ Sampler

* hide advanced settings 기능 제거

---

## [Fixed]

### Smart Converter (TJ)

* 타입 변경 후 출력 중단 문제 수정
* UI 잘림 문제 수정
* Status 영역 충돌 문제 수정
* output reconnect 문제 수정

### Scene Maker (TJ)

* auto set 동작 수정
* get_name 연결 오류 수정
* unexpected keyword argument 'Input image' 오류 수정
* 버튼 동작 복구:

  * reuse brief
  * reuse visual beat
  * refresh summary
* generated brief / beat 저장 구조 수정

### Z-Image Turbo (TJ)

* auto set 동작 수정
* default model/clip/vae 값 적용 구조 수정
* 초기 compact size 적용
* textarea width sync 수정
* hide 영역 resize 유지 구조 수정
* 이미지 사이즈 표시 위치 수정
* preview 초기 로드 높이 수정 시도
* preview width scaling 문제 분석
* preview computeSize 충돌 분석
* preview separate pipeline 충돌 분석
* preview node-size binding 분석
* preview center-fit draw 방식 분석

### Show Any (TJ)

* copy 버튼 위치 고정 버그 수정
* get_name disconnect 문제 수정

### Batch To Multi Output (TJ)

* auto_set 기본값 OFF 수정
* dynamic output refresh 안정화

### Embedded Get / Set

* none 상태 오류 수정:

  * get_name: 'TJ / BATCH' not in ['(none)']
* Cover 노드 auto registration 보강
* output arrow 표시 구조 보강

### General

* JS preview pipeline 충돌 분석
* ComfyUI default preview computeSize 영향 분석
* Separate preview rendering 구조 분석
* Save & Preview Image (TJ) preview 구조 비교 분석
* Preview resize loop 원인 분석

---

# [1.0.4] - 2026-06-09

## [Added]

### TJ VHS Hotkey Remote

* VHS 노드용 단축키 리모트 기능 추가
* 지원 기능:

  * play
  * mute
  * pause
  * sync preview
* 노드 선택 기반 단축키 제어 구조 추가

### Prompt Text (TJ)

* Copy All 버튼 추가
* Paste 버튼 추가
* Clear 버튼 추가
* 버튼 피드백 상태 표시 추가:

  * Copied
  * Pasted
  * Cleaned

### Batch To Multi Output (TJ)

* auto_set 기능 추가
* dynamic output count 지원

---

## [Changed]

### Prompt Text (TJ)

* 버튼 row 구조 변경
* DOM widget computeSize 구조 수정
* 노드 무한 세로 증가 문제 수정 시도

### Show Any (TJ)

* textarea resize 구조 수정
* copy 버튼 위치 동기화 수정
* compact layout 개선

### Utility Nodes

* UI spacing 구조 수정
* widget resize sync 보강

---

## [Fixed]

### Prompt Text (TJ)

* DOM widget height loop 수정
* node resize recursion 수정
* copy/paste button redraw 문제 수정

### Show Any (TJ)

* copy 버튼 위치 고정 버그 수정
* node resize 이후 버튼 위치 mismatch 수정

### Batch To Multi Output (TJ)

* auto_set 동작 오류 수정
* output refresh 충돌 수정

---

# [1.0.3] - 2026-06-08

## [Added]

### Eclipse Compatibility

* Eclipse SetNode 브리지 구조 추가
* TJ GetNode에서 Eclipse SetNode 수신 지원
* Eclipse / TJ 그룹 분리 표시 추가

### Realtime Wire System

* realtime hover wire 표시 기능 추가
* Realtime Wires View Mode ON/OFF 추가

### Dynamic Image Batch

* Eclipse save suffix 구조 추가

---

## [Changed]

### Set / Get System

* Disconnect Links 처리 방식 수정
* 자동 재연결 구조 개선
* provider lifecycle 개선

### Dynamic Image Batch

* scale method UI 정리
* image stack resize 구조 변경

---

## [Fixed]

### Eclipse SetNode

* 입력선 제거 시 리스트 사라짐 수정
* 삭제 후 ghost provider 남는 문제 수정
* reconnect 시 rebinding 실패 수정

### GetNode

* get_name 표시 오류 수정
* embedded get provider refresh 안정화

### Save & Preview Image (TJ)

* 좌측 키 입력 문제 수정
* ESC / 우측키 동작 안정화

---

# [1.0.2] - 2026-06-07

## [Added]

### Save & Preview Video (TJ)

* audio A/B preview 구조 추가
* video total frame output 추가

### Smart Show / Show Any

* audio preview 지원 추가

---

## [Changed]

### Video Preview

* original audio / A+B preview 구조 개선
* preview audio sync 구조 수정

---

## [Fixed]

### Save & Preview Video (TJ)

* video+audio mode 무음 문제 수정
* preview/save audio routing 수정

### Show Any (TJ)

* output redraw 문제 수정
* get_name restore 안정화

---

# [1.0.1] - 2026-06-06

## [Added]

### Multi Router (TJ)

* Auto Set 시스템 추가

### Dynamic Image Batch (TJ)

* save_path_opt 보안 패치 적용
* path traversal 방지 구조 추가

### Documentation

* README 보강
* Civitai.red 업로드 설명 추가
* GitHub README 스크린샷 가이드 추가

### TJ Shortcut Launcher (TJ) 신규 노드 추가
* 로컬 폴더 / URL 바로가기 버튼 기능 추가
* 설정 팝업 기반 Shortcut 관리 UI 추가
* 버튼 Description / Tooltip 지원
* JSON Export / Import 기능 추가
* 버튼 컬러 커스터마이징 기능 추가
* 텍스트 컬러 커스터마이징 기능 추가
* Color Picker UI 추가
* 버튼 순서 변경(▲ ▼) 기능 추가
* Save 저장 피드백(Saved!!) 애니메이션 추가

---

## [Changed]

### Set / Get

* Refresh ALL Get Nodes 기능 강화
* provider lifecycle 처리 개선

### UI Theme

* TJ_NODE 공통 컬러 적용 범위 확대

### TJ Shortcut Launcher (TJ)

* Add Images 스타일 기반 플랫 블루 버튼 디자인 적용
* 메인 버튼 UI 사이버틱 네온 스타일 개선
* Settings 버튼 디자인 통일
* 숫자 배지 좌측 정렬 및 원형 인디케이터 복구
* 버튼 이름 중앙 정렬 구조 적용
* 세로 높이만 자동 조절되도록 리사이즈 구조 변경
* 가로 크기 사용자 수동 조절 유지
* Save 동작을 저장 전용으로 변경 (자동 Close 제거)
* Close 버튼을 하단 중앙 구조로 변경
* Cancel 버튼 제거
* 설정 팝업 스크롤 구조 개선
* Settings 버튼 외곽선 컬러를 메인 버튼 border 컬러와 동일하게 변경

---
## [Removed]

### TJ Shortcut Launcher (TJ)

* tkinter 기반 Browse 기능 제거
* 버튼/텍스트 과도한 shadow 효과 제거
* Settings 버튼 고정 블루 외곽선 제거
---
## [Fixed]

### Dynamic Image Batch (TJ)

* 노드 높이 무한 증가 수정
* image stack resize 문제 수정

### SetNode

* 복사 시 이름 증가 구조 수정

### GetNode

* disconnect 후 none 상태 처리 수정

### TJ Shortcut Launcher (TJ)

* Settings 버튼 클릭 미동작 문제 수정
* 버튼 hover shadow offset 문제 수정
* 텍스트 이중 그림자 출력 문제 수정
* 노드 가로 축소 불가 문제 수정
* 버튼 개수 증가 시 설정창 스크롤 불가 문제 수정
* Settings 버튼 컬러 적용 누락 문제 수정
* textColor 변경 시 Settings border 컬러가 함께 변경되던 문제 수정
* Color Picker ZIP 생성 및 다운로드 링크 오류 수정

---

# [1.0.0] - 2026-06-05

## [Added]

### Initial TJ_NODE Release

* Dynamic Image Batch (TJ)
* Multi Image Loader (TJ)
* Multi Router (TJ)
* Set Node (TJ)
* Get Node (TJ)
* Multi Get Node (TJ)
* Save & Preview Image (TJ)
* Save & Preview Video (TJ)
* Prompt Text (TJ)
* Show Any (TJ)

### Core TJ_NODE System

* Embedded Get/Set 시스템
* Transparent Fake Wire 시스템
* Auto Set 시스템
* Refresh ALL Get Nodes
* Provider Lifecycle 관리
* Embedded Get Receiver 시스템

### UI / UX

* TJ_NODE 공통 컬러 시스템
* TJ_NODE CATEGORY 구조
* compact widget 구조
* dynamic output 구조
* realtime hover wire 구조

### Save & Preview

* keyboard navigation:

  * LEFT
  * RIGHT
  * ESC
* image overlay preview 구조 추가

### Show Any (TJ)

* any type 출력 미리보기 지원
* text / object / audio preview 지원

---

## [Changed]

### Set / Get Architecture

* TJ virtual wire 구조 적용
* physical auto connect 제거

### Embedded Get System

* refresh 구조 개선
* rebinding 구조 추가

---

## [Fixed]

### Get / Set

* provider ghost cleanup 수정
* reconnect refresh 안정화

### Save & Preview

* overlay resize 문제 수정
* preview redraw 안정화

### Show Any

* compact resize 구조 수정
* textarea sync 수정

---

## [0.6] - 2026-06-05

### [Added]

* VHS(VideoHelperSuite) Preview Hotkey Remote 기능 추가
* 선택된 VHS 노드의 preview를 키보드 단축키로 직접 제어하는 기능 추가
* `Space` 단독 입력으로 Play / Pause 제어 기능 추가
* `Alt + M` 으로 Mute / Unmute 기능 추가
* `Alt + H` 으로 Preview Hide / Show 기능 추가
* `Alt + O` 으로 Preview Open 기능 추가
* `Alt + S` 으로 Preview Save 기능 추가
* `Alt + C` 으로 Output Full Path 복사 기능 추가
* `Alt + Y` 으로 VHS Sync Preview 기능 추가
* `TJ_VHS_Hotkey_Remote.js` 독립 확장 파일 추가
* VHS 원본 수정 없이 외부 확장 방식으로 동작하는 구조 추가

### [Changed]

* VHS Preview 제어 방식을 우클릭 컨텍스트 메뉴 기반에서 단축키 기반 제어 방식으로 확장
* 선택된 VHS 노드만 반응하도록 입력 처리 구조 변경
* 텍스트 입력 중에는 단축키가 동작하지 않도록 이벤트 처리 방식 개선
* Pause 기능을 영상 편집 스타일 UX에 맞춰 `Space` 중심 구조로 변경

### [Fixed]

* VHS Preview 제어를 위해 매번 컨텍스트 메뉴를 열어야 하는 불편 문제 개선
* Space 키 반복 입력 시 Pause/Resume 연속 토글되는 문제 방지
* Preview Hide / Show 후 노드 높이 갱신 문제 수정
* 초기 버전에서 누락되었던 `Sync Preview` 기능 추가

---

# [0.5] - 2026-06-05

## [Added]

* MultiGet persistent slot architecture 추가
* slot entity 기반 lifecycle 추가
* Remove Slot 시스템 추가
* Compact Empty Slots 기능 추가
* Remove Last Slot 기능 추가
* slot persistence 구조 추가
* slot empty state 구조 추가
* slot context menu 시스템 추가
* TJ Node slot management menu 추가
* slot rename 구조 추가
* slot disconnect 구조 추가
* slot UUID 기반 reconnect 구조 추가

## [Changed]

* MultiGet 구조를 provider index 기반에서 persistent slot entity 기반으로 변경
* provider delete 처리 구조 변경
* provider rename 처리 구조 변경
* slot reorder 구조 개선
* slot remove 구조 개선
* MultiGet rebuild 구조 개선
* fake-wire reconnect 구조 개선

## [Fixed]

* MultiGet slot shift corruption 문제 수정
* provider 삭제 시 output 밀림 문제 수정
* provider rename 시 reconnect 끊김 문제 수정
* Compact Empty Slots 미동작 문제 수정
* Remove Last Slot 미동작 문제 수정
* slot remove 후 widget reorder 문제 수정
* slot remove 후 output reorder 문제 수정
* slot dot native menu callback 문제 우회 수정
* Smart Show embedded get 누락 문제 수정
* Smart Show AUDIO unsupported dict 문제 수정
* utility import failed 문제 수정
* preview reload restore 문제 수정

---

# [0.4] - 2026-06-04

## [Added]

* TJ_NODE 공식 문서 구조 추가
* Workflow Architecture 문서 추가
* Troubleshooting 문서 추가
* HTML5 UI System 문서 추가
* Save Pipeline 문서 추가
* Production Workflow Guide 추가
* Reload-safe workflow guide 추가
* TJ_NODE 개발 레퍼런스 문서 추가
* CATEGORY / node color 개발 규칙 문서 추가
* node style 통일 규칙 추가
* patch naming 규칙 추가
* V1.0 backup branch 규칙 추가

## [Changed]

* TJ workflow philosophy 문서화
* fake-wire internal 구조 문서화
* embedded get lifecycle 문서화
* provider registry 구조 문서화
* preview lifecycle 구조 문서화
* save pipeline architecture 문서화
* workflow section architecture 문서화

## [Fixed]

* embedded get 누락 문제 수정
* Save & Preview Image fullscreen 기능 누락 수정
* keyboard control 누락 수정
* preview grid 로직 누락 수정
* Smart Show preview restore 누락 수정
* Save & Preview Video embedded get reconnect 수정
* Smart Show AUDIO detect 문제 수정
* utility_node_tj.js restore 누락 수정
* preview startup size 문제 수정
* node resize 강제 변경 문제 수정

---

# [0.3] - 2026-06-03

## [Added]

* VHS Hotkey Remote 기능 추가
* preview/video keyboard shortcut 시스템 추가
* Save & Preview Video HTML5 video player 구조 추가
* audio controller UI 추가
* audio only mode 추가
* video decode → IMAGE batch 구조 추가
* Smart Show edit_mode 시스템 추가
* Smart Show copy button 추가
* Smart Show compact layout 추가
* Smart Show monospace text UI 추가
* Show ALL Wires 기본 구조 개선
* Realtime Wires View Mode 토글 구조 개선

## [Changed]

* Save & Preview Video viewer 구조를 전용 viewer 파일로 분리
* utility_node_tj.js 구조 분리
* Save & Preview Image preview grid 구조 개선
* Smart Show preview restore 구조 개선
* Save & Preview Video reload restore 구조 개선
* image/video mutex 구조 개선
* audio routing 구조 개선

## [Fixed]

* Save & Preview Video audio monitor 문제 수정
* A/B audio playback 문제 수정
* Save & Preview Video fake-wire reconnect 문제 수정
* preview reload 후 결과 유실 문제 수정
* Smart Show edit_mode 초기값 문제 수정
* fullscreen overlay close 충돌 문제 수정
* preview snapshot detach 문제 수정
* Save & Preview Video image input disconnect 문제 수정
* preview tab 이동 후 restore 실패 문제 수정
* Smart Show unsupported dict AUDIO 처리 문제 수정

---

# [0.2] - 2026-06-02

## [Added]

* Eclipse provider bridge 구조 추가
* TJ / Eclipse provider 구분 리스트 추가
* MultiGet provider grouping UI 추가
* Save Image(Eclipse Suffix-TJ) 추가
* Smart Converter(TJ) 초기 구조 추가
* Show Any(TJ) 초기 구조 추가
* Prompt Text embedded get 기능 추가
* Save & Preview Image embedded get 기능 추가
* Save & Preview Video embedded get 기능 추가
* Smart Show embedded get 기능 추가
* Smart Show universal preview 구조 추가
* Smart Show AUDIO / VIDEO / JSON preview 지원 추가
* Save & Preview Image fullscreen viewer 추가
* keyboard control 시스템 추가
* Smart grid preview 시스템 추가
* snapshot preview copy 시스템 추가
* preview reload restore 시스템 추가

## [Changed]

* MultiGet provider lifecycle 구조 개선
* embedded get UI를 전체 노드에서 통일
* Smart Show preview renderer 구조 개선
* fullscreen overlay 구조 개선
* preview fit-center 구조 개선
* node resize 구조 개선
* provider cleanup 구조 개선
* save filename alias 구조 개선

## [Fixed]

* embedded get provider none 처리 문제 수정
* Eclipse provider reconnect 문제 수정
* fake-wire transparent 표시 문제 수정
* fullscreen close 버튼 충돌 문제 수정
* preview overlay pointer conflict 수정
* Smart Show 하단 여백 증가 문제 수정
* Save & Preview Image resize jump 문제 수정
* preview reload 시 이미지 유실 문제 수정
* embedded get reconnect 불안정 문제 수정
* Save & Preview Image 좌측 키 이동 문제 수정

---

# [0.1] - 2026-06-01

## [Added]

* TJ fake-wire 기반 Wireless Routing System 추가
* Set Node (TJ) / Get Node (TJ) / Multi Get Node (TJ) 초기 구현
* transparent wire 시스템 추가
* Realtime Wires View Mode 기능 추가
* Show ALL Wires 디버그 모드 추가
* embedded get 시스템 초기 구현
* Auto Set 시스템 추가
* Multi Router(TJ) 추가
* Dynamic Image Batch(TJ) 추가
* Dynamic Image Batch(Eclipse-TJ) 추가
* Batch to Multi Image Output(TJ) 추가
* Save & Preview Image (TJ) 추가
* Prompt Text (TJ) 추가
* Smart Show (TJ) 추가
* Text Concatenate (TJ) 추가
* Save & Preview Video (TJ) 추가
* TJ_NODE 공통 노드 컬러 시스템 추가
* CATEGORY = " ✨ TJ Node/..." 구조 추가
* Eclipse SetNode compatibility 초기 지원
* Refresh ALL Get Nodes 기능 추가

## [Changed]

* workflow 구조를 visible wire 기반에서 wireless architecture 구조로 변경
* Set/Get 연결 구조를 fake-wire 기반으로 변경
* Preview 노드를 HTML5 overlay 기반으로 변경
* Save 구조를 Save Pipeline 구조로 변경
* provider registry 구조 개선
* preview snapshot 구조 개선

## [Fixed]

* Get provider reconnect 문제 수정
* fake-wire hover 표시 문제 수정
* workflow reload 후 provider reconnect 문제 수정
* embedded get reconnect 문제 수정
* preview overlay 충돌 문제 수정
* Multi Router Auto Set 연결 문제 수정
