// Host tests of the shared logic: make -C test/host
#include <cmath>
#include <cstdio>
#include <functional>
#include <random>
#include <string>
#include <vector>

#include "scrubber_core.h"
#include "scd41_frame.h"
#include "sdp810_frame.h"

using namespace co2scrub;

static int failures = 0, checks = 0;
#define CHECK(cond) \
  do { \
    checks++; \
    if (!(cond)) { \
      failures++; \
      printf("  FAILED line %d: %s\n", __LINE__, #cond); \
    } \
  } while (0)

struct Rgb {
  float r, g, b;
};
static const Rgb WHITE{205, 203, 195}, VIOLET{128, 98, 168}, PINK{215, 160, 170}, SPENT_WHITE{208, 204, 198};

struct Picture {
  int w, h;
  std::vector<uint8_t> px;
  Image image() const { return {px.data(), w, h}; }
};

/// Column seen upright: spent from the bottom up to `front` (0..1), with noise, uneven
/// light, a glare stripe and a dark room around the tube.
static Picture render(int w, int h, double front, Rgb fresh, Rgb spent, double gain = 1.0, unsigned seed = 1) {
  std::mt19937 rng(seed);
  std::normal_distribution<double> grain(0, 14), pixel(0, 4);
  Picture p{w, h, std::vector<uint8_t>(3 * w * h)};
  std::vector<double> g((w / 4 + 1) * (h / 4 + 1));
  for (auto &v : g)
    v = grain(rng);
  for (int y = 0; y < h; y++) {
    for (int x = 0; x < w; x++) {
      const double u = (x + .5) / w, v = (y + .5) / h;
      double c[3] = {20, 20, 22};
      if (u > .25 && u < .75) {
        const bool used = (v - .1) / .8 > 1.0 - front;
        const Rgb &k = used ? spent : fresh;
        const double light = gain * (1.05 - .35 * fabs(v - .4)) * (1 - .5 * pow(fabs(u - .5) * 4, 4) * .3);
        const double n = g[(y / 4) * (w / 4 + 1) + x / 4] + pixel(rng);
        c[0] = k.r * light + n;
        c[1] = k.g * light + n;
        c[2] = k.b * light + n;
        if (u > .42 && u < .45)
          c[0] = c[1] = c[2] = 255;
      }
      for (int i = 0; i < 3; i++)
        p.px[3 * (y * w + x) + i] = static_cast<uint8_t>(std::min(255.0, std::max(0.0, c[i])));
    }
  }
  return p;
}

static Picture turn_left(const Picture &s) {  // undone by rotation = 90 (clockwise)
  Picture d{s.h, s.w, std::vector<uint8_t>(s.px.size())};
  for (int y = 0; y < s.h; y++)
    for (int x = 0; x < s.w; x++)
      for (int c = 0; c < 3; c++)
        d.px[3 * ((s.w - 1 - x) * d.w + y) + c] = s.px[3 * (y * s.w + x) + c];
  return d;
}

static const Roi AREA{.30f, .10f, .70f, .90f};

static Samples look(const Picture &p, int rotation = 0, Roi roi = AREA) {
  Samples s;
  sample(p.image(), roi, rotation, s);
  return s;
}

static void test_lab() {
  const Lab w = srgb_to_lab(255, 255, 255), k = srgb_to_lab(0, 0, 0), r = srgb_to_lab(255, 0, 0);
  CHECK(fabsf(w.l - 100) < .1f && fabsf(w.a) < .5f && fabsf(w.b) < .5f);
  CHECK(fabsf(k.l) < .1f);
  CHECK(fabsf(r.l - 53.2f) < .5f && fabsf(r.a - 80.1f) < 1 && fabsf(r.b - 67.2f) < 1);
}

static void sweep(Rgb fresh, Rgb spent, Indicator ind, bool learn, float tolerance) {
  Calibration cal;
  cal.set_indicator(ind);
  cal.learn_fresh(look(render(400, 300, 0, fresh, spent)));
  if (learn)
    CHECK(cal.learn_used(look(render(400, 300, 1, fresh, spent, 1, 2))));
  float worst = 0;
  for (int f = 0; f <= 100; f += 5) {
    const Wear w = analyse(look(render(400, 300, f / 100., fresh, spent, 1, 10 + f)), cal);
    CHECK(w.valid);
    worst = std::max(worst, fabsf(w.percent - f));
  }
  printf("  worst error %.1f points\n", worst);
  CHECK(worst <= tolerance);
}

static void test_violet_learnt() { sweep(WHITE, VIOLET, INDICATOR_WHITE_TO_VIOLET, true, 3); }
static void test_violet_default() { sweep(WHITE, VIOLET, INDICATOR_WHITE_TO_VIOLET, false, 5); }
static void test_pink_learnt() { sweep(PINK, SPENT_WHITE, INDICATOR_PINK_TO_WHITE, true, 3); }
static void test_pink_default() { sweep(PINK, SPENT_WHITE, INDICATOR_PINK_TO_WHITE, false, 6); }

static void test_light_drift() {
  Calibration cal;
  cal.set_indicator(INDICATOR_WHITE_TO_VIOLET);
  cal.learn_fresh(look(render(400, 300, 0, WHITE, VIOLET)));
  CHECK(cal.learn_used(look(render(400, 300, 1, WHITE, VIOLET))));
  for (double gain : {0.8, 1.15}) {
    const Wear w = analyse(look(render(400, 300, .4, WHITE, VIOLET, gain, 5)), cal);
    printf("  light x%.2f: %.1f %% for 40 %%\n", gain, w.percent);
    CHECK(fabsf(w.percent - 40) < 5);
  }
}

static void test_rotation() {
  Calibration cal;
  cal.set_indicator(INDICATOR_WHITE_TO_VIOLET);
  Picture fresh = render(300, 400, 0, WHITE, VIOLET), part = render(300, 400, .3, WHITE, VIOLET, 1, 3);
  for (int q = 0; q < 4; q++) {
    cal.learn_fresh(look(fresh, q * 90));
    const Wear w = analyse(look(part, q * 90), cal);
    CHECK(fabsf(w.percent - 30) < 4);
    CHECK(w.row[0] < 10 && w.row[ROWS - 1] > 80);
    fresh = turn_left(fresh);
    part = turn_left(part);
  }
}

static void test_bad_pictures() {
  CHECK(look(render(400, 300, 0, WHITE, VIOLET, .05)).status == SAMPLE_TOO_DARK);
  Picture p = render(400, 300, 0, WHITE, VIOLET);
  std::fill(p.px.begin(), p.px.end(), 255);
  CHECK(look(p).status == SAMPLE_TOO_BRIGHT);
  CHECK(look(p, 0, {.5f, .1f, .4f, .9f}).status == SAMPLE_BAD_AREA);
  CHECK(look(p, 0, {.2f, .1f, 1.4f, .9f}).status == SAMPLE_BAD_AREA);
  Samples s;
  sample({}, AREA, 0, s);
  CHECK(s.status == SAMPLE_BAD_AREA);
  Calibration cal;
  cal.set_indicator(INDICATOR_WHITE_TO_VIOLET);
  CHECK(!analyse(look(render(400, 300, 0, WHITE, VIOLET)), cal).valid);  // never calibrated
  CHECK(!cal.learn_used(look(render(400, 300, 1, WHITE, VIOLET))));      // fresh first
  cal.learn_fresh(look(render(400, 300, 0, WHITE, VIOLET)));
  CHECK(!cal.learn_used(look(render(400, 300, 0, WHITE, VIOLET, 1, 9))));  // same colour
  CHECK(!cal.has_used);
}

static void test_tracker() {
  UsageTracker t;
  t.update(5);
  CHECK(t.held == 0);  // one reading is not enough
  t.update(6);
  CHECK(t.held == 5);
  t.update(60);  // a spike
  CHECK(t.held == 6);
  t.update(7);
  CHECK(t.held == 7);
  t.update(2);
  t.update(1);  // the colour fades back
  CHECK(t.held == 7);
  CHECK(t.days_left() < 0);
  t.update(50);
  t.update(50);
  t.add_hours(240);
  CHECK(fabsf(t.days_left() - 10) < .01f);
  t.refill();
  CHECK(t.held == 0 && t.hours == 0 && t.days_left() < 0);
}

static void test_flow() {
  FlowMeter f;
  CHECK(std::isnan(f.flow()) && !f.set_zero());
  for (int i = 0; i < 60; i++)
    f.feed(.8f);
  CHECK(f.set_zero() && fabsf(f.flow()) < .1f);
  for (int i = 0; i < 60; i++)
    f.feed(45.3f);
  CHECK(fabsf(f.pressure() - 44.5f) < .1f && fabsf(f.flow() - 900) < 5);
  CHECK(!f.set_zero());  // refused while the air is moving
  CHECK(f.calibrate(600) && fabsf(f.flow() - 600) < .5f);
  CHECK(!f.calibrate(0));
  for (int i = 0; i < 5; i++)
    f.feed(NAN);
  CHECK(f.ok());
  f.feed(NAN);
  CHECK(!f.ok() && std::isnan(f.flow()));
}

static void test_sdp_frame() {
  const uint8_t beef[2] = {0xBE, 0xEF};
  CHECK(sensirion_crc(beef) == 0x92);  // example of the datasheet
  auto frame = [](int16_t dp, int16_t scale) {
    std::vector<uint8_t> f;
    for (int16_t v : {dp, static_cast<int16_t>(5000), scale}) {
      const uint8_t w[2] = {static_cast<uint8_t>(v >> 8), static_cast<uint8_t>(v)};
      f.insert(f.end(), {w[0], w[1], sensirion_crc(w)});
    }
    return f;
  };
  float pa = 0;
  CHECK(sdp_parse(frame(2670, 60).data(), 9, pa) && fabsf(pa - 44.5f) < .01f);
  CHECK(sdp_parse(frame(-30, 60).data(), 9, pa) && fabsf(pa + .5f) < .01f);
  CHECK(!sdp_parse(frame(1, 0).data(), 9, pa) && !sdp_parse(frame(1, 60).data(), 6, pa));
  auto bad = frame(100, 60);
  bad[1] ^= 1;
  CHECK(!sdp_parse(bad.data(), 9, pa));
}

static void test_trap() {
  TrapAlert a;
  uint32_t t = 0xFFFFFF00u;  // crosses the 32-bit wrap
  CHECK(!a.update(false, true, 500, 200, t));
  CHECK(a.update(true, true, 500, 200, t += 1000));
  CHECK(a.update(false, true, 400, 200, t += 1000));  // float went past the contact
  CHECK(a.update(false, true, 0, 200, t += 400000));  // outlet closed: no air, still on
  CHECK(a.update(false, true, 500, 200, t += 1000));  // emptied, air is back
  CHECK(a.update(false, true, 500, 200, t += 299000));
  CHECK(!a.update(false, true, 500, 200, t += 2000));
  a.update(true, false, NAN, 200, t += 1000);  // no flow sensor: timer alone
  CHECK(a.update(false, false, NAN, 200, t += 1000));
  CHECK(!a.update(false, false, NAN, 200, t += 300000));
}

static void test_co2() {
  constexpr uint32_t MIN = 60000;
  Co2Check c;
  uint32_t t = 0xFFFFF000u;  // crosses the 32-bit wrap
  auto run = [&](int minutes, float outlet, float room, bool moving = true) {
    for (int i = 0; i < minutes; i++) {
      t += MIN;
      c.feed_outlet(outlet, t);
      c.feed_room(room, t);
      c.update(moving, 50, t);
    }
  };
  c.update(true, 50, t);
  CHECK(std::isnan(c.passing()) && !c.spent());
  run(60, 40, 800);
  CHECK(fabsf(c.passing() - 5) < .01f && !c.spent());
  run(20, 500, 800);
  CHECK(!c.spent());  // a short peak
  run(5, 100, 800);
  run(29, 500, 800);
  CHECK(!c.spent());
  run(3, 500, 800);
  CHECK(c.spent());
  run(5, 330, 800);  // 41 %: hysteresis
  CHECK(c.spent());
  run(60, 5000, 800, false);  // skimmer stopped: nothing moves
  CHECK(c.spent() && c.passing() < 50);
  run(1, 20, 800);  // refilled
  CHECK(!c.spent());
  run(1, 225, NAN);
  run(4, 225, NAN);
  CHECK(std::isnan(c.room()) && fabsf(c.passing() - 50) < .01f);  // typical room
  run(1, 100, 20);
  CHECK(fabsf(c.passing() - 100.f / 3) < .1f);  // absurd room value
  t += 10 * MIN;
  c.update(true, 50, t);
  CHECK(std::isnan(c.outlet()) && std::isnan(c.passing()));
}

static void test_valve() {
  ValveControl v;
  uint32_t t = 0xFFFFF000u;
  CHECK(v.update(t) == 100);  // no pH yet
  auto at = [&](float ph) {
    v.feed_ph(ph, t += 30000);
    return v.update(t);
  };
  CHECK(at(8.10f) == 0);
  CHECK(at(8.301f) == 0);  // under one step
  CHECK(fabsf(at(8.35f) - 50) < .1f);
  CHECK(fabsf(at(8.352f) - 50) < .1f);
  CHECK(at(8.45f) == 100 && at(8.2f) == 0);
  CHECK(at(NAN) == 0 && at(3.f) == 0);  // refused readings, the last one is still recent
  t += ValveControl::PH_TIMEOUT_MS + 1;
  CHECK(v.update(t) == 100 && std::isnan(v.ph()));
  v.automatic = false;
  v.manual = 33;
  CHECK(v.update(t) == 33);
  v.manual = 250;
  CHECK(v.update(t) == 100);
  v.automatic = true;
  v.band = 0;
  CHECK(at(8.29f) == 0 && at(8.5f) == 100);
}

static void test_scd_frame() {
  const uint8_t ok[9] = {0x01, 0xF4, 0x33, 0x66, 0x67, 0xA2, 0x5E, 0xB9, 0x3C};  // datasheet: 500 ppm, 25 C, 37 %
  ScdReading r;
  CHECK(scd41_parse(ok, 9, r) && r.co2 == 500 && fabsf(r.temperature - 25) < .1f && fabsf(r.humidity - 37) < .1f);
  CHECK(!scd41_parse(ok, 8, r));
  uint8_t bad[9];
  std::copy(ok, ok + 9, bad);
  bad[4] ^= 1;
  CHECK(!scd41_parse(bad, 9, r));
}

int main() {
  const std::pair<const char *, std::function<void()>> tests[] = {
      {"lab", test_lab},
      {"violet, learnt colours", test_violet_learnt},
      {"violet, default colours", test_violet_default},
      {"pink, learnt colours", test_pink_learnt},
      {"pink, default colours", test_pink_default},
      {"light drift", test_light_drift},
      {"rotation", test_rotation},
      {"bad pictures", test_bad_pictures},
      {"usage tracker", test_tracker},
      {"flow meter", test_flow},
      {"trap alert", test_trap},
      {"SDP810 frame", test_sdp_frame},
      {"SCD41 frame", test_scd_frame},
      {"CO2 after the lime", test_co2},
      {"fresh air valve", test_valve},
  };
  for (auto &t : tests) {
    printf("%s\n", t.first);
    t.second();
  }
  printf("%d checks, %d failed\n", checks, failures);
  return failures != 0;
}
