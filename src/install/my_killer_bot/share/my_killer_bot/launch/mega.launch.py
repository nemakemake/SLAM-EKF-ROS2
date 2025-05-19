import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_my_killer_bot = get_package_share_directory('my_killer_bot')

    # Подключаем launch-файл для запуска мира Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_my_killer_bot, 'launch', 'gazebo.launch.py')
        )
    )

    # Узел для запуска скрипта управления роботом
    teleop_node = Node(
        package='my_killer_bot',  # Имя ROS2 пакета
        executable='simple_teleop',  # Название скрипта из setup.py
        name='simple_teleop',  # Название узла
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        teleop_node
    ])
