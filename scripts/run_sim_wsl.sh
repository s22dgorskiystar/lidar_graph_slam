#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"

if [[ -x "${ROOT_DIR}/scripts/stop_wsl.sh" ]]; then
  "${ROOT_DIR}/scripts/stop_wsl.sh"
fi

source /opt/ros/humble/setup.bash
if [[ ! -f "${WS_DIR}/install/setup.bash" ]]; then
  "${ROOT_DIR}/scripts/build_wsl.sh"
fi

source "${WS_DIR}/install/setup.bash"
exec ros2 launch lidar_slam_robot sim_slam.launch.py "$@"
