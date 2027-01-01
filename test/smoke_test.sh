#!/bin/bash
# Launch headless, then check the sensors and driving. Run it inside the container.
log=/tmp/sim.log
setsid ros2 launch jetbot_sim jetbot-sim.launch.py headless:=true rviz:=false >"$log" 2>&1 &
sim=$!
trap 'kill -INT -- -$sim 2>/dev/null; sleep 2; kill -KILL -- -$sim 2>/dev/null' EXIT

python3 "$(dirname "$0")/smoke_test.py"
status=$?
if [ $status -ne 0 ]; then
    echo '--- simulation log ---'
    tail -60 "$log"
fi
exit $status
