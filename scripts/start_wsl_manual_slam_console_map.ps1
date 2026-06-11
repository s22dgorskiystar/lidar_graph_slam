$NoButton = $args -contains "-NoButton"

$Root = "D:\lidar"
$VisualCommand = 'cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_manual_slam_visual.sh'
$TeleopCommand = 'cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_teleop_wsl.sh'

$EscapedVisual = $VisualCommand.Replace('"', '\"')
$EscapedTeleop = $TeleopCommand.Replace('"', '\"')

Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "title Gazebo + SLAM + RViz && wsl.exe -d Ubuntu-22.04 -- bash -lc ""$EscapedVisual"""
)

Start-Sleep -Seconds 18

Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "title Robot keyboard control && wsl.exe -d Ubuntu-22.04 -- bash -lc ""$EscapedTeleop"""
)

if (-not $NoButton) {
    Start-Process -FilePath "powershell.exe" -ArgumentList @(
        "-ExecutionPolicy", "Bypass",
        "-File", (Join-Path $Root "scripts\wsl_manual_restart_button.ps1")
    )
}

Write-Host "Started manual WSL SLAM session."
Write-Host "Window 1: Gazebo + ROS 2 + RViz map visualization."
Write-Host "Window 2: keyboard control console."
Write-Host ""
Write-Host "Controls:"
Write-Host "  w/s       forward/backward"
Write-Host "  a/d       turn left/right"
Write-Host "  space/x   stop"
Write-Host "  + / -     linear speed"
Write-Host "  [ / ]     angular speed"
Write-Host ""
Write-Host "Stop:"
Write-Host "  wsl.exe -d Ubuntu-22.04 -- bash -lc 'cd /mnt/d/lidar && ./scripts/stop_wsl.sh'"
