#pragma once

#include <memory>
#include <string>

#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/core/component.h"
#include "esphome/core/defines.h"
#include "esphome/core/preferences.h"
#include "scrubber_core.h"

#ifdef USE_CO2_SCRUBBER_CAMERA
#include "esphome/components/camera/camera.h"
#include "esphome/components/esp32_camera/esp32_camera.h"
#endif

namespace esphome::co2_scrubber {

/// Stored in flash. A new layout needs a new STORE_VERSION.
struct Stored {
  co2scrub::Calibration cal;
  co2scrub::UsageTracker usage;
  float flow_zero;
  bool trap_alert;
};

class CO2Scrubber : public Component
#ifdef USE_CO2_SCRUBBER_CAMERA
    ,
                    public camera::CameraListener
#endif
{
  SUB_SENSOR(usage)
  SUB_SENSOR(reading)
  SUB_SENSOR(days_left)
  SUB_SENSOR(running_time)
  SUB_SENSOR(flow)
  SUB_SENSOR(pressure)
  SUB_SENSOR(co2_passing)
  SUB_SENSOR(valve_opening)
  SUB_BINARY_SENSOR(trap_full)
  SUB_BINARY_SENSOR(flow_low)
  SUB_BINARY_SENSOR(spent)
  SUB_TEXT_SENSOR(status)
  SUB_TEXT_SENSOR(profile)

 public:
  void setup() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::DATA; }
#ifdef USE_CO2_SCRUBBER_CAMERA
  void loop() override;
  void on_camera_image(const std::shared_ptr<camera::CameraImage> &image) override;
  void set_camera(esp32_camera::ESP32Camera *camera) { this->camera_ = camera; }
#endif
  void set_measure_interval(uint32_t ms) { this->interval_ = ms; }

  // Commands, for buttons and automations.
  void measure() { this->ask_(JOB_MEASURE); }
  /// The canister has just been filled: back to 0 %, and learn the fresh colour with a camera.
  void refill();
  /// The whole column is exhausted: learn that colour.
  void learn_used() { this->ask_(JOB_USED); }
  void forget_colours();
  void zero_flow();

  // Readings coming from other components.
  void feed_pressure(float pascal);
  void set_contact(bool closed) { this->contact_ = closed; }
  void feed_co2_outlet(float ppm);
  void feed_co2_room(float ppm);
  void feed_ph(float ph);

  // Settings, from number and select entities. The area is in % of the upright picture.
  void set_left(float v) { this->roi_.x0 = v / 100.0f; }
  void set_top(float v) { this->roi_.y0 = v / 100.0f; }
  void set_right(float v) { this->roi_.x1 = v / 100.0f; }
  void set_bottom(float v) { this->roi_.y1 = v / 100.0f; }
  void set_rotation(int degrees) { this->rotation_ = degrees; }
  void set_indicator(int value);
  void set_flow_factor(float k) { this->flow_.k = k; }
  void set_flow_min(float lph) { this->flow_min_ = lph; }
  void set_replace_at(float percent) { this->replace_at_ = percent; }
  void set_co2_spent_at(float percent) { this->co2_spent_at_ = percent; }
  void set_ph_max(float ph) { this->valve_.ph_max = ph; }
  void set_ph_band(float band) { this->valve_.band = band; }
  void set_valve_automatic(bool on) { this->valve_.automatic = on; }
  void set_valve_manual(float percent) { this->valve_.manual = percent; }

 protected:
  enum Job : uint8_t { JOB_NONE, JOB_MEASURE, JOB_FRESH, JOB_USED };
  void ask_(Job job);
#ifdef USE_CO2_SCRUBBER_CAMERA
  void process_(camera::CameraImage &image);
  esp32_camera::ESP32Camera *camera_{nullptr};
  std::shared_ptr<camera::CameraImage> image_;
#endif
  void finish_(const char *status);
  void save_();
  void publish_usage_();
  void every_second_();
  bool spent_now_() const;

  ESPPreferenceObject pref_;
  co2scrub::Calibration cal_;
  co2scrub::UsageTracker usage_;
  co2scrub::Wear wear_;
  co2scrub::FlowMeter flow_;
  co2scrub::TrapAlert trap_;
  co2scrub::Co2Check co2_;
  co2scrub::ValveControl valve_;
  co2scrub::Roi roi_;
  float flow_min_{200};
  float replace_at_{80};
  float co2_spent_at_{50};
  float sent_passing_{-1}, sent_opening_{-1};
  int rotation_{0};
  uint32_t interval_{3600000};
  uint32_t asked_at_{0};
  uint32_t last_pressure_{0};
  uint32_t flow_ok_since_{0};
  uint32_t running_s_{0};
  Job job_{JOB_NONE};
  bool contact_{false};
  bool flow_low_{false};
  bool had_flow_{false};
  bool spent_sent_{false};
};

}  // namespace esphome::co2_scrubber
