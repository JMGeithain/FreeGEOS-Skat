##############################################################################
#
#  PROJEKT:   Skat 1.1.3 fuer FreeGEOS
#  DATEI:     skat.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     skat.app
longname "Skat"

# Kennung SKAT mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "SKAT"
tokenid    16506

type   appl, process, single
class  SKProcessClass
appobj SKApp

heapspace 9000
stack     4000

library geos
library ui
library ansic
library sound

resource AppResource  ui-object
resource Interface    ui-object
# Das Spielfeld laeuft im UI-Thread; der Prozess-Thread spielt die Klaenge.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# Bilder und Farben, erzeugt von tools/make_daten.py. Die Zeilen zwischen
# den Marken schreibt das Werkzeug selbst.
# >>> Bilder
resource DataArt      lmem read-only shared
resource DataMix      lmem read-only shared
resource Spr200       lmem read-only shared
resource Spr201       lmem read-only shared
resource Spr202       lmem read-only shared
resource Spr203       lmem read-only shared
resource Spr204       lmem read-only shared
resource Spr205       lmem read-only shared
resource Spr206       lmem read-only shared
resource Spr207       lmem read-only shared
resource Spr208       lmem read-only shared
resource Spr209       lmem read-only shared
resource Spr210       lmem read-only shared
resource Spr211       lmem read-only shared
resource Spr212       lmem read-only shared
resource Spr213       lmem read-only shared
resource Spr214       lmem read-only shared
resource Spr215       lmem read-only shared
resource Spr216       lmem read-only shared
resource Spr217       lmem read-only shared
resource Spr218       lmem read-only shared
resource Spr300       lmem read-only shared
resource Spr301       lmem read-only shared
resource Spr302       lmem read-only shared
resource Spr303       lmem read-only shared
resource Spr304       lmem read-only shared
resource Spr305       lmem read-only shared
resource Spr306       lmem read-only shared
resource Spr400       lmem read-only shared
resource Spr401       lmem read-only shared
resource Spr402       lmem read-only shared
resource Spr403       lmem read-only shared
resource Spr404       lmem read-only shared
resource Spr405       lmem read-only shared
resource Spr406       lmem read-only shared
resource Spr407       lmem read-only shared
resource Spr408       lmem read-only shared
resource Spr409       lmem read-only shared
resource Spr410       lmem read-only shared
resource Spr411       lmem read-only shared
resource Spr412       lmem read-only shared
resource Spr413       lmem read-only shared
resource Spr414       lmem read-only shared
resource Spr415       lmem read-only shared
resource Spr416       lmem read-only shared
resource Spr417       lmem read-only shared
resource Spr418       lmem read-only shared
resource Spr419       lmem read-only shared
resource Spr420       lmem read-only shared
resource Spr421       lmem read-only shared
resource Spr422       lmem read-only shared
resource Spr423       lmem read-only shared
resource Spr424       lmem read-only shared
resource Spr425       lmem read-only shared
resource Spr426       lmem read-only shared
resource Spr427       lmem read-only shared
resource Spr428       lmem read-only shared
resource Spr429       lmem read-only shared
resource Spr430       lmem read-only shared
resource Spr431       lmem read-only shared
resource Spr432       lmem read-only shared
resource Spr433       lmem read-only shared
resource Spr434       lmem read-only shared
resource Spr435       lmem read-only shared
resource Spr436       lmem read-only shared
resource Spr437       lmem read-only shared
resource Spr438       lmem read-only shared
resource Spr439       lmem read-only shared
resource Spr440       lmem read-only shared
resource Spr441       lmem read-only shared
resource Spr442       lmem read-only shared
resource Spr443       lmem read-only shared
resource Spr444       lmem read-only shared
resource Spr445       lmem read-only shared
resource Spr446       lmem read-only shared
resource Spr447       lmem read-only shared
resource Spr448       lmem read-only shared
resource Spr449       lmem read-only shared
resource Spr450       lmem read-only shared
resource Spr451       lmem read-only shared
resource Spr452       lmem read-only shared
resource Spr453       lmem read-only shared
resource Spr454       lmem read-only shared
resource Spr455       lmem read-only shared
resource Spr456       lmem read-only shared
resource Spr457       lmem read-only shared
# <<< Bilder
resource RuleCode     code read-only shared
resource PaintCode    code read-only shared
resource DrawCode     code read-only shared
resource SideCode     code read-only shared
resource MoveCode     code read-only shared
resource LogicCode    code read-only shared
resource DatCode      code read-only shared

export SKContentClass
export SKFieldClass
