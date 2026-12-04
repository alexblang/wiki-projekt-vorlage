#!/bin/bash
# Schwaerzt Stellen in PDFs und legt die Ergebnisse unter ausgabe/geschwaerzt/ ab. Aendert keine Rohquelle.
# Vorgehen je Ausgabedatei: Seiten rastern (grau, DPI), optional begradigen, schwarze Balken mit weisser Beschriftung
# (was wurde geschwaerzt, warum) daraufsetzen, alles zu einem PDF zusammensetzen, danach pruefen, dass die Textebene
# leer ist. Die Ausgabe hat keine Textebene mehr: darunter kann nichts stehen bleiben, aber sie ist auch nicht durchsuchbar.
#
# Start im Projektordner (das Skript wechselt selbst dorthin; Pfade gelten ab dem Projektordner):
#   bash tools/schwaerzen.sh                         alle Ausgaben aus SCHWAERZEN bauen
#   bash tools/schwaerzen.sh --gitter QUELLE SEITE [begradigen]
#                                                    Seite mit Koordinatenraster nach ausgabe/geschwaerzt/gitter-*.png
#                                                    (Koordinaten fuer SCHWAERZEN ablesen; "begradigen" wie in der Konfiguration)
#   bash tools/schwaerzen.sh --pruefe DATEI.pdf ...  fertige PDFs pruefen: Textebene leer?
#   bash tools/schwaerzen.sh --help
# Exit 0 = alles gebaut und geprueft, 1 = Textebene nicht leer (die Datei wird geloescht) oder ein Balken deckt bei einer Quelle
# mit Textebene kein Wort oder ein Wort nur teilweise (Warnung, Datei bleibt, Lage am Bild pruefen), 2 = Aufruf oder Konfiguration falsch.
# Hat die Quelle eine Textebene, nennt das Skript die Woerter unter jedem Balken und warnt bei nur teilweise gedeckten Woertern (nicht bei "begradigen"). Scans haben keine:
# dort hilft nur das Bild (--gitter, danach das Ergebnis ansehen).
# Braucht: poppler (pdftoppm, pdfinfo, pdftotext), ImageMagick (magick). Nichts anderes.
# Grenzen: Koordinaten sind Pixel der gerasterten Seite (DPI unten), von links oben; Balken ausserhalb der Seite werden
# abgelehnt. Die Beschriftung bricht im Balken um; passt sie nicht hinein, Balken vergroessern oder Punktgroesse kleiner
# waehlen (am Bild ansehen!). Die Beschriftung darf auch "|" enthalten (alles nach dem 4. Trenner ist Text).
# Das Ergebnis danach als Teil in TEILE in tools/build.py eintragen:  "scan|ausgabe/geschwaerzt/datei.pdf|Anlage N",

# ===== KONFIGURATION (Pfade ab Projektordner) =====
AUSGABE_ORDNER="ausgabe/geschwaerzt"
DPI=300
FONT="/System/Library/Fonts/Supplemental/Arial Bold.ttf"
# Zeilen, die mit "ausgabe" beginnen, starten eine Ausgabedatei, die "balken"-Zeilen darunter gehoeren dazu:
#   "ausgabe|ZIELNAME.pdf|QUELLE.pdf|SEITEN|SCHALTER"
#        SEITEN: leer = alle, sonst z. B. 2 oder 1-3 oder 1,3-4 (Seiten der Quelle). SCHALTER: leer oder begradigen
#   "balken|SEITE|X1,Y1,X2,Y2|PUNKTGROESSE|BESCHRIFTUNG"
#        SEITE = Seite der Quelle. Punktgroesse leer = passt sich dem Balken an. In der Beschriftung steht \n fuer Zeilenumbruch.
# Beispiel:
#   "ausgabe|beispiel-geschwaerzt.pdf|rohquellen/ordner/beispiel.pdf|1-2|"
#   "balken|1|320,1840,1640,1908|30|GESCHWÄRZT: Nummer (hier nicht nötig)"
#   "balken|2|90,465,372,522||geschwärzt"
SCHWAERZEN=(
)
# ==================================================

set -e
SELBST="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"   # fuer --help, vor dem Ordnerwechsel
cd "$(dirname "$0")/.."
fehler(){ echo "FEHLER: $*" >&2; exit 2; }
hilfe(){ sed -n '2,/^# =====/p' "$SELBST" | sed '$d' | sed 's/^# \{0,1\}//'; }
for t in pdftoppm pdfinfo pdftotext magick; do command -v $t >/dev/null || fehler "Werkzeug fehlt: $t"; done
[ -f "$FONT" ] || fehler "Schrift fehlt: $FONT (FONT oben anpassen)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT

# Zeichen in der Textebene zaehlen (ohne Leerraum)
zeichen(){ pdftotext "$1" - | tr -d '[:space:]' | wc -c | tr -d ' '; }

# SEITENSPEC -> Seitennummern, je Zeile eine; leer = alle Seiten von QUELLE
seitenliste(){ local spec="$1" q="$2" teil a b
  if [ -z "$spec" ]; then seq 1 "$(pdfinfo "$q" | awk '/^Pages/{print $2}')"; return; fi
  for teil in ${spec//,/ }; do
    case "$teil" in
      *-*) a=${teil%-*}; b=${teil#*-};;
      *) a=$teil; b=$teil;;
    esac
    case "$a$b" in *[!0-9]*|"") fehler "Seitenangabe unverstaendlich: $spec";; esac
    [ "$a" -le "$b" ] || fehler "Seitenangabe rueckwaerts: $spec"
    seq "$a" "$b"
  done; }

# seite_raster QUELLE SEITE ZIEL.png [begradigen]
seite_raster(){ pdftoppm -f "$2" -l "$2" -r "$DPI" -gray -png -singlefile "$1" "${3%.png}" || fehler "Seite $2 von $1 nicht lesbar"
  if [ "$4" = begradigen ]; then local wh; wh=$(magick identify -format '%wx%h' "$3")
    magick "$3" -background white -deskew 40% +repage -gravity center -extent "$wh" "$3"; fi; }

# balken BILD X1 Y1 X2 Y2 PUNKT TEXT : schwarzer Kasten mit weisser, zentrierter Beschriftung
balken(){ local img="$1" x1=$2 y1=$3 x2=$4 y2=$5 punkt="$6" text w h ps
  text="${7//\\n/
}"; ps=()
  w=$((x2-x1)); h=$((y2-y1)); [ -n "$punkt" ] && ps=(-pointsize "$punkt")
  magick "$img" \( -size ${w}x${h} -background black -fill white -font "$FONT" -gravity center ${ps[@]+"${ps[@]}"} caption:"$text" \) \
    -gravity NorthWest -geometry +$x1+$y1 -composite "$img"; }

# unter QUELLE SEITE X1 Y1 X2 Y2 : Woerter der Textebene unter dem Balken (Pixel bei DPI); ragt ein Wort mehr als 4 Pixel
# heraus, steht "[teilweise]" dahinter
unter(){ pdftotext -bbox -f "$2" -l "$2" "$1" - | awk -v d="$DPI" -v x1="$3" -v y1="$4" -v x2="$5" -v y2="$6" '
  /<word / { split($0, a, "\""); wx1=a[2]*d/72; wy1=a[4]*d/72; wx2=a[6]*d/72; wy2=a[8]*d/72
             t=$0; sub(/^[^>]*>/, "", t); sub(/<\/word>.*/, "", t)
             if (wx2>x1 && wx1<x2 && wy2>y1 && wy1<y2) printf "%s%s ", t, ((wx1>=x1-4 && wx2<=x2+4 && wy1>=y1-4 && wy2<=y2+4) ? "" : "[teilweise]") }'; }

# ---------- Modus: --pruefe ----------
if [ "$1" = --pruefe ]; then shift; [ $# -gt 0 ] || fehler "--pruefe braucht mindestens eine PDF"
  bad=0
  for f in "$@"; do [ -f "$f" ] || fehler "nicht gefunden: $f"
    n=$(zeichen "$f")
    if [ "$n" = 0 ]; then echo "OK: $f hat keine Textebene"
    else echo "FEHLER: $f hat noch $n Zeichen Text (unter Balken oder daneben). Erste Woerter:" >&2
      pdftotext "$f" - | tr -s '[:space:]' ' ' | cut -c1-120 >&2; echo >&2; bad=1; fi
  done; exit $bad; fi

# ---------- Modus: --gitter ----------
if [ "$1" = --gitter ]; then [ -f "$2" ] && [ -n "$3" ] || fehler "Aufruf: --gitter QUELLE.pdf SEITE [begradigen]"
  mkdir -p "$AUSGABE_ORDNER"; ziel="$AUSGABE_ORDNER/gitter-$(basename "${2%.pdf}")-s$3.png"
  seite_raster "$2" "$3" "$T/g.png" "$4"
  wh=$(magick identify -format '%w %h' "$T/g.png"); w=${wh% *}; h=${wh#* }
  args=(-stroke red -strokewidth 1 -fill red -font "$FONT" -pointsize $((DPI/12)))
  for ((x=0; x<w; x+=100)); do args+=(-draw "line $x,0 $x,$h" -stroke none -draw "text $((x+3)),$((DPI/12+4)) '$x'" -stroke red); done
  for ((y=0; y<h; y+=100)); do args+=(-draw "line 0,$y $w,$y" -stroke none -draw "text 3,$((y+DPI/12)) '$y'" -stroke red); done
  magick "$T/g.png" -colorspace sRGB "${args[@]}" "$ziel"
  echo "Gitter: $ziel ($w x $h Pixel bei $DPI dpi, Linien alle 100 Pixel). Ansehen, Koordinaten x1,y1,x2,y2 ablesen."
  exit 0; fi

case "$1" in ""|--*) ;; *) fehler "unbekannte Option: $1";; esac
[ -z "$1" ] || { hilfe; [ "$1" = --help ] && exit 0 || exit 2; }

# ---------- Hauptlauf ----------
[ ${#SCHWAERZEN[@]} -gt 0 ] || fehler "SCHWAERZEN ist leer: oben in tools/schwaerzen.sh eintragen (Beispiel dort)"
mkdir -p "$AUSGABE_ORDNER"
ZIEL=""; QUELLE=""; SEITEN=(); BEGRADIGEN=""; NB=0; GEBAUT=0; BAD=0; WARN=""

abschliessen(){ [ -n "$ZIEL" ] || return 0
  [ $NB -gt 0 ] || fehler "$ZIEL: keine einzige balken-Zeile (dann gibt es nichts zu schwaerzen)"
  local out="$AUSGABE_ORDNER/$ZIEL" s n z bilder; bilder=()
  for s in "${SEITEN[@]}"; do bilder+=("$T/$ZIEL-$s.png"); done
  magick "${bilder[@]}" -density "$DPI" -units PixelsPerInch -compress zip "$out"
  n=$(pdfinfo "$out" | awk '/^Pages/{print $2}'); z=$(zeichen "$out")
  if [ "$z" = 0 ] && [ "$n" = "${#SEITEN[@]}" ]; then
    echo "$ZIEL: $n S., $NB Balken, Textebene leer (0 Zeichen)"
  else echo "FEHLER: $ZIEL: $n S. (erwartet ${#SEITEN[@]}), Textebene $z Zeichen. Datei geloescht." >&2; rm -f "$out"; BAD=1; fi
  GEBAUT=$((GEBAUT+1)); ZIEL=""; }

for zeile in "${SCHWAERZEN[@]}"; do
  IFS='|' read -r typ f1 f2 f3 f4 <<<"$zeile"
  case "$typ" in
    ausgabe)
      abschliessen
      ZIEL="$f1"; QUELLE="$f2"; BEGRADIGEN=""; NB=0; SEITEN=()
      case "$ZIEL" in ""|*/*|*[!A-Za-z0-9._-]*) fehler "Zielname unzulaessig (nur Buchstaben, Ziffern, . _ -, kein Pfad): '$ZIEL'";; esac
      case "$ZIEL" in *.pdf) ;; *) fehler "Zielname muss auf .pdf enden: $ZIEL";; esac
      case "$QUELLE" in "$AUSGABE_ORDNER"/*) fehler "Quelle liegt in $AUSGABE_ORDNER (nur Rohquellen schwaerzen): $QUELLE";; esac
      [ -f "$QUELLE" ] || fehler "Quelle fehlt: $QUELLE"
      case "$f4" in begradigen) BEGRADIGEN=begradigen;; "") ;; *) fehler "unbekannter Schalter '$f4' bei $ZIEL (erlaubt: begradigen)";; esac
      SEITEN=($(seitenliste "$f3" "$QUELLE"))
      [ ${#SEITEN[@]} -gt 0 ] || fehler "$ZIEL: keine Seiten"
      for s in "${SEITEN[@]}"; do seite_raster "$QUELLE" "$s" "$T/$ZIEL-$s.png" "$BEGRADIGEN"; done ;;
    balken)
      [ -n "$ZIEL" ] || fehler "balken-Zeile vor der ersten ausgabe-Zeile: $zeile"
      seite="$f1"; koord="$f2"; punkt="$f3"; text="${zeile#balken|*|*|*|}"
      case "$punkt" in *[!0-9]*) fehler "Punktgroesse keine Zahl: '$punkt' ($ZIEL)";; esac
      [ -n "$text" ] || fehler "Balken ohne Beschriftung ($ZIEL, Seite $seite): jeder Balken braucht eine (was, warum)"
      [ -f "$T/$ZIEL-$seite.png" ] || fehler "$ZIEL: Seite $seite gehoert nicht zu den Seiten dieser Ausgabe"
      IFS=, read -r x1 y1 x2 y2 <<<"$koord"
      for v in "$x1" "$y1" "$x2" "$y2"; do case "$v" in ""|*[!0-9]*) fehler "$ZIEL Seite $seite: Koordinaten unverstaendlich '$koord' (erwartet x1,y1,x2,y2)";; esac; done
      wh=$(magick identify -format '%w %h' "$T/$ZIEL-$seite.png"); bw=${wh% *}; bh=${wh#* }
      { [ "$x1" -lt "$x2" ] && [ "$y1" -lt "$y2" ]; } || fehler "$ZIEL Seite $seite: Balken $koord hat keine Flaeche (x1<x2, y1<y2)"
      { [ "$x2" -le "$bw" ] && [ "$y2" -le "$bh" ]; } || fehler "$ZIEL Seite $seite: Balken $koord liegt ausserhalb der Seite ($bw x $bh Pixel bei $DPI dpi)"
      # Hat die Quelle eine Textebene, zeigen wir, welche Woerter der Balken deckt (Lage kontrollieren, ohne Bild zu raten)
      if [ -z "$BEGRADIGEN" ] && [ "$(pdftotext -f "$seite" -l "$seite" "$QUELLE" - | tr -d '[:space:]' | wc -c | tr -d ' ')" != 0 ]; then
        w=$(unter "$QUELLE" "$seite" "$x1" "$y1" "$x2" "$y2")
        if [ -n "$w" ]; then echo "  $ZIEL S. $seite, Balken $koord deckt: $w"
          case "$w" in *"[teilweise]"*) echo "WARNUNG: $ZIEL S. $seite: Balken $koord deckt ein Wort nur teilweise (Rest bleibt lesbar): Balken vergroessern" >&2; WARN=1;; esac
        else echo "WARNUNG: $ZIEL S. $seite: Balken $koord deckt kein Wort der Textebene der Quelle (sitzt er daneben?)" >&2; WARN=1; fi
      fi
      balken "$T/$ZIEL-$seite.png" "$x1" "$y1" "$x2" "$y2" "$punkt" "$text"; NB=$((NB+1)) ;;
    *) fehler "unbekannte Zeilenart '$typ' in SCHWAERZEN";;
  esac
done
abschliessen
echo "Fertig: $GEBAUT Datei(en) in $AUSGABE_ORDNER/. Jetzt als Bild ansehen:  pdftoppm -r 60 -png DATEI Zielordner/seite"
[ -z "$WARN" ] || BAD=1
exit $BAD
