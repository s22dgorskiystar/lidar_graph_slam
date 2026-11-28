import math
from dataclasses import dataclass

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


@dataclass(frozen=True)
class MotionStep:
    duration: float
    linear_x: float
    angular_z: float


class PatrolCommander(Node):
    def __init__(self) -> None:
        super().__init__("patrol_commander")
        self.publisher = self.create_publisher(Twist, "/cmd_vel", 10)
        self.timer_period = 0.1
        self.timer = self.create_timer(self.timer_period, self.on_timer)

        self.declare_parameter("loop", True)
        self.loop = bool(self.get_parameter("loop").value)

        # A simple route that covers most of the room and improves map closure.
        self.sequence = [
            MotionStep(10.0, 0.28, 0.0),
            MotionStep(3.8, 0.0, math.pi / 7.0),
            MotionStep(6.5, 0.26, 0.0),
            MotionStep(3.8, 0.0, math.pi / 7.0),
            MotionStep(10.0, 0.28, 0.0),
            MotionStep(3.8, 0.0, math.pi / 7.0),
            MotionStep(6.5, 0.26, 0.0),
            MotionStep(3.8, 0.0, math.pi / 7.0),
            MotionStep(7.0, 0.22, 0.0),
            MotionStep(3.0, 0.0, -math.pi / 6.0),
            MotionStep(5.0, 0.22, 0.0),
            MotionStep(3.0, 0.0, -math.pi / 6.0),
        ]
        self.step_index = 0
        self.step_elapsed = 0.0

    def on_timer(self) -> None:
        if not self.sequence:
            self.publish_stop()
            return

        current = self.sequence[self.step_index]
        msg = Twist()
        msg.linear.x = current.linear_x
        msg.angular.z = current.angular_z
        self.publisher.publish(msg)

        self.step_elapsed += self.timer_period
        if self.step_elapsed < current.duration:
            return

        self.step_elapsed = 0.0
        self.step_index += 1

        if self.step_index >= len(self.sequence):
            if self.loop:
                self.step_index = 0
            else:
                self.step_index = len(self.sequence) - 1
                self.publish_stop()

    def publish_stop(self) -> None:
        self.publisher.publish(Twist())


def main() -> None:
    rclpy.init()
    node = PatrolCommander()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publish_stop()
        node.destroy_node()
        rclpy.shutdown()

