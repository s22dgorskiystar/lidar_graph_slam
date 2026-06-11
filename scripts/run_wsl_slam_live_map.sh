#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
OUT_DIR="${ROOT_DIR}/results/maps"
DURATION_SEC="${1:-360}"
INTERVAL_SEC="${2:-4}"
PREFIX="${OUT_DIR}/live_wsl_slam_map"
STATUS_FILE="${OUT_DIR}/live_wsl_slam_status.txt"
STAMP="$(date +%Y%m%d_%H%M%S)"
FINAL_PREFIX="${OUT_DIR}/wsl_live_map_${STAMP}"

mkdir -p "${OUT_DIR}"
"${ROOT_DIR}/scripts/stop_wsl.sh" || true

source /opt/ros/humble/setup.bash
if [[ ! -f "${WS_DIR}/install/setup.bash" ]]; then
  "${ROOT_DIR}/scripts/build_wsl.sh"
fi
source "${WS_DIR}/install/setup.bash"

echo "Starting WSL SLAM live map at $(date)" >"${STATUS_FILE}"

ros2 launch lidar_slam_robot sim_slam.launch.py \
  use_rviz:=false \
  use_slam:=true \
  autostart_drive:=false \
  gz_args:="-r -s" \
  >"${ROOT_DIR}/.tmp_wsl_live_slam.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_live_slam.err.log" &
LAUNCH_PID="$!"

cleanup() {
  echo "Stopping WSL SLAM live map at $(date)" >>"${STATUS_FILE}"
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_live_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_live_scan.err.log" &

sleep 3

ros2 run lidar_slam_robot coverage_commander --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_live_drive.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_live_drive.err.log" &

END_TIME=$((SECONDS + DURATION_SEC))
while (( SECONDS < END_TIME )); do
  if python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${PREFIX}" --timeout 10 --png \
    >"${ROOT_DIR}/.tmp_wsl_live_save.out.log" \
    2>"${ROOT_DIR}/.tmp_wsl_live_save.err.log"; then
    echo "Updated $(date '+%H:%M:%S'), remaining $((END_TIME - SECONDS)) s" >"${STATUS_FILE}"
  else
    echo "Waiting for map service $(date '+%H:%M:%S')" >"${STATUS_FILE}"
  fi
  sleep "${INTERVAL_SEC}"
done

python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${FINAL_PREFIX}" --timeout 30 --png
echo "Finished at $(date). Final map: ${FINAL_PREFIX}.png" >"${STATUS_FILE}"

