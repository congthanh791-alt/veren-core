$ErrorActionPreference = "Continue"

$logPath = "E:\AI\_governance\reports\startup-mesh-sync.log"
$logDir  = Split-Path $logPath -Parent
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }

$startTs = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$lines = @("[$startTs] Starting background Agent Mesh startup sync...")

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\AI\_governance\sync-agent-mesh.ps1" *>&1 | Out-Null
$syncExit = $LASTEXITCODE
$lines += "sync-agent-mesh.ps1 exitCode=$syncExit"

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\AI\_governance\sync-agent-mesh.ps1" -Verify *>&1 | Out-Null
$verifyExit = $LASTEXITCODE
$lines += "sync-agent-mesh.ps1 -Verify exitCode=$verifyExit"

$nodeCmd = Get-Command node -ErrorAction SilentlyContinue
if ($nodeCmd) {
    & $nodeCmd.Source "E:\AI\03_projects\agy-model-router\scripts\mesh-quota.mjs" dashboard --no-open *>&1 | Out-Null
    $dashExit = $LASTEXITCODE
    $lines += "mesh-quota.mjs dashboard --no-open exitCode=$dashExit"
} else {
    $dashExit = 1
    $lines += "node.exe not found; skipped dashboard refresh"
}

$trayScript = "E:\AI\03_projects\agy-model-router\scripts\mesh-tray.ps1"
if (Test-Path -LiteralPath $trayScript) {
    $trayRunning = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like "*mesh-tray.ps1*" }
    if ($trayRunning) {
        $lines += "mesh-tray already running"
    } else {
        Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$trayScript`" -Port 4789" -WindowStyle Hidden
        $lines += "mesh-tray started"
    }
} else {
    $lines += "mesh-tray.ps1 not found"
}

$endTs = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$lines += "[$endTs] Completed."

[IO.File]::WriteAllText($logPath, ($lines -join "`r`n") + "`r`n", [System.Text.UTF8Encoding]::new($false))

if ($syncExit -ne 0 -or $verifyExit -ne 0 -or $dashExit -ne 0) {
    exit 1
}
exit 0
