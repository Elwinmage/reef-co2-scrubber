// Decoding of the Sensirion SCD4x measurement. Portable: also tested on a computer.
#pragma once

#include "sdp810_frame.h"

struct ScdReading {
  float co2{0}, temperature{0}, humidity{0};  // ppm, C, %
};

/// Nine bytes: CO2, temperature, humidity, each followed by its CRC.
inline bool scd41_parse(const uint8_t *buf, size_t len, ScdReading &out) {
  if (len < 9)
    return false;
  for (int i = 0; i < 9; i += 3)
    if (sensirion_crc(buf + i) != buf[i + 2])
      return false;
  out.co2 = static_cast<float>(buf[0] << 8 | buf[1]);
  out.temperature = -45.0f + 175.0f * static_cast<float>(buf[3] << 8 | buf[4]) / 65535.0f;
  out.humidity = 100.0f * static_cast<float>(buf[6] << 8 | buf[7]) / 65535.0f;
  return true;
}
