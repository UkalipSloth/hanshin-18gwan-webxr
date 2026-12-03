# Word가 나눈 쪽을 문단마다 기록한다(HWPX에서 같은 자리에 쪽 나눔을 넣어 목차 쪽번호를 맞추기 위함).
# 사용: powershell -ExecutionPolicy Bypass -File word_pages.ps1 -Docx <파일.docx> -Out <pages.txt>
# 출력: 한 줄에 문단 하나, "시작쪽(실제 쪽 순서)". 문서 순서(표 안 문단 포함)는 python-docx의 w:p 순서와 같다.
param([string]$Docx, [string]$Out)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $true)
    $doc.Repaginate()
    $sb = New-Object System.Text.StringBuilder
    $n = $doc.Paragraphs.Count
    for ($i = 1; $i -le $n; $i++) {
        $r = $doc.Paragraphs.Item($i).Range
        $st = $doc.Range($r.Start, $r.Start)
        [void]$sb.AppendLine([string]$st.Information(3))   # wdActiveEndPageNumber: 문서 처음부터 센 실제 쪽
    }
    [System.IO.File]::WriteAllText($Out, $sb.ToString())
    Write-Output "paragraphs=$n pages=$($doc.ComputeStatistics(2))"
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
