#!/bin/bash
# Run on the robot.
#   docker/robot.sh build
#   docker/robot.sh run [name:=value...]   start the motor controllers, Ctrl-C to stop
#   docker/robot.sh exec [cmd...]          join the running container
# ROS_DOMAIN_ID (default 42) must match on the workstation.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
image=jetbot_robot:jazzy
name=jetbot_robot
mode=${1:-run}
[ $# -gt 0 ] && shift

tty=(); [ -t 0 ] && tty=(-it)
case "$mode" in
    build) docker build -t "$image" -f "$repo/docker/robot.Dockerfile" "$repo" ;;
    run)
        docker run --rm "${tty[@]}" --init --name "$name" --network host \
            -e ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}" \
            --device /dev/i2c-1 --group-add "$(stat -c %g /dev/i2c-1)" \
            "$image" ros2 launch jetbot_sim jetbot-robot.launch.py "$@" ;;
    exec)
        [ $# -gt 0 ] || set -- bash
        docker exec "${tty[@]}" "$name" /robot-entrypoint.sh "$@" ;;
    *) echo "unknown mode: $mode" >&2; exit 2 ;;
esac
