# 최종보고서(.docx + .pdf)를 다시 만든다. 앞쪽 3장은 학교 양식과 같게(form_front.py), 여백은 한글 양식 기준.
# 준비: report\tools 에서 한 번만
#   python -m venv .venv ; .\.venv\Scripts\pip install -r requirements.txt
# 실행: powershell -ExecutionPolicy Bypass -File report\tools\build_all.ps1
# 필요: Windows + Microsoft Word (목차 쪽번호 갱신·PDF 내보내기), 글꼴 '휴먼명조'
param([switch]$All)
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Report = Split-Path -Parent $Tools
$Py = Join-Path $Tools ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { $Py = "python" }
$env:PYTHONUTF8 = "1"
# 기본: 제출본 최종보고서만 만든다 → report\최종보고서_v1.docx / .pdf
# -All: 보관용 소논문·교수설계 기획서 초안도 함께 다시 만든다
$jobs = @(,@("report", "최종보고서_v1"))
if ($All) { $jobs += ,@("paper", "소논문_초안_v1"); $jobs += ,@("plan", "교수설계기획서_초안_v1") }
foreach ($pair in $jobs) {
    $docx = Join-Path $Report ($pair[1] + ".docx")
    $pdf = Join-Path $Report ($pair[1] + ".pdf")
    & $Py (Join-Path $Tools ($pair[0] + ".py")) $docx
    if ($LASTEXITCODE -ne 0) { throw "실패: " + $pair[0] }
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx $docx -Pdf $pdf
    if (-not (Test-Path $pdf)) {   # 가끔 PDF 내보내기가 조용히 실패해서 한 번 더 시도
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Tools "wordfix.ps1") -Docx $docx -Pdf $pdf
        if (-not (Test-Path $pdf)) { throw "PDF 내보내기 실패: $pdf" }
    }
}
