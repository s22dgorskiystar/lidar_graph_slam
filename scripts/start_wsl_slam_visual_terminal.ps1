$Command = 'cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_slam_visual.sh'
$Escaped = $Command.Replace('"', '\"')

Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "wsl.exe -d Ubuntu-22.04 -- bash -lc ""$Escaped"""
)

Write-Host "Started WSL visual SLAM in a visible terminal."
Write-Host "RViz should open as a separate WSLg window."
