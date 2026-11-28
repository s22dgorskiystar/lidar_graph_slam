from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = Path(get_package_share_directory("lidar_slam_robot"))
    ros_gz_sim_share = Path(get_package_share_directory("ros_gz_sim"))

    default_world_path = pkg_share / "worlds" / "slam_room.sdf"
    model_path = pkg_share / "models" / "lidar_bot" / "model.sdf"
    urdf_path = pkg_share / "urdf" / "lidar_bot.urdf"
    bridge_path = pkg_share / "config" / "bridge.yaml"
    rviz_config_path = pkg_share / "config" / "slam_view.rviz"

    robot_description = urdf_path.read_text(encoding="utf-8")
    slam_parameters = {
        "use_sim_time": True,
        "mode": "mapping",
        "map_frame": "map",
        "odom_frame": "odom",
        "base_frame": "base_link",
        "scan_topic": "/scan",
        "resolution": 0.05,
        "max_laser_range": 10.0,
        "minimum_time_interval": 0.2,
        "transform_publish_period": 0.05,
        "map_update_interval": 2.0,
        "use_scan_matching": True,
        "use_scan_barycenter": True,
        "minimum_travel_distance": 0.10,
        "minimum_travel_heading": 0.10,
        "scan_buffer_size": 20,
        "scan_buffer_maximum_scan_distance": 12.0,
        "link_match_minimum_response_fine": 0.1,
        "loop_search_maximum_distance": 4.0,
        "do_loop_closing": True,
    }

    use_rviz = LaunchConfiguration("use_rviz")
    use_slam = LaunchConfiguration("use_slam")
    autostart_drive = LaunchConfiguration("autostart_drive")
    gz_args = LaunchConfiguration("gz_args")
    bridge_config = LaunchConfiguration("bridge_config")
    world = LaunchConfiguration("world")

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(ros_gz_sim_share / "launch" / "gz_sim.launch.py")),
        launch_arguments={"gz_args": [gz_args, " ", world]}.items(),
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-world",
            "slam_room",
            "-name",
            "lidar_bot",
            "-x",
            "-8.2",
            "-y",
            "-8.2",
            "-z",
            "0.20",
            "-file",
            str(model_path),
        ],
        output="screen",
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[
            {"robot_description": robot_description},
            {"use_sim_time": True},
        ],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": bridge_config, "use_sim_time": True}],
        output="screen",
    )

    odom_to_tf = Node(
        package="lidar_slam_robot",
        executable="odom_to_tf",
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    laser_frame_alias = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        arguments=[
            "0", "0", "0",
            "0", "0", "0",
            "laser_frame",
            "lidar_bot/laser_frame/lidar",
        ],
        output="screen",
    )

    slam_toolbox = Node(
        package="slam_toolbox",
        executable="async_slam_toolbox_node",
        name="slam_toolbox",
        condition=IfCondition(use_slam),
        parameters=[slam_parameters],
        output="screen",
    )

    patrol_commander = Node(
        package="lidar_slam_robot",
        executable="patrol_commander",
        condition=IfCondition(autostart_drive),
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", str(rviz_config_path)],
        parameters=[{"use_sim_time": True}],
        condition=IfCondition(use_rviz),
        output="screen",
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_rviz", default_value="false"),
        DeclareLaunchArgument("use_slam", default_value="true"),
        DeclareLaunchArgument("autostart_drive", default_value="false"),
        DeclareLaunchArgument("gz_args", default_value="-r"),
        DeclareLaunchArgument("bridge_config", default_value=str(bridge_path)),
        DeclareLaunchArgument("world", default_value=str(default_world_path)),
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", str(pkg_share / "models")),
        gazebo,
        robot_state_publisher,
        bridge,
        odom_to_tf,
        TimerAction(period=3.0, actions=[spawn_robot]),
        TimerAction(period=4.0, actions=[laser_frame_alias]),
        TimerAction(period=7.0, actions=[slam_toolbox]),
        TimerAction(period=6.0, actions=[patrol_commander]),
        TimerAction(period=5.0, actions=[rviz]),
    ])
