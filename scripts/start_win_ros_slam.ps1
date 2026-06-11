$bridgeStartScript = Join-Path $PSScriptRoot "start_win_ros_bridge.ps1"
$slamScript = Join-Path $PSScriptRoot "run_win_ros_slam.ps1"
$slamActivateScript = Join-Path $PSScriptRoot "activate_win_ros_slam.ps1"

& powershell -ExecutionPolicy Bypass -File $bridgeStartScript

Start-Sleep -Seconds 5

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $slamScript
) -WindowStyle Hidden

Start-Sleep -Seconds 6

& powershell -ExecutionPolicy Bypass -File $slamActivateScript
