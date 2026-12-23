#include "settings.h"

#include <Preferences.h>

static const char *const NS = "scrubber";
static constexpr uint8_t MEMORY_VERSION = 1;

void Settings::load() {
  Preferences p;
  if (!p.begin(NS, true))
    return;
  const String s = p.getString("settings", "");
  this->wifi_pass = p.getString("wifi_pass", "");
  this->mqtt_pass = p.getString("mqtt_pass", "");
  this->web_pass = p.getString("web_pass", "");
  p.end();
  JsonDocument d;
  if (s.length() && !deserializeJson(d, s))
    this->from_json(d.as<JsonObjectConst>());
}

void Settings::save() const {
  JsonDocument d;
  this->to_json(d.to<JsonObject>());
  String s;
  serializeJson(d, s);
  Preferences p;
  p.begin(NS, false);
  p.putString("settings", s);
  p.putString("wifi_pass", this->wifi_pass);
  p.putString("mqtt_pass", this->mqtt_pass);
  p.putString("web_pass", this->web_pass);
  p.end();
}

void Settings::to_json(JsonObject o) const {
  o["name"] = this->name;
  o["wifi_ssid"] = this->wifi_ssid;
  o["wifi_pass_set"] = this->wifi_pass.length() > 0;
  o["web_pass_set"] = this->web_pass.length() > 0;
  o["mqtt_on"] = this->mqtt_on;
  o["mqtt_host"] = this->mqtt_host;
  o["mqtt_port"] = this->mqtt_port;
  o["mqtt_user"] = this->mqtt_user;
  o["mqtt_pass_set"] = this->mqtt_pass.length() > 0;
  o["discovery"] = this->discovery;
  o["interval_min"] = this->interval_min;
  o["replace_at"] = this->replace_at;
  JsonArray r = o["roi"].to<JsonArray>();
  r.add(this->roi.x0);
  r.add(this->roi.y0);
  r.add(this->roi.x1);
  r.add(this->roi.y1);
  o["rotation"] = this->rotation;
  o["exposure"] = this->exposure;
  o["gain"] = this->gain;
  o["contact_inverted"] = this->contact_inverted;
  o["led_inverted"] = this->led_inverted;
  o["flow_min"] = this->flow_min;
  o["camera_on"] = this->camera_on;
  o["co2_outlet"] = this->co2_outlet;
  o["co2_room"] = this->co2_room;
  o["co2_spent_at"] = this->co2_spent_at;
  o["valve_on"] = this->valve_on;
  o["valve_inverted"] = this->valve_inverted;
  o["valve_auto"] = this->valve_auto;
  o["valve_manual"] = this->valve_manual;
  o["ph_max"] = roundf(this->ph_max * 100) / 100.0;
  o["ph_band"] = roundf(this->ph_band * 100) / 100.0;
}

const char *Settings::from_json(JsonObjectConst o) {
  // Everything is checked on a copy: a refused update changes nothing.
  Settings n = *this;
  auto text = [&o](const char *key, String &dst, size_t max_len) {
    if (!o[key].is<const char *>())
      return true;
    const String v = o[key].as<String>();
    if (v.length() > max_len)
      return false;
    dst = v;
    return true;
  };
  if (!text("name", n.name, 32) || !text("wifi_ssid", n.wifi_ssid, 32) || !text("wifi_pass", n.wifi_pass, 63) ||
      !text("web_pass", n.web_pass, 63) || !text("mqtt_host", n.mqtt_host, 128) ||
      !text("mqtt_user", n.mqtt_user, 64) || !text("mqtt_pass", n.mqtt_pass, 128) ||
      !text("discovery", n.discovery, 64))
    return "too_long";
  if (n.name.isEmpty() || n.discovery.isEmpty())
    return "empty";
  auto number = [&o](const char *key, auto &dst, float lo, float hi) {
    if (o[key].isNull())
      return true;
    if (!o[key].is<float>())
      return false;
    const float v = o[key].as<float>();
    if (!(v >= lo && v <= hi))
      return false;
    dst = v;
    return true;
  };
  if (!number("mqtt_port", n.mqtt_port, 1, 65535) || !number("interval_min", n.interval_min, 5, 1440) ||
      !number("replace_at", n.replace_at, 10, 100) || !number("exposure", n.exposure, 1, 1200) ||
      !number("gain", n.gain, 0, 30) || !number("flow_min", n.flow_min, 0, 5000) ||
      !number("co2_spent_at", n.co2_spent_at, 10, 100) || !number("valve_manual", n.valve_manual, 0, 100) ||
      !number("ph_max", n.ph_max, 7.79f, 8.61f) || !number("ph_band", n.ph_band, 0.019f, 0.51f))
    return "out_of_range";
  if (!o["rotation"].isNull()) {
    const int v = o["rotation"] | -1;
    if (v != 0 && v != 90 && v != 180 && v != 270)
      return "out_of_range";
    n.rotation = v;
  }
  if (o["roi"].is<JsonArrayConst>()) {
    JsonArrayConst a = o["roi"];
    if (a.size() != 4)
      return "bad_area";
    n.roi = {a[0] | -1.f, a[1] | -1.f, a[2] | -1.f, a[3] | -1.f};
    if (!n.roi.valid())
      return "bad_area";
  }
  if (o["mqtt_on"].is<bool>())
    n.mqtt_on = o["mqtt_on"];
  auto flag = [&o](const char *key, bool &dst) {
    if (o[key].is<bool>())
      dst = o[key];
  };
  flag("contact_inverted", n.contact_inverted);
  flag("led_inverted", n.led_inverted);
  flag("camera_on", n.camera_on);
  flag("co2_outlet", n.co2_outlet);
  flag("co2_room", n.co2_room);
  flag("valve_on", n.valve_on);
  flag("valve_inverted", n.valve_inverted);
  flag("valve_auto", n.valve_auto);
  if (!n.camera_on && !n.co2_outlet)
    return "no_lime_sensor";
  if (n.mqtt_on && n.mqtt_host.isEmpty())
    return "mqtt_host";
  *this = n;
  return nullptr;
}

void Memory::load() {
  this->cal.set_indicator(co2scrub::INDICATOR_WHITE_TO_VIOLET);
  Preferences p;
  if (!p.begin(NS, true))
    return;
  if (p.getUChar("mem_version", 0) == MEMORY_VERSION) {
    co2scrub::Calibration c;
    co2scrub::UsageTracker u;
    if (p.getBytesLength("cal") == sizeof(c) && p.getBytes("cal", &c, sizeof(c)) == sizeof(c))
      this->cal = c;
    if (p.getBytesLength("usage") == sizeof(u) && p.getBytes("usage", &u, sizeof(u)) == sizeof(u))
      this->usage = u;
    this->flow_k = p.getFloat("flow_k", this->flow_k);
    this->flow_zero = p.getFloat("flow_zero", 0);
    this->trap_alert = p.getBool("trap", false);
  }
  p.end();
}

void Memory::save() const {
  Preferences p;
  p.begin(NS, false);
  p.putUChar("mem_version", MEMORY_VERSION);
  p.putBytes("cal", &this->cal, sizeof(this->cal));
  p.putBytes("usage", &this->usage, sizeof(this->usage));
  p.putFloat("flow_k", this->flow_k);
  p.putFloat("flow_zero", this->flow_zero);
  p.putBool("trap", this->trap_alert);
  p.end();
}
