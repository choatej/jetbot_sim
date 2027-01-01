#!/usr/bin/env python3
"""Repeated starts and a duty sweep per motor, judged by IMU vibration. RAISE THE WHEELS."""
import time

from jetbot_hw import I2C, IMU, stats

STOP = 0x80
MA, MB, ENABLE, FAILSAFE = 0x20, 0x21, 0x70, 0x76

driver = I2C(0x5D)
imu = IMU()


def run(reg, duty, seconds=1.0, spin_up=0.4):
    samples = []
    start = time.time()
    while time.time() < start + spin_up + seconds:
        driver.write(reg, STOP + duty)
        sample = imu.sample()
        if time.time() > start + spin_up:
            samples.append(sample)
        time.sleep(0.005)
    driver.write(reg, STOP)
    time.sleep(0.8)
    return sum(stats([s[0][i] for s in samples])[1] ** 2 for i in range(3)) ** 0.5


imu.start()
try:
    driver.write(MA, STOP)
    driver.write(MB, STOP)
    driver.write(FAILSAFE, 50)
    driver.write(ENABLE, 1)
    print('accel noise in g; idle is about 0.005')
    for name, reg in (('A (left)', MA), ('B (right)', MB)):
        print('%-10s 8 starts at duty 64: %s' %
              (name, ' '.join('%.3f' % run(reg, 64) for _ in range(8))))
    for duty in (12, 20, 28, 40, 64, 96, 127):
        print('duty %3d/127: A %.3f   B %.3f' % (duty, run(MA, duty), run(MB, duty)))
finally:
    driver.write(MA, STOP)
    driver.write(MB, STOP)
    driver.write(ENABLE, 0)
    imu.stop()
    print('stopped')
