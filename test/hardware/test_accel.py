#!/usr/bin/env python3
"""Check the accelerometer's scale: same reading on every range, and the factory self-test."""
import math
import struct
import time

from jetbot_hw import IMU, stats

imu = IMU()


def mean_accel(per_g, count=200):
    samples = []
    for _ in range(count):
        samples.append(struct.unpack('>3h', imu.dev.read(0x3B, 6)))
        time.sleep(0.002)
    return [stats([s[i] for s in samples])[0] / per_g for i in range(3)]


imu.start()
for code, g in ((0, 2), (1, 4), (2, 8), (3, 16)):
    imu.dev.write(0x1C, code << 3)
    time.sleep(0.1)
    a = mean_accel(32768.0 / g)
    print('+-%2d g range: x %+.4f y %+.4f z %+.4f magnitude %.4f g' %
          ((g,) + tuple(a) + (math.sqrt(sum(v * v for v in a)),)))

# Self-test as in the InvenSense application note: response against the factory trim.
imu.dev.write(0x1A, 0x02)
imu.dev.write(0x1D, 0x02)
imu.dev.write(0x1C, 0x00)
time.sleep(0.1)
off = mean_accel(1.0)
imu.dev.write(0x1C, 0xE0)
time.sleep(0.1)
on = mean_accel(1.0)
imu.dev.write(0x1C, 0x00)
codes = imu.dev.read(0x0D, 3)
for axis, name in enumerate('xyz'):
    code = bytearray(codes)[axis]
    trim = 2620 * 1.01 ** (code - 1)
    ratio = (on[axis] - off[axis]) / trim
    print('self-test %s: response/factory %.2f (%s, limits 0.50..1.50)' %
          (name, ratio, 'pass' if 0.5 < ratio < 1.5 else 'FAIL'))
print('offset registers', [struct.unpack('>h', imu.dev.read(r, 2))[0] for r in (0x77, 0x7A, 0x7D)])
imu.stop()
