#!/usr/bin/env python3
"""Fake device to work on the web page without hardware: python tools/mock_device.py [port]

Serves mqtt/web/index.html with a synthetic photo. Values are invented. Needs Pillow.
"""
import io
import json
import pathlib
import random
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONT = 0.42


def photo(front=FRONT, size=(800, 600)):
    """Tube seen by a camera lying on its side, spent from the bottom."""
    rnd = random.Random(4)
    w, h = size[1], size[0]
    im = Image.new("RGB", (w, h), (38, 44, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((120, 0, 480, h), fill=(70, 78, 82))
    for _ in range(16000):
        x, y = rnd.uniform(135, 465), rnd.uniform(90, 720)
        edge = 720 - front * 630 + rnd.gauss(0, 12)
        base = (132, 100, 172) if y > edge else (206, 203, 194)
        k = (1 - .9 * abs((x - 300) / 330) ** 2) * rnd.uniform(.82, 1.08)
        r = rnd.uniform(3, 6)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, int(c * k)) for c in base))
    d.rectangle((105, 725, 495, h), fill=(38, 92, 160))
    d.rectangle((110, 60, 490, 92), fill=(60, 62, 66))
    d.line((205, 0, 205, 725), fill=(250, 250, 250), width=7)
    im = im.filter(ImageFilter.GaussianBlur(1.2)).rotate(90, expand=True)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return b.getvalue()


class Fake:
    def __init__(self):
        self.photo = photo()
        self.settings = dict(
            name="Scrubber", wifi_ssid="Home", wifi_pass_set=True, web_pass_set=False, mqtt_on=True,
            mqtt_host="192.168.0.10", mqtt_port=1883, mqtt_user="scrubber", mqtt_pass_set=True,
            discovery="homeassistant", interval_min=60, replace_at=80, roi=[.30, .13, .70, .88], rotation=90,
            exposure=310, gain=0, contact_inverted=False, led_inverted=False, flow_min=200,
            camera_on=True, co2_outlet=True, co2_room=True, co2_spent_at=50, valve_on=True, valve_inverted=False,
            valve_auto=True, valve_manual=100, ph_max=8.3, ph_band=.1)
        self.state = dict(
            version="0.1.0", setup=False, status="ok", camera=True, usage=42, reading=42.3, days_left=26,
            hours=452, profile="0" * 17 + "258" + "9" * 12, spent=False, replace_at=80, measured_s=540,
            indicator=0, has_fresh=True, has_used=False, flow=640, pressure=22.5, flow_sensor=True,
            flow_k=135.0, flow_low=False, flow_min=200, contact=False, trap_full=False, light=False, photo_id=1,
            wifi=True, ip="192.168.0.42", rssi=-58, mqtt="on", mqtt_error="", uptime_s=1000,
            co2_outlet=62, co2_room=780, co2_passing=7.9, humidity=71, valve=35, ph=8.33)

    def set(self, o):
        for k in ("wifi_pass", "mqtt_pass", "web_pass"):
            if k in o:
                self.settings[k + "_set"] = bool(o.pop(k))
        if o.get("mqtt_on") and not o.get("mqtt_host", self.settings["mqtt_host"]):
            return "mqtt_host"
        new = self.settings | o
        if not new["camera_on"] and not new["co2_outlet"]:
            return "no_lime_sensor"
        self.settings.update(o)

    def act(self, name, value):
        s = self.state
        time.sleep(.2)
        if name in ("measure", "photo"):
            s.update(photo_id=s["photo_id"] + 1, measured_s=0)
        elif name == "refill":
            s.update(has_fresh=True, usage=0, reading=0, hours=0, days_left=None, profile="0" * 32, spent=False, status="ok")
        elif name == "learn_used":
            if s["usage"] < 50:
                return "same_colour"
            s["has_used"] = True
        elif name in ("forget", "indicator"):
            s.update(has_fresh=False, has_used=False, usage=None, profile="", status="not_calibrated")
            if name == "indicator":
                s["indicator"] = int(value)
        elif name == "zero_flow":
            return "air_moving"
        elif name == "calibrate_flow":
            s.update(flow=value, flow_k=round(value / s["pressure"] ** .5, 1))
        elif name == "light":
            s["light"] = bool(value)


FAKE = Fake()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, body, kind="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            self.reply(200, (ROOT / "mqtt/web/index.html").read_bytes(), "text/html; charset=utf-8")
        elif p == "/api/state":
            self.reply(200, {
                **FAKE.state, "name": FAKE.settings["name"], "camera_on": FAKE.settings["camera_on"], "co2_on": FAKE.settings["co2_outlet"],
                "co2_room_on": FAKE.settings["co2_room"], "valve_on": FAKE.settings["valve_on"], "valve_auto": FAKE.settings["valve_auto"]})
        elif p == "/api/settings":
            self.reply(200, FAKE.settings)
        elif p == "/api/photo":
            self.reply(200, FAKE.photo, "image/jpeg")
        elif p == "/api/scan":
            self.reply(200, [{"ssid": "Home", "rssi": -50, "open": False}, {"ssid": "Garage", "rssi": -70, "open": False}])
        else:
            self.reply(404, {})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if "X-Scrubber" not in self.headers:
            return self.reply(403, {"error": "missing header"})
        if self.path == "/api/update":
            return self.reply(200, {"ok": True})
        o = json.loads(body)
        err = FAKE.set(o) if self.path == "/api/settings" else FAKE.act(o["action"], o.get("value", 0))
        self.reply(400 if err else 200, {"ok": not err, **({"error": err} if err else {})})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
    print(f"http://127.0.0.1:{port}/")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
