# Reef CO₂ scrubber 🫧
> Fait partie de l'[**écosystème ReefTech**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech est le pôle aquarium d'[**ElwinTech**](https://elwinmage.github.io/elwintech/) — toute la maison dans Home Assistant, avec sa vue 3D animée.
<p align="center">
  <img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/reef-co2-scrubber/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Elwinmage/reef-co2-scrubber/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/reef-co2-scrubber.svg?style=flat-square)](https://github.com/Elwinmage/reef-co2-scrubber/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Langues disponibles: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/README.md) <img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/reef-co2-scrubber/blob/main/doc/pt/README.pt.md)

Un **réacteur à chaux sodée en circuit fermé** (épurateur de CO₂), imprimé en 3D, pour remonter le pH d'un récifal, avec son piège à eau et sa surveillance dans Home Assistant : **usure de la chaux** vue par caméra, **débit d'air** et **niveau du piège**.

![Pièces, montage, vue à 360° et les trois alertes dans Home Assistant](../../docs/img/video-fr.webp)

*Images de synthèse tirées de la CAO, avec la vraie carte et des valeurs d'exemple.*

> État : première version, **pas encore fabriquée**. Les contrôles CAO, les tests sur ordinateur et les compilations passent ; rien n'a été imprimé ni n'a tourné sur du vrai matériel. La tête du piège `16c` attend les mesures du vrai flotteur.

📖 **Guide de fabrication et d'utilisation : [français](../../docs/fr/guide.md) · [English](../../docs/en/guide.md)**

<!-- ecosystem:start -->

## Projets liés

Les projets ReefTech s'articulent entre eux : les intégrations font entrer votre matériel dans Home Assistant, la carte l'affiche et le pilote, et le secours le maintient en marche pendant une coupure. Chacun fonctionne aussi seul.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Projet</th>
    <th>Rôle</th>
    <th>Fonctionne avec</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Appareils Red Sea ReefBeat, pilotés en local sans cloud : ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun et ReefWave.<br />blueprint d'alertes pour les modes anormaux, les calibrations et les batteries faibles. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Pompes Aqua Medic via l'API cloud Gizwits : brasseurs EcoDrift et SmartDrift, pompes DC Runner de remontée et d'écumeur, pompes doseuses Reefdoser EVO 1, EVO 3 et EVO 5.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>Distributeurs de nourriture VSON via l'API cloud VSON : le distributeur WP8621 (nourrir, batterie, alerte réserve basse) et la détection générique de tout autre appareil VSON. Le WP8621 peut aussi fonctionner 100 % en local sous ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Suivi du nettoyage et de l'usure du matériel que Home Assistant ne peut pas interroger : pompes de brassage, pompes de remontée, écumeurs, réacteurs, tout ce que vous entretenez à la main.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Vue graphique interactive de chaque appareil sur votre tableau de bord, et seul moyen d'éditer les programmes avancés. Lit les quatre intégrations ci-dessus via le contrat <code>reef_role</code> commun, sans configuration côté carte. Dessine aussi les flux d'énergie de reefbeatEnergyBackup. Sa carte aquarium donne vie à votre bac avec ha-reeftank-component.</td>
    <td>les quatre intégrations, et ha-reeftank-component pour l'aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-reeftank-component"><b>ha-reeftank-component</b></a></td>
    <td>Une image vivante de votre bac sur le tableau de bord : votre photo, éclairée par vos vraies lampes, avec des poissons et des coraux animés, et vos appareils et entités dessus. Stocke les aquariums et leur population, enregistre les nourrissages.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Poissons, coraux et textures de la carte aquarium, téléchargés et tenus à jour par ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>En cours de développement.</b> Une chambre imprimée en 3D et une caméra ESP32-S3 qui lisent à la place de l'œil les tests d'eau colorimétriques (nitrate, nitrite, iode…), seules ou depuis Home Assistant. Valeurs enregistrées dans ha-reeftank-component, avec leur tendance et la dose qu'une ReefDose, une Reefdoser EVO ou une pompe Chihiros en dosage assisté en déduit, appliquée après votre accord.</td>
    <td>ha-reeftank-component, et ha-reefbeat-component ou ha-aquamedic-component pour le dosage assisté (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><b>reef-co2-scrubber</b><br /><i>(ce dépôt)</i></td>
    <td>🚧 <b>En cours de développement.</b> Un épurateur de CO₂ à recirculation (chaux sodée) imprimé en 3D : l'air du godet de l'écumeur repasse par la chaux sodée au lieu d'être rejeté dans la pièce. Avec son piège à eau et son suivi dans Home Assistant : usure de la chaux sodée vue par une caméra, débit d'air et niveau du piège, sa propre carte Lovelace et un blueprint pour les trois alertes.</td>
    <td>seul : sa carte Lovelace et son blueprint sont fournis</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Blueprints d'automatisation communs à tout l'écosystème : entretiens en retard trouvés via le contrat <code>reef_role</code>, appareils devenus injoignables, test périodique des chauffages et surveillance des relais. Huit langues.</td>
    <td>les quatre intégrations</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Secours sur batterie en cas de coupure. Pack 24V LiFePO₄ piloté par un Raspberry Pi, avec dégradation progressive de la vitesse des pompes selon l'état de charge.</td>
    <td>seul, ou avec ha-reefbeat-component et ha-reef-card</td>
  </tr>
</table>

L'ensemble est documenté sur la [page du projet ReefTech](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Principe

L'air du godet de l'écumeur repasse dans la chaux sodée au lieu de partir dans la pièce, puis revient à l'aspiration de l'écumeur. Une vanne laisse entrer un peu d'air neuf : plus elle est fermée, plus le pH monte. **Ne jamais la fermer complètement** : la boucle doit renouveler son oxygène.

| Réacteur, en coupe | Piège à eau, en coupe |
|:---:|:---:|
| ![Réacteur, en coupe](../../docs/img/reacteur_coupe.png) | ![Piège à eau, en coupe](../../docs/img/piege_coupe.png) |

## Fonctionnalités

- **Réacteur** sur un tube transparent Ø 150/145 mm : base collée, couvercle démontable à joints toriques pour changer la chaux.
- **Raccords rapides** pour tuyau 9/12 mm, imprimés, étanches par joints toriques, et **fixation murale** par clips en fer à cheval.
- **Piège à eau** à côté du réacteur : l'interrupteur à flotteur prévient, puis bouche la sortie ; une vis de purge le vide.
- **Boîtier caméra** (ESP32-S3) qui estime l'usure de la chaux d'après sa couleur, et capteur de débit d'air.
- **Deux firmwares** : MQTT avec page d'étalonnage locale, ou ESPHome. La carte Lovelace marche avec les deux.
- **Options** : caméra, capteur de CO₂ SCD41 après la chaux, ou les deux ; un second SCD41 dans la pièce ; une pince à servo qui dose l'air neuf d'après le pH du bac.

| Carte Lovelace | Page du firmware MQTT |
|:---:|:---:|
| ![Carte Lovelace](../../docs/img/card_states_fr.png) | ![Page du firmware MQTT](../../docs/img/web_status_fr.png) |

## Les trois alertes

Un seul blueprint envoie une notification quand le **piège à eau** est à vider, quand le **débit d'air** est insuffisant et quand la **chaux** est à remplacer.

[![Importer le blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [`cad/`](../../cad) | Sources CadQuery, STL et STEP (FreeCAD ouvre les STEP) |
| [`mqtt/`](../../mqtt) | Firmware autonome : page web locale pour les réglages et l'étalonnage, MQTT avec découverte Home Assistant |
| [`esphome/`](../../esphome) | Composant et configuration ESPHome |
| [`lovelace/`](../../lovelace) | Carte Home Assistant, pour les deux firmwares |
| [`homeassistant/`](../../homeassistant) | Blueprint des trois alertes |
| [`docs/`](../../docs) | Guide (en, fr) et ses images |
| [`test/`](../../test), [`tools/`](../../tools) | Tests sur ordinateur, test de la carte, faux appareil pour travailler la page web, générateurs de la vidéo et des README |

## Développement

```
make -C test/host                            # analyse commune, sur ordinateur
python cad/src/build.py --check              # pièces, export, collisions
pio run -d mqtt                              # firmware MQTT
esphome compile esphome/scrubber-local.yaml  # demande esphome/secrets.yaml
python test/card/test_card.py                # carte, dans Chromium
python tools/mock_device.py                  # page web sans matériel
python tools/video/make_video.py             # la vidéo, environ 15 minutes
python tools/gen_readme.py                   # les huit README
```

Les deux firmwares partagent `scrubber_core` : l'analyse est écrite et testée une seule fois.

## Licence

MIT, voir [LICENSE](../../LICENSE).
