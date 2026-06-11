param(
    [int]$DurationSec = 360,
    [int]$IntervalSec = 4
)

$Root = "D:\lidar"
$Viewer = Join-Path $Root "results\maps\live_wsl_slam_viewer.html"
$OutLog = Join-Path $Root ".tmp_wsl_live_runner.out.log"
$ErrLog = Join-Path $Root ".tmp_wsl_live_runner.err.log"
$BashCommand = "cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_slam_live_map.sh $DurationSec $IntervalSec"

Start-Process -FilePath "wsl.exe" `
    -ArgumentList @("-d", "Ubuntu-22.04", "--", "bash", "-lc", $BashCommand) `
    -WindowStyle Hidden `
    -RedirectStandardOutput $OutLog `
    -RedirectStandardError $ErrLog

Start-Sleep -Seconds 2
Start-Process $Viewer

Write-Host "Live map viewer opened:"
Write-Host "  $Viewer"
Write-Host "Live map image:"
Write-Host "  D:\lidar\results\maps\live_wsl_slam_map.png"
Write-Host "Stop command:"
Write-Host "  wsl.exe -d Ubuntu-22.04 -- bash -lc 'cd /mnt/d/lidar && ./scripts/stop_wsl.sh'"
