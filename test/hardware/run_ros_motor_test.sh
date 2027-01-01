#!/bin/bash
# Run on the robot, from the directory holding these files. RAISE THE WHEELS.
set -u
cd "$(dirname "$0")"
name=jetbot_hwtest_motors
trap 'docker rm -f "$name" >/dev/null 2>&1' EXIT

docker run -d --init --name "$name" --network host -e ROS_DOMAIN_ID=42 \
    --device /dev/i2c-1 -v "$PWD:/hwtest:ro" -e PYTHONDONTWRITEBYTECODE=1 \
    jetbot_hwtest:jazzy ros2 launch jetbot_sim jetbot-robot.launch.py >/dev/null
sleep 12
ros() { docker exec "$name" /robot-entrypoint.sh "$@"; }

ros ros2 control list_hardware_components
ros ros2 control list_controllers
ros python3 /hwtest/ros_motor_test.py

echo '--- kill the controller while driving: only the driver failsafe can stop the motors'
docker exec -d "$name" /robot-entrypoint.sh ros2 topic pub -r 20 /cmd_vel \
    geometry_msgs/msg/TwistStamped '{header: {stamp: now}, twist: {linear: {x: 0.2}}}'
sleep 4
python3 probe.py 'before kill'
docker kill -s KILL "$name" >/dev/null
sleep 1.5
python3 probe.py '1.5 s after kill'
python3 probe.py --disable 'driver disabled'

echo '--- controller log: warnings and errors'
docker logs "$name" 2>&1 | grep -E 'WARN|ERROR|FATAL' | head -15
