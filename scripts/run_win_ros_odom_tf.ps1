. "$PSScriptRoot\win_ros_common.ps1"

Initialize-WinRosShell
& (Get-WinRosPythonPath) -m lidar_slam_robot.odom_to_tf --ros-args -p use_sim_time:=true
