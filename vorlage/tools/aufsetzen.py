#!/usr/bin/env python3
"""Kopiert die Vorlage in einen Projektordner, ohne etwas zu ueberschreiben. Ersetzt rsync (macOS, Windows, Linux).
Start aus der Vorlage heraus:
  python3 <vorlage>/tools/aufsetzen.py ZIELORDNER [--probe]
--probe zeigt nur, was kopiert wuerde und was schon da ist. Die README.md der Vorlage (Startanleitung) bleibt draussen."""
import argparse, os, shutil, sys

VORLAGE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
AUSLASSEN = {"README.md"}                     # nur auf oberster Ebene
NIE = {".DS_Store", "Thumbs.db", "__pycache__", ".git"}

def main():
    ap = argparse.ArgumentParser(description="Vorlage in Projektordner kopieren (ohne Ueberschreiben)")
    ap.add_argument("ziel")
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    ziel = os.path.abspath(a.ziel)
    if ziel == VORLAGE or ziel.startswith(VORLAGE + os.sep):
        sys.exit("ABBRUCH: Ziel liegt in der Vorlage selbst")
    neu, da = [], []
    for d, ds, fs in os.walk(VORLAGE):
        ds[:] = [x for x in ds if x not in NIE]
        rel = os.path.relpath(d, VORLAGE)
        for f in fs:
            if f in NIE or (rel == "." and f in AUSLASSEN):
                continue
            r = os.path.normpath(os.path.join(rel, f))
            (da if os.path.exists(os.path.join(ziel, r)) else neu).append(r)
    if not a.probe:
        for r in neu:
            os.makedirs(os.path.dirname(os.path.join(ziel, r)) or ziel, exist_ok=True)
            shutil.copy2(os.path.join(VORLAGE, r), os.path.join(ziel, r))
        for leer in ["rohquellen/eingang", "ausgabe", "beitraege"]:
            os.makedirs(os.path.join(ziel, leer), exist_ok=True)
    print(f"{'Wuerde kopieren' if a.probe else 'Kopiert'}: {len(neu)} Dateien nach {ziel}")
    if da:
        print(f"Schon vorhanden, NICHT ueberschrieben ({len(da)}):")
        print("\n".join("  " + r for r in sorted(da)))

if __name__ == "__main__":
    main()
