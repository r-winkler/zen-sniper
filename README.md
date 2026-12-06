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

Beide Versionen haben eine realistische Grafik mit Himmelsfoto, Texturen und realistischen Modellen und laden dafür rund 5 bis 6 MB. Auf schwächeren Rechnern lässt sich die Grafik im Menü mit der Taste G auf «niedrig» stellen (keine Schatten, weniger Gras).

**Version 3 · Wintertal** ist ein verschneites Nachbartal mit zugefrorenem See. Gewehr, Distanzen und Regeln sind wie im Bergtal, aber die Kälte lässt die Kugel rund 5 % stärker fallen, der Wind ist ein Viertel stärker, und aus Regen wird Schneefall. Die Szene nutzt denselben Code wie das Bergtal (`startValley('winter')`).

Jede vierte Stufe besteht aus drei Klappzielen: weisse Stahlplatten, die nach einem Treffer umfallen und von links nach rechts abgeräumt werden. Nach der Serie zeigt ein Schussbild alle Schüsse auf einer Scheibe, mit mittlerer Abweichung in Strich.

Jede Version hat zwei Gewehre (im Menü auf den Namen klicken oder Taste R): am Schiessstand Kleinkaliber .22 und Matchgewehr .223, in den Tälern 7,62 mm und .338 Magnum. Sie unterscheiden sich in Kugelfall, Windabdrift, Rückstoss und Knall; die Faustregeln im Spiel passen sich an. Das zweite Gewehr hat ein eigenes Aussehen (dunkler Schaft, schwerer Lauf mit Mündungsbremse, Anbauteile; `RIFLE_LOOK`). Rekord und Bestenliste sind je Modus, Gewehr und Wetter getrennt. Die Werte stehen in `RIFLES` in `index.html`.

Im Menü und im Pausenbild lassen sich Empfindlichkeit, Lautstärke und vier Tasten (Atem, Spektiv, Ton, Verstellung zurücksetzen) einstellen sowie die Sprache wählen (Deutsch oder Englisch, Taste L). Ohne Wahl richtet sich die Sprache nach dem Browser; `?lang=en` oder `?lang=de` erzwingt sie. Die Texte stehen im Code auf Deutsch, die englischen in der Tabelle `EN` in `index.html`: Wer einen deutschen Text ändert, trägt ihn dort nach.

Das Spiel lässt sich als App installieren (`manifest.webmanifest`, Symbole in `assets/icon-*.png`) und läuft danach ohne Netz: `sw.js` hält Seite, three.js und alle Dateien aus `assets/real/` im Zwischenspeicher. Kommt eine Datei in `assets/real/` dazu, gehört sie in die Liste in `sw.js`; fällt eine weg oder wird umbenannt, zusätzlich `CACHE` hochzählen. Das funktioniert nur über https oder localhost.

Auf Handy und Tablet spielst du im Querformat: auf dem Bild wischen zielt, Tasten auf dem Bildschirm ersetzen Maus und Tastatur (Feuer, Zielfernrohr, Zoom, Atem, Pause, im Bergtal die Verstellung). Ohne eigene Wahl startet das Spiel dort mit niedriger Grafikstufe. Mit `?touch=1` in der Adresse erscheinen die Tasten auch am Rechner.

Im Menü wählst du mit der Taste S den Spielmodus:

- **Serie:** 5 Schuss, ein Volltreffer bringt eine Patrone zurück, leeres Magazin beendet die Serie.
- **Zeitdruck:** 120 Sekunden mit unbegrenzter Munition, ein Treffer bringt 10 Sekunden, ein Volltreffer 15.
- **Ein Schuss:** eine Patrone je Ziel, der erste Fehlschuss beendet die Serie.
- **Einführung:** vier Lektionen zu Zielen, Kugelfall und Wind mit Anleitung im Bild, unbegrenzte Munition, keine Wertung. Wer noch keinen Rekord hat, startet damit; danach geht es mit der Serie weiter.

Jede Version führt je Modus eine Bestenliste mit den zehn besten Ergebnissen. Sie liegt nur im Browser (localStorage); mit der Taste N gibst du einen Namen für die Einträge an.

Im Menü wählst du mit der Taste W das Wetter: klar, Abend, Regen, Nebel oder zufällig. Es ändert Himmel, Licht, Sichtweite, Luftflimmern und Geräusche und wirkt leicht auf den Schuss: Am Abend ist der Wind rund ein Drittel schwächer, bei Nebel fast still, bei Regen ein Drittel stärker und immer böig. In der kalten Luft von Regen und Nebel fällt die Kugel 2 bis 3 % stärker. In der Einführung gelten immer die Werte des klaren Tages.

Mit der Taste F (am Handy «SP») schaust du durch das Spektiv: 25-fache Vergrösserung auf das Ziel, ohne Schwanken, zum Beobachten von Einschlägen, Flugbahn und Windsack. Maus oder Finger schwenken es, das Mausrad ändert die Vergrösserung (15- bis 60-fach). Ein Klick auf Feuer führt zurück ans Gewehr.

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
- Modelle und Texturen liegen in `assets/real/`. Gewehr des Bergtals, Felsen, Tannen, Gras, Munitionskiste, Himmel und alle Texturen stammen von [Poly Haven](https://polyhaven.com/) (Lizenz CC0).
- Schiesstisch, Schützenstand, Zielgestelle, Gong und das Kleinkalibergewehr sind eigene Modelle: Die Python-Skripte in `blender/` bauen sie als `.blend`-Dateien, zum Beispiel `blender --background --python blender/stands.py`. Ein erneuter Lauf überschreibt die `.blend`-Datei samt Änderungen von Hand.
- `blender/realistic.py` bereitet alles für das Spiel auf: Es liest die `.blend`-Dateien und die heruntergeladenen Poly-Haven-Assets, versieht die eigenen Modelle mit Texturen und runden Kanten und schreibt die Dateien nach `assets/real/`. Im Kopf des Skripts stehen die verwendeten Assets.
- `blender/shrink.py` (Python mit Pillow, nach `realistic.py` ausführen) verkleinert die Texturen in den Modellen und wandelt das Tannenbild in WebP um. Das senkt die Ladegrösse von rund 20 auf 5 bis 6 MB je Version.
- Der Browser muss WebGL unterstützen. Fehlt es, zeigt das Spiel einen Hinweis; meist hilft es, die Hardwarebeschleunigung in den Browser-Einstellungen einzuschalten.

## Lokal starten

Repository herunterladen, im Ordner `python3 -m http.server` starten und `http://localhost:8000` öffnen. Per Doppelklick auf `index.html` läuft das Spiel auch, der Browser lädt dann aber die 3D-Modelle nicht und zeigt stattdessen einfache Formen aus Quadern.
