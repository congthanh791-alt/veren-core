<#
.SYNOPSIS
  Safe, tiered cleanup runner for E:\AI bloat, duplicate zips, and build caches.
.DESCRIPTION
  DRY-RUN BY DEFAULT! Prints every candidate path and exact MB savings without
  touching disk. Pass -Execute to send targets to the Windows Recycle Bin
  (recoverable!), or -Permanent to delete permanently.
  Never modifies Antigravity config.json or deletes plugins/skills automatically.
.EXAMPLE
  # Preview Tier 1 (100% safe, zero functional impact, ~2.57 GB)
  powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1

  # Execute Tier 1 (moves items to Windows Recycle Bin — reversible!)
  powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1 -Execute

  # Preview Tier 1 + Tier 2 (~4.55 GB total)
  powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1,2
#>
[CmdletBinding()]
param(
  [string]$Tier = "1",
  [switch]$Execute,
  [switch]$Permanent
)

$ErrorActionPreference = "Stop"

$selectedTiers = @($Tier -split '[,\s]+' | Where-Object { $_ -ne '' } | ForEach-Object {
  if ($_ -notin @('1', '2', '3')) {
    throw "Invalid tier '$_'. Allowed values: 1, 2, 3 (e.g. -Tier 1 or -Tier 1,2)"
  }
  [int]$_
} | Select-Object -Unique)

function Get-TargetSizeMB {
  param([string]$Path)
  if (-not (Test-Path $Path)) { return 0 }
  $item = Get-Item -LiteralPath $Path -Force
  if (-not $item.PSIsContainer) {
    return [math]::Round($item.Length / 1MB, 2)
  }
  $sum = (Get-ChildItem -LiteralPath $Path -Recurse -Force -File -ErrorAction SilentlyContinue |
          Measure-Object -Property Length -Sum).Sum
  if (-not $sum) { return 0 }
  return [math]::Round($sum / 1MB, 2)
}

function Remove-SafeTarget {
  param([string]$Path, [switch]$PermanentDelete)
  if ($PermanentDelete) {
    Remove-Item -LiteralPath $Path -Recurse -Force
    return
  }
  Add-Type -AssemblyName Microsoft.VisualBasic
  $item = Get-Item -LiteralPath $Path -Force
  if ($item.PSIsContainer) {
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory(
      $Path,
      [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,
      [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin
    )
  } else {
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile(
      $Path,
      [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,
      [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin
    )
  }
}

$targets = [System.Collections.Generic.List[object]]::new()

function Add-Target {
  param([int]$T, [string]$Path, [string]$Reason)
  if (Test-Path -LiteralPath $Path) {
    $targets.Add([PSCustomObject]@{
      Tier   = $T
      SizeMB = Get-TargetSizeMB $Path
      Path   = $Path
      Reason = $Reason
    })
  }
}

# === TIER 1: 100% SAFE (ZERO FUNCTIONAL IMPACT) ===
if ($selectedTiers -contains 1) {
  # 1A. Duplicate zips that already have an extracted sibling folder
  $extractedZips = @(
    "DDC_Skills_for_AI_Agents_in_Construction-main.zip",
    "siyuan-master.zip",
    "opentakeoff-main.zip",
    "ECC-main.zip",
    "DeepTutor-main.zip",
    "system_prompts_leaks-main.zip",
    "last30days-skill-main.zip",
    "Electronics-eCommerce-Shop-With-Admin-Dashboard-NextJS-NodeJS-main.zip",
    "vietnamese-docs-style-main.zip",
    "free-claude-code-main.zip",
    "ziwei-doushu-main.zip",
    "superpowers-main.zip",
    "skills-main.zip",
    "gemini-skills-main.zip"
  )
  foreach ($z in $extractedZips) {
    Add-Target 1 (Join-Path "E:\AI" $z) "Duplicate .zip already extracted to sibling folder"
  }

  # 1B. Zips whose functionality is already installed as plugin/skill/Docker
  Add-Target 1 "E:\AI\n8n-master.zip"                    "n8n runs via Docker in E:\WorkDB (and extracted in Agent\n8n-master)"
  Add-Target 1 "E:\AI\MinerU-master.zip"                 "MinerU CLI & skill already installed (~/.mineru)"
  Add-Target 1 "E:\AI\academic-research-skills-main.zip" "Already installed as plugin academic-research-skills"

  # 1C. Duplicate extracted skill source folders already installed standalone/plugin
  Add-Target 1 "E:\AI\last30days-skill-main"      "Already self-contained in ~/.gemini/config/skills/last30days"
  Add-Target 1 "E:\AI\vietnamese-docs-style-main" "Already self-contained in ~/.gemini/config/skills/vietnamese-docx"
  Add-Target 1 "E:\AI\skills-main"                "Already installed as plugin mattpocock-skills"
  Add-Target 1 "E:\AI\gemini-skills-main"         "Already installed as plugin gemini-api"

  # 1D. Regeneratable Next.js build cache inside DeepTutor (skip if Tier 3 already deletes whole DeepTutor-main)
  if (-not ($selectedTiers -contains 3)) {
    Add-Target 1 "E:\AI\DeepTutor-main\web\.next-deeptutor" "Regeneratable Next.js build cache (1.33 GB)"
  }

  # 1E. 29 foreign-language DDC Book PDFs (KEEP Vietnamese + English!)
  $ddcBooks = "E:\AI\DDC_Skills_for_AI_Agents_in_Construction-main\Books"
  if (Test-Path $ddcBooks) {
    Get-ChildItem -Path $ddcBooks -Filter "*.pdf" -File -ErrorAction SilentlyContinue | Where-Object {
      $_.Name -notin @("DDC_2ndEdition_Vietnamese.pdf", "DDC_2ndEdition_English.pdf")
    } | ForEach-Object {
      Add-Target 1 $_.FullName "Foreign-language DDC book PDF (keeping VN + EN)"
    }
  }
}

# === TIER 2: HIGH-CONFIDENCE UNUSED / REDUNDANT SOURCE & CLUTTER ===
if ($selectedTiers -contains 2) {
  # 2A. Unused local source of Dockerized WorkDB apps
  Add-Target 2 "E:\AI\siyuan-master"     "E:\WorkDB runs b3log/siyuan:latest via Docker"
  Add-Target 2 "E:\AI\Agent\n8n-master"  "E:\WorkDB runs n8nio/n8n:latest via Docker"
  Add-Target 2 "E:\AI\Agent\gin-master"  "Gin framework source unused by WorkDB"
  Add-Target 2 "E:\AI\Agent\demo-js-app" "Empty test folder"

  # 2B. Unused MCP experiment & unrelated sample project
  Add-Target 2 "E:\AI\Agent\rea-main" "Reverse Engineer Anything MCP not connected to any config"
  Add-Target 2 "E:\AI\Electronics-eCommerce-Shop-With-Admin-Dashboard-NextJS-NodeJS-main" "Sample Next.js e-commerce demo"

  # 2C. Unextracted old zips + non-AI installers/drivers in E:\AI
  $clutter = @(
    @("openclaw-main.zip", "Unextracted archive in E:\AI"),
    @("cit-pdf-main.zip", "Unextracted archive in E:\AI"),
    @("freeCodeCamp-main.zip", "Unextracted archive in E:\AI"),
    @("node-v26.13.0-win-x64.zip", "Old Node.js installer zip"),
    @("TL-WN722N(EU)_V4_20250702_WinXP_7_8_8.1_10_11.zip", "TP-Link Wi-Fi driver zip in E:\AI"),
    @("TL-WN881ND_V2.20_20250702_Win10_11.zip", "TP-Link Wi-Fi driver zip in E:\AI"),
    @("claude-for-legal-ZH-main.zip", "Unextracted Chinese legal prompts zip"),
    @("Microsoft-Office-2021-main.zip", "Non-AI Office archive"),
    @("Open-DeepTutor-HarmonyOS-v1.7.4.apk", "HarmonyOS APK on Windows"),
    @("free-programming-books-main.zip", "Unextracted archive"),
    @("unikey46RC2-230919-win64.zip", "UniKey installer zip")
  )
  foreach ($c in $clutter) {
    Add-Target 2 (Join-Path "E:\AI" $c[0]) $c[1]
  }
}

# === TIER 3: OPTIONAL HEAVY APPS & REFERENCE ARCHIVES ===
if ($selectedTiers -contains 3) {
  Add-Target 3 "E:\AI\DeepTutor-main"            "Full DeepTutor app (remove only if not using locally)"
  Add-Target 3 "E:\AI\ECC-main"                  "Reference skill collection (not installed)"
  Add-Target 3 "E:\AI\system_prompts_leaks-main" "Reference prompt archive"
  Add-Target 3 "E:\AI\free-claude-code-main"     "CLI/proxy experiment"
  Add-Target 3 "E:\AI\superpowers-main"          "Overlaps with mattpocock-skills"
}

$totalMB = [math]::Round(($targets | Measure-Object SizeMB -Sum).Sum, 2)
$mode = if ($Execute) { if ($Permanent) { "PERMANENT DELETE" } else { "RECYCLE BIN (RECOVERABLE)" } } else { "DRY-RUN (NO CHANGES)" }

Write-Host "=== AI ASSET MANAGER — CLEANUP PLAN ===" -ForegroundColor Cyan
Write-Host "Selected Tiers : $($selectedTiers -join ', ')"
Write-Host "Mode           : $mode" -ForegroundColor $(if ($Execute) { "Yellow" } else { "Green" })
Write-Host "Targets Found  : $($targets.Count)"
Write-Host "Total Savings  : $totalMB MB (~$([math]::Round($totalMB / 1024, 2)) GB)"
Write-Host ""

$targets | Sort-Object Tier, SizeMB -Descending | Format-Table Tier, SizeMB, Path, Reason -AutoSize

if (-not $Execute) {
  Write-Host "Dry-run complete. Re-run with -Execute to move listed items to Recycle Bin." -ForegroundColor Green
  exit 0
}

Write-Host "Executing cleanup ($mode)..." -ForegroundColor Yellow
$done = 0
foreach ($t in $targets) {
  try {
    Remove-SafeTarget -Path $t.Path -PermanentDelete:$Permanent
    $done++
    Write-Host "[OK] $($t.Path) ($($t.SizeMB) MB)"
  } catch {
    Write-Warning "[FAIL] $($t.Path): $_"
  }
}
Write-Host "`nCompleted: $done / $($targets.Count) items cleaned." -ForegroundColor Green
