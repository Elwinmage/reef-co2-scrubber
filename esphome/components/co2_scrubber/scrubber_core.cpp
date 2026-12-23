#include "scrubber_core.h"

#include <algorithm>
#include <cmath>

namespace co2scrub {

static float to_linear(float v) {
  v /= 255.0f;
  return v <= 0.04045f ? v / 12.92f : powf((v + 0.055f) / 1.055f, 2.4f);
}

static float lab_f(float t) { return t > 0.008856f ? cbrtf(t) : 7.787f * t + 16.0f / 116.0f; }

Lab srgb_to_lab(float r, float g, float b) {
  r = to_linear(r);
  g = to_linear(g);
  b = to_linear(b);
  const float x = lab_f((0.4124f * r + 0.3576f * g + 0.1805f * b) / 0.95047f);
  const float y = lab_f(0.2126f * r + 0.7152f * g + 0.0722f * b);
  const float z = lab_f((0.0193f * r + 0.1192f * g + 0.9505f * b) / 1.08883f);
  return {116.0f * y - 16.0f, 500.0f * (x - y), 200.0f * (y - z)};
}

bool Roi::valid() const {
  return this->x0 >= 0 && this->y0 >= 0 && this->x1 <= 1 && this->y1 <= 1 && this->x1 - this->x0 >= 0.03f &&
         this->y1 - this->y0 >= 0.10f;
}

void sample(const Image &img, const Roi &roi, int rotation, Samples &out) {
  out.status = SAMPLE_BAD_AREA;
  out.mean_l = 0;
  out.clipped = 0;
  if (img.data == nullptr || img.width < ROWS || img.height < ROWS || !roi.valid())
    return;
  rotation = ((rotation % 360) + 360) % 360;
  const bool swapped = rotation == 90 || rotation == 270;
  const int rw = swapped ? img.height : img.width;  // size of the rotated picture
  const int rh = swapped ? img.width : img.height;

  uint32_t total = 0, burnt = 0;
  for (int row = 0; row < ROWS; row++) {
    const float fy0 = roi.y0 + (roi.y1 - roi.y0) * row / ROWS;
    const float fy1 = roi.y0 + (roi.y1 - roi.y0) * (row + 1) / ROWS;
    for (int col = 0; col < COLS; col++) {
      const float fx0 = roi.x0 + (roi.x1 - roi.x0) * col / COLS;
      const float fx1 = roi.x0 + (roi.x1 - roi.x0) * (col + 1) / COLS;
      const int ya = std::min<int>(fy0 * rh, rh - 1), yb = std::max<int>(ya + 1, std::min<int>(fy1 * rh, rh));
      const int xa = std::min<int>(fx0 * rw, rw - 1), xb = std::max<int>(xa + 1, std::min<int>(fx1 * rw, rw));
      uint32_t sum[3] = {0, 0, 0}, all[3] = {0, 0, 0}, n = 0, n_all = 0;
      for (int y = ya; y < yb; y++) {
        for (int x = xa; x < xb; x++) {
          int sx = x, sy = y;
          switch (rotation) {
            case 90:
              sx = y;
              sy = img.height - 1 - x;
              break;
            case 180:
              sx = img.width - 1 - x;
              sy = img.height - 1 - y;
              break;
            case 270:
              sx = img.width - 1 - y;
              sy = x;
              break;
            default:
              break;
          }
          const uint8_t *p = img.data + 3 * (static_cast<size_t>(sy) * img.width + sx);
          n_all++;
          for (int c = 0; c < 3; c++)
            all[c] += p[c];
          if (p[0] >= 252 && p[1] >= 252 && p[2] >= 252) {
            burnt++;  // glare on the tube: no colour left to read
            continue;
          }
          n++;
          for (int c = 0; c < 3; c++)
            sum[c] += p[c];
        }
      }
      total += n_all;
      const uint32_t *s = n * 5 >= n_all ? sum : all;
      const float d = n * 5 >= n_all ? n : n_all;
      out.cell[row][col] = srgb_to_lab(s[0] / d, s[1] / d, s[2] / d);
      out.mean_l += out.cell[row][col].l;
    }
  }
  out.mean_l /= ROWS * COLS;
  out.clipped = total ? static_cast<float>(burnt) / total : 0;
  if (out.mean_l < 15.0f) {
    out.status = SAMPLE_TOO_DARK;
  } else if (out.clipped > 0.4f) {
    out.status = SAMPLE_TOO_BRIGHT;
  } else {
    out.status = SAMPLE_OK;
  }
}

static float median(float *v, int n) {
  std::sort(v, v + n);
  return n % 2 ? v[n / 2] : 0.5f * (v[n / 2 - 1] + v[n / 2]);
}

static Lab row_median(const Samples &s, int row) {
  float l[COLS], a[COLS], b[COLS];
  for (int c = 0; c < COLS; c++) {
    l[c] = s.cell[row][c].l;
    a[c] = s.cell[row][c].a;
    b[c] = s.cell[row][c].b;
  }
  return {median(l, COLS), median(a, COLS), median(b, COLS)};
}

// Lightness moves with the lighting, so it weighs less than the hue.
static constexpr float W_L = 0.25f;
static float dot(const Lab &p, const Lab &q) { return W_L * p.l * q.l + p.a * q.a + p.b * q.b; }

void Calibration::set_indicator(Indicator value) {
  this->indicator = value;
  this->has_used = 0;
  // Typical changes, used until the real exhausted product has been shown.
  this->delta = value == INDICATOR_PINK_TO_WHITE ? Lab{8.0f, -22.0f, 3.0f} : Lab{-22.0f, 18.0f, -26.0f};
}

void Calibration::learn_fresh(const Samples &s) {
  for (int r = 0; r < ROWS; r++)
    this->fresh[r] = row_median(s, r);
  this->has_fresh = 1;
}

bool Calibration::learn_used(const Samples &s) {
  if (!this->has_fresh)
    return false;
  Lab d;
  for (int r = 0; r < ROWS; r++) {
    const Lab m = row_median(s, r);
    d.l += (m.l - this->fresh[r].l) / ROWS;
    d.a += (m.a - this->fresh[r].a) / ROWS;
    d.b += (m.b - this->fresh[r].b) / ROWS;
  }
  if (dot(d, d) < 36.0f)
    return false;
  this->delta = d;
  this->has_used = 1;
  return true;
}

void Calibration::forget() {
  this->has_fresh = 0;
  this->set_indicator(static_cast<Indicator>(this->indicator));
}

Wear analyse(const Samples &s, const Calibration &cal) {
  Wear w;
  if (s.status != SAMPLE_OK || !cal.has_fresh)
    return w;
  const float dd = dot(cal.delta, cal.delta);
  if (dd < 1.0f)
    return w;
  float sum = 0;
  for (int r = 0; r < ROWS; r++) {
    float t[COLS];
    for (int c = 0; c < COLS; c++) {
      const Lab &p = s.cell[r][c];
      const Lab d{p.l - cal.fresh[r].l, p.a - cal.fresh[r].a, p.b - cal.fresh[r].b};
      t[c] = dot(d, cal.delta) / dd;
    }
    // Below 20 % of the colour change it is noise, above 80 % the slice is spent.
    const float v = std::min(1.0f, std::max(0.0f, (median(t, COLS) - 0.2f) / 0.6f));
    w.row[r] = static_cast<uint8_t>(lroundf(v * 100.0f));
    sum += v;
  }
  w.percent = 100.0f * sum / ROWS;
  w.valid = true;
  return w;
}

void UsageTracker::update(float percent) {
  if (this->previous >= 0)
    this->held = std::max(this->held, std::min(percent, this->previous));
  this->previous = percent;
}

void UsageTracker::refill() {
  this->held = 0;
  this->previous = -1;
  this->hours = 0;
}

float UsageTracker::days_left() const {
  if (this->held < 10.0f || this->hours < 24.0f)
    return -1;
  return (100.0f - this->held) * this->hours / this->held / 24.0f;
}

void FlowMeter::feed(float raw_pa) {
  if (std::isnan(raw_pa)) {
    if (this->failures_ < 5) {
      this->failures_++;
    } else {
      this->primed_ = false;
    }
    return;
  }
  this->failures_ = 0;
  this->raw_ = this->primed_ ? this->raw_ + this->smooth * (raw_pa - this->raw_) : raw_pa;
  this->primed_ = true;
}

bool FlowMeter::set_zero() {
  if (!this->primed_ || fabsf(this->raw_) > 5.0f)
    return false;  // far too much for a sensor offset: the air is still moving
  this->zero = this->raw_;
  return true;
}

bool FlowMeter::calibrate(float reference_lph) {
  const float p = this->pressure();
  if (std::isnan(p) || p < 1.0f || reference_lph <= 0)
    return false;
  this->k = reference_lph / sqrtf(p);
  return true;
}

float FlowMeter::pressure() const { return this->primed_ ? this->raw_ - this->zero : NAN; }

float FlowMeter::flow() const {
  const float p = this->pressure();
  if (std::isnan(p))
    return NAN;
  return p > 0.3f ? this->k * sqrtf(p) : 0.0f;
}

bool TrapAlert::update(bool contact, bool has_flow, float flow, float flow_min, uint32_t now_ms) {
  if (contact) {
    this->active_ = true;
    this->counting_ = false;
  } else if (this->active_) {
    const bool air = !has_flow || (!std::isnan(flow) && flow >= flow_min);
    if (!air) {
      this->counting_ = false;
    } else if (!this->counting_) {
      this->counting_ = true;
      this->since_ = now_ms;
    } else if (now_ms - this->since_ >= CLEAR_MS) {
      this->active_ = false;
      this->counting_ = false;
    }
  }
  return this->active_;
}

static bool co2_plausible(float ppm) { return ppm >= 0 && ppm <= 40000; }  // false for NAN

void Co2Check::feed_outlet(float ppm, uint32_t now_ms) {
  if (!co2_plausible(ppm))
    return;
  this->outlet_ = ppm;
  this->outlet_at_ = now_ms;
}

void Co2Check::feed_room(float ppm, uint32_t now_ms) {
  if (!co2_plausible(ppm))
    return;
  this->room_ = ppm;
  this->room_at_ = now_ms;
}

void Co2Check::update(bool air_moving, float spent_at, uint32_t now_ms) {
  if (now_ms - this->outlet_at_ > STALE_MS)
    this->outlet_ = NAN;
  if (now_ms - this->room_at_ > STALE_MS)
    this->room_ = NAN;
  if (std::isnan(this->outlet_)) {
    this->passing_ = NAN;
    this->above_ = false;
    return;  // the alert keeps its state
  }
  if (!air_moving) {
    this->above_ = false;
    return;
  }
  // Under 300 ppm the room sensor cannot be right: do not divide by it.
  const float reference = std::isnan(this->room_) ? TYPICAL_ROOM : std::max(300.0f, this->room_);
  this->passing_ = std::min(100.0f, 100.0f * this->outlet_ / reference);
  if (this->passing_ < spent_at) {
    this->above_ = false;
    if (this->passing_ < spent_at * 0.7f)
      this->spent_ = false;
    return;
  }
  if (!this->above_) {
    this->above_ = true;
    this->above_since_ = now_ms;
  }
  if (now_ms - this->above_since_ >= CONFIRM_MS)
    this->spent_ = true;
}

void ValveControl::feed_ph(float ph, uint32_t now_ms) {
  if (!(ph >= 6.0f && ph <= 10.0f))
    return;  // NAN, or a probe out of the water
  this->ph_ = ph;
  this->ph_at_ = now_ms;
}

float ValveControl::update(uint32_t now_ms) {
  if (now_ms - this->ph_at_ > PH_TIMEOUT_MS)
    this->ph_ = NAN;
  float want = 100.0f;
  if (!this->automatic) {
    want = this->manual;
  } else if (!std::isnan(this->ph_)) {
    want = 100.0f * (this->ph_ - this->ph_max) / std::max(0.01f, this->band);
  }
  want = std::min(100.0f, std::max(0.0f, want));
  const bool end = (want == 0.0f || want == 100.0f) && want != this->opening_;
  if (!this->automatic || end || std::fabs(want - this->opening_) >= STEP)
    this->opening_ = want;
  return this->opening_;
}

}  // namespace co2scrub
