#!/usr/bin/env python3
"""TEST HARNESS, not a product driver: publish the I2C sensors and draw status on ROS topics."""
import math

import rclpy
from sensor_msgs.msg import Illuminance, Imu, MagneticField, RelativeHumidity, Temperature
from sensor_msgs.msg import FluidPressure
from std_msgs.msg import Float32, UInt16

from jetbot_hw import IMU, Environment, Proximity

rclpy.init()
node = rclpy.create_node('jetbot_hwtest_sensors')
imu, env, prox = IMU(), Environment(), Proximity()
imu.start()
imu.mag_start()
env.start()
prox.start()


def publisher(kind, topic):
    return node.create_publisher(kind, '/hwtest/' + topic, 10)


pubs = {name: publisher(kind, name) for name, kind in (
    ('imu', Imu), ('mag', MagneticField), ('temperature', Temperature),
    ('pressure', FluidPressure), ('humidity', RelativeHumidity), ('gas_ohm', Float32),
    ('proximity', UInt16), ('illuminance', Illuminance))}


def stamped(kind, frame):
    msg = kind()
    msg.header.stamp = node.get_clock().now().to_msg()
    msg.header.frame_id = frame
    return msg


def fast():
    accel, _, gyro = imu.sample()
    msg = stamped(Imu, 'imu_link')
    msg.orientation_covariance[0] = -1.0        # no orientation estimate
    a, w = msg.linear_acceleration, msg.angular_velocity
    a.x, a.y, a.z = [v * 9.80665 for v in accel]
    w.x, w.y, w.z = [math.radians(v) for v in gyro]
    pubs['imu'].publish(msg)


def medium():
    field = imu.mag_sample()
    if field:
        msg = stamped(MagneticField, 'imu_link')
        f = msg.magnetic_field
        f.x, f.y, f.z = [v * 1e-6 for v in field]
        pubs['mag'].publish(msg)
    counts, lux, _ = prox.sample()
    pubs['proximity'].publish(UInt16(data=counts))
    msg = stamped(Illuminance, 'proximity_link')
    msg.illuminance = lux
    pubs['illuminance'].publish(msg)


def slow():
    r = env.sample()
    for name, kind, field, value in (
            ('temperature', Temperature, 'temperature', r['temperature']),
            ('pressure', FluidPressure, 'fluid_pressure', r['pressure'] * 100.0),
            ('humidity', RelativeHumidity, 'relative_humidity', r['humidity'] / 100.0)):
        msg = stamped(kind, 'env_link')
        setattr(msg, field, value)
        pubs[name].publish(msg)
    pubs['gas_ohm'].publish(Float32(data=r['gas']))


node.create_timer(0.02, fast)
node.create_timer(0.1, medium)
node.create_timer(1.0, slow)
try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    prox.stop()
    imu.stop()
