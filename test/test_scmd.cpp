#include <gtest/gtest.h>

#include <limits>

#include "jetbot_sim/scmd.hpp"

using jetbot_sim::scmd::drive_byte;

TEST(DriveByte, StopsForZeroAndNonsense)
{
  EXPECT_EQ(drive_byte(0.0, 10.0, 40, false), 0x80);
  EXPECT_EQ(drive_byte(std::numeric_limits<double>::quiet_NaN(), 10.0, 0, false), 0x80);
  EXPECT_EQ(drive_byte(5.0, 0.0, 0, false), 0x80);
}

TEST(DriveByte, FullSpeedAndClamping)
{
  EXPECT_EQ(drive_byte(10.0, 10.0, 0, false), 0xFF);
  EXPECT_EQ(drive_byte(-10.0, 10.0, 0, false), 0x01);
  EXPECT_EQ(drive_byte(100.0, 10.0, 0, false), 0xFF);
}

TEST(DriveByte, InvertAndMinimumDuty)
{
  EXPECT_EQ(drive_byte(10.0, 10.0, 0, true), 0x01);
  EXPECT_EQ(drive_byte(0.01, 10.0, 40, false), 0x80 + 40);
  EXPECT_EQ(drive_byte(-0.01, 10.0, 40, false), 0x80 - 40);
}
