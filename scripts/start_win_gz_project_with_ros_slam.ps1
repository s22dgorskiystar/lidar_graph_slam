$gazeboScript = Join-Path $PSScriptRoot "start_win_gz_project_with_teleop.ps1"
$rosScript = Join-Path $PSScriptRoot "start_win_ros_slam.ps1"

& powershell -ExecutionPolicy Bypass -File $gazeboScript

Start-Sleep -Seconds 8

& powershell -ExecutionPolicy Bypass -File $rosScript
