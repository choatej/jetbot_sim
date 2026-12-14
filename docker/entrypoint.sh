#!/bin/bash
# Build the workspace, then run the requested command.
set -e
source /opt/ros/jazzy/setup.bash
cd /ws
colcon build --symlink-install --event-handlers console_cohesion+
source /ws/install/setup.bash
exec "$@"
