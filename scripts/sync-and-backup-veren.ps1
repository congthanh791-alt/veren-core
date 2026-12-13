param(
    [switch]$IncludeLocalState,
    [switch]$Push,
    [string]$CommitMessage = ""
)

$ErrorActionPreference = "Stop"

$CoreRoot   = Split-Path $PSScriptRoot -Parent
$GeminiRoot = Join-Path $env:USERPROFILE ".gemini"
$AiRoot     = "E:\AI"
$DriveBackupDir = "G:\My Drive\Veren_Backup"
$LocalCoreDir   = "D:\Veren_Backups\core"
$LocalStateDir  = "D:\Veren_Backups\local-state"

function Invoke-RoboClean {
    param(
        [string]$Src,
        [string]$Dst,
        [string[]]$ExcludeDirs = @(".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache", "rag-db", "reports", "nhat-ky-pcre", "logs", "tmp"),
        [string[]]$ExcludeFiles = @("*.db", "*.db-shm", "*.db-wal", "*.sqlite", "*.sqlite3", "*.env", ".env.*", "*secret*", "*token*", "*recovery*", "*mcp_config.json", "*.key", "*.pem", "*.log", "*.pyc")
    )
    if (-not (Test-Path $Src)) { return }
    if (-not (Test-Path $Dst)) { New-Item -ItemType Directory -Path $Dst -Force | Out-Null }
    $args = @($Src, $Dst, "/MIR", "/NFL", "/NDL", "/NJH", "/NJS", "/NC", "/NS", "/NP", "/R:1", "/W:1")
    if ($ExcludeDirs.Count -gt 0)  { $args += "/XD"; $args += $ExcludeDirs }
    if ($ExcludeFiles.Count -gt 0) { $args += "/XF"; $args += $ExcludeFiles }
    & robocopy @args | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "Robocopy failed ($LASTEXITCODE) from $Src to $Dst"
    }
}

Write-Host "[1/5] Dong bo Brain, Plugins, Skills va Engines vao $CoreRoot..."
$BrainDir = Join-Path $CoreRoot "brain"
New-Item -ItemType Directory -Path $BrainDir -Force | Out-Null

if (Test-Path (Join-Path $GeminiRoot "GEMINI.md")) {
    Copy-Item (Join-Path $GeminiRoot "GEMINI.md") (Join-Path $BrainDir "GEMINI.md") -Force
}
if (Test-Path (Join-Path $AiRoot "ARCHITECTURE.md")) {
    Copy-Item (Join-Path $AiRoot "ARCHITECTURE.md") (Join-Path $BrainDir "ARCHITECTURE.md") -Force
}
if (Test-Path (Join-Path $AiRoot "PROJECTS-INDEX.md")) {
    Copy-Item (Join-Path $AiRoot "PROJECTS-INDEX.md") (Join-Path $BrainDir "PROJECTS-INDEX.md") -Force
}
Invoke-RoboClean -Src (Join-Path $AiRoot "_governance") -Dst (Join-Path $BrainDir "_governance")

$PluginsList = @("dtxd-xa", "pcre-dieu-hanh", "model-router", "excellm", "opentakeoff", "ddc-construction", "autocad-mcp")
foreach ($p in $PluginsList) {
    $srcP = Join-Path $GeminiRoot "config\plugins\$p"
    $dstP = Join-Path $CoreRoot "plugins\$p"
    Invoke-RoboClean -Src $srcP -Dst $dstP
}

$SkillsList = @("vietnamese-docx", "agent-desktop", "agent-desktop-windows", "mineru", "graphify", "ziwei-doushu", "pdf", "pptx", "mcp-builder", "skill-creator", "last30days")
foreach ($s in $SkillsList) {
    $srcS = Join-Path $GeminiRoot "config\skills\$s"
    $dstS = Join-Path $CoreRoot "skills\$s"
    Invoke-RoboClean -Src $srcS -Dst $dstS
}

# Engines: qlvb-csdl-cong-viec (chi ma nguon .py + pyproject.toml)
$DstQlvb = Join-Path $CoreRoot "engines\qlvb-csdl-cong-viec"
New-Item -ItemType Directory -Path $DstQlvb -Force | Out-Null
Get-ChildItem $DstQlvb -File -ErrorAction SilentlyContinue | Remove-Item -Force
Get-ChildItem (Join-Path $AiRoot "03_projects\qlvb-csdl-cong-viec") -File | Where-Object { $_.Extension -eq ".py" -or $_.Name -eq "pyproject.toml" -or $_.Name -eq "README.md" } | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $DstQlvb $_.Name) -Force
}

# Engines: agy-model-router (ma nguon sach)
Invoke-RoboClean -Src (Join-Path $AiRoot "03_projects\agy-model-router") -Dst (Join-Path $CoreRoot "engines\agy-model-router") -ExcludeDirs @(".git", ".venv", "node_modules", "__pycache__", "state", "logs", "cache", "dist")

Write-Host "[2/5] Chay Security Gate (kiem tra ro ri secret / DB / file nhay cam)..."
$ForbiddenFiles = Get-ChildItem $CoreRoot -Recurse -File | Where-Object {
    $_.FullName -notlike "*\.git\*" -and (
        $_.Extension -in @(".db", ".sqlite", ".sqlite3", ".pem", ".key") -or
        $_.Name -match "^\.env|secret|token|recovery|mcp_config\.json"
    )
}
if ($ForbiddenFiles.Count -gt 0) {
    $ForbiddenFiles | ForEach-Object { Write-Warning "FORBIDDEN FILE: $($_.FullName)" }
    throw "SECURITY GATE FAILED: Phat hien tep nhay cam trong veren-core!"
}

$SecretRegex = "(AIza[0-9A-Za-z\-_]{25,}|sk-[0-9A-Za-z]{20,}|ghp_[0-9A-Za-z]{20,}|github_pat_[0-9A-Za-z_]{20,})"
$TextExts = @(".ps1", ".py", ".mjs", ".js", ".ts", ".json", ".md", ".toml", ".yaml", ".yml", ".txt")
$SecretHits = @()
Get-ChildItem $CoreRoot -Recurse -File | Where-Object { $_.FullName -notlike "*\.git\*" -and $_.Extension -in $TextExts -and $_.Length -lt 2MB } | ForEach-Object {
    $m = Select-String -Path $_.FullName -Pattern $SecretRegex -AllMatches -ErrorAction SilentlyContinue
    if ($m) { $SecretHits += "$($_.FullName): $($m.Matches[0].Value.Substring(0,8))..." }
}
if ($SecretHits.Count -gt 0) {
    $SecretHits | ForEach-Object { Write-Warning "SECRET HIT: $_" }
    throw "SECURITY GATE FAILED: Phat hien chuoi giong API key / token!"
}

$LargeFiles = Get-ChildItem $CoreRoot -Recurse -File | Where-Object { $_.FullName -notlike "*\.git\*" -and $_.Length -gt 25MB }
if ($LargeFiles.Count -gt 0) {
    $LargeFiles | ForEach-Object { Write-Warning "LARGE FILE (>25MB): $($_.FullName) ($([math]::Round($_.Length/1MB,1)) MB)" }
    throw "SECURITY GATE FAILED: Co tep vuot 25MB khong phu hop day GitHub!"
}
Write-Host "  -> Security Gate PASS (0 secret, 0 DB, 0 tep >25MB)."

Write-Host "[3/5] Git commit tren veren-core..."
Push-Location $CoreRoot
try {
    & git add -A
    $status = (& git status --porcelain)
    if ($status) {
        $msg = if ($CommitMessage) { $CommitMessage } else { "chore(veren): dong bo va sao luu ngay $(Get-Date -Format 'yyyy-MM-dd HH:mm')" }
        & git commit -m $msg | Out-Null
        Write-Host "  -> Committed: $msg"
    } else {
        Write-Host "  -> Khong co thay doi moi can commit."
    }
    if ($Push) {
        & git push -u origin main
    }
} finally {
    Pop-Location
}

Write-Host "[4/5] Nen ban sach veren-core va sao luu ra Google Drive (G:) + O dia D:..."
$Stamp = Get-Date -Format "yyyyMMdd-HHmm"
$ZipName = "veren-core-$Stamp.zip"
$Staging = Join-Path $env:TEMP "veren-core-stage-$Stamp"
if (Test-Path $Staging) { Remove-Item $Staging -Recurse -Force }
Invoke-RoboClean -Src $CoreRoot -Dst $Staging -ExcludeDirs @(".git")

foreach ($TargetDir in @($LocalCoreDir, $DriveBackupDir)) {
    $DriveRoot = [System.IO.Path]::GetPathRoot($TargetDir)
    if (Test-Path $DriveRoot) {
        if (-not (Test-Path $TargetDir)) { New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null }
        $ZipDest = Join-Path $TargetDir $ZipName
        Compress-Archive -Path "$Staging\*" -DestinationPath $ZipDest -CompressionLevel Optimal -Force
        Write-Host "  -> Backup OK: $ZipDest"
    }
}
Remove-Item $Staging -Recurse -Force

# Dat san restore-veren.ps1 va README.md moi nhat ngay ngoai DriveBackupDir de de phuc hoi tren PC moi
if (Test-Path $DriveBackupDir) {
    Copy-Item (Join-Path $CoreRoot "scripts\restore-veren.ps1") (Join-Path $DriveBackupDir "restore-veren.ps1") -Force
    Copy-Item (Join-Path $CoreRoot "README.md") (Join-Path $DriveBackupDir "README.md") -Force
    # Xoay vong giu 5 ban moi nhat tren Google Drive
    Get-ChildItem $DriveBackupDir -Filter "veren-core-*.zip" | Sort-Object LastWriteTime -Descending | Select-Object -Skip 5 | Remove-Item -Force
}
if (Test-Path $LocalCoreDir) {
    Get-ChildItem $LocalCoreDir -Filter "veren-core-*.zip" | Sort-Object LastWriteTime -Descending | Select-Object -Skip 10 | Remove-Item -Force
}

if ($IncludeLocalState) {
    Write-Host "[5/5] Sao luu trang thai noi bo (CHI LUU O DIA D:, KHONG DAY CLOUD)..."
    if (-not (Test-Path $LocalStateDir)) { New-Item -ItemType Directory -Path $LocalStateDir -Force | Out-Null }
    $StateStage = Join-Path $env:TEMP "veren-state-stage-$Stamp"
    if (Test-Path $StateStage) { Remove-Item $StateStage -Recurse -Force }
    New-Item -ItemType Directory -Path $StateStage -Force | Out-Null

    $QlvbDb = Join-Path $AiRoot "03_projects\qlvb-csdl-cong-viec\qlvb_congviec.db"
    if (Test-Path $QlvbDb) { Copy-Item $QlvbDb (Join-Path $StateStage "qlvb_congviec.db") -Force }
    $Tele = Join-Path $AiRoot "_governance\reports\quota-telemetry.jsonl"
    if (Test-Path $Tele) { Copy-Item $Tele (Join-Path $StateStage "quota-telemetry.jsonl") -Force }
    $PcreLogDir = Join-Path $AiRoot "03_projects\qlvb-csdl-cong-viec\nhat-ky-pcre"
    if (Test-Path $PcreLogDir) {
        Invoke-RoboClean -Src $PcreLogDir -Dst (Join-Path $StateStage "nhat-ky-pcre") -ExcludeDirs @("__pycache__") -ExcludeFiles @("*.tmp")
    }

    $StateZip = Join-Path $LocalStateDir "veren-local-state-$Stamp.zip"
    Compress-Archive -Path "$StateStage\*" -DestinationPath $StateZip -CompressionLevel Optimal -Force
    Remove-Item $StateStage -Recurse -Force
    Get-ChildItem $LocalStateDir -Filter "veren-local-state-*.zip" | Sort-Object LastWriteTime -Descending | Select-Object -Skip 7 | Remove-Item -Force
    Write-Host "  -> Local State Backup OK: $StateZip"
} else {
    Write-Host "[5/5] Bo qua Local State backup (khong truyen -IncludeLocalState)."
}

Write-Host "HOAN TAT DONG BO & SAO LUU VEREN."
