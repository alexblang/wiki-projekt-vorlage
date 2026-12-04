#!/usr/bin/env python3
"""Pflege-Check fuer Rohquellen, Bestand, Wiki, Ergebnisse und Zusammenarbeit. Aendert nichts, meldet nur.
Start: python3 tools/pflege-check.py   (laeuft aus jedem Ordner; Windows: python tools\\pflege-check.py)
Exit 0 = nichts zu tun, 1 = Befunde. PDF-Pruefungen brauchen poppler (pdftotext, pdfinfo)."""
import ast, collections, hashlib, os, re, socket, subprocess, sys, time, urllib.parse

# ===== KONFIGURATION (Pfade ab Projektordner) =====
ROH = ["rohquellen", "_duplikate"]          # alles darin gehoert ins Inventar
BESTAND = []                                # Modus „Bestand bleibt“: vorhandene Ordner und Dateien, die an Ort und Stelle
                                            # als Rohquellen gelten (setzt Claude beim Aufsetzen, Ausgabe von tools/bestand.py)
DUBLETTEN = "_duplikate"
WIKI = "wiki"
ARCHIV = "wiki/archiv"                      # wird nicht geprueft
INVENTAR = "wiki/quellen/inventar.md"
INDEX = "wiki/index.md"
STATUS = "wiki/overview.md"                 # nennt: **Arbeitsfassung:** `wiki/datei.md`
WEGWEISER = "START-HIER.md"
BUILD = "tools/build.py"                    # enthaelt ARBEIT = "wiki/datei.md", TEILE und ERGEBNISSE
PAKET_ENDFASSUNG = "ausgabe/paket.pdf"
PAKET_PROBE = "ausgabe/probe.pdf"
PROBE_WORT = "PROBE"
RESTE = ["{{", "PLATZHALTER", "unbelegt", "TODO", "**", "](", "`", "<<<", ">>>"]
IGNORIEREN = {".DS_Store", "LIESMICH.md"}
GIT_NICHT = ["rohquellen", "_duplikate", "ausgabe"]   # duerfen nie im lokalen Git landen
EINGANG = "rohquellen/eingang"             # hier darf nach dem Ingest nichts liegen bleiben
ZITAT_CHECK = "tools/zitat-check.py"       # dort steht SEITENVERSATZ (gedruckte Seitenzahlen)
SCHEMA = "CLAUDE.md"                       # Zeile „- **Zusammenarbeit:** allein“ oder „gemeinsam …“
BEITRAEGE = "beitraege"                    # je Person ein Ordner; Eingearbeitetes liegt in <person>/erledigt/
SPERRE = "SCHREIBSPERRE.md"                # fuehrt tools/sperre.py
# Sync-Konfliktkopien (Dateiname). Ergaenzbar, z. B. um Rechnernamen der Beteiligten.
KONFLIKT_MUSTER = [
    r"\([^)]*(?:conflicted copy|[Kk]onflikt)[^)]*\)", r"\.sync-conflict-", r"_conflict-",
    r"-(DESKTOP|LAPTOP|PC|NB)-[A-Z0-9]{4,}(?=\.|$)", r"-(?i:MacBook|iMac|Mac-mini)[\w-]*(?=\.[^.]+$)",
]   # „Datei (1).pdf“ meldet nur tools/bestand.py als Verdacht: In Rohquellen ist das oft ein echter Name.
# ==================================================

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
fund = collections.defaultdict(list)

def lies(p):
    if not os.path.isfile(p):
        fund["Erwartete Datei fehlt"].append(p)
        return ""
    with open(p, encoding="utf8") as h:
        return h.read()

SEITE = r"`([^`]+\.pdf)`,? S\. ?(\d+)(?:\s?[–-]\s?(\d+))?"
def zitate(t):
    """(Datei, hoechste Seite) fuer `Datei.pdf` S. N. Bei „S. 3, 7“ zaehlt nur 3."""
    for m in re.finditer(SEITE, t):
        yield m[1], int(m[3] or m[2])
assert list(zitate("`a b.pdf`, S. 4–6 und `c.pdf` S.2")) == [("a b.pdf", 6), ("c.pdf", 2)]

def pdf(befehl):
    return subprocess.run(befehl, capture_output=True, text=True, check=True).stdout
def pdf_seiten(p):
    try:
        m = re.search(r"^Pages:\s+(\d+)", pdf(["pdfinfo", p]), re.M)
    except (OSError, subprocess.CalledProcessError):
        return None
    return int(m[1]) if m else None

# --- 1. Rohquellen gegen Inventar ---
def alle_dateien(wurzel):
    if os.path.isfile(wurzel):
        yield wurzel
    for d, ds, fs in os.walk(wurzel):
        ds[:] = [x for x in ds if not x.startswith(".")]
        for f in fs:
            if f not in IGNORIEREN and not f.startswith(("~$", ".~lock")):
                yield os.path.join(d, f)

bestand = tuple(os.path.normpath(b) for b in BESTAND)
def ist_bestand(p):
    return any(p == b or p.startswith(b + os.sep) for b in bestand)

dateien = {}
for wurzel in ROH + BESTAND:
    for p in alle_dateien(wurzel):
        p = os.path.normpath(p)
        try:
            with open(p, "rb") as h:
                dateien[p] = hashlib.sha256(h.read()).hexdigest()
        except OSError as e:
            fund["Datei nicht lesbar (ausgelagert?)"].append(f"{p}: {e}")

zeilen, serien, vermerkt = {}, [], set()
for z in lies(INVENTAR).splitlines():
    if re.search(r"(?i)duplikat von", z) and (mm := re.match(r"\| `([^`]+)`", z)):
        vermerkt.add(os.path.normpath(mm[1]))   # im Bestand: Dublette nur vermerkt, nicht verschoben
    m = re.match(r"\| `([^`]+)` \|[^|]*\| ?([0-9a-f]{12})? ?\| ?(\d*) ?\|", z)
    if not m:
        continue
    if m[1].endswith("/"):
        serien.append(os.path.normpath(m[1]) + os.sep)
    elif m[2]:
        zeilen[os.path.normpath(m[1])] = (m[2], int(m[3]) if m[3] else None)
    else:
        fund["Inventarzeile ohne Pruefsumme"].append(m[1])
for p, (h, _) in zeilen.items():
    if p.startswith(os.path.normpath(EINGANG) + os.sep):
        fund["Noch im Eingang (einsortieren)"].append(p)
    if not os.path.exists(p):
        fund["Inventar nennt fehlende Datei"].append(p)
    elif p in dateien and dateien[p][:12] != h:
        if ist_bestand(p):   # im Bestand arbeiten andere weiter: neu lesen, kein Alarm
            fund["Bestand geaendert seit dem Einlesen (neu lesen, Inventar und Log nachziehen)"].append(
                f"{p}: Inventar {h}, jetzt {dateien[p][:12]}")
        else:
            fund["ROHQUELLE VERAENDERT (Pruefsumme weicht ab)"].append(f"{p}: Inventar {h}, jetzt {dateien[p][:12]}")
nach_sha = collections.defaultdict(list)
for p, h in dateien.items():
    if p.startswith(tuple(serien)):
        continue
    if p not in zeilen:
        fund["Nicht im Inventar (Ingest noetig)"].append(f"{p} ({h[:12]})")
    if not p.startswith(DUBLETTEN + os.sep):
        nach_sha[h].append(p)
for l in nach_sha.values():
    if len(l) > 1 and any(ist_bestand(p) for p in l):
        if not any(p in vermerkt for p in l):
            fund["Dublette im Bestand (nicht verschieben, im Inventar „Duplikat von …“ vermerken)"].append(" = ".join(sorted(l)))
    elif len(l) > 1:
        fund[f"Neue Dublette (nach {DUBLETTEN}/ verschieben)"].append(" = ".join(sorted(l)))
for p, h in dateien.items():
    if p.startswith(DUBLETTEN + os.sep) and h not in nach_sha:
        fund["Dublette ohne Original"].append(p)

# --- 2. Wiki: Links, Index, Waisen, Seitenzitate ---
m = re.search(r"^SEITENVERSATZ = (\{.*?\})", lies(ZITAT_CHECK) if os.path.exists(ZITAT_CHECK) else "", re.M | re.S)
versatz = {os.path.normpath(k): v for k, v in ast.literal_eval(m[1]).items()} if m else {}
md = sorted(os.path.normpath(os.path.join(d, f)) for d, _, fs in os.walk(WIKI) for f in fs
            if f.endswith(".md") and not os.path.normpath(d).startswith(os.path.normpath(ARCHIV)))
ziele = collections.Counter()
for p in md:
    t = re.sub(r"```.*?```|<!--.*?-->", "", lies(p), flags=re.S)
    if "/tmp/" in t:
        fund["Temp-Pfad im Wiki"].append(p)
    if re.search(r"\[\[[^\]]+\]\]", t):
        fund["Wikilink statt Markdown-Link"].append(p)
    for l in re.findall(r"\[[^\]]*\]\((<[^>]+>|[^)\s]+)\)", t):
        if l.startswith(("http", "mailto:", "#")):
            continue
        ziel = re.sub(r":\d+(-\d+)?$", "", urllib.parse.unquote(l.strip("<>").split("#")[0]))
        z = os.path.normpath(os.path.join(os.path.dirname(p), ziel))
        if os.path.exists(z):
            if z != p:
                ziele[z] += 1
        else:
            fund["Toter Link"].append(f"{p}: {l}")
    for datei, s in zitate(t):
        treffer = [k for k in zeilen if k == datei or os.path.basename(k) == datei]
        if treffer:
            n = zeilen[treffer[0]][1] or pdf_seiten(treffer[0])
            v = versatz.get(os.path.normpath(treffer[0]), 0)
            if n and s > n + v:
                fund["Zitat nennt Seite hinter Dateiende"].append(f"{p}: {datei} S. {s} (reicht bis S. {n + v})")
index = lies(INDEX)
for p in md:
    r = os.path.relpath(p, WIKI)
    if p != os.path.normpath(INDEX):
        if ziele[p] == 0:
            fund["Waisenseite"].append(p)
        if f"({r})" not in index:
            fund["Nicht im Index"].append(p)

# --- 3. Gueltigkeit: Platzhalter, Arbeitsfassung, Ueberholt, Wegweiser ---
for p in ["CLAUDE.md", WEGWEISER, STATUS]:
    offen = sorted(set(re.findall(r"\{\{[^}]+\}\}", lies(p))))
    if offen:
        fund["Platzhalter noch nicht ausgefuellt"].append(f"{p}: {', '.join(offen)}")
status = re.sub(r"<!--.*?-->", "", lies(STATUS), flags=re.S)
fassungen = dict(re.findall(r"\*\*Arbeitsfassung(?: \(([^)]+)\))?:\*\* `([^`]+\.(?:md|pptx|docx))`", status))
arbeit = fassungen.pop("", None)   # Arbeitsfassung des PDF-Pakets; ohne Eintrag gibt es noch keinen Entwurf
for f in [arbeit, *fassungen.values()]:
    if f and not os.path.exists(f):
        fund["Arbeitsfassung laut Uebersicht fehlt"].append(f)
m = re.search(r"^- \*\*Überholt:\*\*(.*)$", status, re.M)
for f in re.findall(r"`([^`]+\.md)`", m[1] if m else ""):
    if os.path.exists(f) and "ÜBERHOLT" not in lies(f)[:600]:
        fund["Ueberholt ohne Kennzeichen oben in der Datei"].append(f)
start = lies(WEGWEISER)
pakete = [p for p in (PAKET_ENDFASSUNG, PAKET_PROBE) if os.path.exists(p)]
if arbeit:
    z = re.search(r"Aktuelle Fassung:(.*)", start)
    if not z or os.path.basename(arbeit) not in z[1]:
        fund["Wegweiser: Aktuelle Fassung passt nicht"].append(f"erwartet {os.path.basename(arbeit)}")
if pakete:
    neuestes = max(pakete, key=os.path.getmtime)
    z = re.search(r"Letztes Paket:(.*)", start)
    if not z or os.path.basename(neuestes) not in z[1]:
        fund["Wegweiser: Letztes Paket passt nicht"].append(f"erwartet {os.path.basename(neuestes)}")

# --- 4. Ergebnisse: Build-Konfiguration, Aktualitaet, Reste, Stempel ---
def konfig(pfad, *namen):
    """Liest Zuweisungen oben aus einem Python-Skript, ohne es auszufuehren."""
    werte = {}
    try:
        for k in ast.parse(lies(pfad)).body:
            if isinstance(k, ast.Assign) and isinstance(k.targets[0], ast.Name) and k.targets[0].id in namen:
                werte[k.targets[0].id] = ast.literal_eval(k.value)
    except (SyntaxError, ValueError) as e:
        fund["Build-Konfiguration nicht lesbar"].append(f"{pfad}: {e}")
    return werte
cfg = konfig(BUILD, "ARBEIT", "TEILE", "ERGEBNISSE", "OUT_PROBE", "OUT_FINAL")
PAKET_PROBE, PAKET_ENDFASSUNG = cfg.get("OUT_PROBE", PAKET_PROBE), cfg.get("OUT_FINAL", PAKET_ENDFASSUNG)
ergebnisse = {e["name"]: e for e in cfg.get("ERGEBNISSE", [])}
for name, f in fassungen.items():
    if name not in ergebnisse:
        fund["Arbeitsfassung ohne Eintrag in ERGEBNISSE"].append(f"{name}: {f} ({BUILD})")
    elif os.path.normpath(ergebnisse[name]["quelle"]) != os.path.normpath(f):
        fund["Build baut nicht die Arbeitsfassung"].append(f"{name}: {BUILD} {ergebnisse[name]['quelle']}, Uebersicht {f}")
for name, e in ergebnisse.items():
    if not os.path.exists(e["quelle"]):
        fund["Build nutzt fehlende Datei"].append(f"{name}: {e['quelle']}")
    for ziel in [os.path.join("ausgabe", x) for x in (os.listdir("ausgabe") if os.path.isdir("ausgabe") else [])
                 if re.match(rf"{re.escape(name)}(-sprechertext)?(-probe)?\.\w+$", x)]:
        endung = ziel.rsplit(".", 1)[1]
        if endung not in [{"sprechertext": "txt"}.get(a, a) for a in e.get("ausgaben", ["pdf"])]:
            fund["Altes Ergebnis, das der Build nicht mehr erzeugt (Nutzer fragen: loeschen oder behalten)"].append(ziel)
        elif os.path.exists(e["quelle"]) and os.path.getmtime(e["quelle"]) > os.path.getmtime(ziel):
            fund["Ergebnis aelter als seine Arbeitsfassung (neu bauen)"].append(f"{ziel} (Quelle {e['quelle']})")
quellen = []
if arbeit:
    if cfg.get("ARBEIT") != arbeit:
        fund["Build baut nicht die Arbeitsfassung"].append(f"{BUILD}: {cfg.get('ARBEIT')}, Uebersicht: {arbeit}")
    quellen = [arbeit, BUILD]
    # weitere Teile aus der Teileliste im Build: "md|pfad" oder "scan|pfad|Beschriftung"
    quellen += [t.split("|")[1] for t in cfg.get("TEILE", []) if "$ARBEIT" not in t and t.count("|") >= 1]
for q in quellen:
    if not os.path.exists(q):
        fund["Build nutzt fehlende Datei"].append(q)
for paket in pakete:
    if paket == PAKET_PROBE and PAKET_ENDFASSUNG in pakete and os.path.getmtime(PAKET_ENDFASSUNG) > os.path.getmtime(paket):
        continue   # alte Probe nach der Endfassung ist egal
    neuer = [q for q in quellen if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(paket)]
    if neuer:  # vergleicht die Aenderungszeit, nicht den Inhalt
        fund[f"{paket} ist aelter als seine Quellen (neu bauen)"] += neuer
    try:
        t = pdf(["pdftotext", "-layout", paket, "-"])
    except (OSError, subprocess.CalledProcessError) as e:
        fund["PDF nicht lesbar"].append(f"{paket}: {e}")
        continue
    reste = [w for w in RESTE if w in t]
    reste += ["# am Zeilenanfang"] if re.search(r"^\s*#+ ", t, re.M) else []
    if reste:
        fund[f"{paket}: Reste im gedruckten Text"].append(", ".join(reste))
    if paket == PAKET_ENDFASSUNG and PROBE_WORT in t:
        fund["ENDFASSUNG traegt Probe-Stempel"].append(paket)
    if paket == PAKET_PROBE and PROBE_WORT not in t:
        fund["Probe-Paket ohne Probe-Stempel (im Textteil)"].append(paket)

# --- 5. Versionierung: allein lokales Git-Repo, gemeinsam Sicherung ausserhalb des geteilten Ordners ---
hinweise = []
m = re.search(r"^- \*\*Zusammenarbeit:\*\*\s*(\S+)", lies(SCHEMA), re.M)
gemeinsam = bool(m and m[1].lower().startswith("gemeinsam"))
def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True)
if gemeinsam:
    if os.path.isdir(".git"):
        hinweise.append("Git-Repo im geteilten Ordner: Sync-Dienste koennen .git beschaedigen. Sicherung laeuft ueber tools/sicherung.py.")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sicherung
        letzte = sicherung.letzte()
        if not letzte or time.time() - os.path.getmtime(letzte) > 24 * 3600:
            hinweise.append("Letzte Sicherung aelter als 24 Stunden oder keine: python3 tools/sicherung.py")
    except ImportError:
        hinweise.append("tools/sicherung.py fehlt: Sicherung nicht geprueft.")
try:
    if gemeinsam:
        pass
    elif git("rev-parse", "--is-inside-work-tree").stdout.strip() != "true" or not os.path.isdir(".git"):
        fund["Kein Git-Repo im Projektordner"].append("git init -b main; tools/projekt.gitignore als .gitignore; committen")
    else:
        drin = [z for z in git("ls-files", "--", *GIT_NICHT).stdout.splitlines() if os.path.basename(z) not in IGNORIEREN]
        if drin:
            fund["Rohquellen oder Pakete im Git (gehoeren nicht hinein)"] += drin[:10]
        if git("remote").stdout.strip():
            fund["Git-Remote gesetzt (Projekt bleibt lokal, nur auf Wunsch des Nutzers)"].append(git("remote", "-v").stdout.split("\n")[0])
        offen = git("status", "--porcelain").stdout.splitlines()
        if offen:
            hinweise.append(f"{len(offen)} Datei(en) nicht committet. Spaetestens am Ende der Session committen.")
except OSError:
    hinweise.append("git nicht gefunden: Versionierung nicht geprueft.")

# --- 6. Zusammenarbeit: Konfliktkopien, offene Dateien, Beitraege, Sperre ---
rechner = socket.gethostname().split(".")[0]
muster = re.compile("|".join(f"(?:{x})" for x in KONFLIKT_MUSTER +
                             ([rf"-{re.escape(rechner)}(?=\.[^.]+$)"] if len(rechner) >= 5 else [])))
for d, ds, fs in os.walk("."):
    ds[:] = [x for x in ds if not x.startswith(".") and os.path.normpath(os.path.join(d, x)) != os.path.normpath(ARCHIV)]
    for f in fs:
        p = os.path.normpath(os.path.join(d, f))
        if f.startswith(("~$", ".~lock")):
            hinweise.append(f"Datei gerade in Office geoeffnet (Sperrdatei): {p}. Nicht gleichzeitig aendern.")
        elif muster.search(f):
            fund["Sync-Konfliktkopie (Inhalt abgleichen, dann eine Fassung behalten)"].append(p)
if os.path.isdir(BEITRAEGE):
    for person in sorted(os.listdir(BEITRAEGE)):
        ordner = os.path.join(BEITRAEGE, person)
        if not os.path.isdir(ordner):
            continue
        for d, ds, fs in os.walk(ordner):
            ds[:] = [x for x in ds if x != "erledigt" and not x.startswith(".")]
            for f in fs:
                if f not in IGNORIEREN and not f.startswith(("~$", ".")):
                    fund["Beitrag nicht eingearbeitet"].append(os.path.join(d, f))
if os.path.exists(SPERRE):
    t = lies(SPERRE)
    wer = re.search(r"^- \*\*Wer:\*\* (.+)$", t, re.M)
    bis = re.search(r"^- \*\*Bis:\*\* (\S+ \S+)", t, re.M)
    if wer and bis:
        hinweise.append(f"Schreibsperre: {wer[1]} bis {bis[1]} (Stand: python3 tools/sperre.py status)")

# Lesefassungen (tools/lesefassung.py): jede Quelle braucht eine aktuelle, sonst liest Claude teuer am Original
lf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lesefassung.py")
if os.path.isfile(lf):
    r = subprocess.run([sys.executable, lf, "--pruefen"], capture_output=True, text=True)
    for z in r.stdout.splitlines():
        if z.strip():
            fund["Lesefassung fehlt oder veraltet (python3 tools/lesefassung.py)"].append(z.split(": ", 1)[-1])

for h in hinweise:
    print("Hinweis: " + h)
for k, l in fund.items():
    print(f"## {k}: {len(l)}")
    print("\n".join("  " + x for x in sorted(l)))
print("OK: nichts zu tun." if not fund else f"{sum(map(len, fund.values()))} Befunde.")
sys.exit(1 if fund else 0)
