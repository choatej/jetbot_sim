# The robot image plus the RPLIDAR driver, for hardware testing. Build on the robot:
#   docker build -t jetbot_hwtest:jazzy -f ros.Dockerfile .
FROM jetbot_robot:jazzy

# Same commit as docker/lidar.Dockerfile
ARG SLLIDAR_COMMIT=34300099fadfc772965962dec837bf436706188f

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    && git clone https://github.com/Slamtec/sllidar_ros2 /opt/lidar_ws/src/sllidar_ros2 \
    && git -C /opt/lidar_ws/src/sllidar_ros2 checkout --detach "$SLLIDAR_COMMIT" \
    && . /opt/ros/jazzy/setup.sh \
    && cd /opt/lidar_ws \
    && colcon build
