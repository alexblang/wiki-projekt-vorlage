#!/usr/bin/env python3
"""Pflege-Check fuer Rohquellen, Wiki und Paket. Aendert nichts, meldet nur.
Start: python3 tools/pflege-check.py   (laeuft aus jedem Ordner)
Exit 0 = nichts zu tun, 1 = Befunde. PDF-Pruefungen brauchen poppler (pdftotext, pdfinfo)."""
import ast, collections, hashlib, os, re, subprocess, sys, urllib.parse

# ===== KONFIGURATION (Pfade ab Projektordner) =====
ROH = ["rohquellen", "_duplikate"]          # alles darin gehoert ins Inventar
DUBLETTEN = "_duplikate"
WIKI = "wiki"
ARCHIV = "wiki/archiv"                      # wird nicht geprueft
INVENTAR = "wiki/quellen/inventar.md"
INDEX = "wiki/index.md"
STATUS = "wiki/overview.md"                 # nennt: **Arbeitsfassung:** `wiki/datei.md`
WEGWEISER = "START-HIER.md"
BUILD = "tools/build.sh"                    # enthaelt die Zeile ARBEIT="wiki/datei.md"
PAKET_ENDFASSUNG = "ausgabe/paket.pdf"
PAKET_PROBE = "ausgabe/probe.pdf"
PROBE_WORT = "PROBE"
RESTE = ["{{", "PLATZHALTER", "unbelegt", "TODO", "**", "](", "`", "<<<", ">>>"]
IGNORIEREN = {".DS_Store", "LIESMICH.md"}
GIT_NICHT = ["rohquellen", "_duplikate", "ausgabe"]   # duerfen nie im lokalen Git landen
EINGANG = "rohquellen/eingang"             # hier darf nach dem Ingest nichts liegen bleiben
ZITAT_CHECK = "tools/zitat-check.py"       # dort steht SEITENVERSATZ (gedruckte Seitenzahlen)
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
dateien = {}
for wurzel in ROH:
    for d, _, fs in os.walk(wurzel):
        for f in fs:
            if f in IGNORIEREN:
                continue
            p = os.path.join(d, f)
            try:
                with open(p, "rb") as h:
                    dateien[p] = hashlib.sha256(h.read()).hexdigest()
            except OSError as e:
                fund["Datei nicht lesbar (ausgelagert?)"].append(f"{p}: {e}")

zeilen, serien = {}, []
for z in lies(INVENTAR).splitlines():
    m = re.match(r"\| `([^`]+)` \|[^|]*\| ?([0-9a-f]{12})? ?\| ?(\d*) ?\|", z)
    if not m:
        continue
    if m[1].endswith("/"):
        serien.append(m[1])
    elif m[2]:
        zeilen[m[1]] = (m[2], int(m[3]) if m[3] else None)
    else:
        fund["Inventarzeile ohne Pruefsumme"].append(m[1])
for p, (h, _) in zeilen.items():
    if p.startswith(EINGANG + "/"):
        fund["Noch im Eingang (einsortieren)"].append(p)
    if not os.path.exists(p):
        fund["Inventar nennt fehlende Datei"].append(p)
    elif p in dateien and dateien[p][:12] != h:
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
    if len(l) > 1:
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
m = re.search(r"\*\*Arbeitsfassung:\*\* `([^`]+\.md)`", status)
arbeit = m[1] if m else None   # ohne Eintrag gibt es noch keinen Entwurf
if arbeit and not os.path.exists(arbeit):
    fund["Arbeitsfassung laut Uebersicht fehlt"].append(arbeit)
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

# --- 4. Paket: Quellen, Aktualitaet, Reste, Stempel ---
quellen = []
if arbeit:
    b = lies(BUILD)
    m = re.search(r'^ARBEIT="([^"]*)"', b, re.M)
    if not m or m[1] != arbeit:
        fund["Build baut nicht die Arbeitsfassung"].append(f"{BUILD}: {m and m[1]}, Uebersicht: {arbeit}")
    quellen = [arbeit, BUILD]
    # weitere Teile aus der Teileliste im Build: "md|pfad" oder "scan|pfad|Beschriftung"
    quellen += re.findall(r'^\s*"(?:md|scan)\|([^|"$]+)', b, re.M)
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

# --- 5. Versionierung: lokales Git-Repo ---
hinweise = []
def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True)
try:
    if git("rev-parse", "--is-inside-work-tree").stdout.strip() != "true" or not os.path.isdir(".git"):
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

for h in hinweise:
    print("Hinweis: " + h)
for k, l in fund.items():
    print(f"## {k}: {len(l)}")
    print("\n".join("  " + x for x in sorted(l)))
print("OK: nichts zu tun." if not fund else f"{sum(map(len, fund.values()))} Befunde.")
sys.exit(1 if fund else 0)
