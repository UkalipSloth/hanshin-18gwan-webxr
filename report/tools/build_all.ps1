# 보고서 3종(.docx + .pdf)을 다시 만든다.
# 준비: report\tools 에서 한 번만
#   python -m venv .venv ; .\.venv\Scripts\pip install -r requirements.txt
# 실행: powershell -ExecutionPolicy Bypass -File report\tools\build_all.ps1
# 필요: Windows + Microsoft Word (목차 쪽번호 갱신·PDF 내보내기), 글꼴 '휴먼명조'
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Report = Split-Path -Parent $Tools
$Py = Join-Path $Tools ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { $Py = "python" }
$env:PYTHONUTF8 = "1"
foreach ($pair in @(@("report", "최종보고서"), @("paper", "소논문"), @("plan", "교수설계기획서"))) {
    $docx = Join-Path $Report ($pair[1] + "_초안_v1.docx")
    $pdf = Join-Path $Report ($pair[1] + "_초안_v1.pdf")
    & $Py (Join-Path $Tools ($pair[0] + ".py")) $docx
    if ($LASTEXITCODE -ne 0) { throw "실패: " + $pair[0] }
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx $docx -Pdf $pdf
}
