param(
    [int]$Port = 4789
)

$ErrorActionPreference = "SilentlyContinue"

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$MeshScript = "E:\AI\03_projects\agy-model-router\scripts\mesh-quota.mjs"
$BaseUrl = "http://127.0.0.1:$Port"

function Test-MeshServer {
    try {
        $resp = Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 2
        return [bool]$resp.ok
    } catch {
        return $false
    }
}

function Ensure-MeshServer {
    if (Test-MeshServer) { return $true }
    $nodeCmd = Get-Command node -ErrorAction SilentlyContinue
    if (-not $nodeCmd) { return $false }
    Start-Process -FilePath $nodeCmd.Source -ArgumentList "`"$MeshScript`" serve --port $Port" -WindowStyle Hidden
    for ($i = 0; $i -lt 10; $i++) {
        Start-Sleep -Milliseconds 300
        if (Test-MeshServer) { return $true }
    }
    return $false
}

function New-StatusIcon {
    param([System.Drawing.Color]$Color)
    $bmp = New-Object System.Drawing.Bitmap(16, 16)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.Clear([System.Drawing.Color]::Transparent)
    $brush = New-Object System.Drawing.SolidBrush($Color)
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 236, 255), 1.5)
    $g.FillEllipse($brush, 2, 2, 12, 12)
    $g.DrawEllipse($pen, 2, 2, 12, 12)
    $hIcon = $bmp.GetHicon()
    $icon = [System.Drawing.Icon]::FromHandle($hIcon)
    $g.Dispose()
    $brush.Dispose()
    $pen.Dispose()
    $bmp.Dispose()
    return $icon
}

function Update-TrayState {
    param(
        [System.Windows.Forms.NotifyIcon]$NotifyIcon,
        [switch]$Fresh
    )
    $suffix = if ($Fresh) { "?fresh=1" } else { "" }
    try {
        $data = Invoke-RestMethod -Uri "$BaseUrl/api/status$suffix" -TimeoutSec 15
        $g = $data.antigravity.geminiWeekly
        $c = $data.codex.remainingPct
        $cl = $data.claude.remainingPct

        $gStr = if ($null -ne $g) { "${g}%" } else { "NA" }
        $cStr = if ($null -ne $c) { "${c}%" } else { "NA" }
        $clStr = if ($null -ne $cl) { "${cl}%" } else { "NA" }

        $tip = "Mesh: Gem $gStr | Cdx $cStr | Cld $clStr"
        if ($tip.Length -gt 63) { $tip = $tip.Substring(0, 63) }
        $NotifyIcon.Text = $tip

        $minPct = 100
        if ($null -ne $g -and $g -lt $minPct) { $minPct = $g }
        if ($null -ne $c -and $c -lt $minPct) { $minPct = $c }

        if ($minPct -le 10) {
            $NotifyIcon.Icon = $script:IconRed
        } elseif ($minPct -le 35) {
            $NotifyIcon.Icon = $script:IconYellow
        } else {
            $NotifyIcon.Icon = $script:IconGreen
        }
    } catch {
        $NotifyIcon.Text = "Agent Mesh (Server offline)"
        $NotifyIcon.Icon = $script:IconYellow
    }
}

Ensure-MeshServer | Out-Null

$script:IconGreen  = New-StatusIcon ([System.Drawing.Color]::FromArgb(34, 197, 94))
$script:IconYellow = New-StatusIcon ([System.Drawing.Color]::FromArgb(245, 158, 11))
$script:IconRed    = New-StatusIcon ([System.Drawing.Color]::FromArgb(239, 68, 68))

$notifyIcon = New-Object System.Windows.Forms.NotifyIcon
$notifyIcon.Icon = $script:IconGreen
$notifyIcon.Text = "Agent Mesh Loading..."
$notifyIcon.Visible = $true

$menu = New-Object System.Windows.Forms.ContextMenuStrip

$miOpen = $menu.Items.Add("Open Quota Dashboard (127.0.0.1:$Port)")
$miOpen.Add_Click({
    Ensure-MeshServer | Out-Null
    Start-Process "$BaseUrl/"
})

$miRefresh = $menu.Items.Add("Refresh Quota Now")
$miRefresh.Add_Click({
    Ensure-MeshServer | Out-Null
    Update-TrayState -NotifyIcon $notifyIcon -Fresh
})

[void]$menu.Items.Add("-")

$miAgy = $menu.Items.Add("Launch Antigravity")
$miAgy.Add_Click({
    $exe = "$env:LOCALAPPDATA\Programs\antigravity\Antigravity.exe"
    if (Test-Path $exe) { Start-Process $exe }
})

$miCodex = $menu.Items.Add("Launch ChatGPT / Codex")
$miCodex.Add_Click({
    Start-Process explorer.exe "shell:AppsFolder\OpenAI.Codex_2p2nqsd0c76g0!App"
})

$miClaude = $menu.Items.Add("Launch Claude Desktop")
$miClaude.Add_Click({
    Start-Process explorer.exe "shell:AppsFolder\Claude_pzs8sxrjxfjjc!Claude"
})

$miDsh = $menu.Items.Add("Launch DeepSeek Harness")
$miDsh.Add_Click({
    $exe = "$env:LOCALAPPDATA\Programs\DeepSeek Harness\DeepSeek Harness.exe"
    if (Test-Path $exe) { Start-Process $exe }
})

[void]$menu.Items.Add("-")

$miSync = $menu.Items.Add("Sync 14 Shared Skills")
$miSync.Add_Click({
    Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"E:\AI\_governance\sync-agent-mesh.ps1`"" -WindowStyle Hidden
})

$miExit = $menu.Items.Add("Exit Mesh Tray")
$miExit.Add_Click({
    $timer.Stop()
    $notifyIcon.Visible = $false
    $notifyIcon.Dispose()
    [System.Windows.Forms.Application]::Exit()
})

$notifyIcon.ContextMenuStrip = $menu
$notifyIcon.Add_DoubleClick({
    Ensure-MeshServer | Out-Null
    Start-Process "$BaseUrl/"
})

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 120000
$timer.Add_Tick({
    Update-TrayState -NotifyIcon $notifyIcon
})
$timer.Start()

Update-TrayState -NotifyIcon $notifyIcon
[System.Windows.Forms.Application]::Run()
