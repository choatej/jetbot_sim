# Meshes

The board and lidar files are third-party work, or made from it, and keep their own
licenses.

## boards/

Made from SparkFun's hardware design files by `tools/eagle2obj.py`, which changes
them: it adds component bodies with typical heights and colours, draws the Micro
OLED panel, puts the pHAT's socket underneath, and leaves out text objects and the SparkFun and OSHW logos. The board
files and the meshes are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
(see `boards/LICENSE.md`), copyright SparkFun Electronics. SparkFun does not
endorse this project.

| Name | Source |
|---|---|
| `motor_driver` | [Qwiic_Motor_Driver](https://github.com/sparkfun/Qwiic_Motor_Driver) at `4ee98aa` |
| `proximity_vcnl4040` | [Qwiic_Proximity_Sensor](https://github.com/sparkfun/Qwiic_Proximity_Sensor) at `af01991` |
| `micro_oled` (v10) | [Qwiic_Micro_OLED](https://github.com/sparkfun/Qwiic_Micro_OLED) at `c04f7ee` |
| `qwiic_phat` (v2.0) | [Qwiic_pHat_for_Raspberry_Pi_v20.zip](https://cdn.sparkfun.com/assets/4/0/8/4/1/Qwiic_pHat_for_Raspberry_Pi_v20.zip) |
| `bme680` | [Qwiic_Environmental_Sensor_BME680](https://github.com/sparkfun/Qwiic_Environmental_Sensor_BME680) at `ff6f1f2` |

## motor/

Made for this project by `tools/dg01d2obj.py` from the dimensions on DAGU's
[DG01D drawing](https://cdn.sparkfun.com/datasheets/Robotics/DG01D.jpg).

## rplidar/

`c1.glb`, unchanged, from Husarion's
[husarion_components_description](https://github.com/husarion/husarion_components_description)
at `6855ff2`, [Apache 2.0](rplidar/LICENSE.txt).
