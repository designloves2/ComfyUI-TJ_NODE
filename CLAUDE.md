# CLAUDE.md — ComfyUI-TJ_NODE 인수인계 가이드

어떤 모델이든 이 파일을 먼저 읽고 작업을 이어받을 수 있게 정리한 문서입니다.
`[Claude Code 전용]` 표시는 Claude Code 기능에 의존하는 규칙이고, 바로 아래에 일반 텍스트 규칙을 함께 적었습니다.
확실하지 않은 것은 "확인 필요"로 표시했습니다.

## 1. 이 저장소는?

ComfyUI 커스텀 노드 팩 (현재 v2.45.0, MIT). 무선(Wireless Set/Get) 워크플로우, 이미지 저장/미리보기,
LLM 프롬프트 노드, LoRA 분석, Reference Asset Library, MiniMax H3 연동 등 약 100개 노드.
GitHub: `designloves2/ComfyUI-TJ_NODE`. Comfy Registry와 ComfyUI-Manager 둘 다에 등록됨.

4개 저장소 관계:
- **ComfyUI-TJ_NODE (이 저장소)** — 메인 코어. 노드 + 웹 UI(JS).
- ComfyUI-TJ_NODE_STUDIO_ONE — 원노드 방식, 이 코어 기반. 갤러리 선택창(`shared/reflib_gallery_import.js`)을 이 저장소가 불러다 씀.
- AI-ONE-STUDIO — 원스튜디오 기반 웹앱.
- AI-One-Studio-Canvers — 원스튜디오 기반 웹앱(지능형 캔버스형).
(앞의 둘은 `custom_nodes/` 옆 폴더. AI-ONE-STUDIO는 `C:\AI\AI_One_Studio`(브랜치 `master`), Canvers는 `C:\AI\AI-One-Studio-Canvers`(브랜치 `main`). 이 PC 기준, 내부 구조는 각 저장소의 문서 참고.)

## 2. 먼저 읽을 문서 (순서대로)

1. 이 파일
2. `CHANGELOG.md` — 맨 위 몇 항목이 최근 작업 (이 저장소에는 `HANDOFF*.md`가 없음)
3. `README.md` — 맨 위 "Latest Additions"에 최근 기능 요약, 아래에 노드별 설명 (2800줄, 필요한 부분만)
4. `REFERENCE_LIBRARY.md` — Reference Asset Library 설계/사용
5. `SPEC_H3_LATENT_CONTINUATION_SEAM.md` — `TJ_H3_LatentContinuation` 이음매 색 깨짐 측정 자료와 수정 제안
6. `LLAMA_GPU_SETUP.md` — llama-cpp-python GPU 빌드 / `THIRD_PARTY_LICENSES.md` — 외부 코드 출처
7. `workflow/readme.md` 와 예제 워크플로우 JSON

## 3. 디렉터리 구조

- `__init__.py` — 모든 노드 등록 (새 노드는 여기에 import + 매핑 추가)
- `core/` — API 라우트(`tj_api`), `/extensions/*.js` 캐시 헤더(`extensions_cache`), 로컬 접속 검사(`local_guard`), 로컬 LLM 유휴 모드(`local_llm_idle`), 썸네일, 공용 유틸
- `nodes/<분류>/` — 서버(Python) 노드. 분류: `wireless` `etc` `image` `llm` `lora` `reflib` `sampling` `utility` `video` `generator`
  - `llm/custom_llm.py` — LLM (TJ), `LLMSession`; `scene_maker.py`, `scene_maker_pipe.py` — Scene Maker와 Result pipe
  - `reflib/` — 에셋 라이브러리 (`library.py` SQLite+폴더, `resolve.py` `@토큰`, `nodes.py`, `routes.py`)
  - `utility/promptdb.py` — PromptDBSave/Loader (xlsx)
- `web/` — 프런트엔드 JS. 노드마다 `*_tj.js`. `web/tj_llm_model_ui.js`는 LLM 계열 공용 UI,
  `web/js/tj_node_floating_launcher_registry.js`는 플로팅 TJ 메뉴 등록부
- `workflow/` — 예제 워크플로우 (한국어 / `_EN` 영어판)
- `assetDB/`(에셋 라이브러리 데이터), `promptDB/`, `customLLM/`, `logs/`, `node.zip` — 로컬 데이터, git 제외
- `.github/workflows/publish.yml` — `pyproject.toml`이 main에 푸시되면 Comfy Registry에 자동 게시
- `.claude/skills/ltx25prompt` — LTX-2.5 프롬프트 작성 스킬 `[Claude Code 전용]`

## 4. 실행 · 설치 · 테스트

- 설치: ComfyUI의 `custom_nodes/`에 두고 `install_requirements.bat` (Windows) 또는 `install_requirements.sh`.
  의존성은 `requirements.txt` (`llama-cpp-python`, `openpyxl`, `imageio`, `imageio-ffmpeg`).
- 실행: ComfyUI 자체를 재시작해야 Python 변경이 적용됨. **JS만 바꿨으면 브라우저 새로고침이면 충분.**
- 이 환경의 ComfyUI: `C:\AI\ComfyUI-Easy-Install\` (임베디드 파이썬 `python_embeded\python.exe`, 포트 8188).
  **ComfyUI는 AI One Studio Manager 앱이 관리.** bat 실행·프로세스 종료 금지. 로컬 Windows 환경 한정이며 다른 PC에서는 확인 필요.
  - 살아 있는 서버: `GET /queue`가 비었는지 확인 → `POST /api/manager/reboot` (`Content-Type: application/json`, 본문 `{}`). 8188이 돌아오는지 확인(약 5분까지).
  - 죽은 서버: computer-use로 Manager의 ComfyUI 카드 `Restart` (`C:\AI\AI-One-Server\src-tauri\target\release\ai-one-studio-manager.exe`, 세션당 접근 승인 1회. 트레이에 숨었으면 exe를 다시 실행하면 같은 창이 복원됨).
- 자동 테스트: **없음** (pytest 등 설정 없음). 검증은 ComfyUI에서 노드를 실제로 돌려 확인.
  시스템 `python`에는 PIL/numpy가 없으니 스크립트는 임베디드 파이썬으로 실행.
- 빌드 단계 없음 (JS 번들러 없음).

## 5. 코딩 규칙 (이미 지켜지는 것)

- 노드 클래스 `TJ_이름`, 표시 이름 `이름 (TJ)`, 카테고리 `✨ TJ_Node/...`. JS 파일은 `*_tj.js`.
- **파일·저장된 키·프로그램 실행을 다루는 라우트에는 `core/local_guard.py`의 `refusal(request)`를 쓸 것**(새로 만들지 말 것). 검사: 이 PC에서 온 연결 + Host가 IP/점 없는 이름/허용 목록 + Origin 일치. 프로그램을 여는 라우트는 `this_pc_only=True`.
- **모든 새 노드에 Wireless Set/Get 포함**: `get_name`, `auto_set`, `setnode_name` 입력. Auto Set은 `web/set_getnode_tj.js`에 등록해야 동작.
- 기존 노드에 입력을 추가할 때는 **맨 끝에, 기본값과 함께** 추가 (저장된 워크플로우의 위젯 값이 밀리지 않게).
  링크 전용 입력은 `("*", {})`로 선언.
- DOM 위젯 크기: `computeLayoutSize`에 고정 최소값을 쓰고 `node.size`를 `computeSize`에 넣지 말 것 (무한 증가).
  화면 밖 DOM 위젯은 높이 0이므로 ResizeObserver에서 숨겨진 요소를 무시.
- 한국어/영어: README·CHANGELOG·노드 설명은 한/영 병기. **노드 화면의 글자와 Asset Browser UI 문구는 영어만** (2026-12-05 사용자 지시).
  LLM이 쓰는 서술 프롬프트는 항상 영어. 예제 워크플로우는 한국어판 + `_EN` 영어판 짝으로 유지.
- 버전: **가운데 숫자만 올림 (2.28.0 → 2.29.0)**. 마지막 자리는 올리지 않음. 올릴 곳 3군데:
  `pyproject.toml`의 `version`, `README.md` 2번째 줄 `# ✨ TJ_NODE vX.Y.0`, `CHANGELOG.md`.
- CHANGELOG: `## [Unreleased]` 아래에 쓰다가 릴리즈 때 `## [X.Y.0] - YYYY-MM-DD` 로 옮김. `### [Added]` `### [Fixed]` 같은 소제목.
- 커밋 메시지: 짧은 영어 명령형 제목 (`Add ...`, `Fix ...`, `Bump version to X.Y.0`, `Remove ...`). 한 커밋에 하나의 변경.
- 릴리즈: 태그 `vX.Y.0` 푸시 + `gh release create` (노트는 영어).
- 새 노드를 만들면 `web/js/tj_node_floating_launcher_registry.js`에도 등록 (누락 점검).

## 6. 하지 말 것

- **사용자가 요청하기 전에 커밋 / 푸시 / 버전업 / 릴리즈 하지 않기.** "보류"라고 하면 전부 멈춤. `--force` 금지.
- ComfyUI 재시작은 렌더 중일 수 있으니 먼저 확인하고 사용자에게 물을 것.
- 사용자의 `assetDB/` 라이브러리 데이터를 지우거나 바꾸지 않기. 테스트로 만든 에셋만 삭제.
- API 키(OpenRouter 등)를 출력/커밋하지 않기. LLM 키는 `customLLM/.env`(git 제외)에 저장하며, STUDIO_ONE `.env`는 필요할 때만 읽음.
- `graphify-out/`은 Graphify 플러그인 출력이라 건드리지 않음 (이 PC의 `.git/info/exclude`로 제외됨).
- Grid Relay 노드는 폐기됨 — 다시 등록하지 말 것.
- `TJ_DevReloadOptions`는 플로팅 메뉴에 일부러 뺐음.
- 호환성: 기존 노드 이름, 입력 순서, 출력 순서를 바꾸지 말 것 (저장된 워크플로우가 깨짐).
  `__init__.py`에는 파일이 실제로 있는 노드만 등록 (파일 없는 등록은 신규 설치를 깨뜨림).
- 라이선스: 이 저장소는 MIT. 외부 코드를 가져오면 `THIRD_PARTY_LICENSES.md`에 출처와 라이선스를 추가.
- 상위 폴더의 `ComfyUI/AGENTS.md`는 ComfyUI 코어용 규칙이고 이 저장소에는 해당 없음 (확인 필요: 의도적으로 따를 부분이 있는지).

## 7. 다른 저장소와의 연동

- **STUDIO_ONE**: Asset Browser의 `From Gallery`가 `/extensions/ComfyUI-TJ_NODE_STUDIO_ONE/shared/reflib_gallery_import.js`를 불러옴.
  없으면 버튼 비활성 + 툴팁. 에셋 한도·`+ Add` 메뉴·`@Name` 규칙을 바꾸면 STUDIO_ONE 쪽에도 알려야 함.
- PromptDBSave `json_input`은 STUDIO_ONE 이미지 노드의 `settings` JSON을 받음 (키 `model`/`sampler` → `model_name`/`sampler_name`).
- 이 저장소의 노드 이름/입력을 바꾸면 STUDIO_ONE의 그래프 빌더와 웹앱 2종(AI-ONE-STUDIO, Canvers)이 쓰는 지점 확인 필요.
- Registry 인수인계 이력은 STUDIO_ONE의 `HANDOFF_REGISTRY.md` 참고.
- **Basalt 규칙 (STUDIO_ONE v1.102.0~, 2026-12-30)**: Basalt = 이 PC의 로컬 LLM 서버(`127.0.0.1:8080`, 모델 약 15GB, ComfyUI와 GPU 공유). STUDIO_ONE 팩(`basalt_gate.py`, `llm_gpu_gate.py`)이 생성·로컬 LLM 직전에 Basalt를 내리고 마지막 작업 1분 뒤 다시 올림. `X-TJ-Node: 1` 헤더나 `?tj_node=1`이 붙은 요청만 대상. 표시가 없는 일반 워크플로우는 이 코어의 `Local LLM idle mode`(`core/local_llm_idle.py`, 8번 참고)가 맡음. 스튜디오가 먼저 일시정지한 Basalt는 코어가 건드리지 않음. **함께 쓰려면 STUDIO_ONE v1.102.7 이상 권장**(그보다 낮으면 스튜디오가 `/pause`를 써서 다른 앱이 막힘), **최소 v1.102.5**(그보다 낮으면 코어가 Basalt를 내려 둔 동안 강화/번역이 503, 스튜디오 세션 안내). **STUDIO_ONE v1.102.4부터 `core/local_llm_idle.py`의 `idle_mode`, `idle_mode.held`(각 항목의 `"base"`), `idle_mode.idle`, `idle_mode.restore()`를 직접 씀**(스튜디오 `basalt_gate.py`의 `core_mode`/`join_core`/`core_gives_back`; 모듈은 이름이 `core.local_llm_idle`로 끝나는 것을 찾음) → 이름·뜻·파일 위치를 바꾸기 전에 STUDIO_ONE 세션에 알릴 것. 용도: 코어가 내려 둔 서버를 강화/번역이 부르면 `restore()`로 바로 올리고, 스튜디오 LLM이 도는 동안은 `idle`이 False라 코어가 다시 올리지 않음. 명세: STUDIO_ONE `docs/specs/SPEC_RELAY_V1_102_0.md`.

## 8. 현재 진행 상황 (2027-01-01 기준)

- 릴리즈된 최신: v2.45.0 (2027-01-01: 추론 단계 `reasoning_effort`, Basalt를 `/pause` 대신 `/v1/unload`로 내림, Scene Maker가 모델을 한 번만 올림, STUDIO_ONE은 v1.102.7 이상 권장, 아래 참고) / 직전 v2.44.0 (2027-01-01: 보안 수정 — Shortcut Launcher DNS rebinding, OpenRouter 키 유출, 공용 접속 검사 `core/local_guard.py`, 아래 참고) / 직전 v2.43.0 (2027-01-01: Local LLM idle mode + 하단 상태 줄, STUDIO_ONE은 v1.102.5 이상 필요, 아래 참고) / 직전 v2.42.0 (2026-12-23: LLM (TJ) GGUF 생각 끄기 기본값 + 샘플링 입력, 아래 참고) / 직전 v2.41.0 (2026-12-17: 새 노드 Image Folder Loader (TJ) — 폴더 이미지 이름순 순차 실행, 아래 참고) / 직전 v2.40.0 (2026-12-17: Film Grain (TJ)) / 직전 v2.39.0 (2026-12-16: 새 노드 Motion Smooth (TJ) — 프레임 수 유지 + 움직이는 곳에만 모션 블러. 아래 참고) / 직전 v2.38.0 (2026-12-15: LLM (TJ) 이미지 다중 슬롯, `max_image_px` 전 백엔드, finish 사유 표시, Multi Image Loader `Pad`+색 팔레트. ComfyUI는 AI One Studio Manager가 실행) / 직전 v2.37.0 (2026-12-14: Open Router 오류에 업체/사유 표시, GGUF 로더 경고 도배 수정) / 직전 v2.36.0 (2026-12-05: Camera Control `show_values`, 방향 CW/CCW 0~180) / 직전 v2.35.0 (2026-12-05: Camera Control 앵글/높이 분리, 노드 글자 영어) / 직전 v2.34.0 (2026-12-05: Camera Control 좌우 반전 수정, 드롭다운 이름 맞춤) / 직전 v2.33.0 (2026-12-05: Camera Control 방향 문구에 left/right 명시) / 직전 v2.32.0 (2026-12-05: 새 노드 Camera Control (TJ), LLM (TJ) `camera_info` 입력) / 직전 v2.31.0 (2026-12-03: GGUF `n_ctx` 자동 증가, 에셋 카테고리 관리 API, 플로팅 메뉴 3개 추가, README 정리. STUDIO_ONE 세션 확인: 카테고리 API 정상, `n_ctx` 자동 증가는 스튜디오 경로(`TJ_PromptEnhancer`/`TJ_ImageToPrompt`)에 미적용 — 뮤직(8192 고정)만 오류 가능. 이후 스튜디오 쪽 작업은 사용자가 그 세션에 직접 지시) / 직전 v2.30.0 (2026-12-01: LLM (TJ) model_format `H3 Image T2I`/`H3 Image R2I` = STUDIO_ONE `h3_image_formats.json`의 공식 MiniMax H3 Image 프롬프트 전체(사용자가 붙여준 판은 잘려 있어 `<Subject N>` 규칙이 빠졌던 게 원인). `complete_system` 항목은 언어/출력 지시를 덧붙이지 않고 원문 전송, `json_field`=expanded_caption만 반환(STUDIO_ONE `_extract_expanded_caption`과 같은 동작). 시스템 프롬프트에 'Reference Media'가 있으면 이미지 앞에 `<Picture N>` 라벨+비율, 마지막에 User Editing Instruction(JSON)+adaptive. 검증: Open Router nemotron-3.5-super-vl, 이미지 3/4장 모두 `<Picture N> is <Subject N>` 형식 확인. 기준은 항상 스튜디오 원 결과. 주의: ComfyUI 입력 폴더는 `C:\AI\input`(--input-directory)) / 직전 v2.29.0 (2026-11-25: Wan SCAIL 샘플러 표시/32배수/경고, 새 노드 Create SCAIL-2 Colored Mask (TJ)·Mask Color Fill (TJ), LLM API 키 `customLLM/.env` 저장, soundfile 가드, 모델 없음 오류 문구, `Node_Update.bat`) / 직전 v2.28.0 (Interrupt, 이미지 입력 n_ubatch 제한, chat_handler 기본값 Qwen2.5-VL, Gemma 채널 토큰 제거) / 직전 v2.27.0 — LLM (TJ)의 `model_format` / `aesthetic` / `vision_task` 입력, 실시간 진행 이벤트 `tj_llm_progress` + 콘솔 `[TJ_LLM]` 줄,
  `</think>` 닫는 태그만 있는 응답 처리. 상세는 `CHANGELOG.md`. 명세: `C:/AI/AI-One-Studio-Canvers/docs/NODE_SPEC_LLM_LIVE_LOG.md`.
- 확인됨: GGUF 텍스트 / 이미지 입력 실행, 이벤트, 콘솔 줄, 예전 워크플로우 값 보존.
- 한계: Open Router / Custom / TextGenerate는 시작·끝 이벤트만(스트리밍 없음). 입력 토큰은 근사값이며 Qwen-VL 이미지 입력은 실제보다 작게 나옴.
- 커밋됨, 재시작 후 미검증: `core/extensions_cache.py` — `/extensions/*.js`를 `no-store` 대신 `no-cache`로 보내는 미들웨어(Cloudflared 세션 요청, 사용자가 1번만 승인).
  확인: `curl -sI http://127.0.0.1:8188/extensions/ComfyUI-TJ_NODE/custom_llm_tj.js` → `Cache-Control: no-cache`, ETag, `If-None-Match`로 304. `max-age`/`stale-while-revalidate` 방식(2번)은 일부러 하지 않음(수정이 늦게 보임).
- 진행 중(다른 세션): 스튜디오(TJ_STUDIO_ONE-10월)가 `/tj_studio_one/llm/*` 라우트로 이벤트와 `usage`를 전달 → 웹 → Canvers 순서. 이 저장소 몫은 끝남.
- 커밋됨(2026-11-18): nodes/llm/custom_llm.py — (1) GGUF 스트리밍 반복문이 Interrupt를 확인(1.6초 만에 멈춤 확인), (2) 이미지 입력 시 n_batch/n_ubatch를 min(n_ctx, 2048)로 제한(n_ctx에 비례해 연산 버퍼가 커져 VRAM이 넘치던 문제, v2.25.0 수정의 부작용). 2048 토큰을 넘는 이미지 한 장은 GGML_ASSERT 크래시 가능.
- 해결(재시작 후 검증: Gemma 이미지 시드 1~5 중 4회 정상, 시드 2는 `<|channel>thought`만 반복해 빈 출력 오류): chat_handler 기본값을 Qwen2.5-VL로 변경(Gemma 이미지가 5회 중 4회 정상, 시드 2는 여전히 <|channel>thought 반복), Auto-detect가 gemma에도 Qwen2.5-VL 선택, strip_thinking이 Gemma 채널 토큰(<|channel>thought, 단독 <channel|>) 제거(함수 단위 테스트 통과).
- (이전 진단) Gemma4-12B + 이미지가 시드에 따라 숫자 나열 등 깨진 출력(0.4.3, 0.4.7 공식, 직접 빌드 모두 동일 → 휠 문제 아님). 텍스트 / Qwen 이미지는 정상. 다음에 chat_handler(Auto-detect는 Gemma에 LLaVA 1.5 fallback을 고름) 지정 / 다른 mmproj로 확인. 현재 설치: llama_cpp_python 0.4.3+cu130(원래 버전으로 복원). 휠 백업: C:/AI/*.whl, 임시 폴더 C:/AI/_llama_build(삭제 여부 사용자 확인 필요).
- LLM 실시간 줄 위치: ComfyUI 화면(STUDIO_ONE web/shared/llm_live.js)은 하단 중앙으로 변경함(브라우저 재현 확인). 웹 세션 빌드 실행파일은 왼쪽 아래 Generate 버튼과 겹쳐 웹 세션에 수정 요청함(결과 대기). Canvers는 떠 있는 줄이 없어 해당 없음.
- v2.29.0에 포함됨(2026-11-23): (1) Wan SCAIL Extend Sampler — 하단 계산 표시가 다른 노드가 넣은 프레임 값을 따라감(숫자 노드 즉시, 계산값은 실행 시작 때 `tj_wan_scail_plan` 이벤트로 갱신), 글자 자동 줄바꿈, 교체 모드 마스크 경고, width/height 32배수 보정(28 vs 29 텐서 오류 원인). 교체 모드가 같아 보인 원인은 워크플로우의 SCAIL2ColoredMask replacement_mode가 샘플러와 따로라서(마스크 배경 규칙 불일치). (2) LLM (TJ) API 키를 `customLLM/.env`(git 제외)에 저장, 실행 때 자동 읽기(Connect & test 한 번). 재시작 후 미검증. 릴리즈/태그/버전업은 사용자 확인 후.
- v2.29.0에 포함됨(2026-11-24~25): (0) `Node_Update.bat`(더블클릭 `git pull --ff-only origin main` + 변경 목록 + 패키지 설치 질문, 로컬 수정 충돌 시 Y/N로 `reset --hard`, 임시 복제본에서 검증; `.gitattributes`로 *.bat CRLF), LLM 4개 노드 '모델 없음' 오류 문구를 Open Router/Custom 안내로 변경(웹/스튜디오 세션 전달용 명세는 사용자가 직접 전달). (1) `nodes/reflib/nodes.py`의 `import soundfile`을 try로 감싸고 `requirements.txt`에 `soundfile` 추가 — 새 PC에서 팩 전체 로딩 실패하던 문제(STUDIO_ONE 세션 요청, soundfile 없이 팩 로드 85개 노드 확인, 새 PC 설치 시험은 못 함). (2) 새 노드 `Create SCAIL-2 Colored Mask (TJ)`(`nodes/video/scail2_colored_mask.py`: 코어 SCAIL2ColoredMask 실행 후 pose/reference 마스크의 인물 가장자리를 N픽셀 확장/축소, PyTorch 전용 `_dilate_disk`, 부호는 replacement_mode와 무관하게 -N=축소)와 `Mask Color Fill (TJ)`(`nodes/image/mask_color_fill.py`, 같은 오프셋 함수 공유). 재시작 후 노드 등록만 확인, 실제 실행은 미검증. README 미갱신. (3) 서드파티 `Blueforcer/ComfyUI-DLSS5-Enhancer`를 custom_nodes에 설치(런타임 v3.0, selftest 통과, 기존 Strix-3D v15 팩은 삭제). Enhance Video File은 파일 경로 입력이라 그래프의 영상/IMAGE를 못 받음 → 대안 `DLSS5 Enhance Images`, 필요하면 TJ 래퍼 노드 제작(사용자 답변 대기).
- 커밋됨(2026-12-03, v2.30.0 이후 Unreleased): (1) 에셋 라이브러리 카테고리 관리 — `library.py`의 `categories()`(DB 테이블 `categories`, 첫 실행 때 기존 7개로 채움), 라우트 `GET /tj_node/reflib/categories`, `POST .../categories/add|rename|delete|order`(코드 BAD_NAME/EXISTS/MISSING/FIXED/BAD_TARGET/BAD_ORDER), `etc` 고정. 삭제된 카테고리로 저장된 Register 노드는 etc로 대체, 번들 가져오기는 없는 카테고리를 새로 만듦(잘못된 이름은 etc). 임시 폴더에서 함수 단위 테스트 통과, 재시작 후 라우트 호출은 미검증. STUDIO_ONE 세션(`SPEC_REFLIB_CATEGORIES.md` Part A 요청)에 최종 라우트 전달 필요. (2) 플로팅 메뉴 등록부에 RTX Deblur / Moss / Vertex ONE STUDIO 추가(`TJ_DevReloadOptions`는 일부러 제외).
- 커밋됨(2026-12-03, `3a39fae`): LLM (TJ)/Scene Maker GGUF의 `n_ctx`를 최소값으로 바꾸고 자동 증가(`custom_llm.py`의 `_needed_n_ctx`, 컨텍스트 오류 시 2배로 1회 재시도). 재시작 후 검증: Qwen3.5-9B, H3 R2I, 832x1216 이미지 3장, n_ctx 4096 → 20480 자동, 정상 출력. 재시도 경로는 미검증. 같은 재시작에서 `GET /tj_node/reflib/categories` 응답 확인(위의 라우트 미검증 해소, add/rename/delete 라우트는 HTTP로는 미호출).
- v2.32.0에 포함됨(2026-12-04~05): 새 노드 `Camera Control (TJ)` — 명세 `TJ_CameraPanel_spec_v1.4.md`. `nodes/utility/camera_panel.py`(조립은 여기만, `POST /tj/camera/preview`), `data/camera_phrases.json`, `web/tj_camera_panel.js`. `LLM (TJ)`에 링크 전용 `camera_info` 입력(항상 사용자 프롬프트 뒤에 붙여 전송). 사용자 결정(명세와 다름): 9장 `Camera Merge` 시스템 프롬프트는 만들지 않음, `set_getnode_tj.js`는 Auto Set 목록 한 줄만 추가, 라이선스는 본인 코드라 문제 없음, zip 없이 직접 설치. 명세 6.4 예시 A/B/C 함수 테스트 통과. 재시작 후 검증 완료: 3D 드래그/휠/버튼, 허용 각도 비활성, 이미지 연결(reference)·뒷면, 저장/복원/복제, Auto Set 이름, 실행(통과 출력), LLM (TJ) camera_info(Qwen3.5-9B). 고친 것: FRONT 라벨 잘림, 높이 호, 긴 문구에서 버튼 잘림, 이미지 없이 실행한 캐시(None)가 새 image 연결로 넘어가던 오류(IS_CHANGED). 참고: `/api/manager/reboot`는 `Content-Type: application/json`이 필요. 2026-12-05: 사용자 지시로 패널을 STUDIO_ONE ANGLE 패널과 똑같이 교체(`createScene` 코드를 그대로 가져옴, H/V/Z 드롭다운·↺·프롬프트 상자 스타일 동일, 버튼 줄·다이얼·작은 카메라 시점 창 제거). **규칙: 같은 브랜드이므로 스튜디오에 있는 UI는 새로 디자인하지 말고 그대로 가져올 것.** 링/호/막대 드래그와 이미지 표시 확인. 미검증: 프롬프트 클릭 복사, ↺, 피사체 드롭다운, 노드 삭제 후 이벤트 해제. STUDIO_ONE용 명세 `SPEC_STUDIO_CAMERA_CONTROL.md`(모든 이미지 노드에 카메라 on/off) 작성해 해당 세션에 전달.
- 2026-12-05 추가: 보드에 이미지가 원본 비율로 맵핑됨. 이 프런트는 커스텀 `ui` 결과에 `node.onExecuted`를 부르지 않아 `api` `executed` 이벤트를 직접 받음(생성 노드 결과가 보드에 뜨는 것 확인). STUDIO_ONE 세션에 사용자 승인으로 명세 `SPEC_STUDIO_CAMERA_CONTROL.md` 작업 진행을 지시.
- v2.33.0에 포함됨(2026-12-05): 카메라 `view` 문구 45/90/135/225/270/315에 left/right를 앞에 명시(STUDIO_ONE 세션이 전달한 사용자 요청). `camera_phrases.json`은 호출마다 읽어 재시작 불필요, `camera_panel.py` 내장값도 동일하게 수정. 실제 이미지 생성에서 방향이 맞는지는 미검증.
- v2.34.0에 포함됨(2026-12-05): 사용자 확인 — v2.33.0 방향 문구의 left/right가 생성 결과에서 반대라 `view` 45~315의 left/right를 서로 바꿈(0°→315 방향이 이제 `left front ... screen-left`). 패널 드롭다운 `VIEW_NAMES`도 문구에 맞춤. 사용자가 "지금 맞는 것 같아"라고 확인.
- v2.35.0에 포함됨(2026-12-05): STUDIO_ONE `web/shared/camera_scene.js`(9c96db9) 장면을 그대로 반영 — 청록 호=앵글, 주황 세로 바=높이, 드롭다운 H/V/Y/Z, 높이 변경 시 고른 앵글 유지(`anglePick`), 문장 칸 84px 스크롤.
- v2.35.0에 포함됨(2026-12-05): 사용자 지시 "노드에 한국어 사용하지 말고 영어로만" — Camera Control 패널·툴팁·오류 문구를 영어로 바꿈(파이썬 문구는 재시작 후 적용).
- v2.36.0에 포함됨(2026-12-05): Camera Control `show_values`(기본 꺼짐) — view/angle/distance 문구 뒤에 `(azimuth N°)`, `(elevation N°)`(low -30, eye 0, high 45, overhead 90), `(distance N/10)`(패널 Z값). 높이는 수치 없음. 재시작 후 검증 완료(라우트, 토글, 저장/복원, 이전 워크플로우는 off, 실행 on/off). STUDIO_ONE 세션에 `values` 옵션 전달(사용자 지시).
- v2.36.0에 포함됨(2026-12-05): 사용자 지시로 방향 각도를 `(turned N° clockwise|counter-clockwise)`(위에서 본 피사체 회전, 0~180; 화면 오른쪽을 보면 CCW)로 변경. H 값 표시·Subject 목록은 CW/CCW. 저장 값(0~315)은 그대로. 앞 줄의 `(azimuth N°)`는 폐기. 재시작 후 검증 완료(8방향 문장·H 값·Subject), STUDIO_ONE 세션에 정정 전달.
- v2.37.0에 포함됨(2026-12-11): 다른 PC의 LLM (TJ) Open Router 503(같은 모델·키로 스튜디오 원은 정상, 원인 미확인). `custom_llm.py` `_request`가 `error.metadata`(provider_name, raw)를 오류에 표시(가짜 응답으로 함수 테스트만). 스튜디오와의 차이: `reasoning` 옵션, HTTP-Referer/X-Title 헤더, 보내는 이미지·max_tokens.
- v2.37.0에 포함됨(2026-12-14): GGUF 로더 3개(`krea2_clip_gguf`, `krea2_unet_gguf`, `ltx25_clip_gguf`)가 `sys.modules` 전체를 `getattr`/`hasattr` 하며 transformers 경고를 도배하던 것을 `__dict__` 조회로 수정(AI One Studio Manager 세션 전달). 가짜 지연 모듈 테스트 통과, 실제 ComfyUI 재시작 확인은 안 함. 데스크톱 앱 사본 `C:/AI/Comfy-Dasktop/ComfyUI/custom_nodes/comfyui-tj_node`(git, v2.36.0)는 푸시 후 `git pull --ff-only` 필요.
- v2.41.0에 포함됨(2026-12-17): 새 노드 `Image Folder Loader (TJ)`(`nodes/image/image_folder_loader.py`, `web/image_folder_loader_tj.js`, 클래스 `TJ_ImageFolderLoader`, 라우트 `POST /tj_node/image_folder/count`). 사용자 요청: 인덱스·Queue Loop 없이 폴더 이미지를 이름순(자연 정렬)으로 순차 실행, Start/Stop 버튼, `start_at`/`end_at`(0=끝까지), 이미지 수 표시. 숨김 위젯 `current`를 JS가 실행 끝마다 +1하고 다시 큐(Queue Loop와 같은 방식), 마지막에서 자동 정지, 오류/취소 때 정지. 출력 `image, mask, filename, current_index, total_count`. 처음 만든 인덱스 방식(로더+카운터)은 사용자 지시로 폐기·삭제. 검증: 함수 시험, 재시작 후 서버 등록, 서버 API로 start 2~end 4 순차 3회 성공. 브라우저 검증 완료(2026-12-17): 노드 아래 직접 그린 카운터 패널(`N images`, `range a - b`, 진행 막대, 상태 줄, Start/Stop), 사진 10장 폴더 → RMBG → Save Image(Advanced)로 Start 한 번에 10장 순차 저장(`1 / 10`…`done`), 자동 정지. 미검증: Stop 중간 누르기, 오류/취소 시 정지, 저장된 워크플로우 불러오기, 하위 폴더 없음(지원 안 함). 옵션 `include_subfolders`/`subfolder_depth`(1=바로 아래 폴더) 추가·검증(깊이 1/2/3 개수 6/7/7, 깊이 2 실행 7장 저장, 정렬은 상대 경로 자연 정렬). 시험 파일: `C:\AI\input\tj_ifl_sub`, `C:\AI\input\tj_ifl_ui`, `C:\AI\output\tj_ifl_test`(사용자 확인 후 삭제). README 갱신 완료.
- v2.40.0에 포함됨(2026-12-17): 새 노드 `Film Grain (TJ)`(`nodes/video/film_grain.py`, 클래스 `TJ_FilmGrain`): STUDIO_ONE 세션 요청(영상 후처리 E. Add Grain의 ComfyUI `GLSLShader`가 240프레임 2.0MP에서 10분 넘게 걸려 사용자가 정지). torch GPU 연산만, 프레임을 최대 16장씩 처리해 하나의 출력 텐서(`empty_like`)에 씀, `amount` 0이면 입력 그대로 반환, 알파는 유지. 입력 `images, amount(0.25), size(0.1), color(0), lum_bias(0), noise_mode(smooth/grainy)` + 선택 `seed(0), animated(True)` + Wireless Set/Get. 스튜디오 셰이더(`graph_builder_minimax.js` GRAIN_FRAGMENT_SHADER)와 같은 PCG 해시/quintic 보간, 파이썬 기준 구현과 최대 오차 3e-7, 청크 크기가 달라도 결과 동일, `animated`는 프레임 번호+seed를 해시 offset에 섞음(끄고 seed 0 = 기존 고정 패턴). 측정: GLSLShader 24프레임 1920x1088 7.2초 서버 RAM +3.9GB(12프레임 +2.8GB, 선형 증가 → 240프레임 외삽 약 +38GB, 240프레임 GLSL은 사용자가 이미 정지시킨 조건이라 직접 돌리지 않음). 새 노드 240프레임: 서버 기록 17.3초/11.6초, 서버 RAM +5.5GB, 하니스 VRAM 최대 1.95GB(색 입자 켜면 3.15GB, 28.7초). 서버 실행 중 HTTP가 한 번 약 4분 응답하지 않았으나(측정 스크립트가 1초에 4번 nvidia-smi를 호출하던 때, 원인 미확인) 재현되지 않음(이후 같은 240프레임 실행 2회에서 핑 최대 1초). 실제 영상으로 눈 확인(기본/센 설정). 릴리즈 후 스튜디오 세션에 클래스·입력 이름 전달함. 스튜디오 쪽 교체는 스튜디오 세션 몫.
- 2026-12-17 재시작: 수정된 Manager의 reboot가 한 번은 88초에 복귀, 한 번은 10분 넘게 복귀하지 않아 사용자가 Start를 눌러야 했음(Manager 세션에 전달). Manager 창이 트레이에 숨으면 exe를 다시 실행해도 computer-use에서 창이 보이지 않았음.
- v2.39.0에 포함됨(2026-12-16): 새 노드 `Motion Smooth (TJ)`(`nodes/video/motion_smooth.py`, 표시 이름 그대로, 카테고리 Video). 사용자 요청으로 DenoMCP(denomcp.com/motion-smooth)의 원리를 **분석해서 독자적으로 다시 만든 것**(코드 복사 아님; 모델 RIFE 4.9 Practical-RIFE MIT + Fannovel16 MIT는 `THIRD_PARTY_LICENSES.md`에 추가). 해상도·프레임 수·fps·길이 유지. (1) `fix_timing`: 프레임마다 앞뒤 RIFE 보간 장면과 비교해 시간 위치("share") 측정 → 장면 컷 → 장면별 반복 주기 P(2,3,4,5,6,8) 맞춤 → 0.10 이상 어긋난 프레임만 RIFE로 다시 만듦. (2) `motion_blur`+`blur_strength`(0~3, 기본 1.0): 앞/뒤 보간 장면 + 현재 프레임을 선형광에서 1/3씩 평균. 0~1은 섞는 비율, 1 초과는 셔터 길이(1/6프레임→최대 1/2). **움직이는 곳에만**: 앞뒤 프레임과의 픽셀 차이로 가중치(2% 미만 0, 8% 이상 1, `MOTION_LOW/HIGH`), 움직임 없는 곳은 원본 그대로(179번 프레임 91% 픽셀 변화 1단계 이하). 가중치 파일 `rife49.pth`는 `models/rife/`, 팩 `models/`, `custom_nodes/*/ckpts/rife/`에서 찾음(다운로드는 하지 않음, 이 PC는 comfyui-frame-interpolation의 `ckpts/rife/rife49.pth` 사용). 입력 3개 추가+Wireless Set/Get, Auto Set·플로팅 메뉴 등록. **검증됨**: 가짜 모듈 함수 시험, ComfyUI에서 실제 영상 4개(8~260프레임, 최대 2688x1472), 브라우저 화면 실행, 슬라이더 범위(0~3 clamp), 0이면 원본과 픽셀 동일, 재시작 후 새 방식 API 실행. **미검증**: 타이밍 어긋남이 있는 실제 영상(합성 풀다운 영상에서만 확인: 주기 2 검출), 움직임 임곗값(한 영상으로 정함), 눈으로 본 재생 품질(정지 프레임은 디테일이 줄어듦: 1.0에서 선명도 0.48~0.72배, 0.5에서 0.66~0.72배), 알파 채널 입력, 4K 이상 VRAM. 기본값은 1.0 유지(사용자는 3.0은 너무 세다고 함, 0.5 비교 요청 있었음). 이후 개선 후보: 피사체 마스크 입력. 이 세션의 시험 파일(`C:\AI\input\MMH3_clip002_00031_.mp4` 복사본, `zz_uneven_test.mp4`, `C:\AI\output\video\tj_motion_*`, `C:\AI\output\tj_slider_test_*`, `tj_adapt_179*`)은 사용자 확인 후 삭제.
- 2026-12-16 ComfyUI 재시작: Manager 세션이 `/api/manager/reboot` 이후 자동 재시작 수정을 넣음(첫 프로세스가 끝나도 같은 잡에 새 프로세스가 있으면 최대 10분 대기, 코드 0 종료면 앱이 재시작). 검증: 큐 비어 있음 → POST → 3초 뒤 연결 끊김 → 88초 만에 복귀, Start 누르지 않음. 이전에는 200초 걸리거나 5분 넘게 안 올라와 사용자가 Start를 눌러야 했음. 한 번의 결과라 안정성은 미확인. Manager는 완전히 죽었거나 CPU 과부하로 강제 종료 후 올릴 때만 사용.
- v2.38.0에 포함됨(2026-12-15): LLM (TJ) 동적 이미지 슬롯 `image_2`~`image_16`(`images` 바로 뒤 optional, `web/custom_llm_tj.js` `syncImageSlots`), 크기 달라도 한 요청. `max_image_px`를 GGUF/TextGenerate에도 적용(TextGenerate는 검은 여백으로 배치), Open Router/Custom `finish_reason` 표시. 함수 테스트(가짜 서버)와 브라우저 슬롯/저장/복원 확인, ComfyUI 재시작 후 실제 실행은 미검증. STUDIO_ONE 세션 확인: 영향 없음.
- v2.38.0에 포함됨(2026-12-15): Multi Image Loader `scale_method`에 `Pad`, optional `pad_color`(값은 `COLOR` 위젯에 저장, 화면은 `multi_image_load.js`의 자체 팔레트+헥사 칸, Pad일 때만). Pad는 STUDIO_ONE 세션 실서버 시험 통과(스튜디오 v1.96.4가 사용) — 코어 릴리즈 필요. LLM 이미지 슬롯은 Python 입력 순서를 `images, image_2..16, clip, ...`로 바꿈(연결 전용 소켓). 재시작 후 브라우저 검증 완료: 팔레트 클릭/헥사 입력/저장·복원, 소켓 순서와 다시 불러오기. LLM (TJ) 이미지 여러 장 실제 실행은 2026-12-16 확인(아래).
- 2026-12-15 Qwen4 시험(코드 변경 없음, 문서만 커밋): `Qwen4-35B-A3B-QUASAR-IQ2_S`(`M:\Models\text_encoders`, 첫 파일만 선택, 둘째 조각 자동 로드)는 llama-cpp-python 0.4.7에서 `unknown pre-tokenizer type: 'qwen4'`로 로드 실패 → JamePeng 포크 0.4.10(CUDA 13.1, sm_120)을 직접 빌드해 포터블(py3.12)과 데스크톱 앱(py3.13)에 설치. 휠 보관: `C:\AI\llama_cpp_python-0.4.10+qwen4-cp312-...whl`, `...cp313-...whl`(이전 0.4.7 휠 둘도 `C:\AI`에 있음), 데스크톱엔 `diskcache`도 추가 설치. 시험은 LLM (TJ) 노드로: 속도 약 96 tok/s(llama-bench), 이미지 입력·`Minimax H3 (Video)` 형식 정상, 기존 모델(Qwen3.5-9B/4B, Qwen3-VL-8B)은 정상, Gemma4-12B 이미지는 시드 3회 중 1회만 정상(예전 4/5 → 표본 작아 새 빌드 영향 미확정). 생각 끄기 옵션이 노드에 없어 Qwen4는 답 앞에 추론이 붙음. 데스크톱 앱(포트 8180, 시작 인자 `ComfyUI\.venv\Scripts\python.exe`)은 **`C:\AI\Comfy-Dasktop\ComfyUI\.venv`가 실제 환경**이고 `standalone-env`는 기반 파이썬일 뿐이라 휠은 `.venv`에 설치해야 함(처음 `standalone-env`에 깔아 모델 로드 실패 → `.venv`에 설치 후 해결). `.venv`의 이전 llama_cpp_python 0.3.33은 `C:\AI\_backup_desktop_venv_llama`에 tar 백업. 설치는 앱을 끈 뒤(llama.dll 잠김). 데스크톱 노드를 `git pull --ff-only`로 v2.38.0까지 올림. 데스크톱 LLM (TJ) Qwen4 이미지 입력 실행 확인(19초). `standalone-env`에 깔린 0.4.10은 안 쓰이는 사본. 0.3.33을 쓰던 다른 노드 영향은 미확인. 빌드 임시 폴더 `C:\AI\_llama_qwen4`는 사용자 승인으로 삭제함(최종 휠 2개는 `C:\AI`에 보관, 재빌드는 JamePeng/llama-cpp-python 최신 + `LLAMA_GPU_SETUP.md` 참고). 새 노드 버전 변경 없음(v2.38.0 유지).
- 커밋됨(2026-12-15, Unreleased): LLM (TJ) 노드 하단 빈 공간 수정 — `web/custom_llm_tj.js` onConfigure rAF에서 `updateVisibility` 뒤 `computeSize`로 높이 재조정(JS만, 새로고침이면 적용). `Connect Custom` 새 노드 크기 수치(1144→844)만 확인, 저장된 워크플로우 불러오기 경로는 따로 미검증.
- 2026-12-16 확인(코드 변경 없음): LLM (TJ) GGUF 멀티 이미지 — Qwen3.5-9B Q8+BF16 mmproj로 실제 사진 6장(4096², 3360×5024, 3456×4608 혼합, max_image_px 1024)을 호출 1번(28초)에 보내 6장 모두 순서대로 정확히 구분(시드 1개, 1회). GGUF는 이미지를 합치지 않고 `image_url` 파트로 한 요청에 순서대로 넣고 각자 비율 유지(Pad 안 함). 합치는 건 `ComfyUI TextGenerate`(`_padded_batch`)뿐이며 text-only safetensors 모델은 이미지를 못 봄. 미확인: Qwen3-VL/Qwen4/Gemma4 멀티 이미지, n_ctx 재시도 경로, 이미지 1장 2048토큰 초과 시 n_ubatch 크래시 범위. AI Lookbook Studio App 세션에 사용법을, TJ_STUDIO_ONE 세션("이미지 개별/한번에" GGUF 옵션 구현 예정)에 `LLMSession.generate(images=[...])` 호출법을 사용자 요청으로 전달함.
- v2.42.0에 포함됨(2026-12-23): LLM (TJ) GGUF 입력 6개를 맨 끝에 추가 — `disable_thinking`(노드 기본 True, 사용자 지시), `reasoning_budget`, `repeat_penalty`, `present_penalty`, `top_p`, `top_k`. `LLMSession`의 `disable_thinking` 기본값은 False 그대로라 Scene Maker는 변화 없음(생각 설정도 없음). `_mark_thinking_end`: Qwen4의 `</think>`가 출력되지 않는 제어 토큰이라 strip이 안 되던 것 수정. `web/custom_llm_tj.js`: `widgets_values_named` 없는 예전 파일에서 끝의 빈 값이 새 입력에 들어가던 것 수정. **검증**: 재시작 후 서버 기본값, 실제 노드 4회 실행(이미지 3장 생각 끔 2회, 텍스트 생각 켬+strip, budget+penalty), 브라우저(GGUF에서만 표시, 저장/복원, 예전 형식 값 유지). **미검증**: `run()` 기본값도 True로 맞춘 것(API에서 입력을 생략한 경우, 재시작 후 실행 안 함), 실제 저장된 예전 워크플로우 파일 열기, 노드 기본 Qwen2.5-VL 핸들러로 이미지+생각 켬(이 핸들러는 생각을 열지 않음, `Qwen35ChatHandler`/`Gemma4ChatHandler`는 목록에 없음).
- 2026-12-23 H3 Ref2VA 프롬프트 비교(이미지 3장, 모델당 1회, 규칙 17개): Qwen4-35B-A3B QUASAR 생각 끔 16/17 54초(켬 16/17 104초), Gemma4-12B 끔 14/17 21초, Qwen3.8 IQ3_XXS 끔 13/17 42초, Qwen4 Uncensored-AD 끔 12/17 50초, Qwen3.5-9B 끔 11/17 29초. ComfyUI 안의 실제 노드: QUASAR 15/17 **198초**(VRAM 약 15.7GB로 가득 참, 원인은 추정), Gemma4 13/17 49초(지정한 한국어 대사를 영어로 바꿈). Qwen3.5-9B MTP는 draft 1에서 38.9 → 47.5 tok/s(노드 옵션 아님). STUDIO_ONE에는 사용자 지시로 모든 LLM 기능에 생각 온/오프(기본 오프)를 요청, 그쪽은 구현을 마쳤고 재시작 후 확인이 남음.
- 2026-12-30 (이 저장소 코드 변경 없음, 버전 v2.42.0 그대로): 다른 세션의 시험 순서 조율과 상태 확인만 함. 결과(각 세션 기록과 git에서 확인): STUDIO_ONE v1.102.3 릴리즈, Web v0.66.0 릴리즈(`60f3e0c`), Canvers `733bc3b` 푸시(버전업 없음). Web → Canvers 순서로 실제 GPU 시험을 했고 둘 다 통과. Canvers 시험은 원노드 v1.102.2에서 한 것이고 v1.102.3으로는 다시 돌리지 않음. Canvers 시험 중 ComfyUI 자체 LLM(TextGenerate)에서 CUDA 오류가 한 번 난 뒤 계속 실패했고 ComfyUI 재시작 후 사라짐. 원인 미확정이라 다시 나면 시각과 직전에 한 일을 기록할 것. Basalt 규칙은 7번 참고.
- 2026-12-30 리모트(Remote Control)가 켜지지 않던 문제 `[Claude Code 전용]`: 앱 로그(`%LOCALAPPDATA%\Claude\logs\main.log`)에 스위치 요청(`toggleRemoteControl ... enable=true`)은 있는데 `Enabling remote control`이 뒤따르지 않음. 이 저장소·Web·Canvers 세션이 같았고 모두 Code Mode였음(연결된 STUDIO_ONE 세션은 아님) → Code Mode가 원인으로 의심되나 미확정. 사용자 요청으로 Web 세션이 `~/.claude/settings.json`에서 `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE`를 뺌(백업 `settings.json.bak-20261230-codemode`). Claude 앱을 완전히 종료 후 다시 열고 **새 세션**에서 확인해야 함(아직 안 함). Claude는 이 스위치를 대신 켤 수 없었음(Auto 모드를 쓴 Code Mode 세션에서 도구가 거부됨).
- v2.43.0에 포함됨(2027-01-01): **Local LLM idle mode** — ComfyUI 설정 TJ_NODE 항목(기본 꺼짐). 사용자 조건: Basalt/LM Studio/Ollama 중 **모델이 로드된 것이 있을 때만** 내리고, 큐가 끝나고 1분 뒤 다시 올림(셋을 동시에 쓰는 일은 없음, 사용자 Basalt는 `idle-unload` 300초). `core/local_llm_idle.py`(`PromptExecutor.execute_async`/`interrupt`를 감싸 실행 직전에 검사, 설정은 사용자 폴더(이 PC는 `C:\AI\user`)의 `default/comfy.settings.json`에서 `TJ_NODE.LocalLLMIdle.*`를 매번 읽음, 복원할 상태는 `customLLM/local_llm_idle.json`, 상태 확인 `GET /tj_node/local_llm_idle`, 이벤트 `tj_local_llm_idle`), `web/local_llm_idle_tj.js`. `custom_llm.py` `_http_chat`과 `local_llm.py`는 `local_llm_idle.using(주소)`로 감쌈(노드가 그 서버를 쓸 때 잠깐 올림). 가짜 서버 시험 26개 통과, 실제 Basalt의 `loaded` 값이 300초 유휴 뒤 false로 바뀌는 것 확인. 재시작(101초 만에 복귀) 후 실제 확인: 설정 화면과 켤 때 알림, 모델 없음 → Basalt 안 건드림, 모델 로드됨 → 내린 뒤 실행(VRAM 15.2GB → 1.9GB, 추가 대기 약 5초), 1분 안의 다음 작업 정상, 큐 종료 약 59초 뒤 다시 로드 시작(로드 약 28초), 답변 중(1500토큰)이면 끝까지 기다렸다가 실행, 기다리는 중 Stop 정상. 시험 작업은 VAE만 쓰는 작은 워크플로우. 시험 후 `unload`의 상태 반환 한 줄 수정(답변을 기다린 경우 콘솔의 'out of the VRAM' 줄이 빠지던 것, 동작은 같음, 가짜 서버 시험만 다시 통과). 스위치는 켜 둔 상태. 이후 추가(사용자 지시: 속도 대신 상태만, 스튜디오 LLM 속도 줄 `llm_live.js`와 같은 자리·모양): 이벤트 `tj_local_llm_idle`의 `state`(unloading/waiting/held/countdown/loading/in_use/loaded/retry/off, 오류는 trouble=토스트)와 `label`/`elapsed`/`seconds`/`queue`, 현재 상태 `GET /tj_node/local_llm_idle/line`. 가짜 서버 시험 통과, 재시작(55초 만에 복귀) 후 실제 Basalt로 상태 줄 확인(내리기, 내려 둔 상태, 남은 시간, 올리기, 올리는 중 Run = 약 33초 대기 후 실행). Basalt를 내려 둔 채 ComfyUI를 재시작해도 다시 올라옴. STUDIO_ONE 세션에 기능과 이벤트를 전달함(스튜디오가 v1.102.4로 맞춤, 7번 참고. 강화·번역·70초 LLM·표시된 작업은 스튜디오가 실제 Basalt로 시험했다고 보고, 여기서는 코드만 읽음). **미검증**: LM Studio와 Ollama 실물, 워크플로우 안의 LLM (TJ)/Scene Maker/Ollama 노드가 그 서버를 쓰는 경우(`using`), 큰 모델을 쓰는 실제 생성, 상태 줄의 waiting/in_use/retry를 실제 서버로 본 것(가짜 서버와 가짜 이벤트로만).
- v2.44.0에 포함됨(2027-01-01): **보안 수정** — Comfy Registry가 2.13.1~2.42.0을 `Flagged`, 2.10.2 이하를 `Banned`로 표시한 것을 조사(`GET https://api.comfy.org/nodes/comfyui-tj_node/versions?include_status_reason=true`). 9월 이후 릴리즈한 팩 82개 중 32개가 Flagged(rgthree, KJNodes, VHS 등)라 검사가 엄격한 면도 있지만, 실제 구멍 2개를 확인해 고침: (1) Shortcut Launcher가 DNS rebinding(Host와 Origin이 같은 가짜 이름)에 뚫림, (2) `custom_llm.py`가 주소에 `openrouter.ai` 글자만 있어도 OpenRouter 키를 보냄. 다섯 군데의 검사를 `core/local_guard.py` 하나로 합침. 허용 도메인은 `<user 폴더>/tj_reflib.json`의 `allowed_origins`(이 PC에는 comfy/studio의 tjnode.cloud·tjtj.cloud 4개, comfy 2개는 이번에 추가, 백업 `.bak-20270101`). 터널은 모두 Cloudflare Access 로그인 뒤에 있음. 시험 26개 통과(가짜 요청+실제 aiohttp 서버), 재시작 후 실제 ComfyUI에서도 확인: 여섯 기능 모두 일반 화면 통과, 속인 주소와 다른 사이트는 403, `comfy.tjnode.cloud` 이름은 통과(Shortcut Launcher만 거절). **미확인**: 실제 터널 주소로 연 브라우저 화면, Shortcut Launcher 버튼으로 실제 파일 열기, 실제 OpenRouter 호출. 남은 것(고치지 않음): `/tj_node/delete_files`·`upload_local`·`download_url`·`list_dir_files`·`thumbnail`, `/tjlora/*`, `/tj/local_llm/*`, `/tj_send_bridge/*`에는 이 검사가 없음(폴더/확장자 제한만, 원격·RunPod 사용자가 쓰는 기능이라 막으면 깨질 수 있음). 릴리즈 후 Registry 재검토 요청 필요(Discord #security-review-council 또는 hello@comfy.org).
- v2.45.0에 포함됨(2027-01-01): **추론 단계 `reasoning_effort`** — LLM (TJ)와 Scene Maker (TJ)의 맨 끝 입력(Open Router / Connect Custom에서만 표시, 기본 `(model default)` = 예전과 같은 요청). 단계는 모델마다 다르므로 서버의 `/models`에 있는 `reasoning.supported_efforts`로 목록을 채움(`custom_llm.py` `_effort_levels`, 라우트 `POST /tj_node/custom_llm/efforts` {base_url, model}, `web/tj_llm_model_ui.js` `loadEfforts`). Basalt `qwen4` = none/low/high/xhigh(기본 high). 정보가 없는 서버는 none/low/medium/high. 보내는 값: Connect Custom은 `reasoning_effort`(none은 `chat_template_kwargs.enable_thinking=false`도 함께, 400/422면 빼고 재시도), Open Router는 `reasoning: {effort}` 또는 `{enabled: false}`. 다른 모델을 고르면 그 모델에 없는 단계는 기본값으로 돌아감. GGUF는 그대로 `disable_thinking`/`reasoning_budget`. **검증**: 가짜 서버 시험, 실제 Basalt에 단계별 요청(none은 생각 0자, 나머지는 생각 있음), 브라우저에서 입력 정의와 라우트를 흉내 낸 화면 시험(목록, 저장/복원, 예전 파일). 13:41 재시작된 ComfyUI에서 실제 노드 확인: LLM (TJ) 5개(none/low/high/xhigh/기본값)와 Scene Maker(low)를 실제 Basalt로 실행해 모두 정상, 보낸 값도 기록으로 확인(키를 붙이는 임시 중계 서버를 거침). 라우트는 Open Router 모델과 Basalt(중계) 모두 모델별 단계를 돌려줌. 그 뒤 추가한 것(재시작 후 중계 서버와 키 입력 없이 실제 노드로 확인: 라우트가 Basalt 단계 4개를 돌려줌, LLM (TJ) none/xhigh/기본값과 Scene Maker xhigh 모두 성공): (1) `local_llm_idle.basalt_key(주소)` — 유휴 모드 설정이나 스튜디오 `config_basalt.json`의 키 파일을 `_key_for`가 읽음(그 주소와 정확히 같을 때만), 이것이 없으면 Basalt가 401이라 일반 목록이 나옴. (2) `_http_chat(..., thinking_room)` — Scene Maker는 단계별 한도가 256~2048로 고정이라 단계를 고르면 +6000(low 이하)/+16000, 400/422면 원래 한도로 다시 보냄. LLM (TJ)는 사용자의 `max_tokens`를 그대로 지킴. **미검증**: 실제 Open Router 채팅, LM Studio/Ollama. 사용자 지시로 STUDIO_ONE 세션에 전달함(스튜디오/웹/Canvers 적용을 그 세션이 지휘).
- v2.45.0에 포함됨(2027-01-01): **유휴 모드 버그 수정(사용자 보고)** — Basalt를 `/pause {"unload":true}`로 내려서 그동안 다른 앱(오픈코드)의 요청이 503으로 거절되던 것을 `POST /v1/unload`(답변 중이면 409 → 재시도) / `POST /v1/load`(409 = 이미 쓰는 중 = 성공)로 바꿈. **규칙: Basalt를 내릴 때 `/pause`를 쓰지 말 것**(사용자 지시: 다른 앱이 깨울 수 있어야 함). 저장 상태는 `{"by":"unload"}`, 예전 버전이 멈춰 둔 `{}`는 `/wake`로 풂. 다른 쪽이 멈춘(`paused`) Basalt는 그대로 둠. 생성 중 다른 앱이 깨우면 VRAM을 함께 씀. 가짜 서버 시험 30개와 실제 Basalt(내린 상태에서 일반 요청 → 31초 만에 정상 답) 통과. **16:01 재시작 후 실제로 확인**: 작업이 Basalt를 내린 동안 일반 스트리밍 요청(28초)과 오픈코드 앱(지금 열린 세션에서 질문, 모델 올라오는 데 29초)이 503 없이 답을 받음, 깨어난 뒤의 다음 작업이 다시 내림, 큐가 끝나고 1분 뒤 복구, 상태 줄 정상. **남은 문제(예전부터 있던 것, 고치지 않음)**: 유휴 모드에서 LLM 호출마다 모델을 올렸다 내려 호출당 약 30초가 더 걸림 — LLM (TJ) 3개 + Scene Maker(6회 호출)가 319초. Scene Maker는 이후 수정함(바로 아래 '모델을 한 번만 올림' 항목 참고). STUDIO_ONE `basalt_gate.py`도 같은 `/pause`를 써서 그 세션에 수정을 전달함(사용자 지시).
- 미검증: Scene Maker + 입력 이미지 + `suggest_references`, PromptDBSave 빨간 오류 상태, MTP 복구 재시도 경로.
- v2.45.0에 포함됨(2027-01-01): **Scene Maker가 유휴 모드에서 모델을 한 번만 올림** — LLM 호출마다 Basalt를 올렸다 내리던 문제(호출당 약 30초) 수정. `LLMSession.several_calls()`가 노드 실행 전체를 `local_llm_idle.using` 하나로 감싸고 끝에 `close`, `using`은 같은 스레드에서 겹치면 안쪽에서 내리지 않음(`self.inside`). **실제 Basalt로 확인(17:02~17:09)**: Scene Maker 단독은 호출 6번에 로드 1번, 76초. LLM (TJ) 3개 + Scene Maker는 로드 4번, 159초(수정 전 319초). `paused` 없음, 작업이 끝나고 1분 뒤 복구, `held` 비어 있음. LLM (TJ)를 여러 개 이어 쓰면 노드마다 올리는 것은 그대로임(다음 노드가 GPU를 쓸지 알 수 없어서). 같은 수정이 원노드 v1.102.7, 웹 v0.68.1, Canvers v2.70.0에도 들어감(STUDIO_ONE 세션 보고).
- 다음 할 일: Local LLM idle mode를 LM Studio/Ollama 실물과 워크플로우 안의 LLM 노드로 확인, v2.42.0 미검증 항목(예전 저장 워크플로우 열기, API에서 입력 생략 시 `disable_thinking` 기본값), Image Folder Loader의 Stop·오류/취소 시 정지·저장 후 불러오기 확인. 필요하면 Open Router / Custom SSE 스트리밍, 그 밖의 위 미검증 확인.
- `SPEC_H3_LATENT_CONTINUATION_SEAM.md` 수정 제안의 적용 여부는 확인 필요.

## 9. 작업을 끝낼 때

**시작할 때:** 작업 전에 이 파일, `CHANGELOG.md` 맨 위, `git log -20`부터 읽는다. 기존 코드를 "내가 쓴 게 아니다"라고 선을 긋지 말고 프로젝트의 코드로 보고 고친다.
**끝날 때:** 커밋 요청이 없어도 8번 "현재 진행 상황"에 한 일 / 미검증 / 다음 할 일을 적어 둔다 (파일만 수정, 커밋은 요청 시).

**필수: 사용자가 커밋 / 푸시 / 릴리즈 / 버전업을 요청할 때마다 이 `CLAUDE.md`를 먼저 갱신하고 같은 커밋에 포함.**
(버전, 8번 "현재 진행 상황", 새 규칙·파일 반영.) 사용량 한도로 작업이 언제 끊길지 몰라서, 다음 모델이 이 파일만 보고 이어받게 하려는 규칙.

1. `CHANGELOG.md`의 `[Unreleased]`에 변경 내용 추가 (사용자에게 보이는 변경은 필수).
2. 노드/옵션이 바뀌었으면 `README.md` 해당 섹션과 "Latest Additions" 갱신. 에셋 라이브러리면 `REFERENCE_LIBRARY.md`도.
3. 노드를 추가했으면 `__init__.py`, `set_getnode_tj.js`, 플로팅 런처 등록부 확인.
4. 요청이 있을 때만 커밋 → 푸시 → 버전업(3곳) → 태그/릴리즈 순서로 진행. 요청 범위 밖 파일은 커밋하지 않음.
5. 다른 저장소에 영향이 있으면 사용자에게 알리거나 해당 세션에 전달.
6. 이 파일의 "현재 진행 상황"이 낡았으면 같이 고침.
