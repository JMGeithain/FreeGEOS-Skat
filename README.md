# Skat für FreeGEOS

**Hilfe neu gesetzt (2. Januar 2027):** Inhaltsverzeichnis mit eingerückten blauen Pfeilen, Schrift und Abstände wie in den Originalhilfen. Die Taste F1 und das Fragezeichen öffnen sie wie bisher. Am Programm ändert sich nichts, es genügt, `fertig/SKATH.000` nach `USERDATA\HELP` zu kopieren. Der Text steht in `hilfe/skat.txt`, gebaut wird mit
`python3 tools/hilfe.py hilfe/skat.txt "Skat Hilfe" fertig/SKATH.000`.

**Version 1.2 (30. Dezember 2026):** Das Altenburger Blatt zeigt jetzt richtige Karten: das deutsche Blatt, das Gunter Gerhardt für XSkat gezeichnet hat (CC BY-SA 3.0, von Wikimedia Commons).

**Version 1.1.4 (30. Dezember 2026):** Altenburger Blatt im Menü Optionen umschaltbar: Schellen, Rot, Grün und Eichel mit Unter und Ober (U/O) statt Karo, Herz, Pik und Kreuz mit Bube und Dame; eigene Zeichen, Einstellung wird in der GEOS.INI gespeichert und gilt auch mitten im Spiel. Hilfe ausführlicher mit neuen Themen „Altenburger Blatt“, „Optionen“ und „Tasten“. Von Johannes auf seinem System bestätigt und hochgeladen.

Skat für dich und zwei Computer, nach den Regeln der Internationalen Skatordnung.
Bruno der Bär (das bist du), Kater Moritz und Eule Eulalia sitzen am Filztisch,
reizen in Sprechblasen, werfen ihre Karten hin und schreiben eine Liste.

![Skat in FreeGEOS](bilder/skat.gif)

![Altenburger Blatt](bilder/altenburger-blatt.png)

| 1024 x 768, 64K Farben | Rückseite aussuchen | VGA, 16 Farben |
|---|---|---|
| ![Spiel](bilder/spiel.png) | ![Rückseiten](bilder/rueckseiten.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/skat.geo` in den Ordner `WORLD` kopieren und **Skat** öffnen.
`skatec.geo` ist die Fehlerprüf-Version.
`fertig/SKATH.000` (»Skat Hilfe«) in den Ordner `USERDATA\HELP` kopieren;
F1 oder das Fragezeichen in der Titelleiste öffnet die Hilfe. Nur eine
Sprachfassung mit demselben Langnamen darf dort liegen.

## Was es kann

- Reizen von 18 bis 264, Handspiele, Schneider und Schwarz (auch angesagt),
  ouvert, alle vier Nullspiele, Überreizen
- Listen mit 6, 12, 24 oder 36 Spielen, einfache oder Turnierwertung
  (Seeger-Fabian)
- Gegner in drei Stärken. Der starke verteilt die unbekannten Karten immer wieder
  zufällig, spielt das Spiel im Kopf zu Ende und nimmt die beste Karte
- Tipps beim Reizen, Drücken und Spielen
- Französisches oder Altenburger Blatt (Schellen, Rot, Grün, Eichel),
  im Menü Optionen umschaltbar, Einstellung wird gespeichert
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
| F1, Fragezeichen | Hilfe öffnen |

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

- 1.1.1 (26. Dezember 2026): Echte GeoWrite-Hilfe `fertig/SKATH.000`
  (»Skat Hilfe«, aus `hilfe/skat.txt`
  erzeugt, gehört nach `USERDATA\HELP`; Themen Karten, Reizen, Spielwert,
  Ansagen, Spielen, Null und Liste als anklickbare Links auf der
  Inhaltsseite). F1 löst die Hilfe nicht mehr selbst per
  `HelpSendHelpNotification()` aus – diese Routine alloziert zuerst ihren
  Block (bewegliche Ressourcen können dabei wandern) und kopiert die
  Text-Literale erst danach über die alten Zeiger, was bei GeoWeihnacht 1.3
  mit KR-09 abstürzte, sobald die Hilfedatei installiert war. F1 geht jetzt
  als `MSG_META_BRING_UP_HELP` ans Hauptfenster, und die Oberfläche öffnet
  die Hilfe über `ATTR_GEN_HELP_FILE` (Programmobjekt) und
  `ATTR_GEN_HELP_CONTEXT "TOC"` (Hauptfenster und Ansicht) – derselbe Weg
  wie der Fragezeichen-Knopf, kein Doppel-Öffnen. Nur lokal gebaut und in
  Basebox geprüft (`bilder/hilfe-f1.png`, farbkorrigiert), noch nicht
  hochgeladen; Johannes' Retest steht aus (siehe `TESTEN.TXT`).
- 1.1: Spielstand, Statistik und Namen stehen nicht mehr in der `GEOS.INI`, sondern in `USERDATA\SKAT.DAT`. Die
  `GEOS.INI` darf höchstens 25 000 Bytes groß werden, sonst startet FreeGEOS nicht.
  Alte Einträge ziehen beim ersten Start von selbst um.

## Bilder und Lizenz

Die zwölf Figurenkarten und 14 Rückseiten stammen aus GeoDeck, dem Kartensatz von
FreeGEOS (`Appl/Art/Decks/GeoDeck`, Apache License 2.0); Farben und große Fassung
sind bearbeitet.

Das Altenburger Blatt zeichnete **Gunter Gerhardt** für XSkat. Es steht unter
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) und kommt von
[Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:German_Skat_cards_(SVG_set_by_Mfrasca)).
Für das Spiel ist es verkleinert, etwas weicher gefärbt und hat größere Werte in den
Ecken. Diese Bilder, auch die bearbeiteten in `skbild1.goc` und `skbild2.goc`, bleiben
unter CC BY-SA 3.0; Einzelheiten in `tools/deutsches-blatt/LIZENZ.txt`.

## Version 1.1.2 (28. Dezember 2026)

Info-Fenster ergänzt: „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“. Übrige Info-Inhalte, Logo und ESC/OK unverändert; nur die Patch-Version ist erhöht. Noch nicht hochgeladen; Johannes’ Retest steht aus.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
