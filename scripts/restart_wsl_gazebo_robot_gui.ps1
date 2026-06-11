wsl.exe -d Ubuntu-22.04 -- bash -lc "pkill -f 'ign gazebo' || true; pkill -f 'ros2 launch lidar_slam_robot' || true; pkill -f 'keyboard_teleop' || true; pkill -f 'parameter_bridge' || true" 2>$null
wsl.exe --shutdown
Start-Sleep -Seconds 5

$GazeboCommand = "cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_gazebo_robot_gui.sh"
Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "wsl.exe -d Ubuntu-22.04 -- bash -lc ""$GazeboCommand"""
)

Start-Sleep -Seconds 25

$TeleopCommand = "cd /mnt/d/lidar && source /opt/ros/humble/setup.bash && source ros2_ws/install/setup.bash && ros2 run lidar_slam_robot keyboard_teleop"
Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "wsl.exe -d Ubuntu-22.04 -- bash -lc ""$TeleopCommand"""
)

Write-Host "Restarted WSL Gazebo GUI and keyboard teleop."
