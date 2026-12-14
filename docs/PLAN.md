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
- The Jetson Nano (B01, judging by its two camera cables) has no SD card in it.
  A card has been found that looks like its old one (see Notes).
- The motors are two-wire gear motors, so there are no wheel encoders.

| # | Iteration | Needs the robot | Status |
|---|---|---|---|
| 0 | Merge the port | no | to do |
| 1 | Boot the Jetson | yes | to do |
| 2 | ROS 2 on the Jetson | yes | to do |
| 3 | Drive the motors | yes | to do |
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

Owner: look for the old SD card. It holds the setup that last worked.

- [ ] If found, image it to a compressed file before booting it. Check the free
      space first, and confirm the device name with `lsblk`
- [ ] If not found, flash JetPack 4.6 for the Jetson Nano Developer Kit (64 GB card)
- [ ] Record `/proc/device-tree/model`, `/etc/nv_tegra_release` and `lsusb`
- [ ] Get Wi-Fi working (RTL8811AU needs a separately installed driver) and SSH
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

- [ ] Write a `ros2_control` hardware interface for the SparkFun motor driver (I2C)
- [ ] Select it in place of the Gazebo plugin with a xacro argument, so the
      simulation still works
- [ ] Without encoders, report the commanded speed as the state, or set
      `open_loop` on `diff_drive_controller`
- [ ] Stop the motors when commands stop arriving or the node exits
- [ ] First run with the wheels off the ground
- [ ] Measure the lowest speed that moves the robot, the top speed, and any
      left/right mismatch. Put them in the controller config

Done when keyboard teleop drives the real robot and it stops on release.

## 4. Lidar

- [ ] Build the YDLIDAR SDK and `ydlidar_ros2_driver` in the robot image
- [ ] Publish `/scan` in the `laser_frame` frame, as in simulation
- [ ] Check which way the scan's zero points, and fix the frame if needed
- [ ] Add a udev rule so the serial device name stays put

Done when the room's outline in RViz matches the real room and turns correctly.

## 5. IMU and odometry

- [ ] Publish `/imu/data` from the MPU9250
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

- 2026-12-14: found a card whose `/etc/nv_tegra_release` reads R32, revision 7.1,
  board `t210ref`, aarch64. That is JetPack 4.6.1 for the Nano family. Not yet
  imaged, booted or checked for the Wi-Fi driver.
