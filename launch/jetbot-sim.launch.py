"""Start Gazebo Harmonic with the JetBot, its controllers, the ROS bridge and RViz."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription,
                            OpaqueFunction, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def gazebo(context):
    headless = LaunchConfiguration('headless').perform(context).lower() == 'true'
    world = LaunchConfiguration('world').perform(context)
    server_only = '-s --headless-rendering ' if headless else ''
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {server_only}{world}', 'on_exit_shutdown': 'true'}.items(),
    )]


def generate_launch_description():
    share = FindPackageShare('jetbot_sim')
    use_sim_time = {'use_sim_time': True}

    robot_description = ParameterValue(Command([
        'xacro ', PathJoinSubstitution([share, 'xacro', 'my-jetbot.xacro']),
        ' stereo_baseline:=', LaunchConfiguration('stereo_baseline'),
        ' camera_down_angle:=', LaunchConfiguration('camera_down_angle'),
    ]), value_type=str)

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[use_sim_time, {'robot_description': robot_description}],
        output='screen')

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'jetbot', '-topic', 'robot_description', '-z', '0.005'],
        output='screen')

    joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen')

    diff_drive_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller', '--controller-ros-args',
                   '-r ~/cmd_vel:=/cmd_vel -r ~/odom:=/odom'],
        output='screen')

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[use_sim_time, {'config_file': PathJoinSubstitution([share, 'config', 'bridge.yaml'])}],
        output='screen')

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', PathJoinSubstitution([share, 'rviz', 'config.rviz'])],
        parameters=[use_sim_time],
        condition=IfCondition(LaunchConfiguration('rviz')),
        output='screen')

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false', description='Run Gazebo without its window'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('world', default_value=PathJoinSubstitution([share, 'worlds', 'room.sdf'])),
        DeclareLaunchArgument('stereo_baseline', default_value='0.0333', description='Metres between camera lenses'),
        DeclareLaunchArgument('camera_down_angle', default_value='32.7',
                              description='Degrees the camera mount points below horizontal'),
        # Gazebo turns package://jetbot_sim/... into model://jetbot_sim/...
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH',
                                  os.path.dirname(get_package_share_directory('jetbot_sim'))),
        OpaqueFunction(function=gazebo),
        robot_state_publisher,
        spawn_robot,
        RegisterEventHandler(OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_broadcaster, diff_drive_controller])),
        bridge,
        rviz,
    ])
