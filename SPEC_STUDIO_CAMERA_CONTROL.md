# 명세: STUDIO_ONE 이미지 노드 전체에 Camera Control 켜기/끄기 추가

작성: ComfyUI-TJ_NODE 세션, 2026-12-04. 요청자: 사용자(TJ). 구현은 STUDIO_ONE 저장소에서 합니다.

## 1. 요구사항 (사용자 요청 그대로)
- 모든 이미지 노드에 카메라 컨트롤 켜기/끄기 기능을 추가한다.
- 켜져 있으면 **프롬프트 쓰기(LLM 작성/향상) 기능**과 **프롬프트를 그대로 전송(생성)** 하는 경우 모두 카메라 정보가 프롬프트에 함께 전달된다.
- 꺼져 있으면 지금과 완전히 같아야 한다 (기본값: 꺼짐).

## 2. 대상 (STUDIO_ONE에서 실제 목록 확인 필요)
Anima, Flux2 Klein, Krea2, Z-Image Turbo, SDXL, Qwen Image 2.1, Qwen Edit 2511, Vertex/ITDA의 이미지 생성 모드. 영상·음악 노드는 제외.

## 3. 코어에서 가져다 쓸 것 (ComfyUI-TJ_NODE)
문구 조립은 Python 한 곳(`nodes/utility/camera_panel.py`)에서만 합니다. STUDIO_ONE에서 문구를 다시 만들지 마세요.

`POST /tj/camera/preview`
```json
요청: {"state": {...}, "reference": false, "base_prompt": ""}
응답: {"ok": true, "camera_prompt": "...", "full_prompt": "...", "state": {...정규화된 값}}
```
- `reference`: 입력/참조 이미지가 있으면 true. camera_prompt 앞에 "참조 이미지의 피사체" 문장이 붙고, 피사체 방향(subject_heading)은 무시됩니다.
- `full_prompt` = base_prompt + 빈 줄 + camera_prompt.
- 문구 데이터: `nodes/utility/data/camera_phrases.json`.
- 라우트가 없으면(코어가 구버전) 토글을 비활성화하고 툴팁으로 알려 주세요.

state 형식(기본값):
```json
{"version":1,"azimuth":0,"subject_heading":0,"height":"standing","angle":"eye",
 "lateral":"center","distance":"waist","frame_pos":"none","lens":"50","focus":"none"}
```
- azimuth, subject_heading: 0~315, 45 단위
- height: ground, waist, seated, standing, above, overhead
- angle: low, eye, high (허용 조합: ground=low/eye, waist·seated·standing=eye/low/high, above=high/eye, overhead=high)
- lateral: center, left, right, shoulder
- distance: ecu, cu, mcu, waist, knee, full, wide (wide에서는 focus "eyes" 불가)
- frame_pos: none, left, center, right
- lens: none, 24, 35, 50, 85, 135
- focus: none, eyes, subject, deep

잘못된 값은 서버가 기본값으로 바꿉니다.

## 4. UI
- 토글 1개(켜기/끄기, 기본 꺼짐) + 켰을 때만 보이는/열리는 카메라 패널.
- **디자인은 STUDIO_ONE의 ANGLE 패널(`web/qwen2511/ui_angle_qe.js`)과 똑같이 만드세요(새 디자인 금지).** 값 연결 참고: `web/tj_camera_panel.js` (같은 3D 장면 + H/V/Z·추가 드롭다운). 이 파일은 노드 전용이라 export가 없으니, 필요한 부분을 `web/shared/`로 옮겨 재작성하거나, 코어 쪽에서 export가 필요하면 요청해 주세요.
- UI 언어는 STUDIO_ONE의 기존 한/영 설정을 따릅니다. 카메라 프롬프트 자체는 항상 영어.
- 토글 상태와 state는 노드(워크플로우)에 저장되어 새로고침 후에도 유지.

## 5. 전송 규칙 (켜져 있을 때)
1. 생성(프롬프트 직접 전송): 최종 positive = 사용자 프롬프트 + `\n\n` + camera_prompt. 화면의 프롬프트 입력창 내용은 바꾸지 않습니다. negative에는 넣지 않습니다.
2. 프롬프트 쓰기/향상: LLM에 보내는 사용자 메시지 = 사용자 프롬프트 + `\n\n` + camera_prompt. 선택한 프롬프트 형식과 상관없이 항상 같이 보냅니다.
3. **중복 방지:** LLM이 쓴 결과에는 이미 카메라 내용이 녹아 있습니다. 그 결과를 그대로 생성에 보낼 때 camera_prompt가 한 번 더 붙지 않게 처리해 주세요 (예: 향상 결과에 "camera applied" 표시를 두고, 사용자가 카메라 설정을 바꾸면 해제). 처리 방식이 애매하면 사용자에게 확인.
4. 이중 언어(번역) 흐름이 있는 노드는 번역 후의 영어 프롬프트 뒤에 camera_prompt를 붙입니다 (번역 대상에서 제외).
5. 갤러리/메타데이터에는 실제 전송한 최종 프롬프트와 camera state를 남기면 좋습니다.
6. 배치·큐·폴더 순차 실행에도 같은 규칙 적용.

`TJ_CustomLLM`(LLM (TJ)) 노드를 그래프에 쓰는 경로라면 새 링크 입력 `camera_info`에 camera_prompt를 넣어도 같은 동작입니다.

## 6. 주의
- Qwen Edit 2511은 이미 ANGLE 패널(`web/qwen2511/ui_angle_qe.js`)이 있고 LoRA용 각도 문구를 씁니다. 두 기능이 동시에 켜지면 지시가 충돌하므로, 어떻게 할지(상호 배타 등) 사용자 확인이 필요합니다.
- 카메라 문구는 글로 전달하는 것이라 모델이 각도를 정확히 따른다는 보장은 없습니다.
- 코어의 Camera Control은 **v2.32.0으로 릴리즈**됐습니다. STUDIO_ONE의 이 기능은 코어 v2.32.0 이상이 필요합니다.

## 7. 확인 항목
- 토글 꺼짐: 전송 프롬프트가 기존과 동일.
- 켜짐 + 직접 생성 / 향상 후 생성: camera_prompt가 정확히 한 번 반영.
- 참조 이미지 있음/없음에 따른 reference 값.
- 새로고침 후 상태 유지.
