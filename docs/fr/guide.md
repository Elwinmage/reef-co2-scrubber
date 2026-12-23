# Guide de fabrication et d'utilisation

> Version 0.1.0. **Rien n'a encore été imprimé ni testé sur un vrai appareil.** Les pièces sont contrôlées en CAO, le calcul sur des images de synthèse. La tête du piège (`16c`) est **provisoire** : voir l'étape 2.

## 1. Principe

L'air du godet de l'écumeur repasse dans la chaux sodée au lieu de partir dans la pièce :

`godet → piège à eau → bloc débit → bas du réacteur → chaux → bloc de sortie → aspiration de l'écumeur`

L'air neuf arrive dans le **bloc de sortie** (`29`), donc **après** la chaux : plus sa vanne est fermée, plus le pH monte. S'il passait par la chaux, il l'userait sans agir beaucoup sur le pH. La seconde entrée basse du réacteur est bouchée (`08`).

### Choisir ses options

| Option | Rôle | Pièces | Électronique |
|---|---|---|---|
| **Caméra** | part de la colonne qui a changé de couleur : prévient à l'avance | `24` à `27` | objectif de la carte, ruban LED |
| **SCD41 après la chaux** | CO₂ qui traverse la chaux : mesure ce qui compte, mais ne monte qu'à la fin | `30` | 1 SCD41 |
| SCD41 dans la pièce | référence du précédent, sinon 450 ppm | `33`, `34` | 1 SCD41, 1 TCA9548A |
| Vanne pilotée par le pH | dose l'air neuf | `31`, `32` | servo SG90 |

Il faut **au moins la caméra ou le SCD41 après la chaux** ; les deux ensemble se complètent. Sans vanne pilotée, mets un robinet à pointeau. Sans SCD41 dans le bloc, imprime le couvercle `30b`.

### Sécurité

- **Ne bouche jamais complètement l'air neuf** : la boucle doit renouveler l'oxygène. Avec la pince, c'est le trou de 1,5 mm du bloc `29` qui laisse toujours passer un filet d'air : garde-le dégagé.
- Surveille le pH, surtout les premiers jours. Au-dessus de 8,3 à 8,5, ouvre l'air neuf.
- La chaux sodée est corrosive : gants, lunettes, pas de poussière vers l'écumeur, pas d'eau dessus.
- **Le tube doit être en acrylique (PMMA).** La soude attaque le polycarbonate.
- N'ajoute pas de gel de silice : la chaux a besoin d'un peu d'humidité pour travailler.
- Électronique : uniquement du 5 V, alimentation et connexions hors d'atteinte des projections.

## 2. Pièces à imprimer

PETG, buse 0,4, couches de 0,2, 5 périmètres, sans support, dans l'orientation fournie.

| Pièce | Qté | Remplissage | Remarque |
|---|---|---|---|
| `00` bague de test | 1 | – | **en premier** : elle doit glisser sur le tube avec un léger jeu |
| `01` base, `02` collerette, `03` couvercle | 1 chacune | 40 % | |
| `04` grille basse, `05` grille haute | 1 chacune | 40 % | |
| `07` embout 9/12 | 1 | 100 % | air neuf, sur le bloc `29` (`06` : tuyau 12 mm intérieur) |
| `08` bouchon | 1 | 100 % | ferme la seconde entrée basse du réacteur |
| `10` prise vissée | 4 | 100 % + bordure | bas du réacteur ×1, bloc de sortie ×1, piège ×1, bloc débit ×1 |
| `11` prise tuyau | 2 | 100 % + bordure | côté écumeur |
| `12` fiche | 6 | 100 % + bordure | aux deux bouts de chaque tuyau |
| `13` capuchon | 2 | 100 % | ferme le réacteur débranché |
| `14` clip mural Ø 150 | 2 | 40 % | |
| `15` console murale | 1 | 40 % | porte le poids |
| `16c` tête du piège | 1 | 40 % | **provisoire**, voir ci-dessous |
| `17` cuve du piège | 1 | 100 % | PETG transparent, pour voir le niveau |
| `19` vis de purge | 1 | 100 % + bordure | |
| `20` clip Ø 107 | 1 | 40 % | vissé sur `21` |
| `21` + `22` collier | 1 + 1 | 40 % | |
| `28` clip du silencieux Ø 50 | 1 | 40 % | vissé sur `22` ; autre diamètre : `SIL_D` dans `cad/src/surveillance.py` |
| `23` bloc débit | 1 | 100 % | |
| `29` bloc de sortie | 1 | 100 % | vissé sur le couvercle ; repasse le trou d'air au foret de 1,5 mm |
| `30` ou `30b` couvercle du bloc | 1 | 100 % | avec ou sans capteur |
| `31` corps de la pince, `32` came | en option | 60 % | servo SG90 |
| `33` boîtier de pièce, `34` son couvercle | en option | 40 % | second SCD41 |
| `24` bras | en option | 40 % | **un seul** : grand angle 120° (206 mm) ou standard 66° (353 mm) |
| `25` platine | avec le bras | 40 % | |
| `26` boîtier, `27` couvercle | 1 chacun | 40 % | sans caméra, visse `27` au mur par ses 4 trous centraux |

**Avant d'imprimer `16c`**, mesure l'interrupteur à flotteur reçu et reporte les valeurs en tête de `cad/src/piege_flotteur_inox.py` :

1. hauteur de montée où le contact change, puis hauteur de la butée haute. Le joint doit fermer **entre les deux** ;
2. diamètre du flotteur au-dessus de la collerette, hauteur, diamètre de la tige, distance entre le bout de la tige et le bas du flotteur.

Puis lance `python cad/src/build.py --check`. Si la détection se fait pile à la butée, il faudra une lèvre souple en silicone à la place du joint.

`TUBE_LEN` (300 mm) dans `reacteur_co2.py` sert à l'assemblage et à la hauteur de la caméra : mets la longueur réelle avant d'imprimer le bras `24`.

## 3. À acheter

| Élément | Qté |
|---|---|
| Tube acrylique Ø 150/145 mm, tuyau 9/12 | – |
| Joints EPDM : 155 × 4 / 105 × 3 / 27 × 3 / 8 × 1,5 | 1 de chaque |
| Joints EPDM 22 × 2,5 | 8 |
| Joints EPDM 10 × 2,5 | 18 |
| M5 × 25 tête hexagonale + rondelles + écrous papillon, inox A4 (couvercle) | 8 |
| M5 × 25 + écrous (collier), M5 × 20 + écrous (clip `20` sur `21`, clip `28` sur `22`) | 2 + 4 |
| M4 × 25 + écrous (bras), M4 × 35 + écrou (charnière) | 2 + 1 |
| M3 × 12 (couvercle du boîtier), M3 × 12 + écrous (platine) | 4 + 4 |
| Vis Ø 4,5 à 5, tête de 10 mm maximum, et chevilles | 8 |
| Interrupteur à flotteur inox M10 × 1,5, 75 mm, flotteur à collerette 28 × 28 (316 de préférence) | 1 |
| Freenove ESP32-S3 WROOM CAM (objectif 120° conseillé ; la même carte sert sans caméra) | 1 |
| Alimentation 5 V, 2 A | 1 |
| Capteur SDP810-500Pa, tube PTFE 4 mm, silicone 4/6 | 1 |
| Ruban LED blanc 5 V, MOSFET ou relais | 1 |
| Plaque transparente 25 × 25 mm (fenêtre de la caméra) | 1 |
| **Option CO₂** : capteur SCD41 sur carte de 13,65 × 21,85 mm | 1 ou 2 |
| avec le premier : disque de membrane PTFE hydrophobe Ø 13,5 mm, feuille silicone de 1 mm, M3 × 10 autotaraudeuses | 1 / 1 / 4 |
| avec les deux : module TCA9548A | 1 |
| **Option vanne** : servo SG90, tuyau **silicone** 9/12 (environ 1 m) | 1 |
| Mousse filtrante à grosses cellules, époxy bi-composant, graisse silicone, téflon, robinet d'air à pointeau | – |

## 4. Montage

1. **Réacteur.** Colle la base et la collerette sur le tube à l'époxy, sans acétone ni cyanoacrylate. Place les vis M5 dans la collerette avant de coller. Pose la grille basse et une mousse.
2. **Raccords.** Deux joints 10 × 2,5 graissés par fiche, par capuchon et sur la vis de purge ; un joint 22 × 2,5 sous chaque pièce vissée. Pour verrouiller : pousser, tourner de 50° dans le sens horaire, relâcher. Teste chaque raccord sous l'eau en soufflant.
3. **Mur.** Depuis le dessus de la console : vis de la console à +23 et −118 mm, **clip bas à 130 mm**, clip haut à « longueur du tube − 5 mm ».
4. **Piège à eau.** Visse l'interrupteur dans la tête avec du téflon. Joint 27 × 3 sur la collerette du flotteur, joint 8 × 1,5 sur la tige sous la butée (coupé puis recollé si le flotteur ne s'enlève pas). Disque de mousse Ø 100 × 10 mm percé à 40 mm, le trou décalé de 4 mm.
5. **Collier.** `21` et `22` se posent sur la base du réacteur. Le clip `20` se visse sur `21` ; le rebord de la cuve repose dessus. Mets les écrous dans leurs logements, côté tube, **avant** de poser le collier.
   **Silencieux de l'écumeur** : le clip `28` se visse sur `22`, du côté opposé au piège. Le silencieux se pose sur la collerette du clip, tuyau vers le bas. Ordre de montage : silencieux → robinet ou pince → embout `07` du bloc `29`. Le réglage doit être après le silencieux, sinon son sifflement s'entend.
6. **Bloc de sortie.** Visse `29` sur le couvercle avec un joint 22 × 2,5, puis la prise `10` au-dessus et l'embout `07` sur le côté. Si l'embout ne tombe pas du côté du silencieux, tourne le couvercle : il se pose dans 8 positions.
   **SCD41** : colle la membrane PTFE au fond de la poche, sans déborder sur la fenêtre. Pose la carte, capteur contre la membrane et vers le bas. Fais passer les 4 fils par le trou de `30`, étanche-le au silicone, puis visse le couvercle sur sa feuille de silicone, avec un peu de mousse derrière la carte.
7. **Pince à servo.** Glisse le servo par-dessous dans `31` et visse-le (trous à 27,3 mm). Enfile le tuyau silicone dans les deux trous. **Avant de poser la came**, mets la vanne à 100 % (mode manuel) : emboîte alors `32` avec son côté le plus bas face au tuyau, et bloque-la avec la petite vis du servo. À 0 %, elle doit écraser le tuyau ; si elle part dans l'autre sens, inverse le servo dans les réglages. Fixe la pince au mur, tuyau vertical, à côté du silencieux. Une goutte de graisse silicone sur la came réduit l'effort.
8. **Boîtier de pièce.** SCD41 dans `33`, capteur vers le couvercle, à hauteur d'homme, loin d'une fenêtre et hors du meuble.
9. **Test.** Remplis la cuve d'eau : le contact doit changer, puis la sortie se fermer. Ne compte pas sur cette sécurité sans l'avoir essayée.

![Clip du silencieux](../img/silencieux_clip.png)

![Bloc de sortie, pince ouverte puis fermée](../img/air_neuf.png)

![Coupe du piège](../img/piege_coupe.png)

![Coupe du réacteur](../img/reacteur_coupe.png)

![Raccords et support mural](../img/raccords_support.png)

### Où va chaque joint

| Joint | Emplacement | Qté |
|---|---|---|
| 155 × 4 | gorge du couvercle `03`, contre la collerette `02` | 1 |
| 105 × 3 | gorge de la tête `16c`, contre le bord de la cuve | 1 |
| 27 × 3 / 8 × 1,5 | collerette du flotteur / tige du flotteur | 1 + 1 |
| 22 × 2,5 | sous chaque pièce vissée : `10` ×4, `07`, `08`, `23`, `29` | 8 |
| 10 × 2,5 | deux par fiche `12`, par capuchon `13` et sur la vis de purge `19` | 18 |

![Raccord rapide en coupe, avant et après verrouillage](../img/raccord_coupe.png)

Le joint du couvercle est le plus important : l'écumeur aspire par le haut, une fuite y ferait entrer de l'air qui n'est pas passé par la chaux. À chaque remplissage, essuie les grains sur la collerette, graisse le joint à la graisse silicone, puis serre les papillons en croix, à la main.

## 5. Câblage

| Élément | Broches de la carte |
|---|---|
| Interrupteur à flotteur | GPIO14 et GND |
| SDP810 (3,3 V) | SDA GPIO41, SCL GPIO42, 3V3, GND |
| SCD41 **seul** (3,3 V) | mêmes fils que le SDP810 |
| **Deux** SCD41 | TCA9548A sur les fils du SDP810 ; canal 0 : après la chaux, canal 1 : pièce |
| Servo SG90 | orange GPIO47, rouge 5 V, marron GND |
| Grille du MOSFET ou entrée du relais | GPIO21 |
| Ruban LED | 5 V à travers le MOSFET ou le relais, jamais directement sur une broche |

Les deux SCD41 ont la même adresse, impossible à changer : d'où le TCA9548A. Pour le boîtier de pièce, prends un câble blindé de 2 m au plus. Le servo se branche sur l'alimentation 5 V, pas sur la broche 5 V de la carte.

Bloc débit : la prise du **bas** (côté tête) va sur l'entrée **+** du capteur, celle du haut (au col) sur **−**. Les tubes montent vers le capteur, pour que l'eau n'y descende pas.

## 6. Firmware : deux versions au choix

| | MQTT | ESPHome |
|---|---|---|
| Réglages et étalonnage | page web de l'appareil | carte Lovelace |
| Fonctionne sans Home Assistant | oui | mesures et alertes locales, sans interface |
| Exposition de la caméra | réglage automatique | à la main |
| Carte Lovelace | oui, l'étalonnage ouvre la page | oui, complète |

### MQTT

```
pip install platformio
pio run -d mqtt -t upload
```

Au premier démarrage, connecte-toi au réseau Wi-Fi `Scrubber-xxxx` : la page s'ouvre (sinon `http://192.168.4.1`). Choisis ton réseau, puis l'adresse du broker. Les entités apparaissent seules dans Home Assistant. Ensuite, la page est à `http://scrubber-xxxxxx.local`.

Dans **Réglages → Options**, coche ce qui est monté : caméra, SCD41, vanne.

Mets un mot de passe sur la page si ton réseau est partagé. Les mots de passe sont gardés en clair dans la mémoire de l'ESP32, comme sur la plupart de ces appareils.

![Page web](../img/web_fr.png)

### ESPHome

Copie `esphome/scrubber.yaml` avec tes autres appareils. Il va chercher le composant dans le dépôt GitHub, qui doit donc être en ligne. Depuis un clone local : `esphome run esphome/scrubber-local.yaml`.

Les options sont des fichiers à activer dans la liste `files` : `camera.yaml`, `co2_outlet.yaml` (un SCD41) **ou** `co2_both.yaml` (deux), `valve.yaml`.

### Carte Lovelace

Copie `lovelace/co2-scrubber-card.js` dans `/config/www/`, ajoute la ressource `/local/co2-scrubber-card.js` (module JavaScript), puis la carte « CO2 scrubber » et choisis l'appareil.

![Carte](../img/card_fr.png)

### pH de la vanne

N'importe quel capteur de pH de Home Assistant convient, par exemple la sonde ReefSense d'un ReefControl.

- **ESPHome** : mets son entité dans `ph_entity`.
- **MQTT** : importe `homeassistant/blueprints/scrubber_ph.yaml`, qui envoie le pH toutes les 5 minutes, et choisis l'entité « Tank pH » de l'appareil.

La vanne reste fermée jusqu'au **pH maximum** (8,30), puis s'ouvre peu à peu et l'est complètement à « maximum + plage » (8,40). **Sans pH pendant 20 minutes, elle s'ouvre.** Quand elle s'ouvre, le débit recyclé baisse : règle le débit minimum avec la vanne ouverte.

### Alertes dans Home Assistant

Le blueprint `homeassistant/blueprints/scrubber_alerts.yaml` envoie une notification dans trois cas : piège à eau à vider, débit d'air insuffisant, chaux à remplacer. Importe-le avec le bouton ci-dessous (ou copie-le dans `/config/blueprints/automation/elwinmage/`), crée l'automatisation, puis choisis les entités et l'action de notification avec les variables `title` et `message`.

[![Importer le blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/homeassistant/blueprints/scrubber_alerts.yaml)

Délais réels : l'alerte de débit attend 60 secondes, et celle du piège s'efface après 5 minutes de débit normal.

## 7. Étalonnage

1. **Cadrer** la chaux : à l'intérieur des bords du tube, bas du tube en bas.
2. **Exposition**, avec de la chaux neuve et l'éclairage habituel.
3. **Chaux neuve** : choisis le changement de couleur de ta chaux, puis valide. **À refaire à chaque remplissage.**
4. **Chaux usée** : une seule fois, quand toute la colonne a changé de couleur. Avant cela, le pourcentage est approximatif.
5. **Débit** : écumeur arrêté depuis 20 s, fais le zéro. Si tu as un débitmètre, saisis sa valeur.
6. **Flotteur** : soulève-le à la main. Si l'état est inversé, change « Inverser le contact » (MQTT) ou `contact_inverted` (ESPHome).

7. **SCD41 après la chaux** : rien à apprendre. L'alerte part quand plus de 50 % du CO₂ de la pièce traverse la chaux pendant 30 minutes, écumeur en marche. Ajuste ce seuil après ton premier remplacement.

Les étapes 1 à 4 ne concernent que la caméra.

### Ce que veut dire le pourcentage

**CO₂ qui traverse** : CO₂ après la chaux comparé à celui de la pièce. Il reste près de 0 tant que la chaux travaille et monte vite à la fin. Sous 400 ppm, le SCD41 est hors de sa plage garantie : lis une tendance, pas une valeur exacte. Son auto-étalonnage est coupé, car il ne voit jamais d'air à 400 ppm.

**Chaux usée**, par la caméra : c'est la part de la hauteur visible qui a changé de couleur. La caméra ne voit que la surface : si l'air passe par un chemin préférentiel au centre, elle ne le montre pas. **Le pH reste le juge.**

L'indicateur peut repâlir après usage. L'appareil garde donc la plus haute valeur atteinte, vue deux fois de suite, jusqu'au remplissage suivant.

## 8. Entretien et pannes

| Signe | À faire |
|---|---|
| « Piège à vider » | Arrête l'écumeur (l'aspiration peut garder le flotteur collé), desserre la purge de 3 tours, vide, resserre. L'alerte s'efface après 5 minutes de débit normal |
| Débit trop faible | Tuyau plié, mousse colmatée, piège fermé, écumeur à nettoyer |
| Photo trop sombre ou brûlée | Éclairage, puis exposition, puis étape 3 |
| Capteur introuvable | Câblage SDA/SCL ; adresse attendue 0x25 |
| CO₂ inconnu | Câblage ; avec deux capteurs, TCA9548A à l'adresse 0x70 |
| CO₂ après la chaux proche de celui de la pièce, chaux neuve | Fuite : couvercle `30`, joints du bloc, couvercle du réacteur |
| La vanne reste ouverte | Pas de pH reçu depuis 20 minutes |
| La caméra ne répond pas | Nappe de la caméra, alimentation 5 V d'au moins 1 A |
