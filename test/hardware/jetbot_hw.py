"""Minimal stdlib-only drivers for the JetBot's I2C parts. Python 3.6+ (JetPack 4 host)."""
import ctypes
import fcntl
import math
import os
import struct
import time

I2C_RDWR = 0x0707
I2C_M_RD = 0x0001


class _Msg(ctypes.Structure):
    _fields_ = [('addr', ctypes.c_uint16), ('flags', ctypes.c_uint16),
                ('len', ctypes.c_uint16), ('buf', ctypes.POINTER(ctypes.c_uint8))]


class _Rdwr(ctypes.Structure):
    _fields_ = [('msgs', ctypes.POINTER(_Msg)), ('nmsgs', ctypes.c_uint32)]


class I2C:
    def __init__(self, address, bus=1):
        self.address = address
        self.fd = os.open('/dev/i2c-%d' % bus, os.O_RDWR)

    def _transfer(self, *parts):
        msgs = (_Msg * len(parts))()
        for msg, (flags, buf) in zip(msgs, parts):
            msg.addr, msg.flags, msg.len = self.address, flags, len(buf)
            msg.buf = ctypes.cast(buf, ctypes.POINTER(ctypes.c_uint8))
        fcntl.ioctl(self.fd, I2C_RDWR, _Rdwr(msgs, len(parts)))

    def write(self, *data):
        self._transfer((0, (ctypes.c_uint8 * len(data))(*data)))

    def read(self, reg, count=1):
        """Register read with a repeated start."""
        out = (ctypes.c_uint8 * count)()
        self._transfer((0, (ctypes.c_uint8 * 1)(reg)), (I2C_M_RD, out))
        return bytes(bytearray(out))

    def byte(self, reg):
        return self.read(reg)[0]


class Proximity:
    """VCNL4040. 16-bit registers, low byte first."""

    def __init__(self):
        self.dev = I2C(0x60)

    def word(self, reg):
        return struct.unpack('<H', self.dev.read(reg, 2))[0]

    def set(self, reg, value):
        self.dev.write(reg, value & 0xFF, value >> 8)

    def start(self, led_ma_code=7):
        self.saved = [(reg, self.word(reg)) for reg in (0x00, 0x03, 0x04)]
        self.set(0x00, 0x0000)                  # ambient light on, 80 ms
        self.set(0x03, 0x080E)                  # proximity on, 8T, 16-bit
        self.set(0x04, led_ma_code << 8)        # LED current, 7 = 200 mA
        time.sleep(0.2)

    def stop(self):
        for reg, value in self.saved:
            self.set(reg, value)

    def sample(self):
        """(proximity counts, ambient lux, white counts)"""
        return self.word(0x08), self.word(0x09) * 0.1, self.word(0x0A)


class IMU:
    """MPU9255 with its AK8963 magnetometer behind the bypass switch."""

    def __init__(self):
        self.dev = I2C(0x68)
        self.mag = I2C(0x0C)

    def start(self):
        self.dev.write(0x6B, 0x80)              # reset
        time.sleep(0.1)
        self.dev.write(0x6B, 0x01)              # wake, gyro clock
        time.sleep(0.1)
        self.dev.write(0x1A, 0x03)              # 41 Hz low-pass
        self.dev.write(0x1B, 0x00)              # gyro +-250 deg/s
        self.dev.write(0x1C, 0x00)              # accel +-2 g
        time.sleep(0.1)

    def sample(self):
        """(accel g, temperature C, gyro deg/s)"""
        raw = struct.unpack('>7h', self.dev.read(0x3B, 14))
        return ([v / 16384.0 for v in raw[0:3]], raw[3] / 333.87 + 21.0,
                [v / 131.0 for v in raw[4:7]])

    def mag_start(self):
        self.dev.write(0x6A, 0x00)
        self.dev.write(0x37, 0x02)              # bypass
        time.sleep(0.05)
        who = self.mag.byte(0x00)
        self.mag.write(0x0A, 0x0F)              # fuse ROM
        time.sleep(0.01)
        self.adjust = [(v - 128) / 256.0 + 1.0 for v in self.mag.read(0x10, 3)]
        self.mag.write(0x0A, 0x00)
        time.sleep(0.01)
        self.mag.write(0x0A, 0x16)              # 100 Hz, 16-bit
        time.sleep(0.05)
        return who

    def mag_sample(self):
        """Field in microtesla, in the AK8963's own axes, or None."""
        deadline = time.time() + 0.1
        while not self.mag.byte(0x02) & 1:
            if time.time() > deadline:
                return None
            time.sleep(0.002)
        data = self.mag.read(0x03, 7)
        if data[6] & 0x08:                      # overflow
            return None
        return [v * a * 0.15 for v, a in zip(struct.unpack('<3h', data[:6]), self.adjust)]

    def stop(self):
        self.dev.write(0x6B, 0x40)              # sleep


class Environment:
    """BME680. Compensation formulas follow Bosch's BME68x sensor API (floating point)."""

    def __init__(self):
        self.dev = I2C(0x77)

    def start(self):
        d = self.dev
        d.write(0xE0, 0xB6)                     # soft reset
        time.sleep(0.01)
        c = d.read(0x8A, 23) + d.read(0xE1, 14)

        def u16(i):
            return c[i] | c[i + 1] << 8

        def s16(i):
            return struct.unpack('<h', c[i:i + 2])[0]

        def s8(i):
            return struct.unpack('<b', c[i:i + 1])[0]

        self.t = (u16(31), s16(0), s8(2))
        self.p = (u16(4), s16(6), s8(8), s16(10), s16(12), s8(15), s8(14),
                  s16(18), s16(20), c[22])
        self.h = ((c[25] << 4) | (c[24] & 0x0F), (c[23] << 4) | (c[24] >> 4),
                  s8(26), s8(27), s8(28), c[29], s8(30))
        self.gh = (s8(35), s16(33), s8(36))
        self.res_heat_val = struct.unpack('<b', d.read(0x00))[0]
        self.res_heat_range = (d.byte(0x02) & 0x30) >> 4
        self.range_sw_err = struct.unpack('<b', d.read(0x04))[0] >> 4
        self.variant = d.byte(0xF0)
        self.ambient = 25.0

    def _heater(self, target):
        g1, g2, g3 = self.gh
        var1 = g1 / 16.0 + 49.0
        var2 = g2 / 32768.0 * 0.0005 + 0.00235
        var3 = g3 / 1024.0
        var4 = var1 * (1.0 + var2 * target)
        var5 = var4 + var3 * self.ambient
        return int(3.4 * (var5 * (4.0 / (4 + self.res_heat_range)) *
                          (1.0 / (1.0 + self.res_heat_val * 0.002)) - 25))

    def sample(self):
        """dict of temperature C, pressure hPa, humidity %, gas ohm and its validity."""
        d = self.dev
        d.write(0x5A, self._heater(320))        # 320 C
        d.write(0x64, 0x59)                     # for 100 ms
        d.write(0x71, 0x10 if self.variant == 0 else 0x20)
        d.write(0x72, 0x02)                     # humidity x2
        d.write(0x74, (0x4 << 5) | (0x3 << 2) | 1)  # T x8, P x4, forced mode
        deadline = time.time() + 1.0
        while not d.byte(0x1D) & 0x80:
            if time.time() > deadline:
                raise IOError('BME680 measurement timed out')
            time.sleep(0.01)
        r = d.read(0x1D, 17)
        padc = r[2] << 12 | r[3] << 4 | r[4] >> 4
        tadc = r[5] << 12 | r[6] << 4 | r[7] >> 4
        hadc = r[8] << 8 | r[9]

        t1, t2, t3 = self.t
        var1 = (tadc / 16384.0 - t1 / 1024.0) * t2
        var2 = (tadc / 131072.0 - t1 / 8192.0) ** 2 * t3 * 16.0
        fine = var1 + var2
        temp = fine / 5120.0
        self.ambient = temp

        p1, p2, p3, p4, p5, p6, p7, p8, p9, p10 = self.p
        var1 = fine / 2.0 - 64000.0
        var2 = var1 * var1 * (p6 / 131072.0) + var1 * p5 * 2.0
        var2 = var2 / 4.0 + p4 * 65536.0
        var1 = (p3 * var1 * var1 / 16384.0 + p2 * var1) / 524288.0
        var1 = (1.0 + var1 / 32768.0) * p1
        pres = (1048576.0 - padc - var2 / 4096.0) * 6250.0 / var1
        var1 = p9 * pres * pres / 2147483648.0
        var2 = pres * (p8 / 32768.0)
        var3 = (pres / 256.0) ** 3 * (p10 / 131072.0)
        pres += (var1 + var2 + var3 + p7 * 128.0) / 16.0

        h1, h2, h3, h4, h5, h6, h7 = self.h
        var1 = hadc - (h1 * 16.0 + h3 / 2.0 * temp)
        var2 = var1 * (h2 / 262144.0 * (1.0 + h4 / 16384.0 * temp +
                                        h5 / 1048576.0 * temp * temp))
        hum = var2 + (h6 / 16384.0 + h7 / 2097152.0 * temp) * var2 * var2
        hum = max(0.0, min(100.0, hum))

        if self.variant == 0:                   # BME680
            adc, flags = r[13] << 2 | r[14] >> 6, r[14]
            gas_range = flags & 0x0F
            k1 = (0, 0, 0, 0, 0, -1, 0, -0.8, 0, 0, -0.2, -0.5, 0, -1, 0, 0)[gas_range]
            k2 = (0, 0, 0, 0, 0.1, 0.7, 0, -0.8, -0.1, 0, 0, 0, 0, 0, 0, 0)[gas_range]
            var1 = 1340.0 + 5.0 * self.range_sw_err
            var2 = var1 * (1.0 + k1 / 100.0)
            var3 = 1.0 + k2 / 100.0
            gas = 1.0 / (var3 * 0.000000125 * (1 << gas_range) *
                         ((adc - 512.0) / var2 + 1.0))
        else:                                   # BME688
            adc, flags = r[15] << 2 | r[16] >> 6, r[16]
            gas_range = flags & 0x0F
            var2 = 4096 + (adc - 512) * 3
            gas = 1000000.0 * (262144 >> gas_range) / var2
        return {'temperature': temp, 'pressure': pres / 100.0, 'humidity': hum,
                'gas': gas, 'gas_valid': bool(flags & 0x20),
                'heater_stable': bool(flags & 0x10)}


def stats(values):
    mean = sum(values) / float(len(values))
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / float(len(values)))
