$Command = "cd /mnt/d/lidar && chmod +x scripts/*.sh && ./scripts/run_wsl_gazebo_robot_gui.sh"

Start-Process -FilePath "cmd.exe" -ArgumentList @(
    "/k",
    "wsl.exe -d Ubuntu-22.04 -- bash -lc ""$Command"""
)

Write-Host "Started WSL Gazebo GUI in a visible terminal."
Write-Host "If WSLg is working, a Gazebo window should appear separately."
