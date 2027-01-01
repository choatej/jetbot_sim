# Slamtec RPLIDAR C1 driver layered on the project's Jazzy image.
#   docker build -t jetbot_sim:jazzy-lidar -f docker/lidar.Dockerfile docker
FROM jetbot_sim:jazzy

ARG SLLIDAR_COMMIT=34300099fadfc772965962dec837bf436706188f

USER root
RUN git clone https://github.com/Slamtec/sllidar_ros2 /opt/lidar_ws/src/sllidar_ros2 \
 && git -C /opt/lidar_ws/src/sllidar_ros2 checkout --detach "$SLLIDAR_COMMIT" \
 && . /opt/ros/jazzy/setup.sh \
 && cd /opt/lidar_ws \
 && colcon build
USER dev
