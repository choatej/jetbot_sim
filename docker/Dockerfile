# ROS 2 Jazzy + Gazebo Harmonic, with this package's dependencies.
FROM osrf/ros:jazzy-desktop

COPY package.xml /tmp/deps/jetbot_sim/package.xml
RUN apt-get update \
    && rosdep update --rosdistro jazzy \
    && rosdep install --from-paths /tmp/deps --ignore-src --rosdistro jazzy -y \
    && rm -rf /var/lib/apt/lists/* /tmp/deps

# Build as the host user so nothing in the mounted source ends up owned by root
ARG UID=1000
ARG GID=1000
RUN userdel -r ubuntu 2>/dev/null || true \
    && groupadd -o -g "$GID" dev \
    && useradd -o -m -u "$UID" -g "$GID" -s /bin/bash dev \
    && mkdir -p /ws/src \
    && chown -R dev:dev /ws \
    && echo 'source /opt/ros/jazzy/setup.bash; [ -f /ws/install/setup.bash ] && source /ws/install/setup.bash' >> /home/dev/.bashrc

COPY docker/entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
USER dev
WORKDIR /ws
