#!/usr/bin/env python3
"""Print the proximity reading for 30 s. Move your hand toward the sensor and away."""
import time

from jetbot_hw import Proximity

sensor = Proximity()
sensor.start()
try:
    for _ in range(100):
        counts, lux, _ = sensor.sample()
        print('%5d counts  %6.0f lux  %s' % (counts, lux, '#' * min(60, counts // 10)), flush=True)
        time.sleep(0.3)
finally:
    sensor.stop()
