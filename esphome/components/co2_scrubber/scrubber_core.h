// Portable logic shared by the MQTT firmware and the ESPHome component.
// No Arduino, ESP-IDF or ESPHome dependency: it is also built and tested on a computer.
#pragma once

#include <cstddef>
#include <cstdint>

namespace co2scrub {

constexpr int ROWS = 32;  // horizontal slices of the soda lime column, row 0 at the top
constexpr int COLS = 9;   // samples across the column

struct Lab {
  float l{0}, a{0}, b{0};
};

Lab srgb_to_lab(float r, float g, float b);

/// Area of the picture showing the soda lime, as fractions (0..1) of the *rotated* picture.
struct Roi {
  float x0{0.35f}, y0{0.10f}, x1{0.65f}, y1{0.90f};
  bool valid() const;
};

/// RGB888 picture, R first.
struct Image {
  const uint8_t *data{nullptr};
  int width{0};
  int height{0};
};

enum Indicator : uint8_t {
  INDICATOR_WHITE_TO_VIOLET = 0,
  INDICATOR_PINK_TO_WHITE = 1,
};

enum SampleStatus : uint8_t {
  SAMPLE_OK = 0,
  SAMPLE_BAD_AREA,
  SAMPLE_TOO_DARK,
  SAMPLE_TOO_BRIGHT,
};

struct Samples {
  Lab cell[ROWS][COLS];
  SampleStatus status{SAMPLE_BAD_AREA};
  float mean_l{0};
  float clipped{0};  // share of the pixels that are burnt out
};

/// `rotation`: clockwise turn (0, 90, 180, 270) that puts the top of the column at the top.
void sample(const Image &img, const Roi &roi, int rotation, Samples &out);

/// Colours learnt on the real product. Plain data: stored as is in flash.
struct Calibration {
  uint8_t indicator{INDICATOR_WHITE_TO_VIOLET};
  uint8_t has_fresh{0};
  uint8_t has_used{0};
  uint8_t reserved{0};
  Lab fresh[ROWS];  // one reference per row: the light is never even over the height
  Lab delta;        // colour change between fresh and exhausted

  void set_indicator(Indicator value);
  void learn_fresh(const Samples &s);
  /// The whole column is exhausted. Returns false when the colour is too close to fresh.
  bool learn_used(const Samples &s);
  void forget();
};

struct Wear {
  bool valid{false};
  float percent{0};       // share of the column that has turned
  uint8_t row[ROWS]{};    // 0..100 for each slice, top first
};

Wear analyse(const Samples &s, const Calibration &cal);

/// The indicator can fade back once the product is spent, so the highest value is kept
/// until the next refill. Plain data: stored as is in flash.
struct UsageTracker {
  float held{0};
  float previous{-1};
  float hours{0};  // running time since the refill

  /// A rise must be seen twice in a row before it is kept.
  void update(float percent);
  void add_hours(float h) { this->hours += h; }
  void refill();
  /// Days left at the mean pace since the refill; negative while it cannot be told.
  float days_left() const;
};

/// Air flow through the venturi: Q = k * sqrt(dP).
struct FlowMeter {
  float k{135.0f};  // L/h per sqrt(Pa), theoretical for the 10 / 6 mm venturi
  float zero{0};
  float smooth{0.3f};

  /// Feed one raw reading in Pa. NAN marks a failed reading.
  void feed(float raw_pa);
  bool set_zero();  // the current raw value becomes the zero; the pump must be off
  /// Scale k so that the present reading equals a reference flow.
  bool calibrate(float reference_lph);
  float pressure() const;
  float flow() const;
  bool ok() const { return this->primed_; }

 protected:
  float raw_{0};
  bool primed_{false};
  uint8_t failures_{0};
};

/// Latched "empty the trap" alert: the float may rise past the contact before it closes
/// the outlet, so the alert outlives the contact until the air has been back for a while.
class TrapAlert {
 public:
  static constexpr uint32_t CLEAR_MS = 300000;
  bool update(bool contact, bool has_flow, float flow, float flow_min, uint32_t now_ms);
  bool active() const { return this->active_; }
  void restore(bool active) { this->active_ = active; }

 protected:
  bool active_{false};
  bool counting_{false};
  uint32_t since_{0};
};

}  // namespace co2scrub
