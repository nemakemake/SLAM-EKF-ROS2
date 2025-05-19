import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_share = get_package_share_directory('my_killer_bot')
    xacro_file = os.path.join(pkg_share, 'urdf', 'my_killer_bot.urdf.xacro')
    controller_params_file = os.path.join(pkg_share, 'config', 'diff_drive_controllers.yaml')
    # world_file = os.path.join(pkg_share, 'worlds', 'empty.world')
    world_file = "/usr/share/gazebo-11/worlds/empty.world"

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]), value_type=str
    )

    robot_description_param = {'robot_description': robot_description}

    # Gazebo launch
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]
        ),
        launch_arguments={'world': world_file}.items()
    )

    # Spawn entity in Gazebo
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', '/robot_description', '-entity', 'four_wheel_cart'],
        output='screen'
    )

    # State publisher
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[robot_description_param],
        output='screen'
    )

    # ros2_control
    ros2_control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description_param, controller_params_file],
        output='screen'
    )

    joint_state_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )

    diff_drive_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller', '--param-file', controller_params_file],
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        rsp_node,
        ros2_control_node,
        spawn_entity,
        joint_state_spawner,
        diff_drive_spawner
    ])
