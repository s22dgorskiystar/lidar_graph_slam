#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
OUT_DIR="${ROOT_DIR}/results/maps"
DURATION_SEC="${1:-45}"
STAMP="$(date +%Y%m%d_%H%M%S)"
PREFIX="${OUT_DIR}/wsl_slam_map_${STAMP}"

mkdir -p "${OUT_DIR}"
"${ROOT_DIR}/scripts/stop_wsl.sh" || true

source /opt/ros/humble/setup.bash
if [[ ! -f "${WS_DIR}/install/setup.bash" ]]; then
  "${ROOT_DIR}/scripts/build_wsl.sh"
fi
source "${WS_DIR}/install/setup.bash"

ros2 launch lidar_slam_robot sim_slam.launch.py \
  use_rviz:=false \
  use_slam:=true \
  autostart_drive:=true \
  gz_args:="-r -s" \
  >"${ROOT_DIR}/.tmp_wsl_slam_ready.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_slam_ready.err.log" &
LAUNCH_PID="$!"

cleanup() {
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_ideal_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_ideal_scan.err.log" &

sleep "${DURATION_SEC}"

ros2 run nav2_map_server map_saver_cli -f "${PREFIX}"

echo "Saved WSL SLAM map:"
echo "  ${PREFIX}.pgm"
echo "  ${PREFIX}.yaml"
