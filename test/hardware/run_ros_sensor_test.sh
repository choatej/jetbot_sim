#!/bin/bash
# Run on the robot: LiDAR driver and sensor test node in ROS. Containers stay up
# for HOLD seconds so another machine on ROS_DOMAIN_ID 42 can subscribe too.
set -u
cd "$(dirname "$0")"
hold=${HOLD:-60}
port=/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_160499d9b231f11187bd8f5f30d20014-if00-port0
trap 'docker rm -f jetbot_hwtest_lidar jetbot_hwtest_sensors >/dev/null 2>&1' EXIT

run() {
    name=$1; shift
    docker run -d --init --stop-signal SIGINT --name "$name" --network host -e ROS_DOMAIN_ID=42 \
        -v "$PWD:/hwtest:ro" -e PYTHONDONTWRITEBYTECODE=1 "$@" >/dev/null
}
run jetbot_hwtest_lidar --device "$port:/dev/ttyUSB0" jetbot_hwtest:jazzy bash -c \
    'source /opt/lidar_ws/install/setup.bash && exec ros2 launch sllidar_ros2 sllidar_c1_launch.py frame_id:=laser_frame'
run jetbot_hwtest_sensors --device /dev/i2c-1 jetbot_hwtest:jazzy python3 /hwtest/ros_sensors.py
sleep 10

docker exec jetbot_hwtest_sensors /robot-entrypoint.sh python3 /hwtest/ros_check_topics.py
echo '--- lidar driver log'
docker logs jetbot_hwtest_lidar 2>&1 | grep -E 'SLLidar|firmware|health|mode|ERROR|WARN'
echo '--- holding'
sleep "$hold"
echo '--- sensor node log'
docker logs jetbot_hwtest_sensors 2>&1 | tail -5
