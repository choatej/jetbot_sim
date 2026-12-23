// SparkFun Serial Controlled Motor Driver (Qwiic motor driver), over Linux i2c-dev.
// Register map: SCMD_config.h in SparkFun's Arduino library.
#pragma once

#include <fcntl.h>
#include <linux/i2c-dev.h>
#include <sys/ioctl.h>
#include <unistd.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string>

namespace jetbot_sim
{
namespace scmd
{
constexpr uint8_t REG_ID = 0x01;
constexpr uint8_t REG_MA_DRIVE = 0x20;
constexpr uint8_t REG_MB_DRIVE = 0x21;
constexpr uint8_t REG_DRIVER_ENABLE = 0x70;
constexpr uint8_t REG_FSAFE_TIME = 0x76;  // 10 ms units, 0 disables
constexpr uint8_t ID_VALUE = 0xA9;
constexpr uint8_t STOP = 0x80;

/// Drive register value for a wheel speed. 0x80 is stopped, 0x01 and 0xFF are full speed.
/// min_duty (0..126) is the smallest duty that turns the wheel: any non-zero speed starts there.
inline uint8_t drive_byte(double speed, double max_speed, int min_duty, bool invert)
{
  if (!std::isfinite(speed) || !(max_speed > 0.0) || std::abs(speed) < 1e-3) {
    return STOP;
  }
  const double fraction = std::min(std::abs(speed) / max_speed, 1.0);
  const int floor = std::clamp(min_duty, 0, 126);
  const int duty = static_cast<int>(std::lround(floor + fraction * (127 - floor)));
  const bool forward = (speed > 0.0) != invert;
  return static_cast<uint8_t>(forward ? STOP + duty : STOP - duty);
}

class Device
{
public:
  Device() = default;
  Device(const Device &) = delete;
  Device & operator=(const Device &) = delete;
  ~Device() {close();}

  bool open(const std::string & path, int address)
  {
    close();
    fd_ = ::open(path.c_str(), O_RDWR);
    if (fd_ >= 0 && ::ioctl(fd_, I2C_SLAVE, address) < 0) {
      close();
    }
    return fd_ >= 0;
  }

  void close()
  {
    if (fd_ >= 0) {
      ::close(fd_);
      fd_ = -1;
    }
  }

  bool write(uint8_t reg, uint8_t value)
  {
    const uint8_t data[2] = {reg, value};
    return fd_ >= 0 && ::write(fd_, data, 2) == 2;
  }

  // The driver wants a stop between setting the register and reading it.
  bool read(uint8_t reg, uint8_t & value)
  {
    if (fd_ < 0 || ::write(fd_, &reg, 1) != 1) {
      return false;
    }
    ::usleep(2000);
    return ::read(fd_, &value, 1) == 1;
  }

private:
  int fd_{-1};
};

}  // namespace scmd
}  // namespace jetbot_sim
