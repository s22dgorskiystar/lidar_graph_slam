#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
BRIDGE_CONFIG="${WS_DIR}/install/lidar_slam_robot/share/lidar_slam_robot/config/bridge_wsl_visual.yaml"

export DISPLAY="${DISPLAY:-:0}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/mnt/wslg/runtime-dir}"
export PULSE_SERVER="${PULSE_SERVER:-/mnt/wslg/PulseServer}"
export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"

"${ROOT_DIR}/scripts/stop_wsl.sh" || true

source /opt/ros/humble/setup.bash
"${ROOT_DIR}/scripts/build_wsl.sh"
source "${WS_DIR}/install/setup.bash"

if [[ ! -f "${BRIDGE_CONFIG}" ]]; then
  echo "Bridge config not found: ${BRIDGE_CONFIG}" >&2
  exit 1
fi

ros2 launch lidar_slam_robot sim_slam.launch.py \
  use_rviz:=true \
  use_slam:=true \
  autostart_drive:=false \
  bridge_config:="${BRIDGE_CONFIG}" \
  gz_args:="-r -s" \
  >"${ROOT_DIR}/.tmp_wsl_visual_launch.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_visual_launch.err.log" &
LAUNCH_PID="$!"

cleanup() {
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_visual_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_visual_scan.err.log" &

ros2 run lidar_slam_robot odom_path_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_visual_path.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_visual_path.err.log" &

sleep 2

ros2 run lidar_slam_robot coverage_commander --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_visual_drive.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_visual_drive.err.log" &

echo "WSL visual SLAM is running."
echo "RViz should show /map, /scan, /robot_path and TF."
echo "Gazebo is running headless; RViz is the WSL visualization window."
echo "Press Ctrl+C here or run scripts/stop_wsl.sh to stop."

wait "${LAUNCH_PID}"
