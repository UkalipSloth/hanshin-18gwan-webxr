# 최종보고서 HWPX 만들기: 학교 양식(.hwp)을 복사해 그 복사본에 보고서 내용을 넣는다.
#   1) 양식 .hwp → HWPX로 복사
#   2) 표지는 그대로, 인적사항·지도교수 확인 칸만 채우고, '작성 지침'과 견본 쪽은 지움 (hwpx_fill.py)
#   3) 본문만 담은 docx(목차부터 부록까지)를 양식 뒤에 넣고, 본문 구역의 여백·머리말·꼬리말을 양식과 같게 (hwpx_margin.py)
#   4) 한글 기준 쪽번호로 목차를 고치고 목차 구역 쪽번호를 i, ii…로 (hwpx_toc.py)
#   5) 한글로 다시 저장 → report\최종보고서_v1.hwpx, 확인용 PDF
# 필요: Windows + 한컴오피스 한글(자동화 개체 HWPFrame.HwpObject), Microsoft Word, 휴먼명조
# 실행: powershell -ExecutionPolicy Bypass -File report\tools\build_hwpx.ps1
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Report = Split-Path -Parent $Tools
$B = Join-Path $Tools "build"; New-Item -ItemType Directory -Force $B | Out-Null
$Py = Join-Path $Tools ".venv\Scripts\python.exe"; if (-not (Test-Path $Py)) { $Py = "python" }
$env:PYTHONUTF8 = "1"
$Tpl = Join-Path $Report "sources\[서식 2] 2026-2학기 PD학기제 최종보고서(장기).hwp"
$Run = Join-Path $Tools "hwp_run.ps1"
$OutHwpx = Join-Path $Report "최종보고서_v1.hwpx"
$OutPdf = Join-Path $Report "최종보고서_v1_hwpx확인용.pdf"

"[1/6] 본문 docx (양식의 표지·인적사항·확인 쪽을 쓰므로 본문만)"
$env:HX_BODY_ONLY = "1"
& $Py (Join-Path $Tools "report.py") "$B\본문.docx"; if ($LASTEXITCODE -ne 0) { throw "본문 docx 실패" }
$env:HX_BODY_ONLY = ""
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx "$B\본문.docx" -Pdf "$B\본문.pdf"

"[2/6] 양식 복사"
& $Run -Mode convert -In $Tpl -Out "$B\1_양식복사.hwpx" -Format HWPX
"[3/6] 양식 칸 채우기"
& $Py (Join-Path $Tools "hwpx_fill.py") "$B\1_양식복사.hwpx" "$B\2_양식채움.hwpx"; if ($LASTEXITCODE -ne 0) { throw "양식 채우기 실패" }
"[4/6] 양식 뒤에 본문 넣기"
& $Run -Mode append -In "$B\2_양식채움.hwpx" -Out "$B\3_본문합침.hwpx" -Docx "$B\본문.docx" -TimeoutSec 400
& $Py (Join-Path $Tools "hwpx_margin.py") "$B\3_본문합침.hwpx" "$B\3_여백.hwpx"; if ($LASTEXITCODE -ne 0) { throw "여백 맞추기 실패" }
& $Run -Mode convert -In "$B\3_여백.hwpx" -Out "$B\3_본문합침.hwpx" -Format HWPX -TimeoutSec 400   # 한글로 다시 저장해 쪽을 다시 나눔
& $Run -Mode convert -In "$B\3_본문합침.hwpx" -Out "$B\3_본문합침.pdf" -Format PDF -TimeoutSec 400
"[5/6] 목차 쪽번호"
& $Py (Join-Path $Tools "hwpx_toc.py") "$B\3_본문합침.hwpx" "$B\3_본문합침.pdf" "$B\4_목차.hwpx"; if ($LASTEXITCODE -ne 0) { throw "목차 고치기 실패" }
"[6/6] 한글로 다시 저장하고 확인"
& $Run -Mode convert -In "$B\4_목차.hwpx" -Out $OutHwpx -Format HWPX -TimeoutSec 400
& $Run -Mode convert -In $OutHwpx -Out $OutPdf -Format PDF -TimeoutSec 400 -Strict   # 최종본은 경고 없이 열려야 함
& $Py (Join-Path $Tools "hwpx_toc.py") $OutHwpx $OutPdf "$B\확인.hwpx" --check; if ($LASTEXITCODE -ne 0) { throw "목차 쪽번호 불일치" }
"완료: $OutHwpx"
