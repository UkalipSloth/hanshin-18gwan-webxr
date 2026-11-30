# 다른 PC에서 이어서 작업하기

같은 Claude 계정이라도 Claude Code의 **대화 기록과 메모리는 PC마다 따로 저장**됩니다. 그래서 이 프로젝트는 필요한 맥락을 모두 **저장소 안의 파일**로 옮겨 두었습니다. 다른 PC에서는 저장소를 받아 Claude Code로 열기만 하면, `CLAUDE.md`를 통해 같은 맥락에서 이어서 작업할 수 있습니다.

## 1. 저장소 받기

| 저장소 | 용도 | 공개 |
|---|---|---|
| `UkalipSloth/hanshin-18gwan-webxr` | **전체 프로젝트**: Unity, 웹 코드, 마스코트 원본, 보고서·원본 자료, QR | 비공개 |
| `UkalipSloth/hanshin-18gwan-xr` | GitHub Pages 배포본(빌드 결과) | 공개 |
| `UkalipSloth/hanshin-18gwan-webxr-code` | 심사용 코드·문서 (에셋 제외) | 공개 |

같은 경로(`D:\UNITY-HANSHIN-PD`)를 쓰면 문서 속 경로가 그대로 맞습니다.

```powershell
gh auth login
```
```powershell
gh repo clone UkalipSloth/hanshin-18gwan-webxr D:\UNITY-HANSHIN-PD
```

용량은 약 0.5GB입니다. 보고서 원본 자료와 실패작이 포함되어 있습니다.

## 2. 프로그램 설치

| 프로그램 | 버전·비고 | 쓰는 곳 |
|---|---|---|
| Unity Hub + **Unity 6000.3.17f1** | `My project/ProjectSettings/ProjectVersion.txt` 기준 | 장면·에셋 |
| Node.js | 20 이상 | Needle 웹 빌드, 보고서 캡처 도구 |
| Git, GitHub CLI(`gh`) | `gh auth login`으로 로그인 | 저장소·배포 |
| Python | 3.11 이상 | 보고서 생성 |
| Microsoft Word | Windows | 보고서 목차 쪽번호·PDF |
| 한컴오피스(또는 휴먼명조 글꼴) | | 양식 글꼴, 최종 HWP 옮기기 |
| Google Chrome | | 화면 캡처·시연 녹화 |
| ffmpeg | 선택 | 시연 영상 합치기 |
| uv(`uvx`) | 선택 | Unity MCP 서버 |
| Blender | 선택 | 마스코트 리깅 스크립트 |

## 3. 프로젝트 열기

### Unity
1. Unity Hub에서 `D:\UNITY-HANSHIN-PD\My project`를 추가해 엽니다.
   - 첫 실행에는 Library를 새로 만들어서 시간이 걸립니다.
2. Needle 메뉴에서 **Needle 계정에 로그인**합니다. EDU 라이선스이고, 로그인해야 내보내기가 됩니다.
3. 웹 프로젝트 의존성을 설치합니다.
   ```powershell
   cd "D:\UNITY-HANSHIN-PD\My project\Needle\HanshinWebXR"
   ```
   ```powershell
   npm install
   ```
4. 장면을 바꿨다면 메뉴 **Hanshin > Build All Scenes**를 실행합니다.

### 배포
1. 압축 빌드를 만듭니다. Needle 로그인이 필요합니다.
   ```powershell
   npm run build:production
   ```
2. 만들어진 `dist` 폴더의 내용을 배포 저장소(`hanshin-18gwan-xr`) 클론에 복사합니다. 이때 `.nojekyll`은 남겨 둡니다.
3. 배포 저장소에서 커밋하고 푸시합니다.

### 보고서
- 위치: `report/` 폴더
  - 초안 3종(docx·pdf), 단계별 메모(00~06), 그림, 시연 영상
  - `report/sources/`: 학교 양식, 중간보고서, 교수님 피드백, 원본 자료
- 다시 만드는 방법은 `report/tools/README.md`에 있습니다.

```powershell
cd D:\UNITY-HANSHIN-PD\report\tools
```
```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\pip install -r requirements.txt
```
```powershell
npm install
```
```powershell
powershell -ExecutionPolicy Bypass -File build_all.ps1
```

## 4. Claude Code로 열기
1. Claude Code(데스크톱 앱 또는 터미널)에서 **`D:\UNITY-HANSHIN-PD` 폴더를 작업 폴더로** 엽니다.
2. `CLAUDE.md`가 자동으로 읽힙니다. 첫 메시지는 이렇게 시작하면 됩니다.
   > "CLAUDE.md와 docs/작업_인계_요약.md를 읽고 이어서 하자"
3. Unity를 Claude가 직접 다루게 하려면 다음을 확인합니다.
   - Unity 프로젝트에 **MCP for Unity** 패키지(`com.coplaydev.unity-mcp`)가 들어 있습니다(`Packages/manifest.json`).
   - 저장소 루트의 `.mcp.json`이 `UnityMCP` 서버를 등록합니다. 처음 열 때 Claude Code가 사용 여부를 물으면 허용하세요.
   - `uvx`가 필요합니다. uv를 설치하면 함께 들어옵니다.
   - Unity를 켠 뒤 메뉴 Window > MCP for Unity에서 서버 연결 상태를 확인합니다.
4. 데스크톱 앱의 권한 설정이나 연결한 서비스(커넥터)는 PC마다 다시 정해야 할 수 있습니다.

## 5. PC 사이에서 작업을 주고받는 규칙
- **작업을 시작하기 전에** 받아 옵니다.
  ```powershell
  git pull
  ```
- **작업을 끝낸 뒤에는** 커밋하고 올립니다.
  ```powershell
  git push
  ```
- 두 PC에서 같은 파일을 동시에 고치지 않습니다. 특히 Unity 장면과 보고서 docx가 그렇습니다.
- 보고서는 docx를 직접 고치지 말고 `report/tools/*.py`를 고친 뒤 다시 생성합니다. 그래야 두 PC의 결과가 같습니다.
- 바탕화면의 `D:\Desktop\PD학기제 2026-2\` 폴더는 이전 작업 위치입니다. **앞으로는 저장소의 `report/`를 기준으로 합니다.**
