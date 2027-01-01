// ros2_control hardware interface for the JetBot's two motors.
// There are no wheel encoders: the state is the commanded speed, and position is its integral.
#include <string>

#include "hardware_interface/system_interface.hpp"
#include "hardware_interface/types/hardware_interface_type_values.hpp"
#include "jetbot_sim/scmd.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"

namespace jetbot_sim
{
using hardware_interface::CallbackReturn;
using hardware_interface::return_type;

class ScmdSystem : public hardware_interface::SystemInterface
{
public:
  ~ScmdSystem() override {halt();}

  CallbackReturn on_init(
    const hardware_interface::HardwareComponentInterfaceParams & params) override
  {
    if (SystemInterface::on_init(params) != CallbackReturn::SUCCESS) {
      return CallbackReturn::ERROR;
    }
    if (info_.joints.size() != 2) {
      RCLCPP_ERROR(get_logger(), "expected the left joint and the right joint");
      return CallbackReturn::ERROR;
    }
    try {
      device_path_ = info_.hardware_parameters.at("i2c_device");
      address_ = std::stoi(info_.hardware_parameters.at("i2c_address"), nullptr, 0);
      left_is_a_ = info_.hardware_parameters.at("left_motor") == "A";
      invert_[0] = flag("invert_left");
      invert_[1] = flag("invert_right");
      max_speed_ = std::stod(info_.hardware_parameters.at("max_wheel_speed"));
      min_duty_ = std::stoi(info_.hardware_parameters.at("min_duty"));
      failsafe_ = std::stoi(info_.hardware_parameters.at("failsafe_time"));
    } catch (const std::exception & e) {
      RCLCPP_ERROR(get_logger(), "bad hardware parameter: %s", e.what());
      return CallbackReturn::ERROR;
    }
    // Refuse to run without the driver's own stop: it covers a hung or killed process.
    if (!(max_speed_ > 0.0) || failsafe_ < 1 || failsafe_ > 255) {
      RCLCPP_ERROR(get_logger(), "max_wheel_speed must be > 0 and failsafe_time 1..255");
      return CallbackReturn::ERROR;
    }
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_configure(const rclcpp_lifecycle::State &) override
  {
    uint8_t id = 0;
    if (!device_.open(device_path_, address_) || !device_.read(scmd::REG_ID, id) ||
      id != scmd::ID_VALUE)
    {
      RCLCPP_ERROR(
        get_logger(), "no motor driver at 0x%02x on %s (id 0x%02x)",
        address_, device_path_.c_str(), id);
      return CallbackReturn::ERROR;
    }
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_activate(const rclcpp_lifecycle::State &) override
  {
    for (const auto & joint : info_.joints) {
      set_command(joint.name + "/velocity", 0.0);
      set_state(joint.name + "/position", 0.0);
      set_state(joint.name + "/velocity", 0.0);
    }
    const bool ok = device_.write(scmd::REG_MA_DRIVE, scmd::STOP) &&
      device_.write(scmd::REG_MB_DRIVE, scmd::STOP) &&
      device_.write(scmd::REG_FSAFE_TIME, static_cast<uint8_t>(failsafe_)) &&
      device_.write(scmd::REG_DRIVER_ENABLE, 1);
    return ok ? CallbackReturn::SUCCESS : CallbackReturn::ERROR;
  }

  CallbackReturn on_deactivate(const rclcpp_lifecycle::State &) override
  {
    return halt() ? CallbackReturn::SUCCESS : CallbackReturn::ERROR;
  }

  CallbackReturn on_shutdown(const rclcpp_lifecycle::State &) override
  {
    halt();
    device_.close();
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_error(const rclcpp_lifecycle::State &) override
  {
    halt();
    return CallbackReturn::SUCCESS;
  }

  return_type read(const rclcpp::Time &, const rclcpp::Duration & period) override
  {
    for (std::size_t i = 0; i < 2; ++i) {
      const auto & name = info_.joints[i].name;
      set_state(
        name + "/position",
        get_state(name + "/position") + get_state(name + "/velocity") * period.seconds());
    }
    return return_type::OK;
  }

  return_type write(const rclcpp::Time &, const rclcpp::Duration &) override
  {
    for (std::size_t i = 0; i < 2; ++i) {
      const auto & name = info_.joints[i].name;
      const double speed = get_command(name + "/velocity");
      const uint8_t value = scmd::drive_byte(speed, max_speed_, min_duty_, invert_[i]);
      const bool is_a = (i == 0) == left_is_a_;
      // Written every cycle, which also keeps the driver's failsafe from firing.
      if (!device_.write(is_a ? scmd::REG_MA_DRIVE : scmd::REG_MB_DRIVE, value)) {
        RCLCPP_ERROR(get_logger(), "motor driver write failed");
        return return_type::ERROR;
      }
      set_state(
        name + "/velocity",
        value == scmd::STOP ? 0.0 : std::clamp(speed, -max_speed_, max_speed_));
    }
    return return_type::OK;
  }

private:
  bool flag(const std::string & key) const {return info_.hardware_parameters.at(key) == "true";}

  bool halt()
  {
    // Try all three even if one fails.
    const bool a = device_.write(scmd::REG_MA_DRIVE, scmd::STOP);
    const bool b = device_.write(scmd::REG_MB_DRIVE, scmd::STOP);
    const bool off = device_.write(scmd::REG_DRIVER_ENABLE, 0);
    return a && b && off;
  }

  scmd::Device device_;
  std::string device_path_;
  int address_{0x5D};
  bool left_is_a_{true};
  bool invert_[2]{false, false};
  double max_speed_{0.0};
  int min_duty_{0};
  int failsafe_{0};
};

}  // namespace jetbot_sim

PLUGINLIB_EXPORT_CLASS(jetbot_sim::ScmdSystem, hardware_interface::SystemInterface)
