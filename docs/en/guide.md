# Build and user guide

> Version 0.1.0. **Nothing has been printed or tried on real hardware yet.** Parts are checked in CAD, the analysis on synthetic pictures. The trap head (`16c`) is **provisional**: see step 2.

## 1. Principle

The air of the skimmer cup goes back through the soda lime instead of being released in the room:

`cup → water trap → flow block → bottom of the reactor → soda lime → outlet block → skimmer air intake`

The fresh air comes in through the **outlet block** (`29`), so **after** the soda lime: the more its valve is closed, the higher the pH. Through the soda lime it would wear it without much effect on the pH. The second lower inlet of the reactor is plugged (`08`).

### Choose your options

| Option | Purpose | Parts | Electronics |
|---|---|---|---|
| **Camera** | share of the column that has changed colour: early warning | `24` to `27` | lens of the board, LED strip |
| **SCD41 after the soda lime** | CO₂ that gets through: measures what matters, but only rises at the end | `30` | 1 SCD41 |
| SCD41 in the room | reference of the previous one, otherwise 450 ppm | `33`, `34` | 1 SCD41, 1 TCA9548A |
| Valve driven by the pH | meters the fresh air | `31`, `32` | SG90 servo |

**At least the camera or the SCD41 after the soda lime** is needed; together they complete each other. Without the driven valve, use a needle valve. Without a sensor in the block, print cover `30b`.

### Safety

- **Never block the fresh air completely**: the loop must renew its oxygen. With the pinch valve, the 1.5 mm hole of block `29` always lets a little air in: keep it clear.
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
| `07` 9/12 hose barb | 1 | 100 % | fresh air, on block `29` (`06`: 12 mm inside hose) |
| `08` plug | 1 | 100 % | closes the second lower inlet of the reactor |
| `10` screwed socket | 4 | 100 % + brim | bottom of the reactor ×1, outlet block ×1, trap ×1, flow block ×1 |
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
| `28` silencer clip, 50 mm | 1 | 40 % | screwed on `22`; other diameter: `SIL_D` in `cad/src/surveillance.py` |
| `23` flow block | 1 | 100 % | |
| `29` outlet block | 1 | 100 % | screwed on the lid; clear the air hole with a 1.5 mm drill |
| `30` or `30b` cover of the block | 1 | 100 % | with or without sensor |
| `31` valve body, `32` cam | optional | 60 % | SG90 servo |
| `33` room box, `34` its cover | optional | 40 % | second SCD41 |
| `24` arm | optional | 40 % | **only one**: 120° wide lens (206 mm) or standard 66° (353 mm) |
| `25` hinge plate | with the arm | 40 % | |
| `26` box, `27` cover | 1 each | 40 % | without camera, screw `27` to the wall through its 4 centre holes |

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
| EPDM O-rings 22 × 2.5 | 8 |
| EPDM O-rings 10 × 2.5 | 18 |
| M5 × 25 hex head + washers + wing nuts, A4 stainless (lid) | 8 |
| M5 × 25 + nuts (collar), M5 × 20 + nuts (clip `20` on `21`, clip `28` on `22`) | 2 + 4 |
| M4 × 25 + nuts (arm), M4 × 35 + nut (hinge) | 2 + 1 |
| M3 × 12 (box cover), M3 × 12 + nuts (hinge plate) | 4 + 4 |
| Wall screws 4.5 to 5 mm, head 10 mm at most, and plugs | 8 |
| Stainless float switch M10 × 1.5, 75 mm, ridged 28 × 28 float (316 if possible) | 1 |
| Freenove ESP32-S3 WROOM CAM (120° lens advised; the same board is used without camera) | 1 |
| 5 V, 2 A supply | 1 |
| SDP810-500Pa sensor, 4 mm PTFE tube, 4/6 silicone hose | 1 |
| White 5 V LED strip, MOSFET or relay | 1 |
| Clear 25 × 25 mm sheet (camera window) | 1 |
| **CO₂ option**: SCD41 sensor on a 13.65 × 21.85 mm board | 1 or 2 |
| with the first one: hydrophobic PTFE membrane disc 13.5 mm, 1 mm silicone sheet, M3 × 10 self-tapping screws | 1 / 1 / 4 |
| with both: TCA9548A module | 1 |
| **Valve option**: SG90 servo, **silicone** hose 9/12 (about 1 m) | 1 |
| Coarse filter foam, two-part epoxy, silicone grease, PTFE tape, needle air valve | – |

## 4. Assembly

1. **Reactor.** Glue the base and the collar on the tube with epoxy, no acetone nor cyanoacrylate. Put the M5 screws in the collar before gluing. Lower grid, then a foam disc.
2. **Connectors.** Two greased 10 × 2.5 O-rings per plug, per cap and on the drain screw; one 22 × 2.5 under each screwed part. To lock: push, turn 50° clockwise, release. Test each one under water by blowing.
3. **Wall.** From the top of the bracket: bracket screws at +23 and −118 mm, **lower clip at 130 mm**, upper clip at "tube length − 5 mm".
4. **Water trap.** Screw the switch in the head with PTFE tape. 27 × 3 O-ring on the float ridge, 8 × 1.5 on the stem under the stop (cut and glued back if the float cannot be removed). Foam disc 100 × 10 mm with a 40 mm hole, 4 mm off centre.
5. **Collar.** `21` and `22` sit on the base of the reactor. Clip `20` is screwed on `21`; the rim of the bowl rests on it. Put the nuts in their pockets, on the tube side, **before** fitting the collar.
   **Skimmer silencer**: clip `28` is screwed on `22`, on the side opposite to the trap. The silencer rests on the ledge of the clip, hose downwards. Order: silencer → needle or pinch valve → barb `07` of block `29`. The valve must come after the silencer, otherwise its whistle is heard.
6. **Outlet block.** Screw `29` on the lid with a 22 × 2.5 O-ring, then socket `10` on top and barb `07` on the side. If the barb does not face the silencer, turn the lid: it fits in 8 positions.
   **SCD41**: glue the PTFE membrane at the bottom of the pocket, no glue over the window. Lay the board with the sensor against the membrane, sensor end down. Pass the 4 wires through the hole of `30`, seal it with silicone, then screw the cover on its silicone sheet, with some foam behind the board.
7. **Servo pinch valve.** Slide the servo into `31` from below and screw it (holes 27.3 mm apart). Thread the silicone hose through both holes. **Before fitting the cam**, set the valve to 100 % (manual mode): then press `32` on with its lowest side facing the hose, and lock it with the small screw of the servo. At 0 % it must squeeze the hose; if it turns the other way, invert the servo in the settings. Screw the valve to the wall, hose upright, next to the silencer. A drop of silicone grease on the cam lowers the effort.
8. **Room box.** SCD41 in `33`, sensor towards the cover, at head height, away from windows and outside the cabinet.
9. **Test.** Fill the bowl with water: the contact must change, then the outlet must close. Do not rely on it before you have tried.

![Silencer clip](../img/silencieux_clip.png)

![Outlet block, valve open then closed](../img/air_neuf.png)

### Where each O-ring goes

| O-ring | Place | Qty |
|---|---|---|
| 155 × 4 | groove of the lid `03`, against the collar `02` | 1 |
| 105 × 3 | groove of the head `16c`, against the rim of the bowl | 1 |
| 27 × 3 / 8 × 1.5 | ridge of the float / stem of the float | 1 + 1 |
| 22 × 2.5 | under each screwed part: `10` ×4, `07`, `08`, `23`, `29` | 8 |
| 10 × 2.5 | two per plug `12`, per cap `13` and on the drain screw `19` | 18 |

![Quick connector cut open, before and after locking](../img/raccord_coupe.png)

The one of the lid matters most: the skimmer sucks from the top, so a leak there lets in air that has not been through the soda lime. At each refill, wipe the grains off the collar, grease the O-ring with silicone grease, then tighten the wing nuts crosswise, by hand.

## 5. Wiring

| Item | Board pins |
|---|---|
| Float switch | GPIO14 and GND |
| SDP810 (3.3 V) | SDA GPIO41, SCL GPIO42, 3V3, GND |
| **One** SCD41 (3.3 V) | same wires as the SDP810 |
| **Two** SCD41 | TCA9548A on the wires of the SDP810; channel 0: after the soda lime, channel 1: room |
| SG90 servo | orange GPIO47, red 5 V, brown GND |
| MOSFET gate or relay input | GPIO21 |
| LED strip | 5 V through the MOSFET or the relay, never directly on a pin |

Both SCD41 have the same fixed address, hence the TCA9548A. For the room box, use a shielded cable of 2 m at most. The servo is fed by the 5 V supply, not by the 5 V pin of the board.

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

In **Settings → Options**, tick what is fitted: camera, SCD41, valve.

Set a password on the page if your network is shared. Passwords are stored in clear in the ESP32 memory, as on most of these devices.

![Web page](../img/web_en.png)

### ESPHome

Copy `esphome/scrubber.yaml` next to your other devices. It fetches the component from the GitHub repository, which must be online. From a local clone: `esphome run esphome/scrubber-local.yaml`.

Options are files to enable in the `files` list: `camera.yaml`, `co2_outlet.yaml` (one SCD41) **or** `co2_both.yaml` (two), `valve.yaml`.

### Lovelace card

Copy `lovelace/co2-scrubber-card.js` to `/config/www/`, add the resource `/local/co2-scrubber-card.js` (JavaScript module), then add the "CO2 scrubber" card and pick the device.

![Card](../img/card_en.png)

### pH for the valve

Any pH sensor of Home Assistant will do, for example the ReefSense probe of a ReefControl.

- **ESPHome**: put its entity in `ph_entity`.
- **MQTT**: import `homeassistant/blueprints/scrubber_ph.yaml`, which sends the pH every 5 minutes, and pick the "Tank pH" entity of the device.

The valve stays closed up to the **maximum pH** (8.30), then opens little by little, fully at "maximum + band" (8.40). **Without a pH for 20 minutes, it opens.** The recycled flow drops when it opens: set the minimum air flow with the valve open.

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

7. **SCD41 after the soda lime**: nothing to learn. The alert starts when more than 50 % of the room CO₂ gets through for 30 minutes, skimmer running. Adjust this level after your first replacement.

Steps 1 to 4 are only for the camera.

### What the percentage means

**CO₂ passing**: CO₂ after the soda lime compared with the room. It stays near 0 while the soda lime works and rises fast at the end. Under 400 ppm the SCD41 is outside its guaranteed range: read a trend, not an exact value. Its self-calibration is off, as it never sees air at 400 ppm.

**Lime used**, by the camera: it is the share of the visible height that has changed colour. The camera only sees the surface: a preferred path of the air in the middle does not show. **The pH has the last word.**

The indicator can fade back after use. The device therefore keeps the highest value, seen twice in a row, until the next refill.

## 8. Maintenance and troubleshooting

| Sign | What to do |
|---|---|
| "Trap to be emptied" | Stop the skimmer (suction may hold the float), open the drain 3 turns, empty, close. The alert clears after 5 minutes of normal flow |
| Air flow too low | Bent hose, clogged foam, closed trap, skimmer to clean |
| Photo too dark or burnt out | Light, then exposure, then step 3 |
| Flow sensor not found | SDA/SCL wiring; expected address 0x25 |
| CO₂ unknown | Wiring; with two sensors, TCA9548A at address 0x70 |
| CO₂ after fresh soda lime close to the room | Leak: cover `30`, O-rings of the block, lid of the reactor |
| The valve stays open | No pH received for 20 minutes |
| Camera not answering | Camera ribbon, 5 V supply of at least 1 A |
