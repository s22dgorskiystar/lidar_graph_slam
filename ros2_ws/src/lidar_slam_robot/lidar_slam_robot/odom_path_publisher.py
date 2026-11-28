from collections import deque

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path
from rclpy.node import Node


class OdomPathPublisher(Node):
    def __init__(self) -> None:
        super().__init__("odom_path_publisher")
        self.declare_parameter("frame_id", "odom")
        self.declare_parameter("max_poses", 3000)
        self.frame_id = str(self.get_parameter("frame_id").value)
        max_poses = int(self.get_parameter("max_poses").value)
        self.poses: deque[PoseStamped] = deque(maxlen=max_poses)
        self.publisher = self.create_publisher(Path, "/robot_path", 10)
        self.subscription = self.create_subscription(Odometry, "/odom", self.on_odom, 10)

    def on_odom(self, msg: Odometry) -> None:
        pose = PoseStamped()
        pose.header.stamp = msg.header.stamp
        pose.header.frame_id = self.frame_id
        pose.pose = msg.pose.pose
        self.poses.append(pose)

        path = Path()
        path.header.stamp = msg.header.stamp
        path.header.frame_id = self.frame_id
        path.poses = list(self.poses)
        self.publisher.publish(path)


def main() -> None:
    rclpy.init()
    node = OdomPathPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

