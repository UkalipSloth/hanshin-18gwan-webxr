# 한신대 18관(장준하통일관) WebXR 역사 추리 게임

- **새 대화나 다른 PC에서 시작할 때 가장 먼저 읽을 것: `docs/작업_인계_요약.md`**
  - 지금 상태, 정해진 결정, 남은 일, 사용자 선호가 정리되어 있음
- 다른 PC 설치 방법: `docs/다른PC_이어서_작업하기.md`
- 개발 가이드: `README_한신WebXR.md`
- 개발 기록
  - `docs/CHANGELOG.md`: 날짜별 변경 이력, 기획 버전 v0~v7
  - `docs/실패와_전환_기록.md`: 트러블슈팅
  - `docs/의사결정_기록.md`: 왜 그렇게 정했는지
  - `docs/교수설계_근거.md`
  - `docs/생성형AI_활용기록.md`
- 보고서: `report/`
  - 초안 3종, 단계별 메모 00~06, 그림, 시연 영상
  - 원본 자료: `report/sources/`
  - 생성 도구: `report/tools/` — docx를 직접 고치지 말고 스크립트를 고친 뒤 `build_all.ps1`로 다시 만들 것
- 바탕화면 `D:\Desktop\PD학기제 2026-2\`는 이전 작업 위치. 앞으로는 저장소의 `report/`가 기준이다.
- 작업 시작 전에 `git pull`, 끝나면 커밋하고 `git push`. PC 여러 대에서 같은 저장소로 작업한다.
- 숫자 기준 (문서끼리 반드시 일치시킬 것)
  - 스테이지 5, QR 11(진짜 5·가짜 6), 씬 7, 마스코트 3, 유품 2
  - Mixamo 동작 21, 실기기 문제 14건(필수 4·권장 10)
  - 미채택 Tripo 결과 30건, 엔딩 약 24.0MB → 4.6MB
- 공개 저장소 `hanshin-18gwan-webxr-code`
  - 코드·문서만 넣는다. Mixamo 원본 FBX와 마스코트 원본은 넣지 않는다.

## 마스코트 3D 에셋 (한신대 호랑이)
- 에셋과 작업 요약: `한신대 마스코트/mascot_tiger_handoff/HANDOFF.md`
- 대화 전체 기록: `한신대 마스코트/mascot_tiger_handoff/CHAT_LOG.md`
- 마스코트 관련 작업 전에 위 두 파일을 먼저 읽을 것.
- 메인 에셋: `mascot_tiger_handoff/assets/Tiger_Rigged.fbx`
  - 뼈 24, 파츠 7, 동작 Idle/Wave/Walk/Talk, 텍스처 내장
  - 게임의 `Assets/Hanshin/Models/Hankku/Hankku.fbx`와 같은 파일
- 디자인 규칙
  - 머리 앞~옆면 = H(위) + S(아래)의 "HS" 물결, 뒷면 = 호랑이 줄무늬 5줄
  - 보라 #7C56D8, 남색 #12114F
  - 과잠: 남색 몸판, 흰 소매, H 와펜
- 공식 시안: `mascot_tiger_handoff/assets/reference/tiger_turnaround.png`
  - 텍스처를 고칠 때는 반드시 이 시안과 렌더를 나란히 놓고 비교할 것.
- Mixamo에는 `Tiger_ForMixamo.fbx`(뼈 없음)를 올릴 것.
  - 리깅된 FBX를 올리면 "unable to map your existing skeleton" 오류가 난다.
