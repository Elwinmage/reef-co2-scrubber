// Decoding of the Sensirion SDP8xx answer. Portable: also tested on a computer.
#pragma once

#include <cstddef>
#include <cstdint>

inline uint8_t sensirion_crc(const uint8_t *d) {
  uint8_t crc = 0xFF;
  for (int i = 0; i < 2; i++) {
    crc ^= d[i];
    for (int b = 0; b < 8; b++)
      crc = crc & 0x80 ? (crc << 1) ^ 0x31 : crc << 1;
  }
  return crc;
}

/// Nine bytes: pressure, temperature, scale factor, each followed by its CRC.
inline bool sdp_parse(const uint8_t *buf, size_t len, float &pascal) {
  if (len < 9)
    return false;
  for (int i = 0; i < 9; i += 3)
    if (sensirion_crc(buf + i) != buf[i + 2])
      return false;
  const int16_t dp = static_cast<int16_t>(buf[0] << 8 | buf[1]);
  const int16_t scale = static_cast<int16_t>(buf[6] << 8 | buf[7]);
  if (scale == 0)
    return false;
  pascal = static_cast<float>(dp) / scale;
  return true;
}
