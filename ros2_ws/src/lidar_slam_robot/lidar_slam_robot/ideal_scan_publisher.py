import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

import rclpy
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


def yaw_from_quaternion(q) -> float:
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def parse_vector(text: str, count: int) -> list[float]:
    values = [float(part) for part in text.strip().split()]
    while len(values) < count:
        values.append(0.0)
    return values[:count]


def rotate_point(x: float, y: float, yaw: float) -> tuple[float, float]:
    c = math.cos(yaw)
    s = math.sin(yaw)
    return c * x - s * y, s * x + c * y


class IdealScanPublisher(Node):
    def __init__(self) -> None:
        super().__init__("ideal_scan_publisher")
        self.declare_parameter("world_path", "")
        self.declare_parameter("start_x", -8.2)
        self.declare_parameter("start_y", -8.2)
        self.declare_parameter("laser_x", 0.075)
        self.declare_parameter("laser_y", 0.0)
        self.declare_parameter("frame_id", "laser_frame")
        self.declare_parameter("samples", 360)
        self.declare_parameter("rate", 15.0)
        self.declare_parameter("range_min", 0.12)
        self.declare_parameter("range_max", 12.0)
        self.declare_parameter("range_noise_stddev", 0.025)
        self.declare_parameter("range_dropout_probability", 0.012)
        self.declare_parameter("pose_noise_stddev", 0.01)
        self.declare_parameter("yaw_noise_stddev", 0.003)

        world_path = str(self.get_parameter("world_path").value)
        if not world_path:
            pkg_share = Path(get_package_share_directory("lidar_slam_robot"))
            world_path = str(pkg_share / "worlds" / "slam_room.sdf")

        self.start_x = float(self.get_parameter("start_x").value)
        self.start_y = float(self.get_parameter("start_y").value)
        self.laser_x = float(self.get_parameter("laser_x").value)
        self.laser_y = float(self.get_parameter("laser_y").value)
        self.frame_id = str(self.get_parameter("frame_id").value)
        self.samples = int(self.get_parameter("samples").value)
        self.range_min = float(self.get_parameter("range_min").value)
        self.range_max = float(self.get_parameter("range_max").value)
        self.range_noise_stddev = float(self.get_parameter("range_noise_stddev").value)
        self.range_dropout_probability = float(self.get_parameter("range_dropout_probability").value)
        self.pose_noise_stddev = float(self.get_parameter("pose_noise_stddev").value)
        self.yaw_noise_stddev = float(self.get_parameter("yaw_noise_stddev").value)
        self.angle_min = -math.pi
        self.angle_max = math.pi
        self.angle_increment = (self.angle_max - self.angle_min) / float(self.samples - 1)
        self.rng = random.Random()

        self.segments: list[tuple[float, float, float, float]] = []
        self.load_world_obstacles(Path(world_path))

        self.last_odom: Odometry | None = None
        self.publisher = self.create_publisher(LaserScan, "/scan", 10)
        self.subscription = self.create_subscription(Odometry, "/odom", self.on_odom, 10)
        rate = max(float(self.get_parameter("rate").value), 1.0)
        self.timer = self.create_timer(1.0 / rate, self.on_timer)
        self.get_logger().info(f"Loaded {len(self.segments)} obstacle segments from {world_path}")

    def load_world_obstacles(self, world_path: Path) -> None:
        root = ET.parse(world_path).getroot()
        for model in root.findall(".//world/model"):
            model_name = model.attrib.get("name", "")
            if model_name in {"floor", "start_marker"}:
                continue
            model_pose = parse_vector(model.findtext("pose", "0 0 0 0 0 0"), 6)
            for geom_parent in model.findall(".//collision"):
                pose = parse_vector(geom_parent.findtext("pose", "0 0 0 0 0 0"), 6)
                x = model_pose[0] + pose[0]
                y = model_pose[1] + pose[1]
                yaw = model_pose[5] + pose[5]
                box = geom_parent.find("./geometry/box/size")
                if box is not None:
                    sx, sy, _ = parse_vector(box.text or "", 3)
                    self.add_box(x, y, sx, sy, yaw)
                    continue
                cylinder = geom_parent.find("./geometry/cylinder/radius")
                if cylinder is not None:
                    radius = float(cylinder.text or "0")
                    self.add_circle(x, y, radius, 24)

    def add_box(self, cx: float, cy: float, sx: float, sy: float, yaw: float) -> None:
        corners = [
            (-sx / 2.0, -sy / 2.0),
            (sx / 2.0, -sy / 2.0),
            (sx / 2.0, sy / 2.0),
            (-sx / 2.0, sy / 2.0),
        ]
        world = []
        for x, y in corners:
            rx, ry = rotate_point(x, y, yaw)
            world.append((cx + rx, cy + ry))
        for i in range(len(world)):
            x1, y1 = world[i]
            x2, y2 = world[(i + 1) % len(world)]
            self.segments.append((x1, y1, x2, y2))

    def add_circle(self, cx: float, cy: float, radius: float, sides: int) -> None:
        points = []
        for i in range(sides):
            angle = 2.0 * math.pi * i / sides
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        for i in range(sides):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % sides]
            self.segments.append((x1, y1, x2, y2))

    def on_odom(self, msg: Odometry) -> None:
        self.last_odom = msg

    def on_timer(self) -> None:
        if self.last_odom is None:
            return

        pose = self.last_odom.pose.pose
        robot_yaw = yaw_from_quaternion(pose.orientation) + self.rng.gauss(0.0, self.yaw_noise_stddev)
        laser_dx, laser_dy = rotate_point(self.laser_x, self.laser_y, robot_yaw)
        origin_x = self.start_x + pose.position.x + laser_dx + self.rng.gauss(0.0, self.pose_noise_stddev)
        origin_y = self.start_y + pose.position.y + laser_dy + self.rng.gauss(0.0, self.pose_noise_stddev)

        scan = LaserScan()
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.header.frame_id = self.frame_id
        scan.angle_min = self.angle_min
        scan.angle_max = self.angle_max
        scan.angle_increment = self.angle_increment
        scan.range_min = self.range_min
        scan.range_max = self.range_max
        scan.scan_time = 0.0
        scan.time_increment = 0.0

        ranges = []
        for i in range(self.samples):
            angle = robot_yaw + self.angle_min + i * self.angle_increment
            distance = self.cast_ray(origin_x, origin_y, math.cos(angle), math.sin(angle))
            ranges.append(self.apply_sensor_noise(distance))
        scan.ranges = ranges
        self.publisher.publish(scan)

    def apply_sensor_noise(self, distance: float) -> float:
        if self.range_dropout_probability > 0.0 and self.rng.random() < self.range_dropout_probability:
            return self.range_max
        if distance >= self.range_max:
            return self.range_max
        if self.range_noise_stddev > 0.0:
            distance += self.rng.gauss(0.0, self.range_noise_stddev)
        return min(max(distance, self.range_min), self.range_max)

    def cast_ray(self, ox: float, oy: float, dx: float, dy: float) -> float:
        best = self.range_max
        for x1, y1, x2, y2 in self.segments:
            sx = x2 - x1
            sy = y2 - y1
            denom = dx * sy - dy * sx
            if abs(denom) < 1e-9:
                continue
            qx = x1 - ox
            qy = y1 - oy
            t = (qx * sy - qy * sx) / denom
            u = (qx * dy - qy * dx) / denom
            if t >= self.range_min and 0.0 <= u <= 1.0 and t < best:
                best = t
        return best


def main() -> None:
    rclpy.init()
    node = IdealScanPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
