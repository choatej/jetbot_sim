# Hardware tests

Run on the robot, from a copy of this directory. Direct tests need only Python 3.
**Raise the wheels before any motor test.**

| Script | Checks |
|---|---|
| `test_sensors.py` | proximity sensor, IMU, BME680, OLED presence |
| `test_accel.py` | accelerometer scale on all ranges, factory self-test |
| `test_oled.py` | draws a border with TEST / OK; check by eye |
| `watch_proximity.py` | live proximity reading for a hand test |
| `test_motors.py` | both motors both ways (IMU vibration), driver failsafe |
| `test_motor_sweep.py` | repeated starts and a duty sweep per motor |
| `test_lidar.py` | RPLIDAR C1 identity, health, scans |
| `run_ros_motor_test.sh` | `ros2_control` driving, command timeout, failsafe on kill |
| `run_ros_sensor_test.sh` | `/scan` and test-only sensor topics |

The ROS scripts need the `jetbot_robot:jazzy` image (`docker/robot.sh build`, branch
`motor-driver` or later) and, on top of it,
`docker build -t jetbot_hwtest:jazzy -f ros.Dockerfile .`

`ros_sensors.py` is a test harness, not a driver. Containers on the robot need
`--ipc=host` or `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` to see each other's topics.
