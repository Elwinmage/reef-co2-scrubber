#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>

#include "scrubber_core.h"

struct Settings {
  // network
  String name{"Scrubber"};
  String wifi_ssid, wifi_pass;
  String web_pass;  // empty: no password on the web page
  bool mqtt_on{false};
  String mqtt_host;
  uint16_t mqtt_port{1883};
  String mqtt_user, mqtt_pass;
  String discovery{"homeassistant"};
  // measurement
  uint16_t interval_min{60};
  uint8_t replace_at{80};  // %
  co2scrub::Roi roi;
  uint16_t rotation{0};
  uint16_t exposure{300};
  uint8_t gain{0};
  // trap and air flow
  bool contact_inverted{false};
  bool led_inverted{false};  // relay boards are often active low
  float flow_min{200};

  void load();
  void save() const;
  /// Secrets are never sent out: only whether they are set.
  void to_json(JsonObject o) const;
  /// Partial update. Returns an error code for the page, or nullptr.
  const char *from_json(JsonObjectConst o);
};

/// Learnt values, kept apart from the settings.
struct Memory {
  co2scrub::Calibration cal;
  co2scrub::UsageTracker usage;
  float flow_k{135.0f};
  float flow_zero{0};
  bool trap_alert{false};

  void load();
  void save() const;
};
