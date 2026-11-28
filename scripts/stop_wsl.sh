#!/usr/bin/env bash
set -eo pipefail

pkill -f "ros2 launch lidar_slam_robot" || true
pkill -f "ruby /usr/bin/ign gazebo" || true
pkill -f "ign gazebo gui" || true
pkill -f "ign gazebo server" || true
pkill -f "ign gazebo" || true
pkill -f "parameter_bridge" || true
pkill -f "slam_toolbox" || true
pkill -f "robot_state_publisher" || true
pkill -f "odom_to_tf" || true
pkill -f "ideal_scan_publisher" || true
pkill -f "coverage_commander" || true
pkill -f "odom_path_publisher" || true
pkill -f "keyboard_teleop" || true
pkill -f "rviz2" || true

sleep 1
