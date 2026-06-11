#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
MAP_DIR="${ROOT_DIR}/results/maps"
TRAJ_DIR="${ROOT_DIR}/results/trajectory"
DURATION_SEC="${1:-320}"
ROUTE_VARIANT="${2:-coverage}"
OUTPUT_LABEL="${3:-$ROUTE_VARIANT}"
STAMP="$(date +%Y%m%d_%H%M%S)"
PREFIX="${MAP_DIR}/wsl_${OUTPUT_LABEL}_map_${STAMP}"
TRAJECTORY_CSV="${TRAJ_DIR}/wsl_${OUTPUT_LABEL}_trajectory_${STAMP}.csv"
OVERLAY_PNG="${MAP_DIR}/wsl_${OUTPUT_LABEL}_map_trajectory_${STAMP}.png"
RANGE_NOISE_STDDEV="${LIDAR_RANGE_NOISE_STDDEV:-0.025}"
RANGE_DROPOUT_PROBABILITY="${LIDAR_RANGE_DROPOUT_PROBABILITY:-0.012}"
POSE_NOISE_STDDEV="${LIDAR_POSE_NOISE_STDDEV:-0.01}"
YAW_NOISE_STDDEV="${LIDAR_YAW_NOISE_STDDEV:-0.003}"
RANGE_MAX="${LIDAR_RANGE_MAX:-12.0}"
SCAN_RATE_HZ="${LIDAR_SCAN_RATE_HZ:-30.0}"
RECORD_MIN_DISTANCE="${ODOM_RECORD_MIN_DISTANCE:-0.0}"
WORLD_PATH="${SLAM_WORLD_PATH:-}"

mkdir -p "${MAP_DIR}" "${TRAJ_DIR}"
"${ROOT_DIR}/scripts/stop_wsl.sh" || true

source /opt/ros/humble/setup.bash
if [[ ! -f "${WS_DIR}/install/setup.bash" ]]; then
  "${ROOT_DIR}/scripts/build_wsl.sh"
fi
source "${WS_DIR}/install/setup.bash"

BRIDGE_CONFIG="${WS_DIR}/install/lidar_slam_robot/share/lidar_slam_robot/config/bridge_wsl_visual.yaml"

ros2 launch lidar_slam_robot sim_slam.launch.py \
  use_rviz:=false \
  use_slam:=true \
  autostart_drive:=false \
  bridge_config:="${BRIDGE_CONFIG}" \
  ${WORLD_PATH:+world:="${WORLD_PATH}"} \
  gz_args:="-r -s" \
  >"${ROOT_DIR}/.tmp_wsl_trajectory_slam.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_trajectory_slam.err.log" &
LAUNCH_PID="$!"

cleanup() {
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args \
  -p use_sim_time:=true \
  ${WORLD_PATH:+-p world_path:="${WORLD_PATH}"} \
  -p range_max:="${RANGE_MAX}" \
  -p range_noise_stddev:="${RANGE_NOISE_STDDEV}" \
  -p range_dropout_probability:="${RANGE_DROPOUT_PROBABILITY}" \
  -p pose_noise_stddev:="${POSE_NOISE_STDDEV}" \
  -p yaw_noise_stddev:="${YAW_NOISE_STDDEV}" \
  -p rate:="${SCAN_RATE_HZ}" \
  >"${ROOT_DIR}/.tmp_wsl_trajectory_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_trajectory_scan.err.log" &

python3 "${ROOT_DIR}/scripts/record_wsl_odom_csv.py" \
  -o "${TRAJECTORY_CSV}" \
  --duration "$((DURATION_SEC + 20))" \
  --min-distance "${RECORD_MIN_DISTANCE}" \
  >"${ROOT_DIR}/.tmp_wsl_trajectory_record.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_trajectory_record.err.log" &
RECORD_PID="$!"

sleep 3

ros2 run lidar_slam_robot coverage_commander --ros-args -p use_sim_time:=true -p route_variant:="${ROUTE_VARIANT}" \
  >"${ROOT_DIR}/.tmp_wsl_trajectory_drive.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_trajectory_drive.err.log" &

sleep "${DURATION_SEC}"

python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${PREFIX}" --timeout 60 --png

wait "${RECORD_PID}" 2>/dev/null || true

python3 "${ROOT_DIR}/scripts/render_wsl_map_trajectory.py" \
  --map-yaml "${PREFIX}.yaml" \
  --trajectory-csv "${TRAJECTORY_CSV}" \
  -o "${OVERLAY_PNG}" \
  --scale 3

echo "Saved autonomous SLAM test:"
echo "  Map PGM:       ${PREFIX}.pgm"
echo "  Map YAML:      ${PREFIX}.yaml"
echo "  Map PNG:       ${PREFIX}.png"
echo "  Odometry CSV:  ${TRAJECTORY_CSV}"
echo "  Overlay PNG:   ${OVERLAY_PNG}"
echo "  World:         ${WORLD_PATH:-default slam_room.sdf}"
echo "  LiDAR:         max_range=${RANGE_MAX} m, rate=${SCAN_RATE_HZ} Hz, noise=${RANGE_NOISE_STDDEV} m, dropout=${RANGE_DROPOUT_PROBABILITY}, pose=${POSE_NOISE_STDDEV} m, yaw=${YAW_NOISE_STDDEV} rad"
echo "  Odometry log:  min_distance=${RECORD_MIN_DISTANCE} m"
