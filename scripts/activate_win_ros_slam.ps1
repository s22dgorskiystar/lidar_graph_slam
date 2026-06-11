. "$PSScriptRoot\win_ros_common.ps1"

Invoke-WinRosCommand @(
    "ros2",
    "lifecycle",
    "set",
    "/slam_toolbox",
    "configure"
)

Start-Sleep -Seconds 2

Invoke-WinRosCommand @(
    "ros2",
    "lifecycle",
    "set",
    "/slam_toolbox",
    "activate"
)
