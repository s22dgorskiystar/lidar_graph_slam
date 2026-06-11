. "$PSScriptRoot\win_ros_common.ps1"

Invoke-WinRosCommand @(
    "ros2",
    "run",
    "ros_gz_bridge",
    "parameter_bridge",
    "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
    "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
    "/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry",
    "/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist"
)
