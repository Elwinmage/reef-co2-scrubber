"""CO2 scrubber monitor: soda lime seen by a camera, a CO2 sensor or both, air flow, water trap, fresh air valve."""
import esphome.codegen as cg
from esphome.components import binary_sensor, esp32_camera, sensor, text_sensor
from esphome.components.esp32 import add_idf_component
import esphome.config_validation as cv
from esphome.const import (
    CONF_FLOW,
    CONF_ID,
    CONF_PRESSURE,
    CONF_STATUS,
    DEVICE_CLASS_PROBLEM,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
)

CODEOWNERS = ["@Elwinmage"]
DEPENDENCIES = ["esp32"]
AUTO_LOAD = ["sensor", "binary_sensor", "text_sensor"]

co2_scrubber_ns = cg.esphome_ns.namespace("co2_scrubber")
CO2Scrubber = co2_scrubber_ns.class_("CO2Scrubber", cg.Component)

CONF_CAMERA_ID = "camera_id"
CONF_PROFILE = "profile"
CONF_MEASURE_INTERVAL = "measure_interval"
CONF_USAGE = "usage"
CONF_READING = "reading"
CONF_DAYS_LEFT = "days_left"
CONF_RUNNING_TIME = "running_time"
CONF_TRAP_FULL = "trap_full"
CONF_FLOW_LOW = "flow_low"
CONF_SPENT = "spent"
CONF_CO2_PASSING = "co2_passing"
CONF_VALVE_OPENING = "valve_opening"


def _sensor(unit, icon, decimals, diagnostic=False):
    extra = {"entity_category": ENTITY_CATEGORY_DIAGNOSTIC} if diagnostic else {}
    return sensor.sensor_schema(
        unit_of_measurement=unit,
        icon=icon,
        accuracy_decimals=decimals,
        state_class=STATE_CLASS_MEASUREMENT,
        **extra,
    )


SENSORS = {
    CONF_USAGE: _sensor("%", "mdi:gauge", 0),
    CONF_READING: _sensor("%", "mdi:eyedropper", 1, True),
    CONF_DAYS_LEFT: _sensor("d", "mdi:calendar-clock", 0),
    CONF_RUNNING_TIME: _sensor("h", "mdi:timer-sand", 0, True),
    CONF_FLOW: _sensor("L/h", "mdi:weather-windy", 0),
    CONF_PRESSURE: _sensor("Pa", "mdi:gauge-low", 1, True),
    CONF_CO2_PASSING: _sensor("%", "mdi:molecule-co2", 0),
    CONF_VALVE_OPENING: _sensor("%", "mdi:valve", 0),
}
BINARY_SENSORS = (CONF_TRAP_FULL, CONF_FLOW_LOW, CONF_SPENT)
TEXT_SENSORS = {
    CONF_STATUS: "mdi:information-outline",
    CONF_PROFILE: "mdi:view-sequential",
}

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(CO2Scrubber),
        cv.Optional(CONF_CAMERA_ID): cv.use_id(esp32_camera.ESP32Camera),
        cv.Optional(CONF_MEASURE_INTERVAL, default="60min"): cv.All(
            cv.positive_time_period_milliseconds,
            cv.Range(min=cv.TimePeriod(minutes=5), max=cv.TimePeriod(hours=24)),
        ),
        **{cv.Optional(k): v for k, v in SENSORS.items()},
        **{
            cv.Optional(k): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_PROBLEM
            )
            for k in BINARY_SENSORS
        },
        **{
            cv.Optional(k): text_sensor.text_sensor_schema(
                icon=icon, entity_category=ENTITY_CATEGORY_DIAGNOSTIC
            )
            for k, icon in TEXT_SENSORS.items()
        },
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    if CONF_CAMERA_ID in config:
        cg.add_define("USE_CO2_SCRUBBER_CAMERA")
        cg.add(var.set_camera(await cg.get_variable(config[CONF_CAMERA_ID])))
        # JPEG decoder, already pulled by esp32_camera
        add_idf_component(name="espressif/esp_jpeg", ref="1.3.1")
    cg.add(var.set_measure_interval(config[CONF_MEASURE_INTERVAL]))
    for key in SENSORS:
        if conf := config.get(key):
            cg.add(getattr(var, f"set_{key}_sensor")(await sensor.new_sensor(conf)))
    for key in BINARY_SENSORS:
        if conf := config.get(key):
            cg.add(
                getattr(var, f"set_{key}_binary_sensor")(
                    await binary_sensor.new_binary_sensor(conf)
                )
            )
    for key in TEXT_SENSORS:
        if conf := config.get(key):
            cg.add(
                getattr(var, f"set_{key}_text_sensor")(
                    await text_sensor.new_text_sensor(conf)
                )
            )
