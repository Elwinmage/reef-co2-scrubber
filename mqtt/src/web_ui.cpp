#include "web_ui.h"

#include <ArduinoJson.h>
#include <Update.h>
#include <WiFi.h>

#include <cmath>

#include "actions.h"
#include "web_page.h"

static const char *const GUARD = "X-Scrubber";

// Every POST needs a custom header, which a page from another site cannot add.
bool WebUi::allowed_(bool post) {
  const String &pass = this->dev_.settings.web_pass;
  if (pass.length() && !this->server_.authenticate("admin", pass.c_str())) {
    this->server_.requestAuthentication(DIGEST_AUTH, "scrubber");
    return false;
  }
  if (post && !this->server_.hasHeader(GUARD)) {
    this->server_.send(403, "text/plain", "missing header");
    return false;
  }
  return true;
}

void WebUi::send_json_(int code, const JsonDocument &d) {
  String s;
  serializeJson(d, s);
  this->server_.sendHeader("Cache-Control", "no-store");
  this->server_.send(code, "application/json", s);
}

void WebUi::send_result_(const char *error) {
  JsonDocument d;
  d["ok"] = error == nullptr;
  if (error != nullptr)
    d["error"] = error;
  this->send_json_(error == nullptr ? 200 : 400, d);
}

void WebUi::begin() {
  const char *headers[] = {GUARD};
  this->server_.collectHeaders(headers, 1);
  this->server_.on("/", HTTP_GET, [this]() {
    if (!this->allowed_(false))
      return;
    this->server_.sendHeader("Content-Encoding", "gzip");
    this->server_.sendHeader("Cache-Control", "no-cache");
    this->server_.send_P(200, "text/html; charset=utf-8", reinterpret_cast<const char *>(WEB_PAGE), WEB_PAGE_LEN);
  });
  this->server_.on("/api/state", HTTP_GET, [this]() { this->handle_state_(); });
  this->server_.on("/api/settings", HTTP_GET, [this]() {
    if (!this->allowed_(false))
      return;
    JsonDocument d;
    this->dev_.settings.to_json(d.to<JsonObject>());
    this->send_json_(200, d);
  });
  this->server_.on("/api/settings", HTTP_POST, [this]() { this->handle_settings_(); });
  this->server_.on("/api/action", HTTP_POST, [this]() { this->handle_action_(); });
  this->server_.on("/api/photo", HTTP_GET, [this]() { this->handle_photo_(); });
  this->server_.on("/api/scan", HTTP_GET, [this]() { this->handle_scan_(); });
  this->server_.on(
      "/api/update", HTTP_POST,
      [this]() {
        if (!this->allowed_(true))
          return;
        this->send_result_(this->upload_ok_ ? nullptr : "update_failed");
        if (this->upload_ok_)
          this->restart_at_ = millis() + 800;
      },
      [this]() { this->handle_upload_(); });
  this->server_.onNotFound([this]() {
    if (this->setup_mode) {  // captive portal
      this->server_.sendHeader("Location", "http://" + WiFi.softAPIP().toString() + "/");
      this->server_.send(302, "text/plain", "");
    } else {
      this->server_.send(404, "text/plain", "not found");
    }
  });
  this->server_.begin();
}

static void put(JsonDocument &d, const char *key, float v) {
  if (!std::isnan(v))
    d[key] = roundf(v * 10) / 10;
  else
    d[key] = nullptr;
}

void WebUi::handle_state_() {
  if (!this->allowed_(false))
    return;
  const Device &v = this->dev_;
  JsonDocument d;
  d["version"] = FW_VERSION;
  d["name"] = v.settings.name;
  d["setup"] = this->setup_mode;
  d["status"] = v.status();
  d["camera"] = v.camera_ok();
  put(d, "usage", v.memory.cal.has_fresh ? v.memory.usage.held : NAN);
  put(d, "reading", v.wear().valid ? v.wear().percent : NAN);
  const float days = v.memory.usage.days_left();
  put(d, "days_left", days >= 0 ? days : NAN);
  d["hours"] = roundf(v.memory.usage.hours);
  d["profile"] = v.profile();
  d["spent"] = v.spent();
  d["replace_at"] = v.settings.replace_at;
  d["measured_s"] = v.photo_id() ? static_cast<int>((millis() - v.last_measure_ms()) / 1000) : -1;
  d["indicator"] = v.memory.cal.indicator;
  d["has_fresh"] = v.memory.cal.has_fresh != 0;
  d["has_used"] = v.memory.cal.has_used != 0;
  put(d, "flow", v.flow().flow());
  put(d, "pressure", v.flow().pressure());
  d["flow_sensor"] = v.flow().ok();
  d["flow_k"] = v.memory.flow_k;
  d["flow_low"] = v.flow_low();
  d["flow_min"] = v.settings.flow_min;
  d["contact"] = v.contact();
  d["trap_full"] = v.trap_full();
  d["light"] = v.light();
  d["camera_on"] = v.settings.camera_on;
  d["co2_on"] = v.settings.co2_outlet;
  d["co2_room_on"] = v.settings.co2_room;
  put(d, "co2_outlet", v.co2().outlet());
  put(d, "co2_room", v.co2().room());
  put(d, "co2_passing", v.co2().passing());
  put(d, "humidity", std::isnan(v.co2().outlet()) ? NAN : v.outlet_sensor().last.humidity);
  d["valve_on"] = v.settings.valve_on;
  d["valve_auto"] = v.settings.valve_auto;
  put(d, "valve", v.valve().opening());
  if (std::isnan(v.valve().ph()))
    d["ph"] = nullptr;
  else
    d["ph"] = roundf(v.valve().ph() * 100) / 100.0;
  d["photo_id"] = v.photo_id();
  d["wifi"] = WiFi.status() == WL_CONNECTED;
  d["ip"] = WiFi.localIP().toString();
  d["rssi"] = WiFi.RSSI();
  d["mqtt"] = !v.settings.mqtt_on ? "off" : this->mqtt_.connected() ? "on" : "error";
  d["mqtt_error"] = this->mqtt_.error();
  d["uptime_s"] = millis() / 1000;
  this->send_json_(200, d);
}

void WebUi::handle_settings_() {
  if (!this->allowed_(true))
    return;
  JsonDocument d;
  if (deserializeJson(d, this->server_.arg("plain")) || !d.is<JsonObject>()) {
    this->send_result_("bad_json");
    return;
  }
  const Settings old = this->dev_.settings;
  const char *err = this->dev_.settings.from_json(d.as<JsonObjectConst>());
  if (err != nullptr) {
    this->send_result_(err);
    return;
  }
  const Settings &n = this->dev_.settings;
  n.save();
  this->send_result_(nullptr);
  if (n.led_inverted != old.led_inverted)
    this->dev_.set_light(this->dev_.light());
  if (n.exposure != old.exposure || n.gain != old.gain)
    this->dev_.apply_camera_settings();
  if (n.mqtt_on != old.mqtt_on || n.mqtt_host != old.mqtt_host || n.mqtt_port != old.mqtt_port ||
      n.mqtt_user != old.mqtt_user || n.mqtt_pass != old.mqtt_pass || n.discovery != old.discovery ||
      n.name != old.name || n.co2_outlet != old.co2_outlet || n.co2_room != old.co2_room || n.valve_on != old.valve_on)
    this->mqtt_.restart();
  if (n.wifi_ssid != old.wifi_ssid || n.wifi_pass != old.wifi_pass)
    this->wifi_changed = true;
  if (n.valve_auto != old.valve_auto || n.valve_manual != old.valve_manual)
    this->dev_.set_valve(n.valve_auto, n.valve_manual);
  // The camera and the CO2 sensors are only set up at start.
  if (n.camera_on != old.camera_on || n.co2_outlet != old.co2_outlet || n.co2_room != old.co2_room)
    this->restart_at_ = millis() + 1500;
}

void WebUi::handle_action_() {
  if (!this->allowed_(true))
    return;
  JsonDocument d;
  if (deserializeJson(d, this->server_.arg("plain"))) {
    this->send_result_("bad_json");
    return;
  }
  const String name = d["action"] | "";
  if (name == "restart") {
    this->send_result_(nullptr);
    this->restart_at_ = millis() + 500;
    return;
  }
  this->send_result_(run_action(this->dev_, name, d["value"] | 0.0f));
}

void WebUi::handle_photo_() {
  if (!this->allowed_(false))
    return;
  const auto &p = this->dev_.photo();
  if (p.empty()) {
    this->server_.send(404, "text/plain", "no photo yet");
    return;
  }
  this->server_.sendHeader("Cache-Control", "no-store");
  this->server_.send_P(200, "image/jpeg", reinterpret_cast<const char *>(p.data()), p.size());
}

void WebUi::handle_scan_() {
  if (!this->allowed_(false))
    return;
  JsonDocument d;
  JsonArray a = d.to<JsonArray>();
  const int n = WiFi.scanNetworks();
  for (int i = 0; i < n; i++) {
    JsonObject o = a.add<JsonObject>();
    o["ssid"] = WiFi.SSID(i);
    o["rssi"] = WiFi.RSSI(i);
    o["open"] = WiFi.encryptionType(i) == WIFI_AUTH_OPEN;
  }
  WiFi.scanDelete();
  this->send_json_(200, d);
}

void WebUi::handle_upload_() {
  HTTPUpload &u = this->server_.upload();
  if (u.status == UPLOAD_FILE_START) {
    const String &pass = this->dev_.settings.web_pass;
    this->upload_ok_ = this->server_.hasHeader(GUARD) &&
                       (pass.isEmpty() || this->server_.authenticate("admin", pass.c_str())) &&
                       Update.begin(UPDATE_SIZE_UNKNOWN);
  } else if (!this->upload_ok_) {
    return;
  } else if (u.status == UPLOAD_FILE_WRITE) {
    this->upload_ok_ = Update.write(u.buf, u.currentSize) == u.currentSize;
    if (!this->upload_ok_)
      Update.abort();
  } else if (u.status == UPLOAD_FILE_END) {
    this->upload_ok_ = Update.end(true);
  } else {
    Update.abort();
    this->upload_ok_ = false;
  }
}

void WebUi::loop() {
  this->server_.handleClient();
  if (this->restart_at_ != 0 && static_cast<int32_t>(millis() - this->restart_at_) >= 0)
    ESP.restart();
}
