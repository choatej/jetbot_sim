"""Run the motor controllers on the physical robot."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

# Passed to xacro, see xacro/ros2_control.xacro
MOTOR_ARGS = {
    'left_motor': 'A',
    'invert_left': 'false',
    'invert_right': 'false',
    'max_wheel_speed': '12.3',
    'min_duty': '0',
}


def generate_launch_description():
    share = FindPackageShare('jetbot_sim')
    xacro = ['xacro ', PathJoinSubstitution([share, 'xacro', 'my-jetbot.xacro']), ' hardware:=real']
    for name in MOTOR_ARGS:
        xacro += [f' {name}:=', LaunchConfiguration(name)]
    robot_description = ParameterValue(Command(xacro), value_type=str)

    return LaunchDescription(
        [DeclareLaunchArgument(name, default_value=value) for name, value in MOTOR_ARGS.items()]
        + [
            Node(package='robot_state_publisher', executable='robot_state_publisher',
                 parameters=[{'robot_description': robot_description}], output='screen'),
            Node(package='controller_manager', executable='ros2_control_node',
                 parameters=[PathJoinSubstitution([share, 'config', 'controllers.yaml'])],
                 output='screen'),
            Node(package='controller_manager', executable='spawner',
                 arguments=['joint_state_broadcaster'], output='screen'),
            Node(package='controller_manager', executable='spawner',
                 arguments=['diff_drive_controller', '--controller-ros-args',
                            '-r ~/cmd_vel:=/cmd_vel -r ~/odom:=/odom'],
                 output='screen'),
        ])
