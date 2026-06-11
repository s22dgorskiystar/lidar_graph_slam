#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
OUT_DIR="${ROOT_DIR}/results/intermediate_maps"
TRAJ_DIR="${ROOT_DIR}/results/trajectory"

DURATION_SEC="${1:-90}"
INTERVAL_SEC="${2:-15}"
ROUTE_VARIANT="${3:-coverage}"
OUTPUT_LABEL="${4:-intermediate}"
STAMP="$(date +%Y%m%d_%H%M%S)"

RUN_DIR="${OUT_DIR}/${OUTPUT_LABEL}_${STAMP}"
MAP_PREFIX_BASE="${RUN_DIR}/map_${OUTPUT_LABEL}_${STAMP}"
TRAJECTORY_CSV="${TRAJ_DIR}/wsl_${OUTPUT_LABEL}_trajectory_${STAMP}.csv"
OVERLAY_PNG="${RUN_DIR}/final_map_trajectory_${OUTPUT_LABEL}_${STAMP}.png"
SUMMARY="${RUN_DIR}/summary.txt"

RANGE_NOISE_STDDEV="${LIDAR_RANGE_NOISE_STDDEV:-0.025}"
RANGE_DROPOUT_PROBABILITY="${LIDAR_RANGE_DROPOUT_PROBABILITY:-0.012}"
POSE_NOISE_STDDEV="${LIDAR_POSE_NOISE_STDDEV:-0.01}"
YAW_NOISE_STDDEV="${LIDAR_YAW_NOISE_STDDEV:-0.003}"
RANGE_MAX="${LIDAR_RANGE_MAX:-12.0}"
SCAN_RATE_HZ="${LIDAR_SCAN_RATE_HZ:-30.0}"
WORLD_PATH="${SLAM_WORLD_PATH:-}"

mkdir -p "${RUN_DIR}" "${TRAJ_DIR}"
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
  >"${RUN_DIR}/slam.out.log" \
  2>"${RUN_DIR}/slam.err.log" &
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
  >"${RUN_DIR}/scan.out.log" \
  2>"${RUN_DIR}/scan.err.log" &

python3 "${ROOT_DIR}/scripts/record_wsl_odom_csv.py" \
  -o "${TRAJECTORY_CSV}" \
  --duration "$((DURATION_SEC + 20))" \
  --min-distance 0.025 \
  >"${RUN_DIR}/trajectory_record.out.log" \
  2>"${RUN_DIR}/trajectory_record.err.log" &
RECORD_PID="$!"

sleep 3

ros2 run lidar_slam_robot coverage_commander --ros-args \
  -p use_sim_time:=true \
  -p route_variant:="${ROUTE_VARIANT}" \
  >"${RUN_DIR}/drive.out.log" \
  2>"${RUN_DIR}/drive.err.log" &

elapsed=0
index=1
while (( elapsed < DURATION_SEC )); do
  sleep "${INTERVAL_SEC}"
  elapsed=$((elapsed + INTERVAL_SEC))
  if (( elapsed > DURATION_SEC )); then
    elapsed="${DURATION_SEC}"
  fi
  step_prefix="${MAP_PREFIX_BASE}_t$(printf "%03d" "${elapsed}")"
  python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${step_prefix}" --timeout 20 --png \
    >"${RUN_DIR}/save_map_$(printf "%02d" "${index}").out.log" \
    2>"${RUN_DIR}/save_map_$(printf "%02d" "${index}").err.log" || true
  index=$((index + 1))
done

FINAL_PREFIX="${MAP_PREFIX_BASE}_final"
python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${FINAL_PREFIX}" --timeout 60 --png

wait "${RECORD_PID}" 2>/dev/null || true

python3 "${ROOT_DIR}/scripts/render_wsl_map_trajectory.py" \
  --map-yaml "${FINAL_PREFIX}.yaml" \
  --trajectory-csv "${TRAJECTORY_CSV}" \
  -o "${OVERLAY_PNG}" \
  --scale 3

cat >"${SUMMARY}" <<EOF
Run directory: ${RUN_DIR}
Duration: ${DURATION_SEC} sec
Interval: ${INTERVAL_SEC} sec
Route variant: ${ROUTE_VARIANT}
World: ${WORLD_PATH:-default slam_room.sdf}
LiDAR: max_range=${RANGE_MAX} m, rate=${SCAN_RATE_HZ} Hz, noise=${RANGE_NOISE_STDDEV} m, dropout=${RANGE_DROPOUT_PROBABILITY}, pose_noise=${POSE_NOISE_STDDEV} m, yaw_noise=${YAW_NOISE_STDDEV} rad
Trajectory CSV: ${TRAJECTORY_CSV}
Final map prefix: ${FINAL_PREFIX}
Final overlay PNG: ${OVERLAY_PNG}
EOF

echo "Saved intermediate SLAM run:"
echo "  Run dir:        ${RUN_DIR}"
echo "  Final map PNG:  ${FINAL_PREFIX}.png"
echo "  Final overlay:  ${OVERLAY_PNG}"
echo "  Trajectory CSV: ${TRAJECTORY_CSV}"
echo "  Summary:        ${SUMMARY}"
