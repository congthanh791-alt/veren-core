param(
    [switch]$DryRun,
    [switch]$Verify
)

$ErrorActionPreference = "Stop"

$SkillMap = [ordered]@{
    "brainstorming"                  = "E:\AI\01_core-registry\plugins\superpowers\skills\brainstorming"
    "writing-plans"                  = "E:\AI\01_core-registry\plugins\superpowers\skills\writing-plans"
    "executing-plans"                = "E:\AI\01_core-registry\plugins\superpowers\skills\executing-plans"
    "test-driven-development"        = "E:\AI\01_core-registry\plugins\superpowers\skills\test-driven-development"
    "systematic-debugging"           = "E:\AI\01_core-registry\plugins\superpowers\skills\systematic-debugging"
    "verification-before-completion" = "E:\AI\01_core-registry\plugins\superpowers\skills\verification-before-completion"
    "graphify"                       = "E:\AI\01_core-registry\skills\graphify"
    "dsh-pair"                       = "E:\AI\01_core-registry\plugins\model-router\skills\dsh-pair"
    "dieu-phoi-pcre"                 = "E:\AI\01_core-registry\plugins\pcre-dieu-hanh\skills\dieu-phoi-pcre"
    "dieu-phoi-dtxd"                 = "E:\AI\01_core-registry\plugins\dtxd-xa\skills\dieu-phoi-dtxd"
    "tra-cuu-phap-ly"                = "E:\AI\01_core-registry\plugins\dtxd-xa\skills\tra-cuu-phap-ly"
    "ddc-construction"               = "E:\AI\01_core-registry\plugins\ddc-construction\skills\ddc-construction"
    "vietnamese-docx"                = "E:\AI\01_core-registry\skills\vietnamese-docx"
    "pdf"                            = "E:\AI\01_core-registry\skills\pdf"
    "pptx"                           = "E:\AI\01_core-registry\skills\pptx"
    "mcp-builder"                    = "E:\AI\01_core-registry\skills\mcp-builder"
    "skill-creator"                  = "E:\AI\01_core-registry\skills\skill-creator"
    "composio-cli"                   = "C:\Users\Thanh\.agents\skills\composio-cli"
}

$Targets = @(
    [PSCustomObject]@{ Name = ".agents"; Path = (Join-Path $env:USERPROFILE ".agents\skills") },
    [PSCustomObject]@{ Name = ".codex";  Path = (Join-Path $env:USERPROFILE ".codex\skills") },
    [PSCustomObject]@{ Name = ".claude"; Path = (Join-Path $env:USERPROFILE ".claude\skills") }
)

function Test-IsReparsePoint {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return $false }
    return [bool]($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
}

function Test-ValidSkillDir {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    return (Test-Path -LiteralPath (Join-Path $Path "SKILL.md"))
}

$missingSources = @()
foreach ($kv in $SkillMap.GetEnumerator()) {
    if (-not (Test-ValidSkillDir -Path $kv.Value)) {
        $missingSources += "$($kv.Key) -> $($kv.Value)"
    }
}

if ($missingSources.Count -gt 0) {
    Write-Host "[ERROR] Missing or invalid source skill(s):" -ForegroundColor Red
    $missingSources | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
    exit 1
}

if ($Verify) {
    Write-Host "=== AGENT MESH SKILLS VERIFICATION ===" -ForegroundColor Cyan
    $errors = 0
    foreach ($t in $Targets) {
        $validCount = 0
        $missingList = @()
        foreach ($kv in $SkillMap.GetEnumerator()) {
            $dst = Join-Path $t.Path $kv.Key
            if (Test-ValidSkillDir -Path $dst) {
                $validCount++
            } else {
                $missingList += $kv.Key
                $errors++
            }
        }
        $statusColor = if ($missingList.Count -eq 0) { "Green" } else { "Red" }
        Write-Host ("[{0}] {1}/{2} skills valid ({3})" -f $t.Name, $validCount, $SkillMap.Count, $t.Path) -ForegroundColor $statusColor
        if ($missingList.Count -gt 0) {
            Write-Host ("  Missing/Broken: " + ($missingList -join ", ")) -ForegroundColor Red
        }
    }
    if ($errors -gt 0) {
        exit 1
    }
    Write-Host "[OK] All $($SkillMap.Count) shared skills verified across .agents, .codex, and .claude." -ForegroundColor Green
    exit 0
}

Write-Host "=== SYNC AGENT MESH SKILLS ===" -ForegroundColor Cyan
$created = 0
$skipped = 0
$failed  = 0

foreach ($t in $Targets) {
    if (-not (Test-Path -LiteralPath $t.Path)) {
        if ($DryRun) {
            Write-Host "[DryRun] Create directory: $($t.Path)" -ForegroundColor Yellow
        } else {
            New-Item -ItemType Directory -Path $t.Path -Force | Out-Null
        }
    }

    foreach ($kv in $SkillMap.GetEnumerator()) {
        $skillName = $kv.Key
        $src = $kv.Value
        $dst = Join-Path $t.Path $skillName

        # Source directory itself in .agents (e.g. composio-cli)
        if ($dst -eq $src) {
            $skipped++
            continue
        }

        if (Test-Path -LiteralPath $dst) {
            $isLink = Test-IsReparsePoint -Path $dst
            if (Test-ValidSkillDir -Path $dst) {
                $skipped++
                continue
            }
            if ($isLink) {
                if ($DryRun) {
                    Write-Host "[DryRun] Replace broken junction: $dst -> $src" -ForegroundColor Yellow
                    $created++
                } else {
                    try {
                        cmd /c rmdir "`"$dst`"" | Out-Null
                        New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
                        Write-Host "[FIXED] $dst -> $src" -ForegroundColor Green
                        $created++
                    } catch {
                        Write-Host "[ERROR] Failed to replace broken junction ${dst}: $_" -ForegroundColor Red
                        $failed++
                    }
                }
            } else {
                Write-Host "[WARN] Real directory exists at $dst (not a link), skipping to avoid overwrite." -ForegroundColor Yellow
                $failed++
            }
            continue
        }

        if ($DryRun) {
            Write-Host "[DryRun] Junction: $dst -> $src" -ForegroundColor Yellow
            $created++
        } else {
            try {
                New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
                Write-Host "[LINKED] $dst -> $src" -ForegroundColor Green
                $created++
            } catch {
                Write-Host "[ERROR] Failed to create junction ${dst}: $_" -ForegroundColor Red
                $failed++
            }
        }
    }
}

Write-Host ("Summary: created/fixed={0}, skipped={1}, failed={2}" -f $created, $skipped, $failed) -ForegroundColor Cyan
if ($failed -gt 0) {
    exit 1
}
exit 0
