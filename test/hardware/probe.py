#!/usr/bin/env python3
"""Print IMU vibration, to tell whether a motor is turning. --disable also turns the driver off."""
import sys
import time

from jetbot_hw import I2C, IMU, stats

args = sys.argv[1:]
if '--disable' in args:
    args.remove('--disable')
    driver = I2C(0x5D)
    for register, value in ((0x20, 0x80), (0x21, 0x80), (0x70, 0)):
        driver.write(register, value)
imu = IMU()                     # already configured by the ROS test; do not reset it
samples = []
end = time.time() + 1.0
while time.time() < end:
    samples.append(imu.sample())
    time.sleep(0.005)
print('%-20s vibration %.3f g' %
      (args[0], sum(stats([s[0][i] for s in samples])[1] ** 2 for i in range(3)) ** 0.5))
