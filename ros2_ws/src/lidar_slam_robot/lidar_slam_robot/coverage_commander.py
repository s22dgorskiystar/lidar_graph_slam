import math
from dataclasses import dataclass

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException


@dataclass(frozen=True)
class Waypoint:
    x: float
    y: float


def normalize_angle(angle: float) -> float:
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


def yaw_from_quaternion(q) -> float:
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


class CoverageCommander(Node):
    def __init__(self) -> None:
        super().__init__("coverage_commander")
        self.declare_parameter("start_x", -8.2)
        self.declare_parameter("start_y", -8.2)
        self.declare_parameter("goal_tolerance", 0.35)
        self.declare_parameter("max_linear", 0.38)
        self.declare_parameter("max_angular", 1.15)
        self.declare_parameter("linear_base", 0.16)
        self.declare_parameter("linear_gain", 0.24)
        self.declare_parameter("loop", False)
        self.declare_parameter("route_variant", "coverage")

        self.start_x = float(self.get_parameter("start_x").value)
        self.start_y = float(self.get_parameter("start_y").value)
        self.goal_tolerance = float(self.get_parameter("goal_tolerance").value)
        self.max_linear = float(self.get_parameter("max_linear").value)
        self.max_angular = float(self.get_parameter("max_angular").value)
        self.linear_base = float(self.get_parameter("linear_base").value)
        self.linear_gain = float(self.get_parameter("linear_gain").value)
        self.loop = bool(self.get_parameter("loop").value)
        self.route_variant = str(self.get_parameter("route_variant").value)

        coverage_route = [
            Waypoint(-8.8, -8.2),
            Waypoint(-8.8, -5.6),
            Waypoint(-8.8, -2.0),
            Waypoint(-8.7, 1.6),
            Waypoint(-8.6, 8.5),
            Waypoint(-5.8, 8.5),
            Waypoint(-2.0, 7.8),
            Waypoint(-2.0, 3.0),
            Waypoint(-1.0, 1.8),
            Waypoint(2.0, 1.8),
            Waypoint(2.0, -2.2),
            Waypoint(2.0, -7.8),
            Waypoint(5.0, -7.8),
            Waypoint(8.4, -7.4),
            Waypoint(8.5, -2.2),
            Waypoint(8.7, 1.8),
            Waypoint(8.8, 4.6),
            Waypoint(8.8, 8.6),
            Waypoint(6.0, 8.6),
            Waypoint(4.0, 9.25),
            Waypoint(2.2, 8.9),
            Waypoint(2.2, 5.8),
            Waypoint(8.8, 5.8),
            Waypoint(8.8, 2.0),
            Waypoint(2.0, 2.0),
            Waypoint(-1.5, 2.0),
            Waypoint(-5.5, 2.0),
            Waypoint(-8.7, 2.0),
        ]

        alternate_route = [
            Waypoint(-8.7, -7.8),
            Waypoint(-8.7, -3.0),
            Waypoint(-8.7, 2.0),
            Waypoint(-5.5, 2.0),
            Waypoint(-1.5, 2.0),
            Waypoint(2.0, 2.0),
            Waypoint(8.8, 2.0),
            Waypoint(8.8, 5.8),
            Waypoint(2.2, 5.8),
            Waypoint(2.2, 8.2),
            Waypoint(4.0, 9.25),
            Waypoint(6.0, 8.6),
            Waypoint(8.8, 8.6),
            Waypoint(8.8, 4.6),
            Waypoint(8.7, 1.8),
            Waypoint(8.5, -2.2),
            Waypoint(8.4, -7.4),
            Waypoint(5.0, -7.8),
            Waypoint(2.0, -7.8),
            Waypoint(2.0, -2.2),
            Waypoint(2.0, 1.8),
            Waypoint(-1.0, 1.8),
            Waypoint(-2.0, 3.0),
            Waypoint(-2.0, 7.8),
            Waypoint(-5.8, 8.5),
            Waypoint(-8.6, 8.5),
            Waypoint(-8.7, 1.6),
            Waypoint(-8.8, -2.0),
            Waypoint(-8.8, -5.6),
            Waypoint(-8.8, -8.2),
        ]

        lower_wall_route = [
            Waypoint(-8.8, -8.6),
            Waypoint(-7.0, -8.8),
            Waypoint(-4.0, -8.8),
            Waypoint(-1.2, -8.8),
            Waypoint(1.2, -8.8),
            Waypoint(4.0, -8.8),
            Waypoint(6.8, -8.8),
            Waypoint(8.5, -8.6),
            Waypoint(8.4, -7.2),
            Waypoint(6.8, -7.3),
            Waypoint(3.8, -7.4),
            Waypoint(1.0, -7.5),
            Waypoint(-1.0, -7.5),
            Waypoint(-3.8, -7.4),
            Waypoint(-6.8, -7.3),
            Waypoint(-8.6, -7.4),
            Waypoint(-8.8, -8.6),
        ]

        full_room_third_route = [
            Waypoint(-8.8, -8.5),
            Waypoint(-8.8, -5.8),
            Waypoint(-8.8, -2.0),
            Waypoint(-8.8, 2.0),
            Waypoint(-8.6, 8.5),
            Waypoint(-6.2, 8.6),
            Waypoint(-2.0, 8.2),
            Waypoint(-2.0, 3.1),
            Waypoint(-1.0, 2.0),
            Waypoint(2.0, 2.0),
            Waypoint(8.7, 2.0),
            Waypoint(8.8, 4.6),
            Waypoint(8.8, 8.6),
            Waypoint(6.0, 8.6),
            Waypoint(4.0, 9.25),
            Waypoint(2.2, 8.9),
            Waypoint(2.2, 5.8),
            Waypoint(8.8, 5.8),
            Waypoint(8.8, 2.0),
            Waypoint(8.6, -2.0),
            Waypoint(8.4, -7.4),
            Waypoint(6.0, -7.6),
            Waypoint(2.0, -7.8),
            Waypoint(0.8, -8.8),
            Waypoint(-0.8, -8.8),
            Waypoint(-3.8, -8.8),
            Waypoint(-6.8, -8.6),
            Waypoint(-8.8, -8.5),
        ]

        empty_featureless_route = [
            Waypoint(-8.6, -8.6),
            Waypoint(-8.6, 8.6),
            Waypoint(-5.4, 8.6),
            Waypoint(-5.4, -8.6),
            Waypoint(-2.2, -8.6),
            Waypoint(-2.2, 8.6),
            Waypoint(1.0, 8.6),
            Waypoint(1.0, -8.6),
            Waypoint(4.2, -8.6),
            Waypoint(4.2, 8.6),
            Waypoint(7.4, 8.6),
            Waypoint(8.6, 7.4),
            Waypoint(8.6, -8.6),
            Waypoint(5.0, -8.6),
            Waypoint(2.0, -6.0),
            Waypoint(-2.0, -6.0),
            Waypoint(-5.0, -8.6),
            Waypoint(-8.6, -8.6),
        ]

        complex_v3_route_a = [
            Waypoint(-9.3, -9.0),
            Waypoint(-9.3, 9.2),
            Waypoint(-7.0, 9.2),
            Waypoint(-4.0, 9.2),
            Waypoint(-1.0, 9.2),
            Waypoint(3.0, 9.0),
            Waypoint(8.8, 9.0),
            Waypoint(8.8, 4.8),
            Waypoint(8.8, -2.4),
            Waypoint(8.8, -9.0),
            Waypoint(2.5, -9.25),
            Waypoint(-2.5, -9.25),
            Waypoint(-6.0, -9.15),
            Waypoint(-9.3, -9.0),
        ]

        complex_v3_route_b = [
            Waypoint(-9.3, -9.0),
            Waypoint(-5.5, -9.15),
            Waypoint(-1.0, -9.25),
            Waypoint(3.5, -9.25),
            Waypoint(8.8, -9.0),
            Waypoint(8.8, -4.4),
            Waypoint(8.8, 1.4),
            Waypoint(8.8, 4.8),
            Waypoint(8.8, 9.0),
            Waypoint(3.0, 9.0),
            Waypoint(-2.0, 9.2),
            Waypoint(-6.8, 9.2),
            Waypoint(-9.3, 9.0),
            Waypoint(-9.3, 3.8),
            Waypoint(-9.3, -2.5),
            Waypoint(-9.3, -9.0),
        ]

        complex_v3_route_c = [
            Waypoint(-9.3, -9.0),
            Waypoint(-9.3, -5.4),
            Waypoint(-9.3, -1.0),
            Waypoint(-9.3, 3.8),
            Waypoint(-9.3, 9.0),
            Waypoint(-5.0, 9.2),
            Waypoint(-1.0, 9.2),
            Waypoint(2.4, 9.0),
            Waypoint(8.8, 9.0),
            Waypoint(8.8, 4.8),
            Waypoint(8.8, -1.8),
            Waypoint(8.8, -9.0),
            Waypoint(7.7, -9.25),
            Waypoint(7.7, -5.0),
            Waypoint(8.8, -5.0),
            Waypoint(8.8, -9.0),
            Waypoint(3.0, -9.25),
            Waypoint(-2.5, -9.25),
            Waypoint(-7.0, -9.15),
            Waypoint(-9.3, -9.0),
        ]

        # World-frame routes through the accessible rooms and corridor openings
        # in slam_room.sdf. Points stay away from static walls and obstacles.
        routes = {
            "coverage": coverage_route,
            "alternate": alternate_route,
            "alternate_lower_wall": alternate_route + lower_wall_route,
            "lower_wall": lower_wall_route,
            "full_room_third": full_room_third_route,
            "empty_featureless": empty_featureless_route,
            "complex_v3_a": complex_v3_route_a,
            "complex_v3_b": complex_v3_route_b,
            "complex_v3_c": complex_v3_route_c,
        }
        self.route = routes.get(self.route_variant, coverage_route)

        self.odom: Odometry | None = None
        self.goal_index = 0
        self.publisher = self.create_publisher(Twist, "/cmd_vel", 10)
        self.subscription = self.create_subscription(Odometry, "/odom", self.on_odom, 10)
        self.timer = self.create_timer(0.1, self.on_timer)
        self.get_logger().info(
            f"Coverage route '{self.route_variant}' loaded with {len(self.route)} waypoints"
        )

    def on_odom(self, msg: Odometry) -> None:
        self.odom = msg

    def on_timer(self) -> None:
        if self.odom is None:
            return
        if self.goal_index >= len(self.route):
            self.publish_stop()
            if self.loop:
                self.goal_index = 0
            return

        pose = self.odom.pose.pose
        world_x = self.start_x + pose.position.x
        world_y = self.start_y + pose.position.y
        yaw = yaw_from_quaternion(pose.orientation)

        goal = self.route[self.goal_index]
        dx = goal.x - world_x
        dy = goal.y - world_y
        distance = math.hypot(dx, dy)

        if distance <= self.goal_tolerance:
            self.get_logger().info(
                f"Reached waypoint {self.goal_index + 1}/{len(self.route)}: "
                f"({goal.x:.2f}, {goal.y:.2f})"
            )
            self.goal_index += 1
            self.publish_stop()
            return

        target_yaw = math.atan2(dy, dx)
        heading_error = normalize_angle(target_yaw - yaw)

        msg = Twist()
        if abs(heading_error) > 0.65:
            msg.linear.x = 0.0
        else:
            heading_scale = max(0.25, 1.0 - abs(heading_error))
            msg.linear.x = min(
                self.max_linear, self.linear_base + self.linear_gain * distance
            ) * heading_scale

        msg.angular.z = max(
            -self.max_angular,
            min(self.max_angular, 1.8 * heading_error),
        )
        self.publisher.publish(msg)

    def publish_stop(self) -> None:
        if not rclpy.ok():
            return
        self.publisher.publish(Twist())


def main() -> None:
    rclpy.init()
    node = CoverageCommander()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.publish_stop()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
