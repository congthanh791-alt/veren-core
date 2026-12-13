[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "SilentlyContinue"

$rawInput = [Console]::In.ReadToEnd()
$modelName = ""
if ($rawInput) {
    try {
        $payload = $rawInput | ConvertFrom-Json
        if ($payload.modelName) { $modelName = [string]$payload.modelName }
    } catch {}
}

$agyExe = @(
    (Join-Path $env:LOCALAPPDATA "agy\bin\agy.exe"),
    (Join-Path $env:USERPROFILE ".gemini\bin\agy.exe")
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $agyExe) {
    $cmd = Get-Command agy -ErrorAction SilentlyContinue
    if ($cmd) { $agyExe = $cmd.Source }
}

if (-not $agyExe) {
    Write-Output "{}"
    exit 0
}

$usageLines = & $agyExe usage 2>$null
if ($LASTEXITCODE -ne 0 -or -not $usageLines) {
    Write-Output "{}"
    exit 0
}

$geminiWeekly = $null
$gemini5h = $null
$claudeWeekly = $null
$claudeReset = ""

foreach ($line in $usageLines) {
    if ($line -match '^Gemini Models\tWeekly Limit Remaining\t(\d+)%') {
        $geminiWeekly = [int]$Matches[1]
    } elseif ($line -match '^Gemini Models\tFive Hour Limit Remaining\t(\d+)%') {
        $gemini5h = [int]$Matches[1]
    } elseif ($line -match '^Claude and GPT models\tWeekly Limit Remaining\t(\d+)%\t?(.*)$') {
        $claudeWeekly = [int]$Matches[1]
        $claudeReset = $Matches[2].Trim()
    }
}

$gText = "N/A"
if ($null -ne $geminiWeekly) {
    $gText = "$geminiWeekly% tuan"
    if ($null -ne $gemini5h) { $gText += " / $gemini5h% 5h" }
}
$cText = if ($null -ne $claudeWeekly) { "$claudeWeekly% tuan" } else { "N/A" }

# Read local 4-agent state & fcc-dsh availability for real-time routing
$codexPct = $null
$claudeLocalPct = $null
$dshPct = $null
$statePath = "E:\AI\03_projects\agy-model-router\quota-state.json"
if (Test-Path -LiteralPath $statePath) {
    try {
        $st = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        $codexPct = $st.providers.codex.remainingPct
        $claudeLocalPct = $st.providers.claude.remainingPct
        $dshPct = $st.providers.deepseek.remainingPct
    } catch {}
}

$fccOk = [bool](Get-Command fcc-dsh -ErrorAction SilentlyContinue)
$codexExeOk = [bool](Get-ChildItem (Join-Path $env:LOCALAPPDATA "OpenAI\Codex\bin\*\codex.exe") -ErrorAction SilentlyContinue | Select-Object -First 1)

$routeArch = if ($null -ne $geminiWeekly -and $geminiWeekly -gt 15) { "Antigravity (Gemini 4 Neon / Orchestrator)" } elseif ($codexExeOk) { "OpenAI Codex" } else { "Claude Desktop" }
$routeCode = if ($fccOk -and $dshPct -ne 0) { "DeepSeek Harness (dsh-wt + fcc-dsh)" } elseif ($codexExeOk -and $codexPct -ne 0) { "OpenAI Codex (codex-wt)" } else { "Antigravity (Gemini 4 Neon)" }
$routeReview = if ($codexExeOk -and $codexPct -ne 0) { "OpenAI Codex (codex review / codex-wt)" } elseif ($fccOk -and $dshPct -ne 0) { "DeepSeek Harness (dsh-wt)" } else { "Antigravity (Gemini 4 Neon High)" }
$routeRedteam = if ($null -ne $claudeWeekly -and $claudeWeekly -gt 10) { "Antigravity (Claude pool)" } elseif ($claudeLocalPct -ne 0) { "Claude Desktop (claude-desktop)" } else { "Antigravity (Gemini 4 Neon High)" }

$warning = ""
if ($null -ne $claudeWeekly -and $claudeWeekly -le 5) {
    if ($modelName -match 'claude|gpt') {
        $warning = " [!] Model hien tai ($modelName) thuoc pool Claude/GPT dang het quota ($cText). Nen doi sang Orchestrator (Neon) hoac Gemini 4 Neon."
    } else {
        $warning = " (Claude/GPT dang 0% - uu tien Gemini/Orchestrator & Claude Desktop)"
    }
} elseif ($null -ne $geminiWeekly -and $geminiWeekly -le 10) {
    $warning = " [!] Pool Gemini con thap ($gText)."
}

$userMd = "**[Model Quota]** Gemini: $gText | Claude/GPT: $cText$warning | **[Auto-Route]** Arch: $routeArch | Code: $routeCode | Review: $routeReview | Red-Team: $routeRedteam"
$sysMsg = "Live account quota at session start - Gemini: $gText; Claude/GPT: $cText (reset: $claudeReset). Active model: '$modelName'. Real-time 4-agent routing: Arch=$routeArch; Code=$routeCode; Review=$routeReview; RedTeam=$routeRedteam. Propose mesh-route / dsh-wt / codex-wt / claude-desktop accordingly."

$outputObj = @{
    injectSteps = @(
        @{
            systemMessage = @{
                systemMessage = $sysMsg
                metadata = @{
                    user_markdown = $userMd
                }
            }
        }
    )
}

$outputObj | ConvertTo-Json -Depth 6 -Compress
