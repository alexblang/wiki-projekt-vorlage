#!/usr/bin/env python3
"""Schreibsperre fuer gemeinsame Projekte (Cloud-Ordner, Netzlaufwerk). Wer die Sperre hat, darf das Wiki aendern;
alle anderen lesen und liefern nach beitraege/<name>/ zu.
  python3 tools/sperre.py status                 wer schreibt gerade? Exit 0 = frei oder eigene, 2 = fremd und aktiv
  python3 tools/sperre.py nehmen [--stunden 3]   Sperre nehmen (eine abgelaufene darf uebernommen werden)
  python3 tools/sperre.py verlaengern [--stunden 3]
  python3 tools/sperre.py pruefen                vor jedem Schreiben: Exit 0 nur mit eigener, gueltiger Sperre
                                                 (verlaengert von selbst, wenn weniger als 30 Minuten bleiben)
  python3 tools/sperre.py abgeben                am Ende der Session
Name: --name, sonst Umgebungsvariable WIKI_NAME, sonst Zeile „Name: …“ in ~/.config/wiki-projekt/umfeld.md.
Grenze: Die Sperre ist eine Absprache ueber eine Datei, kein technisches Schloss. Der Sync braucht Sekunden bis Minuten.
Nehmen zwei fast gleichzeitig, entsteht eine Konfliktkopie; der Pflege-Check meldet sie."""
import argparse, datetime, os, re, socket, sys, time

# ===== KONFIGURATION =====
DATEI = "SCHREIBSPERRE.md"
STUNDEN = 3                         # Vorgabe fuer nehmen und verlaengern
WARTEN_S = 3                        # nach dem Schreiben kurz warten und nachlesen
UMFELD = os.path.join(os.path.expanduser("~"), ".config", "wiki-projekt", "umfeld.md")
# =========================

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FORMAT = "%Y-%m-%d %H:%M %z"

def jetzt():
    return datetime.datetime.now().astimezone().replace(second=0, microsecond=0)

def name(arg):
    if arg:
        return arg.strip()
    if os.environ.get("WIKI_NAME"):
        return os.environ["WIKI_NAME"].strip()
    if os.path.isfile(UMFELD):
        with open(UMFELD, encoding="utf8") as h:
            m = re.search(r"^\W*Name:\**\s*(.+?)\s*$", h.read(), re.M)
            if m:
                return m[1]
    sys.exit("ABBRUCH: Name unbekannt. --name NAME angeben oder „Name: …“ in " + UMFELD + " eintragen.")

def lesen():
    if not os.path.isfile(DATEI):
        return None
    with open(DATEI, encoding="utf8") as h:
        t = h.read()
    f = dict(re.findall(r"^- \*\*(\w+):\*\* (.+)$", t, re.M))
    if f.get("Wer", "frei") == "frei":
        return None
    try:
        f["bis"] = datetime.datetime.strptime(f["Bis"], FORMAT)
    except (KeyError, ValueError):
        f["bis"] = jetzt()          # unlesbar gilt als abgelaufen
    return f

def schreiben(wer, bis=None, notiz=""):
    kopf = ("# Schreibsperre\n\n> Nur `tools/sperre.py` ändert diese Datei. Wer hier steht, darf das Wiki ändern. "
            "Alle anderen lesen und legen Beiträge nach `beitraege/<name>/`.\n\n")
    if wer is None:
        rumpf = f"- **Wer:** frei\n- **Seit:** {jetzt().strftime(FORMAT)}\n"
    else:
        rumpf = (f"- **Wer:** {wer}\n- **Rechner:** {socket.gethostname().split('.')[0]}\n"
                 f"- **Seit:** {jetzt().strftime(FORMAT)}\n- **Bis:** {bis.strftime(FORMAT)}\n")
    tmp = DATEI + ".tmp"
    with open(tmp, "w", encoding="utf8") as h:
        h.write(kopf + rumpf + (f"\n{notiz}\n" if notiz else ""))
    os.replace(tmp, DATEI)

def main():
    ap = argparse.ArgumentParser(description="Schreibsperre")
    ap.add_argument("aktion", choices=["status", "nehmen", "verlaengern", "pruefen", "abgeben"])
    ap.add_argument("--name")
    ap.add_argument("--stunden", type=float, default=STUNDEN)
    ap.add_argument("--erzwingen", action="store_true", help="fremde, noch aktive Sperre brechen (nur nach Absprache)")
    a = ap.parse_args()
    s = lesen()
    aktiv = s is not None and s["bis"] > jetzt()
    if a.aktion == "status":
        if not s:
            print("frei")
            sys.exit(0)
        zustand = "aktiv" if aktiv else "ABGELAUFEN (darf uebernommen werden)"
        print(f"{s['Wer']} auf {s.get('Rechner', '?')}, seit {s.get('Seit', '?')}, bis {s.get('Bis', '?')}: {zustand}")
        try:
            ich = name(a.name)
        except SystemExit:
            ich = None
        sys.exit(2 if aktiv and ich != s["Wer"] else 0)
    ich = name(a.name)
    eigen = s is not None and s["Wer"] == ich
    bis = jetzt() + datetime.timedelta(hours=a.stunden)
    if a.aktion == "nehmen":
        if aktiv and not eigen and not a.erzwingen:
            print(f"BELEGT: {s['Wer']} schreibt bis {s['Bis']}. Nur lesen, Beitrag nach beitraege/{ich}/.")
            sys.exit(2)
        notiz = f"Übernommen von {s['Wer']} (Sperre bis {s['Bis']})." if s and not eigen else ""
        schreiben(ich, bis, notiz)
        time.sleep(WARTEN_S)
        n = lesen()
        if not n or n["Wer"] != ich:
            print(f"KONFLIKT: Sperre wurde inzwischen von {n and n['Wer']} genommen. Nur lesen.")
            sys.exit(2)
        print(f"Sperre genommen: {ich} bis {bis.strftime(FORMAT)}")
    elif a.aktion == "pruefen":
        if not (eigen and aktiv):
            wer = f"{s['Wer']} bis {s['Bis']}" if s else "niemand"
            print(f"NICHT SCHREIBEN: Die Sperre hat {wer}. Erst nehmen (python3 tools/sperre.py nehmen) oder Beitrag schreiben.")
            sys.exit(2)
        if s["bis"] - jetzt() < datetime.timedelta(minutes=30):
            schreiben(ich, bis)
            print(f"Sperre gilt, verlaengert bis {bis.strftime(FORMAT)}")
        else:
            print(f"Sperre gilt bis {s['Bis']}")
    elif a.aktion == "verlaengern":
        if not eigen:
            sys.exit(f"ABBRUCH: Die Sperre gehoert nicht {ich}.")
        schreiben(ich, bis)
        print(f"Verlaengert bis {bis.strftime(FORMAT)}")
    elif a.aktion == "abgeben":
        if s and not eigen and not a.erzwingen:
            sys.exit(f"ABBRUCH: Die Sperre gehoert {s['Wer']}, nicht {ich}.")
        schreiben(None)
        print("Sperre abgegeben: frei")

if __name__ == "__main__":
    main()
