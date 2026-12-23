#include "co2_scrubber.h"

#ifdef USE_CO2_SCRUBBER_CAMERA
#include <jpeg_decoder.h>
#endif

#include <algorithm>
#include <cmath>

#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

namespace esphome::co2_scrubber {

using namespace co2scrub;

static const char *const TAG = "co2_scrubber";
static constexpr uint32_t STORE_VERSION = 1;
#ifdef USE_CO2_SCRUBBER_CAMERA
static constexpr uint32_t PHOTO_TIMEOUT_MS = 10000;
#endif

void CO2Scrubber::setup() {
  // The select may have been restored before this: keep its choice.
  this->cal_.set_indicator(static_cast<Indicator>(this->cal_.indicator));
  this->pref_ = global_preferences->make_preference<Stored>(fnv1_hash("co2_scrubber") + STORE_VERSION, true);
  Stored s;
  if (this->pref_.load(&s)) {
    this->cal_ = s.cal;
    this->usage_ = s.usage;
    this->flow_.zero = s.flow_zero;
    this->trap_.restore(s.trap_alert);
  }
  this->publish_usage_();
  if (this->trap_full_binary_sensor_ != nullptr)
    this->trap_full_binary_sensor_->publish_initial_state(this->trap_.active());
  if (this->flow_low_binary_sensor_ != nullptr)
    this->flow_low_binary_sensor_->publish_initial_state(false);
  this->set_interval("second", 1000, [this]() { this->every_second_(); });
#ifdef USE_CO2_SCRUBBER_CAMERA
  this->camera_->add_listener(this);
  this->set_timeout("first", 20000, [this]() { this->measure(); });
  this->set_interval("measure", this->interval_, [this]() { this->measure(); });
#endif
}

void CO2Scrubber::dump_config() {
#ifndef USE_CO2_SCRUBBER_CAMERA
  ESP_LOGCONFIG(TAG, "CO2 scrubber, without camera");
#else
  ESP_LOGCONFIG(TAG,
                "CO2 scrubber:\n"
                "  Measure interval: %u min\n"
                "  Fresh colour learnt: %s\n"
                "  Spent colour learnt: %s",
                static_cast<unsigned>(this->interval_ / 60000), YESNO(this->cal_.has_fresh),
                YESNO(this->cal_.has_used));
#endif
}

void CO2Scrubber::refill() {
#ifdef USE_CO2_SCRUBBER_CAMERA
  this->ask_(JOB_FRESH);
#else
  this->usage_.refill();
  this->running_s_ = 0;
  this->save_();
  this->publish_usage_();
#endif
}

#ifndef USE_CO2_SCRUBBER_CAMERA
void CO2Scrubber::ask_(Job job) { ESP_LOGW(TAG, "No camera in this configuration"); }
#else
void CO2Scrubber::ask_(Job job) {
  // Learning wins over a routine measure that would be running.
  if (this->job_ != JOB_NONE && job == JOB_MEASURE)
    return;
  this->job_ = job;
  this->asked_at_ = millis();
  this->image_.reset();
  this->camera_->request_image(camera::IDLE);
}

void CO2Scrubber::on_camera_image(const std::shared_ptr<camera::CameraImage> &image) {
  if (this->job_ != JOB_NONE && this->image_ == nullptr && image->was_requested_by(camera::IDLE))
    this->image_ = image;
}

void CO2Scrubber::loop() {
  if (this->job_ == JOB_NONE)
    return;
  if (this->image_ != nullptr) {
    auto image = std::move(this->image_);
    this->image_.reset();
    this->process_(*image);
    this->job_ = JOB_NONE;
  } else if (millis() - this->asked_at_ > PHOTO_TIMEOUT_MS) {
    this->job_ = JOB_NONE;
    this->finish_("no_camera");
  }
}

void CO2Scrubber::process_(camera::CameraImage &image) {
  this->wear_.valid = false;
  esp_jpeg_image_cfg_t cfg = {};
  cfg.indata = image.get_data_buffer();
  cfg.indata_size = image.get_data_length();
  cfg.out_format = JPEG_IMAGE_FORMAT_RGB888;
  cfg.out_scale = JPEG_IMAGE_SCALE_1_2;
  esp_jpeg_image_output_t out = {};
  if (esp_jpeg_get_image_info(&cfg, &out) != ESP_OK) {
    this->finish_("bad_photo");
    return;
  }
  RAMAllocator<uint8_t> allocator;
  const size_t size = out.output_len;
  uint8_t *rgb = allocator.allocate(size);
  if (rgb == nullptr) {
    this->finish_("no_memory");
    return;
  }
  cfg.outbuf = rgb;
  cfg.outbuf_size = size;
  Samples s;
  const bool decoded = esp_jpeg_decode(&cfg, &out) == ESP_OK;
  if (decoded)
    sample({rgb, out.width, out.height}, this->roi_, this->rotation_, s);
  allocator.deallocate(rgb, size);
  if (!decoded) {
    this->finish_("bad_photo");
    return;
  }
  ESP_LOGD(TAG, "Photo %ux%u, lightness %.0f, burnt %.0f %%", out.width, out.height, s.mean_l, s.clipped * 100);
  if (s.status != SAMPLE_OK) {
    static const char *const NAMES[] = {"ok", "bad_area", "too_dark", "too_bright"};
    this->finish_(NAMES[s.status]);
    return;
  }
  if (this->job_ == JOB_FRESH) {
    this->cal_.learn_fresh(s);
    this->usage_.refill();
    this->running_s_ = 0;
    this->save_();
  } else if (!this->cal_.has_fresh) {
    this->finish_("not_calibrated");
    return;
  } else if (this->job_ == JOB_USED) {
    if (!this->cal_.learn_used(s)) {
      this->finish_("same_colour");
      return;
    }
    this->save_();
  }
  this->wear_ = analyse(s, this->cal_);
  if (this->job_ == JOB_MEASURE && this->wear_.valid) {
    const float before = this->usage_.held;
    this->usage_.update(this->wear_.percent);
    if (this->usage_.held != before)
      this->save_();
  }
  this->finish_("ok");
}
#endif  // USE_CO2_SCRUBBER_CAMERA

bool CO2Scrubber::spent_now_() const {
  return (this->cal_.has_fresh && this->usage_.held >= this->replace_at_) || this->co2_.spent();
}

void CO2Scrubber::feed_co2_outlet(float ppm) { this->co2_.feed_outlet(ppm, millis()); }
void CO2Scrubber::feed_co2_room(float ppm) { this->co2_.feed_room(ppm, millis()); }
void CO2Scrubber::feed_ph(float ph) { this->valve_.feed_ph(ph, millis()); }

void CO2Scrubber::finish_(const char *status) {
  ESP_LOGI(TAG, "Measure: %s, reading %.1f %%, kept %.1f %%", status, this->wear_.valid ? this->wear_.percent : NAN,
           this->usage_.held);
  if (this->status_text_sensor_ != nullptr)
    this->status_text_sensor_->publish_state(status);
  this->publish_usage_();
}

void CO2Scrubber::publish_usage_() {
  const bool known = this->cal_.has_fresh;
  if (this->usage_sensor_ != nullptr)
    this->usage_sensor_->publish_state(known ? this->usage_.held : NAN);
  if (this->reading_sensor_ != nullptr)
    this->reading_sensor_->publish_state(this->wear_.valid ? this->wear_.percent : NAN);
  if (this->days_left_sensor_ != nullptr) {
    const float days = this->usage_.days_left();
    this->days_left_sensor_->publish_state(days >= 0 ? days : NAN);
  }
  if (this->running_time_sensor_ != nullptr)
    this->running_time_sensor_->publish_state(this->usage_.hours);
  if (this->spent_binary_sensor_ != nullptr)
    this->spent_binary_sensor_->publish_state(this->spent_now_());
  this->spent_sent_ = this->spent_now_();
  if (this->profile_text_sensor_ != nullptr && this->wear_.valid) {
    char digits[ROWS + 1] = {};
    for (int r = 0; r < ROWS; r++)
      digits[r] = '0' + std::min(9, this->wear_.row[r] / 10);
    this->profile_text_sensor_->publish_state(digits);
  }
}

void CO2Scrubber::forget_colours() {
  this->cal_.forget();
  this->usage_.refill();
  this->wear_ = {};
  this->save_();
  this->finish_("not_calibrated");
}

void CO2Scrubber::set_indicator(int value) {
  const auto wanted = value == 1 ? INDICATOR_PINK_TO_WHITE : INDICATOR_WHITE_TO_VIOLET;
  if (this->cal_.indicator == wanted)
    return;
  this->cal_.indicator = wanted;
  this->forget_colours();
}

void CO2Scrubber::feed_pressure(float pascal) {
  this->last_pressure_ = millis();
  this->flow_.feed(pascal);
  if (this->flow_sensor_ != nullptr)
    this->flow_sensor_->publish_state(this->flow_.flow());
  if (this->pressure_sensor_ != nullptr)
    this->pressure_sensor_->publish_state(this->flow_.pressure());
}

void CO2Scrubber::zero_flow() {
  if (!this->flow_.set_zero()) {
    ESP_LOGW(TAG, "Zero refused: no sensor, or the air is still moving");
    return;
  }
  this->save_();
}

void CO2Scrubber::every_second_() {
  const uint32_t now = millis();
  if (now - this->last_pressure_ > 10000)
    this->flow_.feed(NAN);  // the sensor went silent
  const bool sensor = this->flow_.ok();
  if (this->had_flow_ && !sensor) {
    if (this->flow_sensor_ != nullptr)
      this->flow_sensor_->publish_state(NAN);
    if (this->pressure_sensor_ != nullptr)
      this->pressure_sensor_->publish_state(NAN);
  }
  this->had_flow_ = sensor;
  const bool low = sensor && this->flow_.flow() < this->flow_min_;
  if (!low)
    this->flow_ok_since_ = now;
  const bool flow_low = low && now - this->flow_ok_since_ >= 60000;
  if (flow_low != this->flow_low_) {
    this->flow_low_ = flow_low;
    if (this->flow_low_binary_sensor_ != nullptr)
      this->flow_low_binary_sensor_->publish_state(flow_low);
  }
  const bool before = this->trap_.active();
  const bool full = this->trap_.update(this->contact_, sensor, this->flow_.flow(), this->flow_min_, now);
  if (full != before) {
    if (this->trap_full_binary_sensor_ != nullptr)
      this->trap_full_binary_sensor_->publish_state(full);
    this->save_();
  }
  this->co2_.update(!low, this->co2_spent_at_, now);
  const float passing = roundf(this->co2_.passing());
  if (passing != this->sent_passing_ && !(std::isnan(passing) && std::isnan(this->sent_passing_))) {
    this->sent_passing_ = passing;
    if (this->co2_passing_sensor_ != nullptr)
      this->co2_passing_sensor_->publish_state(passing);
  }
  if (this->spent_now_() != this->spent_sent_)
    this->publish_usage_();
  const float opening = this->valve_.update(now);
  if (opening != this->sent_opening_) {
    this->sent_opening_ = opening;
    if (this->valve_opening_sensor_ != nullptr)
      this->valve_opening_sensor_->publish_state(opening);
  }
  // The product only wears while air goes through it.
  if (!low && ++this->running_s_ >= 3600) {
    this->running_s_ = 0;
    this->usage_.add_hours(1);
    this->save_();
  }
}

void CO2Scrubber::save_() {
  Stored s;
  s.cal = this->cal_;
  s.usage = this->usage_;
  s.flow_zero = this->flow_.zero;
  s.trap_alert = this->trap_.active();
  this->pref_.save(&s);
}

}  // namespace esphome::co2_scrubber
