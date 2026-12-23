#include "mqtt_link.h"

#include <ArduinoJson.h>
#include <WiFi.h>

#include <cmath>

#include "actions.h"

struct Command {
  char name[24];
  char value[16];
};

void MqttLink::begin(const String &id) {
  this->id_ = id;
  this->base_ = "co2_scrubber/" + id;
  this->status_topic_ = this->base_ + "/status";
  this->commands_ = xQueueCreate(8, sizeof(Command));
  this->restart();
}

void MqttLink::restart() {
  if (this->client_ != nullptr) {
    if (this->connected_)
      esp_mqtt_client_publish(this->client_, this->status_topic_.c_str(), "offline", 0, 1, 1);
    esp_mqtt_client_destroy(this->client_);
    this->client_ = nullptr;
  }
  this->connected_ = false;
  this->error_ = "";
  const Settings &s = this->dev_.settings;
  if (!s.mqtt_on)
    return;
  esp_mqtt_client_config_t c = {};
  c.broker.address.transport = MQTT_TRANSPORT_OVER_TCP;
  c.broker.address.hostname = s.mqtt_host.c_str();
  c.broker.address.port = s.mqtt_port;
  if (s.mqtt_user.length()) {
    c.credentials.username = s.mqtt_user.c_str();
    c.credentials.authentication.password = s.mqtt_pass.c_str();
  }
  c.credentials.client_id = this->id_.c_str();
  c.session.last_will.topic = this->status_topic_.c_str();
  c.session.last_will.msg = "offline";
  c.session.last_will.qos = 1;
  c.session.last_will.retain = 1;
  c.session.keepalive = 30;
  c.buffer.size = 2048;
  c.buffer.out_size = 4096;
  this->client_ = esp_mqtt_client_init(&c);  // copies the strings
  if (this->client_ == nullptr) {
    this->error_ = "init";
    return;
  }
  esp_mqtt_client_register_event(this->client_, MQTT_EVENT_ANY, &MqttLink::on_event_, this);
  esp_mqtt_client_start(this->client_);
}

// Runs in the MQTT task: only flags and the queue are touched here.
void MqttLink::on_event_(void *arg, esp_event_base_t, int32_t id, void *data) {
  auto *self = static_cast<MqttLink *>(arg);
  auto *e = static_cast<esp_mqtt_event_handle_t>(data);
  switch (id) {
    case MQTT_EVENT_CONNECTED:
      self->error_ = "";
      self->greet_ = true;
      self->connected_ = true;
      break;
    case MQTT_EVENT_DISCONNECTED:
      self->connected_ = false;
      break;
    case MQTT_EVENT_ERROR:
      self->error_ = e->error_handle->error_type == MQTT_ERROR_TYPE_CONNECTION_REFUSED ? "refused" : "unreachable";
      break;
    case MQTT_EVENT_DATA: {
      if (e->current_data_offset != 0 || e->topic_len == 0)
        break;
      const String topic(e->topic, e->topic_len);
      Command c = {};
      const String prefix = self->base_ + "/cmd/";
      if (topic.startsWith(prefix)) {
        strlcpy(c.name, topic.c_str() + prefix.length(), sizeof(c.name));
      } else if (e->data_len == 6 && strncmp(e->data, "online", 6) == 0) {
        self->greet_ = true;  // Home Assistant has restarted
        break;
      } else {
        break;
      }
      const size_t n = std::min<size_t>(e->data_len, sizeof(c.value) - 1);
      memcpy(c.value, e->data, n);
      xQueueSend(self->commands_, &c, 0);
      break;
    }
    default:
      break;
  }
}

void MqttLink::publish_discovery_() {
  JsonDocument d;
  JsonObject dev = d["device"].to<JsonObject>();
  dev["identifiers"] = this->id_;
  dev["name"] = this->dev_.settings.name;
  dev["manufacturer"] = "ElwinTech";
  dev["model"] = "CO2 scrubber monitor (MQTT)";
  dev["sw_version"] = FW_VERSION;
  dev["configuration_url"] = "http://" + WiFi.localIP().toString() + "/";
  d["origin"]["name"] = "reef-co2-scrubber";
  d["origin"]["sw_version"] = FW_VERSION;
  d["origin"]["support_url"] = "https://github.com/Elwinmage/reef-co2-scrubber";
  d["availability_topic"] = this->status_topic_;
  d["state_topic"] = this->base_ + "/state";
  JsonObject cmps = d["components"].to<JsonObject>();
  auto add = [&](const char *platform, const char *key, const char *name) {
    JsonObject o = cmps[key].to<JsonObject>();
    o["platform"] = platform;
    o["unique_id"] = this->id_ + "_" + key;
    o["name"] = name;
    return o;
  };
  auto sensor = [&](const char *key, const char *name, const char *unit, const char *icon, bool diagnostic) {
    JsonObject o = add("sensor", key, name);
    o["value_template"] = String("{{ value_json.") + key + " }}";
    if (unit != nullptr) {
      o["unit_of_measurement"] = unit;
      o["state_class"] = "measurement";
    }
    o["icon"] = icon;
    if (diagnostic)
      o["entity_category"] = "diagnostic";
    return o;
  };
  // An option that is off leaves only its platform, which removes the entity from Home Assistant.
  auto drop = [&](const char *platform, const char *key) { cmps[key]["platform"] = platform; };
  const Settings &cfg = this->dev_.settings;
  sensor("usage", "Lime usage", "%", "mdi:gauge", false);
  sensor("reading", "Lime reading", "%", "mdi:eyedropper", true);
  sensor("days_left", "Lime days left", "d", "mdi:calendar-clock", false);
  sensor("hours", "Lime running time", "h", "mdi:timer-sand", true);
  sensor("status", "Lime status", nullptr, "mdi:information-outline", true);
  sensor("profile", "Lime profile", nullptr, "mdi:view-sequential", true);
  sensor("flow", "Air flow", "L/h", "mdi:weather-windy", false);
  sensor("pressure", "Differential pressure", "Pa", "mdi:gauge-low", true);
  auto binary = [&](const char *key, const char *name, bool problem) {
    JsonObject o = add("binary_sensor", key, name);
    o["value_template"] = String("{{ 'ON' if value_json.") + key + " else 'OFF' }}";
    if (problem) {
      o["device_class"] = "problem";
    } else {
      o["entity_category"] = "diagnostic";
    }
  };
  if (cfg.co2_outlet) {
    sensor("co2_outlet", "CO2 outlet", "ppm", "mdi:molecule-co2", false)["device_class"] = "carbon_dioxide";
    sensor("co2_passing", "CO2 passing", "%", "mdi:molecule-co2", false);
    sensor("humidity_outlet", "Humidity outlet", "%", "mdi:water-percent", true)["device_class"] = "humidity";
  }
  if (cfg.co2_room)
    sensor("co2_room", "CO2 room", "ppm", "mdi:molecule-co2", false)["device_class"] = "carbon_dioxide";
  if (cfg.valve_on)
    sensor("valve", "Fresh air valve", "%", "mdi:valve", false);
  binary("trap_full", "Trap full", true);
  binary("flow_low", "Air flow low", true);
  binary("spent", "Lime spent", true);
  binary("contact", "Float contact", false);
  auto button = [&](const char *key, const char *name, const char *icon) {
    JsonObject o = add("button", key, name);
    o["command_topic"] = this->base_ + "/cmd/" + key;
    o["icon"] = icon;
  };
  button("measure", "Measure", "mdi:camera");
  button("refill", "Lime refilled", "mdi:cup-water");
  button("learn_used", "Learn spent lime", "mdi:eyedropper");
  button("zero_flow", "Zero air flow", "mdi:numeric-0-circle-outline");
  JsonObject light = add("light", "light", "Lighting");
  light["command_topic"] = this->base_ + "/cmd/light";
  light["payload_on"] = "1";
  light["payload_off"] = "0";
  light["state_value_template"] = "{{ 1 if value_json.light else 0 }}";
  JsonObject cam = add("camera", "camera", "Soda lime");
  cam["topic"] = this->base_ + "/photo";
  if (cfg.valve_on) {
    JsonObject o = add("switch", "valve_auto", "Automatic valve");
    o["command_topic"] = this->base_ + "/cmd/valve_auto";
    o["payload_on"] = "1";
    o["payload_off"] = "0";
    o["state_on"] = "1";
    o["state_off"] = "0";
    o["value_template"] = "{{ 1 if value_json.valve_auto else 0 }}";
    o["icon"] = "mdi:valve";
    o = add("number", "valve_opening", "Manual valve opening");
    o["command_topic"] = this->base_ + "/cmd/valve_opening";
    o["value_template"] = "{{ value_json.valve_manual }}";
    o["unit_of_measurement"] = "%";
    o["step"] = 5;
    o["icon"] = "mdi:valve";
    // Written by the blueprint scrubber_ph.yaml, every few minutes.
    o = add("number", "ph", "Tank pH");
    o["command_topic"] = this->base_ + "/cmd/ph";
    o["value_template"] = "{{ value_json.ph }}";
    o["min"] = 6;
    o["max"] = 10;
    o["step"] = 0.01;
    o["mode"] = "box";
    o["icon"] = "mdi:ph";
  }
  if (!cfg.co2_outlet)
    for (const char *k : {"co2_outlet", "co2_passing", "humidity_outlet"})
      drop("sensor", k);
  if (!cfg.co2_room)
    drop("sensor", "co2_room");
  if (!cfg.valve_on) {
    drop("sensor", "valve");
    drop("switch", "valve_auto");
    drop("number", "valve_opening");
    drop("number", "ph");
  }
  if (!cfg.camera_on) {
    for (const char *k : {"usage", "reading", "days_left", "status", "profile"}) {
      cmps.remove(k);
      drop("sensor", k);
    }
    for (const char *k : {"measure", "learn_used"}) {
      cmps.remove(k);
      drop("button", k);
    }
    cmps.remove("light");
    drop("light", "light");
    cmps.remove("camera");
    drop("camera", "camera");
  }
  String s;
  serializeJson(d, s);
  const String topic = this->dev_.settings.discovery + "/device/" + this->id_ + "/config";
  esp_mqtt_client_publish(this->client_, topic.c_str(), s.c_str(), s.length(), 1, 1);
}

static void put(JsonDocument &d, const char *key, float v, int decimals) {
  if (std::isnan(v)) {
    d[key] = nullptr;
    return;
  }
  const float m = powf(10, decimals);
  d[key] = roundf(v * m) / m;
}

void MqttLink::publish_state_() {
  const Device &v = this->dev_;
  JsonDocument d;
  const bool known = v.memory.cal.has_fresh;
  put(d, "usage", known ? v.memory.usage.held : NAN, 0);
  put(d, "reading", v.wear().valid ? v.wear().percent : NAN, 1);
  const float days = v.memory.usage.days_left();
  put(d, "days_left", days >= 0 ? days : NAN, 0);
  put(d, "hours", v.memory.usage.hours, 0);
  d["status"] = v.status();
  d["profile"] = v.profile();
  put(d, "flow", v.flow().flow(), 0);
  put(d, "pressure", v.flow().pressure(), 1);
  d["trap_full"] = v.trap_full();
  d["flow_low"] = v.flow_low();
  d["spent"] = v.spent();
  d["contact"] = v.contact();
  d["light"] = v.light();
  if (v.settings.co2_outlet) {
    put(d, "co2_outlet", v.co2().outlet(), 0);
    put(d, "co2_passing", v.co2().passing(), 0);
    put(d, "humidity_outlet", std::isnan(v.co2().outlet()) ? NAN : v.outlet_sensor().last.humidity, 0);
  }
  if (v.settings.co2_room)
    put(d, "co2_room", v.co2().room(), 0);
  if (v.settings.valve_on) {
    put(d, "valve", v.valve().opening(), 0);
    d["valve_auto"] = v.settings.valve_auto;
    put(d, "valve_manual", v.settings.valve_manual, 0);
    put(d, "ph", v.valve().ph(), 2);
  }
  String s;
  serializeJson(d, s);
  const uint32_t now = millis();
  // At once for alerts and measures, every 15 s at most for the moving flow, every 5 min anyway.
  String key = String(v.trap_full()) + v.flow_low() + v.spent() + v.contact() + v.light() + v.status() +
               String(v.memory.usage.held) + String(v.photo_id()) + v.settings.valve_auto + String(v.valve().opening()) +
               String(v.settings.valve_manual);
  if (s == this->last_state_ && now - this->last_publish_ < 300000)
    return;
  static String last_key;
  if (key == last_key && now - this->last_publish_ < 15000)
    return;
  last_key = key;
  this->last_state_ = s;
  this->last_publish_ = now;
  esp_mqtt_client_publish(this->client_, (this->base_ + "/state").c_str(), s.c_str(), s.length(), 0, 1);
}

void MqttLink::loop() {
  Command c;
  while (this->commands_ != nullptr && xQueueReceive(this->commands_, &c, 0) == pdTRUE) {
    const String name(c.name);
    // Only what is announced to Home Assistant; the rest belongs to the web page.
    if (name == "measure" || name == "refill" || name == "learn_used" || name == "zero_flow" || name == "light" ||
        name == "ph" || name == "valve_auto" || name == "valve_opening") {
      const char *err = run_action(this->dev_, name, atof(c.value));
      if (err != nullptr)
        log_w("command %s: %s", c.name, err);
    }
  }
  if (!this->connected_ || this->client_ == nullptr)
    return;
  if (this->greet_) {
    this->greet_ = false;
    esp_mqtt_client_subscribe(this->client_, (this->base_ + "/cmd/+").c_str(), 1);
    esp_mqtt_client_subscribe(this->client_, (this->dev_.settings.discovery + "/status").c_str(), 1);
    this->publish_discovery_();
    esp_mqtt_client_publish(this->client_, this->status_topic_.c_str(), "online", 0, 1, 1);
    this->last_state_ = "";
    this->last_publish_ = 0;
    this->photo_id_ = 0;
  }
  if (millis() - this->last_check_ >= 1000) {
    this->last_check_ = millis();
    this->publish_state_();
    if (this->photo_id_ != this->dev_.photo_id() && !this->dev_.photo().empty()) {
      this->photo_id_ = this->dev_.photo_id();
      const auto &p = this->dev_.photo();
      esp_mqtt_client_publish(this->client_, (this->base_ + "/photo").c_str(),
                              reinterpret_cast<const char *>(p.data()), p.size(), 0, 1);
    }
  }
}
