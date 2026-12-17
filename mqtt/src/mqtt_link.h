#pragma once

#include <Arduino.h>
#include <mqtt_client.h>

#include "device.h"

class MqttLink {
 public:
  explicit MqttLink(Device &dev) : dev_(dev) {}
  void begin(const String &id);
  /// Call after a change of the MQTT settings.
  void restart();
  void loop();
  bool connected() const { return this->connected_; }
  const char *error() const { return this->error_; }

 protected:
  static void on_event_(void *arg, esp_event_base_t base, int32_t id, void *data);
  void publish_discovery_();
  void publish_state_();

  Device &dev_;
  String id_, base_, uri_, status_topic_;
  esp_mqtt_client_handle_t client_{nullptr};
  QueueHandle_t commands_{nullptr};
  volatile bool connected_{false}, greet_{false};
  const char *volatile error_{""};
  String last_state_;
  uint32_t last_publish_{0}, last_check_{0}, photo_id_{0};
};
