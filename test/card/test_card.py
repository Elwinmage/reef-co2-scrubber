#!/usr/bin/env python3
"""Drives the Lovelace card in Chromium on a fake hass object.

pip install playwright pillow && playwright install chromium && python test/card/test_card.py [folder for screenshots]
"""
import base64
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from mock_device import photo  # noqa: E402

SHOTS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
PIC = "data:image/jpeg;base64," + base64.b64encode(photo()).decode()
PAGE = """<!doctype html><meta name=viewport content="width=device-width"><style>
body{margin:12px;background:#e9edef;font:16px system-ui;--primary-color:#0b7285;--divider-color:#d9e0e3;--primary-text-color:#17242b;--secondary-text-color:#5d6f78}
ha-card{display:block;background:#fff;border-radius:12px}</style><div id=c></div>
<script>customElements.define("ha-card", class extends HTMLElement {connectedCallback() {
  this.style.cssText = "display:block;background:#fff;border-radius:12px"}})</script>"""


OPTIONS = {"sensor.scrubber_co2_outlet": 62, "sensor.scrubber_co2_room": 780, "sensor.scrubber_co2_passing": 8,
           "sensor.scrubber_fresh_air_valve": 35, "switch.scrubber_automatic_valve": "on"}
CAMERA_ONLY = ("lime_usage", "lime_reading", "lime_days_left", "lime_status", "lime_profile", "_measure", "learn_spent_lime",
               "soda_lime", "lime_indicator", "picture_rotation", "area_left", "area_top", "area_right", "area_bottom", "camera_exposure")


def no_camera(st):
    return {k: v for k, v in st.items() if not k.endswith(CAMERA_ONLY)}


def states(full=True):
    s = {
        "sensor.scrubber_lime_usage": 42, "sensor.scrubber_lime_reading": 42.3, "sensor.scrubber_lime_days_left": 26,
        "sensor.scrubber_lime_status": "ok", "sensor.scrubber_lime_profile": "0" * 17 + "258" + "9" * 12,
        "sensor.scrubber_air_flow": 640, "sensor.scrubber_differential_pressure": 25, "binary_sensor.scrubber_trap_full": "off",
        "binary_sensor.scrubber_air_flow_low": "off", "binary_sensor.scrubber_lime_spent": "off",
        "button.scrubber_measure": "unknown", "button.scrubber_lime_refilled": "unknown",
        "button.scrubber_learn_spent_lime": "unknown", "button.scrubber_zero_air_flow": "unknown", "camera.scrubber_soda_lime": "idle"}
    if full:
        s |= {"select.scrubber_lime_indicator": "White to violet", "select.scrubber_picture_rotation": "90",
              "number.scrubber_area_left": 30, "number.scrubber_area_top": 13, "number.scrubber_area_right": 70,
              "number.scrubber_area_bottom": 88, "number.scrubber_camera_exposure": 310,
              "number.scrubber_air_flow_factor": 135, "number.scrubber_minimum_air_flow": 200}
    return s


SETUP = """([states, pic, lang, url, config]) => {
  window.calls = []; window.confirm = () => true;
  const make = (st) => ({ locale: {language: lang}, devices: {d1: {name: "Scrubber", configuration_url: url}},
    entities: Object.fromEntries(Object.keys(st).map(k => [k, {entity_id: k, device_id: "d1"}])),
    states: Object.fromEntries(Object.entries(st).map(([k, v]) => [k, {state: String(v), last_updated: "1", attributes:
      k.startsWith("camera") ? {entity_picture: pic} : k.endsWith("indicator") ? {options: ["White to violet", "Pink to white"]} : {}}])),
    callService: async (d, s, data) => { window.calls.push([d + "." + s, data]); } });
  window.make = make; window.st = states;
  const c = document.createElement("co2-scrubber-card"); c.setConfig(config); c.hass = make(states);
  document.getElementById("c").replaceChildren(c); window.card = c; }"""


def main():
    errors = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()

        def page(st, lang="fr", url="", config=None, width=430):
            g = b.new_page(viewport={"width": width, "height": 900}, device_scale_factor=1.5)
            g.on("pageerror", lambda e: errors.append(str(e)))
            g.set_content(PAGE)
            g.add_script_tag(path=str(ROOT / "lovelace/co2-scrubber-card.js"))
            g.evaluate(SETUP, [st, PIC, lang, url, config or {"device": "d1"}])
            g.wait_for_timeout(300)
            return g

        def text(g, i):
            return g.evaluate(f"card.shadowRoot.getElementById('{i}').textContent")

        def shot(g, name):
            if SHOTS:
                g.locator("co2-scrubber-card").screenshot(path=str(SHOTS / name))

        g = page(states())
        assert text(g, "usage") == "42 %" and text(g, "flow") == "640 L/h" and text(g, "trap") == "OK"
        assert text(g, "days") == "26 jours restants" and text(g, "status") == ""
        fills = g.evaluate("[...card.shadowRoot.querySelectorAll('.s')].map(r => r.getAttribute('fill'))")
        assert fills[0] == "rgb(241,239,233)" and fills[31] == "rgb(125,91,166)"
        shot(g, "card.png")
        g.get_by_role("button", name="Mesurer").click()
        g.get_by_role("button", name="Étalonner").click()
        g.wait_for_timeout(200)
        shot(g, "card_calibration.png")
        h = g.locator("[data-h=b]").bounding_box()
        g.mouse.move(h["x"] + 12, h["y"] + 12)
        g.mouse.down()
        g.mouse.move(h["x"] - 28, h["y"] - 28, steps=4)
        g.mouse.up()
        g.get_by_role("button", name="Enregistrer la zone").click()
        g.fill("#known", "700")
        g.locator("#known_set").click()
        g.select_option("#indicator", "Pink to white")
        g.wait_for_timeout(100)
        calls = g.evaluate("calls")
        assert calls[0] == ["button.press", {"entity_id": "button.scrubber_measure"}]
        saved = {c[1]["entity_id"]: c[1].get("value", c[1].get("option")) for c in calls[1:]}
        assert saved["number.scrubber_area_left"] == 30 and 50 < saved["number.scrubber_area_right"] < 68, saved
        assert saved["select.scrubber_picture_rotation"] == "90"
        assert saved["number.scrubber_air_flow_factor"] == 140
        assert saved["select.scrubber_lime_indicator"] == "Pink to white"

        alarm = states() | {"binary_sensor.scrubber_trap_full": "on", "binary_sensor.scrubber_air_flow_low": "on",
                            "sensor.scrubber_air_flow": 0, "binary_sensor.scrubber_lime_spent": "on",
                            "sensor.scrubber_lime_usage": 86, "sensor.scrubber_lime_profile": "0034" + "9" * 28}
        g = page(alarm)
        assert text(g, "trap") == "À vider" and "Trop faible" in text(g, "flow")
        shot(g, "card_alert.png")

        g = page(states(full=False), lang="en", url="http://192.168.0.42/")   # MQTT firmware
        g.get_by_role("button", name="Calibrate").click()
        assert g.evaluate("card.shadowRoot.getElementById('steps').hidden")
        assert g.get_by_role("button", name="Open the page").is_visible()
        g = page(states(full=False), lang="en", url="javascript:alert(1)")
        assert not g.get_by_role("button", name="Calibrate").is_visible()

        g = page(states() | OPTIONS)                                          # camera and CO2 sensors
        assert text(g, "usage") == "42 %" and text(g, "co2") == "62\u00a0ppm · 8\u00a0%" and text(g, "room") == "780\u00a0ppm"
        assert text(g, "valve") == "35\u00a0%"
        shot(g, "card_options.png")
        g = page(no_camera(states()) | OPTIONS | {"switch.scrubber_automatic_valve": "off"})   # CO2 sensors alone
        assert text(g, "usage") == "8 %" and text(g, "used") == "du CO₂ traverse" and text(g, "status") == ""
        assert text(g, "co2") == "62\u00a0ppm" and text(g, "valve") == "35\u00a0% · manuelle"
        assert not g.get_by_role("button", name="Mesurer").is_visible()
        shot(g, "card_co2.png")
        g.get_by_role("button", name="Étalonner").click()
        assert g.locator(".step:visible").count() == 1                        # only the air flow
        g = page(states())
        assert not g.locator("#co2").is_visible() and not g.locator("#valve").is_visible()

        off = {k: "unavailable" for k in states()}
        g = page(off, lang="en")
        assert text(g, "usage") == "–" and text(g, "trap") == "Unknown"
        g = page({"light.other": "on"}, lang="en")
        assert g.evaluate("!card.shadowRoot.getElementById('pick').hidden")
        b.close()
    assert not errors, errors
    print("card: ok")


if __name__ == "__main__":
    main()
