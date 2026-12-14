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
| 1 | TP-Link Archer T2U Nano USB Wi-Fi adapter (AC600, Realtek RTL8811AU) | |
| 1 | Jetson Nano | |
| 1 | YDLIDAR X2 | |

Still to identify: the Jetson Nano revision.

The RTL8811AU has no driver in the Jetson Nano's stock kernel as far as we know, so
keep note of the installed one before reflashing the SD card.

## Battery shield ratings

Printed on the board: **5 V at 3 A**, **3 V at 1 A**.

The product page also lists a micro USB input (5 to 8 V), 0.5 A charging, and
over-charge and over-discharge protection. It gives 2 A at 5 V and a size too
narrow for two cells, so it probably describes a different version. Trust the board.

The board measures 48 mm wide.
