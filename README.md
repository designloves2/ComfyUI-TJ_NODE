# ComfyUI-TJ_NODE
# ✨ TJ_NODE v2.46.0

## Large Scale Wireless Workflow Architecture Toolkit for ComfyUI

ComfyUI용 대규모 Wireless Workflow Architecture Toolkit
Large Scale Wireless Workflow Architecture Toolkit for ComfyUI

---

TJ_NODE는 단순 Utility Node Pack이 아닙니다.
TJ_NODE is not just another utility node pack.

TJ_NODE는 대규모 ComfyUI Workflow를 유지 가능한 구조로 만들기 위한 Architecture Toolkit입니다.
TJ_NODE is an architecture toolkit designed to make large-scale ComfyUI workflows maintainable.

---

<img width="2713" height="1640" alt="12b63f61-5a0b-4f77-9827-b4f0918e3299" src="https://github.com/user-attachments/assets/8de8b406-b1c3-4c12-98cb-3fc292f4df26" />

---

# 🆕 Latest Additions

가장 최근에 추가된 노드들입니다 (일부는 아직 릴리즈 전 / 테스트 중 — 버전 태그는
[CHANGELOG.md](CHANGELOG.md) 참고). 자세한 옵션은 하단 섹션 참고.
The newest nodes in the pack — some are pre-release / still being tested (see
[CHANGELOG.md](CHANGELOG.md) for exact version tags). See the sections below for full detail.

## 💬 LLM Chat (TJ) — LLM (TJ)에 붙이는 채팅창 — v2.46.0

`LLM (TJ)`의 `text` 출력을 `LLM Chat (TJ)`의 `text`에 연결하면 그 모델과 대화할 수 있습니다. 이전 대화를 기억하고, 메시지를 보내면 이 두 노드만 실행됩니다.
Connect the `text` output of `LLM (TJ)` to `LLM Chat (TJ)` and talk to that model. It remembers the conversation, and each message runs only these two nodes.

---

## 🧠 추론 단계 선택 · 로컬 LLM 함께 쓰기 — v2.45.0

LLM (TJ)와 Scene Maker (TJ)에서 `reasoning_effort`로 모델이 얼마나 생각할지 고릅니다(Open Router / Connect Custom). 목록에는 고른 모델이 지원하는 단계가 나옵니다.
Local LLM idle mode는 이제 Basalt를 일시정지하지 않고 모델만 내리므로, ComfyUI가 작업하는 동안에도 다른 앱이 Basalt를 깨워 쓸 수 있습니다. Scene Maker는 모델을 한 번만 올려 더 빨리 끝납니다.

`reasoning_effort` in LLM (TJ) and Scene Maker (TJ) sets how much the model thinks (Open Router / Connect Custom); the list shows the levels of the chosen model.
Local LLM idle mode now unloads Basalt instead of pausing it, so other programs can still use it while ComfyUI works, and Scene Maker loads the model only once per run.

---

## 🔒 보안: 로컬 기능의 접속 검사 — v2.44.0

Shortcut Launcher (TJ)는 ComfyUI가 실행 중인 PC에서 `127.0.0.1` / `localhost`로 연 화면에서만 동작합니다.
LLM (TJ), PromptDB, Asset Library, Video Grid Comparer, Image Folder Loader를 터널이나 다른 도메인 주소로 쓰려면 `<ComfyUI user 폴더>/tj_reflib.json`에
`{"allowed_origins": ["https://comfy.example.com"]}`처럼 그 주소를 넣으세요.
Shortcut Launcher only works in a page opened as `127.0.0.1` / `localhost` on the PC itself. To use the other local functions through a tunnel or another
domain name, add that address to `"allowed_origins"` in `<ComfyUI user folder>/tj_reflib.json`.

---

## 💤 Local LLM idle mode — 로컬 LLM이 GPU를 양보 — v2.43.0

그래픽카드 하나를 로컬 LLM과 ComfyUI가 나눠 쓸 때를 위한 설정입니다. Settings ⚙️ → **TJ_NODE → Local LLM idle mode**에서 켭니다(기본 꺼짐).
큐의 작업이 실행되기 직전에 **Basalt, LM Studio, Ollama**에 모델이 로드되어 있는지 보고, 있으면 내린 뒤 실행합니다. 큐가 끝나고 1분 뒤 같은 모델을 다시 올립니다.
로드된 모델이 없으면 아무것도 하지 않습니다. 답변을 쓰는 중이면 끝날 때까지 기다렸다가 시작합니다(최대 10분).

* Run 버튼, API, 웹앱이 보낸 작업에 모두 적용됩니다. LLM (TJ), Scene Maker (TJ), Ollama LLM Loader (TJ)가 그 로컬 LLM을 쓰면 그때만 잠깐 올렸다가 다시 내립니다.
* 내리는 중 / 답변을 기다리는 중 / 내려 둔 상태 / 다시 올릴 때까지 남은 시간 / 올리는 중이 화면 하단 가운데 한 줄로 표시됩니다(`💤 Basalt · unloading · 2 s`).
* Basalt API 키는 `Basalt API key file`에 키 파일 경로를 넣습니다. ONE STUDIO 노드에 이미 설정했다면 비워 두어도 됩니다.
* Basalt, LM Studio(0.4 이상), Ollama는 요청이 오면 모델을 스스로 다시 올립니다. 큐가 도는 동안 다른 프로그램이 요청하면 VRAM이 겹칠 수 있습니다.
* ONE STUDIO 노드(ComfyUI-TJ_NODE_STUDIO_ONE)와 함께 쓰려면 그 팩은 v1.102.7 이상을 권장합니다. 그보다 낮으면 스튜디오 노드가 Basalt를 일시정지해 그동안 다른 앱이 Basalt를 쓰지 못합니다. With ComfyUI-TJ_NODE_STUDIO_ONE, v1.102.7 or newer of that pack is recommended: older versions still pause Basalt, which blocks other programs meanwhile.
* `--multi-user`로 켠 ComfyUI에서는 `default` 사용자의 설정만 읽습니다.

For one graphics card shared by a local LLM and ComfyUI (Settings → TJ_NODE → Local LLM idle mode, off by default). Right before a queued job runs, a model loaded in
Basalt, LM Studio or Ollama on this PC is unloaded; the same model is loaded again 1 minute after the queue has finished. Nothing happens when no model is loaded, and an
answer that is being written is finished first (up to 10 minutes). A small line at the bottom center shows what is happening (unloading, waiting, loading again in N s, loading). It covers the Run button, the API and web apps alike.

---

## 🧠 LLM (TJ) 생각 끄기 · 샘플링 옵션 — v2.42.0

GGUF 모델이 이제 기본으로 생각 없이 바로 답합니다(`disable_thinking`, 예전 워크플로우 포함). 생각을 쓰려면 끄고, `reasoning_budget`으로 길이를 제한할 수 있습니다.
`repeat_penalty`, `present_penalty`, `top_p`, `top_k`도 조절할 수 있습니다.

GGUF models now answer without thinking by default (`disable_thinking`, also in older workflows); turn it off to let them think, with `reasoning_budget` as the limit.
`repeat_penalty`, `present_penalty`, `top_p` and `top_k` are adjustable too.

---

## 🖼 Image Folder Loader (TJ) — 폴더 이미지 순차 실행 — v2.41.0

폴더의 이미지를 이름순(1, 2, 10)으로 하나씩 실행하는 단독 노드입니다. Queue Loop나 인덱스 연결이 필요 없습니다.
`folder`를 넣고 **Start**를 누르면 이미지마다 워크플로우가 한 번씩 돌고 마지막에서 스스로 멈춥니다. **Stop**으로 중단합니다.
노드 아래 패널에 이미지 수(`10 images`), 실행 범위, 진행(`3 / 10`)이 표시됩니다.
Runs the images of a folder one by one in name order — no Queue Loop or index wiring. Type a folder, press **Start**: the
workflow runs once per image and stops by itself. The panel shows the image count, the range and the progress.

## 🎞 Film Grain (TJ) — GPU 필름 그레인 — v2.40.0

ComfyUI 기본 `GLSLShader` 대신 쓰는 필름 그레인 노드입니다. torch 연산만 쓰고 프레임을 몇 장씩 나눠 처리해서, 긴 고해상도 영상도 메모리가 출력 크기만큼만 듭니다
(1920x1088 240프레임이 약 12~17초). `animated`(기본 켬)는 프레임마다 다른 그레인을 넣고, 끄고 `seed` 0이면 모든 프레임이 같은 패턴입니다. `amount` 0이면 입력 그대로입니다.
Film grain on the GPU with torch only, a few frames at a time; every frame gets its own grain when `animated` is on.

---

## 🎞 Motion Smooth (TJ) — 프레임 수를 유지하는 모션 블러 — v2.39.0

영상의 해상도·프레임 수·fps·길이는 그대로 두고, 타이밍이 어긋난 프레임만 맞춘 뒤 **움직이는 곳에만** 자연스러운 모션 블러(180° 셔터처럼)를 더합니다.
움직임이 없는 곳은 원본 픽셀 그대로입니다. `blur_strength`(0~3, 기본 1.0)로 세기를 조절합니다. 0이면 블러 없이 원본과 같습니다.
RIFE 4.9 가중치(`rife49.pth`)가 필요합니다(없으면 오류 메시지에 위치 안내, 자동 다운로드 없음).
Keeps resolution, frame count, fps and length; fixes frames that are off their time slot, then adds motion blur only where things move (like a 180° shutter).

---

## 🖼 LLM 이미지 여러 장 · Multi Image Loader Pad — v2.38.0

`LLM (TJ)`는 연결할 때마다 이미지 슬롯이 늘어나고(최대 16), 크기가 달라도 잘리지 않고 한 번에 보냅니다. `max_image_px`는 모든 백엔드에 적용됩니다.
`Multi Image Loader (TJ)`의 `scale_method`에 `Pad`가 생겼고, 여백 색은 팔레트나 헥사코드로 고릅니다.
LLM (TJ) now takes several images in growing slots; Multi Image Loader can pad instead of crop.

---

## 🎥 Camera Control (TJ) — 3D 카메라 프롬프트 — v2.32.0

3D 패널에서 카메라를 조절하면 영어 카메라 문구가 나옵니다. `camera_prompt`를 `LLM (TJ)`의 `camera_info`에 연결하면 사용자 프롬프트와
묶어서 보냅니다. A 3D panel that writes the camera part of your prompt.
v2.33.0: 방향 문구가 left/right를 앞에 명시합니다(`a right front three-quarter view, ...`, v2.34.0에서 좌우 반전을 바로잡음 / left-right swap fixed in v2.34.0). View phrases now name the side first.

## 🧠 LLM (TJ) n_ctx 자동 조절 · 에셋 카테고리 관리 — v2.31.0

GGUF / llama.cpp의 `n_ctx`는 **최소값**입니다. 시스템 프롬프트·이미지·답이 더 크면 모델을 올리기 전에 자동으로 늘립니다
(`LLM (TJ)`, `Scene Maker (TJ)`). Reference Asset Library는 카테고리를 추가·이름변경·삭제·순서변경할 수 있습니다(REST, STUDIO_ONE 관리 화면용).
플로팅 TJ 메뉴에 `RTX Deblur`, `Moss Image ONE STUDIO`, `Vertex Image ONE STUDIO`를 추가했습니다.
`n_ctx` now grows automatically when the input needs it; library categories are editable.

## 🧩 H3 Image 프롬프트 포맷 — v2.30.0

`LLM (TJ)`의 `model_format`에 `H3 Image T2I` / `H3 Image R2I`(MiniMax H3 Image 공식 프롬프트, STUDIO_ONE 프롬프트 라이터와 동일).
결과는 JSON 응답의 `expanded_caption`만 반환하고, R2I는 이미지마다 `<Picture N>` 라벨을 붙여 보냅니다.

## 🎭 SCAIL-2 마스크 노드 · Node_Update.bat — v2.29.0

`Create SCAIL-2 Colored Mask (TJ)`(인물 가장자리를 N픽셀 확장/축소), `Mask Color Fill (TJ)`, LLM API 키 `customLLM/.env` 저장,
`Node_Update.bat`(더블클릭 업데이트), Wan SCAIL 샘플러의 32배수 보정과 마스크 경고.

## 🧠 LLM (TJ): Interrupt · 이미지 입력 속도 · chat_handler 기본값 — v2.28.0

실행 중인 GGUF / llama.cpp 생성을 Interrupt로 바로 멈출 수 있습니다. 이미지 입력 시 llama.cpp 배치 크기를 2048로 제한해서 큰 `n_ctx`에서도
VRAM이 넘치지 않습니다(이전엔 `n_ctx`에 비례해 느려짐). `chat_handler` 기본값은 `Qwen2.5-VL`이고(Gemma 4 / Qwen3.5 이미지 입력에도 맞음),
`strip_thinking`이 Gemma의 `<|channel>thought` 토큰을 지웁니다.

## 🧠 LLM (TJ): 프롬프트 항목 · 실시간 진행 로그 — v2.27.0

`model_format` / `aesthetic` / `vision_task` 입력(`api_base` 위)을 고르면 `nodes/llm/data/*.json`의 항목이 시스템 프롬프트 뒤에 붙습니다
(`vision_task`는 이미지를 연결했을 때만). GGUF / llama.cpp는 스트리밍으로 돌며 웹소켓 이벤트 `tj_llm_progress`(단계·토큰 수·속도)를 보내고,
콘솔에 `[TJ_LLM]` 요약 줄을 남깁니다. 다른 백엔드는 시작/끝 이벤트만 보냅니다. 여는 태그 없이 `</think>`만 있는 응답도 그 뒤의 글만 답으로 씁니다.

## 📊 PromptDBSave(TJ): JSON input · 저장 상태 창 — v2.23.0

`json_input` 슬롯에 STUDIO_ONE 이미지 노드의 `settings`(JSON 문자열)를 연결하면 model / seed / steps / cfg / sampler / scheduler /
positive / negative 위젯이 회색으로 비활성화되고 JSON 값으로 엑셀에 저장합니다. 노드 아래 상태 창에 `저장 완료`(초록) /
`저장 안 함`(노랑: BYPASS, 빈 JSON) / `오류`(빨강)가 매 실행마다 표시됩니다.

## 🎬 Scene Maker (TJ) 레퍼런스 제안 · Result pipe 아코디언 — v2.23.0

`suggest_references`(기본 켬)를 켜면 샷에 필요한 레퍼런스(인물·장소·소품·스타일)를 `provided image` / `existing` / `missing`으로 나누고,
`missing`에는 추천 이미지와 생성 프롬프트를 만듭니다. 키프레임 프롬프트에는 `@이름`이 들어가 Reference Asset Library의 `@별칭`으로
그대로 쓸 수 있습니다. `Scene Maker Result - pipe(TJ)`는 칸 제목(▾/▸)으로 접고 펼 수 있고 칸마다 높이를 조절할 수 있습니다.

## 🗂 Reference Asset Library · MiniMax H3 Reference / Image to Video (TJ) — v2.18.0 ~ v2.20.0

레퍼런스 이미지/영상/오디오를 한 번 등록해 ID로 재사용하는 라이브러리와, 프롬프트의 `@12` / `@별칭` / `@에셋이름`을
`<Picture i>`·`<Video k>`·`<Audio j>`로 치환해 코어 노드로 넘기는 H3 노드. `@` 토큰은 손으로 쓴 `<Picture 1>`과
픽셀 단위로 동일한 결과를 냅니다. v2.19.0부터 라이브러리는 `ComfyUI-TJ_NODE/assetDB`에 저장되고 첨부 한도(이미지 9 · 영상 3 ·
오디오 3)가 슬롯/프로젝트 추가 시점에 적용됩니다. v2.20.0: Asset Browser의 `+ Add ▾` 메뉴(`Single Image` / `Images as a set (2-10)` /
`Video` / `Audio` / `From Gallery` — STUDIO_ONE 갤러리 선택창 연동, 미설치 시 비활성화). 자세한 내용은 아래 [Reference Asset Library](#-reference-asset-library-tj--레퍼런스-에셋-라이브러리) 섹션.

## 🧠 LLM (TJ) — v2.18.0

`GGUF / llama.cpp` · `ComfyUI TextGenerate` · `Open Router` · `Connect Custom` 4개 백엔드를 고르는 범용 LLM 노드.
시스템 프롬프트 프리셋 저장/수정/삭제, API 키는 서버 메모리에만 보관.

## 🖼 Text Encode Qwen Image 2.1 (TJ) · RTX VSR 크기 지정 확장 — v2.18.0

`Batch to MinimaxH3` + `ModelSamplingFlux` + `Qwen Image 2.1 Cache` + `Text Encode Qwen Image 2.1`을 하나로 접은 노드.
Prompt Enhancer / Prompt Studio / Image to Prompt에 `Qwen Image 2.1 (T2I)` / `(Edit)` 포맷 추가(서술 프로즈는 항상 영어).
`RTX VSR (TJ)`에 `short edge` / `long edge` / `target dimensions (crop to fit)`(+ `crop_anchor`) 크기 지정 방식 추가.

## 🧴 Skin Retouch (TJ) — v2.17.0

`VRGDG-SeedVR2-TensorRT-Studio`의 non-generative 피부 보정 알고리즘(YCbCr 피부색 우도
마스크)을 ComfyUI IMAGE 텐서로 감싼 어댑터. 톤/잡티/번들거림/피부결만 건드리고 정체성은
안 바뀝니다. STUDIO_ONE의 MiniMax H3 Postprocess 체인용으로 만들어졌지만 어떤 그래프에도
독립적으로 배선 가능.

## 🧩 GGUF 프롬프트 라이터 파이프라인 안정화 — v2.16.0

MiniMax H3 브리프 생성이 빈 문자열/토막 문장만 나오던 문제의 근본 원인 4개(경로 해석,
잘못된 `folder_paths` 폴더 종류 조회, `stop` 리스트의 `</think>`가 실제 답변 직전에
생성을 끊던 문제, 단일-문단 정리 로직이 다중-문단 포맷을 통째로 잘라먹던 문제)를 STUDIO_ONE과
함께 추적해서 전부 수정. 자세한 내용은 [CHANGELOG.md](CHANGELOG.md) 2.16.0 참고.

## 🎨 RTX Deblur / RTX Denoise / RTX VSR (TJ) · KREA2 UNET/CLIP GGUF LOADER (TJ) — v2.15.0

NVIDIA VFX SDK 필터 3종을 독립 노드로 분리, Krea 2 GGUF UNET/CLIP 로더 추가(city96/
ComfyUI-GGUF의 아키텍처 허용 목록에 런타임으로 additively 추가). Floating Launcher에
ComfyUI Settings on/off 토글도 이때 추가.

## 📐 Video Resize (TJ) — v2.15.1

Long side/Short side/Ratio(센터크롭)/Mega Pixel/Width x Height 5가지 모드의 프레임 리사이즈
노드. `comfy.utils.common_upscale` 재사용.

## 🧬 LTX25 CLIP GGUF LOADER (TJ) — v2.14.0 / v2.14.1

LTX 2.5 gemma4 텍스트 인코더 GGUF 로딩 지원. v2.14.1에서 실제 4D/3D 텐서 크래시의 진짜
원인(LTX 2.5 확산 모델 GGUF 쪽 BF16 파라미터 dequant 누락)을 재진단해서 수정.

## 🎥 MiniMax H3 독립 캔버스 노드 세트 — v2.12.0 / v2.13.0

Prompt Queue, Sequencer, Audio Lock, One-Take Sampler, Output, Latent Continuation,
Save/Load Latent Checkpoint — One-Take latent-continuation 파이프라인을 올인원 스튜디오
노드 밖에서도 순정 캔버스 배선만으로 쓸 수 있게 분리. 상세는 하단 "MiniMax H3 독립 캔버스
노드 세트" 섹션 참고.

## 🔀 Multi Switch (TJ) — v2.11.0

A/B 두 입력 중 하나를 고르는 스위치. 핵심은 **선택되지 않은 쪽에 연결된 상위 노드 체인을
아예 실행하지 않는다**는 것 — 큐 전송 직전 프론트엔드가 prompt JSON에서 미선택 브랜치를
통째로 잘라내므로, 모델 로드처럼 무거운 노드가 A/B 양쪽에 물려 있어도 선택 안 된 쪽은
VRAM에 올라가지도 않는다. 단순 Bypass와 다르다.

- 그룹 = `{A_n, B_n}` 입력 2개 + `output_n` 출력 1개, 최대 12그룹
- `[+ Group]` / `[- Group]` 버튼, 우클릭 → `🗑 Delete Group...`로 임의 그룹 삭제(연결 유지한 채 재번호)
- `toggle_mode`: `Global`(전체 공유) / `Per-Group`(그룹별 개별 스위치)
- 선택된 쪽이 미연결이면 그 그룹만 조용히 통과 처리 — 에러 없음
- 서브그래프 안에 넣어도 정상 동작 (합성 노드 ID 처리)

A/B switch whose unselected branch is pruned out of the queued prompt entirely, so heavy
upstream nodes on the other side never load. Up to 12 groups, Global / Per-Group modes.

## 🎬 Batch to MinimaxH3 (TJ) — v2.11.0

`Batch to Multi Image Output (TJ)`의 파생 노드. 출력 상한을 12로 낮추고, **배치 수량을
초과하는 출력은 검정 이미지 대신 `None`을 반환**한다.

`MiniMax H3 Reference to Video` 같은 Autogrow 계열 노드는 `None`을 "그 슬롯 미연결"로
처리하도록 설계돼 있어서, 배치 3장을 넣고 출력 9개를 연결해도 나머지 6개는 조용히 빈 슬롯이
된다(검정 프레임이 레퍼런스로 들어가지 않는다).

> ⚠️ `PreviewImage`처럼 `None`을 받지 못하는 단일값 소비 노드에 직접 연결하면 그쪽에서
> 에러가 난다. 여러 optional 슬롯을 묶어 받는 노드 전용이다.

## 📊 PromptDBSave(TJ) / PromptDBLoader(TJ)

워크플로우에서 생성한 프롬프트/설정값/결과 이미지를 엑셀(xlsx)로 누적 기록하고, 다시
불러와 재사용하기 위한 2노드 세트.

* **PromptDBSave(TJ)** — 이미지 배치를 받아 이미지마다 한 행씩(썸네일 포함) 엑셀에
  누적. ID 자동 증가, 파일 잠김 시 재시도, positive/negative/model/seed/steps/cfg/
  sampler/scheduler/기타 설정/메모까지 기록.
* **자동 추출(`auto_extract`, 기본 켜짐)** — 실행 중인 워크플로우 그래프를 `images`
  입력에서 거슬러 올라가 설정값을 스스로 채웁니다. 메인/리파이너가 함께 있으면
  **EmptyLatentImage에서 시작하는(denoise 1.0) 샘플러**를 메인으로 판정해 주 컬럼에
  기록하고, 리파이너는 `extra_settings`에 요약으로 덧붙입니다. 그래야 행끼리 값을
  비교할 수 있습니다. 직접 **연결한** 입력은 항상 자동보다 우선하고, 자동으로 찾지
  못한 항목은 위젯 기본값(steps 8 / cfg 1.0 / euler / simple)이 그대로 남습니다.
* **SAVE / BYPASS 토글** — BYPASS로 두면 아무것도 기록하지 않고 이미지를 그대로
  통과시킵니다. 노드를 그래프에서 뺄 필요 없이 기록만 잠시 끌 때 씁니다.
* **`json_input`(v2.23.0)** — STUDIO_ONE 이미지 노드의 `settings` JSON(`model, seed, steps,
  cfg, sampler, scheduler, positive_prompt, negative_prompt`)을 연결하면 해당 8개 위젯이
  비활성화되고 JSON 값으로 저장합니다(`model`→model_name, `sampler`→sampler_name).
  `{}`나 빈 값이면 저장하지 않고 건너뜁니다.
* **저장 상태 창(v2.23.0)** — 노드 아래 칸에 실행마다 `저장 완료: N행 → 파일` /
  `저장 안 함: 사유` / `오류: ...`가 색으로 표시됩니다.
* **PromptDBLoader(TJ)** — 사진 라이브러리 앱처럼 썸네일 그리드로 기록된 행을
  훑어보는 조회 노드. 클릭으로 선택(다음 실행에 반영), 더블클릭으로 상세 팝업을 열어
  값 수정 후 저장(해당 행만 갱신)하거나 그 행을 삭제. `TJ_PROMPT_PIPE` 소켓으로 값
  전체를 한 번에 다른 노드에 전달 가능.
* 출력은 **`positive_prompt` 와 `pipe` 두 개뿐**입니다. 나머지는 아래 브릿지가
  담당합니다.
* **PromptDBBridge(TJ)** — `pipe` 하나를 받아 11개 필드로 풀어주는 브릿지. 캔버스를
  가로지르는 선은 pipe 하나만 쓰고, 값을 실제로 쓰는 위치 옆에서 펼치는 용도입니다.
  `pipe`를 그대로 다시 출력하므로 브릿지를 이어 붙일 수도 있습니다.
  `sampler_name`·`scheduler`·`model_name`·`note` 는 와일드카드 타입이라 KSampler 나
  체크포인트 로더의 **COMBO 입력에 바로 연결**됩니다(STRING 이면 연결 자체가 막힙니다).
  `note`는 원래 "원본 경로"(source_path)였던 자유 메모 칸으로, 사용자가 출력하고 싶은
  아무 값이나 넣는 용도입니다 — 엑셀 컬럼 이름도 "메모"로 바뀌었습니다(기존 파일은
  다음 저장 때 라벨만 자동으로 갱신, 데이터는 그대로).
* 세 노드 모두 TJ_NODE 무선 Set/Get을 지원합니다 — Save는 `get_name`(IMAGE 수신) /
  `setnode_name`(송신), Loader와 Bridge는 `auto_set`으로 출력 전체를 이름으로 발행
  (`PDB_*` / `PDBB_*`). `get_name` 목록은 타입이 맞는 프로바이더만 표시됩니다.
* 상세 팝업에서 **썸네일을 직접 교체**할 수 있습니다. 이미지 선택 창은 Multi Image
  Loader의 Add image와 같은 방식이며, 대상은 **output 폴더로 한정**됩니다(최신 파일
  우선 정렬, 하위 폴더 탐색 가능). 교체하면 사이드카와 엑셀에 임베드된 이미지가 함께
  갱신됩니다. 교체 시 **크기를 직접 지정**할 수 있습니다(v2.11.0 — 이전에는 고정 크기).
* **카드를 다른 라이브러리로 이동** (v2.11.0) — 상세 팝업의 `➡ 라이브러리 이동`으로
  행과 썸네일을 통째로 다른 워크북으로 옮깁니다. 대상에 먼저 기록한 뒤 원본을 지우는
  순서라, 중간에 실패해도 데이터가 사라지지 않습니다.
* **썸네일 크기 분리** (v2.11.0) — 갤러리에 보이는 썸네일(기본 256px)과 엑셀에 임베드되는
  이미지(128px 상한)를 따로 관리합니다. 보기는 크게, 파일 크기는 작게. 원본보다 크게
  늘리지는 않습니다.
* **메모를 카드 제목으로** (v2.11.0) — `note`에 내용이 있으면 썸네일 카드 아래에 프롬프트
  대신 메모가 표시됩니다(비어 있으면 기존처럼 프롬프트). 검색 대상에도 메모가 포함됩니다.
* **정렬 토글** (v2.11.0) — 갤러리 그리드를 오름차순/내림차순으로 전환합니다.
* **이미지 표시** (v2.11.0) — 상세보기는 원본 비율 그대로 보여줍니다(정사각형 크롭 없음).
  그리드 카드 썸네일은 정사각형을 유지하되 **상단 기준**으로 잘라서, 인물 사진에서 얼굴이
  잘리지 않습니다.
* **라이브러리 관리** — 📚 pill을 누르면 활성화된 라이브러리만 나오는 빠른 전환
  메뉴가, ⚙ 버튼을 누르면 가져오기·백업·순서 변경·활성/비활성 토글이 있는 설정
  모달이 열립니다. 경로를 직접 입력할 일은 없습니다. 이름과 파일은 모두 중복 등록이
  차단됩니다. **등록된 라이브러리 이름 변경**(파일명은 그대로)과, 등록 목록 전체를
  JSON으로 **내보내기/가져오기**할 수 있습니다(v2.11.0 — 가져오기는 병합 방식이며 이름이
  겹치면 자동으로 접미사를 붙입니다). 워크북 단위 zip 백업과는 별개입니다.
* **백업** — 라이브러리 행의 ⬇ 버튼은 워크북과 썸네일을 묶은 `.zip`을 브라우저로
  내려받습니다(임의 경로 쓰기가 아니라 다운로드).
* **저장 위치는 `promptDB/` 폴더로 고정** — 이 노드가 읽고 쓰는 모든 xlsx는
  커스텀 노드 폴더 아래 `promptDB/` 안에만 존재합니다. 하위 폴더는 자유롭게 만들 수
  있고, 폴더 밖을 가리키는 경로는 거부됩니다. 예시로 `Anime Style.xlsx`,
  `Photography.xlsx` 두 개가 들어 있습니다.
* 썸네일은 `promptDB/_tj_thumbnails_tmp/<워크북 이름>/` 에 라이브러리별로 분리 보관되고,
  사라졌을 경우 엑셀에 임베드된 이미지에서 자동 복구됩니다.
* 두 노드가 컬럼 순서(`HEADERS`)를 공유하는 단일 소스 — 엑셀 파일 하나가 곧 카테고리.
* CATEGORY: `✨ TJ_Node/Utility`, `openpyxl` 필요(자동 설치됨).

## 🧪 TQD Score Estimate (TJ) — 실험적, 테스트 중

로컬 Vision-LLM(Qwen3-VL/Qwen2.5-VL GGUF 등)으로 이미지를 채점해서 **Krea2 LoRA 학습용
TQD(Timestep-aware Quality Decoupling) 데이터셋**을 만드는 노드입니다. `structure_score`
(구도/자세)와 `detail_score`(얼굴/디테일)를 이미지별로 매겨서, 완벽하지 않은 데이터도
버리지 않고 각 이미지가 강한 축에 맞는 diffusion timestep 구간에 집중적으로 노출시키는
학습 방식(arXiv:2603.25527, "Beyond the Golden Data: Resolving the Motion-Vision Quality
Dilemma via Timestep Selective Training")을 이미지 도메인에 맞게 적용한 것입니다.

* Multi Image Loader (TJ)에서 배치를 받아 **이미지 1장씩 순차 채점**(로컬 VRAM 보호 — 절대
  배치로 한 번에 넣지 않음), 완료마다 미리보기+점수를 노드에 바로 표시.
* `output_dir` 한 곳에 이미지 원본 + 캡션(.txt) + `tqd_scores.jsonl`을 함께 저장.
  `image_file`/`structure_score`/`detail_score` 3개 키만 있는 순수 JSON Lines 형식.
* 이미 채점된 이미지는 스킵, 이미지 수와 점수 항목 수 불일치를 자동 검증(학습 시작 시
  오류로 이어지는 걸 미리 방지).
* 모든 모델/백엔드 설정은 노드 안의 ⚙ 버튼 팝업에서 관리, "Save as Default"로 다음에
  새로 만드는 노드에도 자동 적용.
* 이 노드가 만든 데이터셋은 [designloves2/musubi-tuner-gui (tj-custom 브랜치)](https://github.com/designloves2/musubi-tuner-gui/tree/tj-custom)에서
  실제 Krea2 LoRA 학습에 사용하며 **현재 테스트 진행 중**입니다.

## 🔒 Shortcut Launcher (TJ) 보안 수정 (v2.9.2)

`/tj/shortcut/open`이 원격/CSRF 요청으로 로컬 파일·프로그램을 실행할 수 있던 문제를
수정. 이제 로컬(loopback) + 동일 출처 요청만 허용됩니다. 자세한 내용은 CHANGELOG 참고.

## 🖼 Multi Image Loader (TJ) 업데이트

* 파일 피커 **정렬**(이름/시간/종류 × 오름/내림, 폴더는 항상 최상위) + **폴더 북마크**
  (input/output/download 한정, 삭제된 폴더는 자동으로 목록에서 제거)
* **`FILENAMES`** 출력 슬롯 추가 — 로드된 이미지들의 원본 파일명(줄바꿈 구분)
* 로컬 업로드는 **이미지 파일만** 허용 (서버측 검증 포함)
* **원격/고지연 환경에서 파일 피커가 매우 느리던 문제 해결** — 썸네일을 원본 그대로
  서빙하던 방식에서, 서버가 실제로 리사이즈한 작은 JPEG 을 디스크에 캐시해 내려주는
  전용 엔드포인트로 교체(`Cache-Control: immutable` 로 브라우저도 재요청 없이 캐시
  재사용). 실측 원본 95KB → 썸네일 3KB, 재조회 시 서버 0.003s·브라우저 1ms.

## 💾 Save With Original Names (TJ)

배치의 각 이미지를 **원본 파일명 그대로** 저장하는 신규 노드. `Multi Image Loader` 의
`FILENAMES` 출력을 그대로 연결해서 씁니다. output 하위 폴더로 저장 위치 격리,
확장자 원본유지/선택, 덮어쓰기/자동번호 선택 가능.

## 🔢 Index LoRA Loader Counter (TJ)

Index LoRA Loader 의 활성 LoRA 개수(`[none]` 제외)를 **그래프 연결 없이** 실시간으로
추적하는 신규 노드. Queue Loop 의 `queue_count`/`end_index` 에 연결해 로라 개수만큼
자동으로 큐를 돌리고 싶을 때 씁니다 — Index LoRA Loader 를 직접 연결하면 Queue Loop
과 순환 참조가 생겨 ComfyUI 가 실행을 거부하므로, 이 노드는 그래프 링크가 아니라
캔버스에서 대상 로더의 위젯 값을 JS 로 직접 읽는 방식으로 그 문제를 피합니다.

## 🔧 Queue Loop (TJ) — 연결된 입력 처리 수정

`queue_count`/`start_index`/`end_index`/`step` 이 다른 노드(Index LoRA Loader Counter
등)에 연결되어 있어도 Reset/Start 가 연결 전 타이핑값을 쓰던 문제를 수정. 이제 연결된
원본 노드의 현재 값을 **워크플로우 실행 없이 즉시** 반영합니다.

## 🧩 그 외 안정성 수정

* **Resolution (TJ)** — 새로고침/워크플로우 재로드 시 항상 1:1 로 초기화되던 문제 수정
* **LoRA Analyzer** 4종 — `use_original` 아래 UI를 **아코디언**으로 접기/펴기 가능,
  상태는 워크플로우에 저장되어 유지
* **Smart Show (TJ)** — 사용자가 조절한 노드 크기가 로드 시 손상되던 문제, Edit 모드
  중 새 입력이 편집 내용을 지우던 문제 수정
* LLM 노드들의 `clip_loader_type` 을 ComfyUI 에서 동적으로 조회하도록 변경(오타 수정 +
  `krea2` 추가), `model_format` 목록에 **KREA2 (Prompt Enhance)** 추가

---

## 📮 Send (TJ) / Send Point (TJ) — Send Bridge

한 캔버스 안의 서로 다른 워크플로우 그룹을 **큐 실행상 완전히 분리**하면서 결과물만 전달하는 노드 쌍.
Transfer results between workflow groups on one canvas while keeping their queue execution fully separate.

* **큐 분리가 핵심** — `Send Point` 는 실행 시 자기 저장값만 읽고 `Send` 를 그래프상 참조하지 않습니다.
  덕분에 **그룹A(생성)를 다시 돌리지 않고 그룹B(업스케일 등)만 단독 실행**할 수 있습니다
* 전달은 큐 실행이 아니라 **버튼 클릭 = API 한 번으로 값 복사** (연결이 아님)
* `point_name` (고유 이름)으로 `Send` 노드에 **버튼이 자동 생성** — 이름을 비우면 버튼이 생기지 않습니다
* **타입별 미리보기**: 🖼 IMAGE → 이미지 · 🎬 VIDEO → 플레이어 · 📝 STRING → 텍스트
  (수신 타입도 함께 표시: `✅ IMAGE ← Send (TJ)`)
* **영구 기억** — 받은 값이 워크플로우에 저장되어 **ComfyUI 재시작·재오픈 후에도 유지**되고
  미리보기까지 복원됩니다 (LATENT 등 직렬화 불가 타입은 세션 한정으로 표시)
* **부분 실행** — 아직 값이 없을 때 버튼을 누르면 전체 큐가 아니라
  **그 Send 에 연결된 상위 노드만** 실행한 뒤 전달합니다
* 캐시는 `output/tj_send_bridge` 에 **내용 해시로 중복 없이** 저장(자동 정리: 미사용 7일·총 1GB·5000개 상한), 경로는 ComfyUI 허용 폴더 내부로 제한
* 영상은 원본 경로를 **참조만** 하고 복사하지 않습니다 (캐시 폴더는 이미지 전용)
* `Send (TJ)` 타이틀의 **`?` 버튼** → 캐시 현황(파일 수·용량) 확인 및 **수동 정리**(부분/전체)
* `Send Point (TJ)` 의 **출력 On/Off 토글** → OFF 시 이후 그래프 실행을 차단 (값은 유지, 값이 없어도 에러 없음)
* 기존 `Set/Get Node (TJ)` 와는 **독립적인 별도 시스템** — 서로 간섭하지 않습니다
* CATEGORY: `✨ TJ_Node/Wireless`

## 📐 Resolution (TJ)

비율 프리셋 + 실제 생태계 버킷 해상도 + 커스텀 비율/해상도를 하나의 DOM UI로 고르는 노드.
Ratio presets, real ecosystem-bucket resolutions, and custom ratio/resolution — all in one DOM UI.

* **9개 비율 프리셋**(1:1, 16:9, 9:16, 2:1, 3:2, 2:3, 4:3, 3:4, 4:5), 클릭 시 그 비율의 **대표 해상도 8개** 목록 표시
* 해상도 값은 LTX-2 / Z-Image / Klein / Flux / Krea2 / Qwen-Image / Ideogram 등 실사용 버킷 기준 (예: `1664×928`, `1920×1088`)
* **Custom Ratio**: `RATIO [w] ⇄ [h]` + 기준 크기 — 한쪽 값만 입력하면 나머지가 비율에 맞춰 자동 계산
* **Custom Resolution**: 자유 입력 + ⇄ 스왑
* 스냅 8/16/32/64, 비율대로 그려지는 미리보기 박스, **Auto Set** 지원 (`width ▶`, `height ▶`)
* CATEGORY: `✨ TJ_Node/Utility`

## 🎛 Enhanced KSampler (TJ)

표준 KSampler + 아키텍처별 프롬프트 반영 증폭(enhancer)을 하나의 노드에 내장.
A standard KSampler with a selectable per-architecture prompt-adherence enhancer built in.

* `enhance_arch`: `krea2 / klein / zimage` 중 선택 — 로드된 모델에 맞는 것만 고르면 됨
* `enhance_enabled` 마스터 토글 — OFF 시 표준 KSampler와 완전히 동일하게 동작
* 선택한 아키텍처에 **필요한 옵션만 표시**(다른 아키텍처 노브는 자동 숨김), 전 옵션에 영문 툴팁
* Krea2: `txtfusion` 텍스트 청크 증폭(+`text_scale`) / Klein: Qwen3 레이어 슬라이스 스케일 / Z-Image: 중립 conditioning 연산
* 선택 아키텍처와 실제 모델이 다르면 감지·경고 후 안전하게 표준 동작으로 fallback
* 노드 높이는 수동 조절 — latent preview 영역을 원하는 만큼 확보 가능
* 증폭 로직은 capitan01R 의 MIT 프로젝트에서 이식 ([THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) 참고)
* CATEGORY: `✨ TJ_Node/Sampling`

> **v2.11.0 수정** — ComfyUI 코어가 Krea2 모델의 `forward()`에 `ref_latents` 인자를 추가하면서
> Krea2 enhance 사용 시 `TypeError`가 발생하던 문제를 고쳤습니다. 래퍼를 `*args, **kwargs`
> 방식으로 바꿔서, 앞으로 코어가 인자를 더 추가해도 깨지지 않습니다. ComfyUI 업데이트 후
> Krea2 인핸스가 동작하지 않았다면 이 버전으로 올려 주세요.

## 🧬 LoRA Analyzer 제품군 (Krea2 / Klein 4B·9B / Z-Image)

블록 단위로 LoRA를 분석하고 선택적으로 필터링·저장하는 노드 4종. 하나의 공용 코어로 동작.
Four block-level LoRA analyzer nodes sharing one core — one per architecture.

| 노드 | 블록 구조 |
|---|---|
| `Krea2 LoRA Analyzer (TJ)` | main 28 + TxtFusion layerwise 2 + refiner 2 = **32** |
| `Klein 4B LoRA Analyzer (TJ)` | double 5 + single 20 = **25** |
| `Klein 9B LoRA Analyzer (TJ)` | double 8 + single 24 = **32** |
| `Z-Image LoRA Analyzer (TJ)` | layers **30** (Turbo/Base 공통) |

* **실시간 효과 막대** — 강도 조절 시 즉시 반영, `🔍 원본 대비` 겹쳐보기
* **키 형식 무관 분석** — dot / kohya / diffusers / LoKr / 단축형 전부 자동 인식
* 🎯 핵심만 · ⚖️ 균형 · 🧹 약한블록 정리 원클릭, 프리셋 저장/불러오기
* `use_original` 토글 — 설정 유지한 채 원본으로 A/B 비교
* **아키텍처 불일치 경고** — 9B LoRA를 4B 노드에 넣는 등 잘못된 조합 자동 감지
* 저장 경로는 설치 폴더 `models/loras` 하위로 샌드박스, 한/영 UI 토글 🌐
* 아이디어 출처: [comfyUI-Realtime-Lora](https://github.com/shootthesound/comfyUI-Realtime-Lora) (코드 미카피, 자체 구현)
* CATEGORY: `✨ TJ_Node/Lora Analyzer`

## 🧠 LLM (GGUF) 노드 GPU 설치

Prompt Studio / Image to Prompt / Prompt Enhancer / Scene Maker 는 `llama-cpp-python` 을 사용합니다.
기본 `pip` 설치는 **CPU 전용**이라 느리고 최신 모델(Gemma4/Qwen3-VL)이 안 될 수 있습니다.
GPU 가속 + 최신 모델은 **소스 빌드**가 필요합니다 → **[LLAMA_GPU_SETUP.md](LLAMA_GPU_SETUP.md)** 참고
(`build_llama_gemma4.bat` 더블클릭이면 자동 빌드/설치).

> v2.7.0: LLM 노드의 VRAM 처리 개선 — vision 재실행 시 GPU 유지(예전엔 CPU fallback 으로 수십 초),
> 실행 후 VRAM 자동 반납, GGUF 로드 전 ComfyUI 모델 언로드로 충돌 방지.

---

# ✨ Overview

TJ_NODE는 복잡한 ComfyUI Workflow를 더 읽기 쉽고, 유지 가능하며, 구조적으로 운영하기 위해 설계되었습니다.
TJ_NODE was designed to make complex ComfyUI workflows cleaner, more maintainable, and structurally scalable.

TJ_NODE의 핵심은 단순한 노드 추가가 아닙니다.
TJ_NODE is not simply about adding more nodes.

핵심은 Workflow Architecture입니다.
The core idea is Workflow Architecture.

---

기존 ComfyUI Workflow가 커질수록 다음 문제가 발생합니다.
As ComfyUI workflows become larger, the following problems quickly appear.

* Giant Visible Wires
* Routing Chaos
* Preview Clutter
* Save Structure Collapse
* Reload Instability
* Workflow Maintenance Difficulty

---

TJ_NODE는 이를 해결하기 위해 다음 시스템을 제공합니다.
TJ_NODE introduces the following systems to solve these problems.

* Wireless Fake-Wire Architecture
* Embedded Get System
* Multi Router Workflow Structure
* Batch Workflow System
* Preview Lifecycle System
* Save Pipeline Architecture
* HTML5 Overlay UI System
* Reload-Safe Wireless Lifecycle

---

# ✨ Why TJ_NODE Exists

TJ_NODE의 목표는 단순히 Workflow를 작동시키는 것이 아닙니다.
TJ_NODE is NOT about simply making workflows work.

TJ_NODE의 목표는 대규모 Workflow를 유지 가능한 상태로 만드는 것입니다.
TJ_NODE is about making large-scale workflows maintainable.

---

핵심 철학:
Core Philosophy:

```text id="bw9q4y"
Large Scale Workflow Architecture
```

---

TJ Workflow의 핵심은 다음 구조입니다.
The core of TJ Workflow is section-based architecture.

```text id="pfuk8o"
INPUT
 ↓
GENERATION
 ↓
EDIT
 ↓
UPSCALE
 ↓
PREVIEW
 ↓
SAVE
```

---

각 Section 내부는 짧은 Wire를 사용합니다.
Short wires are used inside each section.

Section 간 연결은 Wireless Routing을 사용합니다.
Wireless routing is used between sections.

---

# 🛠 LLM Workflow System

CATEGORY: `✨ TJ_Node/LLM`

GGUF/llama.cpp, ComfyUI TextGenerate, Ollama 세 가지 백엔드를 선택적으로 지원합니다.
GPU 가속 설치는 아래 **🧠 LLM (GGUF) 노드 GPU 설치** 섹션, 필요 모델은 하단
**📦 Required Models & Setup** 섹션을 참고하세요.

## ✨ Prompt Studio (TJ)

`Prompt Enhancer`와 `Image to Prompt`를 하나로 합친 통합 LLM 프롬프트 노드입니다. 이미지가
연결되면 자동으로 Image to Prompt 모드, 아니면 Prompt Enhancer 모드로 동작합니다(Auto).
Unified prompt node that auto-switches between Prompt Enhancer and Image to Prompt
depending on whether an image is connected.

* 지원 모드: Auto / Prompt Enhancer / Image to Prompt
* GGUF·llama.cpp 백엔드 + ComfyUI TextGenerate 백엔드 둘 다 지원
* Embedded Get/Set 내장 — 그래프 연결 없이 Wireless 로 프롬프트 주고받기 가능

## ✨ Prompt Enhancer (TJ) / Image to Prompt (TJ)

Prompt Studio 안에서도 쓰이는 두 개별 노드로도 직접 사용 가능합니다.

* **Prompt Enhancer (TJ)** — 텍스트 프롬프트를 `model_format`(자연어/태그/KREA2 Prompt
  Enhance/`Qwen Image 2.1 (T2I)`/`Qwen Image 2.1 (Edit)` 등) 규칙에 맞춰 재작성·보정.
  `Qwen Image 2.1 (T2I)`는 관찰형 장문 프롬프트(포지션 문구, 텍스트 필드 정확한 인용,
  조명 전용 문장 규칙 포함), `Qwen Image 2.1 (Edit)`는 속성 분리 원칙(지시한 것만 강하게
  바꾸고 나머지는 입력 그대로 보존) + `<image1>`/`<image2>` 다중 입력 참조 방식.
  모든 포맷의 서술 프로즈는 언어와 무관하게 항상 영어로 나가되, `<d>` 대사·온스크린
  텍스트처럼 "원문 그대로 옮겨 적으라"는 포맷별 규칙은 예외로 보존됩니다.
* **Image to Prompt (TJ)** — 이미지를 Vision-LLM으로 분석해 캡션/태그/구조화된 프롬프트로
  변환 (`vision_task` 로 목적 선택: 캡션, SD/Booru 태그, 포즈 분석, 컨텐츠 품질 체크 등)

## ✨ Prompt Show & Locker (TJ)

STRING 값을 확인하고 필요시 잠그는(lock) Inspect 노드. 워크플로우가 재실행돼도 잠긴 값은
유지됩니다. Copy 버튼으로 클립보드 복사 가능.

## ✨ Scene Maker (TJ)

Visual Beat(장면 단위) 기반으로 여러 개의 프롬프트를 구성·관리하는 노드. Embedded Get/Set,
Auto Set, 번역(KO/EN/JP/CN) 지원. `Scene Maker Result - pipe(TJ)` 로 결과를 pipe 형태로
다른 노드에 전달 가능.

v2.22.0부터 모델 부분이 `LLM (TJ)`와 같습니다: `backend`(GGUF / llama.cpp, ComfyUI TextGenerate, Open Router,
Connect Custom)와 그 설정, API 키 칸, `Connect & test`. 이전의 `Model_Type` / `clip_name` 입력은 없어졌습니다.

v2.23.0: `suggest_references`(기본 켬)가 샷에 필요한 레퍼런스를 `provided image` / `existing` / `missing`으로 나누고 `missing`에는
추천 이미지와 생성 프롬프트를 만듭니다. `existing_references`에 이미 가진 레퍼런스(예: 라이브러리 에셋 이름)를 한 줄에 하나씩
적으면 다시 제안하지 않습니다. 새 출력: `Reference plan`(글), `Reference plan JSON`, `Reference prompts`(missing 항목의 생성 프롬프트
리스트). 샷 비트와 키프레임 프롬프트에는 `@이름`이 들어갑니다. `Scene Maker Result - pipe(TJ)`는 같은 출력 3개와 `Reference plan` 칸이
있고, 칸 제목(▾/▸)을 눌러 접고 펼 수 있으며 칸 손잡이로 높이를 따로 조절합니다.

## ✨ Ollama LLM Loader (TJ)

로컬에서 실행 중인 Ollama 서버(`127.0.0.1`/`localhost` 한정, 원격 서버는 기본 차단)에 연결해
텍스트/이미지 프롬프트를 생성하는 노드. 모델 목록 자동 조회, 생성 중단(Stop) 버튼, VRAM
정책(ComfyUI 모델과의 우선순위) 설정 지원.

**시스템 프롬프트 관리**

* **System Prompt 팝업** — 내장 프리셋과 사용자 프리셋을 고르고, 편집하고, 저장합니다.
* **프리셋은 서버에 저장됩니다** — ComfyUI의 user 디렉터리
  (`user/<user>/tj_node/ollama_system_prompts.json`)에 저장되므로, **서버 IP로 원격 접속해도
  같은 목록이 보입니다.** 브라우저 저장소(localStorage)를 쓰던 시절에는 등록한 PC의
  브라우저에서만 보였는데, 그 문제를 해결한 것입니다. 기존에 브라우저에 저장해 둔 프리셋은
  팝업을 처음 열 때 서버로 자동 이전됩니다.
  `Refresh` 버튼은 서버에서 목록을 다시 읽어옵니다(다른 기기에서 추가한 프리셋 가져오기).
  `⬇ Export` / `⬆ Import` 는 백업이나 **다른 ComfyUI 서버로 옮길 때** 사용합니다.
* **`system_prompt_override` 입력** — 시스템 프롬프트를 다른 노드에서 받아 덮어씁니다.
  연결하지 않으면 노드의 위젯 값을 쓰고, 연결했더라도 **내용이 비어 있으면 위젯 값을
  유지**합니다(빈 문자열이 흘러들어와 시스템 프롬프트가 통째로 사라지는 것을 막습니다).

## ✨ LLM Content Quality Controller (TJ)

LLM의 리뷰 답변(OK/FAIL 류)을 보고 이후 그래프 실행을 통과/차단하는 게이트 노드. 리뷰가
실패하면 사람이 수동으로 승인(Approve Once)하거나 취소할 때까지 대기.

## ✨ Z-Image Turbo (TJ)

Z-Image 모델 전용 프롬프트 기반 노드. Embedded Get/Set, Auto Set, Positive/Negative 숨김
UI, 재로드에도 안정적인 프리뷰 유지.

## ✨ ZIT ControlNet (TJ)

Z-Image Turbo (TJ)에 물리는 **ControlNet 번들 노드**. Depth / Canny / Pose 세 종류를 한
노드에서 켜고 끄고 강도를 조절해 `zit_control` 하나로 내보냅니다.

* 종류별 개별 제어: `depth_enable`/`depth_strength`, `canny_enable`/`canny_strength`,
  `pose_enable`/`pose_strength`
* 전처리 내장: `depth_preprocess`, `canny_preprocess`, `pose_preprocess`,
  `preprocessor_resolution`, `canny_low`, `canny_high`
  (이미 전처리된 이미지를 넣을 거면 해당 preprocess를 끄면 됩니다)
* 입력 이미지: `depth_image`, `canny_image`, `pose_image`
* 출력: `zit_control` → Z-Image Turbo (TJ)에 연결
* CATEGORY: `✨ TJ_Node/Generator`

## 🧪 TQD Score Estimate (TJ) — 실험적, 테스트 중

로컬 Vision-LLM으로 이미지를 채점해 Krea2 LoRA 학습용 TQD(Timestep-aware Quality
Decoupling) 데이터셋(이미지+캡션+`tqd_scores.jsonl`)을 만드는 노드. 자세한 설명은 위
**🆕 Latest Additions** 섹션과 [CHANGELOG.md](CHANGELOG.md) 참고.

---

## ✨ Universal Calculator (TJ)

해상도(비율/메가픽셀)와 시간/프레임을 한 노드에서 양방향 계산하는 유틸리티 노드.

* `0 = 빈칸(자동)` — 원하는 칸만 입력하면 나머지가 자동 계산 (예: `W 1080` + `2:3` → `H 1620`)
* 비율 정수 표시(GCD 약분), 시간/프레임도 fps 기준 자동 변환
* CATEGORY: `✨ TJ_Node/Utility`

---

# ✨ Wireless Workflow Architecture

TJ_NODE의 핵심은 Wireless Workflow Architecture입니다.
The core of TJ_NODE is Wireless Workflow Architecture.

TJ_NODE는 긴 Visible Wire 대신 Fake-Wire 구조를 사용합니다.
TJ_NODE replaces massive visible wires using Fake-Wire architecture.

---

기존 방식:
Traditional Workflow:

```text id="iw01r0"
Load Image
 └────────────────────────────→ KSampler
```

---

TJ Workflow 방식:
TJ Workflow Style:

```text id="s8j7df"
Load Image
 → Set Node

KSampler
 ← Get Node
```

---

실제 연결은 유지되지만 시각적으로는 숨겨집니다.
The logical connection remains intact while being visually hidden.

이를 통해:
This allows:

* Cleaner Workflow
* Better Readability
* Easier Maintenance
* Section Modularization
* Reduced Wire Clutter

---

# ✨ Embedded Get System

TJ_NODE의 핵심 기능 중 하나는 Embedded Get System입니다.
One of TJ_NODE's core features is the Embedded Get System.

이제 별도의 Get Node를 반복 배치할 필요 없이 일반 노드 내부에서 직접 Wireless Receive 가능합니다.
Data can now be received directly inside nodes without placing standalone Get nodes everywhere.

---

지원 노드:
Supported Nodes:

* Save & Preview Image (TJ)
* Save & Preview Video (TJ)
* Smart Show (TJ)
* Prompt Text (TJ)
* Batch to Multi Image Output (TJ)

---

장점:
Benefits:

* Reduced Node Count
* Cleaner Workflow
* Local Wireless Receive
* Better Workflow Readability
* Easier Maintenance

---

# ✨ Multi Router Architecture

Multi Router는 TJ Workflow Architecture의 핵심 노드입니다.
Multi Router is one of the most important nodes in TJ Workflow Architecture.

---

핵심 역할:
Core Roles:

* Workflow Branch Separation
* Section Modularization
* Auto Set Provider Generation
* Wireless Branch Routing

---

추천 구조:
Recommended Structure:

```text id="32q76m"
Generation
 ↓
Multi Router
 ├─ Preview
 ├─ Upscale
 ├─ Compare
 └─ Save
```

---

Auto Set ON 시 각 Output은 자동 Wireless Provider가 됩니다.
When Auto Set is enabled, each output automatically becomes a wireless provider.

---

# 🛠 Wireless Routing System

TJ_NODE의 핵심 시스템입니다.
This is the core system of TJ_NODE.

TJ Workflow Architecture의 중심 역할을 수행합니다.
It acts as the foundation of TJ Workflow Architecture.

---

## ✨ Set Node (TJ)

Wireless Provider 생성 노드입니다.
Wireless Provider creation node.

Workflow 내부에서 데이터를 무선으로 송신하기 위한 Provider 역할을 수행합니다.
Acts as a wireless provider for transmitting workflow data.

---

핵심 기능:
Core Features:

* Wireless Provider Registration
* Fake-Wire Routing
* Reload-safe Provider Restore
* Dynamic Provider Lifecycle

---

추천 사용:
Recommended Usage:

* IMAGE Routing
* Prompt Routing
* Model Routing
* Section Architecture

---

## ✨ Get Node (TJ)

Wireless Receive 노드입니다.
Wireless receive node.

Set Node의 Provider를 수신하여 긴 Visible Wire 없이 데이터를 받을 수 있습니다.
Receives providers from Set Nodes without long visible wires.

---

핵심 기능:
Core Features:

* Wireless Receive
* Fake-Wire Connection
* Hover Wire Preview
* Eclipse Provider Compatibility

---

## ✨ Multi Get Node (TJ)

여러 Wireless Provider를 동시에 수신하는 통합 Receive 노드입니다.
Integrated receiver node for multiple wireless providers.

대규모 Workflow Module 구성에 매우 중요합니다.
Very important for large-scale workflow modularization.

---

지원 기능:
Features:

* Multiple Provider Receive
* Reorder UI
* Compact Slot Structure
* Module Architecture

---

## ✨ Multi Router (TJ)

TJ Workflow Architecture의 핵심 Branch 시스템입니다.
Core branching system of TJ Workflow Architecture.

Workflow를 Section 기반으로 분리하기 위해 사용됩니다.
Used to separate workflows into modular sections.

---

핵심 기능:
Core Features:

* Workflow Branch Separation
* Auto Set Provider Generation
* Wireless Branch Routing
* Section Modularization

---

## ✨ Multi Switch (TJ)

A/B 두 입력 중 하나를 선택하는 스위치. Multi Router가 **하나를 여러 곳으로 분배**한다면,
Multi Switch는 **여럿 중 하나를 고르고 나머지 경로를 실행에서 배제**합니다.

가장 큰 차이는 "선택되지 않은 쪽"의 처리입니다. 일반적인 스위치 노드는 값만 고를 뿐
양쪽 상위 노드가 모두 실행되지만, 이 노드는 **큐 전송 직전 프론트엔드가 prompt JSON에서
미선택 브랜치를 통째로 잘라냅니다.** 따라서 선택 안 된 쪽에 물린 체크포인트 로더나
LoRA 체인은 아예 실행되지 않고 VRAM에도 올라가지 않습니다.

| 선택 | 해당 입력 | 결과 |
|---|---|---|
| A | 연결됨 | A쪽 라인만 실행. B쪽 상위 체인 전체 미실행 |
| A | 미연결 | 그 그룹만 통과 처리(연결 안 한 것과 동일), 에러 없음 |
| B | 연결됨 | B쪽 라인만 실행. A쪽 상위 체인 전체 미실행 |
| B | 미연결 | 통과 처리, 에러 없음 |

* 그룹 = `{A_n, B_n}` 입력 2개 + `output_n` 출력 1개, **최대 12그룹**
* `[+ Group]` / `[- Group]` 버튼, 우클릭 → `🗑 Delete Group...` 로 중간 그룹만 삭제
  (남은 그룹은 연결을 유지한 채 번호가 당겨집니다)
* `toggle_mode` — `Global`(모든 그룹이 하나의 스위치 공유) / `Per-Group`(그룹마다 개별 스위치)
* 스위치 위젯은 콤보가 아니라 **토글**입니다 (`true` = A, `false` = B)
* 그룹마다 타입이 독립적이며, 연결하는 순간 해당 그룹의 타입이 확정됩니다
* 세로 크기는 내용에 맞춰 자동, **가로 폭만 사용자가 조절**하며 그 값이 저장됩니다
* 서브그래프 안에서도 정상 동작합니다(중첩된 노드의 합성 ID를 인식)

> ℹ️ 프루닝은 프론트엔드 큐 경로에서 이루어집니다. `/prompt` API를 직접 호출하는 경우에는
> 개입할 수 없으며, 이때는 백엔드 폴백(단순 패스스루)으로 동작합니다.

핵심 활용:

* A/B 모델 비교 시 선택 안 한 모델을 아예 로드하지 않기
* 무거운 전처리 브랜치(업스케일·ControlNet 등)를 통째로 끄기
* 하나의 워크플로우에서 여러 파이프라인을 전환하며 사용

CATEGORY: `✨ TJ_Node/Wireless`

---

# 🛠 Batch Workflow System

TJ_NODE의 Batch Workflow System은 단순 Batch 처리 노드 모음이 아닙니다.
TJ_NODE's Batch Workflow System is not just a collection of batch utility nodes.

대규모 Workflow를 구조적으로 운영하기 위한 Architecture Layer입니다.
It is an architecture layer designed for structurally managing large-scale workflows.

---

지원 기능:
Core Features:

* Dynamic Batch Processing
* Resolution Normalize
* Metadata Preservation
* Drag Reorder
* Thumbnail Grid
* Auto Set Routing
* Eclipse Metadata Sync

---

## ✨ Multi Image Loader (TJ)

**비율이 다른 이미지**: `scale_method`를 `Pad`로 두면 잘라내지 않고 전체를 맞춘 뒤 남는 부분을 `pad_color`(기본 검정)로 채웁니다. 크기는 첫 번째 이미지 기준입니다.
`scale_method` = `Pad` keeps the whole image and fills the rest with `pad_color`.

TJ Workflow의 핵심 입력 허브입니다.
Core input hub of TJ Workflow.

단순 이미지 로더가 아니라:
It is not just an image loader.

* Image Stack Manager
* Batch Generator
* Resolution Manager
* Metadata Sync System
* Wireless Provider Source

역할을 동시에 수행합니다.
It simultaneously acts as all of the above systems.

---

핵심 기능:
Core Features:

* Drag & Drop Image Load
* Thumbnail Grid
* URL Download
* Drag Reorder
* Resolution Normalize
* Batch Tensor Generation
* Auto Set Provider

---

지원 Resize 모드:
Supported Resize Modes:

* None
* Long Edge
* Short Edge
* Custom
* Megapixel

---

Auto Set 활성화 시 다음 Provider를 자동 생성합니다.
When Auto Set is enabled, the following providers are automatically generated.

```text id="8i0h4l"
TJ / BATCH
TJ / WIDTH
TJ / HEIGHT
```

---

추천 사용:
Recommended Usage:

* Dataset Workflow
* Image Generation Pipeline
* ControlNet Batch
* Style Transfer Workflow
* Multi Image Compare
* Large Batch Processing

---

## ✨ Dynamic Image Batch (TJ)

동적 IMAGE Batch 생성 노드입니다.
Dynamic IMAGE batch generation node.

Workflow 상태에 따라 유동적으로 Batch를 구성할 수 있습니다.
Allows workflows to dynamically construct image batches.

---

핵심 기능:
Core Features:

* Dynamic Batch Generation
* Image Grouping
* Workflow Distribution
* Batch Scaling

---

추천 사용:
Recommended Usage:

* Image Variation Workflow
* Multi Prompt Generation
* Iterative Processing
* Grouped Upscale Pipeline

---

## ✨ Dynamic Image Batch (Eclipse-TJ)

Eclipse Workflow와 호환되는 Metadata 기반 Batch 시스템입니다.
Metadata-aware batch system compatible with Eclipse workflows.

---

핵심 기능:
Core Features:

* IMAGE + FILES Pair Sync
* Original File Metadata
* Original Path Tracking
* Eclipse Save Sync
* Metadata Preservation

---

일반 Batch 시스템과 달리 원본 파일 구조를 유지합니다.
Unlike normal batch systems, original file structures are preserved.

---

추천 사용:
Recommended Usage:

* Large Dataset Workflow
* Eclipse Workflow
* Metadata-based Pipeline
* Original Path Tracking

---

## ✨ Batch to Multi Image Output (TJ)

IMAGE Batch를 최대 64개의 IMAGE Output으로 분리합니다.
Splits IMAGE batches into up to 64 IMAGE outputs.

---

핵심 기능:
Core Features:

* Batch Split
* Multi Branch Workflow
* Individual Image Routing
* Embedded Get Support

---

추천 사용:
Recommended Usage:

* Selective Upscale
* Compare Workflow
* Multi Save Pipeline
* Branch Processing
* Image Ranking

---

## ✨ Batch to MinimaxH3 (TJ)

위 노드의 파생 버전. 출력 상한이 **12개**이고, 배치 수량을 넘어서는 출력은 검정 이미지
대신 **`None`** 을 반환합니다.

| 조건 | 반환 |
|---|---|
| `i < 배치 수량` | 실제 이미지 |
| `i >= 배치 수량` | `None` (그 슬롯을 연결하지 않은 것과 동일) |

`MiniMax H3 Reference to Video` 처럼 여러 optional 슬롯을 하나의 그룹으로 받는
(Autogrow 계열) 노드는 `None` 을 "미연결"로 처리하므로, 배치 3장으로 출력 9개를 연결해도
앞의 3개만 실제 레퍼런스로 쓰이고 나머지는 무시됩니다.

> ⚠️ `PreviewImage` 처럼 `None` 을 받지 못하는 노드에 직접 연결하면 그쪽에서 에러가 납니다.

* 입력: `images`, `get_name`, `out_count`(1~12), `auto_set`
* 출력: `IMAGE_1` ~ `IMAGE_12`
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ Images Compare Sheet - Queue Loop (TJ)

Queue Loop로 여러 번 돌린 결과 이미지를 **한 장의 비교 시트로 누적**하는 노드. 실행할
때마다 이미지를 모아 두었다가 격자로 합성하므로, 시드/LoRA/스텝을 바꿔 가며 돌린 결과를
한눈에 비교할 수 있습니다.

* 레이아웃: `auto_layout` 또는 `rows`/`columns` 수동 지정, `fill_direction`, `padding`
* 라벨: `show_label`, `name_source`(이름 출처), `auto_name_prefix`, `index_digits`,
  `remove_extension`
* 출력: `sheet`, `current_image`, `output_name`, `is_complete`, `collected_count`
* CATEGORY: `✨ TJ_Node/Image`

---

# 🛠 Preview / Utility System

TJ Preview System은 단순 Preview Node가 아닙니다.
TJ Preview System is not just another preview node system.

TJ Workflow의 Visualization & Inspection Layer 역할을 수행합니다.
It acts as the visualization and inspection layer of TJ Workflow.

---

지원 기능:
Core Features:

* Fullscreen Preview
* Snapshot System
* Batch Viewer
* Reload Restore
* HTML5 Video Playback
* Audio Controller
* Interactive Overlay UI

---

## ✨ Save & Preview Image (TJ)

이미지 저장과 Preview를 통합한 Unified Preview Node입니다.
Unified preview node combining image saving and preview systems.

---

핵심 기능:
Core Features:

* In-node Preview
* Fullscreen Viewer
* Smart Grid
* Snapshot Preview
* Keyboard Navigation
* Embedded Get
* Save Pipeline Support

---

지원 기능:
Supported Features:

| Feature           | Description               |
| ----------------- | ------------------------- |
| Fullscreen Viewer | 확대 이미지 검사          |
| Smart Grid        | Batch Grid Preview        |
| Snapshot System   | Preview Checkpoint        |
| Keyboard Control  | ← → ESC Navigation        |
| Embedded Get      | Wireless Receive          |
| Reload Restore    | Preview Lifecycle Restore |

---

추천 사용:
Recommended Usage:

* Generation Preview
* Upscale Compare
* Final Output Inspection
* Workflow Checkpoint

---

## ✨ Save & Preview Video (TJ)

Video Workflow용 통합 Preview 시스템입니다.
Integrated preview system for video workflows.

---

핵심 기능:
Core Features:

* IMAGE Batch Playback
* Video Decode
* Audio Mux
* HTML5 Video Player
* Audio Controller
* Reload-safe Preview Restore

---

지원 기능:
Supported Features:

* MP4 Decode
* Frame Preview
* Audio Only Mode
* Dual Audio Controller
* Playback Restore
* Video Snapshot

---

추천 사용:
Recommended Usage:

* Animation Workflow
* VFI Pipeline
* Frame Inspection
* Video Preview
* Audio Sync Workflow

---

## ✨ RTX Deblur (TJ) / RTX Denoise (TJ) / RTX VSR (TJ)

NVIDIA VFX SDK 필터 3종을 독립 노드로 뺐습니다. SDK 는 이 셋을 별도 이펙트가 아니라
같은 `VideoSuperRes` 필터의 quality level 로 노출합니다 — Deblur/Denoise 는
**해상도를 안 바꾸는** 처리라 출력 width/height 는 항상 입력과 같고, VSR 만 배율/목표
해상도로 실제 업스케일합니다. `comfyui_nvidia_rtx_nodes` 팩(git 체크아웃)을 직접
패치하지 않고 TJ_NODE 에 따로 둔 이유: 그 팩을 수정하면 트리가 dirty 해져서
`update_all_nodes.bat` 가 업데이트를 건너뛰고 영영 그 버전에 멈춥니다.

* **RTX Deblur (TJ)** — `strength`(LOW/MEDIUM/HIGH/ULTRA), 흔들리거나 흐릿한 영상 선명화
* **RTX Denoise (TJ)** — `strength`(LOW/MEDIUM/HIGH/ULTRA), 센서/압축 노이즈 제거
* **RTX VSR (TJ)** — `resize_type`(scale by multiplier / target dimensions / short edge / long edge /
  target dimensions (crop to fit)) + `scale` 또는 `width`/`height` 또는 `edge`(+ `crop_anchor`) + `quality`(LOW/MEDIUM/HIGH/ULTRA), 실제 업스케일
* 셋 다 입력/출력: `images` (IMAGE) → `images` / `upscaled_images` (IMAGE)
* 무선: `get_name`(images 입력 수신) + `setnode_name`(출력 발행)
* 요구: NVIDIA RTX GPU + `comfyui_nvidia_rtx_nodes` 런타임(NVIDIA VFX SDK)
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ Skin Retouch (TJ)

`VRGDG-SeedVR2-TensorRT-Studio`의 `apply_skin_finishing()` / `apply_skin_microtexture()`
(순수 PyTorch, 외부 모델/체크포인트 없음)를 ComfyUI IMAGE 텐서로 감싼 얇은 어댑터입니다.
STUDIO_ONE의 MiniMax H3 Postprocess 체인(Deblur→Denoise→Upscale→Grain→Interpolate→Resize)
의 Skin Retouch 단계 요청으로 만들어졌습니다.

YCbCr 기반 피부색 우도(likelihood) 마스크로 **피부로 보이는 영역만** 골라 톤/잡티/번들거림/
피부결을 보정합니다 — 생성형(generative) 모델이 아니라서 정체성이나 얼굴 구조는 안 바뀝니다.
입력 배치 `[N,H,W,C]`를 `[1,C,N,H,W]`(배치 1개짜리 클립, N 을 프레임 축으로)로 감싸서 원본
함수를 그대로 돌리고 다시 IMAGE 로 풀어냅니다.

* 입력: `images` (IMAGE)
* `evenness` — 얼룩덜룩한 중간 스케일 톤 편차 제거(세밀한 피부결은 유지)
* `smoothing` — 전반적인 피부결 매끄럽게
* `redness` — 붉은기(자극/홍조) 완화
* `shine` — 반짝임/기름기(specular highlight) 완화
* `blemish_mode` — `off`/`subtle`/`strong`, 작은 고대비 잡티 스팟 보정
* `preserve_marks` — 켜면 임계값을 높여서 점/흉터 같은 큰 마크는 안 건드림
* `microtexture_strength`(0-3) — 스무딩 후 피부결 디테일을 되살림/강화(0 = 끔)
* 출력: `images` (IMAGE)
* 무선: `get_name`(images 입력 수신) + `setnode_name`(출력 발행)
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ LTX2. TJ Sampler

LTX-2 영상 생성 그래프에서 **8개 노드를 1개로 압축**한 샘플러. 노이즈·가이더·시그마·샘플러
선택을 매번 배선하지 않고 한 노드에서 처리합니다.

* 입력: `model`, `positive`, `negative`, `video_latent`, `audio_latent`, `seed`, `cfg`,
  `sampler_name`, `manual_sigmas`, `sigmas`
* 출력: `positive`, `negative`, `video_latent`, `audio_latent`
  (컨디셔닝을 그대로 다시 내보내므로 뒤에 이어 붙이기 쉽습니다)
* CATEGORY: `✨ TJ_Node/Video`

---

## ✨ LTX25 CLIP GGUF LOADER (TJ)

LTX 2.5 의 **gemma4 텍스트 인코더를 GGUF 로 로드**합니다. `city96/ComfyUI-GGUF` 는
LTX 2.5 gemma4 파이프라인을 그대로 못 돌리는데, 이 노드가 제작자 패치
(HF `elix3r/gemma4-12b-with-proj-ltx-2.5-GGUF` 의
`patches/ComfyUI-GGUF-ltx25-gemma4.patch`)와 **동일한 동작을 런타임에 적용**합니다
(`loader.py` 파일을 안 건드리므로 GGUF 팩 업데이트해도 안 지워짐):

1. `TXT_ARCH_LIST` 에 `gemma4` 추가 — gemma4 텍스트 인코더 GGUF 가
   "Unexpected text model architecture" 로 거부되는 것 해제
2. `arch=ltxv` 확산 모델 GGUF 에서 `gguf_sd_loader` 를 래핑해 raw 파라미터 3종
   (`audio/video_embeddings_connector.learnable_registers`,
   `keyframes_abs_pos_embedding`, BF16, GGMLOps 미경유)을 `float32` 로 강제 dequant
   — 안 하면 embeddings connector 의 `torch.cat` 에서
   `Tensors must have same number of dimensions: got 4 and 3` 로 샘플링이 죽음

* 입력: `clip_name` (`.gguf` 파일 목록 — `text_encoders` / `clip` / `clip_gguf` 폴더)
* 출력: `clip` (core `CLIPLoader` / `CLIPLoaderGGUF` 와 동일한 CLIP, `type=ltxv`)
* 무선: `setnode_name` + `Auto Set` (embedded Set provider)
* 요구: `ComfyUI-GGUF` 설치 (Manager 또는 ONE STUDIO 인스톨러에 포함)
* 패치는 모듈 import 시점에도 한 번 적용 — `UnetLoaderGGUF` 가 이 노드보다 먼저
  실행돼도 확산 모델 GGUF 가 정상 로드됨
* CATEGORY: `✨ TJ_Node/Video`

---

## ✨ KREA2 UNET GGUF LOADER (TJ)

Krea 2 (FLUX.1 Krea [dev] 파생) 확산 모델을 GGUF 로 로드합니다. LTX25 CLIP GGUF LOADER
와 완전히 같은 종류의 문제 — `city96/ComfyUI-GGUF` 가 `general.architecture = krea2` 를
허용 목록(`IMG_ARCH_LIST`)에 두지 않아 로드 전에 거부합니다. 이 게이트는 순수 확인
용도일 뿐 `arch_str` 자체는 이후 로직(`comfy.sd.load_diffusion_model_state_dict`)에
전혀 쓰이지 않고, 실제 모델 클래스는 텐서 shape 로 판별됩니다(Krea 2 는 구조상 FLUX
파생이라 그쪽으로 잡힘) — 그래서 허용 목록에 `krea2` 만 추가하면 됩니다.

* 입력: `unet_name` (`.gguf` 파일 목록 — `diffusion_models` / `unet_gguf` 폴더)
* 출력: `model` (core `UnetLoaderGGUF` 와 동일한 MODEL)
* 무선: `setnode_name` + `Auto Set` (embedded Set provider)
* 요구: `ComfyUI-GGUF` 설치
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ KREA2 CLIP GGUF LOADER (TJ)

Krea 2 텍스트 인코더(Qwen3-VL-4B 전체, 12-layer tap)를 GGUF 로 로드합니다. core
ComfyUI 는 `CLIPType.KREA2` + `TEModel.QWEN3VL_4B` 조합을 이미 지원합니다
(`comfy.text_encoders.krea2`) — 문제는 city96 GGUF 로더 쪽 허용 목록뿐인데, 정확한
GGUF `general.architecture` 태그를 미리 알 수 없어서(TXT_ARCH_LIST 에 `qwen3vl` 은
이미 있음) **이 노드는 값을 하드코딩하지 않고, 선택한 파일이 실제로 선언한 architecture
값을 읽어 그것만 허용 목록에 추가**합니다. 다운스트림 감지는 GGUF 태그가 아니라 텐서
키 기준이라 안전합니다.

* 입력: `clip_name` (`.gguf` 파일 목록 — `text_encoders` / `clip` / `clip_gguf` 폴더)
* 출력: `clip` (core `CLIPLoader` / `CLIPLoaderGGUF` 와 동일한 CLIP, `type=krea2`)
* 무선: `setnode_name` + `Auto Set` (embedded Set provider)
* 요구: `ComfyUI-GGUF` 설치
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ Text Encode Qwen Image 2.1 (TJ)

`Batch to MinimaxH3 (TJ)` + core `Text Encode Qwen Image 2.1` + core `ModelSamplingFlux`
+ core `Qwen Image 2.1 Cache` 4개 노드를 하나로 접은 노드. `Batch to MinimaxH3 (TJ)`는
`images` 배치 하나를 core 노드의 `image_1..image_16` Autogrow 슬롯에 한 장씩 나눠 넣는
용도일 뿐이라, 여기서는 그 슬라이싱을 노드 안에서 직접 처리합니다(별도 노드 안 거침).

* 입력: `model`, `clip`, `prompt`, `negative_prompt`, `resolution`(레퍼런스 이미지 리사이즈
  기준, 0=원본 크기 유지), `max_shift`/`base_shift`/`sampling_width`/`sampling_height`
  (`ModelSamplingFlux` 그대로), `cache_device`/`cache_dtype`(`Qwen Image 2.1 Cache` 그대로)
* 선택: `vae`, `images`(배치 — 최대 16장, 한 장씩 `image_N` 슬롯으로 자동 분배)
* 출력: `model`(캐시 패치 적용됨), `positive`, `negative`, `latent`
* 무선: `get_name`(images 입력 수신) + `setnode_name`/`Auto Set`(4-출력 embedded Set)
* CATEGORY: `✨ TJ_Node/Image`

---

## ✨ LLM (TJ)

**이미지 여러 장**: `images`에 연결하면 `image_2`, `image_3` … 슬롯이 하나씩 생깁니다(최대 16). 크기가 달라도 원본 비율 그대로 **한 번의 요청**에 담기고, 슬롯 순서가 `<Picture N>` 순서입니다. `max_image_px`(긴 변, 0 = 원본)로 줄여 보냅니다. 이미지 *리스트*(Make Image List)를 연결하면 장수만큼 반복 실행되니 슬롯에 직접 연결하세요.
Connect `images` and the next slot appears. Each image is sent at its own aspect ratio in one request; `max_image_px` limits the long side.

> `mtp`(켜짐/꺼짐, 기본 켬): `ComfyUI TextGenerate`일 때만 보입니다. MTP 가중치가 있는 Qwen3.5 모델을 더 빠르게 돌리며, ComfyUI 0.41에서 생성을 취소한 뒤
> `MTPHead` 오류가 나면 끄거나 ComfyUI를 재시작하세요(자동 복구도 시도합니다). `Scene Maker (TJ)`에도 같은 스위치가 있습니다.

백엔드 4개 중 골라 쓰는 범용 LLM 노드: `GGUF / llama.cpp`(로컬 GGUF, 이미지 입력은 mmproj 필요), `ComfyUI TextGenerate`
(텍스트 인코더/`clip` 입력), `Open Router`, `Connect Custom`(LM Studio · Ollama · llama.cpp 서버 · 프록시 등 OpenAI 호환
`/v1`). 선택한 백엔드의 설정만 보입니다.

* 입력: `backend`, `prompt`(링크 가능), `system_preset`/`system_prompt`, `images`(선택, 배치 전체 전송), `clip`(TextGenerate),
  `max_tokens`, `temperature`, `seed`, `strip_thinking`, `cache_same_input`(기본 꺼짐: 매번 호출)
* **Open Router / Connect Custom**: `reasoning_effort` — 추론 단계. 고른 모델이 지원하는 단계만 목록에 나옵니다(서버가 알려 주는 경우: Basalt, Open Router. 그 밖에는 `none / low / medium / high`). `none`은 생각 끄기, `(model default)`는 서버 기본값. 단계가 높을수록 `max_tokens`를 더 씁니다(Scene Maker는 자동으로 더 줌). Basalt는 Local LLM idle mode나 STUDIO ONE에 키 파일이 지정돼 있으면 키 입력이 필요 없습니다.
  `reasoning_effort`: how much the model thinks. The list follows the chosen model when the server tells its levels; `none` = no thinking, `(model default)` = nothing is sent. Scene Maker adds tokens for thinking by itself. Basalt's key is taken from the key file set in Local LLM idle mode or STUDIO ONE.
* **GGUF 전용**: `disable_thinking`(기본 켜짐: 생각 없이 바로 답함, 생각 스위치가 있는 모델만), `reasoning_budget`(생각 토큰 한도, -1 = 제한 없음),
  `repeat_penalty`(1.0 = 끔), `present_penalty`(0 = 끔), `top_p`, `top_k`
  GGUF only: `disable_thinking` (on by default), `reasoning_budget`, `repeat_penalty`, `present_penalty`, `top_p`, `top_k`.
* 출력: `text`, `info`(백엔드 · 모델 · 시간 · 토큰)
* **`n_ctx`(GGUF)**: 최소값입니다. 프롬프트·이미지·`max_tokens`가 더 크면 4096 단위로 자동으로 늘리고 콘솔에 `[TJ_LLM] n_ctx ... (auto)`를 남깁니다.
  커질수록 VRAM을 더 씁니다.
* **`model_format`**: `H3 Image T2I` / `H3 Image R2I`는 공식 MiniMax H3 Image 프롬프트를 원문 그대로 보내고 `expanded_caption`만 반환합니다.
* **API 키**: 노드의 키 칸 → `Connect & test`를 한 번 누르면 `customLLM/.env`(git 제외)에 저장되고, 재시작 후에도 자동으로 읽습니다
  (워크플로우에는 저장 안 됨). Open Router는 `OPENROUTER_API_KEY`를 사용합니다. 공개 주소는 HTTPS만, HTTP는 localhost/LAN만 허용.
* **시스템 프롬프트 프리셋**: 목록에서 고르면 `system_prompt`가 채워지고, `새로 저장`/`수정 저장`/`삭제`(두 번 눌러 확인)로 관리.
  저장 위치 `customLLM/system_prompts.json`(git 제외).
* CATEGORY: `✨ TJ_Node/LLM`

---

## ✨ LLM Chat (TJ)

`LLM (TJ)`에 붙이는 채팅창입니다. **`LLM (TJ)`의 `text` → `LLM Chat (TJ)`의 `text`**, 선 하나만 연결합니다(`get_name`으로 무선 연결도 됩니다).
A chat window for `LLM (TJ)`: one wire from its `text` output to `text` here, or wireless with `get_name`.

* **설정은 LLM (TJ)에서**: 모델, 시스템 프롬프트, `images`, `max_tokens` 등은 모두 연결된 LLM (TJ)의 것을 씁니다. 이미지는 매번 가장 최근 메시지와 함께 보냅니다.
  The model, system prompt, images and limits are those of the connected LLM (TJ). Its images go with your newest message.
* **`prompt` 칸**: 대화가 있으면 `prompt` 칸 대신 채팅 메시지를 보냅니다. 대화가 비어 있으면 LLM (TJ)는 예전처럼 `prompt`로 동작합니다.
  While there is a conversation, it is used instead of the `prompt` box.
* **보내기**: Enter = 보내기, Shift+Enter = 줄바꿈. 채팅과 LLM (TJ), 거기에 연결된 입력만 실행됩니다. 다른 작업이 실행 중이면 큐에서 차례를 기다립니다.
  Enter sends, Shift+Enter starts a new line. A message waits in the queue behind other jobs.
* **답변**: Open Router, Connect Custom, GGUF는 쓰는 동안 바로 보입니다. `ComfyUI TextGenerate`는 다 쓴 뒤에 나옵니다.
* **Stop**은 이 메시지만 멈추고 다른 렌더는 건드리지 않습니다. 쓰던 글은 남고, 아직 쓰기 전이면 질문이 입력칸으로 돌아옵니다. **Regenerate** = 마지막 답 다시 받기, **Ask again** = 답을 못 받은 메시지 다시 보내기, **Reset** = 대화 전부 삭제(두 번 클릭).
* **배치**: 새로 추가하면 `LLM (TJ)`와 같은 크기로, 채팅이 아직 없는 `LLM (TJ)`의 오른쪽에 나란히 놓입니다. A new chat has the size of `LLM (TJ)` and stands to the right of one that has no chat yet.
* **크기 조절**: 대화창과 입력칸 사이의 가로선을 위아래로 끌면 두 칸의 높이가 바뀌고 워크플로우에 저장됩니다. 두 번 클릭하면 기본 높이로 돌아갑니다.
  Drag the line between the conversation and the message box to change their heights; double-click it for the default.
* **전체 워크플로우 Run**: 새 메시지가 없으면 LLM을 다시 부르지 않고 마지막 답을 그대로 내보냅니다.
* **주의**: LLM (TJ) 하나에 채팅 하나만 연결하고, LLM (TJ)의 `cache_same_input`은 꺼 두세요. 대화는 워크플로우 파일에 저장되니 공유하기 전에 `Reset`을 누르세요.
  Use one chat for each LLM (TJ) and keep its `cache_same_input` off. The conversation is stored in the workflow file: press `Reset` before sharing it.
* **Local LLM idle mode**: 채팅 메시지만 실행할 때는 로컬 LLM의 모델을 내리지 않습니다.
* CATEGORY: `✨ TJ_Node/LLM`

---

## ✨ Reference Asset Library (TJ) — 레퍼런스 에셋 라이브러리

MiniMax H3 레퍼런스(이미지 / 영상 / 오디오)를 **한 번 등록해 두고 ID로 재사용**하는 라이브러리. 파일을 라이브러리
폴더(카테고리별 하위 폴더)로 **복사**하고 SQLite에는 상대 경로만 저장하므로, 원본이 사라지거나 경로가 바뀌어도 ID로 계속
불러옵니다. 자세한 설명: [`REFERENCE_LIBRARY.md`](REFERENCE_LIBRARY.md). 예제: Workflows 패널의 `TJ_RefLib_에셋라이브러리_최종`.

* `Reference Asset Register (TJ)` — 이미지/오디오/영상 등록(이미지 배치를 세트로 묶기 가능)
* `Reference Project Save (TJ)` — 등록된 에셋을 콤보로 골라 프로젝트로 저장(슬롯이 하나씩 열림)
* `Reference Asset Browser (TJ)` — **에셋 / 프로젝트 탭**. 에셋 탭: 카테고리 | 에셋 | 뷰어(미리보기, 이름·카테고리 수정, 교체, 삭제,
  음악·음성은 파형 위 in/out 핸들, 영상은 in/out + 소리 포함 여부 — 구간을 저장한 카드에는 `✂ in–out` 표시).
  프로젝트 탭: 프로젝트 목록 | 라이브러리(클릭해서 추가) | 프로젝트 구성(별칭·순서)에서 만들기·수정·삭제.
  출력 `asset_id`, `project_id`(→ `Reference to Video`의 `project_id`에 연결). UI 문구는 영어.
  **`+ Add ▾` 메뉴**: `Single Image` / `Images as a set (2-10, 선택 순서대로 세트 1개)` / `Video` / `Audio`(각각 해당 확장자만 선택) /
  `From Gallery`(ONE STUDIO의 갤러리 선택창 — 이미지 최대 10장 다중 선택, 영상·오디오 단일 선택; STUDIO_ONE이 없으면 비활성화).
  **첨부 한도**: 이미지 9 · 영상 3 · 오디오 3 — 슬롯(에셋 모드, Project Save)과 프로젝트 탭에서 한도를 넘기면 추가되지 않고 경고가 뜹니다.
* `MiniMax H3 Reference to Video (TJ)` — 프로젝트 모드(전체 로드) / 에셋 모드(콤보). 프롬프트의 `@12`·`@별칭`·`@에셋이름`을
  `<Picture i>`/`<Video k>`/`<Audio j>`로 자동 치환(`@` 입력 시 목록 자동완성; 에셋 모드에서는 별칭이 없어도 라이브러리
  이름이 유효하고 겹치지 않으면 `@Hero`처럼 사용 가능, `report.attached[].mention`에 각 에셋의 토큰 표시), 매칭 검수(`off|warn|strict`),
  `compress_refs`(토큰 1/4) / `encode_cache`(VAE 인코딩 캐시) 스위치
* `MiniMax H3 Image to Video (TJ)` — 첫/마지막 프레임을 이미지 연결 또는 에셋 콤보로 지정
* **카테고리 관리**: 추가·이름변경·삭제·순서변경 REST(`/tj_node/reflib/categories`). `etc`는 고정입니다.
* CATEGORY: `✨ TJ_Node/Reference`

---

## ✨ Video Resize (TJ)

`AI_One_Studio` 갤러리 전용 웹 "↔ Resize" 후처리 툴을 그래프 노드로 이식한 버전 —
어떤 워크플로우든 프레임 로더(예: `VHS_LoadVideo`) 뒤, 인코더(`CreateVideo` /
`VHS_VideoCombine`) 앞에 끼워 쓸 수 있습니다. ComfyUI 코어 `ImageScale` /
`ImageScaleBy` 와 동일한 `comfy.utils.common_upscale` 을 그대로 재사용해
스케일/크롭 품질이 코어 노드와 같습니다.

5가지 모드:
* **Long side** — 종횡비 유지, 긴 변을 `target_px` 에 맞춤
* **Short side** — 종횡비 유지, 짧은 변을 `target_px` 에 맞춤
* **Ratio** — `ratio_w:ratio_h` 로 **원본 해상도에서 센터크롭만**(스케일 없음)
* **Mega Pixel** — 종횡비 유지한 채 전체 픽셀 수가 `megapixels` 에 맞도록 균일 스케일
* **Width x Height** — `target_width`/`target_height` 정확히 맞춤. `crop_mode`
  `"crop"` = 커버되게 스케일 후 센터크롭(비율 유지) / `"stretch"` = 그대로 리사이즈(왜곡)

홀수 프레임 크기는 일부 비디오 인코더가 거부해서 모든 모드가 결과 크기를 짝수로
반올림합니다.

* 입력: `images`, `mode`, `upscale_method`, `target_px`, `ratio_w`, `ratio_h`,
  `megapixels`, `target_width`, `target_height`, `crop_mode`
* 출력: `images`, `width`, `height`
* 무선: `get_name`(images 입력 embedded Get) + `setnode_name`/`Auto Set`(3-출력
  embedded Set — 켜면 `이름_images`/`이름_width`/`이름_height` 로 각각 등록)
* CATEGORY: `✨ TJ_Node/Video`

---

## ✨ Wan SCAIL Extend Sampler (TJ)

Wan 2.1 SCAIL-2의 **generate + extend 그래프를 한 노드로** 접은 샘플러. 기본 구간을 만들고
이어서 확장 구간을 반복 생성해 긴 영상을 만듭니다.

* 입력: `model`, `clip`, `vae`, `reference_image`, `pose_video`, `positive`, `negative`,
  `width`, `height`, `base_frames`, `extend_segments`, `seed`, `steps`, `cfg`,
  `sampler_name`, `scheduler`, `shift`, `previous_frame_count`
* `color_match` / `color_anchor` — 확장 구간에서 색이 밀리는 것을 보정
* 출력: `images`, `frame_count`
* CATEGORY: `✨ TJ_Node/Video`

---

## ✨ Create SCAIL-2 Colored Mask (TJ) / Mask Color Fill (TJ)

* `Create SCAIL-2 Colored Mask (TJ)` — 코어 `SCAIL2ColoredMask`를 실행한 뒤 `pose_mask_offset` / `reference_mask_offset`(-64~64)으로 인물
  가장자리를 늘리거나(+) 줄입니다(-). `-1`은 어느 모드에서나 인물 주변에 남은 배경색을 깎습니다. 출력 `pose_video_mask`, `reference_image_mask`.
  CATEGORY: `✨ TJ_Node/Video`
* `Mask Color Fill (TJ)` — `MASK`를 지정한 색으로 칠해 `IMAGE`로 만듭니다. `mask_offset`, `feather`, SCAIL-2 방식 흑/백 배경
  (`replacement_mode`, `use_as`). 출력 `image`, `mask`. CATEGORY: `✨ TJ_Node/Image`

---

## ✨ Camera Control (TJ)

* 입력: `image`(선택, 그대로 통과 · 내용 분석 없음), `base_prompt`. 이미지가 연결되면 `reference` 모드, 없으면 `text` 모드(자동).
* 출력: `image`, `full_prompt`(base_prompt + 카메라 문구), `camera_prompt`(카메라 문구만).
* 패널 디자인과 3D 장면은 ONE STUDIO의 ANGLE 패널과 같습니다. 3D에서 **분홍 링 = 방향(45°), 청록 호 = 앵글, 왼쪽 주황 바 = 카메라 높이, 노란 막대 = 거리**를 잡고 끌면 아래 H/V/Y/Z 값이 바뀌고, 값을 고르면 3D가 따라갑니다. 휠 = 거리.
* `show_values`(기본 꺼짐)를 켜면 문장에 수치를 괄호로 넣습니다: `(turned 45° counter-clockwise)`(피사체가 돌아선 각도, 위에서 본 방향, 0~180°), `(elevation 45°)`(+ = 내려다봄), `(distance 5/10)`(1 = 가장 가까움). / The `show_values` switch adds these numbers to the sentence.
* 높이를 바꿔도 고른 앵글은 유지됩니다(불가능한 높이에서는 가까운 앵글이 대신합니다).
* 좌우·배치·렌즈·초점·피사체 방향은 드롭다운(피사체 방향은 `text` 모드에서만). ↺ = 초기화, 프롬프트 상자 클릭 = 복사.
* 문구 수정: `nodes/utility/data/camera_phrases.json` (재시작 필요 없음).
* `LLM (TJ)`와 연결: `camera_prompt` → `camera_info`.
* CATEGORY: `✨ TJ_Node/Utility`

---

## ✨ MiniMax H3 독립 캔버스 노드 세트

MiniMax H3 워크플로우를 올인원 스튜디오 노드(STUDIO_ONE) 밖에서도 순정 ComfyUI 캔버스에서
그래프 배선만으로 쓸 수 있도록 분리한 노드들. 조건부 로직(레퍼런스 인코딩, 프레임 정렬 등)은
ComfyUI 공식 `comfy_extras/nodes_minimax_h3.py`를 그대로 재사용합니다.

* **`MiniMax H3 Prompt Queue (TJ)`** — `prompt_count`만큼 `prompt_1..N` 텍스트 필드를 노출하고
  큐 자동 반복(Start/Stop/Reset)까지 이 노드 하나가 지휘합니다(Queue Loop 흡수). 출력:
  `prompt`, `index`, `total_count`.
* **`MiniMax H3 Sequencer (TJ)`** — 모드 스위치(Text/First-Last/Reference) + Audio Lock + One-Take를
  하나로 통합. Audio Lock 노드와 One-Take 노드를 그냥 체인으로 연결하면 뒤 노드가
  `noise_mask`를 통째로 덮어써서 앞 노드 마스크가 사라지는 문제가 있는데, video/audio 마스크를
  하나의 `NestedTensor`로 합쳐 한 번만 기록해서 이 문제를 원천 차단합니다. 입력: `clip`, `vae`,
  `audio_vae`, `prompt`, `mode`, `width`, `height`, `length`, Audio Lock/One-Take 관련 위젯,
  first/last frame·reference 이미지/비디오/오디오(optional). 출력: `positive`, `latent`, `audio`,
  `fps`, `total_frame`, `report`.
* **`MiniMax H3 One-Take Sampler (TJ)`** — Sequencer + 샘플러 체인(RandomNoise/BasicGuider/
  KSamplerSelect/BasicScheduler/SamplerCustomAdvanced) + 디코더(타일 옵션 포함) + 클립 간 latent
  체크포인트 저장/로드를 전부 하나로 묶은 올인원 샘플러. `duration`(초)을 24fps 프레임으로
  환산 후 H3의 17k+5 그리드에 맞춰 자동 정렬합니다. 모델 패치(SageAttention, FirstBlockCache,
  SigmaShift 등)는 이 노드 밖에서 `model` 입력에 이미 끝내고 들어와야 합니다. 출력: `images`,
  `audio`, `fps`, `total_frame`, `report`.
* **`MiniMax H3 Audio Lock (TJ)`** — 오디오를 원본 그대로 고정(`lock`)하거나 `strength`만큼만
  유지하고 나머지는 모델이 새로 생성(`remix`). `fit`으로 길이 안 맞을 때 처리(무음 패딩/루프/
  경고만). `VHS_LoadVideo`의 `AUDIO` 출력(`LazyAudioMap`, dict가 아닌 `Mapping`)도 지원.
* **`MiniMax H3 Latent Continuation (TJ)`** — 클립 간 latent 레벨 연속성(One-Take). 이전
  클립의 샘플링된 AV latent 꼬리를 다음 클립의 빈 latent 머리에 복사하고 대응하는
  `noise_mask`를 만듭니다. `overlap_frames`(기본 39프레임=1.625초, 17k+5 그리드 자동 정렬),
  `lock_audio`(켜면 오디오 latent 전체를 mask=0으로 고정).
* **`MiniMax H3 Save Latent Checkpoint (TJ)` / `MiniMax H3 Load Latent Checkpoint (TJ)`** —
  클립 간 raw AV latent를 `<이름>.h3lat.safetensors`로 왕복 저장/로드. 멀티-클립 relay가
  클립마다 별도 큐를 넣어(VRAM 확보를 위한 모델 언로드) 인메모리로 다음 클립에 latent를
  못 넘길 때 이 파일 경로로 이어줍니다. Load 쪽 `index`를 연결하면 `index<=1`(첫 클립)일 때만
  파일 없어도 에러 없이 넘어갑니다.
* **`MiniMax H3 Output (TJ)`** — 프레임을 mp4로 인코드하고(오디오 있으면 mux), One-Take 모드에서는
  같은 `manifest_name`의 모든 클립을 하나의 매니페스트로 묶습니다. 출력: `images`, `video`,
  `audio`, `fps`, `total_frame`, `report`.
* CATEGORY: `✨ TJ_Node/Video` (전부)

## ✨ Free Text Encoder VRAM (TJ)

텍스트 인코더 로드 → conditioning 계산 → 디퓨즈 모델 로드/샘플링/디코드 순서로 도는 어떤
워크플로우든, conditioning이 나온 직후 텍스트 인코더를 강제로 VRAM에서 내리는 범용 유틸리티
노드입니다(MiniMax H3 전용 아님 — CLIP을 쓰는 어떤 노드 조합에도 사용 가능). ComfyUI의 스마트
메모리 관리가 모든 조각을 100% 안 내려주는 경우를 명시적으로 보정합니다.

* 입력: `clip`(내릴 텍스트 인코더), `trigger`(아무 타입 — conditioning 등, 그대로 통과시키는 용도)
* 출력: `trigger`(그대로), `report`(해제 전/후 free VRAM)
* CATEGORY: `✨ TJ_Node/Utility`

---

## ✨ Smart Show (TJ)

TJ_NODE의 Universal Debug Viewer입니다.
Universal debug viewer of TJ_NODE.

---

자동으로 데이터 타입을 분석하고 표시합니다.
Automatically detects and visualizes workflow data types.

지원 타입:
Supported Types:

* IMAGE
* STRING
* FLOAT
* INT
* JSON
* LIST
* VIDEO
* AUDIO

---

핵심 기능:
Core Features:

* Automatic Type Detection
* Text Viewer
* Media Viewer
* JSON Inspector
* Wireless Receive
* Embedded Get

---

추천 사용:
Recommended Usage:

* Workflow Debug
* Metadata Inspect
* Prompt Inspect
* JSON Visualization
* Audio/Video Check

---

## ✨ Prompt Text (TJ)

Workflow용 Modular Prompt Architecture Node입니다.
Modular prompt architecture node for workflows.

---

긴 Text Wire 없이 Prompt를 구조적으로 관리할 수 있습니다.
Allows structured prompt management without giant text wires.

---

핵심 기능:
Core Features:

* Embedded Get
* Prompt Reuse
* Wireless Prompt Routing
* Prompt Block Architecture

---

추천 사용:
Recommended Usage:

* Character Prompt
* Style Prompt
* Camera Prompt
* Lighting Prompt
* Reusable Prompt Blocks

---

## ✨ Text Concatenate (TJ)

Dynamic Text Combine Node입니다.
Dynamic text combination node.

---

여러 Prompt Block을 결합하여 최종 Prompt를 생성합니다.
Combines multiple prompt blocks into final prompts.

---

핵심 기능:
Core Features:

* Dynamic Inputs
* Custom Delimiter
* Multi Prompt Merge
* Scalable Text Combine

---

추천 사용:
Recommended Usage:

* Character + Style Prompt
* Camera + Lighting Prompt
* Modular Prompt Pipeline
* Prompt Layer Architecture

---

## ✨ Go & Stop (TJ)

Workflow 실행 중 사용자가 직접 계속(Go) 또는 중단(Stop)을 선택할 수 있는 수동 게이트 노드입니다.
Manual gate node allowing users to continue (Go) or abort (Stop) mid-workflow.

---

핵심 기능:
Core Features:

* ANY 타입 Pass-through
* Go / Stop 버튼 (UI 오버레이)
* Sound Notice (알림음 지원)
* `timeout_sec` 위젯 — 사용자 설정 가능한 최대 대기 시간 (0=무제한)
* 타임아웃 초과 시 자동 Stop 처리

---

주의:
Note:

ComfyUI 실행 스레드를 점유하는 구조이므로 타임아웃 설정을 권장합니다.
Since this occupies the ComfyUI execution thread, setting a timeout is strongly recommended.

---

추천 사용:
Recommended Usage:

* Intermediate Result Inspection
* Human-in-the-loop Workflow
* Conditional Generation Gate
* Manual Quality Control Checkpoint

---

## ✨ Save Text File (TJ)

문자열을 파일로 저장하고, 저장한 텍스트를 그대로 다시 출력합니다(체인 중간에 끼워 넣어도
흐름이 끊기지 않습니다).

* `path`, `filename_prefix`, `filename_suffix`, `filename_delimiter`
* `filename_number_padding` — 연번 자릿수
* `file_extension`(예: `txt`), `encoding`
* 무선 Set/Get: `get_name`(수신) / `setnode_name`(송신)
* 출력: `text`
* CATEGORY: `✨ TJ_Node/Utility`

---

## ✨ LED Display (TJ)

전광판 스타일로 값을 크게 표시하는 노드. 긴 워크플로우에서 시드·인덱스·카운트처럼
멀리서도 확인해야 하는 값을 눈에 띄게 띄워 두는 용도입니다.

* `text`, `label`, `value`, `font_size`, `text_color`, `bg_color`
* `value` 는 와일드카드 타입이라 어떤 값이든 받아서 표시하고, 그대로 통과시킵니다.
* 출력: `value` (입력을 그대로 패스스루)
* CATEGORY: `✨ TJ_Node/Utility`

---

## ✨ Motion Smooth (TJ)

DenoMCP의 모션 스무스 원리(공개 페이지의 설명)를 보고 독자적으로 다시 만든 노드입니다. 코드는 가져오지 않았습니다.
A reimplementation of the principle described on DenoMCP's public page; no code was copied.

| 입력 / Input | 설명 / Description |
|---|---|
| `images` | 입력 영상 프레임 / input frames |
| `fix_timing` | 장면마다 반복되는 타이밍 어긋남을 찾아 어긋난 프레임만 RIFE로 다시 만듭니다 (기본 켬) / re-render only frames that are off their slot |
| `motion_blur` | 앞뒤 프레임 쪽의 보간 장면을 합쳐 모션 블러를 만듭니다 (기본 켬, 약 3배 시간) / blend interpolated moments before and after each frame |
| `blur_strength` | 0~1은 블러를 섞는 비율(0 = 원본과 동일), 1~3은 가상 셔터가 길어집니다 (기본 1.0). 0.5 정도가 디테일이 더 남습니다 / 0-1 mixes the blur in, above 1 lengthens the shutter |

- 출력: `images`(프레임 수 동일), `report`(장면, 주기, 다시 만든 프레임의 JSON).
- 움직임이 거의 없는 픽셀(앞뒤 프레임과 2% 미만 차이)은 블러가 0이고, 8% 이상 변하면 전체 블러가 걸립니다. 임곗값은 한 영상으로 정한 값이라 다른 영상에서 조정이 필요할 수 있습니다.
- 가중치: `models/rife/`, 이 노드 팩의 `models/`, 또는 `custom_nodes/*/ckpts/rife/`에서 `rife49.pth`를 찾습니다.
- 한계: 정지 프레임으로 보면 블러가 걸린 곳의 디테일이 줄어듭니다(재생에서는 움직임이 이어져 보임). 어긋남이 없는 영상은 "regular"로 판정해 블러만 적용합니다.

## ✨ Film Grain (TJ)

| 입력 / Input | 설명 / Description |
|---|---|
| `images` | 입력 프레임 / input frames (알파 채널은 그대로 유지 / alpha is kept) |
| `amount` | 0~1 (기본 0.25). 0이면 입력 그대로 / 0 returns the input unchanged |
| `size` | 0.01~3.0 (기본 0.1). 작을수록 고운 입자 / smaller = finer |
| `color` | 0 = 단색, 1 = 채널별 입자 / 0 = monochrome, 1 = per-channel grain |
| `lum_bias` | 0 = 균일, 1 = 어두운 곳 위주 / 0 = uniform, 1 = shadows |
| `noise_mode` | `smooth`(보간) / `grainy`(셀마다 하나의 값) |
| `seed`, `animated` | `animated` 켬(기본)이면 프레임마다 다른 그레인, 끄고 `seed` 0이면 고정 패턴(기존 셰이더와 같음) / per-frame grain, or the old fixed pattern |

- 스튜디오 원 후처리의 Add Grain 셰이더와 같은 노이즈(PCG 해시, quintic 보간, `amount`×0.15)를 torch로 옮긴 것으로, 셰이더 알고리즘의 파이썬 기준 구현과 최대 오차 3e-7입니다.
- 메모리: 프레임을 몇 장씩 처리하고 결과를 하나의 출력 텐서에 씁니다(추가 RAM ≈ 출력 크기). 기본 설정 1920x1088 240프레임: 서버 기록 17초 / 11.6초, VRAM 약 2GB(하니스 측정).

## ✨ Image Folder Loader (TJ)

**폴더의 이미지를 이름순으로 하나씩 실행 / Run a folder's images one by one, in name order**

| 입력 / Input | 설명 / Description |
|---|---|
| `folder` | 이미지 폴더. 상대 경로는 ComfyUI input 폴더 기준 / Image folder; a relative path starts from ComfyUI's input folder |
| `start_at` | 처음 실행할 이미지 번호(1 = 이름순 첫 번째) / First image to run (1 = first in name order) |
| `end_at` | 마지막 이미지 번호. 0 = 끝까지 / Last image to run; 0 = to the end |
| `include_subfolders` | 하위 폴더도 읽기(기본 꺼짐) / Also read sub-folders (default off) |
| `subfolder_depth` | 몇 단계 아래까지 읽을지, 1~20(1 = 바로 아래 폴더) / How many levels down (1 = the direct sub-folders) |

- **Start / Stop**: Start는 `start_at`부터 `end_at`까지 이미지마다 한 번씩 실행하고 끝에서 자동 정지합니다. 오류나 취소가 나면 멈춥니다. / Start runs the workflow once per image and stops at the end; an error or a cancel also stops it.
- **패널 / Panel**: 폴더의 이미지 수, `range a - b`, 진행 막대와 `N / M`, 현재 파일 이름. / Image count, range, progress bar and the current file name.
- **정렬 / Order**: 숫자는 숫자로 정렬(`img2` < `img10`). 하위 폴더 이미지는 폴더별로 묶임. / Numbers sort as numbers; sub-folder images stay together.
- **출력 / Outputs**: `image`(원래 크기, EXIF 회전 반영), `mask`(투명 부분 = 1), `filename`(확장자 없음), `current_index`, `total_count`(실행할 장수). / `image` at its own size, `mask` (1 where transparent), `filename` without extension, `current_index`, `total_count` (images to run).
- 지원 형식 / Formats: png, jpg, jpeg, webp, bmp, tif, tiff.
- Wireless Set/Get(`get_name`, `auto_set`, `setnode_name`) 지원.

## ✨ Video Grid Comparer (TJ)

폴더 안의 영상들을 **격자로 배치해 한 화면에서 비교**하는 노드. 같은 프롬프트를 설정만
바꿔 여러 번 뽑았을 때 결과를 나란히 놓고 고르는 용도입니다.

* `folder_path` — 비교할 영상들이 있는 폴더
* `grid_layout` — 격자 배치 방식
* CATEGORY: `✨ TJ_Node/Utility`

---

## ✨ Time Segment List (TJ)

전체 길이를 **겹침(overlap)을 둔 시간 구간 목록**으로 잘라 주는 노드. 긴 영상을 구간별로
나눠 처리하거나, 구간마다 다른 프롬프트를 적용할 때 씁니다.

* `start_sec`, `duration_sec`, `total_sec`, `overlap_sec`
* `include_over_total` — 마지막 구간이 전체 길이를 넘어갈 때 포함할지 여부
* `format_mode` — 출력 문자열 형식
* 출력: `segment_list`, `segment_count`
* CATEGORY: `✨ TJ_Node/Etc`

---

# 🛠 Loaders System

TJ_NODE Loaders는 Model / Clip / VAE 로딩을 더 유연하고 구조적으로 운영하기 위한 노드 그룹입니다.
TJ_NODE Loaders is a node group for flexible and structured loading of Model, Clip, and VAE assets.

카테고리: `✨ TJ_Node/Loaders`

---

## ✨ Model Set Loader (TJ)

Model / Clip / VAE를 각각 개별 드롭다운으로 선택하여 CheckpointLoaderSimple처럼 한 노드에서 MODEL + CLIP + VAE를 한 번에 출력합니다.

Select Model, Clip, and VAE independently but output all three together — just like CheckpointLoaderSimple.

---

입력 위젯:
Input Widgets:

| 위젯 | 설명 |
| --- | --- |
| `auto_set` | Auto Set ON/OFF — 출력 슬롯을 Wireless Provider로 자동 등록 |
| `model_name` | diffusion_models / unet / GGUF 모델 선택 |
| `model_dtype` | UNETLoader weight_dtype (default / fp8_e4m3fn / fp8_e5m2 / fp16 / bf16) |
| `clip_name` | text_encoders / clip 파일 선택 |
| `clip_type` | CLIPLoader type (아키텍처 타입 — ComfyUI에서 동적으로 탐색) |
| `clip_dtype` | CLIPLoader weight_dtype |
| `vae_name` | vae 폴더 파일 선택 |

---

출력:
Outputs:

* MODEL
* CLIP
* VAE

---

핵심 특징:
Key Features:

* GGUF 파일 자동 감지 → `UnetLoaderGGUF` / `CLIPLoaderGGUF` 자동 전환
* 각 슬롯 `[none]` 선택 시 해당 출력만 None 반환 (부분 연결 가능)
* CLIPLoader type 동적 탐색 — 하드코딩 없음
* Auto Set ON 시: `{이름}/MODEL ▶`, `{이름}/CLIP ▶`, `{이름}/VAE ▶` Wireless Provider 자동 생성

---

추천 사용:
Recommended Usage:

* Flux / SDXL / SD3 분리 모델 로딩
* GGUF 모델 + text encoder 조합
* 공통 VAE 공유 Workflow
* Wireless Model Routing

---

## ✨ Multi Model Selecter (TJ)

최대 64개 슬롯의 동적 모델 선택기입니다. Model / Checkpoint / Clip / VAE를 동적 슬롯 구조로 선택하고 출력합니다.
Dynamic model selector with up to 64 slots. Supports Model, Checkpoint, Clip, and VAE selection with dynamic slot management.

---

지원 Select Type:
Supported Select Types:

* Model (diffusion_models / unet / GGUF)
* Checkpoints (MODEL + CLIP + VAE 3출력)
* Clip (text_encoders / clip)
* VAE

---

출력 모드:
Output Modes:

| 모드 | 설명 |
| --- | --- |
| Model Direct out | 모델 객체를 직접 출력 (각 슬롯 = 1 출력) |
| Model Path out | 모델 파일 경로를 STRING으로 출력 |

---

핵심 기능:
Core Features:

* Dynamic Slot Management (JS 기반 동적 슬롯 추가/제거)
* 연결된 출력 슬롯만 선택적 로드 (PROMPT 기반 최적화)
* PROMPT 감지 실패 시 전체 로드 fallback
* Auto Set 내장 — 각 출력 슬롯 Wireless Provider 자동 등록
* Clip type 슬롯별 개별 지정 지원

---

추천 사용:
Recommended Usage:

* Multi Model A/B Compare Workflow
* Dynamic Model Switch
* Batch Model Test
* Model Path Routing

---

## ✨ Index LoRA Loader (TJ)

폴더 안의 LoRA를 **인덱스 번호로** 골라 적용하는 로더. Queue Loop과 함께 쓰면 LoRA를 하나씩
바꿔 가며 자동으로 순회 테스트할 수 있습니다.

* `index` — 몇 번째 LoRA를 쓸지. Queue Loop의 `index` 출력을 연결하면 실행마다 자동으로 넘어갑니다.
* `folder_filter` — 특정 하위 폴더로 대상 한정
* `overflow_mode` — 인덱스가 목록 범위를 넘어갔을 때의 처리
* 무선 Set/Get: `get_name_model`, `get_name_clip`, `get_name_index`, `auto_set`
* 출력: `MODEL`, `CLIP`, `lora_name`, `current_index`, `total_count`
* 짝 노드로 **Index LoRA Loader Counter (TJ)** 가 있으며, 대상 LoRA 총 개수를 세어
  Queue Loop의 `queue_count`에 그대로 연결할 수 있습니다.
* CATEGORY: `✨ TJ_Node/Loaders`

---

## ✨ Show Any (TJ)

Lightweight universal workflow inspection node.
경량 Universal Workflow Inspect Node입니다.

---

Show Any는 다양한 타입의 데이터를 안전하게 펼쳐서 표시하면서 원본 값을 그대로 통과시키는 Debug / Monitor Node입니다.
Show Any safely visualizes workflow data while preserving the original passthrough output.

---

지원 타입:
Supported Types:

* STRING
* INT / FLOAT
* LIST
* JSON / DICT
* TENSOR
* PYTHON OBJECT

---

핵심 기능:
Core Features:

* Universal ANY Input
* Original Passthrough Output
* Tensor Summary
* JSON-safe Display
* Copy Button
* Embedded Get
* Wireless Provider Support

---

추천 사용:
Recommended Usage:

* Workflow Debug
* Tensor Inspection
* Metadata Visualization
* Wireless Provider Inspect
* Smart Converter Status Check

---

## ✨ Smart Converter (TJ)

Universal Type Conversion Node입니다.
Universal type conversion utility node.

---

ANY 입력을 다양한 타입으로 안전하게 변환합니다.
Safely converts ANY input into multiple workflow data types.

---

지원 타입:
Supported Types:

* AUTO
* INT
* FLOAT
* STRING
* BOOLEAN
* TENSOR
* LIST
* DICT
* JSON

---

핵심 기능:
Core Features:

* Dynamic Output Type
* Status Output
* Strict Mode
* Embedded Get
* Wireless Conversion Workflow

---

strict_mode OFF 상태에서는 변환 실패 시 기본값과 WARN status를 반환합니다.
When strict_mode is OFF, conversion failures return fallback values with WARN status output.

---

추천 사용:
Recommended Usage:

* String → Number Conversion
* Tensor Scalar Conversion
* Metadata → JSON
* Wireless Type Correction
* Boolean Workflow Control

---

## ✨ TJ_NODE Floating Launcher

캔버스에 떠 있는 "TJ" 드래그 가능 버튼으로, 클릭하면 패널이 열려 TJ_NODE(+설치돼 있으면
ComfyUI-TJ_NODE_STUDIO_ONE의 올인원 생성 패널들)의 노드를 카테고리/검색으로 찾아 클릭 한 번에
캔버스에 배치할 수 있습니다. Wireless/Utility/Image/Preview/Video/LLM/LoRA/Sampling/Generator
카테고리, 최근 사용 5개, `Set/Get/Multi Get` 퀵 버튼 포함.

* **on/off 토글** — Settings ⚙️ → **TJ_NODE → Tools → Floating Launcher** →
  "Show TJ_NODE floating launcher" (기본 켜짐). 꺼도 배치 리스너 자체는 항상 설치돼 있어
  버튼만 없을 뿐 아무 부작용 없음.
* 등록되지 않은(설치 안 된 팩의) 노드는 목록에 회색으로 "missing"으로 표시됩니다.
* 등록된 노드 타입 확인 결과는 캐시됩니다 — 레지스트리가 60개+로 늘면서 패널 열기/검색/탭
  전환마다 매번 다시 스캔하면 느려지던 문제를 고쳤습니다(패널을 다시 열 때만 재확인).
* 등록 목록 파일: `web/js/tj_node_floating_launcher_registry.js` (노드 추가/이동은 이 파일만
  편집하면 됨)

---

## ✨ Shortcut Launcher (TJ)

Workflow 내부에서 폴더, 파일, URL을 즉시 실행하는 Utility Launcher Node입니다.
Utility launcher node for opening folders, files, and URLs directly inside workflows.

---

핵심 기능:
Core Features:

* Multi Shortcut Buttons
* Folder / File Launch
* URL Launch
* JSON Export / Import
* Color Preset
* Tooltip Support
* Settings Modal

---

추천 사용:
Recommended Usage:

* Output Folder Launch
* Custom Node Folder
* GitHub Repository
* Civitai Upload Page
* Workflow Asset Folder
* Documentation Shortcut

---

## ✨ VHS Hotkey Remote (Utility Extension)

TJ VHS Hotkey Remote는 일반 노드가 아닙니다.
TJ VHS Hotkey Remote is NOT a standard node.

---

VideoHelperSuite(VHS) preview를 키보드 단축키로 직접 제어하는 Global Utility Extension입니다.
A global utility extension for controlling VideoHelperSuite previews using keyboard shortcuts.

---

설치 위치:
Installation Path:

```text
ComfyUI/custom_nodes/ComfyUI-TJ_NODE/web/js/
```

파일명:
Filename:

```text
tj_vhs_hotkey_remote.js
```

---

지원 단축키:
Supported Shortcuts:

| Shortcut | Function           |
| -------- | ------------------ |
| Space    | Pause / Play       |
| Alt + H  | Preview Hide       |
| Alt + M  | Mute               |
| Alt + O  | Open in Browser    |
| Alt + S  | Save Preview       |
| Alt + C  | Copy Original Path |
| Alt + Y  | Sync Preview       |

---

동작 방식:
Behavior:

```text
Select VHS Preview Node
 ↓
Press Shortcut
 ↓
Instant Preview Control
```

---

추천 사용:
Recommended Usage:

* Animation Inspection
* Frame Compare
* VFI Workflow
* Interpolation Workflow
* Rapid Preview Control

---

필요 없으면 단순히 JS 파일만 삭제하면 됩니다.
Can be removed simply by deleting the JS file.

---

# 🛠 Save Pipeline System

TJ Save Pipeline은 단순 Save Node 구조가 아닙니다.
TJ Save Pipeline is not just another save node structure.

Workflow 결과를 구조적으로 유지하기 위한 Result Management Architecture입니다.
It is a result management architecture for structurally organizing workflow outputs.

---

## ✨ Save Image (Primary-TJ)

TJ Save Pipeline의 기준 Save Node입니다.
Primary save node of TJ Save Pipeline.

---

핵심 역할:
Core Roles:

* Base Save Path Creation
* Save Context Generation
* Filename Structure Management
* Downstream Save Sync

---

지원 기능:
Core Features:

* Save Context Lifecycle
* Filename Prefix
* Collision Handling
* Metadata Save Structure

---

추천 사용:
Recommended Usage:

* Main Result Save
* Generation Base Save
* Workflow Save Start Point

---

## ✨ Save Image (Suffix-TJ)

Primary Save Context를 이어받아 후속 결과를 저장합니다.
Stores downstream results using inherited Primary Save Context.

---

핵심 기능:
Core Features:

* Suffix Save Chain
* Result Grouping
* Save Context Sync
* Filename Consistency

---

추천 사용:
Recommended Usage:

* Upscale Result
* Detail Pass
* Compare Output
* Mask Save
* Workflow Variations

---

예시 구조:
Example Structure:

```text id="abgwx3"
main.png
main_upscale.png
main_detail.png
main_compare.png
```

---

## ✨ Save Image (Eclipse Suffix-TJ)

Eclipse Metadata 기반 Save Pipeline입니다.
Eclipse metadata-based save pipeline.

---

원본 파일 구조를 유지하면서 후속 결과를 저장합니다.
Preserves original file structures while saving downstream results.

---

핵심 기능:
Core Features:

* Original Path Tracking
* Eclipse Metadata Sync
* Relative Path Restore
* Metadata Save Chain

---

추천 사용:
Recommended Usage:

* Eclipse Workflow
* Dataset Pipeline
* Metadata Tracking Workflow
* Original Structure Preservation

---

# ✨ Workflow Architecture Strategy

TJ_NODE의 핵심은 단순 Node 기능이 아닙니다.
The core of TJ_NODE is not individual node functionality.

핵심은 Workflow Architecture입니다.
The real core is Workflow Architecture.

---

TJ Workflow의 핵심 철학은 다음과 같습니다.
The core philosophy of TJ Workflow is:

```text id="0upn18"
Maintainable Workflow Architecture
```

---

TJ Workflow에서는 다음 구조를 권장합니다.
TJ Workflow recommends the following structure.

```text id="1wjlwm"
INPUT
 ↓
GENERATION
 ↓
EDIT
 ↓
UPSCALE
 ↓
PREVIEW
 ↓
SAVE
```

---

각 Section 내부는 짧은 Wire를 사용합니다.
Short wires are used inside each section.

Section 간 연결은 Wireless Routing을 사용합니다.
Wireless routing is used between sections.

---

핵심 구조:
Core Strategy:

```text id="y6i2ep"
Short Wires Inside Sections
Wireless Routing Between Sections
```

---

# ✨ Recommended Workflow Design

TJ Workflow에서는 다음 전략을 추천합니다.
TJ Workflow recommends the following workflow strategies.

---

## ✅ Recommended

### Embedded Get 적극 사용

Heavy usage of Embedded Get

긴 Visible Wire 대신 Local Wireless Receive를 권장합니다.
Use local wireless receive instead of giant visible wires.

---

### Section Architecture 사용

Use Section Architecture

Workflow를 기능 단위로 분리하는 것을 권장합니다.
Split workflows into functional sections.

---

### Multi Router 중심 구조

Multi Router-centered Structure

Workflow Branch를 구조적으로 분리합니다.
Structurally separate workflow branches.

---

### Save Chain 유지

Maintain Save Chain

Workflow 결과를 그룹 단위로 유지합니다.
Keep workflow outputs grouped structurally.

---

### Stable Provider Naming 사용

Use Stable Provider Naming

Provider 이름은 Routing Map 역할을 수행합니다.
Provider names act as routing maps.

---

# ❌ Anti-Patterns

TJ Workflow에서는 다음 구조를 비추천합니다.
TJ Workflow strongly discourages the following structures.

---

## Giant Visible Wire

Workflow 전체를 가로지르는 긴 Wire 구조.
Massive visible wires crossing the entire workflow.

---

## Duplicate Provider Names

```text id="2h7uhs"
MAIN_IMAGE
MAIN_IMAGE
MAIN_IMAGE
```

중복 Provider는 Reconnect 문제를 발생시킵니다.
Duplicate providers can cause reconnect instability.

---

## Random Naming

```text id="t3f6u4"
test
aaa
temp
123
```

의미 없는 이름은 Workflow 유지보수를 어렵게 만듭니다.
Meaningless naming makes workflow maintenance difficult.

---

## Random Save Structure

무작위 Save Node 사용 구조.
Chaotic save node usage.

결과 추적이 거의 불가능해집니다.
Makes result tracking extremely difficult.

---

## Giant Chaos Workflow

Section 구조 없이 모든 노드를 하나의 영역에 배치하는 방식.
Placing all nodes in one giant unstructured workflow.

---

# ✨ Reload-Safe Workflow Architecture

TJ_NODE는 Reload-safe Workflow를 매우 중요하게 설계합니다.
TJ_NODE is heavily designed around reload-safe workflow architecture.

---

지원 기능:
Core Features:

* Wireless Reconnect
* Provider Restore
* Fake-Wire Rebuild
* Preview Restore
* Save Context Restore
* Embedded Get Reconnect

---

추천 전략:
Recommended Strategy:

✅ Stable Provider Naming
✅ Auto Set Structure
✅ Save Chain Consistency
✅ Frequent Workflow Save

---

비추천:
Avoid:

❌ Random Provider Rename
❌ Duplicate Providers
❌ Unstable Dynamic Branches

---

# ✨ Preview Lifecycle Architecture

TJ Preview는 단순 Preview Node가 아닙니다.
TJ Preview is not just a preview node system.

TJ Preview는 Workflow Inspection Architecture입니다.
TJ Preview behaves as workflow inspection architecture.

---

관리되는 상태:
Managed States:

* Preview Image
* Snapshot State
* Fullscreen State
* Grid Layout
* Reload Metadata

---

핵심 기능:
Core Features:

* Snapshot Preview
* Reload-safe Restore
* Batch Grid
* Fullscreen Viewer
* Video Playback
* Audio Controller

---

TJ Preview Copy는 Live Mirror가 아닙니다.
TJ Preview Copy is NOT a live mirror.

현재 상태를 Snapshot 형태로 보존합니다.
It preserves workflow states as snapshots.

---

추천 사용:
Recommended Usage:

* Compare Workflow
* Workflow Checkpoints
* Result Tracking
* Debug Snapshot
* Before/After Comparison

---

# ✨ Wireless Lifecycle System

TJ Wireless System은 단순 연결 시스템이 아닙니다.
TJ Wireless System is not a simple connection system.

내부적으로 Wireless Lifecycle Architecture를 사용합니다.
Internally, it uses a Wireless Lifecycle Architecture.

---

관리 기능:
Managed Systems:

* Provider Registry
* Wireless Reconnect
* Fake-Wire Sync
* Cleanup
* Reload Restore
* Dynamic Provider Refresh

---

Get Node와 Embedded Get는 동일한 Lifecycle 위에서 동작합니다.
Get Nodes and Embedded Get run on the same wireless lifecycle system.

---

핵심 기능:
Core Features:

* Dynamic Provider Detection
* Invalid Provider Cleanup
* Ghost Wire Cleanup
* Hover Wire Sync
* Realtime Registry Refresh

---

# ✨ Context Menu Features

TJ_NODE는 다양한 Workflow Utility Menu를 제공합니다.
TJ_NODE provides various workflow utility menus.

---

지원 메뉴:
Supported Menus:

```text id="j2vl0g"
TJ Node
 ├─ Refresh ALL Get Nodes
 ├─ Realtime Wires View Mode
 ├─ Show ALL Wires
 ├─ Properties
 └─ Properties Panel
```

---

## Refresh ALL Get Nodes

Provider 리스트를 재구성합니다.
Rebuilds provider lists.

추천 사용:
Recommended Usage:

* Provider Rename
* Reload Issues
* Eclipse Sync Problems
* Invalid Get List

---

## Realtime Wires View Mode

Hover 시에만 Hidden Wire를 표시합니다.
Displays hidden wires only during hover.

---

추천 설정:
Recommended Setting:

```text id="kl8q5d"
Realtime Wires View Mode = ON
Show ALL Wires = OFF
```

---

이 설정이 가장 읽기 쉬운 Workflow 상태를 제공합니다.
This provides the cleanest workflow readability.

---

## Show ALL Wires

모든 Fake-Wire를 강제로 표시합니다.
Forces all fake wires to become visible.

---

추천 사용:
Recommended Usage:

* Wireless Debug
* Provider Trace
* Routing Inspection
* Workflow Repair

---

# ✨ TJ_NODE Identity

TJ_NODE의 모든 노드는 통합된 Visual Identity를 공유합니다.
All TJ_NODE nodes share a unified visual identity.

---

기본 테마:
Default Theme:

```javascript id="3t6qt3"
node.bgcolor = "#000000";
node.color = "#7612DA";
node.title_text_color = "#FFFFFF";
```

---

Category 구조:
Category Structure:

```python id="n0jxll"
CATEGORY = " ✨ TJ_Node/Wireless"
CATEGORY = " ✨ TJ_Node/Loaders"   # NEW: Model Set Loader, Multi Model Selecter
CATEGORY = " ✨ TJ_Node/Batch"
CATEGORY = " ✨ TJ_Node/Preview"
CATEGORY = " ✨ TJ_Node/Utility"
CATEGORY = " ✨ TJ_Node/Save"
CATEGORY = " ✨ TJ_Node/Eclipse"
CATEGORY = " ✨ TJ_Node/LLM"
CATEGORY = " ✨ TJ_Node/Generator"
CATEGORY = " ✨ TJ_Node/Video"
CATEGORY = " ✨ TJ_Node/Lora Analyzer"   # NEW: Krea2 LoRA Analyzer
```

---

이 구조는 Workflow 안에서 TJ_NODE 영역을 즉시 식별할 수 있게 합니다.
This structure allows TJ_NODE workflows to be instantly recognizable.

---

# 📦 Required Models & Setup

각 노드 그룹별로 필요한 모델과 설치 방법을 안내합니다.
Required models and setup instructions for each node group.

---

## 🤖 LLM 노드 — 백엔드별 필요 사항

TJ_NODE LLM 노드는 **3가지 백엔드**를 지원합니다.

### 백엔드 1: GGUF / llama.cpp (Prompt Enhancer, Image to Prompt, Prompt Studio)

**필수 설치:**
```
pip install llama-cpp-python
```

GPU 가속 (권장):
```
CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python --force-reinstall --no-cache-dir
```

**필요 모델 파일** → `ComfyUI/models/text_encoders/` 폴더에 배치:

| 용도 | 기본 파일명 | 설명 |
|---|---|---|
| LLM 본체 (텍스트) | `qwen3.5-4B-Uncensored-HauhauCS-Aggressive-Q8_0.gguf` | Prompt Enhancer / Prompt Studio |
| Vision 프로젝터 | `mmproj-qwen3.5-4B-Uncensored-HauhauCS-Aggressive-BF16.gguf` | Image to Prompt (이미지 입력 시 필요) |

> 다른 GGUF 모델도 사용 가능합니다. `models/text_encoders/` 에 `.gguf` 파일을 넣으면 드롭다운에 자동으로 표시됩니다.

---

### 📋 추천 GGUF 모델 목록 (HuggingFace)

**⭐ Vision 지원 모델 (Image to Prompt 용)**

Vision 모델은 **본체 GGUF** + **mmproj GGUF** 두 파일 모두 필요합니다. 같은 레포에 함께 있습니다.

| 모델 | VRAM | 품질 | HuggingFace |
|---|---|---|---|
| **Qwen2.5-VL 7B** (권장) | 8GB+ | ★★★★★ | [bartowski/Qwen2.5-VL-7B-Instruct-GGUF](https://huggingface.co/bartowski/Qwen2.5-VL-7B-Instruct-GGUF) |
| **Qwen2.5-VL 3B** (경량) | 4GB+ | ★★★★☆ | [bartowski/Qwen2.5-VL-3B-Instruct-GGUF](https://huggingface.co/bartowski/Qwen2.5-VL-3B-Instruct-GGUF) |
| **MiniCPM-V 2.6** | 6GB+ | ★★★★☆ | [openbmb/MiniCPM-V-2_6-gguf](https://huggingface.co/openbmb/MiniCPM-V-2_6-gguf) |
| **LLaVA 1.6 Mistral 7B** | 8GB+ | ★★★☆☆ | [cjpais/llava-1.6-mistral-7b-gguf](https://huggingface.co/cjpais/llava-1.6-mistral-7b-gguf) |
| **LLaVA 1.5 7B** | 6GB+ | ★★★☆☆ | [mys/ggml_llava-v1.5-7b](https://huggingface.co/mys/ggml_llava-v1.5-7b) |

> **Qwen2.5-VL 7B Q4_K_M** 기준: 본체 `~5GB` + mmproj `~1GB`. 총 약 **6GB** VRAM.
> bartowski의 양자화 버전이 속도와 품질 균형이 가장 좋습니다.

**다운로드 및 배치 예시 (Qwen2.5-VL 7B Q4_K_M):**
```
models/text_encoders/
├── qwen2_5_vl_7b_instruct_q4_k_m.gguf        ← 본체 (gguf_model 선택)
└── mmproj-qwen2_5_vl_7b_instruct-f16.gguf    ← Vision 프로젝터 (mmproj_file 선택)
```

---

**✏️ 텍스트 전용 모델 (Prompt Enhancer / Prompt Studio 용, Vision 불필요)**

| 모델 | VRAM | 특징 | HuggingFace |
|---|---|---|---|
| **Qwen3 8B** (권장) | 6GB+ | Thinking 모드 지원, 한국어 강력 | [Qwen/Qwen3-8B-GGUF](https://huggingface.co/Qwen/Qwen3-8B-GGUF) |
| **Qwen3 4B** (경량) | 4GB+ | 빠름, 가성비 최상 | [Qwen/Qwen3-4B-GGUF](https://huggingface.co/Qwen/Qwen3-4B-GGUF) |
| **Qwen3 8B** (bartowski) | 6GB+ | 다양한 양자화 선택 가능 | [bartowski/Qwen3-8B-GGUF](https://huggingface.co/bartowski/Qwen3-8B-GGUF) |
| **Llama 3.2 3B** | 3GB+ | 영어 특화, 초경량 | [bartowski/Llama-3.2-3B-Instruct-GGUF](https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF) |

> **권장 양자화 등급**: VRAM 여유가 있으면 `Q6_K` 또는 `Q8_0`, 부족하면 `Q4_K_M`

---

**양자화 등급 가이드:**

| 등급 | 파일 크기 | 품질 | 권장 상황 |
|---|---|---|---|
| `Q8_0` | 가장 큼 | 원본에 근접 | VRAM 충분 |
| `Q6_K` | 크다 | 매우 좋음 | **균형 권장** |
| `Q4_K_M` | 중간 | 좋음 | VRAM 8GB 이하 |
| `Q3_K_M` | 작음 | 보통 | VRAM 6GB 이하 |

---

### 백엔드 2: ComfyUI TextGenerate (Prompt Enhancer, Image to Prompt, Prompt Studio)

**필수 설치:** ComfyUI Manager에서 `ComfyUI-TextGen` 또는 `TextGenerate` 노드 설치

**필요 모델 파일** → `ComfyUI/models/text_encoders/` 폴더에 배치:

| 용도 | 기본 파일명 | 설명 |
|---|---|---|
| Text Encoder (LLM) | `gemma4_e4b_it_fp8_scaled.safetensors` | TextGenerate 백엔드용 |

> `clip_loader_type` 위젯에서 모델 아키텍처에 맞는 type을 선택하세요. `Auto` 선택 시 파일명 기반으로 자동 탐색합니다.

---

### 백엔드 3: Ollama (TJ Ollama LLM Loader)

**필수 설치:** Ollama 별도 설치 필요
- https://ollama.com 에서 설치

**서버 실행:**
```bash
ollama serve
```

**모델 다운로드 예시:**
```bash
ollama pull qwen3:8b
ollama pull llama3.2:3b
ollama pull gemma3:4b
```

> 기본 서버 주소: `http://127.0.0.1:11434`
> 로컬 서버만 허용됩니다. 외부 서버 URL은 보안상 차단됩니다.

---

## 🖼 Scene Maker (TJ)

**모델**: v2.22.0부터 `LLM (TJ)`와 같은 4개 백엔드(GGUF / llama.cpp, ComfyUI TextGenerate, Open Router, Connect Custom)에서 고릅니다.
`ComfyUI TextGenerate`는 `ComfyUI/models/text_encoders/` 의 텍스트 인코더(예: gemma4)나 `clip` 입력을 씁니다.

---

## ⚡ Z-Image Turbo (TJ)

**필요 모델** — 아래 경로에 맞게 배치:

| 폴더 | 파일명 | 용도 |
|---|---|---|
| `models/diffusion_models/ZIT/` | `z_Image_turbo_bf16.safetensors` | Diffusion 모델 본체 |
| `models/text_encoders/Qwen3/` | `qwen_3_4b.safetensors` | Text Encoder (CLIP) |
| `models/vae/` | `z-image-Vae.safetensors` | VAE |
| `models/loras/Lora/lina/` | `LINA_ZIT.safetensors` | LoRA (선택사항) |

> 파일을 위 경로 구조대로 배치하면 드롭다운에서 자동으로 기본값으로 선택됩니다.

---

## 🔷 Flux2 Klein 4B/9B (TJ)

**필요 모델** — 아래 경로에 맞게 배치:

| 폴더 | 파일명 예시 | 용도 |
|---|---|---|
| `models/diffusion_models/` | `klein9bKVCacheFP8_v10.safetensors` | Klein 9B (KV Cache FP8) — 권장 |
| `models/diffusion_models/` | `flux2Klein9bFp8_fp8.safetensors` | Klein 9B FP8 |
| `models/diffusion_models/` | `flux2Klein4bFp8_fp8.safetensors` | Klein 4B FP8 |
| `models/diffusion_models/Klein9B/` | `flux-2-klein-9b.safetensors` | Klein 9B (서브폴더 형식) |
| `models/text_encoders/` | `qwen_3_8b_fp8mixed.safetensors` | Text Encoder — 권장 |
| `models/text_encoders/Qwen3/` | `qwen_3_8b_fp8mixed.safetensors` | Text Encoder (서브폴더 형식) |
| `models/vae/` | `flux2-vae.safetensors` | VAE |
| `models/vae/flux2/` | `flux2-vae.safetensors` | VAE (서브폴더 형식) |

> 노드가 파일명 키워드를 기반으로 자동 매핑합니다. 정확한 이름이 아니어도 `klein`, `flux2`, `qwen` 등 키워드가 포함되어 있으면 자동 인식됩니다.

---

## 📂 전체 모델 폴더 구조 요약

```
ComfyUI/models/
├── diffusion_models/
│   ├── ZIT/
│   │   └── z_Image_turbo_bf16.safetensors        ← Z-Image Turbo
│   ├── Klein9B/
│   │   └── flux-2-klein-9b.safetensors           ← Flux2 Klein 9B
│   └── klein9bKVCacheFP8_v10.safetensors         ← Flux2 Klein 9B (루트)
├── text_encoders/
│   ├── Qwen3/
│   │   ├── qwen_3_4b.safetensors                 ← Z-Image Turbo CLIP
│   │   └── qwen_3_8b_fp8mixed.safetensors        ← Flux2 Klein CLIP
│   ├── gemma4_e4b_it_fp8_scaled.safetensors      ← TextGenerate LLM
│   ├── t5xxl_fp16.safetensors                    ← Scene Maker CLIP
│   └── *.gguf                                    ← GGUF LLM 모델들
├── clip/
│   └── t5xxl_fp16.safetensors                    ← Scene Maker fallback
├── vae/
│   ├── z-image-Vae.safetensors                   ← Z-Image Turbo VAE
│   └── flux2-vae.safetensors                     ← Flux2 Klein VAE
└── loras/
    └── Lora/lina/
        └── LINA_ZIT.safetensors                  ← Z-Image Turbo LoRA
```

---

## 🔌 외부 노드 의존성

일부 TJ_NODE 기능은 아래 외부 노드가 있어야 동작합니다.

| 기능 | 필요 노드 | 설치 |
|---|---|---|
| ComfyUI TextGenerate 백엔드 | `TextGenerate` 노드 | ComfyUI Manager 검색: `TextGenerate` |
| GGUF 모델 로딩 (UNETLoader) | `UNETLoader` | ComfyUI 기본 내장 |
| GGUF CLIP 로딩 | `CLIPLoaderGGUF` | ComfyUI-GGUF 설치 필요 |
| GGUF Unet 로딩 | `UnetLoaderGGUF` | ComfyUI-GGUF 설치 필요 |

> ComfyUI-GGUF: https://github.com/city96/ComfyUI-GGUF

---

# ✨ Installation

## Install via ComfyUI Manager

```text id="ivn89r"
ComfyUI Manager
 → Install Custom Nodes
 → Search: TJ_NODE
```

---

## Manual Installation

```bash id="6i8v3g"
cd ComfyUI/custom_nodes
git clone https://github.com/designloves2/ComfyUI-TJ_NODE.git
```

---

설치 후 ComfyUI를 재시작하세요.
Restart ComfyUI after installation.

---

# ✨ Documentation

TJ_NODE v1.0은 전체 공식 매뉴얼을 포함합니다.
TJ_NODE v1.0 includes a complete official manual.

---

포함 내용:
Documentation Includes:

* Wireless Architecture
* Batch Workflow System
* Preview Lifecycle
* Save Pipeline
* Workflow Strategy
* Internal Systems
* Reload-safe Architecture
* Debug Guide
* Best Practices
* Anti-Patterns

---

추천 문서:
Recommended Documentation:

```text id="e5vnh5"
TJ_NODE v1.0 MANUAL
```

---

# ✨ Workflow Philosophy

TJ_NODE는 단순 Utility Node Pack이 아닙니다.
TJ_NODE is not just another utility node pack.

TJ_NODE는 Workflow Operating Architecture입니다.
TJ_NODE is a Workflow Operating Architecture.

---

TJ_NODE의 핵심은 와이어 제거 자체가 아닙니다.
TJ_NODE is NOT simply about hiding wires.

핵심은 대규모 Workflow를 실제 운영 가능한 상태로 유지하는 것입니다.
The real goal is keeping large-scale workflows maintainable and production-ready.

---

TJ Workflow의 핵심 개념:
Core Concept of TJ Workflow:

```text id="a4ujk7"
Large Scale Workflow Architecture
```

---

# ✨ Credits

Created by TJ

일부 TJ_NODE 시스템은 아래 프로젝트에서 받은 영감을 바탕으로 재구현·확장되었습니다.
Some TJ_NODE systems were rebuilt and extended based on concepts inspired by:

* **TooBusy Nodes** — 너무바쁜베짱이
  [github.com/designloves2/toobusy](https://github.com/designloves2/toobusy) ·
  [YouTube](https://www.youtube.com/@%EB%84%88%EB%AC%B4%EB%B0%94%EC%81%9C%EB%B2%A0%EC%A7%B1%EC%9D%B4)
* **comfyui-deno-custom-nodes**
  [github.com/Deno2026/comfyui-deno-custom-nodes](https://github.com/Deno2026/comfyui-deno-custom-nodes) ·
  [YouTube](https://www.youtube.com/@Denoise-AI)
* **RebelsPromptEnhancer**
  [github.com/designloves2/RebelsPromptEnhancer](https://github.com/designloves2/RebelsPromptEnhancer) ·
  [YouTube](https://www.youtube.com/@realrebelai)
* **comfyUI-Realtime-Lora** — shootthesound
  [github.com/shootthesound/comfyUI-Realtime-Lora](https://github.com/shootthesound/comfyUI-Realtime-Lora) —
  LoRA Analyzer 제품군(Krea2/Klein/Z-Image)의 **블록 단위 분석·필터링 아이디어**에 영감을 준
  프로젝트입니다. 코드는 복사하지 않았으며, 각 아키텍처 전용으로 직접 분석·구현했습니다. 감사합니다 🙏
  Inspired the **idea** of block-wise LoRA analysis/filtering. No code was copied — built from
  scratch for each supported architecture. Thank you.

피드백과 버그 제보는 언제든 환영합니다.
Feedback and bug reports are always welcome.
