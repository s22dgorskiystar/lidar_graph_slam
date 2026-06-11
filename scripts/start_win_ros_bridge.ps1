$stopScript = Join-Path $PSScriptRoot "stop_win_ros.ps1"
$bridgeScript = Join-Path $PSScriptRoot "run_win_ros_bridge.ps1"
$staticTfScript = Join-Path $PSScriptRoot "run_win_ros_static_tf.ps1"
$odomTfScript = Join-Path $PSScriptRoot "run_win_ros_odom_tf.ps1"

& powershell -ExecutionPolicy Bypass -File $stopScript

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $bridgeScript
) -WindowStyle Hidden

Start-Sleep -Seconds 3

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $staticTfScript
) -WindowStyle Hidden

Start-Sleep -Seconds 2

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $odomTfScript
) -WindowStyle Hidden
