#!/usr/bin/env python3
"""Bestandsaufnahme eines Ordners, in dem schon Dateien liegen. Aendert nichts, meldet nur.
Start (vor dem Aufsetzen, aus der Vorlage heraus):
  python3 <vorlage>/tools/bestand.py [ORDNER]          Tabelle aller Dateien mit Vorschlag und Auffaelligkeiten
  python3 <vorlage>/tools/bestand.py [ORDNER] --kurz   nur Zusammenfassung, Empfehlung und BESTAND-Liste
Ergebnis fuer Claude: Vorschlag je Datei (Unterlage oder eigene Arbeit), Empfehlung „Bestand bleibt“ oder „einsortieren“,
und die Liste BESTAND fuer tools/pflege-check.py."""
import argparse, collections, hashlib, os, re, stat, sys

# ===== KONFIGURATION =====
UNTERLAGE = {".pdf", ".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".eml", ".msg", ".csv", ".zip", ".mp3", ".m4a", ".wav", ".mp4", ".mov"}
EIGENE_ARBEIT = {".docx", ".doc", ".pptx", ".ppt", ".key", ".pages", ".md", ".txt", ".xlsx", ".xls", ".numbers", ".odt", ".odp", ".ods", ".rtf"}
ARBEIT_WOERTER = r"(?i)(entwurf|draft|notiz|konzept|gliederung|idee|v\d+\b|final|stand|ueberarb|überarb)"
SYNC_ORTE = r"(?i)(onedrive|sharepoint|dropbox|google ?drive|mobile documents|icloud|nextcloud|box sync)"
KONFLIKT = r"(?i)(\([^)]*(conflicted copy|konflikt)[^)]*\)|\.sync-conflict-|_conflict-|-(desktop|laptop|pc|nb)-[a-z0-9]{4,}(?=\.|$)| \(\d+\)(?=\.[^.]+$))"
VORLAGE = {"CLAUDE.md", "KOCHBUCH.md", "START-HIER.md", "README.md", "wiki", "tools", "prompts", "formate", "rohquellen",
           "ausgabe", "beitraege", "_duplikate", "SCHREIBSPERRE.md", ".gitignore"}
UEBERSPRINGEN = {".DS_Store", "Thumbs.db", "desktop.ini", ".git", "__pycache__", ".obsidian", ".claude"}
# =========================

def ausgelagert(p, st):
    """Cloud-Platzhalter: iCloud .icloud-Dateien, Windows Offline-/Abruf-Attribute."""
    if p.endswith(".icloud"):
        return True
    attr = getattr(st, "st_file_attributes", 0)
    return bool(attr & (getattr(stat, "FILE_ATTRIBUTE_OFFLINE", 0x1000) | 0x400000 | 0x40000))

def dateien_in(ordner):
    for d, ds, fs in os.walk(ordner):
        ds[:] = [x for x in ds if x not in UEBERSPRINGEN]
        for f in fs:
            if f not in UEBERSPRINGEN:
                yield os.path.join(d, f)

def main():
    ap = argparse.ArgumentParser(description="Bestandsaufnahme ohne Aenderung")
    ap.add_argument("ordner", nargs="?", default=".")
    ap.add_argument("--kurz", action="store_true")
    a = ap.parse_args()
    wurzel = os.path.abspath(a.ordner)
    if not os.path.isdir(wurzel):
        sys.exit(f"ABBRUCH: {wurzel} ist kein Ordner")
    os.chdir(wurzel)
    eintraege = sorted(e for e in os.listdir(".") if e not in UEBERSPRINGEN)
    wiki_projekt = os.path.isfile("CLAUDE.md") and "Schema: Wiki-Projekt" in open("CLAUDE.md", encoding="utf8", errors="replace").read(400)
    hinweise, zeilen, nach_sha = [], [], collections.defaultdict(list)
    zaehler = collections.Counter()
    if re.search(SYNC_ORTE, wurzel) or wurzel.startswith("\\\\"):
        hinweise.append("Ordner liegt in einem Cloud-Sync- oder Netzwerkordner. Ordner auf „Immer auf diesem Gerät behalten“ "
                        "stellen; Git nur im Modus allein und ausserhalb des Sync-Ordners.")
    if os.path.isdir(".git"):
        hinweise.append("Ordner ist schon ein Git-Repo: nichts neu anlegen.")
    if os.path.isfile("CLAUDE.md"):
        hinweise.append("CLAUDE.md vorhanden: " + ("Wiki-Projekt, nur fehlende Teile nachholen." if wiki_projekt
                        else "KEIN Wiki-Projekt. Stopp und den Nutzer fragen."))
    for e in eintraege:
        if wiki_projekt and e in VORLAGE:
            continue
        pfade = [e] if os.path.isfile(e) else list(dateien_in(e))
        for p in sorted(pfade):
            name = os.path.basename(p)
            st = os.stat(p)
            endung = os.path.splitext(name)[1].lower()
            flags = []
            if name.startswith(("~$", ".~lock")):
                flags.append("Office-Sperrdatei (jemand hat die Datei offen)")
            if re.search(KONFLIKT, name):
                flags.append("Sync-Konfliktkopie?")
            sha = ""
            if ausgelagert(p, st):
                flags.append("ausgelagert (erst herunterladen)")
            else:
                try:
                    with open(p, "rb") as h:
                        sha = hashlib.sha256(h.read()).hexdigest()
                    nach_sha[sha].append(p)
                except OSError as err:
                    flags.append(f"nicht lesbar: {err.strerror}")
            if name.startswith(("~$", ".~lock")):
                art = "Sperrdatei, nicht einlesen"
            elif endung in EIGENE_ARBEIT:
                art = "eigene Arbeit" if re.search(ARBEIT_WOERTER, name) else "eigene Arbeit?"
            elif endung in UNTERLAGE:
                art = "Unterlage"
            else:
                art = "unklar"
            zaehler[art.rstrip("?")] += 1
            zeilen.append((p, st.st_size, art, sha[:12], ", ".join(flags)))
    dubletten = [l for l in nach_sha.values() if len(l) > 1]
    unterordner = [e for e in eintraege if os.path.isdir(e) and not (wiki_projekt and e in VORLAGE)]
    bestand = [e for e in eintraege if e not in VORLAGE and not e.startswith(("~$", ".~lock"))]

    if not a.kurz:
        print("| Datei | Größe | Vorschlag | SHA-256 (12) | Auffällig |")
        print("|---|---|---|---|---|")
        for p, groesse, art, sha, f in zeilen:
            print(f"| `{p}` | {groesse / 1024:.0f} KB | {art} | {sha} | {f} |")
        print()
    print(f"Ordner: {wurzel}")
    print(f"Dateien: {len(zeilen)} (Unterlagen {zaehler['Unterlage']}, eigene Arbeit {zaehler['eigene Arbeit']}, "
          f"unklar {zaehler['unklar']}), Unterordner oben: {len(unterordner)}")
    for l in dubletten:
        print("Dublette (gleiche Prüfsumme): " + " = ".join(sorted(l)))
    auffaellig = [z for z in zeilen if z[4]]
    for p, _, _, _, f in auffaellig[:30]:
        print(f"Auffällig: {p}: {f}")
    for h in hinweise:
        print("Hinweis: " + h)
    if not zeilen:
        print("Empfehlung: leerer Ordner, normal aufsetzen.")
    elif unterordner or any("Sync" in h for h in hinweise):
        print("Empfehlung: „Bestand bleibt, wo er liegt“ (Unterordner vorhanden oder geteilter Ordner).")
    else:
        print("Empfehlung: „einsortieren“ (nur lose Dateien obenauf), sofern niemand sonst den Ordner nutzt.")
    print("BESTAND fuer tools/pflege-check.py (nur Modus „Bestand bleibt“):")
    print("BESTAND = [" + ", ".join(f'"{b}"' for b in bestand) + "]")

if __name__ == "__main__":
    main()
