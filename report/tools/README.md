# 보고서 생성 도구

보고서(학교 제출은 최종보고서 하나, 소논문·기획서 초안은 보관용)는 이 폴더의 파이썬 스크립트로 만듭니다. 문장을 고칠 때는 docx를 직접 고치지 말고 스크립트를 고친 뒤 다시 생성하세요.

| 파일 | 역할 |
|---|---|
| `docbuild.py` | 양식 규격 적용: A4, 여백 위20·아래15·좌우25mm, 휴먼명조, 큰제목 16·중간 14·본문 12·표 11pt, 줄간격 160% |
| `report.py` / `paper.py` / `plan.py` | 세 문서의 본문 |
| `wordfix.ps1` | Word로 목차·표 목차·그림 목차의 쪽번호를 채우고 PDF로 내보냄 |
| `build_all.ps1` | 제출본 `../최종보고서_v1.docx`/`.pdf` 생성 (`-All`: 보관용 소논문·기획서도) |
| `form_front.py` | 앞쪽 3장(표지·인적사항·지도교수 확인)을 학교 양식과 똑같이 |
| `diagrams.html` + `diag.mjs` | 도식 6종 원본 → `../figures/diag/*.png` |
| `shoot.mjs` | 앱 화면 캡처. 로컬 개발 서버 `http://localhost:3000` 기준 |
| `design.mjs` | 배포 사이트에서 '이 탐험의 설계' 화면만 다시 캡처 |
| `record.mjs` | 배포 사이트를 자동으로 플레이하며 웹 시연 영상 프레임을 녹화 |
| `sheet.py` / `render.py` | 이미지 미리보기 시트, PDF 쪽 렌더 |
| `build_hwpx.ps1` | (보관) 최종보고서 HWPX: 학교 양식 .hwp를 복사해 그 복사본에 본문을 넣음 → `../최종보고서_v1.hwpx` |
| `hwpx_fill.py` | 양식 복사본의 인적사항·지도교수 확인 칸 채우기, 작성 지침·견본 쪽 지우기 |
| `hwpx_toc.py` | 한글에서 다시 나뉜 쪽에 맞춰 목차 쪽번호를 고치고, 목차 구역을 i, ii…로 |
| `hwp_com.ps1` / `hwp_run.ps1` | 한글 자동화(열기·본문 넣기·저장), 제한 시간과 메시지 창 자동 응답 |
| `qr_plan_photos.py` | 문 사진에 인쇄용 QR을 합성한 부착 계획 사진 |
| `agenda.py` | 교수님 면담 목차 md → HTML (PDF는 Edge 헤드리스 인쇄) |

## 처음 한 번 준비
아래 명령은 PowerShell에서 이 폴더(`report\tools`)를 기준으로 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
npm install
```

## 문서 다시 만들기
```powershell
powershell -ExecutionPolicy Bypass -File build_all.ps1
```
- Windows와 Microsoft Word가 필요합니다. 목차 쪽번호와 PDF를 만들 때 씁니다.
- `휴먼명조` 글꼴이 설치되어 있어야 합니다. 한컴오피스를 설치하면 함께 들어옵니다.

### (보관) HWPX 만들기
> 한글이 열 때마다 접근 허용 창을 띄워 12.1.부터 쓰지 않습니다. 제출본은 `build_all.ps1`의 Word 파일입니다.
```powershell
powershell -ExecutionPolicy Bypass -File build_hwpx.ps1
```
- 한컴오피스 한글(2020에서 확인)과 Word가 필요합니다. 중간 파일은 `build\`(커밋 안 함)에 생깁니다.
- 표지·인적사항·지도교수 확인 쪽은 양식의 것을 그대로 쓰고 칸만 채웁니다. 본문은 `report.py`를 `HX_BODY_ONLY=1`로 돌린 docx입니다.
- 마지막에 최종본을 메시지 창 자동 응답 없이 다시 열어 보고, 목차 쪽번호가 실제 쪽과 모두 같은지 확인합니다.
- 한글은 줄간격 160%를 워드보다 촘촘하게 계산하므로 쪽 수가 워드판보다 적습니다.

## 도식·영상
- 도식 다시 그리기:
  ```powershell
  node diag.mjs (Resolve-Path diagrams.html) ..\figures\diag
  ```
- Chrome 위치가 기본 경로가 아니면 환경 변수 `CHROME_PATH`로 지정합니다.
- 웹 시연 영상은 두 단계로 만듭니다.
  1. 프레임 녹화: `node record.mjs <프레임폴더>`
  2. ffmpeg로 합치기: 방법은 `../시연영상/`의 결과물과 `docs/CHANGELOG.md`의 v6.1 항목을 참고
