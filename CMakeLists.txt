cmake_minimum_required(VERSION 3.8)
project(jetbot_sim CXX)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

find_package(ament_cmake REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)

# Motor driver for the real robot
add_library(scmd_system SHARED src/scmd_system.cpp)
target_include_directories(scmd_system PRIVATE include)
target_link_libraries(scmd_system
  hardware_interface::hardware_interface
  pluginlib::pluginlib
  rclcpp::rclcpp
  rclcpp_lifecycle::rclcpp_lifecycle)
pluginlib_export_plugin_description_file(hardware_interface jetbot_sim_plugins.xml)

install(TARGETS scmd_system LIBRARY DESTINATION lib)
install(
  DIRECTORY config launch meshes rviz worlds xacro
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_scmd test/test_scmd.cpp)
  target_include_directories(test_scmd PRIVATE include)
endif()

ament_package()
