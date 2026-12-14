# jetbot_sim

Simulation of a SparkFun JetBot with a YDLidar and a forward-facing stereo camera
pair, for ROS 2 Jazzy and Gazebo Harmonic. Everything runs in a container, so the
host only needs Docker (and an X server for the windows).

## Run

```sh
docker/run.sh                  # Gazebo and RViz
docker/run.sh sim headless:=true rviz:=false
docker/run.sh test             # headless smoke test
docker/run.sh shell            # shell with the workspace built
```

Drive it from a second terminal while the simulation is running:

```sh
docker/run.sh exec ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args -p stamped:=true -p use_sim_time:=true
```

`/cmd_vel` is a `geometry_msgs/TwistStamped`, as `diff_drive_controller` expects on Jazzy.

The NVIDIA runtime is used when the proprietary driver is loaded. Otherwise
`/dev/dri` is passed through and Mesa renders.

## Topics

| Topic | Type |
|---|---|
| `/cmd_vel` | `geometry_msgs/TwistStamped` (in) |
| `/odom`, `/tf`, `/joint_states` | from `ros2_control` |
| `/scan` | `sensor_msgs/LaserScan`, frame `laser_frame` |
| `/stereo/{left,right}/image_raw`, `camera_info` | 640x480 at 30 Hz |
| `/imu/data` | `sensor_msgs/Imu` |
| `/reflectance_range_finder` | `sensor_msgs/LaserScan` with a single ray |

## Values to measure on the real robot

| Value | Model uses | Where |
|---|---|---|
| Distance between camera lenses | 0.06 m (guess) | `stereo_baseline:=` launch argument |
| Camera downward tilt | about 33 degrees | `camera_plate_joint` in `xacro/my-jetbot.xacro` |
| Camera field of view | 136 degrees horizontal, no distortion | `xacro/camera.xacro` |
| Lidar model and scan figures | YDLIDAR X4 (assumed) | `xacro/ydlidar.xacro` |
| Wheel track (centre to centre) | 0.125 m | `xacro/my-jetbot.xacro`, `config/controllers.yaml` |
| Top speed and acceleration | 0.4 m/s, 1 m/s^2 (guess) | `config/controllers.yaml` |
| Rear caster height | set level with the wheels | `caster_ball_joint` |
| `standoff16` mass | 0.5 kg, looks like a typo | `xacro/my-jetbot.xacro` |
| Range sensor position and direction | on the camera plate, facing with the cameras | `xacro/my-jetbot.xacro` |
