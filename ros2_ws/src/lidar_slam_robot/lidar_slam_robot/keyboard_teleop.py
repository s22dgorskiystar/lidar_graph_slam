import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


HELP = """
Keyboard teleop for lidar_bot

  w / s        forward / backward
  a / d        turn left / right
  space or x   stop
  + / -        change linear speed
  [ / ]        change angular speed
  h            show help
  Ctrl+C       exit
"""


class KeyboardTeleop(Node):
    def __init__(self) -> None:
        super().__init__("keyboard_teleop")
        self.publisher = self.create_publisher(Twist, "/cmd_vel", 10)
        self.timer = self.create_timer(0.1, self.publish_cmd)

        self.linear_speed = 0.30
        self.angular_speed = 0.90
        self.linear = 0.0
        self.angular = 0.0

        self.get_logger().info(HELP)

    def handle_key(self, key: str) -> None:
        if key == "w":
            self.linear = self.linear_speed
            self.angular = 0.0
        elif key == "s":
            self.linear = -self.linear_speed
            self.angular = 0.0
        elif key == "a":
            self.linear = 0.0
            self.angular = self.angular_speed
        elif key == "d":
            self.linear = 0.0
            self.angular = -self.angular_speed
        elif key in (" ", "x"):
            self.linear = 0.0
            self.angular = 0.0
        elif key in ("+", "="):
            self.linear_speed = min(self.linear_speed + 0.05, 1.0)
            self.get_logger().info(f"linear speed: {self.linear_speed:.2f} m/s")
        elif key in ("-", "_"):
            self.linear_speed = max(self.linear_speed - 0.05, 0.05)
            self.get_logger().info(f"linear speed: {self.linear_speed:.2f} m/s")
        elif key == "]":
            self.angular_speed = min(self.angular_speed + 0.10, 2.5)
            self.get_logger().info(f"angular speed: {self.angular_speed:.2f} rad/s")
        elif key == "[":
            self.angular_speed = max(self.angular_speed - 0.10, 0.10)
            self.get_logger().info(f"angular speed: {self.angular_speed:.2f} rad/s")
        elif key == "h":
            self.get_logger().info(HELP)

    def publish_cmd(self) -> None:
        msg = Twist()
        msg.linear.x = self.linear
        msg.angular.z = self.angular
        self.publisher.publish(msg)

    def stop(self) -> None:
        self.linear = 0.0
        self.angular = 0.0
        self.publish_cmd()


def read_key(timeout: float = 0.05) -> str:
    ready, _, _ = select.select([sys.stdin], [], [], timeout)
    if not ready:
        return ""
    return sys.stdin.read(1)


def main() -> None:
    if not sys.stdin.isatty():
        raise RuntimeError("keyboard_teleop must be run from an interactive terminal")

    rclpy.init()
    node = KeyboardTeleop()
    settings = termios.tcgetattr(sys.stdin)

    try:
        tty.setcbreak(sys.stdin.fileno())
        while rclpy.ok():
            key = read_key()
            if key == "\x03":
                break
            if key:
                node.handle_key(key)
            rclpy.spin_once(node, timeout_sec=0.01)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.destroy_node()
        rclpy.shutdown()
