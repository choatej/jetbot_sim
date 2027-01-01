#!/usr/bin/env python3
"""Subscribe to the hardware-test topics for a while; report rates and a sample of each."""
import math
import time

import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import (FluidPressure, Illuminance, Imu, LaserScan, MagneticField,
                             RelativeHumidity, Temperature)
from std_msgs.msg import Float32, UInt16

SECONDS = 10.0


def norm(v):
    return math.sqrt(v.x ** 2 + v.y ** 2 + v.z ** 2)


TOPICS = (
    ('/scan', LaserScan, lambda m: '%d rays, %d finite, frame %s' % (
        len(m.ranges), sum(map(math.isfinite, m.ranges)), m.header.frame_id)),
    ('/hwtest/imu', Imu, lambda m: '|accel| %.2f m/s^2, |gyro| %.3f rad/s' % (
        norm(m.linear_acceleration), norm(m.angular_velocity))),
    ('/hwtest/mag', MagneticField, lambda m: '|field| %.1f uT' % (norm(m.magnetic_field) * 1e6)),
    ('/hwtest/proximity', UInt16, lambda m: '%d counts' % m.data),
    ('/hwtest/illuminance', Illuminance, lambda m: '%.0f lux' % m.illuminance),
    ('/hwtest/temperature', Temperature, lambda m: '%.1f C' % m.temperature),
    ('/hwtest/pressure', FluidPressure, lambda m: '%.0f Pa' % m.fluid_pressure),
    ('/hwtest/humidity', RelativeHumidity, lambda m: '%.3f' % m.relative_humidity),
    ('/hwtest/gas_ohm', Float32, lambda m: '%.0f ohm' % m.data),
)

rclpy.init()
node = rclpy.create_node('jetbot_hwtest_check')
got = {}
for topic, kind, _ in TOPICS:
    node.create_subscription(kind, topic, lambda m, t=topic: got.setdefault(t, []).append(
        (time.time(), m)), qos_profile_sensor_data)
end = time.time() + SECONDS
while time.time() < end:
    rclpy.spin_once(node, timeout_sec=0.05)
for topic, _, describe in TOPICS:
    msgs = got.get(topic, [])
    if len(msgs) < 2:
        print('%-22s %d messages' % (topic, len(msgs)))
        continue
    rate = (len(msgs) - 1) / (msgs[-1][0] - msgs[0][0])
    print('%-22s %5.1f Hz  %s' % (topic, rate, describe(msgs[-1][1])))
node.destroy_node()
rclpy.shutdown()
