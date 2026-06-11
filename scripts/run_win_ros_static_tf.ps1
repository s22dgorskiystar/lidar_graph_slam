. "$PSScriptRoot\win_ros_common.ps1"

Invoke-WinRosCommand @(
    "ros2",
    "run",
    "tf2_ros",
    "static_transform_publisher",
    "0.12",
    "0",
    "0.12",
    "0",
    "0",
    "0",
    "base_link",
    "laser_frame",
    "--ros-args",
    "-p",
    "use_sim_time:=true"
)
