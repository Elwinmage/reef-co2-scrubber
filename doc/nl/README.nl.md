# Reef CO₂ scrubber 🫧
> Onderdeel van het [**ReefTech Project Ecosystem**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/nl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech is het aquariumdeel van [**ElwinTech**](https://elwinmage.github.io/elwintech/nl/) — het hele huis in Home Assistant, met zijn geanimeerde 3D-weergave.
<p align="center">
  <img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/reef-co2-scrubber/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Elwinmage/reef-co2-scrubber/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Beschikbare talen: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/it/README.it.md) <img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pt/README.pt.md)

Een 3D-geprinte **CO₂-scrubber met gesloten kringloop** (sodakalk) die de pH van een rifaquarium verhoogt, met waterafscheider en bewaking in Home Assistant: **verbruik van de sodakalk** gezien door een camera, **luchtdebiet** en **niveau van de afscheider**.

![Onderdelen, montage, 360°-weergave en de drie meldingen in Home Assistant](../../docs/img/video-en.webp)

*Gerenderd vanuit het CAD-model, met de echte kaart en voorbeeldwaarden.*

> Status: eerste versie, **nog niet gebouwd**. De CAD-controles, de tests op de computer en de compilaties slagen; er is nog niets geprint of op echte hardware gedraaid. De kop van de afscheider `16c` wacht op de maten van de echte vlotterschakelaar.

📖 **Bouw- en gebruikershandleiding: [English](../../docs/en/guide.md) · [français](../../docs/fr/guide.md)**

<!-- ecosystem:start -->

## Verwante projecten

De ReefTech-projecten grijpen in elkaar: de integraties brengen uw apparatuur in Home Assistant, de kaart toont en bedient ze, en de back-up houdt alles draaiend tijdens een stroomuitval. Elk werkt ook op zichzelf.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Project</th>
    <th>Rol</th>
    <th>Werkt samen met</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Red Sea ReefBeat-apparaten, lokaal aangestuurd zonder cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun en ReefWave.<br />blueprint met meldingen voor afwijkende modi, kalibraties en lage accu. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Aqua Medic-pompen via de Gizwits-cloud-API: EcoDrift- en SmartDrift-stromingspompen, DC Runner opvoer- en afschuimerpompen, Reefdoser EVO 1, EVO 3 en EVO 5 doseerpompen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>VSON automatische voederautomaten via de VSON-cloud-API: de WP8621-voederautomaat (voeren, accu, waarschuwing bij weinig voer) en generieke detectie van elk ander VSON-apparaat. De WP8621 kan ook volledig lokaal draaien op ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Schoonmaak- en slijtageopvolging voor apparatuur die Home Assistant niet kan uitlezen: stromingspompen, opvoerpompen, eiwitafschuimers, reactoren, alles wat u met de hand onderhoudt.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interactieve grafische weergave van elk apparaat op uw dashboard, en de enige manier om geavanceerde schema's te bewerken. Leest de drie integraties via het gedeelde <code>reef_role</code>-contract, zonder configuratie aan de kaartzijde. Tekent ook de energiestromen van reefbeatEnergyBackup. De aquariumkaart brengt uw bak tot leven met ha-reeftank-component.</td>
    <td>alle vier de integraties, en ha-reeftank-component voor het aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-reeftank-component"><b>ha-reeftank-component</b></a></td>
    <td>Een levend beeld van uw bak op het dashboard: uw foto, verlicht door uw echte lampen, met geanimeerde vissen en koralen, en uw apparaten en entiteiten erop. Bewaart de aquaria en hun bezetting, legt de voederingen vast.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Vissen, koralen en texturen van de aquariumkaart, gedownload en bijgehouden door ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In ontwikkeling.</b> Een 3D-geprinte kamer en een ESP32-S3-camera die colorimetrische watertests (nitraat, nitriet, jodium…) lezen in plaats van het oog, zelfstandig of vanuit Home Assistant. Waarden vastgelegd in ha-reeftank-component, met hun trend en de dosis die een ReefDose, Reefdoser EVO of Chihiros-pomp in geassisteerd doseren ervan voorstelt, toegepast na uw ja.</td>
    <td>ha-reeftank-component, en ha-reefbeat-component of ha-aquamedic-component voor geassisteerd doseren (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><b>reef-co2-scrubber</b><br /><i>(deze repository)</i></td>
    <td>🚧 <b>In ontwikkeling.</b> Een 3D-geprinte CO₂-scrubber met recirculatie (natronkalk): de lucht uit de beker van de afschuimer gaat weer door de natronkalk in plaats van de kamer in. Met een waterafscheider en opvolging in Home Assistant: verbruik van de natronkalk gezien door een camera, luchtstroom en niveau van de afscheider, een eigen Lovelace-kaart en een blueprint voor de drie meldingen.</td>
    <td>zelfstandig: de Lovelace-kaart en de blueprint zitten erbij</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Automatiserings-blueprints voor het hele ecosysteem: achterstallig onderhoud gevonden via het <code>reef_role</code>-contract, apparaten die onbereikbaar zijn geworden, een periodieke verwarmertest en relaisbewaking. Acht talen.</td>
    <td>alle vier de integraties</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Accuback-up bij stroomuitval. Een 24V LiFePO₄-pakket aangestuurd door een Raspberry Pi, met de pompsnelheid die geleidelijk zakt met de laadtoestand.</td>
    <td>zelfstandig, of samen met ha-reefbeat-component en ha-reef-card</td>
  </tr>
</table>

Alles staat samen gedocumenteerd op de [ReefTech-projectpagina](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Werking

De lucht uit de beker van de eiwitafschuimer gaat opnieuw door de sodakalk in plaats van de kamer in, en keert dan terug naar de luchtinlaat van de afschuimer. Een klep laat wat verse lucht binnen: hoe verder hij dicht staat, hoe hoger de pH. **Sluit hem nooit helemaal**: de kringloop moet zijn zuurstof verversen.

## Functies

- **Reactor** op een doorzichtige buis van Ø 150/145 mm: gelijmde bodem, afneembaar deksel met O-ringen om de sodakalk te vervangen.
- **Snelkoppelingen** voor slang 9/12 mm, geprint en afgedicht met O-ringen, en een **wandhouder** met hoefijzerclips.
- **Waterafscheider** naast de reactor: de vlotterschakelaar waarschuwt en sluit daarna de uitgang; een aftapschroef leegt hem.
- **Camerabehuizing** (ESP32-S3) die het verbruik van de sodakalk schat op basis van de kleur, en een luchtdebietsensor.
- **Twee firmwares**: MQTT met lokale kalibratiepagina, of ESPHome. De Lovelace-kaart werkt met beide.
- **Opties**: camera, CO₂-sensor SCD41 na de sodakalk, of beide; een tweede SCD41 in de kamer; een knijpklep met servo die de verse lucht doseert op basis van de pH van het aquarium.

| Lovelace-kaart | Pagina van de MQTT-firmware |
|:---:|:---:|
| ![Lovelace-kaart](../../docs/img/card_states_en.png) | ![Pagina van de MQTT-firmware](../../docs/img/web_status_en.png) |

## De drie meldingen

Eén blueprint stuurt een melding wanneer de **waterafscheider** geleegd moet worden, wanneer het **luchtdebiet** te laag is en wanneer de **sodakalk** vervangen moet worden.

[![Blueprint importeren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

## Inhoud van deze repository

| Map | Inhoud |
|---|---|
| [`cad/`](../../cad) | CadQuery-bronnen, STL en STEP (FreeCAD opent de STEP-bestanden) |
| [`mqtt/`](../../mqtt) | Zelfstandige firmware: lokale webpagina voor instellingen en kalibratie, MQTT met Home Assistant-detectie |
| [`esphome/`](../../esphome) | ESPHome-component en -configuratie |
| [`lovelace/`](../../lovelace) | Home Assistant-kaart, voor beide firmwares |
| [`homeassistant/`](../../homeassistant) | Blueprint van de drie meldingen |
| [`docs/`](../../docs) | Handleiding (en, fr) en de afbeeldingen |
| [`test/`](../../test), [`tools/`](../../tools) | Tests op de computer, test van de kaart, gesimuleerd apparaat voor de webpagina, generatoren van de video en de README's |

## Ontwikkeling

```
make -C test/host                            # gedeelde analyse, op de computer
python cad/src/build.py --check              # onderdelen, export, botsingen
pio run -d mqtt                              # MQTT-firmware
esphome compile esphome/scrubber-local.yaml  # vereist esphome/secrets.yaml
python test/card/test_card.py                # kaart, in Chromium
python tools/mock_device.py                  # webpagina zonder hardware
python tools/video/make_video.py             # de video, ongeveer 15 minuten
python tools/gen_readme.py                   # de acht README's
```

Beide firmwares delen `scrubber_core`: de analyse wordt maar één keer geschreven en getest.

## Licentie

MIT, zie [LICENSE](../../LICENSE).
