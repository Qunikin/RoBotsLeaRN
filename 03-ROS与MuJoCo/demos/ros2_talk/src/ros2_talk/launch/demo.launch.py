from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(package="ros2_talk", executable="talker", output="screen"),
            Node(package="ros2_talk", executable="listener", output="screen"),
        ]
    )
