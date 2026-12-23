// Sensors, camera and measurements.
#pragma once

#include <Arduino.h>

#include <vector>

#include "scrubber_core.h"
#include "scd41_frame.h"
#include "settings.h"

/// One SCD41, driven without blocking. `channel` is on the TCA9548A, -1 without it.
class Co2Sensor {
 public:
  explicit Co2Sensor(bool self_calibration) : asc_(self_calibration) {}
  /// Returns true when `last` holds a new reading.
  bool loop(int channel);
  ScdReading last;

 protected:
  bool command_(uint16_t c, int value = -1);
  enum : uint8_t { STOP, CONFIGURE, READ } step_{STOP};
  bool asc_;
  uint8_t misses_{0};
  uint32_t next_{0};
};

class Device {
 public:
  Settings settings;
  Memory memory;

  void begin();
  void loop();

  /// Light on, fresh frame, light off. The picture is kept for the web page and MQTT.
  bool take_photo();
  /// Photo + analysis. Updates the usage unless `record` is false.
  bool measure(bool record = true);
  /// The canister has just been filled: learn the fresh colour and start again from 0 %.
  const char *refill();
  /// The whole column is exhausted: learn that colour.
  const char *learn_used();
  void forget_colours();
  void set_indicator(co2scrub::Indicator value);
  const char *auto_exposure();
  void apply_camera_settings();
  const char *zero_flow();
  const char *calibrate_flow(float lph);
  void set_light(bool on);
  void set_valve(bool automatic, float manual);
  void feed_ph(float ph) { this->valve_.feed_ph(ph, millis()); }

  bool light() const { return this->light_; }
  bool contact() const { return this->contact_; }
  bool trap_full() const { return this->trap_.active(); }
  bool flow_low() const { return this->flow_low_; }
  bool camera_ok() const { return this->camera_ok_; }
  const co2scrub::FlowMeter &flow() const { return this->flow_; }
  const co2scrub::Co2Check &co2() const { return this->co2_; }
  const co2scrub::ValveControl &valve() const { return this->valve_; }
  const Co2Sensor &outlet_sensor() const { return this->scd_outlet_; }
  const Co2Sensor &room_sensor() const { return this->scd_room_; }
  const co2scrub::Wear &wear() const { return this->wear_; }
  const char *status() const { return this->status_; }
  const std::vector<uint8_t> &photo() const { return this->photo_; }
  uint32_t photo_id() const { return this->photo_id_; }
  uint32_t last_measure_ms() const { return this->last_measure_; }
  /// 32 digits, top first: tenth of wear of each slice.
  String profile() const;
  bool spent() const {
    return (this->settings.camera_on && this->memory.usage.held >= this->settings.replace_at) ||
           (this->settings.co2_outlet && this->co2_.spent());
  }

 protected:
  bool begin_camera_();
  bool look_(co2scrub::Samples &s, bool new_photo);
  void read_contact_();
  void read_flow_();
  void read_co2_();
  void drive_valve_();

  co2scrub::FlowMeter flow_;
  co2scrub::TrapAlert trap_;
  co2scrub::Co2Check co2_;
  co2scrub::ValveControl valve_;
  Co2Sensor scd_outlet_{false};  // never sees 400 ppm: self-calibration would drift
  Co2Sensor scd_room_{true};
  float servo_at_{-1};
  uint32_t servo_since_{0};
  bool servo_attached_{false}, servo_moving_{false};
  co2scrub::Wear wear_;
  std::vector<uint8_t> photo_;
  const char *status_{"starting"};
  uint32_t photo_id_{0};
  uint32_t last_measure_{0}, last_flow_{0}, last_second_{0}, last_sdp_start_{0}, contact_since_{0}, flow_low_since_{0};
  uint32_t seconds_{0};
  bool measured_{false};
  bool camera_ok_{false}, light_{false}, contact_{false}, contact_raw_{false}, flow_low_{false}, sdp_started_{false};
};
