param(
    [string]$AppendEvolution = ""
)

$ErrorActionPreference = "Continue"
$CoreRoot = Split-Path $PSScriptRoot -Parent

Write-Host "=== TU KIEM TRA SUC KHOE & TIEN HOA VEREN ($(Get-Date -Format 'yyyy-MM-dd HH:mm')) ==="

Write-Host "[1/4] Kiem tra Quota & Local-RAG (survival-autopilot.ps1)..."
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\AI\_governance\survival-autopilot.ps1"

Write-Host "[2/4] Kiem tra Giác quan QLVB (qlvb_fast_triage.py stats)..."
Push-Location "E:\AI\03_projects\qlvb-csdl-cong-viec"
try {
    & uv run python qlvb_fast_triage.py stats
} finally {
    Pop-Location
}

Write-Host "[3/4] Kiem tra trang thai Git veren-core..."
Push-Location $CoreRoot
try {
    $changes = (& git status --porcelain)
    if ($changes) {
        Write-Host "  -> Co $(@($changes).Count) thay doi chua dong bo. Hay chay sync-and-backup-veren.ps1."
    } else {
        Write-Host "  -> Repo veren-core dang sach va dong bo."
    }
} finally {
    Pop-Location
}

Write-Host "[4/4] Kiem tra tuoi ban sao luu 3-2-1..."
foreach ($Pair in @(
    @{ Name = "Google Drive (G:)"; Path = "G:\My Drive\Veren_Backup"; Filter = "veren-core-*.zip" },
    @{ Name = "O dia D: (Core)";   Path = "D:\Veren_Backups\core";   Filter = "veren-core-*.zip" },
    @{ Name = "O dia D: (State)";  Path = "D:\Veren_Backups\local-state"; Filter = "veren-local-state-*.zip" }
)) {
    if (Test-Path $Pair.Path) {
        $latest = Get-ChildItem $Pair.Path -Filter $Pair.Filter | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($latest) {
            $sizeMb = [math]::Round($latest.Length / 1MB, 2)
            Write-Host "  -> $($Pair.Name): $($latest.Name) ($sizeMb MB, luc $($latest.LastWriteTime.ToString('yyyy-MM-dd HH:mm')))"
        } else {
            Write-Warning "  -> $($Pair.Name): CHUA CO FILE SAO LUU"
        }
    } else {
        Write-Warning "  -> $($Pair.Name): THU MUC KHONG TON TAI ($($Pair.Path))"
    }
}

if ($AppendEvolution) {
    $EvoPath = Join-Path $CoreRoot "evolution\EVOLUTION-LOG.md"
    $entry = "`r`n## ``$(Get-Date -Format 'yyyy-MM-dd HH:mm')`` — Tu cai tien`r`n- $AppendEvolution`r`n"
    Add-Content -Path $EvoPath -Value $entry -Encoding UTF8
    Write-Host "[OK] Da ghi nhan cai tien vao $EvoPath"
}
