#!/usr/bin/env python3
"""Sichert den Arbeitsstand als ZIP ausserhalb des Projektordners. Ersatz fuer Git in gemeinsamen Projekten
(Git-Repos in Sync-Ordnern koennen beschaedigt werden). Gesichert wird, wo allein committet wuerde.
  python3 tools/sicherung.py                 neue Sicherung
  python3 tools/sicherung.py --liste         vorhandene Sicherungen
  python3 tools/sicherung.py --auspacken ZIP entpackt in einen neuen Ordner neben das Projekt zum Vergleichen
Ziel: macOS/Linux ~/.local/share/wiki-projekt/sicherungen/<projekt>/, Windows %LOCALAPPDATA%\\wiki-projekt\\sicherungen\\<projekt>\\
Ueberschreibt nie etwas im Projekt. Rohquellen und Ausgaben kommen nicht hinein (die sichert der Cloud-Dienst)."""
import argparse, datetime, hashlib, os, sys, zipfile

# ===== KONFIGURATION =====
INHALT = ["CLAUDE.md", "START-HIER.md", "wiki", "tools", "formate", "prompts"]
BEITRAG_ENDUNGEN = (".md", ".txt")          # aus beitraege/ nur Texte
BEHALTEN = 50                               # aeltere Sicherungen werden geloescht
# =========================

PROJEKT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def ordner():
    basis = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    kennung = os.path.basename(PROJEKT) + "-" + hashlib.sha256(PROJEKT.encode()).hexdigest()[:6]
    return os.path.join(basis, "wiki-projekt", "sicherungen", kennung)

def liste():
    o = ordner()
    return sorted(os.path.join(o, f) for f in os.listdir(o) if f.endswith(".zip")) if os.path.isdir(o) else []

def letzte():
    l = liste()
    return l[-1] if l else None

def sichern():
    os.makedirs(ordner(), exist_ok=True)
    ziel = os.path.join(ordner(), datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".zip")
    n = 0
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        def rein(p):
            nonlocal n
            z.write(os.path.join(PROJEKT, p), p)
            n += 1
        for eintrag in INHALT + ["beitraege"]:
            voll = os.path.join(PROJEKT, eintrag)
            if os.path.isfile(voll):
                rein(eintrag)
            for d, ds, fs in os.walk(voll):
                ds[:] = [x for x in ds if not x.startswith(".") and x != "__pycache__"]
                for f in fs:
                    if f.startswith(("~$", ".")) or (eintrag == "beitraege" and not f.endswith(BEITRAG_ENDUNGEN)):
                        continue
                    rein(os.path.relpath(os.path.join(d, f), PROJEKT))
    for alt in liste()[:-BEHALTEN]:
        os.remove(alt)
    print(f"Gesichert: {n} Dateien nach {ziel}")

def auspacken(zip_pfad):
    ziel = PROJEKT + "-sicherung-" + os.path.splitext(os.path.basename(zip_pfad))[0]
    if os.path.exists(ziel):
        sys.exit(f"ABBRUCH: {ziel} gibt es schon")
    with zipfile.ZipFile(zip_pfad) as z:
        z.extractall(ziel)
    print(f"Entpackt nach {ziel}. Vergleichen, dann gezielt zurueckholen; der Projektordner ist unveraendert.")

def main():
    ap = argparse.ArgumentParser(description="Sicherung des Arbeitsstands")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--auspacken")
    a = ap.parse_args()
    if a.liste:
        print("\n".join(liste()) or "keine Sicherung")
    elif a.auspacken:
        auspacken(a.auspacken)
    else:
        sichern()

if __name__ == "__main__":
    main()
