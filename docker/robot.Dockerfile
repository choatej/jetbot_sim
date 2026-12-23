# What runs on the robot: ROS 2 Jazzy without Gazebo or RViz.
FROM ros:jazzy-ros-base

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-xacro \
        ros-jazzy-robot-state-publisher ros-jazzy-teleop-twist-keyboard \
    && rm -rf /var/lib/apt/lists/*

COPY . /ws/src/jetbot_sim
WORKDIR /ws
RUN . /opt/ros/jazzy/setup.sh && colcon build --cmake-args -DBUILD_TESTING=OFF

COPY docker/robot-entrypoint.sh /robot-entrypoint.sh
ENTRYPOINT ["/robot-entrypoint.sh"]
# Ctrl-C and `docker stop` must both send SIGINT, so ROS disables the motor driver
STOPSIGNAL SIGINT
CMD ["ros2", "launch", "jetbot_sim", "jetbot-robot.launch.py"]
