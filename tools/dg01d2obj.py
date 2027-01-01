#!/usr/bin/env python3
"""Make the gear motor mesh from the dimensions on DAGU's DG01D drawing.

    tools/dg01d2obj.py      regenerate meshes/motor

https://cdn.sparkfun.com/datasheets/Robotics/DG01D.jpg

The origin is on the output shaft, midway through the gearbox. +x points to the
end with the mounting tab, y is along the shaft and z is up. The split between
gearbox and motor, and the motor can, are read from the drawing's proportions.
"""
import math
import pathlib

from eagle2obj import Mesh

OUT = pathlib.Path(__file__).resolve().parent.parent / 'meshes' / 'motor'

LENGTH = 64.2     # without the tab
THICKNESS = 18.8  # along the shaft
HEIGHT = 22.5
SHAFT_FROM_END = 11.2
GEARBOX = 37.0

COLOURS = {
    'gearbox': (0.95, 0.80, 0.10),
    'can': (0.62, 0.63, 0.65),
    'strap': (0.88, 0.88, 0.84),
    'shaft': (0.80, 0.80, 0.82),
}


def box(mesh, material, x, y, z):
    """A box from (min, max) along each axis, in mm."""
    mesh.prism(material, [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])],
               *z)


def rod(mesh, material, axis, start, end, radius, centre=(0.0, 0.0), flat=None):
    """A round bar along x or y, optionally with two flats `flat` mm apart."""
    points = []
    for i in range(20):
        a = 2 * math.pi * i / 20
        u, v = radius * math.cos(a), radius * math.sin(a)
        if flat:
            v = max(-flat / 2, min(flat / 2, v))
        points.append((u + centre[0], v + centre[1]))
    part = Mesh()
    part.prism(material, points, start, end)
    turn = {'x': lambda u, v, w: (w, u, v), 'y': lambda u, v, w: (v, w, u)}[axis]
    for triangle in part.faces[material]:
        mesh.tri(material, *(turn(*p) for p in triangle))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'motor.mtl').write_text(''.join(
        f'newmtl {name}\nKa {r} {g} {b}\nKd {r} {g} {b}\nKs 0.2 0.2 0.2\n'
        for name, (r, g, b) in COLOURS.items()))
    mesh = Mesh()
    front = SHAFT_FROM_END
    back = front - LENGTH
    joint = front - GEARBOX
    half_t, half_h = THICKNESS / 2, HEIGHT / 2

    box(mesh, 'gearbox', (joint, front), (-half_t, half_t), (-half_h, half_h))
    box(mesh, 'gearbox', (front, front + 5.0), (-1.5, 1.5), (-2.8, 2.8))  # tab
    # output shaft, out of both sides
    for side in (-1, 1):
        face = side * half_t
        rod(mesh, 'strap', 'y', *sorted((face, face + side * 1.0)), 3.6)
        rod(mesh, 'strap', 'y', *sorted((face, face + side * 9.8)), 2.7,
            flat=3.6)
    # motor can, its strap and the back shaft
    can_end = back + 2.0
    rod(mesh, 'can', 'x', can_end, joint, 10.0, flat=15.0)
    for z in ((-half_h, -10.0), (10.0, half_h)):
        box(mesh, 'strap', (back, joint), (-4.0, 4.0), z)
    box(mesh, 'strap', (back, can_end), (-7.5, 7.5), (-half_h, half_h))
    rod(mesh, 'shaft', 'x', back - 8.0, back, 1.0)

    mesh.write(OUT / 'dg01d.obj', (0.0, 0.0), 'motor.mtl', 'tools/dg01d2obj.py')


if __name__ == '__main__':
    main()
