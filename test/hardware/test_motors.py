#!/usr/bin/env python3
"""Spin each motor both ways and use IMU vibration as evidence of motion.

RAISE THE WHEELS OFF THE TABLE FIRST.
"""
import time

from jetbot_hw import I2C, I2C_M_RD, IMU, stats
import ctypes

DUTY = 64               # of 127
STOP = 0x80
MA, MB, ENABLE, FAILSAFE = 0x20, 0x21, 0x70, 0x76

driver = I2C(0x5D)
imu = IMU()


def read(reg):
    """The motor driver wants a stop between the register write and the read."""
    driver.write(reg)
    time.sleep(0.002)
    out = (ctypes.c_uint8 * 1)()
    driver._transfer((I2C_M_RD, out))
    return out[0]


def vibration(seconds, drive=()):
    """Gyro noise (deg/s) and accel noise (g) over a period, rewriting the drive registers."""
    samples = []
    end = time.time() + seconds
    while time.time() < end:
        for reg, value in drive:
            driver.write(reg, value)
        samples.append(imu.sample())
        time.sleep(0.005)
    gyro = sum(stats([s[2][i] for s in samples])[1] ** 2 for i in range(3)) ** 0.5
    accel = sum(stats([s[0][i] for s in samples])[1] ** 2 for i in range(3)) ** 0.5
    return gyro, accel


def report(label, result):
    print('%-28s gyro noise %7.3f deg/s   accel noise %.4f g' % ((label,) + result))


def stop():
    driver.write(MA, STOP)
    driver.write(MB, STOP)


print('driver id 0x%02x (expect 0xa9), firmware 0x%02x' % (read(0x01), read(0x02)))
imu.start()
try:
    stop()
    driver.write(FAILSAFE, 50)          # 500 ms
    driver.write(ENABLE, 1)
    report('idle', vibration(1.5))
    for name, channels in (('A (left)', (MA,)), ('B (right)', (MB,)), ('A + B', (MA, MB))):
        for direction, sign in (('forward', 1), ('reverse', -1)):
            drive = [(reg, STOP + sign * DUTY) for reg in channels]
            vibration(0.4, drive)       # spin up
            report('%s %s' % (name, direction), vibration(1.5, drive))
            stop()
            time.sleep(1.0)

    # Failsafe: start both motors, then stop talking to the driver.
    vibration(0.8, [(MA, STOP + DUTY), (MB, STOP + DUTY)])
    time.sleep(1.5)
    report('1.5 s after going silent', vibration(1.0))
finally:
    stop()
    driver.write(ENABLE, 0)
    print('stopped; driver enable register = %d' % read(ENABLE))
    imu.stop()
