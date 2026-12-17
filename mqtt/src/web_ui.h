#pragma once

#include <WebServer.h>

#include "device.h"
#include "mqtt_link.h"

class WebUi {
 public:
  WebUi(Device &dev, MqttLink &mqtt) : dev_(dev), mqtt_(mqtt), server_(80) {}
  void begin();
  void loop();
  /// Set by the network code: the page then starts on the Wi-Fi settings.
  bool setup_mode{false};
  /// Set when new Wi-Fi settings must be applied.
  bool wifi_changed{false};

 protected:
  bool allowed_(bool post);
  void send_json_(int code, const JsonDocument &d);
  void send_result_(const char *error);
  void handle_state_();
  void handle_settings_();
  void handle_action_();
  void handle_photo_();
  void handle_scan_();
  void handle_upload_();

  Device &dev_;
  MqttLink &mqtt_;
  WebServer server_;
  bool upload_ok_{false};
  uint32_t restart_at_{0};
};
