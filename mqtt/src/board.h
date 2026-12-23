// Freenove ESP32-S3 WROOM CAM. GPIO 35-37 (PSRAM) and 38-40 (SD card) are taken.
#pragma once

constexpr int PIN_FLOAT = 14;  // float switch to GND
constexpr int PIN_LED = 21;    // MOSFET gate or relay input, never the LED strip directly
constexpr int PIN_SDA = 41;    // SDP810, SCD41, TCA9548A
constexpr int PIN_SCL = 42;

constexpr int PIN_SERVO = 47;  // SG90 of the fresh air valve

constexpr int CAM_XCLK = 15, CAM_SIOD = 4, CAM_SIOC = 5;
constexpr int CAM_D0 = 11, CAM_D1 = 9, CAM_D2 = 8, CAM_D3 = 10;
constexpr int CAM_D4 = 12, CAM_D5 = 18, CAM_D6 = 17, CAM_D7 = 16;
constexpr int CAM_VSYNC = 6, CAM_HREF = 7, CAM_PCLK = 13;
