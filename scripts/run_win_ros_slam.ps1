. "$PSScriptRoot\win_ros_common.ps1"

Invoke-WinRosCommand @(
    "ros2",
    "run",
    "slam_toolbox",
    "async_slam_toolbox_node",
    "--ros-args",
    "--params-file",
    $Script:SlamConfig
)
