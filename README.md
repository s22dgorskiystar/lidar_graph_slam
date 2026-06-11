# LiDAR SLAM Robot for Gazebo and ROS 2 Humble

Minimal training project for running a mobile robot with 2D LiDAR in Gazebo and ROS 2 Humble.

## Project Layout

```text
ros2_ws/
  src/
    lidar_slam_robot/
      config/      # bridge, SLAM Toolbox, RViz
      launch/      # Gazebo + SLAM launch
      models/      # robot SDF model
      worlds/      # room SDF world
      lidar_slam_robot/
        keyboard_teleop.py
        odom_to_tf.py
        patrol_commander.py
scripts/
  build_wsl.sh
  run_sim_wsl.sh
  run_fast_wsl.sh
  run_teleop_wsl.sh
  save_map_wsl.sh
  start_win_gz_empty.ps1
  start_win_gz_project.ps1
  start_win_gz_project_with_teleop.ps1
  stop_win_gz.ps1
```

## Ubuntu VM Quick Start

For the most stable Gazebo GUI and SLAM behavior, run this project inside an Ubuntu 22.04 VM and keep the project on the VM disk, for example in `~/lidar`, not on a shared Windows mount.

Recommended VM baseline:

```text
Ubuntu 22.04 Desktop
4 vCPU
8 GB RAM
60+ GB disk
3D acceleration enabled
```

Inside Ubuntu:

```bash
cd ~/lidar
./scripts/install_ubuntu_vm_deps.sh
source /opt/ros/humble/setup.bash
./scripts/build_linux.sh
```

## Linux Requirements

Tested with Ubuntu 22.04, ROS 2 Humble and Gazebo through `ros_gz`.

```bash
sudo apt update
sudo apt install -y \
  ros-humble-ros-gz \
  ros-humble-slam-toolbox \
  ros-humble-rviz2 \
  ros-humble-nav2-map-server \
  python3-colcon-common-extensions
```

## Build

From Ubuntu VM or native Linux:

```bash
cd ~/lidar
./scripts/build_linux.sh
```

From PowerShell into a Linux shell:

```powershell
wsl.exe -- bash -lc "cd /mnt/d/lidar && ./scripts/build_wsl.sh"
```

## Run Simulation

From Ubuntu VM or native Linux:

```bash
cd ~/lidar
./scripts/run_sim_linux.sh
```

Existing WSL entrypoint:

```bash
cd /mnt/d/lidar
./scripts/run_sim_wsl.sh
```

Useful options:

```bash
./scripts/run_sim_linux.sh use_rviz:=true
./scripts/run_sim_linux.sh use_slam:=false
./scripts/run_sim_linux.sh autostart_drive:=true
./scripts/run_sim_linux.sh gz_args:="-r -s" use_rviz:=false
```

For the highest Gazebo FPS while driving manually:

```bash
./scripts/run_fast_linux.sh
```

This disables RViz and SLAM, but keeps Gazebo, the robot, odometry, LiDAR bridge and `/cmd_vel` control.

The default LiDAR profile uses `20` horizontal rays at `30 Hz`.
Increase these values in `ros2_ws/src/lidar_slam_robot/models/lidar_bot/model.sdf` only if FPS is acceptable.

## Keyboard Control

Run the simulation in one terminal. In a second Ubuntu terminal run:

```bash
cd ~/lidar
./scripts/run_teleop_linux.sh
```

Controls:

```text
w / s        forward / backward
a / d        turn left / right
space or x   stop
+ / -        change linear speed
[ / ]        change angular speed
h            show help
Ctrl+C       exit
```

Do not start the teleop node together with `autostart_drive:=true`, because both nodes publish to `/cmd_vel`.

## Save Map

After SLAM is running:

```bash
cd ~/lidar
./scripts/save_map_linux.sh
```

The map is saved to `results/maps/`.

## Scenario Data Collection

Three Gazebo scenarios are available for repeatable SLAM experiments:

- `empty` - 20 x 20 m empty room with external walls only.
- `obstacle` - same room with separate boxes and columns.
- `complex` - room with internal partitions and obstacles.

Run a scenario and save the resulting SLAM map:

```bash
cd ~/lidar
./scripts/run_wsl_slam_scenario_map.sh empty 180
./scripts/run_wsl_slam_scenario_map.sh obstacle 180
./scripts/run_wsl_slam_scenario_map.sh complex 300
```

The first argument selects the room, the second argument sets experiment duration in seconds.
For each run the script starts the waypoint route controller, records experimental ROS topics
to `results/bags/`, writes run metadata to `results/metadata/`, and saves the final map to
`results/maps/` with the scenario name in the file prefix.

## Native Windows Gazebo Test

This project also includes a separate native Windows `gz-sim` test environment in `D:\lidar\.win-gz`.
It is only for checking whether Gazebo GUI behaves better on Windows than under WSLg.

Start the built-in empty world on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_empty.ps1
```

Start your project world with the room and embedded `lidar_bot` on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_project.ps1
```

Start the same world together with keyboard control:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_project_with_teleop.ps1
```

Save a report-ready robot trajectory from Gazebo odometry:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\save_win_gz_trajectory.ps1 -DurationSec 30
```

Move the robot while the script is recording. The output files are saved to `D:\lidar\results\trajectory`:

- `trajectory_*.csv` contains odometry coordinates.
- `trajectory_*.svg` contains the trajectory line.
- `trajectory_*_map.svg` contains the top-down room map with walls, objects and the robot trajectory.

Stop all native Windows Gazebo processes:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\stop_win_gz.ps1
```
