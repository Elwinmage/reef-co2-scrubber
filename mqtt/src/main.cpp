// CO2 scrubber monitor: standalone firmware with MQTT and a local web page.
#include <Arduino.h>
#include <DNSServer.h>
#include <ESPmDNS.h>
#include <WiFi.h>

#include "device.h"
#include "mqtt_link.h"
#include "web_ui.h"

static Device device;
static MqttLink mqtt(device);
static WebUi web(device, mqtt);
static DNSServer dns;
static String device_id, host_name;
static uint32_t wifi_lost = 0;

static void open_portal() {
  if (web.setup_mode)
    return;
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAP(("Scrubber-" + device_id.substring(device_id.length() - 4)).c_str());
  dns.start(53, "*", WiFi.softAPIP());
  web.setup_mode = true;
  log_i("setup access point open, http://%s/", WiFi.softAPIP().toString().c_str());
}

static void close_portal() {
  if (!web.setup_mode)
    return;
  dns.stop();
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_STA);
  web.setup_mode = false;
}

static void connect_wifi() {
  if (device.settings.wifi_ssid.isEmpty()) {
    open_portal();
    return;
  }
  WiFi.disconnect();
  WiFi.begin(device.settings.wifi_ssid.c_str(), device.settings.wifi_pass.c_str());
  wifi_lost = millis();
}

void setup() {
  Serial.begin(115200);
  uint64_t mac = ESP.getEfuseMac();
  char id[24];
  snprintf(id, sizeof(id), "scrubber_%02x%02x%02x", static_cast<uint8_t>(mac >> 24), static_cast<uint8_t>(mac >> 32),
           static_cast<uint8_t>(mac >> 40));
  device_id = id;
  host_name = "scrubber-" + device_id.substring(9);
  device.begin();
  WiFi.persistent(false);
  WiFi.setHostname(host_name.c_str());
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  connect_wifi();
  MDNS.begin(host_name.c_str());
  MDNS.addService("http", "tcp", 80);
  web.begin();
  mqtt.begin(device_id);
}

void loop() {
  const uint32_t now = millis();
  if (web.wifi_changed) {
    web.wifi_changed = false;
    delay(200);  // let the answer reach the browser
    connect_wifi();
  }
  if (WiFi.status() == WL_CONNECTED) {
    // Keep the portal a little so that its page can show the new address.
    if (web.setup_mode && now - wifi_lost > 60000)
      close_portal();
    if (!web.setup_mode)
      wifi_lost = now;
  } else if (now - wifi_lost > 180000) {
    open_portal();
  }
  if (web.setup_mode)
    dns.processNextRequest();
  web.loop();
  device.loop();
  mqtt.loop();
  delay(2);
}
