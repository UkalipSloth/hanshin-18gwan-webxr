# 최종보고서 v2 HWPX 제출본 만들기
#  1) report_v2.py → Word 원고(build_v2.ps1)
#  2) hwpx_build.py: [서식 2] 양식 복사본에 원고를 옮김(1차, 목차 쪽번호는 Word 기준)
#  3) 한글로 PDF를 그려 hwpx_pages.py로 각 목차 항목의 실제 쪽을 찾음
#  4) 그 쪽번호로 다시 만들고(2차) 다시 그려서 쪽번호가 바뀌지 않았는지 확인
# 결과: report/2026-2학기 PD학기제_최종보고서(정지원, 박주호).hwpx (제출본), 같은 이름_확인용.pdf (한글이 그린 PDF)
param([switch]$SkipWord)
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$Report = Split-Path -Parent $Tools
$Build = Join-Path $Tools "build"
$Py = Join-Path $Tools ".venv\Scripts\python.exe"
$Form = Join-Path $Report "sources\[HWPX] 2026-2학기 PD학기제 최종보고서(장기).hwpx"
$Docx = Join-Path $Report "최종보고서_v2_초안.docx"
$OutHwpx = Join-Path $Report "2026-2학기 PD학기제_최종보고서(정지원, 박주호).hwpx"   # 제출 파일명(사용자 지정 12.3.)
$OutPdf = Join-Path $Report "2026-2학기 PD학기제_최종보고서(정지원, 박주호)_확인용.pdf"
$env:PYTHONIOENCODING = "utf-8"
New-Item -ItemType Directory -Force $Build | Out-Null

if (-not $SkipWord) { & (Join-Path $Tools "build_v2.ps1") }

function Render($hwpx, $pdf) {
    & powershell -ExecutionPolicy Bypass -File (Join-Path $Tools "hwp_run.ps1") -Mode convert -In $hwpx -Out $pdf -Format PDF -TimeoutSec 300
    if ($LASTEXITCODE -ne 0) { throw "한글 PDF 변환 실패: $hwpx" }
}

$p1 = Join-Path $Build "v2_pass1.hwpx"; $p1pdf = Join-Path $Build "v2_pass1.pdf"; $j1 = Join-Path $Build "v2_pages.json"
& $Py -I (Join-Path $Tools "hwpx_build.py") $Form $Docx $p1
Render $p1 $p1pdf
& $Py -I (Join-Path $Tools "hwpx_pages.py") $Docx $p1pdf $j1

$p2pdf = Join-Path $Build "v2_pass2.pdf"; $j2 = Join-Path $Build "v2_pages2.json"
& $Py -I (Join-Path $Tools "hwpx_build.py") $Form $Docx $OutHwpx $j1
Render $OutHwpx $p2pdf
& $Py -I (Join-Path $Tools "hwpx_pages.py") $Docx $p2pdf $j2
$a = Get-Content $j1 -Raw -Encoding UTF8; $b = Get-Content $j2 -Raw -Encoding UTF8
if ($a -ne $b) { Write-Warning "2차 변환 뒤 쪽번호가 달라짐: $j1 과 $j2 를 비교할 것" } else { Write-Output "목차 쪽번호 확인: 1차·2차 같음" }
Copy-Item $p2pdf $OutPdf -Force
Write-Output "완료: $OutHwpx / $OutPdf"
