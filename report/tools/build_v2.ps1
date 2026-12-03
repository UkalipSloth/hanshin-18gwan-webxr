# 최종보고서 v2 초안(.docx + .pdf)을 새 파일로 만든다. v1 파일(최종보고서_v1.*)은 건드리지 않는다.
# 실행: powershell -ExecutionPolicy Bypass -File report\tools\build_v2.ps1
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Report = Split-Path -Parent $Tools
$Py = Join-Path $Tools ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { $Py = "python" }
$env:PYTHONUTF8 = "1"
$docx = Join-Path $Report "최종보고서_v2_초안.docx"
$pdf = Join-Path $Report "최종보고서_v2_초안.pdf"
& $Py (Join-Path $Tools "report_v2.py") $docx
if ($LASTEXITCODE -ne 0) { throw "실패: report_v2.py" }
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx $docx -Pdf $pdf
if (-not (Test-Path $pdf)) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx $docx -Pdf $pdf
    if (-not (Test-Path $pdf)) { throw "PDF 내보내기 실패: $pdf" }
}
