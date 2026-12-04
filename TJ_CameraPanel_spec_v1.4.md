# TJ_CameraPanel 개발 명세서 (v1.4)

## 0. 코딩 세션에게

- 대상: `ComfyUI-TJ_NODE` 패키지에 새 노드 1개 추가.
- TJ_NODE 개발 규칙을 따른다. Core 재구현 금지, `set_getnode_tj.js` 수정 금지.
- 사용자는 디자이너(비개발자). 코딩 전에 계획을 짧은 한국어로 설명하고 허락을 받는다.
- 결과 코드는 화면에 표시하지 않고 zip으로 전달하며, 핵심 변경만 요약한다.
- 7장의 "확인 필요" 항목은 추측하지 말고 먼저 확인한다.

## 1. 목적

3D 패널에서 조절한 **카메라 정보를 영어 프롬프트로 만들어 전달**한다.

- 특정 모델 전용이 아니다. 모든 이미지 생성 모델의 프롬프트에 쓴다.
- 입력 이미지는 3D 패널의 피사체 표시와 그대로 내보내기(바이패스)에만 쓴다. **이미지 내용을 인식·분석해 프롬프트를 쓰지 않는다.** 모델 로드, 샘플링, LLM 호출, 이미지 가공은 하지 않는다.
- 참조 이미지가 있으면 그 이미지는 **피사체**로만 본다. 시점·거리·구도는 패널 설정이 정한다.
- 출력은 사용자 프롬프트와 합쳐진 뒤, LLM 노드의 전용 시스템 프롬프트로 재작성될 수 있다.

```
[이미지(선택)] → [카메라 패널] ─ camera_prompt ─┐
[사용자 프롬프트] ─────────────────────────────┼→ [LLM 노드 + 전용 시스템 프롬프트] → 이미지 모델
                                             └→ (LLM 없이) full_prompt → 이미지 모델
```

## 2. 조사 근거와 한계

- 문구는 MiniMax H3 Image 커뮤니티·제3자 가이드와 일반 촬영 용어를 바탕으로 했다.
- 모든 모델에서 통하는 공식 카메라 문법은 확인된 것이 없다. 모델별 효과는 미검증이다.
- 따라서 특정 모델의 태그(`<Picture N>`, `Edit` 접두어 등)를 출력에 넣지 않는다.

참고 자료
- https://huggingface.co/vyrekai/minimax-h3-image-comfyui-workflows/blob/main/MINIMAX_H3_IMAGE_PROMPT_GUIDE.md
- https://openart.ai/blog/minimax-h3-image-prompt-guide/
- https://runware.ai/docs/models/minimax-h3-image/guides/prompting
- https://github.com/NyckM/3d-Camera-control-H3-Minimax (패널 UX 참고만, 코드 복사 금지)

## 3. 노드 정의

| 항목 | 값 |
|---|---|
| 클래스 | `TJ_CameraPanel` |
| 표시 이름 | `Camera Prompt Panel (TJ)` |
| Python | `nodes/utility/camera_panel.py` |
| JS | `web/tj_camera_panel.js` |
| 문구 데이터 | `nodes/utility/data/camera_phrases.json` |

### 입력

| 이름 | 타입 | 기본값 | 설명 |
|---|---|---|---|
| `image` | IMAGE (선택) | 없음 | 연결하면 피사체로 표시하고 reference 모드가 됨 |
| `base_prompt` | STRING (multiline, 연결 가능) | 빈 값 | 사용자 프롬프트 |
| `camera_state` | STRING (숨김) | 5장 기본값 | 패널 상태 JSON |

### 출력

| 이름 | 타입 | 내용 |
|---|---|---|
| `image` | IMAGE | 입력 이미지를 변경 없이 그대로 전달 (바이패스) |
| `full_prompt` | STRING | 카메라 문구와 base_prompt를 합친 결과 |
| `camera_prompt` | STRING | 카메라 문구만 |

Embedded Set / Auto Set / Tooltip은 TJ_NODE의 기존 방식을 그대로 사용한다.

### 이미지 바이패스 규칙

- 입력 텐서를 그대로 반환한다. 크기, 색, 배치 장수를 바꾸지 않는다.
- 패널용 축소본(약 512px, 첫 장)은 표시 전용 사본이며 출력에 영향이 없다.
- 입력이 없으면 `image` 출력은 None이다. 이 상태에서 출력이 연결돼 있으면 "이미지를 먼저 연결하세요" 오류를 명확히 낸다(선택 입력인 하위 노드까지 막지 않는지 확인).
- 출력 순서: `image`, `full_prompt`, `camera_prompt`.
- Embedded Set / Auto Set의 타입 필터는 `image`를 IMAGE로 처리한다.

### 모드 결정 (자동)

| 조건 | 모드 |
|---|---|
| `image` 연결 없음 | `text` |
| `image` 연결 있음 | `reference` |

모드는 이미지 **연결 여부**로만 정하며 이미지 내용은 보지 않는다. 모드 선택 위젯은 두지 않는다. 문서의 `text` / `reference`는 이 자동 판정을 뜻한다.
연결/해제 즉시 패널이 갱신되고, 저장된 설정값은 유지한다.

## 4. 설정 항목과 문구

모든 문구는 JSON 파일에 둔다. 파일이 없거나 깨지면 코드의 기본값으로 대체한다.

### 4.1 카메라 방위각 `azimuth` (8방향)

기준: 0° = 기준 정면. 값이 커질수록 카메라가 **화면 보는 사람의 오른쪽**으로 돈다.

### 4.2 피사체(인물) 방향 `subject_heading` (8방향, text 전용)

인물의 몸이 향하는 방향. 카메라와 같은 회전 방향을 쓴다.
reference 모드에서는 **비활성화하고 0으로 계산**한다(저장된 값은 지우지 않는다).

화면에 보이는 모습은 두 값의 차이로 결정한다.

`view = (azimuth - subject_heading + 360) % 360`

| view | 문구 (`{view}`) |
|---|---|
| 0 | `a front-facing view` |
| 45 | `a front three-quarter view, facing toward screen-left` |
| 90 | `a left-facing profile` |
| 135 | `a rear three-quarter view, facing toward screen-left` |
| 180 | `a back-facing view` |
| 225 | `a rear three-quarter view, facing toward screen-right` |
| 270 | `a right-facing profile` |
| 315 | `a front three-quarter view, facing toward screen-right` |

방위각과 인물 방향을 따로 문장으로 쓰면 서로 모순되므로 **반드시 `{view}` 하나로 합친다.**
text 모드에서 배경의 방향은 base_prompt가 결정한다.

### 4.3 카메라 높이 `height`

| 키 | UI | 문구 (`{height}`) |
|---|---|---|
| `ground` | 바닥 | `with the camera low to the ground` |
| `waist` | 허리 | `with the camera at waist height` |
| `seated` | 앉은 눈높이 | `with the camera at seated eye level` |
| `standing` | 선 눈높이 (기본) | `with the camera at standing eye level` |
| `above` | 머리 위 | `with the camera above head height` |
| `overhead` | 바로 위 | `with the camera straight overhead` |

### 4.4 앵글 `angle` (3종)

| 키 | UI | 문구 (`{angle}`) |
|---|---|---|
| `low` | 로우 앵글 | `a low angle looking up` |
| `eye` | 아이 레벨 (기본) | `an eye-level angle looking straight on` |
| `high` | 하이 앵글 | `a high angle looking down` |

### 4.5 높이와 앵글의 허용 조합

높이는 카메라의 위치, 앵글은 렌즈가 향하는 방향이다. 모순 조합은 UI에서 비활성화한다.

| height | low | eye | high |
|---|---|---|---|
| ground | O (기본) | O | X |
| waist | O | O (기본) | O |
| seated | O | O (기본) | O |
| standing | O | O (기본) | O |
| above | X | O | O (기본) |
| overhead | X | X | O (고정) |

- 높이를 바꿔 현재 앵글이 불가능해지면 그 높이의 기본 앵글로 바꾼다.
- `overhead`의 앵글 문구는 `a top-down angle looking straight down`으로 대체한다.

### 4.6 카메라 좌우 위치 `lateral`

| 키 | UI | 문구 (`{lateral}`) |
|---|---|---|
| `center` | 중앙 (기본) | 출력 없음 |
| `left` | 왼쪽으로 | `positioned slightly left of center` |
| `right` | 오른쪽으로 | `positioned slightly right of center` |
| `shoulder` | 어깨 너머 | `positioned just behind the shoulder of a person in the foreground` |

`shoulder`는 전경 인물이 추가로 생길 수 있어 UI에 그 안내를 표시한다.

인물이 아닌 피사체(제품 등)에는 `waist`, `knee`, `eyes`가 맞지 않을 수 있어 UI에 "인물용" 표시를 한다.

### 4.7 거리 `distance`

| 키 | UI | 문구 (`{distance}`) |
|---|---|---|
| `ecu` | 초근접 | `an extreme close-up` |
| `cu` | 얼굴 | `a close-up` |
| `mcu` | 가슴 위 | `a medium close-up` |
| `waist` | 허리 위 (기본) | `a waist-up shot` |
| `knee` | 무릎 위 | `a knee-up shot` |
| `full` | 전신 | `a full-length shot of the entire body or object` |
| `wide` | 원경 | `a wide shot showing the surroundings` |

### 4.8 화면 배치 `frame_pos`

| 키 | UI | 문장 |
|---|---|---|
| `none` | 지정 안 함 (기본) | 출력 없음 |
| `left` | 왼쪽 1/3 | `The subject is placed in the left third of the frame.` |
| `center` | 중앙 | `The subject is centered in the frame.` |
| `right` | 오른쪽 1/3 | `The subject is placed in the right third of the frame.` |

### 4.9 렌즈 `lens`

| 키 | 문구 (`{lens}`) |
|---|---|
| `none` | 출력 없음 |
| `24` | `a 24mm wide-angle lens` |
| `35` | `a 35mm lens` |
| `50` (기본) | `a 50mm lens` |
| `85` | `an 85mm lens` |
| `135` | `a 135mm telephoto lens` |

### 4.10 초점 `focus`

| 키 | UI | 문장 |
|---|---|---|
| `none` | 지정 안 함 (기본) | 출력 없음 |
| `eyes` | 눈 | `Sharp focus on the eyes, with the background softly blurred.` |
| `subject` | 인물 전체 | `The subject is sharp, with the background softly blurred.` |
| `deep` | 전체 선명 | `Both the subject and the background are sharp.` |

`distance`가 `wide`이면 `eyes`를 비활성화하고, 선택돼 있었다면 `subject`로 바꾼다.

## 5. 상태 저장

`camera_state` 기본값

```json
{"version":1,"azimuth":0,"subject_heading":0,"height":"standing","angle":"eye",
 "lateral":"center","distance":"waist","frame_pos":"none","lens":"50","focus":"none"}
```

- `camera_state`가 **유일한 원본**이다. 패널은 이것을 읽고 쓰기만 한다.
- 값이 없거나 잘못되면 해당 항목만 기본값을 쓴다.
- 모드 전환 때 값을 초기화하지 않는다. 비활성 항목은 계산에서만 무시한다.

## 6. 프롬프트 조립

조립 로직은 **Python 한 곳에만** 둔다. JS 미리보기는 같은 함수를 부르는 API 라우트
(예: `POST /tj/camera/preview`)를 사용한다. 드래그 중에는 호출을 지연(약 150ms)한다.

### 6.1 camera_prompt

첫 문장 (빈 조각은 앞의 쉼표까지 함께 제거)

`The image is {distance} showing {view} of the subject, taken {height} at {angle}[, {lateral}][, using {lens}].`

뒤에 `frame_pos`, `focus` 문장을 순서대로 공백 하나로 이어 붙인다.

### 6.2 full_prompt

| 모드 | 구성 (빈 줄로 구분) |
|---|---|
| text | base_prompt → camera_prompt |
| reference | base_prompt → 피사체 문장 → camera_prompt |

피사체 문장 (reference 전용, 고정)

`The subject is the one shown in the reference image, with the same identity and appearance. The viewpoint, distance and framing follow the camera description.`

- base_prompt가 비면 해당 부분을 생략한다.
- 원본 이미지의 배경·조명·구도를 유지하라는 문구를 넣지 않는다. 장면은 사용자 프롬프트가 정한다.
- 부정문을 쓰지 않는다.

### 6.3 camera_prompt 출력

- reference 모드에서는 camera_prompt **앞에 피사체 문장을 포함**한다. LLM에 camera_prompt만 연결해도 의미가 유지되게 한다.
- text 모드에서는 6.1 결과만 출력한다.
- full_prompt에서 피사체 문장이 두 번 들어가지 않게 한다.

### 6.4 검증 예시 (6.1 결과, 글자까지 같아야 함)

A. 기본값, text, base_prompt 없음

```
The image is a waist-up shot showing a front-facing view of the subject, taken with the camera at standing eye level at an eye-level angle looking straight on, using a 50mm lens.
```

B. azimuth 90, heading 45, ground, low, left, full, frame right, 35, subject

```
The image is a full-length shot of the entire body or object showing a front three-quarter view, facing toward screen-left of the subject, taken with the camera low to the ground at a low angle looking up, positioned slightly left of center, using a 35mm lens. The subject is placed in the right third of the frame. The subject is sharp, with the background softly blurred.
```

C. B와 같은 값, reference: heading 무시 → view 90 → `a left-facing profile`, 앞에 피사체 문장 추가

## 7. 3D 패널 UI

### 7.0 기존 구현 재사용 (가장 먼저 읽을 것)

3D 카메라 패널은 **이미 구현되어 있다.** 새로 만들지 말고 이것을 바탕으로 이식·확장한다.

- 저장소: https://github.com/designloves2/ComfyUI-TJ_NODE_STUDIO_ONE (확인 커밋 `beb0ae6`, 2026-12-03)
- 위치: Qwen Image Edit 2511 ONE STUDIO 노드의 **ANGLE** 기능

| 파일 | 참고할 내용 |
|---|---|
| `web/qwen2511/ui_angle_qe.js` | `createScene`(3D 투영, 방위각 링, 높이 호, 거리 막대, 드래그, 이미지 평면 맵핑, 뒷면 어둡게), `mountAngleLeft`(드롭다운, 초기화, 프롬프트 미리보기) |
| `web/qwen2511/core_qwen2511.js` | `buildAnglePrompt`, 각도 상태 `angleHorizontal` / `angleVertical` / `angleZoom` |

**그대로 가져올 것:** 3D 장면의 모양과 색, 투영 방식, 링·호·막대 드래그 조작감, 이미지 평면 맵핑.

**바꿔야 할 것**

| 기존 | 새 노드 |
|---|---|
| 파일 업로드·드롭·갤러리로 이미지 선택 | `image` 입력 연결 + 바이패스 (업로드 UI 제거) |
| 평면 비율 고정 | 원본 이미지 비율 유지 |
| 거리 3단계 | 4.7의 7단계 |
| 높이 호 하나(-45~75) | 호는 `height` 6단계, `angle`은 별도 3버튼 |
| `<sks> ...` 프롬프트 (각도 LoRA용으로 보임) | 6장의 문구. `<sks>` 제외 |
| JS에서 프롬프트 조립 | Python에서 조립 (6장) |
| Sampler, LoRA 등 생성 설정 | 제외 |
| 캔버스 280px 고정 | 노드 크기에 맞춤 |
| `document`에 등록한 mousemove/mouseup | 노드 삭제 시 해제 |

**주의**
- `buildAnglePrompt`의 상하 매핑은 드롭다운 라벨과 반대로 보인다(예: 값 60은 라벨 High Angle, 출력 `low-angle shot`). 의도인지 불명확하므로 **복사하지 말고** 4장의 값을 따른다.
- 좌우 방향 기준(`right view`가 누구의 오른쪽인지)과 0° 표시 오프셋(`H_OFFSET=320`)은 4.1~4.2 정의와 화면에서 대조해 맞춘다.
- 기존 저장소 코드는 **수정하지 않는다.**
- ONE STUDIO 저장소에는 GPL-3.0과 MIT 라이선스 파일이 함께 있다. 이식 전에 TJ_NODE에 적용할 라이선스를 사용자에게 확인한다.

### 구성

```
현재 모드 표시 (text / reference)
┌──────── 3D 뷰 ────────┐
│  바닥 원 + 8방향 눈금    │
│  중앙 피사체(사각 패널)  │
│  카메라 아이콘 + 시선    │
└────────────────────┘
높이  [6버튼]
앵글  [로우][아이][하이]
거리  [7단계]
좌우  [4버튼]
배치 / 렌즈 / 초점
피사체 방향 [8방향 다이얼]  (reference에서 회색)
프롬프트 미리보기 [복사]  [초기화]
```

### 피사체 사각 패널 (이미지 맵핑)

- 장면 중앙의 바닥 위에 세운 사각 평면이다.
- 이미지가 연결되면 그 평면에 **이미지를 맵핑**한다. 원본 비율을 유지하고 자르지 않는다.
- 평면의 앞면 = 피사체의 정면. 카메라가 돌면 3D 원근에 맞게 평면이 기울어져 보여야 한다.
- 뒤쪽(90° 초과)에서 보면 좌우 반전된 이미지를 어둡게 표시하고 "뒷면" 라벨을 붙인다.
- 옆(90°, 270°)에서도 평면이 완전히 사라지지 않게 최소 두께나 외곽선을 표시한다.
- 이 평면은 위치 확인용이다. 새 시점의 실제 모습을 미리 보여주는 것이 아니다.
- 이미지가 없으면 앞뒤가 구분되는 기본 인물 도형을 평면에 표시한다. 이때만 피사체 방향 다이얼로 평면이 회전한다.
- 이미지가 있으면 평면은 정면 고정이다.
- canvas 2D에서 원근 왜곡을 하려면 평면을 격자로 나눠 그리는 방식 등을 사용한다(외부 라이브러리 없음).

### 이미지 미리보기 시점

| 연결된 노드 | 표시 |
|---|---|
| Load Image 계열 (파일이 있는 노드) | 연결 즉시 표시, 파일을 바꾸면 갱신 |
| 생성·가공 노드의 결과 | 한 번 실행한 뒤 표시. 그 전에는 "실행하면 표시됩니다" |

- 실행 시 Python이 입력 이미지의 축소본(긴 변 약 512px)을 temp 폴더에 저장해 `ui` 결과로 전달한다.
- 배치 입력은 첫 장만 표시한다.
- 연결 해제 시 이미지를 지운다. Set/Get(Fake-Wire)으로 연결한 경우도 동작해야 한다.
- `image`를 연결해도 저장된 워크플로우에 이미지 데이터를 넣지 않는다.

### 조작

| 동작 | 결과 |
|---|---|
| 카메라 좌우 드래그 | azimuth, 45°씩 스냅 |
| 카메라 상하 드래그 | height 6단계 스냅 |
| 휠 (패널 위) | distance 단계 변경, 캔버스 확대는 막음 |
| 인물 방향 다이얼 | subject_heading 45°씩 |

- 외부 CDN 없이 canvas 2D 투영으로 그린다(오프라인 동작).
- 패널 조작이 노드 이동·캔버스 이동을 일으키지 않아야 한다.
- 노드 크기 변경에 맞춰 패널 크기를 조절한다.
- 인물 앞면과 현재 view 이름을 화면에 표시해 방향을 한눈에 알 수 있게 한다.
- UI 라벨은 한국어, 출력 프롬프트는 영어.
- 같은 화면에 노드가 여러 개 있어도 서로 독립.

### 확인 필요 (코딩 전)

1. 연결할 LLM 노드(TJ_NODE의 Prompt Studio / Prompt Enhancer 등)의 시스템 프롬프트 등록 방식
2. 현재 프런트엔드 버전의 DOM widget 방식 (TJ_NODE 기존 구현 우선 재사용)

## 8. 테스트

| 구분 | 확인 |
|---|---|
| 이미지 | Load Image 즉시 표시, 생성 결과는 실행 후 표시, 교체·해제 반영, 세로/가로 비율, 뒷면 표시 |
| 바이패스 | 출력이 입력과 동일(해상도·배치), 다음 노드 연결 |
| 상태 유지 | 저장/불러오기, 새로고침, 복제, 복사/붙여넣기, Undo/Redo |
| 로직 | 8×8 view 계산, 허용 조합, 모드 전환 후 값 유지, 6.4 예시 일치 |
| 연결 | base_prompt 연결, Embedded Set, Auto Set 이름 일치 |
| 실행 | 패널만 바꿔도 다음 큐에 새 프롬프트 반영 |

## 9. LLM 재작성용 전용 시스템 프롬프트

LLM 노드에 선택 항목 `Camera Merge`로 등록한다. 기존 시스템 프롬프트 데이터 구조를 재사용하고 기존 항목은 바꾸지 않는다.
입력은 `[USER]`와 `[CAMERA]` 두 블록으로 전달한다. 블록 결합 방법(문자열 연결 노드 또는 LLM 노드 입력)은 기존 노드를 확인해 정한다.

```
You write prompts for image generation models.
You receive two blocks: [USER] describes the subject, scene and style. [CAMERA] describes the camera setup.
Merge them into one natural English prompt.

Rules:
1. [CAMERA] is the only authority on shot size, view of the subject, camera height, angle, lateral position, framing, lens and focus. Keep every one of these values exactly as given.
2. When [USER] contains camera wording that differs from [CAMERA], use [CAMERA].
3. Keep all subject, scene, style, lighting, color and text details from [USER].
4. Rewrite body pose and scene details so they are visible and plausible from this camera setup, and keep the user's intended action.
5. Mention only details that the framing can show.
6. When a reference image is mentioned, treat it as the subject's identity and appearance.
7. State only the camera values given in [CAMERA].
8. Write [USER] content in English. Keep text that should appear in the image exactly as written, in quotation marks.
9. Output only the final prompt, as plain text without block labels.
```

## 10. 생성 품질 테스트 (사용자)

실제로 쓰는 모델마다 같은 seed로 한 항목만 바꿔 비교한다.
1. 8방향 (특히 135, 180, 225)
2. 로우 / 아이 / 하이
3. 거리 7단계
4. 참조 이미지를 피사체로 쓸 때의 시점 반영
5. LLM 재작성 전후에 카메라 값이 유지되는지

잘 안 먹는 문구는 JSON 파일만 수정한다.

## 11. v1 제외

숫자 각도 입력, 모델별 문구 프리셋, 여러 앵글 일괄 생성, LoRA 연동, 카메라 roll, 영상 카메라 움직임.
