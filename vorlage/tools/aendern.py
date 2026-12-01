#!/usr/bin/env python3
"""Textaenderungen mit Ankerpruefung: Jeder alte Text muss GENAU EINMAL vorkommen, sonst wird NICHTS geaendert.
Start im Projektordner:
    python3 tools/aendern.py wiki/entwurf.md wiki/aenderung.txt --probe    (nur pruefen)
    python3 tools/aendern.py wiki/entwurf.md wiki/aenderung.txt            (aendern)

Aufbau der Aenderungsdatei (beliebig viele Bloecke; ausserhalb darf nur Leeres oder # Kommentar stehen):
    === ALT
    alter Text, auch mehrzeilig, woertlich
    === NEU
    neuer Text (leer = streichen)
    === ENDE
Die Bloecke wirken nacheinander: Jeder wird gegen den Stand nach den vorherigen geprueft.
Zeilenumbrueche zaehlen mit. Der letzte Umbruch vor „=== NEU“ und „=== ENDE“ gehoert nicht zum Text.
Exit 0 = geaendert bzw. Probe bestanden, 1 = Anker passt nicht, 2 = Aufruf oder Datei fehlerhaft."""
import argparse, difflib, os, re, sys, tempfile

# ===== KONFIGURATION (Pfade ab Projektordner) =====
ERLAUBT = ["wiki", "START-HIER.md"]        # nur hier darf geaendert werden (nie Rohquellen)
GESPERRT = ["wiki/archiv"]                  # eingefrorene Kopien
# ==================================================

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def ende(code, text):
    print(text)
    sys.exit(code)

def unter(pfad, wurzeln):
    echt = os.path.realpath(pfad)
    return any(echt == os.path.realpath(w) or echt.startswith(os.path.realpath(w) + os.sep) for w in wurzeln)

def bloecke(text):
    erg, zustand, alt, neu = [], None, [], []
    for nr, zeile in enumerate(text.split("\n"), 1):
        marke = zeile.rstrip()
        if marke in ("=== ALT", "=== NEU", "=== ENDE"):
            soll = {None: "=== ALT", "alt": "=== NEU", "neu": "=== ENDE"}[zustand]
            if marke != soll:
                ende(2, f"ABBRUCH: Zeile {nr} der Aenderungsdatei: „{marke}“, erwartet „{soll}“.")
            if marke == "=== ENDE":
                erg.append(("\n".join(alt), "\n".join(neu)))
                zustand, alt, neu = None, [], []
            else:
                zustand = "alt" if marke == "=== ALT" else "neu"
        elif zustand == "alt":
            alt.append(zeile)
        elif zustand == "neu":
            neu.append(zeile)
        elif zeile.strip() and not zeile.startswith("#"):
            ende(2, f"ABBRUCH: Zeile {nr} der Aenderungsdatei steht ausserhalb eines Blocks: „{zeile[:60]}“")
    if zustand:
        ende(2, "ABBRUCH: Letzter Block ist nicht mit „=== ENDE“ abgeschlossen.")
    if not erg:
        ende(2, "ABBRUCH: Keine Bloecke gefunden.")
    return erg

def stellen(text, such):
    """Alle Anfangsstellen, auch ueberlappende."""
    return [m.start() for m in re.finditer("(?=" + re.escape(such) + ")", text)]

def lies(pfad):
    try:
        with open(pfad, "rb") as h:
            return h.read()
    except OSError as e:
        ende(2, f"ABBRUCH: {e}")

def main():
    ap = argparse.ArgumentParser(description="Aendern mit Ankerpruefung")
    ap.add_argument("datei")
    ap.add_argument("aenderungen")
    ap.add_argument("--probe", action="store_true", help="nur pruefen und Unterschied zeigen")
    a = ap.parse_args()
    # Pfade gelten ab Projektordner
    if not unter(a.datei, ERLAUBT) or unter(a.datei, GESPERRT):
        ende(2, f"ABBRUCH: {a.datei} darf nicht geaendert werden (erlaubt: {', '.join(ERLAUBT)}; gesperrt: {', '.join(GESPERRT)}).")
    vorher = lies(a.datei)
    try:
        roh = vorher.decode("utf-8")
        auftrag = lies(a.aenderungen).decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError as e:
        ende(2, f"ABBRUCH: Datei ist nicht UTF-8: {e}")
    windows = "\r\n" in roh
    alt_text = roh.replace("\r\n", "\n")
    text, fehler = alt_text, []
    liste = bloecke(auftrag)
    for i, (alt, neu) in enumerate(liste, 1):
        kurz = alt.replace("\n", " ⏎ ")[:70]
        if not alt.strip():
            fehler.append(f"Block {i}: ALT ist leer.")
        elif alt == neu:
            fehler.append(f"Block {i}: ALT und NEU sind gleich: „{kurz}“")
        else:
            orte = stellen(text, alt)
            if len(orte) == 1:
                text = text.replace(alt, neu, 1)
            elif not orte:
                fehler.append(f"Block {i}: nicht gefunden: „{kurz}“")
            else:
                zeilen = ", ".join(str(text.count("\n", 0, o) + 1) for o in orte)
                fehler.append(f"Block {i}: {len(orte)}-mal gefunden (Zeilen {zeilen}): „{kurz}“")
    if fehler:
        ende(1, "NICHTS GEAENDERT.\n" + "\n".join(fehler))
    print("\n".join(difflib.unified_diff(alt_text.split("\n"), text.split("\n"), "alt", "neu", lineterm="", n=1)))
    if a.probe:
        ende(0, f"PROBE: {len(liste)} Block/Bloecke passen. Nichts geschrieben.")
    if lies(a.datei) != vorher:            # hat inzwischen jemand anders geschrieben?
        ende(1, "NICHTS GEAENDERT. Die Datei wurde waehrenddessen veraendert. Neu starten.")
    ziel = os.path.realpath(a.datei)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(ziel), prefix=".aendern-")
    try:                                   # erst vollstaendig daneben schreiben, dann in einem Schritt ersetzen
        with os.fdopen(fd, "wb") as h:
            h.write((text.replace("\n", "\r\n") if windows else text).encode("utf-8"))
        os.chmod(tmp, os.stat(ziel).st_mode & 0o777)
        os.replace(tmp, ziel)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print(f"GEAENDERT: {a.datei}, {len(liste)} Block/Bloecke. Jetzt in wiki/aenderungen.md eintragen (Nummer, Status).")

if __name__ == "__main__":
    main()
