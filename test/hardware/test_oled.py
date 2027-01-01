#!/usr/bin/env python3
"""Draw a test pattern on the 64x48 Qwiic Micro OLED. Check it by eye."""
from jetbot_hw import I2C

WIDTH, HEIGHT, COLUMN_OFFSET = 64, 48, 32
# 5x7 glyphs, one byte per column, bit 0 at the top
FONT = {'T': (0x01, 0x01, 0x7F, 0x01, 0x01), 'E': (0x7F, 0x49, 0x49, 0x49, 0x41),
        'S': (0x46, 0x49, 0x49, 0x49, 0x31), 'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
        'K': (0x7F, 0x08, 0x14, 0x22, 0x41), ' ': (0, 0, 0, 0, 0)}

dev = I2C(0x3D)


def command(*values):
    for value in values:
        dev.write(0x00, value)


def main():
    command(0xAE, 0xD5, 0x80, 0xA8, HEIGHT - 1, 0xD3, 0x00, 0x40, 0x8D, 0x14,
            0x20, 0x02, 0xA1, 0xC8, 0xDA, 0x12, 0x81, 0x8F, 0xD9, 0xF1, 0xDB, 0x40,
            0xA4, 0xA6)
    pixels = [[0] * WIDTH for _ in range(HEIGHT)]
    for x in range(WIDTH):
        pixels[0][x] = pixels[HEIGHT - 1][x] = 1
    for y in range(HEIGHT):
        pixels[y][0] = pixels[y][WIDTH - 1] = 1
    for text, top in (('TEST', 10), ('OK', 28)):
        scale_x = 2
        left = (WIDTH - (len(text) * 6 - 1) * scale_x) // 2
        for i, char in enumerate(text):
            for column, bits in enumerate(FONT[char]):
                for row in range(7):
                    if bits >> row & 1:
                        for dx in range(scale_x):
                            for dy in range(2):
                                pixels[top + row * 2 + dy][left + (i * 6 + column) * scale_x + dx] = 1
    for page in range(HEIGHT // 8):
        command(0xB0 + page, COLUMN_OFFSET & 0x0F, 0x10 | COLUMN_OFFSET >> 4)
        row = [sum(pixels[page * 8 + bit][x] << bit for bit in range(8)) for x in range(WIDTH)]
        for start in range(0, WIDTH, 16):
            dev.write(0x40, *row[start:start + 16])
    command(0xAF)
    print('wrote %d pages; the display should show a border with TEST over OK' % (HEIGHT // 8))


if __name__ == '__main__':
    main()
