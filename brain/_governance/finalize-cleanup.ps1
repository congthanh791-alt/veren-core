param(
    [switch]$Execute
)

Write-Output "=== AI Asset Finalize Cleanup (Execute=$Execute) ==="
if (-not $Execute) {
    Write-Output "[DRY-RUN] Dong Antigravity (agy.exe) roi chay lai voi -Execute de hoan tat:"
}

$oldLockedFolders = @(
    "E:\AI\Autocad-MCP",
    "D:\LocalAI\local-rag-mcp"
)
foreach ($f in $oldLockedFolders) {
    if (Test-Path $f) {
        if ($Execute) {
            try {
                Remove-Item $f -Recurse -Force -ErrorAction Stop
                Write-Output "REMOVED: $f"
            } catch {
                Write-Output "STILL LOCKED: $f -> $($_.Exception.Message)"
            }
        } else {
            Write-Output "WOULD REMOVE: $f"
        }
    }
}
if ((Test-Path "D:\LocalAI") -and ((Get-ChildItem "D:\LocalAI" -Force).Count -eq 0)) {
    if ($Execute) {
        Remove-Item "D:\LocalAI" -Force -ErrorAction SilentlyContinue
        Write-Output "REMOVED empty D:\LocalAI"
    } else {
        Write-Output "WOULD REMOVE empty D:\LocalAI"
    }
}

# Swap reverse junctions so physical storage lives in E:\AI\01_core-registry\
$swaps = @(
    @{ ConfigPath="C:\Users\Thanh\.gemini\config\skills";  CorePath="E:\AI\01_core-registry\skills";  TestSub="ziwei-doushu\SKILL.md" },
    @{ ConfigPath="C:\Users\Thanh\.gemini\config\plugins"; CorePath="E:\AI\01_core-registry\plugins"; TestSub="dtxd-xa\rules\AGENTS.md" }
)
foreach ($s in $swaps) {
    $cfgItem = Get-Item $s.ConfigPath -Force -ErrorAction SilentlyContinue
    $coreItem = Get-Item $s.CorePath -Force -ErrorAction SilentlyContinue
    if ($cfgItem -and (-not ($cfgItem.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
        if ($Execute) {
            if ($coreItem -and ($coreItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                cmd /c rmdir "$($s.CorePath)"
            }
            robocopy $s.ConfigPath $s.CorePath /E /COPY:DAT /MT:8 /R:2 /W:1 | Out-Null
            if ($LASTEXITCODE -le 7) {
                $bak = "$($s.ConfigPath).bak"
                Rename-Item $s.ConfigPath (Split-Path $bak -Leaf) -ErrorAction Stop
                cmd /c mklink /J "$($s.ConfigPath)" "$($s.CorePath)"
                if (Test-Path (Join-Path $s.ConfigPath $s.TestSub)) {
                    Remove-Item $bak -Recurse -Force -ErrorAction SilentlyContinue
                    Write-Output "SWAPPED JUNCTION OK: $($s.ConfigPath) -> $($s.CorePath)"
                }
            }
        } else {
            Write-Output "WOULD SWAP PHYSICAL STORAGE: $($s.ConfigPath) -> $($s.CorePath) (with Junction)"
        }
    }
}
