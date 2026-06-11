#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"

export DISPLAY="${DISPLAY:-:0}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/mnt/wslg/runtime-dir}"
export PULSE_SERVER="${PULSE_SERVER:-/mnt/wslg/PulseServer}"
unset LIBGL_ALWAYS_SOFTWARE

"${ROOT_DIR}/scripts/stop_wsl.sh" || true

source /opt/ros/humble/setup.bash
if [[ ! -f "${WS_DIR}/install/setup.bash" ]]; then
  "${ROOT_DIR}/scripts/build_wsl.sh"
fi
source "${WS_DIR}/install/setup.bash"

BRIDGE_CONFIG="${WS_DIR}/install/lidar_slam_robot/share/lidar_slam_robot/config/bridge_wsl_visual.yaml"

echo "Starting Gazebo GUI from WSL..."
echo "DISPLAY=${DISPLAY}"
echo "WAYLAND_DISPLAY=${WAYLAND_DISPLAY}"
echo "XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR}"
echo ""
echo "Close this terminal or press Ctrl+C to stop Gazebo."

exec ros2 launch lidar_slam_robot sim_slam.launch.py \
  use_rviz:=false \
  use_slam:=false \
  autostart_drive:=false \
  bridge_config:="${BRIDGE_CONFIG}" \
  gz_args:="-r"
