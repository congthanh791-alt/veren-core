param(
    [string]$RegistryPath = "E:\AI\_governance\registry.json",
    [string]$ReportPath   = "E:\AI\_governance\reports\latest-audit.md"
)

$ErrorActionPreference = "Stop"
$reg = Get-Content $RegistryPath -Raw -Encoding UTF8 | ConvertFrom-Json

$brokenNodes = @()
$gitErrors = @()
$okNodes = 0

foreach ($n in $reg.nodes) {
    if (-not (Test-Path $n.path)) {
        $brokenNodes += "$($n.id) -> $($n.path)"
    } else {
        $okNodes++
        if ($n.vcs -in @("git", "git-worktree")) {
            $gitOk = git -C $n.path rev-parse --is-inside-work-tree 2>$null
            if ($gitOk -ne "true") {
                $gitErrors += "$($n.id) ($($n.path))"
            }
        }
    }
}

# Check Junctions & Cross-Agent Symlinks
$linkChecks = @()
$linkTargets = @(
    "E:\AI\01_core-registry\skills",
    "E:\AI\01_core-registry\plugins"
)
foreach ($lt in $linkTargets) {
    $exists = Test-Path $lt
    $isLink = $false
    if ($exists) {
        $isLink = [bool]((Get-Item $lt -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)
    }
    $linkChecks += [PSCustomObject]@{ Path = $lt; Exists = $exists; IsLink = $isLink }
}
foreach ($dir in @("C:\Users\Thanh\.agents\skills", "C:\Users\Thanh\.claude\skills", "C:\Users\Thanh\.codex\skills")) {
    if (Test-Path $dir) {
        Get-ChildItem $dir -Directory | Where-Object { $_.Name -ne ".system" } | ForEach-Object {
            $ok = Test-Path (Join-Path $_.FullName "SKILL.md")
            $linkChecks += [PSCustomObject]@{ Path = $_.FullName; Exists = $ok; IsLink = $true }
        }
    }
}
$brokenLinks = $linkChecks | Where-Object { -not $_.Exists }

# Check root hygiene of E:\AI
$allowedRoot = @(
    "README.md", "ARCHITECTURE.md", "_governance",
    "01_core-registry", "02_active-engines", "03_projects",
    "04_data-and-models", "05_workflows-and-automation", "06_reference-and-archive"
)
$untrackedRoot = Get-ChildItem "E:\AI" -Force | Where-Object { $_.Name -notin $allowedRoot } | Select-Object -ExpandProperty Name

# Build Markdown report
$now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$lines = @(
    "# Báo cáo Kiểm toán Hệ thống AI (``E:\AI``)",
    "",
    "- **Thời gian kiểm tra:** $now",
    "- **Schema Registry:** $($reg.schemaVersion)",
    "- **Tổng số nodes đã đăng ký:** $($reg.nodes.Count) (Hợp lệ: $okNodes | Lỗi đường dẫn: $($brokenNodes.Count))",
    "- **Tổng số cạnh phụ thuộc (edges):** $($reg.edges.Count)",
    "- **Lỗi Git / Worktree:** $($gitErrors.Count)",
    "- **Liên kết Junction / Symlink lỗi:** $($brokenLinks.Count)",
    "- **Mục ngoài chuẩn tại gốc ``E:\AI\``:** $(if ($untrackedRoot.Count -eq 0) { '0 (Sạch)' } else { $untrackedRoot -join ', ' })",
    ""
)

if ($brokenNodes.Count -gt 0) {
    $lines += "## Nodes lỗi đường dẫn"
    $brokenNodes | ForEach-Object { $lines += "- $_" }
    $lines += ""
}
if ($gitErrors.Count -gt 0) {
    $lines += "## Git Repos lỗi"
    $gitErrors | ForEach-Object { $lines += "- $_" }
    $lines += ""
}
if ($brokenLinks.Count -gt 0) {
    $lines += "## Symlinks / Junctions lỗi"
    $brokenLinks | ForEach-Object { $lines += "- $($_.Path)" }
    $lines += ""
}

$lines += "## Trạng thái Liên kết Đa Agent & Registry"
$lines += "| Đường dẫn | Tồn tại | ReparsePoint |"
$lines += "| :--- | :---: | :---: |"
foreach ($lc in $linkChecks) {
    $lines += "| ``$($lc.Path)`` | $($lc.Exists) | $($lc.IsLink) |"
}

$reportDir = Split-Path $ReportPath -Parent
if (-not (Test-Path $reportDir)) { New-Item -ItemType Directory -Path $reportDir -Force | Out-Null }
[IO.File]::WriteAllText($ReportPath, ($lines -join "`n"), [System.Text.UTF8Encoding]::new($false))

Write-Output "Audit complete: nodes=$okNodes/$($reg.nodes.Count), gitErrors=$($gitErrors.Count), brokenLinks=$($brokenLinks.Count), untrackedRoot=$($untrackedRoot.Count)"
if ($brokenNodes.Count -gt 0 -or $gitErrors.Count -gt 0 -or $brokenLinks.Count -gt 0) {
    exit 1
}
exit 0
