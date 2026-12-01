# hwp_com.ps1을 별도 프로세스로 돌리고, 제한 시간 안에 끝나지 않으면
# 이 실행이 띄운 한글 자동화 프로세스만 정리한다(사용자가 연 한글 창은 건드리지 않음).
param([string]$Mode, [string]$In, [string]$Out, [string]$Format = "HWPX", [string]$Docx = "", [int]$TimeoutSec = 240, [switch]$Strict)
$ErrorActionPreference = "Stop"
$Tools = Split-Path -Parent $MyInvocation.MyCommand.Path
$before = @(Get-CimInstance Win32_Process -Filter "Name='Hwp.exe'" | ForEach-Object { $_.ProcessId })
$args2 = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$Tools\hwp_com.ps1`"", "-Mode", $Mode, "-In", "`"$In`"", "-Out", "`"$Out`"", "-Format", $Format)
if ($Docx) { $args2 += @("-Docx", "`"$Docx`"") }
if ($Strict) { $args2 += "-Strict" }
$p = Start-Process powershell -ArgumentList $args2 -PassThru -NoNewWindow
$null = $p.Handle  # 핸들을 잡아 두어야 끝난 뒤 ExitCode를 읽을 수 있음
if (-not $p.WaitForExit($TimeoutSec * 1000)) {
    $p.Kill()
    Get-CimInstance Win32_Process -Filter "Name='Hwp.exe'" |
        Where-Object { $before -notcontains $_.ProcessId -and $_.CommandLine -match "-Automation" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    throw "한글 작업이 $TimeoutSec 초 안에 끝나지 않음: $Mode $In"
}
if ($p.ExitCode -ne 0) { throw "한글 작업 실패: $Mode $In" }
