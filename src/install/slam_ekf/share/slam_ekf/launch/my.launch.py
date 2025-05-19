#!/usr/bin/env python3
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():

    # ──────────── пути к пакетам ────────────
    
    slam_pkg  = get_package_share_directory('slam_ekf')
    gz_pkg    = get_package_share_directory('gazebo_ros')

    # ──────────── параметры запуска ─────────
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pos = LaunchConfiguration('x', default='0.0')
    y_pos = LaunchConfiguration('y', default='0.0')

    # ──────────── robot_description ─────────
    xacro_file = os.path.join(slam_pkg, 'urdf', 'my_cart.xacro')
    robot_desc = Command(['xacro', xacro_file])

    # ──────────── Gazebo server/client ──────
    world_file = '/usr/share/gazebo-11/worlds/empty.world'

    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gz_pkg, 'launch', 'gzserver.launch.py')),
        launch_arguments={'world': world_file}.items())

    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gz_pkg, 'launch', 'gzclient.launch.py')))

    # ──────────── robot_state_publisher ─────
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'use_sim_time': use_sim_time,
                     'robot_description': robot_desc}],
        output='screen')

    # ──────────── спавн робота в Gazebo ─────
    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'my_cart',
                   '-topic',  'robot_description',
                   '-x', x_pos, '-y', y_pos],
        output='screen')

    # ──────────── EKF-узел ───────────────────
    ekf_node = Node(
        package='slam_ekf',
        executable='slam_ekf_node.py',
        name='slam_ekf',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}])

    # ──────────── LaunchDescription ──────────
    ld = LaunchDescription()
    ld.add_action(DeclareLaunchArgument('use_sim_time', default_value='true'))
    ld.add_action(DeclareLaunchArgument('x', default_value='0.0'))
    ld.add_action(DeclareLaunchArgument('y', default_value='0.0'))

    ld.add_action(gzserver)
    ld.add_action(gzclient)
    ld.add_action(rsp)
    ld.add_action(spawn)
    ld.add_action(ekf_node)

    return ld
