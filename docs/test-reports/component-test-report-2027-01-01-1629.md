# JetBot component test report

Tested Jan 1, 2027.

## Summary

Every connected component responds and works, directly and wherever ROS can reach it. The one hardware fault to fix is the IMU accelerometer, which reads 1.27 g where it should read 1.00 g.

| Component | Direct test | ROS test |
| --- | --- | --- |
| Motors and motor driver | Pass: both turn both ways | Pass: project’s own `ros2_control` driver |
| RPLIDAR C1 | Pass: 10 Hz scans | Pass: `/scan` at 10 Hz |
| IMU (MPU9255) | **Accelerometer z offset or scale error**; gyro and magnetometer respond | Publishes, via test-only node |
| Proximity sensor (VCNL4040) | Pass: responds to a hand | Publishes, via test-only node |
| Environment sensor (BME680) | Pass: plausible readings | Publishes, via test-only node |
| OLED display | Pass: test text seen | Not tested: no ROS node |
| Jetson and Wi-Fi | Pass | Pass: topics reach the workstation |
| Stereo cameras | Not tested: not installed | Not tested |

## Setup

Tests ran on the robot, `bombur` (Jetson Nano, JetPack R32.7.1), with the wheels raised and the cameras removed. The proximity sensor was dangling on its cable.

- All five I2C devices answered on bus 1: OLED 0x3D, motor driver 0x5D, proximity 0x60, IMU 0x68, BME680 0x77.
- The LiDAR is on USB as `ttyUSB0`.
- Direct tests are plain Python against I2C and serial, with no ROS.
- ROS tests use Jazzy in containers, with the existing robot image, which matches branch `motor-driver`. The LiDAR driver was added in a test image, `jetbot_hwtest:jazzy`.
- Motor movement was measured by IMU vibration and driver registers, and watched by the owner.

## Direct hardware tests

### Motors

Both motors turned forward and reverse, and the driver stopped them by itself once commands ceased. The right motor (B) started 8 of 8 times.

The wheels were seen to move as described. The right motor registers less vibration than the left, most likely because the IMU sits on the left side. The robot was also propped up and not evenly balanced, so treat these figures as evidence of movement, not a speed comparison.

| Duty (of 127) | Left (A) vibration, g | Right (B) vibration, g |
| --- | --- | --- |
| 12 | 0.008 | 0.006 |
| 20 | 0.023 | 0.009 |
| 28 | 0.039 | 0.015 |
| 40 | 0.058 | 0.031 |
| 64 | 0.118 | 0.034 |
| 96 | 0.129 | 0.059 |
| 127 | 0.174 | 0.113 |

Idle vibration is about 0.005 g.

### LiDAR

- Model 0x41, firmware 1.02, health good.
- 10.00 Hz, 472 to 528 points per turn, no lost bytes.
- 88.7% valid returns, from 0.40 m to 6.22 m.
- First data arrives 2.1 s after the scan command.

### IMU

- Gravity reads 1.266 g at rest, almost all on z (+1.265 g). It is the same on all four ranges (1.278 to 1.279 g in a second run), and the built-in self-test passes. So the cause is in the sensor, not the settings.
- Gyro bias at rest is -0.87, +0.78 and +0.52 deg/s (x, y, z), with noise under 0.13 deg/s.
- Magnetometer reads 52 µT, uncalibrated.

### Proximity sensor

Readings rose from 1.8 to 3.9 to 5.3 counts as LED current went from 50 to 120 to 200 mA, so the emitter and detector respond. Ambient light read 981 lux. In a later 10-second hand test, the count climbed from 2 to 2253 as a hand approached.

### Environment sensor

21.9 to 22.2 °C, 981 hPa, 40% relative humidity. Gas resistance swung between 2 and 29 kΩ, so do not treat it as an air-quality value yet.

### OLED display

The display accepted a pattern: a border with **TEST** over **OK**. TEST and OK were seen on separate lines.

### Jetson and Wi-Fi

- 20 of 20 pings to the router, 2.3 ms average.
- 3.3 GB of memory free and 42 GB of disk free at the start.
- Temperatures at or below 50 °C.

## ROS tests

### Motor control

The controllers activated, `/joint_states` ran at 100 Hz and `/odom` at 50 Hz, and every command reached the driver correctly. The robot has no encoders, so the joint speeds and odometry only echo the command.

| `/cmd_vel` command | Left, right (rad/s) | Driver A, B | Vibration, g |
| --- | --- | --- | --- |
| None (idle) | 0, 0 | 0x80, 0x80 | 0.005 |
| Forward 0.2 m/s | +6.15, +6.15 | 0xc0, 0xc0 | 0.117 |
| Reverse 0.2 m/s | -6.15, -6.15 | 0x40, 0x40 | 0.133 |
| Turn left 2 rad/s | -3.85, +3.85 | 0x58, 0xa8 | 0.050 |
| Turn right 2 rad/s | +3.85, -3.85 | 0xa8, 0x58 | 0.070 |
| Forward 0.4 m/s | +12.30, +12.30 | 0xff, 0xff | 0.190 |
| Commands stopped | 0, 0 | 0x80, 0x80 | 0.011 |

0x80 is stopped. Killing the controller container while driving also stopped the motors: vibration fell from 0.135 g to 0.006 g within 1.5 s.

### LiDAR and sensors

The workstation received all of these from the robot over Wi-Fi (ROS domain 42).

| Topic | Rate | Sample |
| --- | --- | --- |
| `/scan` | 10.0 Hz | 669 of 720 rays finite, frame `laser_frame` |
| `/hwtest/imu` | 44 Hz | 12.4 m/s² at rest (should be 9.8) |
| `/hwtest/mag` | 10 Hz | 53 µT |
| `/hwtest/proximity` | 10 Hz | 6 counts |
| `/hwtest/illuminance` | 10 Hz | 929 lux |
| `/hwtest/temperature` | 1 Hz | 23.7 °C |
| `/hwtest/pressure` | 1 Hz | 98 103 Pa |
| `/hwtest/humidity` | 1 Hz | 0.37 |
| `/hwtest/gas_ohm` | 1 Hz | 13 127 Ω |

The `/hwtest` topics come from a node written for this test. The project has no ROS drivers for these sensors yet.

## Problems and next steps

### Problems found

- **IMU accelerometer:** calibrate it before using it for odometry. Reading it level and then upside down separates offset from scale.
- **Containers cannot see each other’s topics:** on the robot, a second container received no `/scan` with default settings. `--ipc=host` or `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` fixed it. The workstation was not affected.
- **Robot image is behind:** it has no LiDAR driver and its model still describes the YDLIDAR, so `laser_frame` is in the wrong place. Rebuild from `rplidar-c1` and add `sllidar_ros2`.
- The controller warns it cannot use real-time scheduling. Driving worked regardless.

### Not tested

- Cameras (not installed).
- Battery shield: there is no reading for its voltage or charge.
- Speed on the floor, minimum speed under load and left/right mismatch.
- LiDAR zero direction, which needs it mounted in its final position.

### Test scripts

The scripts are in [`test/hardware/`](../../test/hardware/).
