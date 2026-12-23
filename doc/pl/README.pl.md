# Reef CO₂ scrubber 🫧
> Część [**ekosystemu ReefTech**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/pl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech to akwarystyczna część [**ElwinTech**](https://elwinmage.github.io/elwintech/pl/) — cały dom w Home Assistant, z animowanym widokiem 3D.
<p align="center">
  <img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/reef-co2-scrubber/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Elwinmage/reef-co2-scrubber/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Dostępne języki: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/nl/README.nl.md) <img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pt/README.pt.md)

Wydrukowany w 3D **pochłaniacz CO₂ w obiegu zamkniętym** (wapno sodowane), który podnosi pH akwarium rafowego, z łapaczem wody i monitoringiem w Home Assistant: **zużycie wapna** widziane przez kamerę, **przepływ powietrza** i **poziom w łapaczu**.

![Części, montaż, widok 360° i trzy alerty w Home Assistant](../../docs/img/video-en.webp)

*Obrazy wygenerowane z modelu CAD, z prawdziwą kartą i przykładowymi wartościami.*

> Stan: pierwsza wersja, **jeszcze niezbudowana**. Kontrole CAD, testy na komputerze i kompilacje przechodzą; nic nie zostało wydrukowane ani uruchomione na prawdziwym sprzęcie. Głowica łapacza `16c` czeka na wymiary prawdziwego pływaka.

📖 **Instrukcja budowy i obsługi: [English](../../docs/en/guide.md) · [français](../../docs/fr/guide.md)**

<!-- ecosystem:start -->

## Powiązane projekty

Projekty ReefTech uzupełniają się: integracje wprowadzają sprzęt do Home Assistant, karta go wyświetla i steruje nim, a zasilanie awaryjne utrzymuje go w ruchu podczas przerwy w zasilaniu. Każdy działa również samodzielnie.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Projekt</th>
    <th>Rola</th>
    <th>Współpracuje z</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Urządzenia Red Sea ReefBeat, sterowane lokalnie bez chmury: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun i ReefWave.<br />blueprint alertów dla nietypowych trybów, kalibracji i niskiego poziomu baterii. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Pompy Aqua Medic przez chmurowe API Gizwits: pompy cyrkulacyjne EcoDrift i SmartDrift, pompy DC Runner obiegowe i do odpieniacza, pompy dozujące Reefdoser EVO 1, EVO 3 i EVO 5.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>Automatyczne karmniki VSON przez chmurowe API VSON: karmnik WP8621 (karmienie, bateria, alert niskiego poziomu karmy) i generyczne wykrywanie dowolnego innego urządzenia VSON. WP8621 może też działać w pełni lokalnie na ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Śledzenie czyszczenia i zużycia sprzętu, do którego Home Assistant nie ma dostępu: pompy cyrkulacyjne, pompy obiegowe, odpieniacze, reaktory, wszystko co obsługujesz ręcznie.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interaktywny widok graficzny każdego urządzenia na pulpicie i jedyny sposób edycji zaawansowanych harmonogramów. Odczytuje trzy integracje przez wspólny kontrakt <code>reef_role</code>, bez konfiguracji po stronie karty. Rysuje też przepływy energii z reefbeatEnergyBackup. Jej karta akwarium ożywia Twój zbiornik dzięki ha-reeftank-component.</td>
    <td>wszystkie cztery integracje oraz ha-reeftank-component dla akwarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-reeftank-component"><b>ha-reeftank-component</b></a></td>
    <td>Żywy obraz Twojego zbiornika na pulpicie: Twoje zdjęcie, oświetlone prawdziwymi lampami, z animowanymi rybami i koralowcami oraz Twoimi urządzeniami i encjami. Przechowuje akwaria i ich obsadę, rejestruje karmienia.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Ryby, koralowce i tekstury karty akwarium, pobierane i aktualizowane przez ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>W trakcie tworzenia.</b> Komora wydrukowana w 3D i kamera ESP32-S3, które zamiast oka odczytują kolorymetryczne testy wody (azotany, azotyny, jod…), samodzielnie lub z Home Assistant. Wartości zapisywane w ha-reeftank-component, z trendem i dawką, którą proponuje z nich ReefDose, Reefdoser EVO lub pompa Chihiros w dozowaniu wspomaganym, stosowaną po twoim „tak”.</td>
    <td>ha-reeftank-component, oraz ha-reefbeat-component lub ha-aquamedic-component do dozowania wspomaganego (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><b>reef-co2-scrubber</b><br /><i>(to repozytorium)</i></td>
    <td>🚧 <b>W trakcie tworzenia.</b> Wydrukowany w 3D pochłaniacz CO₂ z recyrkulacją (wapno sodowane): powietrze z kubka odpieniacza wraca przez wapno sodowane, zamiast trafiać do pokoju. Z łapaczem wody i nadzorem w Home Assistant: zużycie wapna sodowanego widziane przez kamerę, przepływ powietrza i poziom łapacza, własna karta Lovelace i blueprint trzech alertów.</td>
    <td>samodzielnie: karta Lovelace i blueprint są w zestawie</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Blueprinty automatyzacji wspólne dla całego ekosystemu: zaległe konserwacje znajdowane przez kontrakt <code>reef_role</code>, urządzenia, które przestały odpowiadać, okresowy test grzałek i nadzór przekaźników. Osiem języków.</td>
    <td>wszystkie cztery integracje</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Zasilanie awaryjne na wypadek przerw w zasilaniu. Pakiet 24V LiFePO₄ sterowany przez Raspberry Pi, ze stopniowym obniżaniem prędkości pomp zależnie od stanu naładowania.</td>
    <td>samodzielnie lub razem z ha-reefbeat-component i ha-reef-card</td>
  </tr>
</table>

Wszystkie są udokumentowane razem na [stronie projektu ReefTech](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Jak to działa

Powietrze z kubka odpieniacza ponownie przechodzi przez wapno sodowane, zamiast uciekać do pokoju, a potem wraca do wlotu powietrza odpieniacza. Zawór wpuszcza trochę świeżego powietrza: im bardziej jest zamknięty, tym wyższe pH. **Nigdy nie zamykaj go całkowicie**: obieg musi odnawiać tlen.

## Funkcje

- **Reaktor** na przezroczystej rurze Ø 150/145 mm: wklejona podstawa i zdejmowana pokrywa z uszczelkami O-ring do wymiany wapna.
- **Szybkozłącza** do węża 9/12 mm, drukowane i uszczelnione O-ringami, oraz **uchwyt ścienny** z klipsami w kształcie podkowy.
- **Łapacz wody** obok reaktora: wyłącznik pływakowy ostrzega, a potem zamyka wylot; śruba spustowa go opróżnia.
- **Obudowa kamery** (ESP32-S3), która szacuje zużycie wapna na podstawie koloru, oraz czujnik przepływu powietrza.
- **Dwa firmware'y**: MQTT z lokalną stroną kalibracji albo ESPHome. Karta Lovelace działa z oboma.
- **Opcje**: kamera, czujnik CO₂ SCD41 za wapnem albo oba naraz; drugi SCD41 w pokoju; zawór zaciskowy z serwem, który dozuje świeże powietrze według pH akwarium.

| Karta Lovelace | Strona firmware'u MQTT |
|:---:|:---:|
| ![Karta Lovelace](../../docs/img/card_states_en.png) | ![Strona firmware'u MQTT](../../docs/img/web_status_en.png) |

## Trzy alerty

Jeden blueprint wysyła powiadomienie, gdy trzeba opróżnić **łapacz wody**, gdy **przepływ powietrza** jest za mały i gdy trzeba wymienić **wapno**.

[![Importuj blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

## Zawartość repozytorium

| Folder | Zawartość |
|---|---|
| [`cad/`](../../cad) | Źródła CadQuery, STL i STEP (FreeCAD otwiera pliki STEP) |
| [`mqtt/`](../../mqtt) | Samodzielny firmware: lokalna strona ustawień i kalibracji, MQTT z wykrywaniem w Home Assistant |
| [`esphome/`](../../esphome) | Komponent i konfiguracja ESPHome |
| [`lovelace/`](../../lovelace) | Karta Home Assistant dla obu firmware'ów |
| [`homeassistant/`](../../homeassistant) | Blueprint trzech alertów |
| [`docs/`](../../docs) | Instrukcja (en, fr) i jej obrazy |
| [`test/`](../../test), [`tools/`](../../tools) | Testy na komputerze, test karty, symulowane urządzenie do pracy nad stroną, generatory wideo i plików README |

## Rozwój

```
make -C test/host                            # wspólna analiza, na komputerze
python cad/src/build.py --check              # części, eksport, kolizje
pio run -d mqtt                              # firmware MQTT
esphome compile esphome/scrubber-local.yaml  # wymaga esphome/secrets.yaml
python test/card/test_card.py                # karta, w Chromium
python tools/mock_device.py                  # strona bez sprzętu
python tools/video/make_video.py             # wideo, około 15 minut
python tools/gen_readme.py                   # osiem plików README
```

Oba firmware'y korzystają z `scrubber_core`: analiza jest napisana i przetestowana tylko raz.

## Licencja

MIT, zobacz [LICENSE](../../LICENSE).
