#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${ROOT_DIR}/results/maps"
STAMP="$(date +%Y%m%d_%H%M%S)"

source /opt/ros/humble/setup.bash
mkdir -p "${OUT_DIR}"
ros2 run nav2_map_server map_saver_cli -f "${OUT_DIR}/slam_map_${STAMP}"
