#!/bin/bash
# Teilt das Endpaket in Upload-Dateien: je Datei hoechstens MAX_MB, insgesamt hoechstens MAX_DATEIEN Dateien.
# Geteilt wird bevorzugt an den Grenzen der Teile (Tabelle in ausgabe/seiten.md, schreibt build.py); nur ein Teil,
# der allein zu gross ist, wird mitten durch geteilt (Meldung). Nichts wird komprimiert oder veraendert:
# pdfseparate und pdfunite kopieren die Seiten. Rohquellen und Paket werden nur gelesen.
#
# Start im Projektordner (das Skript wechselt selbst dorthin; Pfade gelten ab dem Projektordner):
#   bash tools/upload-split.sh [--paket PDF] [--datum JJJJ-MM-TT] [--art TEXT] [--thema TEXT] [--out ORDNER] [--force] [--probe]
#   --paket   Paket (Vorgabe: ausgabe/paket.pdf, die Endfassung)
#   --datum   Datum im Dateinamen (Vorgabe: heute)
#   --art     Dokumentart im Dateinamen (ueberschreibt DOKUMENTART), --thema ebenso (THEMA)
#   --out     Ausgabeordner (ueberschreibt UPLOAD_ORDNER)
#   --force   den Ordner UPLOAD_ORDNER vorher leeren (alle *.pdf darin loeschen); sonst Abbruch, wenn dort PDFs liegen
#   --probe   auch ein Probe-Paket (mit Stempel) zulassen, nur zum Testen
# Exit 0 = geteilt und geprueft, 1 = Grenzen nicht einzuhalten oder Pruefung fehlgeschlagen (es bleibt nichts liegen),
# 2 = Aufruf oder Konfiguration falsch.
# Pruefungen am Ende: Seitensumme = Paket, jede Datei unter der Grenze, Text aller Dateien zusammen = Text des Pakets.
# Braucht: poppler (pdfinfo, pdfseparate, pdfunite, pdftotext), shasum.
# Grenzen: die Dateigroesse wird am echten Ergebnis gemessen. Eine einzelne Seite ueber MAX_MB bricht ab (komprimieren
# ist hier nicht vorgesehen: Scan mit niedrigerem DPI neu bauen). Lesezeichen und Formulare gehen beim Teilen verloren.

# ===== KONFIGURATION (Pfade ab Projektordner) =====
PAKET_STANDARD="ausgabe/paket.pdf"
SEITEN_TABELLE="ausgabe/seiten.md"         # vom Build; nennt die Teile mit Seitenbereich
UPLOAD_ORDNER="ausgabe/upload"
MAX_MB="9.5"                               # je Datei, 1 MB = 1048576 Byte
MAX_DATEIEN="6"
# Platzhalter: {datum} {art} {thema} {k} (laufende Nummer) {n} (Gesamtzahl)
NAME_MUSTER="{datum}_{art}_{thema}_Teil-{k}-von-{n}.pdf"
DOKUMENTART=""                             # z. B. "Antrag"   (keine Leer- und Sonderzeichen)
THEMA=""                                   # z. B. "Beispielvorgang"
# ==================================================

set -e
SELBST="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"   # fuer --help, vor dem Ordnerwechsel
cd "$(dirname "$0")/.."
fehler(){ echo "FEHLER: $*" >&2; exit 2; }
PAKET="$PAKET_STANDARD"; DATUM="$(date +%F)"; FORCE=""; PROBE=""
while [ $# -gt 0 ]; do case "$1" in
  --paket) PAKET="$2"; shift 2;; --datum) DATUM="$2"; shift 2;; --art) DOKUMENTART="$2"; shift 2;; --thema) THEMA="$2"; shift 2;;
  --out) UPLOAD_ORDNER="$2"; shift 2;; --force) FORCE=1; shift;; --probe) PROBE=1; shift;;
  -h|--help) sed -n '2,/^# =====/p' "$SELBST" | sed '$d' | sed 's/^# \{0,1\}//'; exit 0;;
  *) fehler "unbekannte Option: $1 (--help zeigt alle)";; esac; done
for t in pdfinfo pdfseparate pdfunite pdftotext shasum; do command -v $t >/dev/null || fehler "Werkzeug fehlt: $t"; done

[ -n "$DOKUMENTART" ] && [ -n "$THEMA" ] || fehler "DOKUMENTART und THEMA sind leer: oben in tools/upload-split.sh eintragen oder --art und --thema angeben"
echo "$DATUM" | grep -Eq '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' || fehler "Datum nicht im Format JJJJ-MM-TT: $DATUM"
for w in "$DOKUMENTART" "$THEMA"; do case "$w" in *[!A-Za-z0-9._-]*) fehler "'$w' enthaelt Leer- oder Sonderzeichen (erlaubt: Buchstaben, Ziffern, . _ -); Umlaute als ae/oe/ue";; esac; done
case "$NAME_MUSTER" in *"{k}"*"{n}"*|*"{n}"*"{k}"*) ;; *) fehler "NAME_MUSTER braucht {k} und {n}";; esac
LIMIT=$(awk -v m="$MAX_MB" 'BEGIN{printf "%d", m*1048576}'); [ "$LIMIT" -gt 0 ] || fehler "MAX_MB unbrauchbar: $MAX_MB"
case "$MAX_DATEIEN" in ""|*[!0-9]*|0) fehler "MAX_DATEIEN unbrauchbar: $MAX_DATEIEN";; esac

[ -f "$PAKET" ] || fehler "Paket nicht gefunden: $PAKET (erst python3 tools/build.py --final)"
case "$(basename "$PAKET")" in *probe*|*PROBE*) [ -n "$PROBE" ] || fehler "$PAKET ist ein Probe-Paket (Stempel). Erst python3 tools/build.py --final, oder --probe bewusst angeben.";; esac
seiten(){ pdfinfo "$1" | awk '/^Pages/{print $2}'; }
gross(){ wc -c < "$1" | tr -d ' '; }
N=$(seiten "$PAKET"); [ "$N" -gt 0 ] || fehler "Paket nicht lesbar: $PAKET"

if [ -d "$UPLOAD_ORDNER" ] && ls "$UPLOAD_ORDNER"/*.pdf >/dev/null 2>&1; then
  [ -n "$FORCE" ] || fehler "In $UPLOAD_ORDNER liegen schon PDFs (--force leert den Ordner vorher)"
fi

T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
pdfseparate "$PAKET" "$T/p-%d.pdf"

# --- Einheiten: Teile aus der Tabelle, sonst jede Seite einzeln ---
VON=(); BIS=(); NAMEN=(); TABELLE_OK=""
if [ -f "$SEITEN_TABELLE" ] && grep -q "Paket: \`$PAKET\`" "$SEITEN_TABELLE"; then
  while IFS='|' read -r a b; do VON+=("$a"); BIS+=("$b"); done < <(sed -nE 's/^\| ([0-9]+)–([0-9]+) \|.*/\1|\2/p' "$SEITEN_TABELLE")
  last=$(( ${#BIS[@]} - 1 ))
  if [ ${#VON[@]} -gt 0 ] && [ "${VON[0]}" = 1 ] && [ "${BIS[$last]}" = "$N" ]; then TABELLE_OK=1; fi
fi
if [ -z "$TABELLE_OK" ]; then
  echo "Hinweis: $SEITEN_TABELLE passt nicht zu $PAKET (oder fehlt): geteilt wird an beliebigen Seiten, nicht an Teilgrenzen." >&2
  VON=(); BIS=(); for ((i=1; i<=N; i++)); do VON+=("$i"); BIS+=("$i"); done
fi
NE=${#VON[@]}

# Groesse einer Seitenfolge von..bis, gemessen am echten Ergebnis
messe(){ local i l=(); for ((i=$1; i<=$2; i++)); do l+=("$T/p-$i.pdf"); done
  if [ ${#l[@]} = 1 ]; then gross "${l[0]}"; else pdfunite "${l[@]}" "$T/trial.pdf"; gross "$T/trial.pdf"; fi; }
passt(){ [ "$(messe "$1" "$2")" -le "$LIMIT" ]; }

# --- Planen (gierig: so viele Teile wie moeglich in eine Datei) ---
GV=(); GB=(); MITTEN=()
i=0
while [ $i -lt $NE ]; do
  if passt "${VON[$i]}" "${BIS[$i]}"; then
    s=${VON[$i]}; e=${BIS[$i]}; j=$((i+1))
    while [ $j -lt $NE ] && passt "$s" "${BIS[$j]}"; do e=${BIS[$j]}; j=$((j+1)); done
    GV+=("$s"); GB+=("$e"); MITTEN+=(""); i=$j
  else
    echo "Hinweis: Teil auf S. ${VON[$i]}–${BIS[$i]} ist allein groesser als $MAX_MB MB und wird mitten geteilt." >&2
    p=${VON[$i]}
    while [ "$p" -le "${BIS[$i]}" ]; do
      passt "$p" "$p" || { echo "FEHLER: Seite $p allein ist groesser als $MAX_MB MB. Komprimieren ist nicht vorgesehen: Scan mit kleinerem DPI neu bauen." >&2; exit 1; }
      q=$p; while [ "$q" -lt "${BIS[$i]}" ] && passt "$p" $((q+1)); do q=$((q+1)); done
      GV+=("$p"); GB+=("$q"); MITTEN+=(1); p=$((q+1))
    done
    i=$((i+1))
  fi
done
K=${#GV[@]}
echo "Plan: $K Datei(en) aus $N Seiten (Grenze $MAX_MB MB, hoechstens $MAX_DATEIEN Dateien)"
if [ "$K" -gt "$MAX_DATEIEN" ]; then
  for ((k=0; k<K; k++)); do echo "  S. ${GV[$k]}–${GB[$k]}" >&2; done
  echo "FEHLER: $K Dateien noetig, erlaubt sind $MAX_DATEIEN. Es wurde nichts geschrieben und nichts geloescht. Moeglich: Scan-DPI senken (DPI in tools/build.py), Anlagen nachreichen oder MAX_DATEIEN mit dem Portal klaeren." >&2
  exit 1
fi

# --- Schreiben ---
[ -z "$FORCE" ] || { mkdir -p "$UPLOAD_ORDNER"; rm -f "$UPLOAD_ORDNER"/*.pdf; }
mkdir -p "$UPLOAD_ORDNER"
ROWS=(); SUM=0; FEHLT=""
name(){ local n="$NAME_MUSTER"; n="${n//\{datum\}/$DATUM}"; n="${n//\{art\}/$DOKUMENTART}"; n="${n//\{thema\}/$THEMA}"; n="${n//\{k\}/$1}"; n="${n//\{n\}/$K}"; echo "$n"; }
for ((k=0; k<K; k++)); do
  f="$UPLOAD_ORDNER/$(name $((k+1)))"
  l=(); for ((i=${GV[$k]}; i<=${GB[$k]}; i++)); do l+=("$T/p-$i.pdf"); done
  if [ ${#l[@]} = 1 ]; then cp "${l[0]}" "$f"; else pdfunite "${l[@]}" "$f"; fi
  c=$(seiten "$f"); b=$(gross "$f"); SUM=$((SUM+c))
  [ "$c" = $(( ${GB[$k]} - ${GV[$k]} + 1 )) ] || FEHLT="$FEHLT Seitenzahl von $(basename "$f") weicht ab."
  [ "$b" -le "$LIMIT" ] || FEHLT="$FEHLT $(basename "$f") ist ${b} Byte, ueber der Grenze."
  ROWS+=("$(basename "$f")|S. ${GV[$k]}–${GB[$k]}|$c|$(awk -v b=$b 'BEGIN{printf "%.1f", b/1048576}')|$(shasum -a 256 "$f" | cut -c1-12)${MITTEN[$k]:+|mitten im Teil}")
done
[ "$SUM" = "$N" ] || FEHLT="$FEHLT Seitensumme $SUM ist nicht $N."
# Text aller Dateien zusammen = Text des Pakets (faengt verlorene oder vertauschte Seiten)
alle=(); for ((k=0; k<K; k++)); do alle+=("$UPLOAD_ORDNER/$(name $((k+1)))"); done
if [ "$(pdftotext "$PAKET" - | shasum | cut -c1-40)" != "$(for f in "${alle[@]}"; do pdftotext "$f" -; done | shasum | cut -c1-40)" ]; then FEHLT="$FEHLT Text der Upload-Dateien weicht vom Paket ab."; fi

{ echo "Datei|Paketseiten|Seiten|MB|SHA-256 (12)"; printf '%s\n' "${ROWS[@]}"; } | column -t -s'|'
if [ -n "$FEHLT" ]; then rm -f "${alle[@]}"; echo "FEHLER:$FEHLT Dateien geloescht." >&2; exit 1; fi
echo "OK: $K Datei(en) in $UPLOAD_ORDNER, zusammen $N Seiten wie das Paket."
