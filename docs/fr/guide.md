# Guide de fabrication et d'utilisation

> Version 0.1.0. **Rien n'a encore été imprimé ni testé sur un vrai appareil.** Les pièces sont contrôlées en CAO, le calcul sur des images de synthèse. La tête du piège (`16c`) est **provisoire** : voir l'étape 2.

## 1. Principe

L'air du godet de l'écumeur repasse dans la chaux sodée au lieu de partir dans la pièce :

`godet → piège à eau → bloc débit → bas du réacteur → chaux → couvercle → aspiration de l'écumeur`

La seconde entrée du réacteur reçoit un peu d'air neuf, réglé par une vanne : plus elle est fermée, plus le pH monte.

### Sécurité

- **Ne ferme jamais complètement l'air neuf** : la boucle doit renouveler l'oxygène.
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
| `07` embout 9/12 ou `09` prise d'air Ø 4 | 1 | 100 % | entrée d'air neuf (`06` : tuyau 12 mm intérieur) |
| `08` bouchon | en option | 100 % | ferme un port inutilisé |
| `10` prise vissée | 4 | 100 % + bordure | réacteur ×2, piège ×1, bloc débit ×1 |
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
| `23` bloc débit | 1 | 100 % | |
| `24` bras | 1 | 40 % | **un seul** : grand angle 120° (206 mm) ou standard 66° (353 mm) |
| `25` platine, `26` boîtier, `27` couvercle | 1 chacune | 40 % | |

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
| Joints EPDM 22 × 2,5 | 6 |
| Joints EPDM 10 × 2,5 | 18 |
| M5 × 25 tête hexagonale + rondelles + écrous papillon, inox A4 (couvercle) | 8 |
| M5 × 25 + écrous (collier), M5 × 20 + écrous (clip `20` sur `21`) | 2 + 2 |
| M4 × 25 + écrous (bras), M4 × 35 + écrou (charnière) | 2 + 1 |
| M3 × 12 (couvercle du boîtier), M3 × 12 + écrous (platine) | 4 + 4 |
| Vis Ø 4,5 à 5, tête de 10 mm maximum, et chevilles | 8 |
| Interrupteur à flotteur inox M10 × 1,5, 75 mm, flotteur à collerette 28 × 28 (316 de préférence) | 1 |
| Freenove ESP32-S3 WROOM CAM (objectif 120° conseillé) | 1 |
| Capteur SDP810-500Pa, tube PTFE 4 mm, silicone 4/6 | 1 |
| Ruban LED blanc 5 V, MOSFET ou relais | 1 |
| Plaque transparente 25 × 25 mm (fenêtre de la caméra) | 1 |
| Mousse filtrante à grosses cellules, époxy bi-composant, graisse silicone, téflon, vanne d'air | – |

## 4. Montage

1. **Réacteur.** Colle la base et la collerette sur le tube à l'époxy, sans acétone ni cyanoacrylate. Place les vis M5 dans la collerette avant de coller. Pose la grille basse et une mousse.
2. **Raccords.** Deux joints 10 × 2,5 graissés par fiche, par capuchon et sur la vis de purge ; un joint 22 × 2,5 sous chaque pièce vissée. Pour verrouiller : pousser, tourner de 50° dans le sens horaire, relâcher. Teste chaque raccord sous l'eau en soufflant.
3. **Mur.** Depuis le dessus de la console : vis de la console à +23 et −118 mm, **clip bas à 130 mm**, clip haut à « longueur du tube − 5 mm ».
4. **Piège à eau.** Visse l'interrupteur dans la tête avec du téflon. Joint 27 × 3 sur la collerette du flotteur, joint 8 × 1,5 sur la tige sous la butée (coupé puis recollé si le flotteur ne s'enlève pas). Disque de mousse Ø 100 × 10 mm percé à 40 mm, le trou décalé de 4 mm.
5. **Collier.** `21` et `22` se posent sur la base du réacteur. Le clip `20` se visse sur `21` ; le rebord de la cuve repose dessus.
6. **Test.** Remplis la cuve d'eau : le contact doit changer, puis la sortie se fermer. Ne compte pas sur cette sécurité sans l'avoir essayée.

![Coupe du piège](../img/piege_coupe.png)

![Coupe du réacteur](../img/reacteur_coupe.png)

![Raccords et support mural](../img/raccords_support.png)

## 5. Câblage

| Élément | Broches de la carte |
|---|---|
| Interrupteur à flotteur | GPIO14 et GND |
| SDP810 (3,3 V) | SDA GPIO41, SCL GPIO42, 3V3, GND |
| Grille du MOSFET ou entrée du relais | GPIO21 |
| Ruban LED | 5 V à travers le MOSFET ou le relais, jamais directement sur une broche |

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

Mets un mot de passe sur la page si ton réseau est partagé. Les mots de passe sont gardés en clair dans la mémoire de l'ESP32, comme sur la plupart de ces appareils.

![Page web](../img/web_fr.png)

### ESPHome

Copie `esphome/scrubber.yaml` avec tes autres appareils. Il va chercher le composant dans le dépôt GitHub, qui doit donc être en ligne. Depuis un clone local : `esphome run esphome/scrubber-local.yaml`.

### Carte Lovelace

Copie `lovelace/co2-scrubber-card.js` dans `/config/www/`, ajoute la ressource `/local/co2-scrubber-card.js` (module JavaScript), puis la carte « CO2 scrubber » et choisis l'appareil.

![Carte](../img/card_fr.png)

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

### Ce que veut dire le pourcentage

C'est la part de la hauteur visible qui a changé de couleur. La caméra ne voit que la surface : si l'air passe par un chemin préférentiel au centre, elle ne le montre pas. **Le pH reste le juge.**

L'indicateur peut repâlir après usage. L'appareil garde donc la plus haute valeur atteinte, vue deux fois de suite, jusqu'au remplissage suivant.

## 8. Entretien et pannes

| Signe | À faire |
|---|---|
| « Piège à vider » | Arrête l'écumeur (l'aspiration peut garder le flotteur collé), desserre la purge de 3 tours, vide, resserre. L'alerte s'efface après 5 minutes de débit normal |
| Débit trop faible | Tuyau plié, mousse colmatée, piège fermé, écumeur à nettoyer |
| Photo trop sombre ou brûlée | Éclairage, puis exposition, puis étape 3 |
| Capteur introuvable | Câblage SDA/SCL ; adresse attendue 0x25 |
| La caméra ne répond pas | Nappe de la caméra, alimentation 5 V d'au moins 1 A |
