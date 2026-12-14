# JetBot bill of materials

| Qty | Part | Link |
|---|---|---|
| 2 | Camera, Leopard Imaging IMX219, 136 degree | https://www.sparkfun.com/leopard-imaging-camera-136-degree-fov.html |
| 1 | Proximity sensor, VCNL4040 (20 cm, Qwiic) | https://www.sparkfun.com/sparkfun-proximity-sensor-breakout-20cm-vcnl4040-qwiic.html |
| 2 | JetBot chassis kit v2 (the second is only for the plates) | https://www.sparkfun.com/jetbot-chassis-kit-v2.html |
| 1 | Micro OLED breakout (Qwiic), LCD-14532 | https://www.digikey.com/en/products/detail/sparkfun-electronics/LCD-14532/8258067 |
| 1 | Qwiic motor driver | https://www.sparkfun.com/sparkfun-qwiic-motor-driver.html |
| 1 | IMU, HiLetgo MPU9250 | http://www.hiletgo.com/ProductDetail/1953399.html |
| 1 | Qwiic pHAT v2.0 | https://www.sparkfun.com/sparkfun-qwiic-phat-v2-0-for-raspberry-pi.html |
| 1 | Environmental sensor, BME680 (Qwiic) | https://www.sparkfun.com/sparkfun-environmental-sensor-breakout-bme680-qwiic.html |
| 2 | 18650 batteries | |
| 1 | 18650 carrier and charging board, diymore Battery Shield V8 | https://www.diymore.cc/collections/hot-sale/products/18650-battery-shield-v8-mobile-power-bank-3v-5v-for-arduino-esp32-esp8266-wifi |
| 1 | TP-Link USB Wi-Fi adapter | |
| 1 | Jetson Nano | |
| 1 | YDLIDAR X2 | |

Still to identify: the Jetson Nano revision and the Wi-Fi adapter model.

## Battery shield ratings

From the product page:

| | |
|---|---|
| 5 V output | 2 A |
| 3 V output | 1 A |
| Input | micro USB, 5 to 8 V |
| Charging current | 0.5 A |
| Protection | over-charge and over-discharge |
| Size | 9.8 x 2.9 cm |

The listed size is too narrow for two 18650 cells side by side, and the robot's
board holds two. These ratings may be for the one-cell model, so check them
against the markings on the board.
