# Reef CO₂ scrubber 🫧
> Teil des [**ReefTech Project Ecosystem**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/de/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech ist der Aquarium-Bereich von [**ElwinTech**](https://elwinmage.github.io/elwintech/de/) — das ganze Haus in Home Assistant, mit seiner animierten 3D-Ansicht.
<p align="center">
  <img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/reef-co2-scrubber/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Elwinmage/reef-co2-scrubber/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Verfügbare Sprachen: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/fr/README.fr.md) <img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pt/README.pt.md)

Ein 3D-gedruckter **CO₂-Absorber im geschlossenen Kreislauf** (Atemkalk), der den pH-Wert eines Riffaquariums anhebt, mit Wasserabscheider und Überwachung in Home Assistant: **Verbrauch des Atemkalks** per Kamera, **Luftdurchfluss** und **Füllstand des Abscheiders**.

![Teile, Montage, 360°-Ansicht und die drei Warnungen in Home Assistant](../../docs/img/video-en.webp)

*Aus dem CAD-Modell gerendert, mit der echten Karte und Beispielwerten.*

> Stand: erste Version, **noch nicht gebaut**. CAD-Prüfungen, Tests am Computer und Kompilierung laufen durch; nichts wurde gedruckt oder auf echter Hardware betrieben. Der Kopf des Abscheiders `16c` wartet auf die Maße des echten Schwimmerschalters.

📖 **Bau- und Bedienungsanleitung: [English](../../docs/en/guide.md) · [français](../../docs/fr/guide.md)**

<!-- ecosystem:start -->

## Verwandte Projekte

Die ReefTech-Projekte greifen ineinander: die Integrationen bringen Ihre Geräte in Home Assistant, die Karte zeigt und steuert sie, und das Backup hält sie bei einem Stromausfall am Laufen. Jedes funktioniert auch für sich allein.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Projekt</th>
    <th>Funktion</th>
    <th>Arbeitet mit</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Red Sea ReefBeat-Geräte, lokal gesteuert ohne Cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun und ReefWave.<br />Alarm-Blueprint für abweichende Modi, Kalibrierungen und niedrigen Akkustand. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Aqua Medic-Pumpen über die Gizwits-Cloud-API: EcoDrift- und SmartDrift-Strömungspumpen, DC Runner Rückförder- und Abschäumerpumpen, Reefdoser EVO 1, EVO 3 und EVO 5 Dosierpumpen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>VSON-Futterautomaten über die VSON-Cloud-API: der WP8621 (Füttern, Akku, Warnung bei wenig Futter) und generische Erkennung jedes anderen VSON-Geräts. Der WP8621 kann auch vollständig lokal mit ESPHome laufen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Reinigungs- und Verschleißverfolgung für Geräte, die Home Assistant nicht erreicht: Strömungspumpen, Rückförderpumpen, Abschäumer, Reaktoren, alles was von Hand gewartet wird.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interaktive grafische Ansicht jedes Geräts auf Ihrem Dashboard und der einzige Weg, erweiterte Zeitpläne zu bearbeiten. Liest die vier Integrationen über den gemeinsamen <code>reef_role</code>-Vertrag, ohne Konfiguration auf Kartenseite. Zeichnet außerdem die Energieflüsse von reefbeatEnergyBackup. Ihre Aquariumkarte erweckt Ihr Becken mit ha-reeftank-component zum Leben.</td>
    <td>alle vier Integrationen und ha-reeftank-component für das Aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-reeftank-component"><b>ha-reeftank-component</b></a></td>
    <td>Ein lebendiges Bild Ihres Beckens auf dem Dashboard: Ihr Foto, beleuchtet von Ihren echten Lampen, mit animierten Fischen und Korallen und Ihren Geräten und Entitäten darauf. Speichert die Aquarien und ihren Besatz, protokolliert die Fütterungen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Fische, Korallen und Texturen der Aquariumkarte, von ha-reeftank-component heruntergeladen und aktuell gehalten.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In Entwicklung.</b> Eine 3D-gedruckte Kammer und eine ESP32-S3-Kamera, die kolorimetrische Wassertests (Nitrat, Nitrit, Iod…) anstelle des Auges lesen, allein oder aus Home Assistant. Die Werte werden in ha-reeftank-component gespeichert, mit ihrer Tendenz und der Dosis, die eine ReefDose, ein Reefdoser EVO oder eine Chihiros-Pumpe in assistierter Dosierung daraus vorschlägt, angewendet nach Ihrem Ja.</td>
    <td>ha-reeftank-component, und ha-reefbeat-component oder ha-aquamedic-component für die assistierte Dosierung (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><b>reef-co2-scrubber</b><br /><i>(dieses Repository)</i></td>
    <td>🚧 <b>In Entwicklung.</b> Ein 3D-gedruckter CO₂-Abscheider im Umluftbetrieb (Atemkalk): Die Luft aus dem Abschäumertopf läuft wieder durch den Atemkalk, statt in den Raum zu entweichen. Mit Wasserabscheider und Überwachung in Home Assistant: Verbrauch des Atemkalks per Kamera, Luftstrom und Füllstand des Abscheiders, eigene Lovelace-Karte und ein Blueprint für die drei Warnungen.</td>
    <td>eigenständig: Lovelace-Karte und Blueprint sind dabei</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Automatisierungs-Blueprints für das gesamte Ökosystem: überfällige Wartungen, über den <code>reef_role</code>-Vertrag gefunden, nicht mehr erreichbare Geräte, ein regelmäßiger Heizertest und eine Relaisüberwachung. Acht Sprachen.</td>
    <td>alle vier Integrationen</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Batterie-Backup bei Stromausfall. Ein 24V LiFePO₄-Pack, gesteuert von einem Raspberry Pi, mit schrittweiser Reduzierung der Pumpendrehzahl je nach Ladezustand.</td>
    <td>eigenständig oder zusammen mit ha-reefbeat-component und ha-reef-card</td>
  </tr>
</table>

Alle zusammen sind auf der [ReefTech-Projektseite](https://elwinmage.github.io/reeftank/) dokumentiert.

<!-- ecosystem:end -->

## Funktionsweise

Die Luft aus dem Abschäumertopf strömt erneut durch den Atemkalk, statt in den Raum zu entweichen, und gelangt dann zurück zum Lufteinlass des Abschäumers. Ein Ventil lässt etwas Frischluft ein: Je weiter es geschlossen ist, desto höher steigt der pH-Wert. **Schließen Sie es nie ganz**: Der Kreislauf muss seinen Sauerstoff erneuern.

## Funktionen

- **Reaktor** auf einem klaren Rohr Ø 150/145 mm: geklebter Boden, abnehmbarer Deckel mit O-Ringen zum Wechseln des Atemkalks.
- **Schnellkupplungen** für Schlauch 9/12 mm, gedruckt und mit O-Ringen abgedichtet, dazu eine **Wandhalterung** mit Hufeisenklammern.
- **Wasserabscheider** neben dem Reaktor: Der Schwimmerschalter warnt und verschließt dann den Auslass; eine Ablassschraube leert ihn.
- **Kameragehäuse** (ESP32-S3), das den Verbrauch des Atemkalks anhand der Farbe schätzt, und ein Sensor für den Luftdurchfluss.
- **Zwei Firmwares**: MQTT mit lokaler Kalibrierseite oder ESPHome. Die Lovelace-Karte funktioniert mit beiden.
- **Optionen**: Kamera, CO₂-Sensor SCD41 hinter dem Atemkalk oder beides; ein zweiter SCD41 im Raum; ein Servo-Quetschventil, das die Frischluft nach dem pH-Wert des Beckens dosiert.

| Lovelace-Karte | Seite der MQTT-Firmware |
|:---:|:---:|
| ![Lovelace-Karte](../../docs/img/card_states_en.png) | ![Seite der MQTT-Firmware](../../docs/img/web_status_en.png) |

## Die drei Warnungen

Ein Blueprint sendet eine Benachrichtigung, wenn der **Wasserabscheider** geleert werden muss, wenn der **Luftdurchfluss** zu gering ist und wenn der **Atemkalk** ersetzt werden muss.

[![Blueprint importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

## Inhalt des Repositorys

| Ordner | Inhalt |
|---|---|
| [`cad/`](../../cad) | CadQuery-Quellen, STL und STEP (FreeCAD öffnet die STEP-Dateien) |
| [`mqtt/`](../../mqtt) | Eigenständige Firmware: lokale Webseite für Einstellungen und Kalibrierung, MQTT mit Home-Assistant-Erkennung |
| [`esphome/`](../../esphome) | ESPHome-Komponente und -Konfiguration |
| [`lovelace/`](../../lovelace) | Home-Assistant-Karte für beide Firmwares |
| [`homeassistant/`](../../homeassistant) | Blueprint der drei Warnungen |
| [`docs/`](../../docs) | Anleitung (en, fr) und ihre Bilder |
| [`test/`](../../test), [`tools/`](../../tools) | Tests am Computer, Test der Karte, simuliertes Gerät für die Webseite, Generatoren für Video und READMEs |

## Entwicklung

```
make -C test/host                            # gemeinsame Auswertung, am Computer
python cad/src/build.py --check              # Teile, Export, Kollisionen
pio run -d mqtt                              # MQTT-Firmware
esphome compile esphome/scrubber-local.yaml  # benötigt esphome/secrets.yaml
python test/card/test_card.py                # Karte, in Chromium
python tools/mock_device.py                  # Webseite ohne Hardware
python tools/video/make_video.py             # das Video, etwa 15 Minuten
python tools/gen_readme.py                   # die acht READMEs
```

Beide Firmwares teilen sich `scrubber_core`: Die Auswertung wird nur einmal geschrieben und getestet.

## Lizenz

MIT, siehe [LICENSE](../../LICENSE).
