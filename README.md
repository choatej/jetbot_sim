# jetbot_sim

Simulation of a SparkFun JetBot with an RPLIDAR C1 and a forward-facing stereo camera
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

## On the robot

The motors work on the real robot's Jetson. Get the source there, then:

```sh
docker/robot.sh build
docker/robot.sh run                  # motor controllers; Ctrl-C stops them
docker/robot.sh exec ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args -p stamped:=true      # in a second terminal
```

Wheel channel, direction, top speed and minimum duty are launch arguments, for example
`docker/robot.sh run left_motor:=B invert_right:=true`. The motors stop 0.5 s after
commands stop arriving, and the motor driver stops them by itself if the Jetson stops
talking to it. There are no encoders, so `/odom` is only what was commanded.

## RPLIDAR C1 driver

On a workstation, with the lidar on USB (build the simulation image first):

```sh
docker build -t jetbot_sim:jazzy-lidar -f docker/lidar.Dockerfile docker
docker run --rm -it --device /dev/ttyUSB0 --group-add "$(stat -c %g /dev/ttyUSB0)" \
    jetbot_sim:jazzy-lidar bash -c 'source /opt/lidar_ws/install/setup.bash &&
    ros2 launch sllidar_ros2 sllidar_c1_launch.py frame_id:=laser_frame'
```

The robot image does not include the driver yet (iteration 4 of the plan).

## Topics

| Topic | Type |
|---|---|
| `/cmd_vel` | `geometry_msgs/TwistStamped` (in) |
| `/odom`, `/tf`, `/joint_states` | from `ros2_control` |
| `/scan` | `sensor_msgs/LaserScan`, frame `laser_frame` |
| `/stereo/{left,right}/image_raw`, `camera_info` | 640x480 at 30 Hz |
| `/imu/data` | `sensor_msgs/Imu` |
| `/reflectance_range_finder` | `sensor_msgs/LaserScan` with a single ray, 20 cm reach |

Datasheets and CAD sources are in [docs/DATASHEETS.md](docs/DATASHEETS.md), and the
licenses of the third-party meshes in [meshes/README.md](meshes/README.md).
Parts are listed in [docs/BOM.md](docs/BOM.md). What comes next is in [docs/PLAN.md](docs/PLAN.md).

The camera lenses are 33.3 mm apart, centre to centre (`stereo_baseline:=`).

## Measured on the robot

| Value | |
|---|---|
| Camera lens spacing, centre to centre | 33.3 mm |
| Camera lens height | 100 mm |
| Camera and proximity sensor downward tilt | 30 to 33 degrees (model: 32.7, `camera_down_angle:=`) |
| Wheel track | 125 mm |
| Wheel axle behind the front of the bottom plate | about 23 mm |
| Total weight, with the old lidar | 953 g |

## Still to check

| Value | Model uses | Where |
|---|---|---|
| Masses of battery, Jetson and motors | estimates adding up to the total | `xacro/my-jetbot.xacro` |
| Camera field of view | 136 degrees horizontal, no distortion | `xacro/camera.xacro` |
| Top speed | 0.34 m/s, from the motors' rating at an assumed 5 V | `config/controllers.yaml`, `max_wheel_speed` |
| Acceleration | 1 m/s^2 (guess) | `config/controllers.yaml` |
| Lidar position and scan height | RPLIDAR C1 in the middle of the top plate, scan frame 163.5 mm above the floor | `xacro/my-jetbot.xacro`, `xacro/rplidar-c1.xacro` |
| Total weight with the RPLIDAR C1 | 967 g | `test/smoke_test.py` |
| Rear caster height | set level with the wheels | `caster_ball_joint` |
| Proximity sensor position | on the camera mount, below the left camera | `xacro/my-jetbot.xacro` |
