#!/bin/bash
# Run the simulation in a container.
#   docker/run.sh                 Gazebo and RViz
#   docker/run.sh test            headless smoke test
#   docker/run.sh shell           a shell with the workspace built
#   docker/run.sh exec [cmd...]   join the running container, e.g. to drive it
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
image=jetbot_sim:jazzy
name=jetbot_sim
mode=${1:-sim}
[ $# -gt 0 ] && shift

if [ "$mode" = exec ]; then
    [ $# -gt 0 ] || set -- bash
    tty=(-i); [ -t 0 ] && tty=(-it)
    exec docker exec "${tty[@]}" "$name" bash -ic '"$@"' bash "$@"
fi

docker build -t "$image" -f "$repo/docker/Dockerfile" \
    --build-arg UID="$(id -u)" --build-arg GID="$(id -g)" "$repo"

args=(--rm --name "$name" -v "$repo:/ws/src/jetbot_sim:ro")
[ -t 0 ] && args+=(-it)

# The NVIDIA runtime only works with the proprietary driver. With nouveau, Intel
# or AMD, pass /dev/dri through and let Mesa render.
if [ -e /dev/nvidiactl ] && docker info --format '{{json .Runtimes}}' | grep -q '"nvidia"'; then
    args+=(--gpus all -e NVIDIA_DRIVER_CAPABILITIES=all)
elif [ -e /dev/dri ]; then
    args+=(--device /dev/dri)
    for node in /dev/dri/*; do
        [ -c "$node" ] && args+=(--group-add "$(stat -c %g "$node")")
    done
fi

# GUI: share the X socket and a copy of this display's cookie
if [ "$mode" != test ] && [ -n "${DISPLAY:-}" ]; then
    xauth_file=$(mktemp)
    trap 'rm -f "$xauth_file"' EXIT
    xauth nlist "$DISPLAY" 2>/dev/null | sed 's/^..../ffff/' | xauth -f "$xauth_file" nmerge - 2>/dev/null || true
    args+=(-e DISPLAY -e XAUTHORITY=/tmp/.xauth -v "$xauth_file:/tmp/.xauth:ro"
           -v /tmp/.X11-unix:/tmp/.X11-unix:ro -e QT_X11_NO_MITSHM=1)
fi

case "$mode" in
    sim)   docker run "${args[@]}" "$image" ros2 launch jetbot_sim jetbot-sim.launch.py "$@" ;;
    test)  docker run "${args[@]}" "$image" /ws/src/jetbot_sim/test/smoke_test.sh ;;
    shell) docker run "${args[@]}" "$image" bash ;;
    *)     echo "unknown mode: $mode" >&2; exit 2 ;;
esac
