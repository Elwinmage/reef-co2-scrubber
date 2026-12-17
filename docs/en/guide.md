# Build and user guide

> Version 0.1.0. **Nothing has been printed or tried on real hardware yet.** Parts are checked in CAD, the analysis on synthetic pictures. The trap head (`16c`) is **provisional**: see step 2.

## 1. Principle

The air of the skimmer cup goes back through the soda lime instead of being released in the room:

`cup → water trap → flow block → bottom of the reactor → soda lime → lid → skimmer air intake`

The second inlet of the reactor lets some fresh air in, through a valve: the more it is closed, the higher the pH.

### Safety

- **Never close the fresh air completely**: the loop must renew its oxygen.
- Watch the pH, above all during the first days. Over 8.3 to 8.5, open the fresh air.
- Soda lime is corrosive: gloves, goggles, no dust towards the skimmer, no water on it.
- **The tube must be acrylic (PMMA).** Caustic soda attacks polycarbonate.
- Do not add silica gel: soda lime needs some moisture to work.
- Electronics: 5 V only, supply and connections away from splashes.

## 2. Printed parts

PETG, 0.4 nozzle, 0.2 layers, 5 walls, no support, in the orientation provided.

| Part | Qty | Infill | Note |
|---|---|---|---|
| `00` test ring | 1 | – | **first**: it must slide on the tube with a little play |
| `01` base, `02` collar, `03` lid | 1 each | 40 % | |
| `04` lower grid, `05` upper grid | 1 each | 40 % | |
| `07` 9/12 hose barb or `09` 4 mm air inlet | 1 | 100 % | fresh air inlet (`06`: 12 mm inside hose) |
| `08` plug | optional | 100 % | closes an unused port |
| `10` screwed socket | 4 | 100 % + brim | reactor ×2, trap ×1, flow block ×1 |
| `11` hose socket | 2 | 100 % + brim | skimmer side |
| `12` plug | 6 | 100 % + brim | both ends of each hose |
| `13` cap | 2 | 100 % | closes the reactor when unplugged |
| `14` wall clip 150 mm | 2 | 40 % | |
| `15` wall bracket | 1 | 40 % | carries the weight |
| `16c` trap head | 1 | 40 % | **provisional**, see below |
| `17` trap bowl | 1 | 100 % | clear PETG, to see the level |
| `19` drain screw | 1 | 100 % + brim | |
| `20` 107 mm clip | 1 | 40 % | screwed on `21` |
| `21` + `22` side collar | 1 + 1 | 40 % | |
| `23` flow block | 1 | 100 % | |
| `24` arm | 1 | 40 % | **only one**: 120° wide lens (206 mm) or standard 66° (353 mm) |
| `25` hinge plate, `26` box, `27` cover | 1 each | 40 % | |

**Before printing `16c`**, measure your float switch and enter the values at the top of `cad/src/piege_flotteur_inox.py`:

1. how far the float rises when the contact changes, then up to the upper stop. The O-ring must close **between the two**;
2. float diameter above the ridge, height, stem diameter, distance from the stem tip to the float.

Then run `python cad/src/build.py --check`. If the contact changes right at the stop, a soft silicone lip is needed instead of the O-ring.

`TUBE_LEN` (300 mm) in `reacteur_co2.py` is used by the assembly and the camera height: set the real length before printing the arm `24`.

## 3. Shopping list

| Item | Qty |
|---|---|
| Acrylic tube 150/145 mm, 9/12 hose | – |
| EPDM O-rings: 155 × 4 / 105 × 3 / 27 × 3 / 8 × 1.5 | 1 each |
| EPDM O-rings 22 × 2.5 | 6 |
| EPDM O-rings 10 × 2.5 | 18 |
| M5 × 25 hex head + washers + wing nuts, A4 stainless (lid) | 8 |
| M5 × 25 + nuts (collar), M5 × 20 + nuts (clip `20` on `21`) | 2 + 2 |
| M4 × 25 + nuts (arm), M4 × 35 + nut (hinge) | 2 + 1 |
| M3 × 12 (box cover), M3 × 12 + nuts (hinge plate) | 4 + 4 |
| Wall screws 4.5 to 5 mm, head 10 mm at most, and plugs | 8 |
| Stainless float switch M10 × 1.5, 75 mm, ridged 28 × 28 float (316 if possible) | 1 |
| Freenove ESP32-S3 WROOM CAM (120° lens advised) | 1 |
| SDP810-500Pa sensor, 4 mm PTFE tube, 4/6 silicone hose | 1 |
| White 5 V LED strip, MOSFET or relay | 1 |
| Clear 25 × 25 mm sheet (camera window) | 1 |
| Coarse filter foam, two-part epoxy, silicone grease, PTFE tape, air valve | – |

## 4. Assembly

1. **Reactor.** Glue the base and the collar on the tube with epoxy, no acetone nor cyanoacrylate. Put the M5 screws in the collar before gluing. Lower grid, then a foam disc.
2. **Connectors.** Two greased 10 × 2.5 O-rings per plug, per cap and on the drain screw; one 22 × 2.5 under each screwed part. To lock: push, turn 50° clockwise, release. Test each one under water by blowing.
3. **Wall.** From the top of the bracket: bracket screws at +23 and −118 mm, **lower clip at 130 mm**, upper clip at "tube length − 5 mm".
4. **Water trap.** Screw the switch in the head with PTFE tape. 27 × 3 O-ring on the float ridge, 8 × 1.5 on the stem under the stop (cut and glued back if the float cannot be removed). Foam disc 100 × 10 mm with a 40 mm hole, 4 mm off centre.
5. **Collar.** `21` and `22` sit on the base of the reactor. Clip `20` is screwed on `21`; the rim of the bowl rests on it.
6. **Test.** Fill the bowl with water: the contact must change, then the outlet must close. Do not rely on it before you have tried.

## 5. Wiring

| Item | Board pins |
|---|---|
| Float switch | GPIO14 and GND |
| SDP810 (3.3 V) | SDA GPIO41, SCL GPIO42, 3V3, GND |
| MOSFET gate or relay input | GPIO21 |
| LED strip | 5 V through the MOSFET or the relay, never directly on a pin |

Flow block: the **lower** tap (head side) goes to the **+** port of the sensor, the upper one (throat) to **−**. Hoses go up to the sensor so that water cannot run into it.

## 6. Firmware: two versions

| | MQTT | ESPHome |
|---|---|---|
| Settings and calibration | web page of the device | Lovelace card |
| Works without Home Assistant | yes | local measures and alerts, no interface |
| Camera exposure | automatic adjustment | by hand |
| Lovelace card | yes, calibration opens the page | yes, complete |

### MQTT

```
pip install platformio
pio run -d mqtt -t upload
```

At first start, join the `Scrubber-xxxx` Wi-Fi network: the page opens (otherwise `http://192.168.4.1`). Choose your network, then the broker address. The entities show up in Home Assistant by themselves. The page is then at `http://scrubber-xxxxxx.local`.

Set a password on the page if your network is shared. Passwords are stored in clear in the ESP32 memory, as on most of these devices.

![Web page](../img/web_en.png)

### ESPHome

Copy `esphome/scrubber.yaml` next to your other devices. It fetches the component from the GitHub repository, which must be online. From a local clone: `esphome run esphome/scrubber-local.yaml`.

### Lovelace card

Copy `lovelace/co2-scrubber-card.js` to `/config/www/`, add the resource `/local/co2-scrubber-card.js` (JavaScript module), then add the "CO2 scrubber" card and pick the device.

![Card](../img/card_en.png)

### Alerts in Home Assistant

The blueprint `homeassistant/blueprints/scrubber_alerts.yaml` sends a notification in three cases: water trap to be emptied, air flow too low, soda lime to be replaced. Import it with the button below (or copy it to `/config/blueprints/automation/elwinmage/`), create the automation, then pick the entities and the notification action with the variables `title` and `message`.

[![Import the blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

Actual delays: the flow alert waits for 60 seconds, the trap alert clears after 5 minutes of normal flow.

## 7. Calibration

1. **Frame** the soda lime: inside the tube edges, bottom of the tube at the bottom.
2. **Exposure**, with fresh soda lime and the usual lighting.
3. **Fresh soda lime**: choose the colour change of your product, then confirm. **Again at each refill.**
4. **Exhausted soda lime**: once, when the whole column has turned. Before that the percentage is approximate.
5. **Air flow**: skimmer stopped for 20 s, set the zero. With a flow meter, enter its reading.
6. **Float**: lift it by hand. If the state is reversed, change "Invert the contact" (MQTT) or `contact_inverted` (ESPHome).

### What the percentage means

It is the share of the visible height that has changed colour. The camera only sees the surface: a preferred path of the air in the middle does not show. **The pH has the last word.**

The indicator can fade back after use. The device therefore keeps the highest value, seen twice in a row, until the next refill.

## 8. Maintenance and troubleshooting

| Sign | What to do |
|---|---|
| "Trap to be emptied" | Stop the skimmer (suction may hold the float), open the drain 3 turns, empty, close. The alert clears after 5 minutes of normal flow |
| Air flow too low | Bent hose, clogged foam, closed trap, skimmer to clean |
| Photo too dark or burnt out | Light, then exposure, then step 3 |
| Flow sensor not found | SDA/SCL wiring; expected address 0x25 |
| Camera not answering | Camera ribbon, 5 V supply of at least 1 A |
