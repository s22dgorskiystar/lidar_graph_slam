. "$PSScriptRoot\win_ros_common.ps1"

Get-Process -Name parameter_bridge,static_transform_publisher,async_slam_toolbox_node,map_saver_cli -ErrorAction SilentlyContinue | Stop-Process -Force

$rosPython = (Get-WinRosPythonPath)
Get-Process -Name python -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -eq $rosPython } |
    Stop-Process -Force
