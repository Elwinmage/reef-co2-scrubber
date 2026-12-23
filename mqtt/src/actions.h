// Commands shared by the web page and MQTT.
#pragma once

#include "device.h"

/// Returns nullptr when done, or an error code.
inline const char *run_action(Device &dev, const String &name, float value) {
  if (name == "measure")
    return dev.measure() ? nullptr : dev.status();
  if (name == "photo")
    return dev.take_photo() ? nullptr : "no_camera";
  if (name == "refill")
    return dev.refill();
  if (name == "learn_used")
    return dev.learn_used();
  if (name == "forget") {
    dev.forget_colours();
    return nullptr;
  }
  if (name == "indicator") {
    if (value != 0 && value != 1)
      return "out_of_range";
    dev.set_indicator(static_cast<co2scrub::Indicator>(static_cast<int>(value)));
    return nullptr;
  }
  if (name == "auto_exposure")
    return dev.auto_exposure();
  if (name == "zero_flow")
    return dev.zero_flow();
  if (name == "calibrate_flow")
    return dev.calibrate_flow(value);
  if (name == "ph") {
    dev.feed_ph(value);
    return nullptr;
  }
  if (name == "valve_auto" || name == "valve_opening") {
    if (!(value >= 0 && value <= 100))
      return "out_of_range";
    if (name == "valve_auto")
      dev.set_valve(value != 0, dev.settings.valve_manual);
    else
      dev.set_valve(dev.settings.valve_auto, value);  // used when the automatic mode is off
    dev.settings.save();
    return nullptr;
  }
  if (name == "light") {
    dev.set_light(value != 0);
    return nullptr;
  }
  return "unknown_action";
}
