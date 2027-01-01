# JetBot plan

One iteration per session. Start a session with:

> Read `docs/PLAN.md` in the jetbot_sim repo and do iteration N.

## Rules for every session

- Read `README.md` and `docs/BOM.md` first.
- Develop and test in containers. The workstation runs Manjaro, without native ROS.
- Run `docker/run.sh test` before and after changing the simulation.
- Before finishing: tick the iteration's boxes, write what you learned under
  **Notes**, update the status table, and commit.

## Where things stand

- The simulation runs on ROS 2 Jazzy and Gazebo Harmonic, and matches the
  measured dimensions and weight of the robot.
- No code drives the physical robot yet.
- The Jetson Nano (B01, judging by its two camera cables) is out of its SD card,
  which has been found and checked (see Notes).
- The motors are two-wire gear motors, so there are no wheel encoders.

| # | Iteration | Needs the robot | Status |
|---|---|---|---|
| 0 | Merge the port | no | to do |
| 1 | Boot the Jetson | yes | to do |
| 2 | ROS 2 on the Jetson | yes | to do |
| 3 | Drive the motors | yes | in progress |
| 4 | Lidar | yes | to do |
| 5 | IMU and odometry | yes | to do |
| 6 | SLAM and navigation in simulation | no | to do |
| 7 | SLAM and navigation on the robot | yes | to do |
| 8 | Stereo cameras | yes | to do |
| 9 | Small sensors and display | yes | to do |

0 comes first. 6 can happen any time after it. 7 needs 3, 4, 5 and 6.

## 0. Merge the port

- [ ] Open a pull request for `jazzy-port` and merge it (the owner merges)
- [ ] Update the local `main` checkout and remove the `jazzy-port` worktree

Done when `docker/run.sh test` passes on `main`.

## 1. Boot the Jetson

The card is found: JetPack 4.6.1 with SSH, Docker and the Wi-Fi driver.

- [ ] Optional: image the card to a compressed file (about 13 GB is in use)
- [ ] Boot it, and check Wi-Fi connects and SSH works
- [ ] Record `/proc/device-tree/model` and `lsusb`
- [ ] Add the login user to the `docker` group
- [ ] List the I2C devices with `i2cdetect` and record the bus and addresses

Expected default addresses: motor driver 0x5D, proximity 0x60, IMU 0x68,
air sensor 0x77, display 0x3D.

Done when you can SSH to the robot over Wi-Fi.

## 2. ROS 2 on the Jetson

JetPack 4.6 is Ubuntu 18.04, so Jazzy has to run in a container.

- [ ] Build an arm64 Jazzy image, without Gazebo or RViz
- [ ] Check it runs on the Nano's old kernel and Docker version. If it does not,
      stop and choose another base before going further
- [ ] Pass through I2C and the lidar's serial port
- [ ] Set up ROS discovery between robot and workstation

Done when a topic published on the robot can be read on the workstation.

## 3. Drive the motors

- [x] Write a `ros2_control` hardware interface for the SparkFun motor driver (I2C)
- [x] Select it in place of the Gazebo plugin with a xacro argument, so the
      simulation still works
- [x] Without encoders, report the commanded speed as the state, or set
      `open_loop` on `diff_drive_controller`
- [x] Stop the motors when commands stop arriving or the node exits
- [ ] First run with the wheels off the ground
- [ ] Measure the lowest speed that moves the robot, the top speed, and any
      left/right mismatch. Put them in the controller config

Done when keyboard teleop drives the real robot and it stops on release.

## 4. Lidar

- [x] Model the RPLIDAR C1 in place of the YDLIDAR X2
- [ ] Fit the RPLIDAR C1 and add `sllidar_ros2` to the robot image
      (`docker/lidar.Dockerfile` has a working build for the workstation)
- [ ] Measure where it ended up and update the model. Check it clears the IMU: in the
      model their corners overlap
- [ ] Publish `/scan` in the `laser_frame` frame, as in simulation
- [ ] Check which way the scan's zero points, and fix the frame if needed
- [ ] Add a udev rule so the serial device name stays put

Done when the room's outline in RViz matches the real room and turns correctly.

## 5. IMU and odometry

- [ ] Publish `/imu/data` from the IMU (it identifies as an MPU9255)
  - Subtract an accelerometer offset of about +0.026, +0.017, +0.259 g (x, y, z).
    Measured 2027-01-01, upright and upside down: z read +1.262 and -0.744 g, so
    the scale is right (1.003). x and y are rougher, as the surfaces may not be level.
  - Gyroscope bias then: about -0.6, +0.8, -0.3 deg/s. Measure it again at start-up.
- [ ] Fuse it with wheel odometry using `robot_localization`, in simulation too
- [ ] Turn one full circle and compare the reported heading

Done when the heading error after one turn is under 10 degrees.

## 6. SLAM and navigation in simulation

- [ ] Add `slam_toolbox` and save a map of the simulated room
- [ ] Add Nav2, set up for `TwistStamped`, with the robot's footprint and speeds
- [ ] Add a headless test that sends a goal and checks the robot arrives

Done when the new test passes.

## 7. SLAM and navigation on the robot

- [ ] Decide what runs on the Nano and what on the workstation. The Nano has 4 GB
- [ ] Map a real room, then navigate to a goal in it
- [ ] Watch for resets under load. The battery board supplies 5 V at 3 A

Done when the robot reaches a goal on its own.

## 8. Stereo cameras

The risky one: the camera libraries belong to JetPack's Ubuntu 18.04, and may
not work inside a Jazzy container.

- [ ] Try capture on the host first, then decide how to get frames into ROS
- [ ] Publish `/stereo/{left,right}/image_raw` and `camera_info`
- [ ] Calibrate the pair (the lenses are about 33.3 mm apart)
- [ ] Put the calibrated field of view and distortion into the simulation

Done when rectified images line up and a depth estimate of a known object is
close. With lenses this near each other, expect useful depth only at short range.

## 9. Small sensors and display

- [ ] Proximity sensor. It reports reflected light, so calibrate it to distance
- [ ] Battery and status text on the OLED
- [ ] Air quality readings from the BME680

## Notes

Add dated findings here.

- 2026-12-14: checked the recovered card. JetPack 4.6.1 (R32.7.1), Ubuntu 18.04.6,
  kernel 4.9.253-tegra, Docker 20.10.7, `nvidia-docker2`. SSH is enabled with a
  key already authorised, a Wi-Fi network is saved, and `rtl8821au` is included.
  No ROS or robot libraries are installed system-wide. 116 GB, 13 GB used.
  Not yet booted.
- 2026-12-23: Jetson reinstalled (hostname `bombur`, JetPack R32.7.1, Docker 24.0.2).
  Wi-Fi is the TP-Link adapter; the Edimax one dropped incoming traffic. Jazzy containers
  talk to the workstation with host networking. I2C bus 1: display 0x3D, motor driver
  0x5D, proximity 0x60, IMU 0x68 (ID 0x73), BME680 0x77.
- 2026-12-23: motor driver plugin loads on the robot and both controllers activate. Driver
  failsafe confirmed from its registers. Channel-to-wheel mapping and directions not yet
  recorded; no drive command has been sent through ROS yet.
- 2026-12-29: motors replaced; both spin on channels A and B when driven directly over I2C
  (one new motor had a bad connector pin). They are not mounted yet, so left/right and
  direction still need calibrating (`left_motor`, `invert_left`, `invert_right`). Driving
  through ROS is still untested. The robot is now `bombur.agile-coder.org` (192.168.0.126).
- 2026-12-29: drive test through ROS with unmounted motors: 0.28 m/s on `/cmd_vel` commanded
  8.62 rad/s on both wheels, stopped 0.73 s after the last command (timeout plus ramp), and
  the driver was disabled after shutdown. No encoders; the owner watched both motors run
  smoothly and stop.
- 2026-12-30: RPLIDAR C1 tested on the workstation over USB: 460800 baud, model ID 0x41,
  firmware 1.02, `/scan` at 10 Hz with `sllidar_c1_launch.py`. Stable port:
  `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_160499d9b231f11187bd8f5f30d20014-if00-port0`
- 2026-12-31: with positive voltage the right wheel runs in reverse and the left wheel
  forward. The plan is to fix this in the wiring at the motor driver (not done yet), so
  check before also setting `invert_left` or `invert_right`.
- 2026-12-31: considering a rigid printed bar to put the cameras 8 cm apart (optional
  10 cm holes), keeping the downward tilt and the proximity sensor. After fitting it,
  set `stereo_baseline` and recalibrate.
