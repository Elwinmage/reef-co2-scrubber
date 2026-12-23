#include "device.h"

#include <Wire.h>
#include <algorithm>
#include <esp_camera.h>
#include <esp_heap_caps.h>
#include <jpeg_decoder.h>

#include "board.h"
#include "sdp810_frame.h"

using namespace co2scrub;

static constexpr uint8_t SDP_ADDRESS = 0x25;
static constexpr uint32_t LIGHT_SETTLE_MS = 400;
static constexpr uint8_t SCD_ADDRESS = 0x62;
static constexpr uint8_t MUX_ADDRESS = 0x70;  // TCA9548A
static constexpr int SERVO_CHANNEL = 4;       // away from the camera clock (channel 0, timer 0)
static constexpr float SERVO_OPEN_US = 600, SERVO_CLOSED_US = 2300;

bool Co2Sensor::command_(uint16_t c, int value) {
  uint8_t buf[5] = {static_cast<uint8_t>(c >> 8), static_cast<uint8_t>(c), static_cast<uint8_t>(value >> 8),
                    static_cast<uint8_t>(value)};
  buf[4] = sensirion_crc(buf + 2);
  Wire.beginTransmission(SCD_ADDRESS);
  Wire.write(buf, value < 0 ? 2 : 5);
  return Wire.endTransmission() == 0;
}

bool Co2Sensor::loop(int channel) {
  const uint32_t now = millis();
  if (this->next_ != 0 && static_cast<int32_t>(now - this->next_) < 0)
    return false;
  if (channel >= 0) {
    Wire.beginTransmission(MUX_ADDRESS);
    Wire.write(1 << channel);
    if (Wire.endTransmission() != 0) {
      this->next_ = (now + 10000) | 1;
      return false;
    }
  }
  switch (this->step_) {
    case STOP:                // it may still be measuring from before a restart
      this->command_(0x3F86);
      this->step_ = CONFIGURE;
      this->next_ = (now + 600) | 1;
      return false;
    case CONFIGURE: {
      const bool ok = this->command_(0x2416, this->asc_ ? 1 : 0);
      delay(2);
      const bool started = ok && this->command_(0x21B1);  // periodic measurement, every 5 s
      this->misses_ = 0;
      this->step_ = started ? READ : STOP;
      this->next_ = (now + (started ? 6000 : 30000)) | 1;
      return false;
    }
    default:
      break;
  }
  this->next_ = (now + 5500) | 1;
  uint8_t buf[9];
  size_t n = 0;
  if (this->command_(0xEC05)) {
    delay(2);
    n = Wire.requestFrom(SCD_ADDRESS, sizeof(buf));
    for (size_t i = 0; i < n && i < sizeof(buf); i++)
      buf[i] = Wire.read();
  }
  if (scd41_parse(buf, n, this->last) && this->last.co2 > 0) {
    this->misses_ = 0;
    return true;
  }
  if (++this->misses_ >= 6)
    this->step_ = STOP;
  return false;
}

void Device::begin() {
  pinMode(PIN_FLOAT, INPUT_PULLUP);
  this->settings.load();
  pinMode(PIN_LED, OUTPUT);
  this->set_light(false);
  this->memory.load();
  this->flow_.k = this->memory.flow_k;
  this->flow_.zero = this->memory.flow_zero;
  this->trap_.restore(this->memory.trap_alert);
  Wire.begin(PIN_SDA, PIN_SCL, 50000);
  Wire.setTimeOut(50);
  this->valve_.automatic = this->settings.valve_auto;
  this->valve_.manual = this->settings.valve_manual;
  if (!this->settings.camera_on) {
    this->status_ = "camera_off";
    return;
  }
  this->camera_ok_ = this->begin_camera_();
  this->status_ = this->camera_ok_ ? "starting" : "no_camera";
}

bool Device::begin_camera_() {
  camera_config_t c = {};
  c.pin_pwdn = -1;
  c.pin_reset = -1;
  c.pin_xclk = CAM_XCLK;
  c.pin_sccb_sda = CAM_SIOD;
  c.pin_sccb_scl = CAM_SIOC;
  c.pin_d0 = CAM_D0;
  c.pin_d1 = CAM_D1;
  c.pin_d2 = CAM_D2;
  c.pin_d3 = CAM_D3;
  c.pin_d4 = CAM_D4;
  c.pin_d5 = CAM_D5;
  c.pin_d6 = CAM_D6;
  c.pin_d7 = CAM_D7;
  c.pin_vsync = CAM_VSYNC;
  c.pin_href = CAM_HREF;
  c.pin_pclk = CAM_PCLK;
  c.sccb_i2c_port = 1;  // the SDP810 uses port 0
  c.xclk_freq_hz = 20000000;
  c.ledc_timer = LEDC_TIMER_0;
  c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAMESIZE_SVGA;
  c.jpeg_quality = 12;
  c.fb_count = 1;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  const esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    log_e("camera: error 0x%x", err);
    return false;
  }
  this->apply_camera_settings();
  return true;
}

void Device::apply_camera_settings() {
  sensor_t *s = esp_camera_sensor_get();
  if (s == nullptr)
    return;
  // Everything is fixed: an automatic white balance would hide the very change we look for.
  s->set_whitebal(s, 1);
  s->set_awb_gain(s, 1);
  s->set_wb_mode(s, 3);
  s->set_exposure_ctrl(s, 0);
  s->set_aec2(s, 0);
  s->set_aec_value(s, this->settings.exposure);
  s->set_gain_ctrl(s, 0);
  s->set_agc_gain(s, this->settings.gain);
}

void Device::set_light(bool on) {
  this->light_ = on;
  digitalWrite(PIN_LED, on != this->settings.led_inverted ? HIGH : LOW);
}

bool Device::take_photo() {
  if (!this->camera_ok_)
    return false;
  const bool before = this->light_;
  this->set_light(true);
  delay(LIGHT_SETTLE_MS);
  // Frames already in the pipe were exposed before the light was on.
  for (int i = 0; i < 3; i++) {
    camera_fb_t *old = esp_camera_fb_get();
    if (old != nullptr)
      esp_camera_fb_return(old);
  }
  camera_fb_t *fb = esp_camera_fb_get();
  this->set_light(before);
  if (fb == nullptr)
    return false;
  this->photo_.assign(fb->buf, fb->buf + fb->len);
  esp_camera_fb_return(fb);
  this->photo_id_++;
  return true;
}

bool Device::look_(Samples &s, bool new_photo) {
  if (new_photo && !this->take_photo()) {
    this->status_ = "no_camera";
    return false;
  }
  esp_jpeg_image_cfg_t cfg = {};
  cfg.indata = this->photo_.data();
  cfg.indata_size = this->photo_.size();
  cfg.out_format = JPEG_IMAGE_FORMAT_RGB888;
  cfg.out_scale = JPEG_IMAGE_SCALE_1_2;
  esp_jpeg_image_output_t img = {};
  if (this->photo_.empty() || esp_jpeg_get_image_info(&cfg, &img) != ESP_OK) {
    this->status_ = "bad_photo";
    return false;
  }
  uint8_t *rgb = static_cast<uint8_t *>(heap_caps_malloc(img.output_len, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
  if (rgb == nullptr) {
    this->status_ = "no_memory";
    return false;
  }
  cfg.outbuf = rgb;
  cfg.outbuf_size = img.output_len;
  const bool decoded = esp_jpeg_decode(&cfg, &img) == ESP_OK;
  if (decoded)
    sample({rgb, img.width, img.height}, this->settings.roi, this->settings.rotation, s);
  heap_caps_free(rgb);
  if (!decoded) {
    this->status_ = "bad_photo";
    return false;
  }
  static const char *const NAMES[] = {"ok", "bad_area", "too_dark", "too_bright"};
  this->status_ = NAMES[s.status];
  return s.status == SAMPLE_OK;
}

bool Device::measure(bool record) {
  this->last_measure_ = millis();
  this->measured_ = true;
  this->wear_.valid = false;
  Samples s;
  if (!this->look_(s, true))
    return false;
  if (!this->memory.cal.has_fresh) {
    this->status_ = "not_calibrated";
    return false;
  }
  this->wear_ = analyse(s, this->memory.cal);
  if (record && this->wear_.valid) {
    const float before = this->memory.usage.held;
    this->memory.usage.update(this->wear_.percent);
    if (this->memory.usage.held != before)
      this->memory.save();
  }
  return this->wear_.valid;
}

const char *Device::refill() {
  if (!this->settings.camera_on) {
    this->memory.usage.refill();
    this->memory.save();
    return nullptr;
  }
  Samples s;
  if (!this->look_(s, true))
    return this->status_;
  this->memory.cal.learn_fresh(s);
  this->memory.usage.refill();
  this->memory.save();
  this->wear_ = analyse(s, this->memory.cal);
  this->last_measure_ = millis();
  return nullptr;
}

const char *Device::learn_used() {
  if (!this->memory.cal.has_fresh)
    return "not_calibrated";
  Samples s;
  if (!this->look_(s, true))
    return this->status_;
  if (!this->memory.cal.learn_used(s))
    return "same_colour";
  this->memory.save();
  this->wear_ = analyse(s, this->memory.cal);
  return nullptr;
}

void Device::forget_colours() {
  this->memory.cal.forget();
  this->memory.usage.refill();
  this->memory.save();
  this->wear_ = {};
  this->status_ = "not_calibrated";
}

void Device::set_indicator(Indicator value) {
  if (this->memory.cal.indicator == value)
    return;
  this->memory.cal.indicator = value;
  this->forget_colours();
}

const char *Device::auto_exposure() {
  if (!this->camera_ok_)
    return "no_camera";
  const uint16_t before = this->settings.exposure;
  int lo = 1, hi = 1200;
  // Brightest setting that keeps the product below burn-out (mean lightness around 72).
  for (int i = 0; i < 8; i++) {
    this->settings.exposure = (lo + hi) / 2;
    this->apply_camera_settings();
    Samples s;
    this->look_(s, true);
    if (s.status == SAMPLE_BAD_AREA || this->photo_.empty()) {
      this->settings.exposure = before;
      this->apply_camera_settings();
      return this->status_;
    }
    if (s.mean_l > 72.0f || s.clipped > 0.05f) {
      hi = this->settings.exposure;
    } else {
      lo = this->settings.exposure;
    }
  }
  this->settings.exposure = lo;
  this->apply_camera_settings();
  Samples s;
  if (!this->look_(s, true)) {
    this->settings.exposure = before;
    this->apply_camera_settings();
    return this->status_;
  }
  this->settings.save();
  return nullptr;
}

const char *Device::zero_flow() {
  if (!this->flow_.ok())
    return "no_flow_sensor";
  if (!this->flow_.set_zero())
    return "air_moving";
  this->memory.flow_zero = this->flow_.zero;
  this->memory.save();
  return nullptr;
}

const char *Device::calibrate_flow(float lph) {
  if (!this->flow_.ok())
    return "no_flow_sensor";
  if (!(lph >= 10 && lph <= 5000))
    return "out_of_range";
  if (!this->flow_.calibrate(lph))
    return "no_air";
  this->memory.flow_k = this->flow_.k;
  this->memory.save();
  return nullptr;
}

String Device::profile() const {
  if (!this->wear_.valid)
    return "";
  String s;
  for (uint8_t v : this->wear_.row)
    s += static_cast<char>('0' + std::min<int>(9, v / 10));
  return s;
}

void Device::read_contact_() {
  const bool now = (digitalRead(PIN_FLOAT) == LOW) != this->settings.contact_inverted;
  if (now != this->contact_raw_) {
    this->contact_raw_ = now;
    this->contact_since_ = millis();
  } else if (now != this->contact_ && millis() - this->contact_since_ >= 1000) {
    this->contact_ = now;
  }
}

void Device::read_flow_() {
  auto command = [](uint16_t c) {
    Wire.beginTransmission(SDP_ADDRESS);
    Wire.write(c >> 8);
    Wire.write(c & 0xFF);
    return Wire.endTransmission() == 0;
  };
  if (!this->sdp_started_) {
    this->flow_.feed(NAN);
    if (this->last_sdp_start_ != 0 && millis() - this->last_sdp_start_ < 30000)
      return;
    this->last_sdp_start_ = millis() | 1;
    command(0x3FF9);  // stop, in case it was already running
    delay(1);
    this->sdp_started_ = command(0x3615);  // continuous pressure, averaged until read
    return;
  }
  uint8_t buf[9];
  float pa;
  const size_t n = Wire.requestFrom(SDP_ADDRESS, sizeof(buf));
  for (size_t i = 0; i < n && i < sizeof(buf); i++)
    buf[i] = Wire.read();
  if (sdp_parse(buf, n, pa)) {
    this->flow_.feed(pa);
  } else {
    this->flow_.feed(NAN);
    if (!this->flow_.ok())
      this->sdp_started_ = false;
  }
}

void Device::read_co2_() {
  const Settings &s = this->settings;
  const bool mux = s.co2_outlet && s.co2_room;  // both have the same address
  if (s.co2_outlet && this->scd_outlet_.loop(mux ? 0 : -1))
    this->co2_.feed_outlet(this->scd_outlet_.last.co2, millis());
  if (s.co2_room && this->scd_room_.loop(mux ? 1 : -1))
    this->co2_.feed_room(this->scd_room_.last.co2, millis());
}

void Device::set_valve(bool automatic, float manual) {
  this->valve_.automatic = automatic;
  this->valve_.manual = manual;
  this->settings.valve_auto = automatic;
  this->settings.valve_manual = manual;
}

/// Slow moves, then no signal: the servo neither hums nor wears, the cam holds by itself.
void Device::drive_valve_() {
  const uint32_t now = millis();
  if (now - this->servo_since_ < 20)
    return;
  this->servo_since_ = now;
  if (!this->settings.valve_on) {
    if (this->servo_attached_) {
      ledcDetach(PIN_SERVO);
      this->servo_attached_ = false;
    }
    this->servo_at_ = -1;
    return;
  }
  if (!this->servo_attached_) {
    if (!ledcAttachChannel(PIN_SERVO, 50, 14, SERVO_CHANNEL))
      return;
    this->servo_attached_ = true;
  }
  const float x = this->settings.valve_inverted ? 100 - this->valve_.opening() : this->valve_.opening();
  const float target = SERVO_CLOSED_US + (SERVO_OPEN_US - SERVO_CLOSED_US) * x / 100;
  static uint32_t still = 0;
  if (this->servo_at_ < 0) {
    this->servo_at_ = target;
    still = now;
    this->servo_moving_ = true;
  } else if (this->servo_at_ != target) {
    const float step = 12;  // 20 ms steps: the whole travel takes about 3 s
    this->servo_at_ += std::max(-step, std::min(step, target - this->servo_at_));
    still = now;
    this->servo_moving_ = true;
  } else if (!this->servo_moving_) {
    return;
  } else if (now - still > 1500) {
    this->servo_moving_ = false;
    ledcWrite(PIN_SERVO, 0);
    return;
  }
  ledcWrite(PIN_SERVO, static_cast<uint32_t>(this->servo_at_ * 16384 / 20000));
}

void Device::loop() {
  const uint32_t now = millis();
  this->read_contact_();
  this->read_co2_();
  this->drive_valve_();
  if (now - this->last_flow_ >= 2000) {
    this->last_flow_ = now;
    this->read_flow_();
  }
  if (now - this->last_second_ >= 1000) {
    this->last_second_ += 1000;
    const float q = this->flow_.flow();
    const bool low = this->flow_.ok() && q < this->settings.flow_min;
    if (!low)
      this->flow_low_since_ = now;
    this->flow_low_ = low && now - this->flow_low_since_ >= 60000;
    const bool trap = this->trap_.update(this->contact_, this->flow_.ok(), q, this->settings.flow_min, now);
    if (trap != this->memory.trap_alert) {
      this->memory.trap_alert = trap;
      this->memory.save();
    }
    this->co2_.update(!low, this->settings.co2_spent_at, now);
    this->valve_.ph_max = this->settings.ph_max;
    this->valve_.band = this->settings.ph_band;
    this->valve_.update(now);
    // The product only wears while air goes through it.
    if (!low && ++this->seconds_ >= 3600) {
      this->seconds_ = 0;
      this->memory.usage.add_hours(1);
      this->memory.save();
    }
  }
  const uint32_t period = this->measured_ ? this->settings.interval_min * 60000UL : 15000UL;
  if (this->camera_ok_ && now - this->last_measure_ >= period)
    this->measure();
}
