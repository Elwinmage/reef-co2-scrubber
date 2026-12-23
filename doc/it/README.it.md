# Reef CO₂ scrubber 🫧
> Parte dell'[**ecosistema ReefTech**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/it/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech è il polo acquario di [**ElwinTech**](https://elwinmage.github.io/elwintech/it/) — tutta la casa in Home Assistant, con la sua vista 3D animata.
<p align="center">
  <img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/reef-co2-scrubber/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Elwinmage/reef-co2-scrubber/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Lingue disponibili: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/es/README.es.md) <img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pt/README.pt.md)

Uno **scrubber di CO₂ a circuito chiuso** (calce sodata), stampato in 3D, che alza il pH di un acquario di barriera, con la sua trappola per l'acqua e il monitoraggio in Home Assistant: **consumo della calce** visto da una telecamera, **portata d'aria** e **livello della trappola**.

![Pezzi, montaggio, vista a 360° e i tre avvisi in Home Assistant](../../docs/img/video-en.webp)

*Immagini generate dal modello CAD, con la scheda reale e valori di esempio.*

> Stato: prima versione, **non ancora costruita**. I controlli CAD, i test al computer e le compilazioni passano; nulla è stato stampato né ha funzionato su hardware reale. La testa della trappola `16c` attende le misure del galleggiante reale.

📖 **Guida alla costruzione e all'uso: [English](../../docs/en/guide.md) · [français](../../docs/fr/guide.md)**

<!-- ecosystem:start -->

## Progetti correlati

I progetti ReefTech si incastrano tra loro: le integrazioni portano la tua attrezzatura in Home Assistant, la scheda la mostra e la pilota, e il backup la mantiene in funzione durante un blackout. Ognuno funziona anche da solo.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Progetto</th>
    <th>Ruolo</th>
    <th>Funziona con</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Dispositivi Red Sea ReefBeat, pilotati in locale senza cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun e ReefWave.<br />blueprint di allerta per modalità anomale, calibrazioni e batteria scarica. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Pompe Aqua Medic tramite l'API cloud Gizwits: pompe di movimento EcoDrift e SmartDrift, pompe DC Runner di risalita e dello schiumatoio, pompe dosometriche Reefdoser EVO 1, EVO 3 ed EVO 5.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>Alimentatori automatici VSON tramite l'API cloud VSON: l'alimentatore WP8621 (alimenta, batteria, avviso cibo scarso) e rilevamento generico di qualsiasi altro dispositivo VSON. Il WP8621 può anche funzionare totalmente in locale con ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Tracciamento di pulizia e usura per l'attrezzatura che Home Assistant non può interrogare: pompe di movimento, pompe di risalita, schiumatoi, reattori, tutto ciò che curi a mano.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Vista grafica interattiva di ogni dispositivo sulla tua dashboard, e unico modo per modificare le programmazioni avanzate. Legge le quattro integrazioni tramite il contratto <code>reef_role</code> comune, senza configurazione lato scheda. Disegna anche i flussi di energia di reefbeatEnergyBackup. La sua scheda acquario dà vita alla vostra vasca con ha-reeftank-component.</td>
    <td>tutte e quattro le integrazioni, e ha-reeftank-component per l'acquario</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-reeftank-component"><b>ha-reeftank-component</b></a></td>
    <td>Un'immagine viva della vostra vasca sulla plancia: la vostra foto, illuminata dalle vostre vere lampade, con pesci e coralli animati, e sopra i vostri dispositivi ed entità. Conserva gli acquari e la loro fauna, registra le alimentazioni.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Pesci, coralli e texture della scheda acquario, scaricati e tenuti aggiornati da ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In fase di sviluppo.</b> Una camera stampata in 3D e una fotocamera ESP32-S3 che leggono al posto dell'occhio i test colorimetrici dell'acqua (nitrato, nitrito, iodio…), da sole o da Home Assistant. Valori registrati in ha-reeftank-component, con la loro tendenza e la dose che una ReefDose, una Reefdoser EVO o una pompa Chihiros in dosaggio assistito ne ricava, applicata dopo il vostro sì.</td>
    <td>ha-reeftank-component, e ha-reefbeat-component o ha-aquamedic-component per il dosaggio assistito (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><b>reef-co2-scrubber</b><br /><i>(questo repository)</i></td>
    <td>🚧 <b>In fase di sviluppo.</b> Uno scrubber di CO₂ a ricircolo (calce sodata) stampato in 3D: l'aria del bicchiere dello schiumatoio ripassa nella calce sodata invece di uscire nella stanza. Con la sua trappola per l'acqua e il monitoraggio in Home Assistant: consumo della calce sodata visto da una fotocamera, flusso d'aria e livello della trappola, la sua scheda Lovelace e un blueprint per i tre avvisi.</td>
    <td>da solo: scheda Lovelace e blueprint sono inclusi</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Blueprint di automazione comuni a tutto l'ecosistema: manutenzioni scadute trovate tramite il contratto <code>reef_role</code>, dispositivi diventati irraggiungibili, un test periodico dei riscaldatori e una sorveglianza dei relè. Otto lingue.</td>
    <td>tutte e quattro le integrazioni</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Backup a batteria in caso di blackout. Un pacco 24V LiFePO₄ gestito da un Raspberry Pi, con degrado progressivo della velocità delle pompe in base allo stato di carica.</td>
    <td>da solo, o insieme a ha-reefbeat-component e ha-reef-card</td>
  </tr>
</table>

Sono tutti documentati insieme sulla [pagina del progetto ReefTech](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Come funziona

L'aria del bicchiere dello schiumatoio ripassa nella calce sodata invece di uscire nella stanza, poi torna alla presa d'aria dello schiumatoio. Una valvola lascia entrare un po' di aria fresca: più è chiusa, più il pH sale. **Non chiudetela mai del tutto**: il circuito deve rinnovare l'ossigeno.

## Funzionalità

- **Reattore** su un tubo trasparente Ø 150/145 mm: base incollata, coperchio smontabile con O-ring per cambiare la calce.
- **Raccordi rapidi** per tubo 9/12 mm, stampati e a tenuta con O-ring, e **supporto a parete** con clip a ferro di cavallo.
- **Trappola per l'acqua** accanto al reattore: l'interruttore a galleggiante avvisa, poi chiude l'uscita; una vite di scarico la svuota.
- **Scatola della telecamera** (ESP32-S3) che stima il consumo della calce dal colore, e sensore di portata d'aria.
- **Due firmware**: MQTT con pagina di calibrazione locale, oppure ESPHome. La scheda Lovelace funziona con entrambi.
- **Opzioni**: telecamera, sensore di CO₂ SCD41 dopo la calce, o entrambi; un secondo SCD41 nella stanza; una valvola a pinza con servo che dosa l'aria fresca in base al pH della vasca.

| Scheda Lovelace | Pagina del firmware MQTT |
|:---:|:---:|
| ![Scheda Lovelace](../../docs/img/card_states_en.png) | ![Pagina del firmware MQTT](../../docs/img/web_status_en.png) |

## I tre avvisi

Un solo blueprint invia una notifica quando la **trappola per l'acqua** va svuotata, quando la **portata d'aria** è insufficiente e quando la **calce** va sostituita.

[![Importa il blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

## Contenuto del repository

| Cartella | Contenuto |
|---|---|
| [`cad/`](../../cad) | Sorgenti CadQuery, STL e STEP (FreeCAD apre gli STEP) |
| [`mqtt/`](../../mqtt) | Firmware autonomo: pagina web locale per impostazioni e calibrazione, MQTT con rilevamento di Home Assistant |
| [`esphome/`](../../esphome) | Componente e configurazione ESPHome |
| [`lovelace/`](../../lovelace) | Scheda Home Assistant, per entrambi i firmware |
| [`homeassistant/`](../../homeassistant) | Blueprint dei tre avvisi |
| [`docs/`](../../docs) | Guida (en, fr) e le sue immagini |
| [`test/`](../../test), [`tools/`](../../tools) | Test al computer, test della scheda, dispositivo simulato per lavorare sulla pagina web, generatori del video e dei README |

## Sviluppo

```
make -C test/host                            # analisi comune, al computer
python cad/src/build.py --check              # pezzi, esportazione, collisioni
pio run -d mqtt                              # firmware MQTT
esphome compile esphome/scrubber-local.yaml  # richiede esphome/secrets.yaml
python test/card/test_card.py                # scheda, in Chromium
python tools/mock_device.py                  # pagina web senza hardware
python tools/video/make_video.py             # il video, circa 15 minuti
python tools/gen_readme.py                   # gli otto README
```

I due firmware condividono `scrubber_core`: l'analisi è scritta e testata una sola volta.

## Licenza

MIT, vedi [LICENSE](../../LICENSE).
