#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"
MAP_OUT_DIR="${ROOT_DIR}/results/maps"
BAG_OUT_DIR="${ROOT_DIR}/results/bags"
META_OUT_DIR="${ROOT_DIR}/results/metadata"
SCENARIO="${1:-complex}"
DURATION_SEC="${2:-300}"
MAX_LINEAR_SPEED_MPS="${3:-0.38}"
LINEAR_GAIN="${4:-0.24}"
SCAN_RATE_HZ="${5:-15.0}"
STAMP="$(date +%Y%m%d_%H%M%S)"

case "${SCENARIO}" in
  empty)
    WORLD_PATH="${WS_DIR}/src/lidar_slam_robot/worlds/empty_room.sdf"
    ;;
  obstacle)
    WORLD_PATH="${WS_DIR}/src/lidar_slam_robot/worlds/obstacle_room.sdf"
    ;;
  complex)
    WORLD_PATH="${WS_DIR}/src/lidar_slam_robot/worlds/slam_room.sdf"
    ;;
  *)
    echo "Unknown scenario: ${SCENARIO}" >&2
    echo "Use one of: empty, obstacle, complex" >&2
    exit 2
    ;;
esac

MAP_PREFIX="${MAP_OUT_DIR}/wsl_${SCENARIO}_map_${STAMP}"
BAG_DIR="${BAG_OUT_DIR}/${SCENARIO}_${STAMP}"
META_PATH="${META_OUT_DIR}/${SCENARIO}_${STAMP}.txt"
BAG_PID=""
DRIVE_PID=""
PATH_PID=""
SCAN_PID=""

mkdir -p "${MAP_OUT_DIR}" "${BAG_OUT_DIR}" "${META_OUT_DIR}"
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
  world:="${WORLD_PATH}" \
  >"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_slam.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_slam.err.log" &
LAUNCH_PID="$!"

cleanup() {
  if [[ -n "${BAG_PID}" ]]; then
    kill "${BAG_PID}" 2>/dev/null || true
    wait "${BAG_PID}" 2>/dev/null || true
  fi
  if [[ -n "${DRIVE_PID}" ]]; then
    kill "${DRIVE_PID}" 2>/dev/null || true
    wait "${DRIVE_PID}" 2>/dev/null || true
  fi
  if [[ -n "${PATH_PID}" ]]; then
    kill "${PATH_PID}" 2>/dev/null || true
    wait "${PATH_PID}" 2>/dev/null || true
  fi
  if [[ -n "${SCAN_PID}" ]]; then
    kill "${SCAN_PID}" 2>/dev/null || true
    wait "${SCAN_PID}" 2>/dev/null || true
  fi
  "${ROOT_DIR}/scripts/stop_wsl.sh" || true
  wait "${LAUNCH_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 12

ros2 run lidar_slam_robot odom_path_publisher --ros-args -p use_sim_time:=true \
  >"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_path.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_path.err.log" &
PATH_PID="$!"

ros2 run lidar_slam_robot ideal_scan_publisher --ros-args \
  -p use_sim_time:=true \
  -p world_path:="${WORLD_PATH}" \
  -p rate:="${SCAN_RATE_HZ}" \
  >"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_scan.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_scan.err.log" &
SCAN_PID="$!"

sleep 3

cat >"${META_PATH}" <<EOF
scenario=${SCENARIO}
world=${WORLD_PATH}
duration_sec=${DURATION_SEC}
timestamp=${STAMP}
motion_node=coverage_commander
motion_mode=predefined_waypoint_route
max_linear_speed_mps=${MAX_LINEAR_SPEED_MPS}
max_angular_speed_radps=1.15
linear_gain=${LINEAR_GAIN}
scan_source=ideal_scan_publisher
scan_rate_hz=${SCAN_RATE_HZ}
recorded_topics=/clock /scan /odom /cmd_vel /tf /tf_static /map /robot_path
map_prefix=${MAP_PREFIX}
bag_dir=${BAG_DIR}
EOF

ros2 bag record \
  -o "${BAG_DIR}" \
  /clock /scan /odom /cmd_vel /tf /tf_static /map /robot_path \
  >"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_bag.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_bag.err.log" &
BAG_PID="$!"

sleep 2

ros2 run lidar_slam_robot coverage_commander --ros-args -p use_sim_time:=true \
  -p max_linear:="${MAX_LINEAR_SPEED_MPS}" \
  -p linear_gain:="${LINEAR_GAIN}" \
  >"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_drive.out.log" \
  2>"${ROOT_DIR}/.tmp_wsl_${SCENARIO}_drive.err.log" &
DRIVE_PID="$!"

sleep "${DURATION_SEC}"

kill "${BAG_PID}" 2>/dev/null || true
wait "${BAG_PID}" 2>/dev/null || true

python3 "${ROOT_DIR}/scripts/save_wsl_dynamic_map.py" -f "${MAP_PREFIX}" --timeout 60

echo "Saved ${SCENARIO} SLAM map:"
echo "  ${MAP_PREFIX}.pgm"
echo "  ${MAP_PREFIX}.yaml"
echo "Saved experimental rosbag:"
echo "  ${BAG_DIR}"
echo "Saved scenario metadata:"
echo "  ${META_PATH}"
