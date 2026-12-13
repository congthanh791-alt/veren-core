param(
    [string]$AiRoot = "E:\AI",
    [string]$GeminiRoot = (Join-Path $env:USERPROFILE ".gemini"),
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$CoreRoot = Split-Path $PSScriptRoot -Parent

function Copy-TreeSafe {
    param([string]$Src, [string]$Dst, [string]$Label)
    if (-not (Test-Path $Src)) {
        Write-Warning "Bo qua $Label (khong thay $Src)"
        return
    }
    if ($DryRun) {
        Write-Host "[DRY-RUN] Se khoi phuc $Label -> $Dst"
        return
    }
    if (-not (Test-Path $Dst)) { New-Item -ItemType Directory -Path $Dst -Force | Out-Null }
    & robocopy $Src $Dst /E /NFL /NDL /NJH /NJS /NC /NS /NP /R:1 /W:1 | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Robocopy loi ($LASTEXITCODE) khi khoi phuc $Label" }
    Write-Host "[OK] Da khoi phuc $Label -> $Dst"
}

Write-Host "=== KHOI PHUC VEREN CORE $(if ($DryRun) { '(CHE DO DRY-RUN)' } else { '' }) ==="
Write-Host "Nguon: $CoreRoot"

$SrcGeminiMd = Join-Path $CoreRoot "brain\GEMINI.md"
$DstGeminiMd = Join-Path $GeminiRoot "GEMINI.md"
if (Test-Path $SrcGeminiMd) {
    if ($DryRun) {
        Write-Host "[DRY-RUN] Se khoi phuc GEMINI.md -> $DstGeminiMd"
    } else {
        if (-not (Test-Path $GeminiRoot)) { New-Item -ItemType Directory -Path $GeminiRoot -Force | Out-Null }
        Copy-Item $SrcGeminiMd $DstGeminiMd -Force
        Write-Host "[OK] Da khoi phuc GEMINI.md -> $DstGeminiMd"
    }
}

Copy-TreeSafe -Src (Join-Path $CoreRoot "brain\_governance") -Dst (Join-Path $AiRoot "_governance") -Label "_governance"
Copy-TreeSafe -Src (Join-Path $CoreRoot "plugins") -Dst (Join-Path $GeminiRoot "config\plugins") -Label "plugins"
Copy-TreeSafe -Src (Join-Path $CoreRoot "skills") -Dst (Join-Path $GeminiRoot "config\skills") -Label "skills"
Copy-TreeSafe -Src (Join-Path $CoreRoot "engines\qlvb-csdl-cong-viec") -Dst (Join-Path $AiRoot "03_projects\qlvb-csdl-cong-viec") -Label "qlvb-csdl-cong-viec"
Copy-TreeSafe -Src (Join-Path $CoreRoot "engines\agy-model-router") -Dst (Join-Path $AiRoot "03_projects\agy-model-router") -Label "agy-model-router"

if (-not $DryRun) {
    $uvCmd = Get-Command uv -ErrorAction SilentlyContinue
    if ($uvCmd) {
        Write-Host "[INFO] Phat hien uv -> chay uv sync cho qlvb-csdl-cong-viec..."
        Push-Location (Join-Path $AiRoot "03_projects\qlvb-csdl-cong-viec")
        try { & uv sync } finally { Pop-Location }
    } else {
        Write-Warning "Chua cai 'uv'. Hay cai uv roi chay 'uv sync' trong $AiRoot\03_projects\qlvb-csdl-cong-viec"
    }
}

Write-Host ""
Write-Host "Luu y sau khi khoi phuc tren PC moi:"
Write-Host "1. Cai dat / kiem tra Ollama models: qwen3:14b, qwen2.5:7b, qwen2.5vl:7b, bge-m3"
Write-Host "2. Thiet lap bien moi truong LOCAL_RAG_DB=$AiRoot\04_data-and-models\rag-db"
Write-Host "3. Neu co ban sao luu D:\Veren_Backups\local-state\veren-local-state-*.zip, giai nen vao $AiRoot\03_projects\qlvb-csdl-cong-viec"
