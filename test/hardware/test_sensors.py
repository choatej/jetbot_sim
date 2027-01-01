#!/usr/bin/env python3
"""Read-only checks of the proximity sensor, IMU and BME680. Keep the robot still."""
import math
import time

from jetbot_hw import IMU, Environment, I2C, Proximity, stats


def proximity():
    p = Proximity()
    print('chip id 0x%04x (expect 0x0186)' % p.word(0x0C))
    # The reading should rise with LED current: shows the emitter and detector both work.
    for code, ma in ((0, 50), (4, 120), (7, 200)):
        p.start(code)
        counts = []
        for _ in range(50):
            counts.append(p.sample()[0])
            time.sleep(0.02)
        print('LED %3d mA: proximity mean %.1f sd %.2f min %d max %d' %
              ((ma,) + stats(counts) + (min(counts), max(counts))))
        _, lux, white = p.sample()
        p.stop()
    print('ambient %.1f lux, white channel %d' % (lux, white))


def imu():
    m = IMU()
    print('WHO_AM_I 0x%02x (0x71 MPU9250, 0x73 MPU9255)' % m.dev.byte(0x75))
    m.start()
    samples = []
    for _ in range(500):
        samples.append(m.sample())
        time.sleep(0.005)
    for label, index, unit in (('accel', 0, 'g'), ('gyro', 2, 'deg/s')):
        for axis, name in enumerate('xyz'):
            mean, sd = stats([s[index][axis] for s in samples])
            print('%s %s mean %+8.4f sd %.4f %s' % (label, name, mean, sd, unit))
    mean = [stats([s[0][i] for s in samples])[0] for i in range(3)]
    print('gravity magnitude %.4f g, die temperature %.1f C' %
          (math.sqrt(sum(v * v for v in mean)), stats([s[1] for s in samples])[0]))
    print('magnetometer id 0x%02x (expect 0x48)' % m.mag_start())
    field = [v for v in (m.mag_sample() for _ in range(100)) if v]
    for axis, name in enumerate('xyz'):
        mean, sd = stats([f[axis] for f in field])
        print('mag %s mean %+7.1f sd %.2f uT' % (name, mean, sd))
    print('field magnitude %.1f uT from %d samples (uncalibrated)' %
          (math.sqrt(sum(stats([f[i] for f in field])[0] ** 2 for i in range(3))), len(field)))
    m.stop()


def environment():
    e = Environment()
    print('chip id 0x%02x (expect 0x61), variant %d' %
          (e.dev.byte(0xD0), e.dev.byte(0xF0)))
    e.start()
    for i in range(10):
        r = e.sample()
        if i in (0, 4, 9):
            print('%.2f C  %.2f hPa  %.1f %%RH  gas %.0f ohm valid=%s heater_stable=%s' %
                  (r['temperature'], r['pressure'], r['humidity'], r['gas'],
                   r['gas_valid'], r['heater_stable']))
        time.sleep(1.0)


def oled_status():
    d = I2C(0x3D)
    d.write(0x00, 0xAF)
    print('acknowledged a display-on command')


if __name__ == '__main__':
    for test in (proximity, imu, environment, oled_status):
        print('== ' + test.__name__)
        try:
            test()
        except Exception as error:
            print('FAILED: %r' % error)
