# 80 mm stereo camera bar

Bolts onto the stock JetBot front camera plate, using the holes the cameras use
now. Untested on the robot.

| File | What it is |
|---|---|
| `camera-bar.scad` | Source (OpenSCAD) |
| `camera-bar.stl`, `camera-bar.gcode` | The bar, about 1 h 10 min |
| `fit-test.stl`, `fit-test.gcode` | 1 mm hole template, about 12 min |
| `mp-cadet.ini` | PrusaSlicer settings used for the G-code (PLA, 210 C) |

## Before printing the bar

1. Print `fit-test.gcode` and hold it against the camera plate. All eight holes
   should line up with the ones the cameras use.
2. Measure how far the side brackets (or anything else) stick out in front of
   that plate. `spacer` must be larger. It is set to 5 mm.

## Hardware

- Cameras: 8 x M2 x 5 or 6 screws and M2 nuts (nuts sit in the back of the bar).
- Bar to plate: 4 x M2 screws and nuts. Length is about `spacer` + 10 mm.

The proximity sensor stays where it is; check the bar does not cover it.

## After fitting

Use `stereo_baseline:=0.08` and recalibrate the cameras. The lenses also move
forward by `spacer` + 4 mm, which the model does not include yet.
