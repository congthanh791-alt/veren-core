$ErrorActionPreference = "Continue"

$MeshScript = "E:\AI\03_projects\agy-model-router\scripts\mesh-quota.mjs"
$DateStr = Get-Date -Format "yyyy-MM-dd"
$NowStr  = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$ReportPath = "E:\AI\_governance\reports\survival-daily-$DateStr.md"

# 1. Verify 14/14 shared skills
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\AI\_governance\sync-agent-mesh.ps1" -Verify *>&1 | Out-Null
$skillsOk = ($LASTEXITCODE -eq 0)

# 2. Ensure Loopback Server 127.0.0.1:4789 is alive
$serverOk = $false
try {
    $h = Invoke-RestMethod -Uri "http://127.0.0.1:4789/health" -TimeoutSec 2
    $serverOk = [bool]$h.ok
} catch {}

if (-not $serverOk) {
    $nodeCmd = Get-Command node -ErrorAction SilentlyContinue
    if ($nodeCmd) {
        Start-Process -FilePath $nodeCmd.Source -ArgumentList "`"$MeshScript`" serve --port 4789" -WindowStyle Hidden
        Start-Sleep -Seconds 1
        try {
            $h2 = Invoke-RestMethod -Uri "http://127.0.0.1:4789/health" -TimeoutSec 2
            $serverOk = [bool]$h2.ok
        } catch {}
    }
}

# 3. Collect live snapshot + routing (0 cloud tokens)
$rawSnap = (& node $MeshScript json) -join "`n"
$snap = $null
if ($LASTEXITCODE -eq 0 -and $rawSnap) {
    $snap = $rawSnap | ConvertFrom-Json
}

$rawRoute = (& node $MeshScript route all --json) -join "`n"
$routeObj = $null
if ($LASTEXITCODE -eq 0 -and $rawRoute) {
    $routeObj = $rawRoute | ConvertFrom-Json
}

# 4. Refresh static dashboard fallback
& node $MeshScript dashboard --no-open *>&1 | Out-Null

# 5. Check overdue resetAt timestamps
$resetAlerts = @()
if ($snap) {
    foreach ($pName in @("deepseek", "codex", "claude")) {
        $p = $snap.$pName
        if ($p -and $p.resetAt) {
            try {
                $rt = [datetime]::Parse($p.resetAt)
                if ($rt -lt (Get-Date)) {
                    $resetAlerts += "- **$pName** da qua gio reset ($($p.resetAt)) -> hay kiem tra va chay ``quota-set $pName 100`` neu da hoi quota."
                }
            } catch {}
        }
    }
}

# 5b. Check local-rag health (E:\AI\04_data-and-models\rag-db)
$RagDbPath = "E:\AI\04_data-and-models\rag-db"
$ragOk = Test-Path $RagDbPath
$ragSizeMb = 0
if ($ragOk) {
    $ragBytes = (Get-ChildItem $RagDbPath -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
    $ragSizeMb = [math]::Round(($ragBytes / 1MB), 1)
}

# 5c. Append zero-token quota telemetry & threshold advice
$TelemetryPath = "E:\AI\_governance\reports\quota-telemetry.jsonl"
$thresholdAdvice = ""
if ($snap) {
    $gW_val = [double]$snap.antigravity.geminiWeekly
    $g5_val = [double]$snap.antigravity.gemini5h
    if ($g5_val -le 30 -or $gW_val -le 25) {
        $thresholdAdvice = "CANH BAO: Gemini thap ($gW_val% tuan / $g5_val% 5h) -> KHOA CUNG SURVIVAL, chuyen tac vu sang Ollama/Codex/Claude Desktop."
    } elseif ($gW_val -ge 60 -and $g5_val -ge 60) {
        $thresholdAdvice = "DU DIA TOT ($gW_val% tuan / $g5_val% 5h) -> Co the van hanh ECO hoac SURVIVAL linh hoat, giu 0% dung pool Claude/GPT tren Antigravity."
    } else {
        $thresholdAdvice = "TRUNG BINH ($gW_val% tuan / $g5_val% 5h) -> Uu tien SURVIVAL."
    }
    $teleDir = Split-Path $TelemetryPath -Parent
    if (-not (Test-Path $teleDir)) { New-Item -ItemType Directory -Path $teleDir -Force | Out-Null }
    $teleObj = [ordered]@{
        ts = $NowStr
        effectiveSurvival = $snap.effectiveSurvival
        geminiWeekly = $snap.antigravity.geminiWeekly
        gemini5h = $snap.antigravity.gemini5h
        claudeWeekly = $snap.antigravity.claudeWeekly
        ollamaOnline = $snap.ollama.online
        ragDbOk = $ragOk
        ragSizeMb = $ragSizeMb
    } | ConvertTo-Json -Compress
    Add-Content -Path $TelemetryPath -Value $teleObj -Encoding UTF8
}

# 6. Build zero-token Markdown report
$effMode = if ($snap) { $snap.effectiveSurvival.ToUpper() } else { "UNKNOWN" }
$cfgMode = if ($snap) { $snap.survivalMode } else { "auto" }
$olOnline = if ($snap -and $snap.ollama -and $snap.ollama.online) { "ONLINE ($($snap.ollama.models -join ', '))" } else { "OFFLINE" }

$lines = @(
    "# Bao cao Sinh ton & Dieu phoi Hang ngay ($DateStr)",
    "",
    "- **Thoi diem:** $NowStr",
    "- **Che do Sinh ton hieu luc:** ``$effMode`` (cau hinh: ``$cfgMode``)",
    "- **Shared Skills (14/14):** $(if ($skillsOk) { 'PASS' } else { 'CAN KIEM TRA' })",
    "- **Loopback Server (127.0.0.1:4789):** $(if ($serverOk) { 'ONLINE' } else { 'OFFLINE' })",
    "- **Ollama Local (0d):** $olOnline",
    "- **Local-RAG DB (``$RagDbPath``):** $(if ($ragOk) { "ONLINE ($ragSizeMb MB)" } else { 'OFFLINE / CHUA KHOI TAO' })",
    $(if ($thresholdAdvice) { "- **Nguong dieu phoi tu dong:** $thresholdAdvice" } else { "" }),
    ""
)

if ($snap) {
    $gW = $snap.antigravity.geminiWeekly
    $g5 = $snap.antigravity.gemini5h
    $cW = $snap.antigravity.claudeWeekly
    $lines += "## 1. Trang thai 5 Nguon Năng luc"
    $lines += "| Nguon | Muc con lai | Ghi chu |"
    $lines += "| :--- | :---: | :--- |"
    $lines += "| Antigravity Gemini | $gW% tuan / $g5% 5h | Live agy.exe |"
    $lines += "| Antigravity Claude/GPT | $cW% tuan | $($snap.antigravity.claude5h) |"
    $lines += "| DeepSeek Harness | $($snap.deepseek.remainingPct)% | $($snap.deepseek.note) |"
    $lines += "| ChatGPT / Codex | $($snap.codex.remainingPct)% | Plan: $($snap.codex.plan) |"
    $lines += "| Claude Desktop | $($snap.claude.remainingPct)% | Plan: $($snap.claude.plan) |"
    $lines += "| Ollama Local | 100% (0d) | $olOnline |"
    $lines += ""
}

if ($routeObj -and $routeObj.decisions) {
    $lines += "## 2. Bang Dieu phoi Hien tai"
    $lines += "| Vai tro | Agent duoc chon | Lenh | Ly do |"
    $lines += "| :--- | :--- | :--- | :--- |"
    foreach ($d in $routeObj.decisions) {
        $lines += "| $($d.roleLabel) | $($d.agent) | ``$($d.action)`` | $($d.reason) |"
    }
    $lines += ""
}

if ($resetAlerts.Count -gt 0) {
    $lines += "## 3. Canh bao Reset Quota"
    $lines += $resetAlerts
    $lines += ""
}

$lines += "## 4. Khuyen nghi Tiet kiem & Tu phat trien"
$lines += "- Tac vu code nhanh / nhap / tom tat tai lieu: uu tien ``local-chat fast`` (qwen2.5:7b) hoac ``local-chat deep`` (qwen3:14b) de khong ton token cloud."
$lines += "- Doc anh / PDF / OCR: dung ``local-chat vision`` (qwen2.5vl:7b) hoac ``local-rag``."
$lines += "- Chi dung Antigravity Gemini cho kien truc, MCP, va review cuoi; tranh mo cac plugin nang khong can thiet."

$reportDir = Split-Path $ReportPath -Parent
if (-not (Test-Path $reportDir)) { New-Item -ItemType Directory -Path $reportDir -Force | Out-Null }
[IO.File]::WriteAllText($ReportPath, ($lines -join "`r`n") + "`r`n", [System.Text.UTF8Encoding]::new($false))

Write-Output "[survival-autopilot] Mode=$effMode | Report=$ReportPath"
exit 0
