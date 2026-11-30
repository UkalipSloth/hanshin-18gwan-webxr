# 보고서 생성 도구

보고서 3종(최종보고서·소논문·교수설계 기획서)은 이 폴더의 파이썬 스크립트로 만듭니다. 문장을 고칠 때는 docx를 직접 고치지 말고 스크립트를 고친 뒤 다시 생성하세요.

| 파일 | 역할 |
|---|---|
| `docbuild.py` | 양식 규격 적용: A4, 여백 위20·아래15·좌우25mm, 휴먼명조, 큰제목 16·중간 14·본문 12·표 11pt, 줄간격 160% |
| `report.py` / `paper.py` / `plan.py` | 세 문서의 본문 |
| `wordfix.ps1` | Word로 목차·표 목차·그림 목차의 쪽번호를 채우고 PDF로 내보냄 |
| `build_all.ps1` | 세 문서를 한 번에 생성 |
| `diagrams.html` + `diag.mjs` | 도식 6종 원본 → `../figures/diag/*.png` |
| `shoot.mjs` | 앱 화면 캡처. 로컬 개발 서버 `http://localhost:3000` 기준 |
| `design.mjs` | 배포 사이트에서 '이 탐험의 설계' 화면만 다시 캡처 |
| `record.mjs` | 배포 사이트를 자동으로 플레이하며 웹 시연 영상 프레임을 녹화 |
| `sheet.py` / `render.py` | 이미지 미리보기 시트, PDF 쪽 렌더 |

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

## 도식·영상
- 도식 다시 그리기:
  ```powershell
  node diag.mjs (Resolve-Path diagrams.html) ..\figures\diag
  ```
- Chrome 위치가 기본 경로가 아니면 환경 변수 `CHROME_PATH`로 지정합니다.
- 웹 시연 영상은 두 단계로 만듭니다.
  1. 프레임 녹화: `node record.mjs <프레임폴더>`
  2. ffmpeg로 합치기: 방법은 `../시연영상/`의 결과물과 `docs/CHANGELOG.md`의 v6.1 항목을 참고
