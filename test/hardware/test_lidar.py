#!/usr/bin/env python3
"""RPLIDAR C1 over its serial protocol: identity, health and a few seconds of scans."""
import fcntl
import os
import struct
import termios
import time

PORT = ('/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_'
        '160499d9b231f11187bd8f5f30d20014-if00-port0')

fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY)
attr = termios.tcgetattr(fd)
attr[0] = attr[1] = attr[3] = 0                          # raw
attr[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
attr[4] = attr[5] = termios.B460800
attr[6][termios.VMIN], attr[6][termios.VTIME] = 0, 5
termios.tcsetattr(fd, termios.TCSANOW, attr)


def read(count, timeout=2.0):
    data = b''
    end = time.time() + timeout
    while len(data) < count:
        if time.time() > end:
            raise IOError('timed out with %d of %d bytes' % (len(data), count))
        data += os.read(fd, count - len(data))
    return data


def command(code, reply_length):
    os.write(fd, bytearray((0xA5, code)))
    header = read(7)
    if header[:2] != b'\xa5\x5a':
        raise IOError('bad reply header %r' % header)
    return read(reply_length)


def stop():
    os.write(fd, b'\xa5\x25')
    time.sleep(0.2)
    termios.tcflush(fd, termios.TCIFLUSH)


# The adapter asserts DTR on open; Slamtec's driver clears it to let the motor run.
fcntl.ioctl(fd, termios.TIOCMBIC, struct.pack('I', termios.TIOCM_DTR))
stop()
info = command(0x50, 20)
print('model 0x%02x, firmware %d.%02d, hardware %d, serial %s' %
      (info[0], info[2], info[1], info[3], ''.join('%02X' % b for b in bytearray(info[4:]))))
health = command(0x52, 3)
print('health status %d (0 good), error code %d' % (health[0], struct.unpack('<H', health[1:])[0]))

revolutions, points, bad = [], [], 0
try:
    started = time.time()
    os.write(fd, b'\xa5\x20')
    if read(7)[:2] != b'\xa5\x5a':
        raise IOError('scan not accepted')
    buf = bytearray(read(5, timeout=10.0))
    print('first data %.2f s after the scan command' % (time.time() - started))
    end = time.time() + 7
    last = None
    while time.time() < end:
        buf += read(500)
        while len(buf) >= 5:
            b0, b1 = buf[0], buf[1]
            if (b0 & 1) == (b0 >> 1 & 1) or not b1 & 1:  # lost sync
                del buf[0]
                bad += 1
                continue
            angle = (b1 >> 1 | buf[2] << 7) / 64.0
            distance = (buf[3] | buf[4] << 8) / 4000.0
            if b0 & 1:
                now = time.time()
                if last is not None:
                    revolutions.append((now, points))
                last, points = now, []
            points.append((angle, distance, b0 >> 2))
            del buf[:5]
finally:
    stop()
    os.close(fd)

revs = revolutions[10:]                                  # let the motor settle
rate = (len(revs) - 1) / (revs[-1][0] - revs[0][0])
counts = [len(p) for _, p in revs]
flat = [pt for _, p in revs for pt in p]
valid = [pt for pt in flat if pt[1] > 0]
dist = sorted(pt[1] for pt in valid)
print('%d revolutions at %.2f Hz, %d..%d points each, %d resync bytes' %
      (len(revs), rate, min(counts), max(counts), bad))
print('valid returns %.1f%%, range min %.3f median %.3f max %.3f m, mean quality %.1f' %
      (100.0 * len(valid) / len(flat), dist[0], dist[len(dist) // 2], dist[-1],
       sum(pt[2] for pt in valid) / float(len(valid))))
print('median range by 30 degree sector (clockwise from the sensor zero):')
for start in range(0, 360, 30):
    sector = [pt for pt in flat if start <= pt[0] < start + 30]
    d = sorted(pt[1] for pt in sector if pt[1] > 0)
    print('  %3d-%3d: %s  valid %3.0f%%' %
          (start, start + 30, '%6.3f m' % d[len(d) // 2] if d else '   none',
           100.0 * len(d) / max(len(sector), 1)))
