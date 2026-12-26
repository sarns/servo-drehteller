# Foto-Drehteller mit Schrittmotor

Ein kleiner Drehteller, der Gegenstände Schritt für Schritt dreht und dabei die Kamera auslöst. Er nutzt einen NEMA-17-Schrittmotor, einen ESP32 und Teile aus dem 3D-Drucker.

> **Status (2026-12-26): Entwurf, noch nicht gebaut.** Festigkeit, Wärme und Bewegung sind nur gerechnet und simuliert. Die Schaltung ist nicht aufgebaut, und das Programm lief noch nie auf einem ESP32. Lass den Entwurf vor dem Benutzen von jemandem mit Fachkenntnis prüfen.
>
> **Vor dem Druck des Gehäuses beide Buchsen messen:** Die Strombuchse muss durch ein Loch von 11,3 mm passen und mit dem Rand aufliegen. Die Kamerabuchse (M8) braucht genug Gewinde für 3 mm Wand und die Mutter.

![Ansicht des Drehtellers](docs/bilder/ansicht.png)

**[3D-Modell und Bauanleitung im Browser öffnen](https://claude.ai/artifact/J4LPir2EepZyXHv8oRAQ3f)**: Der Tab „Build it“ zeigt alle Teile und Schritte, „Try it“ die Bewegung.

**[Bestellliste](BESTELLLISTE.md)**: alle Kaufteile mit Shop, Artikelnummer und Preis.

## Eckdaten

| | |
|---|---|
| Drehteller | 200 mm Durchmesser |
| Last | geplant für Objekte bis 2 kg, Schwerpunkt höchstens 75 mm neben der Mitte |
| Lagerung | 30 Stahlkugeln, 6 mm, in einem gedruckten Käfig |
| Antrieb | NEMA 17 direkt an der Achse, TMC2209 mit 1/16 Schritt, 3200 Schritte pro Umdrehung |
| Bedienung | ein Drehknopf mit Taster |
| Kamera | Fokus und Auslöser über zwei Optokoppler und eine 3,5-mm-Klinkenbuchse |
| Versorgung | Steckernetzteil 12 V, 2 bis 3 A |
| Druckteile | 6 Teile aus PETG, zusammen rund 440 g |

## Aufbau des Repos

```
print/          Druckdateien: 3MF für den Bambu Lab P2S, dazu STL je Teil
cad/            STEP-Datei der ganzen Baugruppe
cad/partdown/   Quelldateien des Modells (Partdown, Format von Claude 3D Builds)
bestellliste/   Bestellliste zum Abhaken als Webseite, dazu das Skript, das sie erzeugt
zeichnung/      Technische Zeichnung: SolidCraft-Datei, PDF und das Skript, das beide erzeugt
schaltplan/     Schaltplan als Webseite, dazu das Skript, das ihn erzeugt
drehteller/     Programm für den ESP32 (Arduino)
einkaufsliste/  Zweite, unabhängig recherchierte Einkaufsliste als Webseite, mit teils anderen Shops
docs/bilder/    Bilder für diese Seite
```

## Vor dem Drucken: Motor nachmessen

Das Modell rechnet mit diesen Maßen:

| Maß | Wert |
|---|---|
| Gehäuselänge des Motors | 40 mm |
| Länge der Welle | 24 mm |
| Durchmesser der Welle | 5 mm |
| Dicke über die Abflachung | 4,5 mm |
| Lochabstand | 31 mm |

Weicht dein Motor ab, ändere die ersten vier Werte in [`main.asm.txt`](cad/partdown/main.asm.txt) und erzeuge die Druckdateien neu. Die Dateien in `print/` gelten nur für die Maße oben.

## Drucken

Nimm PETG. PLA kann am warmen Motor weich werden.

| Platte | Teile | STL | Wände | Füllung |
|---|---|---|---|---|
| [1](print/drehteller-p2s-plate-1.3mf) | Drehteller | [platter](print/platter.stl) | 6 | 20 % |
| [2](print/drehteller-p2s-plate-2.3mf) | Gehäuse, Drehknopf | [body](print/body.stl), [knob](print/knob.stl) | 4, 3 | 25 %, 20 % |
| [3](print/drehteller-p2s-plate-3.3mf) | Boden | [floor](print/floor.stl) | 4 | 50 % |
| [4](print/drehteller-p2s-plate-4.3mf) | Kugelkäfig, Motorhalter | [cage](print/cage.stl), [motor_plate](print/motor_plate.stl) | 3, 4 | 40 % |

Die 3MF-Dateien enthalten Wände und Füllung. Bei den STL-Dateien stellst du sie selbst ein. Alle Teile liegen schon richtig herum.

## Technische Zeichnung

[`drehteller-zeichnung.pdf`](zeichnung/drehteller-zeichnung.pdf) hat 7 Blätter: den Zusammenbau mit Stückliste (A1) und je ein bemaßtes Blatt für die 6 Druckteile (A2 und A3). [`drehteller.sc`](zeichnung/drehteller.sc) enthält dieselbe Zeichnung zusammen mit dem 3D-Modell für [SolidCraft](https://github.com/tangency-labs/solidcraft) ab Version 0.73.

Die Maße sind Nennmaße aus dem Modell, Toleranzen sind nicht festgelegt. Nach einer Änderung an `cad/drehteller.step` erzeugt `python3 zeichnung/zeichnung.py` beide Dateien neu. Das Skript braucht `solidcraft-cli`.

## Elektronik

![Schaltplan](docs/bilder/schaltplan.svg)

Die Liste aller Lötverbindungen steht in [`schaltplan/index.html`](schaltplan/index.html). Lade die Datei herunter und öffne sie im Browser.

Wichtige Bauteile:

- ESP32 DevKit, 30-polig
- Motortreiber TMC2209
- Spannungswandler MP1584, vor dem Einstecken des ESP32 auf 5,0 V eingestellt
- Drehgeber KY-040 mit Taster
- 2 Optokoppler PC817 mit je einem Widerstand 220 Ω
- Sicherungshalter 5 × 20 mm mit Litze (höchstens 48 × 16 mm) und Sicherung 2 A flink
- Schottky-Diode SB540 oder 1N5822
- Kondensator 100 µF, 35 V
- Strombuchse 5,5 × 2,1 mm (Gewinde M11) und Klinkenbuchse 3,5 mm (Gewinde M8)

Vor dem ersten Einschalten:

- Miss bei gezogenem Netzteil, dass zwischen Plus und GND kein Kurzschluss besteht.
- Stell den Motorstrom höchstens auf die Hälfte des Nennstroms, nie über 0,7 A. Ist das Etikett nicht lesbar, nimm 0,3 A.
- Steck USB und das 12-V-Netzteil nie gleichzeitig an.
- Zieh das Motorkabel nie unter Spannung ab.
- Weicht der Aufdruck oder das Datenblatt eines Moduls ab, gilt das Modul.

## Kamera

Geplant ist der Drehteller für die Olympus OM-D E-M1 Mark II. Sie braucht ein 3-poliges Klinkenkabel von 3,5 mm auf 2,5 mm, 1:1 verbunden: Spitze Auslöser, Ring Fokus, Schaft gemeinsam. Eine offizielle Belegung war nicht zu finden. Prüfe das Kabel deshalb vor dem Bauen an der Kamera, wie in der Bauanleitung beschrieben.

## Programm

[`drehteller/drehteller.ino`](drehteller/drehteller.ino) ist eine erste Fassung für die Arduino IDE (Board „ESP32 Dev Module“, keine Bibliotheken nötig). Sie ist nur am PC simuliert.

| Bedienung | Wirkung |
|---|---|
| Drehen | Teller ausrichten |
| Kurz drücken | Fotorunde mit 36 Fotos starten oder abbrechen |
| Lang drücken | langsame Drehung für Videos, endet nach 10 Minuten von selbst |

## Entstehung

Modell, Schaltplan und Programm sind mit Claude entstanden.
