#!/bin/bash
# Baut das Ausgabe-Paket. Start im Projektordner:
#   bash tools/build.sh          -> Probe mit Stempel:  ausgabe/probe.pdf
#   FINAL=1 bash tools/build.sh  -> Endfassung:         ausgabe/paket.pdf (nur auf Anweisung des Nutzers)
# Rohquellen werden nur gelesen.
# Braucht: poppler (pdftoppm, pdfunite, pdfinfo, pdftotext), fuer Scans ImageMagick, fuer Markdown die Xcode Command Line Tools (swiftc).

# ===== KONFIGURATION =====
ARBEIT="wiki/entwurf.md"          # immer die Arbeitsfassung laut wiki/overview.md
# Teile in Druckreihenfolge:  "md|datei.md"  oder  "scan|datei.pdf|Beschriftung"  ("$ARBEIT" = Arbeitsfassung)
TEILE=(
  "md|$ARBEIT"
  # "scan|rohquellen/beispiel/quelldokument.pdf|Anlage 1"
)
OUT_PROBE="ausgabe/probe.pdf"
OUT_FINAL="ausgabe/paket.pdf"
STEMPEL="PROBE – NICHT VERSENDEN"
FONT="/System/Library/Fonts/Supplemental/Arial Bold.ttf"   # fuer die Beschriftung der Scans
DPI=300
VERZEICHNIS=0                     # 1 = wiki/verzeichnis.md bei jedem Build neu (dann in wiki/index.md eintragen)
# md2pdf QUELLE.md ZIEL.pdf : Vorgabe ist tools/md2pdf.py (macOS, Satzbild und Raender dort oben einstellen)
md2pdf(){ python3 tools/md2pdf.py "$1" "$2"; }
# =========================

set -e
cd "$(dirname "$0")/.."
if [ "$FINAL" = 1 ]; then OUT="$OUT_FINAL"; PROBE=""; else OUT="$OUT_PROBE"; PROBE=1; fi
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT   # grosse Zwischendateien nicht liegen lassen
mkdir -p ausgabe

text(){ # QUELLE ZIEL
  [ -f "$1" ] || { echo "ABBRUCH: $1 fehlt" >&2; exit 1; }
  if grep -qE '\{\{|PLATZHALTER' "$1"; then
    [ -z "$PROBE" ] && { echo "ABBRUCH: Platzhalter in $1" >&2; exit 1; }
    echo "WARNUNG: Platzhalter in $1" >&2
  fi
  { [ -n "$PROBE" ] && printf '**%s**\n\n' "$STEMPEL"; cat "$1"; } > "$T/q.md"
  md2pdf "$T/q.md" "$2" || { echo "ABBRUCH beim Bauen von $1. Ein aelteres $OUT ist unveraendert und damit veraltet." >&2; exit 1; }; }

scan(){ # QUELLE ZIEL BESCHRIFTUNG : rastern (grau), begradigen, Querformat drehen, beschriften
  rm -f "$T"/s-*.png
  pdftoppm -r "$DPI" -gray -png "$1" "$T/s"   # Seitennummern sind mit Nullen aufgefuellt, Glob sortiert richtig
  local alle=("$T"/s-*.png) k=0 p w h L
  local n=${#alle[@]}
  for p in "${alle[@]}"; do k=$((k+1))
    read -r w h <<<"$(magick identify -format '%w %h' "$p")"
    [ "$w" -gt "$h" ] && magick "$p" -rotate -90 "$p"
    magick "$p" -background white -deskew 40% +repage -gravity center -extent "$(magick identify -format '%wx%h' "$p")" "$p"
    if [ -n "$3" ]; then L="$3, Seite $k von $n"; [ "$n" = 1 ] && L="$3"
      magick "$p" -gravity NorthEast -font "$FONT" -pointsize $((DPI/10)) -undercolor white -fill black -annotate +45+28 " $L " "$p"; fi
    [ -n "$PROBE" ] && magick "$p" -gravity South -font "$FONT" -pointsize $((DPI/10)) -undercolor white -fill black -annotate +0+25 " $STEMPEL " "$p"
  done
  magick "${alle[@]}" -density "$DPI" -units PixelsPerInch -compress zip "$2"; }

seiten(){ pdfinfo "$1" | awk '/^Pages/{print $2}'; }
i=0; n=1; PDFS=(); : > "$T/seiten.txt"
for teil in "${TEILE[@]}"; do
  IFS='|' read -r art quelle label <<<"$teil"; i=$((i+1)); z="$T/teil-$i.pdf"
  case "$art" in
    md)   text "$quelle" "$z" ;;
    scan) scan "$quelle" "$z" "$label" ;;
    *)    echo "ABBRUCH: unbekannte Art '$art'" >&2; exit 1 ;;
  esac
  c=$(seiten "$z"); echo "| $n–$((n+c-1)) | ${label:-$(basename "$quelle")} |" >> "$T/seiten.txt"; n=$((n+c)); PDFS+=("$z")
done
if [ ${#PDFS[@]} = 1 ]; then cp "${PDFS[0]}" "$OUT"; else pdfunite "${PDFS[@]}" "$OUT"; fi

# Seitentabelle und Seiten zum Ausfuellen (Linie ____ oder Wort Unterschrift; reine Scanseiten ohne Text zaehlen nicht)
{ echo "# Seitenübersicht (vom Build erzeugt, nicht von Hand ändern)"; echo
  echo "Paket: \`$OUT\`, $(seiten "$OUT") Seiten"; echo
  echo "| Seiten | Teil |"; echo "|---|---|"; cat "$T/seiten.txt"; echo
  echo "| Seite zum Unterschreiben oder Ausfüllen |"; echo "|---|"
  pdftotext -layout "$OUT" - | awk 'BEGIN{RS="\f"} /____|[Uu]nterschrift/{print "| " NR " |"}'
} > ausgabe/seiten.md
cat ausgabe/seiten.md
echo "Jetzt: Seiten als Bild ansehen, z. B.  pdftoppm -r 60 -png $OUT <Zielordner>/seite"
[ "$VERZEICHNIS" = 1 ] && { python3 tools/verzeichnis.py || echo "Verzeichnis mit Hinweisen (siehe oben)."; }
python3 tools/stil-check.py "$ARBEIT" || echo "Stil-Check meldet KI-Muster im Text (siehe oben, Regeln: tools/STIL.md)."
python3 tools/pflege-check.py || echo "Pflege-Check meldet Befunde (siehe oben)."
