from glob import glob
import os

from setuptools import setup


package_name = "lidar_slam_robot"


def package_files(directory):
    paths = []
    for path, _, filenames in os.walk(directory):
        if filenames:
            paths.append((os.path.join("share", package_name, path), [os.path.join(path, f) for f in filenames]))
    return paths


data_files = [
    ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
    ("share/" + package_name, ["package.xml"]),
]

for folder in ["launch", "config", "worlds", "models", "urdf"]:
    data_files.extend(package_files(folder))


setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=data_files,
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Student",
    maintainer_email="student@example.com",
    description="2D LiDAR SLAM robot simulation in Gazebo.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "patrol_commander = lidar_slam_robot.patrol_commander:main",
            "odom_to_tf = lidar_slam_robot.odom_to_tf:main",
            "keyboard_teleop = lidar_slam_robot.keyboard_teleop:main",
            "ideal_scan_publisher = lidar_slam_robot.ideal_scan_publisher:main",
            "coverage_commander = lidar_slam_robot.coverage_commander:main",
            "odom_path_publisher = lidar_slam_robot.odom_path_publisher:main",
        ],
    },
)
