#!/usr/bin/env python3
"""Drive the running motor controllers over /cmd_vel. RAISE THE WHEELS.

Run in the robot container while jetbot-robot.launch.py is up. The IMU and the
driver's registers are read directly, to confirm what reached the hardware.
"""
import ctypes
import time

import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

from jetbot_hw import I2C, I2C_M_RD, IMU, stats

driver = I2C(0x5D)
imu = IMU()


def register(reg):
    """Median of several reads: the controller's writes can interleave with ours."""
    values = []
    for _ in range(7):
        driver.write(reg)
        time.sleep(0.002)
        out = (ctypes.c_uint8 * 1)()
        driver._transfer((I2C_M_RD, out))
        values.append(out[0])
        time.sleep(0.005)
    return sorted(values)[3]


rclpy.init()
node = rclpy.create_node('jetbot_hwtest')
pub = node.create_publisher(TwistStamped, '/cmd_vel', 10)
joints, odom = [], []
node.create_subscription(JointState, '/joint_states', joints.append, 10)
node.create_subscription(Odometry, '/odom', odom.append, 10)


def phase(label, command, seconds=2.0):
    """command is (linear x, angular z), or None to publish nothing."""
    start, samples, sent = time.time(), [], 0.0
    while time.time() < start + seconds:
        if command is not None and time.time() - sent > 0.05:
            msg = TwistStamped()
            msg.header.stamp = node.get_clock().now().to_msg()
            msg.twist.linear.x, msg.twist.angular.z = command
            pub.publish(msg)
            sent = time.time()
        rclpy.spin_once(node, timeout_sec=0.005)
        if time.time() > start + 0.8:
            samples.append(imu.sample())
    vib = sum(stats([s[0][i] for s in samples])[1] ** 2 for i in range(3)) ** 0.5
    j, o = joints[-1], odom[-1]
    vel = dict(zip(j.name, j.velocity))
    print('%-16s joints L %+5.2f R %+5.2f rad/s | odom %+.2f m/s %+.2f rad/s | '
          'driver A 0x%02x B 0x%02x | vibration %.3f g' %
          (label, vel['left_wheel_joint'], vel['right_wheel_joint'],
           o.twist.twist.linear.x, o.twist.twist.angular.z,
           register(0x20), register(0x21), vib))


imu.start()
end = time.time() + 20
while (pub.get_subscription_count() == 0 or not joints or not odom) and time.time() < end:
    rclpy.spin_once(node, timeout_sec=0.1)
print('/cmd_vel subscribers %d' % pub.get_subscription_count())
before = len(joints), len(odom), time.time()
while time.time() < before[2] + 3:
    rclpy.spin_once(node, timeout_sec=0.01)
print('/joint_states %.0f Hz, /odom %.0f Hz' %
      ((len(joints) - before[0]) / 3.0, (len(odom) - before[1]) / 3.0))

phase('idle', None)
phase('forward 0.2', (0.2, 0.0))
phase('reverse 0.2', (-0.2, 0.0))
phase('turn left 2.0', (0.0, 2.0))
phase('turn right 2.0', (0.0, -2.0))
phase('forward 0.4', (0.4, 0.0))
phase('no commands', None)
print('final odom pose x %+.3f m, y %+.3f m' %
      (odom[-1].pose.pose.position.x, odom[-1].pose.pose.position.y))
node.destroy_node()
rclpy.shutdown()
