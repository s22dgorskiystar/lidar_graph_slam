#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS_DIR="${ROOT_DIR}/ros2_ws"

source /opt/ros/humble/setup.bash
cd "${WS_DIR}"
colcon build --symlink-install
