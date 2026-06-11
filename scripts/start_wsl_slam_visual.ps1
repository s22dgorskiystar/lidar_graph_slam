$Root = "D:\lidar"
$OutLog = Join-Path $Root ".tmp_wsl_visual_runner.out.log"
$ErrLog = Join-Path $Root ".tmp_wsl_visual_runner.err.log"
$BashCommand = "cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_slam_visual.sh"

Start-Process -FilePath "wsl.exe" `
    -ArgumentList @("-d", "Ubuntu-22.04", "--", "bash", "-lc", $BashCommand) `
    -RedirectStandardOutput $OutLog `
    -RedirectStandardError $ErrLog

Write-Host "Started WSL visual SLAM."
Write-Host "Logs:"
Write-Host "  $OutLog"
Write-Host "  $ErrLog"
Write-Host "Stop:"
Write-Host "  wsl.exe -d Ubuntu-22.04 -- bash -lc 'cd /mnt/d/lidar && ./scripts/stop_wsl.sh'"
