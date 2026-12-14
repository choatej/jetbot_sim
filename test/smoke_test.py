#!/usr/bin/env python3
"""Check a running simulation: every sensor publishes and /cmd_vel moves the robot."""
import math
import os
import re
import subprocess
import sys
import time

import rclpy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image, Imu, JointState, LaserScan
from tf2_ros import Buffer, TransformListener

TOPICS = {
    '/scan': LaserScan,
    '/reflectance_range_finder': LaserScan,
    '/imu/data': Imu,
    '/joint_states': JointState,
    '/odom': Odometry,
    '/stereo/left/image_raw': Image,
    '/stereo/right/image_raw': Image,
    '/stereo/left/camera_info': CameraInfo,
    '/stereo/right/camera_info': CameraInfo,
}
failures = []


def check(ok, text):
    print(('PASS ' if ok else 'FAIL ') + text)
    if not ok:
        failures.append(text)


def true_pose():
    """Robot pose according to Gazebo, as (x, y, z, roll, pitch, yaw)."""
    out = subprocess.run(['gz', 'model', '-m', 'jetbot', '-p'], capture_output=True, text=True, timeout=20).stdout
    rows = re.findall(r'\[\s*([-\d.e]+)[\s|]+([-\d.e]+)[\s|]+([-\d.e]+)\s*\]', out)
    return [float(v) for v in rows[0] + rows[1]]


def main():
    rclpy.init()
    node = Node('smoke_test', parameter_overrides=[Parameter('use_sim_time', value=True)])
    last, subs = {}, {}
    for topic, kind in TOPICS.items():
        subs[topic] = node.create_subscription(
            kind, topic, lambda m, t=topic: last.__setitem__(t, m), qos_profile_sensor_data)
    buffer = Buffer()
    TransformListener(buffer, node)
    drive = node.create_publisher(TwistStamped, '/cmd_vel', 10)

    def spin(seconds, linear=None, angular=0.0):
        """Spin for simulated seconds, optionally driving."""
        def step():
            if linear is not None:
                msg = TwistStamped()
                msg.header.stamp = node.get_clock().now().to_msg()
                msg.twist.linear.x = linear
                msg.twist.angular.z = angular
                drive.publish(msg)
            rclpy.spin_once(node, timeout_sec=0.02)

        # The clock is stale after a blocking call such as true_pose(), so catch up first
        fresh = time.time() + 0.3
        while linear is None and time.time() < fresh:
            step()
        start = node.get_clock().now().nanoseconds
        deadline = time.time() + 60
        while (node.get_clock().now().nanoseconds - start) < seconds * 1e9 and time.time() < deadline:
            step()

    deadline = time.time() + 120
    while time.time() < deadline and (len(last) < len(TOPICS) or drive.get_subscription_count() == 0):
        rclpy.spin_once(node, timeout_sec=0.1)
    for topic in TOPICS:
        check(topic in last, f'{topic} publishes')
    if failures:
        return
    spin(3.0)

    pose = true_pose()
    check(abs(pose[3]) < 0.02 and abs(pose[4]) < 0.02,
          f'robot sits level (roll {pose[3]:.3f}, pitch {pose[4]:.3f} rad)')

    scan = last['/scan']
    hits = [r for r in scan.ranges if math.isfinite(r)]
    check(len(hits) > 0.9 * len(scan.ranges), f'lidar sees the room ({len(hits)}/{len(scan.ranges)} returns)')
    check(min(hits, default=0) > 0.4, f'lidar does not see the robot itself (closest {min(hits, default=0):.2f} m)')

    near = last['/reflectance_range_finder'].ranges[0]
    check(0.13 < near < 0.18, f'proximity sensor sees the floor ahead ({near:.3f} m)')

    g = last['/imu/data'].linear_acceleration
    check(abs(math.sqrt(g.x**2 + g.y**2 + g.z**2) - 9.8) < 0.3, f'IMU reads gravity (z {g.z:.2f} m/s^2)')

    for side in ('left', 'right'):
        image = last[f'/stereo/{side}/image_raw']
        check(len(set(image.data[::97])) > 20, f'{side} camera shows a scene ({image.width}x{image.height})')
        check(image.header.frame_id == f'{side}_camera_optical_frame', f'{side} image frame is {image.header.frame_id}')
    left, right = last['/stereo/left/camera_info'], last['/stereo/right/camera_info']
    baseline = -right.p[3] / right.p[0]
    check(abs(left.p[3]) < 1e-6 and abs(baseline - 0.0333) < 0.001, f'camera_info gives a {baseline:.4f} m stereo baseline')

    for frame in ('base_link', 'laser_frame', 'left_camera_optical_frame', 'right_camera_optical_frame',
                  'left_wheel_link', 'default_imu_link'):
        check(buffer.can_transform('odom', frame, rclpy.time.Time()), f'TF odom -> {frame}')

    # Stop receiving the sensors, so this node keeps up with the sim clock while driving
    for topic, sub in subs.items():
        if topic != '/odom':
            node.destroy_subscription(sub)

    lens = buffer.lookup_transform('base_footprint', 'left_camera_optical_frame', rclpy.time.Time())
    height = lens.transform.translation.z
    check(abs(height - 0.100) < 0.002, f'camera lens is {height * 1000:.1f} mm above the floor')
    lidar = buffer.lookup_transform('base_footprint', 'laser_frame', rclpy.time.Time()).transform.translation.z
    check(abs(lidar - 0.1935) < 0.002, f'lidar window is {lidar * 1000:.1f} mm above the floor')
    urdf = subprocess.run(['xacro', os.path.join(get_package_share_directory('jetbot_sim'), 'xacro',
                                                 'my-jetbot.xacro')], capture_output=True, text=True).stdout
    mass = sum(float(m) for m in re.findall(r'<mass value="([^"]+)"', urdf))
    check(abs(mass - 0.953) < 0.005, f'robot weighs {mass * 1000:.0f} g')

    before, odom_before = true_pose(), last['/odom'].pose.pose.position.x
    spin(0.1)
    spin(2.0, linear=0.2)
    spin(1.5, linear=0.0)
    after = true_pose()
    moved = math.hypot(after[0] - before[0], after[1] - before[1])
    odom_moved = last['/odom'].pose.pose.position.x - odom_before
    check(0.3 < moved < 0.45, f'drives forward ({moved:.3f} m for 2 s at 0.2 m/s)')
    check(abs(odom_moved - moved) < 0.05, f'odometry agrees ({odom_moved:.3f} m)')

    def odom_yaw():
        q = last['/odom'].pose.pose.orientation
        return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))

    before = true_pose()
    spin(0.1)
    odom_before = odom_yaw()
    spin(1.5, linear=0.0, angular=1.0)
    spin(1.5, linear=0.0)
    after = true_pose()
    turned = math.remainder(after[5] - before[5], 2 * math.pi)
    check(1.35 < turned < 1.65, f'turns left in place ({turned:.2f} rad for 1.5 s at 1 rad/s)')
    odom_turned = math.remainder(odom_yaw() - odom_before, 2 * math.pi)
    check(abs(odom_turned - turned) < 0.1, f'odometry heading agrees ({odom_turned:.2f} rad)')
    drift = math.hypot(after[0] - before[0], after[1] - before[1])
    check(drift < 0.01, f'turns about the odometry origin (moved {drift:.3f} m)')

    # Put the robot so the proximity sensor reads about 6 cm to the east wall (inner face at x = 1.95)
    subprocess.run(['gz', 'service', '-s', '/world/room/set_pose', '--reqtype', 'gz.msgs.Pose',
                    '--reptype', 'gz.msgs.Boolean', '--timeout', '5000', '--req',
                    'name: "jetbot", position: {x: 1.885, y: 0, z: 0.005}'], check=True, capture_output=True)
    last.pop('/reflectance_range_finder', None)
    node.create_subscription(LaserScan, '/reflectance_range_finder',
                             lambda m: last.__setitem__('/reflectance_range_finder', m), qos_profile_sensor_data)
    spin(1.0)
    last.pop('/reflectance_range_finder', None)
    spin(0.5)
    near = last['/reflectance_range_finder'].ranges[0] if '/reflectance_range_finder' in last else math.nan
    check(0.045 < near < 0.075, f'proximity sensor sees a wall before the floor ({near:.3f} m)')


main()
print(f'\n{len(failures)} failure(s)')
sys.exit(1 if failures else 0)
