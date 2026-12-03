# 한컴(뷰어 포함) 자동화 개체로 HWP/HWPX 파일을 다룬다. build_hwpx.ps1에서 부른다.
#   convert : 원본을 다른 형식으로 저장 (-In, -Out, -Format HWPX|PDF)
#   -Strict : 메시지 창 자동 응답을 끔(최종본이 경고 없이 열리는지 확인할 때)
#   append  : -In 문서 끝에 -Docx 내용을 넣고 -Out(HWPX)으로 저장
param([string]$Mode, [string]$In, [string]$Out, [string]$Format = "HWPX", [string]$Docx = "", [switch]$Strict)
$ErrorActionPreference = "Stop"
$h = New-Object -ComObject HWPFrame.HwpObject
try {
    # 보안모듈: HKCU\Software\HNC\HwpAutomation\Modules 에 이름=DLL 전체 경로로 등록된 것을 쓴다(파일 접근 승인 창이 뜨지 않게).
    # 한컴 예제 DLL 이름은 FilePathCheckerModuleExample. 예전 이름(FilePathCheckerModule)도 함께 시도한다.
    $mods = Get-ItemProperty "HKCU:\Software\HNC\HwpAutomation\Modules" -ErrorAction SilentlyContinue
    $modName = if ($mods -and $mods.FilePathCheckerModuleExample) { "FilePathCheckerModuleExample" } else { "FilePathCheckerModule" }
    $null = $h.RegisterModule("FilePathCheckDLL", $modName)
    if (-not $Strict) { $null = $h.SetMessageBoxMode(0x2FFF1) }  # 메시지 창이 뜨면 자동으로 확인/예를 눌러 멈추지 않게
    $fmt = if ($In.ToLower().EndsWith(".hwpx")) { "HWPX" } else { "HWP" }
    if (-not $h.Open($In, $fmt, "forceopen:true")) { throw "열기 실패: $In" }
    if ($Mode -eq "append") {
        $null = $h.Run("MoveDocEnd")
        $a = $h.CreateAction("InsertFile"); $s = $a.CreateSet(); $a.GetDefault($s)
        $s.SetItem("FileName", $Docx)
        $s.SetItem("KeepSection", 1); $s.SetItem("KeepCharshape", 1); $s.SetItem("KeepParashape", 1); $s.SetItem("KeepStyle", 1)
        if (-not $a.Execute($s)) { throw "본문 넣기 실패: $Docx" }
        $Format = "HWPX"
    }
    if (-not $h.SaveAs($Out, $Format, "")) { throw "저장 실패: $Out" }
    "저장: $Out (쪽 수 " + $h.PageCount + ")"
} finally {
    $h.Clear(1); $h.Quit()
}
