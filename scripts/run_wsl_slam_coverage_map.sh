#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
OUT_DIR="${ROOT_DIR}/results/maps"
DURATION_SEC="${1:-300}"
STAMP="$(date +%Y%m%d_%H%M%S)"
PREFIX="${OUT_DIR}/wsl_coverage_map_${STAMP}"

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
  autostart_drive:=false \
  gz_args:="-r -s" \
  >"${ROOT_DIR}/.tmp_wsl_coverage_slam.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_coverage_slam.err.log" &
LAUNCH_PID="$!"

cleanup() {
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_coverage_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_coverage_scan.err.log" &

sleep 3

ros2 run lidar_slam_robot coverage_commander --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_coverage_drive.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_coverage_drive.err.log" &

sleep "${DURATION_SEC}"

python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${PREFIX}" --timeout 60

echo "Saved WSL coverage SLAM map:"
echo "  ${PREFIX}.pgm"
echo "  ${PREFIX}.yaml"
