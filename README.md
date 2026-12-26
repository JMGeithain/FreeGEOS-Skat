# Skat für FreeGEOS

Skat für dich und zwei Computer, nach den Regeln der Internationalen Skatordnung.
Bruno der Bär (das bist du), Kater Moritz und Eule Eulalia sitzen am Filztisch,
reizen in Sprechblasen, werfen ihre Karten hin und schreiben eine Liste.

![Skat in FreeGEOS](bilder/skat.gif)

| 1024 x 768, 64K Farben | Rückseite aussuchen | VGA, 16 Farben |
|---|---|---|
| ![Spiel](bilder/spiel.png) | ![Rückseiten](bilder/rueckseiten.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/skat.geo` in den Ordner `WORLD` kopieren und **Skat** öffnen.
`skatec.geo` ist die Fehlerprüf-Version.

## Was es kann

- Reizen von 18 bis 264, Handspiele, Schneider und Schwarz (auch angesagt),
  ouvert, alle vier Nullspiele, Überreizen
- Listen mit 6, 12, 24 oder 36 Spielen, einfache oder Turnierwertung
  (Seeger-Fabian)
- Gegner in drei Stärken. Der starke verteilt die unbekannten Karten immer wieder
  zufällig, spielt das Spiel im Kopf zu Ende und nimmt die beste Karte
- Tipps beim Reizen, Drücken und Spielen
- 15 Kartenrückseiten: die 14 aus den FreeGEOS-Kartenspielen (Solitaire und
  andere) und der Berg aus Gipfelglück

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Klick auf Karte, oder hochziehen | ausspielen, in den Skat drücken |
| Klick auf Karte im Skat | zurücknehmen |
| Karte seitlich ziehen | Hand umordnen |
| Pfeile links/rechts, Eingabe | Karte wählen, spielen |
| J, P | ja, passe |
| 1 bis 6 | Kreuz, Pik, Herz, Karo, Grand, Null |
| O | Hand ordnen: Farbspiel, Null |
| H, L, S | Tipp, letzter Stich, Statistik |
| R | Kartenrückseite |
| N oder F2, T, G, V | neue Liste, Töne, Blinzeln, volle Fenstergröße |

Eine angefangene Liste wird beim Beenden gesichert und beim nächsten Start
fortgesetzt. Spielstand, Statistik und Namen stehen in `USERDATA\SKAT.DAT`, die Optionen in `GEOS.INI` unter `[Skat]`.

## Quelltext

| Datei | Inhalt |
|---|---|
| `skat.goc` | Klassen, Menüs, Dialoge, Zustand, Nachrichten – **hier anfangen** |
| `skregel.goh` | Karten, Regeln, Spielwerte, Computergegner |
| `sklogik.goh` | Spielablauf, Eingaben |
| `sklauf.goh` | Aufteilung des Fensters, Bewegung |
| `skbild.goh` | Tisch, was sich darauf geändert hat |
| `sktafel.goh` | Seitentafel, Skatblock, Tafel, Sprechblasen |
| `skmal.goh`, `skasm.h` | Bilder im Speicher zusammensetzen, Karten drehen und wenden |
| `skton.goh` | Klänge |
| `skdaten.goh`, `skbild1.goc`, `skbild2.goc` | Farben und Bilder; erzeugt von `tools/make_daten.py` |
| `skicon.goh` | Programmsymbol; erzeugt von `tools/make_icon.py` |
| `datei.goh` | Datenblöcke in `USERDATA\SKAT.DAT`; in mehreren Programmen gleich |

Alle Texte liegen in Ressourcen und lassen sich im ResEdit übersetzen. Schrift ist
die Systemschrift. Kennung `SKAT`, Hersteller-ID 16506.

## Bauen

```
copy Skat %LOCAL_ROOT%\Appl\Skat
cd %LOCAL_ROOT%\Appl\Skat
mkmf
pmake depend
pmake skatec.geo
pmake skat.geo
```

## Geprüft

FreeGEOS CI-latest (Dezember 2026) unter DOSBox: 1024 x 768 und 1152 x 864 mit 64K
Farben, VGA mit 16 Farben, dazu der Farbsatz „256 Farben“. Auf dem Fehlerprüf-Kernel
spielten drei Computer eine ganze Liste gegeneinander. `tools/pruefe_regel.c` prüft
Spielwerte und Abrechnung und lässt die Computer auf dem PC tausende Spiele austragen.

## Änderungen

- 1.1: Spielstand, Statistik und Namen stehen nicht mehr in der `GEOS.INI`, sondern in `USERDATA\SKAT.DAT`. Die
  `GEOS.INI` darf höchstens 25 000 Bytes groß werden, sonst startet FreeGEOS nicht.
  Alte Einträge ziehen beim ersten Start von selbst um.

## Bilder und Lizenz

Die zwölf Figurenkarten und 14 Rückseiten stammen aus GeoDeck, dem Kartensatz von
FreeGEOS (`Appl/Art/Decks/GeoDeck`, Apache License 2.0); Farben und große Fassung
sind bearbeitet.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
