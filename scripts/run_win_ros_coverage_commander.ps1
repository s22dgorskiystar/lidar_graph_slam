. "$PSScriptRoot\win_ros_common.ps1"

Initialize-WinRosShell
& (Get-WinRosPythonPath) -c "from lidar_slam_robot.coverage_commander import main; main()" --ros-args `
    -p use_sim_time:=true `
    -p route_variant:=coverage
