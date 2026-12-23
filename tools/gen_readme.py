#!/usr/bin/env python3
"""Generate README.md and doc/<lang>/README.<lang>.md, in the ReefTech format.

    python3 tools/gen_readme.py            # write the eight files
    python3 tools/gen_readme.py --check    # fail if one of them is not up to date

Edit the texts here, never the generated files. The "Related projects" block
between the ecosystem markers is kept as it is: it belongs to
reeftank/scripts/gen_ecosystem.py.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = "reef-co2-scrubber"
GH = f"https://github.com/Elwinmage/{REPO}"
RAW = f"https://raw.githubusercontent.com/Elwinmage/{REPO}/main"
FLAGS = ["en", "fr", "de", "es", "it", "nl", "pl", "pt"]
START, END = "<!-- ecosystem:start -->", "<!-- ecosystem:end -->"
IMPORT = ("[![{alt}](https://my.home-assistant.io/badges/blueprint_import.svg)]"
          "(https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=" + RAW + "/homeassistant/blueprints/scrubber_alerts.yaml)")

T = {
    "en": {
        "part": "Part of the [**ReefTech Project Ecosystem**]", "site": "en/",
        "elwin": "ReefTech is the aquarium side of [**ElwinTech**]({site}) — the whole house in Home Assistant, with its animated 3D view.",
        "langs": "Supported Languages",
        "intro": "A 3D-printed **recirculating CO₂ scrubber** (soda lime) that raises the pH of a reef tank, with its water trap and its monitoring in Home Assistant: **soda lime usage** seen by a camera, **air flow** and **trap level**.",
        "alt": "Parts, assembly, 360° view and the three alerts in Home Assistant",
        "caption": "Drawn from the CAD model, with the real card and example values.",
        "status": "Status: first version, **not built yet**. CAD checks, computer tests and builds pass; nothing has been printed or has run on real hardware. The trap head `16c` waits for the measurements of the real float switch.",
        "guide": "📖 **Build and user guide: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "How it works",
        "how_t": "The air of the skimmer cup goes back through the soda lime instead of being released in the room, then returns to the air intake of the skimmer. A valve lets some fresh air in: the more it is closed, the higher the pH. **Never close it completely**: the loop must renew its oxygen.",
        "feat": "Features",
        "feats": [
            "**Reactor** on a clear 150/145 mm tube: glued base, removable lid with O-rings to change the soda lime.",
            "**Quick connectors** for 9/12 mm hose, printed, sealed by O-rings, and **wall mount** with horseshoe clips.",
            "**Water trap** beside the reactor: the float switch warns, then closes the outlet; a drain screw empties it.",
            "**Camera box** (ESP32-S3) that estimates how much soda lime is used from its colour, and an air flow sensor.",
            "**Two firmwares**: MQTT with a local calibration page, or ESPHome. The Lovelace card works with both.",
            "**Options**: camera, SCD41 CO₂ sensor after the soda lime, or both; a second SCD41 in the room; a servo pinch valve that meters the fresh air from the pH of the tank.",
        ],
        "alerts": "The three alerts",
        "alerts_t": "One blueprint sends a notification when the **water trap** must be emptied, when the **air flow** is too low and when the **soda lime** must be replaced.",
        "import": "Import the blueprint",
        "card": "Lovelace card", "page": "Page of the MQTT firmware",
        "repo": "What is in this repository", "folder": "Folder", "content": "Content",
        "rows": ["CadQuery sources, STL and STEP (FreeCAD opens the STEP files)", "Standalone firmware: local web page for settings and calibration, MQTT with Home Assistant discovery", "ESPHome component and configuration", "Home Assistant card, for both firmwares", "Blueprint of the three alerts", "Guide (en, fr) and its pictures", "Host tests, card test, fake device to work on the web page, video and README generators"],
        "dev": "Development",
        "cmd": ["shared analysis, on a computer", "parts, export, collisions", "MQTT firmware", "needs esphome/secrets.yaml", "card, in Chromium", "web page without hardware", "the video, about 15 minutes", "the eight READMEs"],
        "shared": "Both firmwares share `scrubber_core`: the analysis is written and tested once.",
        "lic": "License", "lic_t": "MIT, see [LICENSE](LICENSE).",
    },
    "fr": {
        "part": "Fait partie de l'[**écosystème ReefTech**]", "site": "",
        "elwin": "ReefTech est le pôle aquarium d'[**ElwinTech**]({site}) — toute la maison dans Home Assistant, avec sa vue 3D animée.",
        "langs": "Langues disponibles",
        "intro": "Un **réacteur à chaux sodée en circuit fermé** (épurateur de CO₂), imprimé en 3D, pour remonter le pH d'un récifal, avec son piège à eau et sa surveillance dans Home Assistant : **usure de la chaux** vue par caméra, **débit d'air** et **niveau du piège**.",
        "alt": "Pièces, montage, vue à 360° et les trois alertes dans Home Assistant",
        "caption": "Images de synthèse tirées de la CAO, avec la vraie carte et des valeurs d'exemple.",
        "status": "État : première version, **pas encore fabriquée**. Les contrôles CAO, les tests sur ordinateur et les compilations passent ; rien n'a été imprimé ni n'a tourné sur du vrai matériel. La tête du piège `16c` attend les mesures du vrai flotteur.",
        "guide": "📖 **Guide de fabrication et d'utilisation : [français](docs/fr/guide.md) · [English](docs/en/guide.md)**",
        "how": "Principe",
        "how_t": "L'air du godet de l'écumeur repasse dans la chaux sodée au lieu de partir dans la pièce, puis revient à l'aspiration de l'écumeur. Une vanne laisse entrer un peu d'air neuf : plus elle est fermée, plus le pH monte. **Ne jamais la fermer complètement** : la boucle doit renouveler son oxygène.",
        "feat": "Fonctionnalités",
        "feats": [
            "**Réacteur** sur un tube transparent Ø 150/145 mm : base collée, couvercle démontable à joints toriques pour changer la chaux.",
            "**Raccords rapides** pour tuyau 9/12 mm, imprimés, étanches par joints toriques, et **fixation murale** par clips en fer à cheval.",
            "**Piège à eau** à côté du réacteur : l'interrupteur à flotteur prévient, puis bouche la sortie ; une vis de purge le vide.",
            "**Boîtier caméra** (ESP32-S3) qui estime l'usure de la chaux d'après sa couleur, et capteur de débit d'air.",
            "**Deux firmwares** : MQTT avec page d'étalonnage locale, ou ESPHome. La carte Lovelace marche avec les deux.",
            "**Options** : caméra, capteur de CO₂ SCD41 après la chaux, ou les deux ; un second SCD41 dans la pièce ; une pince à servo qui dose l'air neuf d'après le pH du bac.",
        ],
        "alerts": "Les trois alertes",
        "alerts_t": "Un seul blueprint envoie une notification quand le **piège à eau** est à vider, quand le **débit d'air** est insuffisant et quand la **chaux** est à remplacer.",
        "import": "Importer le blueprint",
        "card": "Carte Lovelace", "page": "Page du firmware MQTT",
        "repo": "Contenu du dépôt", "folder": "Dossier", "content": "Contenu",
        "rows": ["Sources CadQuery, STL et STEP (FreeCAD ouvre les STEP)", "Firmware autonome : page web locale pour les réglages et l'étalonnage, MQTT avec découverte Home Assistant", "Composant et configuration ESPHome", "Carte Home Assistant, pour les deux firmwares", "Blueprint des trois alertes", "Guide (en, fr) et ses images", "Tests sur ordinateur, test de la carte, faux appareil pour travailler la page web, générateurs de la vidéo et des README"],
        "dev": "Développement",
        "cmd": ["analyse commune, sur ordinateur", "pièces, export, collisions", "firmware MQTT", "demande esphome/secrets.yaml", "carte, dans Chromium", "page web sans matériel", "la vidéo, environ 15 minutes", "les huit README"],
        "shared": "Les deux firmwares partagent `scrubber_core` : l'analyse est écrite et testée une seule fois.",
        "lic": "Licence", "lic_t": "MIT, voir [LICENSE](LICENSE).",
    },
    "de": {
        "part": "Teil des [**ReefTech Project Ecosystem**]", "site": "de/",
        "elwin": "ReefTech ist der Aquarium-Bereich von [**ElwinTech**]({site}) — das ganze Haus in Home Assistant, mit seiner animierten 3D-Ansicht.",
        "langs": "Verfügbare Sprachen",
        "intro": "Ein 3D-gedruckter **CO₂-Absorber im geschlossenen Kreislauf** (Atemkalk), der den pH-Wert eines Riffaquariums anhebt, mit Wasserabscheider und Überwachung in Home Assistant: **Verbrauch des Atemkalks** per Kamera, **Luftdurchfluss** und **Füllstand des Abscheiders**.",
        "alt": "Teile, Montage, 360°-Ansicht und die drei Warnungen in Home Assistant",
        "caption": "Aus dem CAD-Modell gerendert, mit der echten Karte und Beispielwerten.",
        "status": "Stand: erste Version, **noch nicht gebaut**. CAD-Prüfungen, Tests am Computer und Kompilierung laufen durch; nichts wurde gedruckt oder auf echter Hardware betrieben. Der Kopf des Abscheiders `16c` wartet auf die Maße des echten Schwimmerschalters.",
        "guide": "📖 **Bau- und Bedienungsanleitung: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Funktionsweise",
        "how_t": "Die Luft aus dem Abschäumertopf strömt erneut durch den Atemkalk, statt in den Raum zu entweichen, und gelangt dann zurück zum Lufteinlass des Abschäumers. Ein Ventil lässt etwas Frischluft ein: Je weiter es geschlossen ist, desto höher steigt der pH-Wert. **Schließen Sie es nie ganz**: Der Kreislauf muss seinen Sauerstoff erneuern.",
        "feat": "Funktionen",
        "feats": [
            "**Reaktor** auf einem klaren Rohr Ø 150/145 mm: geklebter Boden, abnehmbarer Deckel mit O-Ringen zum Wechseln des Atemkalks.",
            "**Schnellkupplungen** für Schlauch 9/12 mm, gedruckt und mit O-Ringen abgedichtet, dazu eine **Wandhalterung** mit Hufeisenklammern.",
            "**Wasserabscheider** neben dem Reaktor: Der Schwimmerschalter warnt und verschließt dann den Auslass; eine Ablassschraube leert ihn.",
            "**Kameragehäuse** (ESP32-S3), das den Verbrauch des Atemkalks anhand der Farbe schätzt, und ein Sensor für den Luftdurchfluss.",
            "**Zwei Firmwares**: MQTT mit lokaler Kalibrierseite oder ESPHome. Die Lovelace-Karte funktioniert mit beiden.",
            "**Optionen**: Kamera, CO₂-Sensor SCD41 hinter dem Atemkalk oder beides; ein zweiter SCD41 im Raum; ein Servo-Quetschventil, das die Frischluft nach dem pH-Wert des Beckens dosiert.",
        ],
        "alerts": "Die drei Warnungen",
        "alerts_t": "Ein Blueprint sendet eine Benachrichtigung, wenn der **Wasserabscheider** geleert werden muss, wenn der **Luftdurchfluss** zu gering ist und wenn der **Atemkalk** ersetzt werden muss.",
        "import": "Blueprint importieren",
        "card": "Lovelace-Karte", "page": "Seite der MQTT-Firmware",
        "repo": "Inhalt des Repositorys", "folder": "Ordner", "content": "Inhalt",
        "rows": ["CadQuery-Quellen, STL und STEP (FreeCAD öffnet die STEP-Dateien)", "Eigenständige Firmware: lokale Webseite für Einstellungen und Kalibrierung, MQTT mit Home-Assistant-Erkennung", "ESPHome-Komponente und -Konfiguration", "Home-Assistant-Karte für beide Firmwares", "Blueprint der drei Warnungen", "Anleitung (en, fr) und ihre Bilder", "Tests am Computer, Test der Karte, simuliertes Gerät für die Webseite, Generatoren für Video und READMEs"],
        "dev": "Entwicklung",
        "cmd": ["gemeinsame Auswertung, am Computer", "Teile, Export, Kollisionen", "MQTT-Firmware", "benötigt esphome/secrets.yaml", "Karte, in Chromium", "Webseite ohne Hardware", "das Video, etwa 15 Minuten", "die acht READMEs"],
        "shared": "Beide Firmwares teilen sich `scrubber_core`: Die Auswertung wird nur einmal geschrieben und getestet.",
        "lic": "Lizenz", "lic_t": "MIT, siehe [LICENSE](LICENSE).",
    },
    "es": {
        "part": "Parte del [**ecosistema ReefTech**]", "site": "es/",
        "elwin": "ReefTech es la parte de acuario de [**ElwinTech**]({site}) — toda la casa en Home Assistant, con su vista 3D animada.",
        "langs": "Idiomas disponibles",
        "intro": "Un **depurador de CO₂ en circuito cerrado** (cal sodada), impreso en 3D, que sube el pH de un acuario de arrecife, con su trampa de agua y su supervisión en Home Assistant: **consumo de la cal** visto por una cámara, **caudal de aire** y **nivel de la trampa**.",
        "alt": "Piezas, montaje, vista de 360° y las tres alertas en Home Assistant",
        "caption": "Imágenes generadas a partir del modelo CAD, con la tarjeta real y valores de ejemplo.",
        "status": "Estado: primera versión, **aún sin fabricar**. Las comprobaciones CAD, las pruebas en ordenador y las compilaciones pasan; nada se ha impreso ni ha funcionado en hardware real. La cabeza de la trampa `16c` espera las medidas del flotador real.",
        "guide": "📖 **Guía de fabricación y uso: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Cómo funciona",
        "how_t": "El aire del vaso del skimmer vuelve a pasar por la cal sodada en lugar de salir a la habitación, y regresa a la toma de aire del skimmer. Una válvula deja entrar un poco de aire fresco: cuanto más cerrada está, más sube el pH. **No la cierre nunca del todo**: el circuito debe renovar su oxígeno.",
        "feat": "Características",
        "feats": [
            "**Reactor** sobre un tubo transparente de Ø 150/145 mm: base pegada y tapa desmontable con juntas tóricas para cambiar la cal.",
            "**Conexiones rápidas** para tubo de 9/12 mm, impresas y estancas con juntas tóricas, y **soporte de pared** con clips en forma de herradura.",
            "**Trampa de agua** junto al reactor: el interruptor de flotador avisa y después cierra la salida; un tornillo de purga la vacía.",
            "**Caja de cámara** (ESP32-S3) que estima el consumo de la cal por su color, y sensor de caudal de aire.",
            "**Dos firmwares**: MQTT con página de calibración local, o ESPHome. La tarjeta Lovelace funciona con ambos.",
            "**Opciones**: cámara, sensor de CO₂ SCD41 después de la cal, o ambos; un segundo SCD41 en la habitación; una válvula de pinza con servo que dosifica el aire fresco según el pH del acuario.",
        ],
        "alerts": "Las tres alertas",
        "alerts_t": "Un solo blueprint envía una notificación cuando hay que vaciar la **trampa de agua**, cuando el **caudal de aire** es insuficiente y cuando hay que cambiar la **cal**.",
        "import": "Importar el blueprint",
        "card": "Tarjeta Lovelace", "page": "Página del firmware MQTT",
        "repo": "Contenido del repositorio", "folder": "Carpeta", "content": "Contenido",
        "rows": ["Fuentes CadQuery, STL y STEP (FreeCAD abre los STEP)", "Firmware autónomo: página web local para los ajustes y la calibración, MQTT con descubrimiento de Home Assistant", "Componente y configuración ESPHome", "Tarjeta de Home Assistant, para ambos firmwares", "Blueprint de las tres alertas", "Guía (en, fr) y sus imágenes", "Pruebas en ordenador, prueba de la tarjeta, dispositivo simulado para trabajar en la página web, generadores del vídeo y de los README"],
        "dev": "Desarrollo",
        "cmd": ["análisis común, en el ordenador", "piezas, exportación, colisiones", "firmware MQTT", "necesita esphome/secrets.yaml", "tarjeta, en Chromium", "página web sin hardware", "el vídeo, unos 15 minutos", "los ocho README"],
        "shared": "Ambos firmwares comparten `scrubber_core`: el análisis se escribe y se prueba una sola vez.",
        "lic": "Licencia", "lic_t": "MIT, véase [LICENSE](LICENSE).",
    },
    "it": {
        "part": "Parte dell'[**ecosistema ReefTech**]", "site": "it/",
        "elwin": "ReefTech è il polo acquario di [**ElwinTech**]({site}) — tutta la casa in Home Assistant, con la sua vista 3D animata.",
        "langs": "Lingue disponibili",
        "intro": "Uno **scrubber di CO₂ a circuito chiuso** (calce sodata), stampato in 3D, che alza il pH di un acquario di barriera, con la sua trappola per l'acqua e il monitoraggio in Home Assistant: **consumo della calce** visto da una telecamera, **portata d'aria** e **livello della trappola**.",
        "alt": "Pezzi, montaggio, vista a 360° e i tre avvisi in Home Assistant",
        "caption": "Immagini generate dal modello CAD, con la scheda reale e valori di esempio.",
        "status": "Stato: prima versione, **non ancora costruita**. I controlli CAD, i test al computer e le compilazioni passano; nulla è stato stampato né ha funzionato su hardware reale. La testa della trappola `16c` attende le misure del galleggiante reale.",
        "guide": "📖 **Guida alla costruzione e all'uso: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Come funziona",
        "how_t": "L'aria del bicchiere dello schiumatoio ripassa nella calce sodata invece di uscire nella stanza, poi torna alla presa d'aria dello schiumatoio. Una valvola lascia entrare un po' di aria fresca: più è chiusa, più il pH sale. **Non chiudetela mai del tutto**: il circuito deve rinnovare l'ossigeno.",
        "feat": "Funzionalità",
        "feats": [
            "**Reattore** su un tubo trasparente Ø 150/145 mm: base incollata, coperchio smontabile con O-ring per cambiare la calce.",
            "**Raccordi rapidi** per tubo 9/12 mm, stampati e a tenuta con O-ring, e **supporto a parete** con clip a ferro di cavallo.",
            "**Trappola per l'acqua** accanto al reattore: l'interruttore a galleggiante avvisa, poi chiude l'uscita; una vite di scarico la svuota.",
            "**Scatola della telecamera** (ESP32-S3) che stima il consumo della calce dal colore, e sensore di portata d'aria.",
            "**Due firmware**: MQTT con pagina di calibrazione locale, oppure ESPHome. La scheda Lovelace funziona con entrambi.",
            "**Opzioni**: telecamera, sensore di CO₂ SCD41 dopo la calce, o entrambi; un secondo SCD41 nella stanza; una valvola a pinza con servo che dosa l'aria fresca in base al pH della vasca.",
        ],
        "alerts": "I tre avvisi",
        "alerts_t": "Un solo blueprint invia una notifica quando la **trappola per l'acqua** va svuotata, quando la **portata d'aria** è insufficiente e quando la **calce** va sostituita.",
        "import": "Importa il blueprint",
        "card": "Scheda Lovelace", "page": "Pagina del firmware MQTT",
        "repo": "Contenuto del repository", "folder": "Cartella", "content": "Contenuto",
        "rows": ["Sorgenti CadQuery, STL e STEP (FreeCAD apre gli STEP)", "Firmware autonomo: pagina web locale per impostazioni e calibrazione, MQTT con rilevamento di Home Assistant", "Componente e configurazione ESPHome", "Scheda Home Assistant, per entrambi i firmware", "Blueprint dei tre avvisi", "Guida (en, fr) e le sue immagini", "Test al computer, test della scheda, dispositivo simulato per lavorare sulla pagina web, generatori del video e dei README"],
        "dev": "Sviluppo",
        "cmd": ["analisi comune, al computer", "pezzi, esportazione, collisioni", "firmware MQTT", "richiede esphome/secrets.yaml", "scheda, in Chromium", "pagina web senza hardware", "il video, circa 15 minuti", "gli otto README"],
        "shared": "I due firmware condividono `scrubber_core`: l'analisi è scritta e testata una sola volta.",
        "lic": "Licenza", "lic_t": "MIT, vedi [LICENSE](LICENSE).",
    },
    "nl": {
        "part": "Onderdeel van het [**ReefTech Project Ecosystem**]", "site": "nl/",
        "elwin": "ReefTech is het aquariumdeel van [**ElwinTech**]({site}) — het hele huis in Home Assistant, met zijn geanimeerde 3D-weergave.",
        "langs": "Beschikbare talen",
        "intro": "Een 3D-geprinte **CO₂-scrubber met gesloten kringloop** (sodakalk) die de pH van een rifaquarium verhoogt, met waterafscheider en bewaking in Home Assistant: **verbruik van de sodakalk** gezien door een camera, **luchtdebiet** en **niveau van de afscheider**.",
        "alt": "Onderdelen, montage, 360°-weergave en de drie meldingen in Home Assistant",
        "caption": "Gerenderd vanuit het CAD-model, met de echte kaart en voorbeeldwaarden.",
        "status": "Status: eerste versie, **nog niet gebouwd**. De CAD-controles, de tests op de computer en de compilaties slagen; er is nog niets geprint of op echte hardware gedraaid. De kop van de afscheider `16c` wacht op de maten van de echte vlotterschakelaar.",
        "guide": "📖 **Bouw- en gebruikershandleiding: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Werking",
        "how_t": "De lucht uit de beker van de eiwitafschuimer gaat opnieuw door de sodakalk in plaats van de kamer in, en keert dan terug naar de luchtinlaat van de afschuimer. Een klep laat wat verse lucht binnen: hoe verder hij dicht staat, hoe hoger de pH. **Sluit hem nooit helemaal**: de kringloop moet zijn zuurstof verversen.",
        "feat": "Functies",
        "feats": [
            "**Reactor** op een doorzichtige buis van Ø 150/145 mm: gelijmde bodem, afneembaar deksel met O-ringen om de sodakalk te vervangen.",
            "**Snelkoppelingen** voor slang 9/12 mm, geprint en afgedicht met O-ringen, en een **wandhouder** met hoefijzerclips.",
            "**Waterafscheider** naast de reactor: de vlotterschakelaar waarschuwt en sluit daarna de uitgang; een aftapschroef leegt hem.",
            "**Camerabehuizing** (ESP32-S3) die het verbruik van de sodakalk schat op basis van de kleur, en een luchtdebietsensor.",
            "**Twee firmwares**: MQTT met lokale kalibratiepagina, of ESPHome. De Lovelace-kaart werkt met beide.",
            "**Opties**: camera, CO₂-sensor SCD41 na de sodakalk, of beide; een tweede SCD41 in de kamer; een knijpklep met servo die de verse lucht doseert op basis van de pH van het aquarium.",
        ],
        "alerts": "De drie meldingen",
        "alerts_t": "Eén blueprint stuurt een melding wanneer de **waterafscheider** geleegd moet worden, wanneer het **luchtdebiet** te laag is en wanneer de **sodakalk** vervangen moet worden.",
        "import": "Blueprint importeren",
        "card": "Lovelace-kaart", "page": "Pagina van de MQTT-firmware",
        "repo": "Inhoud van deze repository", "folder": "Map", "content": "Inhoud",
        "rows": ["CadQuery-bronnen, STL en STEP (FreeCAD opent de STEP-bestanden)", "Zelfstandige firmware: lokale webpagina voor instellingen en kalibratie, MQTT met Home Assistant-detectie", "ESPHome-component en -configuratie", "Home Assistant-kaart, voor beide firmwares", "Blueprint van de drie meldingen", "Handleiding (en, fr) en de afbeeldingen", "Tests op de computer, test van de kaart, gesimuleerd apparaat voor de webpagina, generatoren van de video en de README's"],
        "dev": "Ontwikkeling",
        "cmd": ["gedeelde analyse, op de computer", "onderdelen, export, botsingen", "MQTT-firmware", "vereist esphome/secrets.yaml", "kaart, in Chromium", "webpagina zonder hardware", "de video, ongeveer 15 minuten", "de acht README's"],
        "shared": "Beide firmwares delen `scrubber_core`: de analyse wordt maar één keer geschreven en getest.",
        "lic": "Licentie", "lic_t": "MIT, zie [LICENSE](LICENSE).",
    },
    "pl": {
        "part": "Część [**ekosystemu ReefTech**]", "site": "pl/",
        "elwin": "ReefTech to akwarystyczna część [**ElwinTech**]({site}) — cały dom w Home Assistant, z animowanym widokiem 3D.",
        "langs": "Dostępne języki",
        "intro": "Wydrukowany w 3D **pochłaniacz CO₂ w obiegu zamkniętym** (wapno sodowane), który podnosi pH akwarium rafowego, z łapaczem wody i monitoringiem w Home Assistant: **zużycie wapna** widziane przez kamerę, **przepływ powietrza** i **poziom w łapaczu**.",
        "alt": "Części, montaż, widok 360° i trzy alerty w Home Assistant",
        "caption": "Obrazy wygenerowane z modelu CAD, z prawdziwą kartą i przykładowymi wartościami.",
        "status": "Stan: pierwsza wersja, **jeszcze niezbudowana**. Kontrole CAD, testy na komputerze i kompilacje przechodzą; nic nie zostało wydrukowane ani uruchomione na prawdziwym sprzęcie. Głowica łapacza `16c` czeka na wymiary prawdziwego pływaka.",
        "guide": "📖 **Instrukcja budowy i obsługi: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Jak to działa",
        "how_t": "Powietrze z kubka odpieniacza ponownie przechodzi przez wapno sodowane, zamiast uciekać do pokoju, a potem wraca do wlotu powietrza odpieniacza. Zawór wpuszcza trochę świeżego powietrza: im bardziej jest zamknięty, tym wyższe pH. **Nigdy nie zamykaj go całkowicie**: obieg musi odnawiać tlen.",
        "feat": "Funkcje",
        "feats": [
            "**Reaktor** na przezroczystej rurze Ø 150/145 mm: wklejona podstawa i zdejmowana pokrywa z uszczelkami O-ring do wymiany wapna.",
            "**Szybkozłącza** do węża 9/12 mm, drukowane i uszczelnione O-ringami, oraz **uchwyt ścienny** z klipsami w kształcie podkowy.",
            "**Łapacz wody** obok reaktora: wyłącznik pływakowy ostrzega, a potem zamyka wylot; śruba spustowa go opróżnia.",
            "**Obudowa kamery** (ESP32-S3), która szacuje zużycie wapna na podstawie koloru, oraz czujnik przepływu powietrza.",
            "**Dwa firmware'y**: MQTT z lokalną stroną kalibracji albo ESPHome. Karta Lovelace działa z oboma.",
            "**Opcje**: kamera, czujnik CO₂ SCD41 za wapnem albo oba naraz; drugi SCD41 w pokoju; zawór zaciskowy z serwem, który dozuje świeże powietrze według pH akwarium.",
        ],
        "alerts": "Trzy alerty",
        "alerts_t": "Jeden blueprint wysyła powiadomienie, gdy trzeba opróżnić **łapacz wody**, gdy **przepływ powietrza** jest za mały i gdy trzeba wymienić **wapno**.",
        "import": "Importuj blueprint",
        "card": "Karta Lovelace", "page": "Strona firmware'u MQTT",
        "repo": "Zawartość repozytorium", "folder": "Folder", "content": "Zawartość",
        "rows": ["Źródła CadQuery, STL i STEP (FreeCAD otwiera pliki STEP)", "Samodzielny firmware: lokalna strona ustawień i kalibracji, MQTT z wykrywaniem w Home Assistant", "Komponent i konfiguracja ESPHome", "Karta Home Assistant dla obu firmware'ów", "Blueprint trzech alertów", "Instrukcja (en, fr) i jej obrazy", "Testy na komputerze, test karty, symulowane urządzenie do pracy nad stroną, generatory wideo i plików README"],
        "dev": "Rozwój",
        "cmd": ["wspólna analiza, na komputerze", "części, eksport, kolizje", "firmware MQTT", "wymaga esphome/secrets.yaml", "karta, w Chromium", "strona bez sprzętu", "wideo, około 15 minut", "osiem plików README"],
        "shared": "Oba firmware'y korzystają z `scrubber_core`: analiza jest napisana i przetestowana tylko raz.",
        "lic": "Licencja", "lic_t": "MIT, zobacz [LICENSE](LICENSE).",
    },
    "pt": {
        "part": "Parte do [**ecossistema ReefTech**]", "site": "pt/",
        "elwin": "O ReefTech é o polo de aquário do [**ElwinTech**]({site}) — toda a casa no Home Assistant, com a sua vista 3D animada.",
        "langs": "Idiomas disponíveis",
        "intro": "Um **depurador de CO₂ em circuito fechado** (cal sodada), impresso em 3D, que sobe o pH de um aquário de recife, com o seu coletor de água e a sua monitorização no Home Assistant: **consumo da cal** visto por uma câmara, **caudal de ar** e **nível do coletor**.",
        "alt": "Peças, montagem, vista a 360° e os três alertas no Home Assistant",
        "caption": "Imagens geradas a partir do modelo CAD, com o cartão real e valores de exemplo.",
        "status": "Estado: primeira versão, **ainda não construída**. As verificações CAD, os testes em computador e as compilações passam; nada foi impresso nem funcionou em hardware real. A cabeça do coletor `16c` aguarda as medidas da boia real.",
        "guide": "📖 **Guia de construção e utilização: [English](docs/en/guide.md) · [français](docs/fr/guide.md)**",
        "how": "Como funciona",
        "how_t": "O ar do copo do escumador volta a passar pela cal sodada em vez de sair para a divisão, e regressa depois à entrada de ar do escumador. Uma válvula deixa entrar um pouco de ar novo: quanto mais fechada, mais sobe o pH. **Nunca a feche completamente**: o circuito tem de renovar o oxigénio.",
        "feat": "Funcionalidades",
        "feats": [
            "**Reator** num tubo transparente de Ø 150/145 mm: base colada e tampa desmontável com O-rings para trocar a cal.",
            "**Ligações rápidas** para tubo de 9/12 mm, impressas e vedadas com O-rings, e **suporte de parede** com clipes em ferradura.",
            "**Coletor de água** ao lado do reator: o interruptor de boia avisa e depois fecha a saída; um parafuso de purga esvazia-o.",
            "**Caixa da câmara** (ESP32-S3) que estima o consumo da cal pela cor, e sensor de caudal de ar.",
            "**Dois firmwares**: MQTT com página de calibração local, ou ESPHome. O cartão Lovelace funciona com ambos.",
            "**Opções**: câmara, sensor de CO₂ SCD41 depois da cal, ou ambos; um segundo SCD41 na divisão; uma válvula de pinça com servo que doseia o ar novo segundo o pH do aquário.",
        ],
        "alerts": "Os três alertas",
        "alerts_t": "Um único blueprint envia uma notificação quando é preciso esvaziar o **coletor de água**, quando o **caudal de ar** é insuficiente e quando é preciso substituir a **cal**.",
        "import": "Importar o blueprint",
        "card": "Cartão Lovelace", "page": "Página do firmware MQTT",
        "repo": "Conteúdo do repositório", "folder": "Pasta", "content": "Conteúdo",
        "rows": ["Fontes CadQuery, STL e STEP (o FreeCAD abre os STEP)", "Firmware autónomo: página web local para definições e calibração, MQTT com descoberta do Home Assistant", "Componente e configuração ESPHome", "Cartão do Home Assistant, para ambos os firmwares", "Blueprint dos três alertas", "Guia (en, fr) e as suas imagens", "Testes em computador, teste do cartão, dispositivo simulado para trabalhar na página web, geradores do vídeo e dos README"],
        "dev": "Desenvolvimento",
        "cmd": ["análise comum, no computador", "peças, exportação, colisões", "firmware MQTT", "precisa de esphome/secrets.yaml", "cartão, no Chromium", "página web sem hardware", "o vídeo, cerca de 15 minutos", "os oito README"],
        "shared": "Os dois firmwares partilham `scrubber_core`: a análise é escrita e testada uma só vez.",
        "lic": "Licença", "lic_t": "MIT, ver [LICENSE](LICENSE).",
    },
}

FOLDERS = ["[`cad/`](cad)", "[`mqtt/`](mqtt)", "[`esphome/`](esphome)", "[`lovelace/`](lovelace)", "[`homeassistant/`](homeassistant)", "[`docs/`](docs)", "[`test/`](test), [`tools/`](tools)"]
COMMANDS = ["make -C test/host", "python cad/src/build.py --check", "pio run -d mqtt", "esphome compile esphome/scrubber-local.yaml", "python test/card/test_card.py", "python tools/mock_device.py", "python tools/video/make_video.py", "python tools/gen_readme.py"]


def path(lang):
    return ROOT / ("README.md" if lang == "en" else f"doc/{lang}/README.{lang}.md")


def flag(lang, current):
    img = f'<img src="https://flagicons.lipis.dev/flags/4x3/{"gb" if lang == "en" else lang}.svg" width="5%"/>'
    return img if lang == current else f"[{img}]({GH}/blob/main/{path(lang).relative_to(ROOT).as_posix()})"


def render(lang, block):
    t = T[lang]
    site = "https://elwinmage.github.io/elwintech/" + t["site"]
    img = "fr" if lang == "fr" else "en"
    rows = "\n".join(f"| {f} | {r} |" for f, r in zip(FOLDERS, t["rows"], strict=True))
    cmds = "\n".join(f"{c:<44} # {r}" for c, r in zip(COMMANDS, t["cmd"], strict=True))
    feats = "\n".join(f"- {f}" for f in t["feats"])
    cuts = ""
    if lang == "fr":    # the labels of these drawings are in French
        cuts = ("| Réacteur, en coupe | Piège à eau, en coupe |\n|:---:|:---:|\n"
                "| ![Réacteur, en coupe](docs/img/reacteur_coupe.png) | ![Piège à eau, en coupe](docs/img/piege_coupe.png) |\n\n")
    text = f"""# Reef CO₂ scrubber 🫧
> {t["part"]}(https://elwinmage.github.io/reeftank/)
>
> <a href="{site}"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> {t["elwin"].format(site=site)}
<p align="center">
  <img src="{RAW}/icon.png"  width="50%"/>
</p>

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/{REPO}.svg?style=flat-square)]({GH}/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/Elwinmage/{REPO}/ci.yml?branch=main&style=flat-square&label=CI)]({GH}/actions/workflows/ci.yml)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/{REPO}.svg?style=flat-square)]({GH}/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# {t["langs"]}: {" ".join(flag(x, lang) for x in FLAGS)}

{t["intro"]}

![{t["alt"]}](docs/img/video-{img}.webp)

*{t["caption"]}*

> {t["status"]}

{t["guide"]}

{block}

## {t["how"]}

{t["how_t"]}

{cuts}## {t["feat"]}

{feats}

| {t["card"]} | {t["page"]} |
|:---:|:---:|
| ![{t["card"]}](docs/img/card_states_{img}.png) | ![{t["page"]}](docs/img/web_status_{img}.png) |

## {t["alerts"]}

{t["alerts_t"]}

{IMPORT.format(alt=t["import"])}

## {t["repo"]}

| {t["folder"]} | {t["content"]} |
|---|---|
{rows}

## {t["dev"]}

```
{cmds}
```

{t["shared"]}

## {t["lic"]}

{t["lic_t"]}
"""
    if lang != "en":    # relative links start two folders lower
        head, rest = text.split(block, 1)
        fix = lambda s: re.sub(r"\]\((?!https?:|#)", "](../../", s)  # noqa: E731
        text = fix(head) + block + fix(rest)
    return text


def current_block(lang):
    p = path(lang)
    if p.exists():
        m = re.search(re.escape(START) + ".*?" + re.escape(END), p.read_text(encoding="utf-8"), re.S)
        if m:
            return m.group(0)
    return f"{START}\n{END}"


def main():
    stale = []
    for lang in FLAGS:
        p, text = path(lang), render(lang, current_block(lang))
        if p.exists() and p.read_text(encoding="utf-8") == text:
            continue
        stale.append(p.relative_to(ROOT).as_posix())
        if "--check" not in sys.argv:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    print("\n".join(stale) or "up to date")
    return bool(stale) and "--check" in sys.argv


if __name__ == "__main__":
    sys.exit(main())
