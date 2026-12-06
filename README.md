# Zen Sniper

Ruhig atmen. Wind lesen. Ein Schuss.

Zen Sniper ist ein ruhiges Weitschuss-Spiel für die Pause, gebaut nur mit HTML und [three.js](https://threejs.org/). Der ganze Code steckt in einer einzigen `index.html`, ohne Build-Schritt und ohne Bild- oder Tondateien. Gewehre, Ziele, Gestelle, Schützenstände, Bäume und Felsen sind kleine 3D-Modelle aus [Blender](https://www.blender.org/).

**Spielen:** https://r-winkler.github.io/zen-sniper/

## Zwei Versionen

Beim Start wählst du, welche Version du spielen möchtest.

| Version 1 · Schiessstand | Version 2 · Bergtal |
| :---: | :---: |
| ![Blick durchs Zielfernrohr auf dem Schiessstand](screenshots/schiessstand.png) | ![Blick durchs Zielfernrohr im Bergtal](screenshots/bergtal.png) |
| Flache Bahn mit Kugelfang. Starker Kugelfall und Wind schon auf kurze Distanz, du hältst über die Strichmarken vor. | Tal mit Bergen und See. Kugelfall wie bei einem echten Gewehr, Ziele von 100 bis 1500 m, Höhe und Seite am Zielfernrohr verstellbar. |

## So wird gespielt

- Jeder Treffer führt zur nächsten Stufe: mehr Distanz, mehr Wind, später bewegte Ziele.
- Das Magazin hat 5 Schuss. Treffer kosten nichts, ein Volltreffer bringt eine verschossene Patrone zurück.
- Ist das Magazin leer, endet die Serie. Der Rekord wird pro Version im Browser gespeichert.
- Nach einem Fehlschuss zeigt das Spiel die Abweichung in Metern und Strich, damit du korrigieren kannst.

## Steuerung

| Eingabe | Wirkung |
| --- | --- |
| Maus | Zielen |
| Linksklick | Schiessen |
| Rechtsklick | Zielfernrohr ein und aus |
| Mausrad | Zoom |
| Shift oder Leertaste halten | Atem anhalten, das Fadenkreuz wird ruhig |
| Pfeiltasten (nur Version 2) | Höhe und Seite am Zielfernrohr verstellen |
| X (nur Version 2) | Verstellung zurücksetzen |
| M | Ton ein und aus |
| Esc | Pause |

## Faustregeln

Das Gewehr ist in beiden Versionen auf 100 m eingeschossen. Ein Strich entspricht 10 cm auf 100 m.

| | Version 1 · Schiessstand | Version 2 · Bergtal |
| --- | --- | --- |
| Kugelfall | 5 Strich höher je 100 m über 100 m | 1 Strich höher je 100 m über 100 m |
| Wind | 0.5 Strich gegen den Wind je 1 m/s und 100 m | 1 Strich gegen den Wind je 10 m/s und 100 m |

Beispiel für Version 2: Bei 5 m/s Wind auf 600 m hältst du 5 Strich höher und 3 Strich gegen den Wind, oder du stellst beides mit den Pfeiltasten ein und zielst mittig.

## Technik

- three.js 0.187 wird von jsDelivr geladen, zum Spielen braucht es deshalb eine Internetverbindung.
- Die Maus wird mit der Pointer Lock API eingefangen, das Spiel ist für Desktop mit Maus gedacht.
- Das Fadenkreuz ist ein SVG-Overlay, alle Töne entstehen mit der Web Audio API.
- Die 3D-Modelle liegen als glTF-Dateien in `assets/models/`. Erzeugt werden sie von den Python-Skripten in `blender/`, zum Beispiel mit `blender --background --python blender/rifle.py`; die `.blend`-Dateien daneben lassen sich in Blender von Hand bearbeiten. Ein erneuter Lauf des Skripts überschreibt Modell und `.blend`.
- Der Browser muss WebGL unterstützen. Fehlt es, zeigt das Spiel einen Hinweis; meist hilft es, die Hardwarebeschleunigung in den Browser-Einstellungen einzuschalten.

## Lokal starten

Repository herunterladen, im Ordner `python3 -m http.server` starten und `http://localhost:8000` öffnen. Per Doppelklick auf `index.html` läuft das Spiel auch, der Browser lädt dann aber die 3D-Modelle nicht und zeigt stattdessen einfache Formen aus Quadern.
