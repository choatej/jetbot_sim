# Datasheets and CAD files

Vendor documents are linked here rather than copied into the repository. What the
model takes from each is noted. Parts are listed in [BOM.md](BOM.md).

| Part | Documents | In the model |
|---|---|---|
| Camera, LI-IMX219-MIPI-FF-NANO-H136 | [specification](https://cdn.sparkfun.com/assets/6/9/7/7/3/DS-16260-Leopard_Imaging_Camera_-_136_Degree_FOV.pdf) | 136 degree horizontal FOV, 25 mm board. The sheet gives TV distortion under 15% and a module 15.3 mm high; distortion is not modelled. |
| RPLIDAR C1 | [datasheet](https://files.waveshare.com/wiki/RPLIDAR-C1/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf) (Waveshare copy), [spec page](https://www.slamtec.com/en/C1/Spec), [STEP model](https://download.slamtec.com/api/download/rplidar-c1-model-3d-stp/1?lang=netural) (open in a browser; scripts get a 403) | Range, rate, sample count and noise. Mesh from Husarion. |
| IMU, MPU-9250 | [product specification rev 1.1](https://xdevs.com/doc/TDK/MPU-9250_Rev_1.1.pdf) (mirror) | Gyroscope and accelerometer noise. |
| Proximity sensor, VCNL4040 | [datasheet](https://www.vishay.com/docs/84274/vcnl4040.pdf) | 20 cm reach. SparkFun board mesh. |
| Qwiic motor driver | [hookup guide](https://learn.sparkfun.com/tutorials/hookup-guide-for-the-qwiic-motor-driver), [DRV8835](https://www.ti.com/lit/ds/symlink/drv8835.pdf) | Board mesh, not placed. |
| Micro OLED, LCD-14532 | [SSD1306](https://cdn.sparkfun.com/assets/learn_tutorials/3/0/8/SSD1306.pdf) | Board mesh, not placed. |
| Qwiic pHAT v2.0 | [dimensions](https://cdn.sparkfun.com/assets/6/1/a/7/a/SparkFun_Qwiic_pHAT_v20_Board_Dimensions.png) | Board mesh, on the Jetson's header. |
| BME680 | [datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme680-ds001.pdf) | Board mesh, not placed. Gas and weather sensing are not simulated. |
| Gear motors, DAGU DG01D 48:1 | [drawing](https://cdn.sparkfun.com/datasheets/Robotics/DG01D.jpg) | Size, shaft position, 90 rpm at 4.5 V and 800 gf cm. Mesh made from the drawing by `tools/dg01d2obj.py`. |
| Chassis kit v2 | [assembly guide](https://learn.sparkfun.com/tutorials/assembly-guide-for-sparkfun-jetbot-ai-kit-v20/introduction) | No CAD files found. Plain shapes. |
| Jetson Nano | [NVIDIA download centre](https://developer.nvidia.com/embedded/downloads) (STEP model, needs a developer account) | Plain blocks on 20 mm standoffs. |

No CAD model was found for the battery shield, the 18650 cells or the Wi-Fi adapter.

NVIDIA's [jetbot repository](https://github.com/NVIDIA-AI-IOT/jetbot) has MIT
licensed STL files, but its chassis is the 3D printed one, not this plate chassis.
