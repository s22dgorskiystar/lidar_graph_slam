#!/usr/bin/env python3
import argparse
import csv
import math
import time
from pathlib import Path

import rclpy
from nav_msgs.msg import Odometry


def yaw_from_quaternion(q) -> float:
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--duration", type=float, default=300.0)
    parser.add_argument("--topic", default="/odom")
    parser.add_argument("--min-distance", type=float, default=0.025)
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rclpy.init()
    node = rclpy.create_node("record_wsl_odom_csv")
    deadline = time.monotonic() + args.duration
    last_xy: tuple[float, float] | None = None
    rows_written = 0

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "t_sec",
            "x_m",
            "y_m",
            "yaw_rad",
            "linear_x_mps",
            "angular_z_rps",
        ])

        def on_odom(msg: Odometry) -> None:
            nonlocal last_xy, rows_written
            pose = msg.pose.pose
            x = pose.position.x
            y = pose.position.y
            if last_xy is not None:
                if math.hypot(x - last_xy[0], y - last_xy[1]) < args.min_distance:
                    return
            last_xy = (x, y)
            stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            writer.writerow([
                f"{stamp:.6f}",
                f"{x:.6f}",
                f"{y:.6f}",
                f"{yaw_from_quaternion(pose.orientation):.6f}",
                f"{msg.twist.twist.linear.x:.6f}",
                f"{msg.twist.twist.angular.z:.6f}",
            ])
            rows_written += 1
            if rows_written % 25 == 0:
                f.flush()

        node.create_subscription(Odometry, args.topic, on_odom, 10)
        try:
            while rclpy.ok() and time.monotonic() < deadline:
                rclpy.spin_once(node, timeout_sec=0.2)
        except KeyboardInterrupt:
            pass

    node.get_logger().info(f"Saved {rows_written} odometry points to {out_path}")
    node.destroy_node()
    rclpy.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
