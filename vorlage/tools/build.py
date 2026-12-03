#!/usr/bin/env python3
"""Baut alle Ergebnisse des Projekts. Laeuft auf macOS, Windows und Linux. Start im Projektordner:
  python3 tools/build.py              Probe mit Stempel (Paket: ausgabe/probe.pdf, sonst ausgabe/<name>-probe.<endung>)
  python3 tools/build.py --final      Endfassung (ausgabe/paket.pdf, ausgabe/<name>.<endung>), nur auf Anweisung des Nutzers
  python3 tools/build.py --nur folien nur dieses Ergebnis ("paket" = das PDF-Paket)
Windows: python tools\\build.py. FINAL=1 wirkt wie --final (alter Aufruf ueber build.sh).
Rohquellen werden nur gelesen. Welche Programme fehlen, zeigt python3 tools/umgebung.py."""
import argparse, os, platform, re, shutil, subprocess, sys, tempfile

# ===== KONFIGURATION =====
# 1. Das PDF-Paket (Format „schreiben“): Arbeitsfassung plus Anlagen. ARBEIT = "" heisst: kein Paket.
ARBEIT = "wiki/entwurf.md"          # immer die Arbeitsfassung laut wiki/overview.md
# Teile in Druckreihenfolge:  "md|datei.md"  oder  "scan|datei.pdf|Beschriftung"  ("$ARBEIT" = Arbeitsfassung)
TEILE = [
    "md|$ARBEIT",
    # "scan|rohquellen/beispiel/quelldokument.pdf|Anlage 1",
]
OUT_PROBE = "ausgabe/probe.pdf"
OUT_FINAL = "ausgabe/paket.pdf"
STEMPEL = "PROBE – NICHT VERSENDEN"
DPI = 300
VERZEICHNIS = False                 # True = wiki/verzeichnis.md bei jedem Bau neu (dann in wiki/index.md eintragen)

# 2. Weitere Ergebnisse. Format: dokument, praesentation, tabelle, video, frei (Profile in formate/).
#    Ausgaben: pdf, docx, pptx, xlsx, mp4, sprechertext und jedes Ausgabeformat von pandoc (html, odt, epub, rtf ...).
ERGEBNISSE = [
    # {"name": "strategie", "format": "dokument",      "quelle": "wiki/strategie.md", "ausgaben": ["pdf", "docx"]},
    # {"name": "folien",    "format": "praesentation", "quelle": "wiki/folien.md",    "ausgaben": ["pptx", "pdf"]},
    # {"name": "kalkulation", "format": "tabelle",     "quelle": "wiki/kalkulation.md", "ausgaben": ["xlsx", "pdf"]},
    # {"name": "video",     "format": "video",         "quelle": "wiki/drehbuch.md",  "ausgaben": ["pdf", "sprechertext", "mp4"]},
]
# Gestaltungsvorlagen (z. B. Firmenvorlage), nur wenn die Datei existiert:
VORLAGEN = {"docx": "formate/vorlagen/vorlage.docx", "pptx": "formate/vorlagen/vorlage.pptx"}
# Rohvideo: Ton je Szene als <TON>/szene-01.m4a (mp3, wav, aiff gehen auch). SPRACHAUSGABE nur macOS (say).
VIDEO = {"breite": 1920, "hoehe": 1080, "ton": "rohquellen/ton", "sprachausgabe": False, "woerter_je_sekunde": 2.2}
# =========================

HIER = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HIER, ".."))
sys.path.insert(0, HIER)
PY = sys.executable
WARNUNGEN = []

def abbruch(t):
    sys.exit("ABBRUCH: " + t)

def lauf(befehl, **kw):
    r = subprocess.run(befehl, capture_output=True, text=True, **kw)
    if r.returncode:
        abbruch(f"{befehl[0]} meldet Fehler:\n{(r.stderr or r.stdout).strip()[-1500:]}")
    return r.stdout

def brauche(programm, wofuer):
    if not shutil.which(programm):
        abbruch(f"{programm} fehlt ({wofuer}). Siehe python3 tools/umgebung.py")

def lies(p):
    if not os.path.isfile(p):
        abbruch(f"{p} fehlt")
    with open(p, encoding="utf8") as h:
        return h.read()

def schreib(p, t):
    with open(p, "w", encoding="utf8") as h:
        h.write(t)

def platzhalter(quelle, probe):
    if re.search(r"\{\{|PLATZHALTER", lies(quelle)):
        if not probe:
            abbruch(f"Platzhalter in {quelle}")
        WARNUNGEN.append(f"Platzhalter in {quelle}")

def ohne_kommentare(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)

def md2pdf(quelle, ziel, folien=False, stempel=""):
    befehl = [PY, os.path.join(HIER, "md2pdf.py"), quelle, ziel] + (["--folien"] if folien else []) + (
        ["--stempel", stempel] if stempel else [])
    r = subprocess.run(befehl, capture_output=True, text=True)
    if r.returncode:
        abbruch(f"beim Bauen von {quelle}: {(r.stderr or r.stdout).strip()[-800:]}\n"
                f"Ein aelteres {ziel} ist unveraendert und damit veraltet.")

def seiten(p):
    m = re.search(r"^Pages:\s+(\d+)", lauf(["pdfinfo", p]), re.M)
    return int(m[1]) if m else 0

# ---------- 1. PDF-Paket ----------
def schrift():
    for f in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", r"C:\Windows\Fonts\arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(f):
            return ["-font", f]
    return []

def scan(quelle, ziel, label, probe, t):
    """Rastern (grau), begradigen, Querformat drehen, beschriften."""
    brauche("magick", "Scans im Paket")
    for f in os.listdir(t):
        if f.startswith("s-"):
            os.remove(os.path.join(t, f))
    lauf(["pdftoppm", "-r", str(DPI), "-gray", "-png", quelle, os.path.join(t, "s")])
    alle = sorted(os.path.join(t, f) for f in os.listdir(t) if f.startswith("s-") and f.endswith(".png"))
    pt = str(DPI // 10)
    for k, p in enumerate(alle, 1):
        w, h = map(int, lauf(["magick", "identify", "-format", "%w %h", p]).split())
        if w > h:
            lauf(["magick", p, "-rotate", "-90", p])
        groesse = lauf(["magick", "identify", "-format", "%wx%h", p])
        lauf(["magick", p, "-background", "white", "-deskew", "40%", "+repage", "-gravity", "center", "-extent", groesse, p])
        if label:
            text = label if len(alle) == 1 else f"{label}, Seite {k} von {len(alle)}"
            lauf(["magick", p, "-gravity", "NorthEast", *schrift(), "-pointsize", pt, "-undercolor", "white",
                  "-fill", "black", "-annotate", "+45+28", f" {text} ", p])
        if probe:
            lauf(["magick", p, "-gravity", "South", *schrift(), "-pointsize", pt, "-undercolor", "white",
                  "-fill", "black", "-annotate", "+0+25", f" {STEMPEL} ", p])
    lauf(["magick", *alle, "-density", str(DPI), "-units", "PixelsPerInch", "-compress", "zip", ziel])

def paket(probe):
    if not ARBEIT:
        return None
    brauche("pdfinfo", "PDF-Paket")
    out = OUT_PROBE if probe else OUT_FINAL
    with tempfile.TemporaryDirectory() as t:
        pdfs, tabelle, n = [], [], 1
        for i, teil in enumerate(TEILE, 1):
            art, quelle, label = (teil.replace("$ARBEIT", ARBEIT).split("|") + ["", ""])[:3]
            z = os.path.join(t, f"teil-{i}.pdf")
            if art == "md":
                platzhalter(quelle, probe)
                q = os.path.join(t, "q.md")
                schreib(q, (f"**{STEMPEL}**\n\n" if probe else "") + lies(quelle))
                md2pdf(q, z)
            elif art == "scan":
                if not os.path.isfile(quelle):
                    abbruch(f"{quelle} fehlt")
                scan(quelle, z, label, probe, t)
            else:
                abbruch(f"unbekannte Art '{art}' in TEILE")
            c = seiten(z)
            tabelle.append(f"| {n}–{n + c - 1} | {label or os.path.basename(quelle)} |")
            n += c
            pdfs.append(z)
        if not pdfs:
            abbruch("TEILE ist leer")
        if len(pdfs) == 1:
            shutil.copyfile(pdfs[0], out)
        else:
            brauche("pdfunite", "mehrteiliges Paket")
            lauf(["pdfunite", *pdfs, out])
    text = lauf(["pdftotext", "-layout", out, "-"]).split("\f")
    ausfuellen = [f"| {k} |" for k, s in enumerate(text, 1) if re.search(r"____|[Uu]nterschrift", s)]
    schreib("ausgabe/seiten.md", "\n".join(
        ["# Seitenübersicht (vom Build erzeugt, nicht von Hand ändern)", "", f"Paket: `{out}`, {seiten(out)} Seiten", "",
         "| Seiten | Teil |", "|---|---|", *tabelle, "", "| Seite zum Unterschreiben oder Ausfüllen |", "|---|",
         *ausfuellen]) + "\n")
    print(lies("ausgabe/seiten.md"))
    if VERZEICHNIS:
        subprocess.run([PY, os.path.join(HIER, "verzeichnis.py")])
    return out

# ---------- 2. Weitere Ergebnisse ----------
def mit_stempel(quelle, probe, t, art="md"):
    """Kopie der Quelle ohne Kommentare, bei der Probe mit Stempel vorn."""
    text = ohne_kommentare(lies(quelle))
    if probe:
        kopf = re.match(r"\A---\n.*?\n---\n", text, re.S)
        rest = text[kopf.end():] if kopf else text
        stempel = f"## {STEMPEL}\n\n" if art == "folien" else f"**{STEMPEL}**\n\n"
        text = (kopf[0] + "\n" if kopf else "") + stempel + rest
    q = os.path.join(t, "q.md")
    schreib(q, text)
    return q

def pandoc(quelle, ziel, original, *extra):
    """original: Pfad der Arbeitsfassung; Bilder werden relativ zu ihrem Ordner gesucht."""
    brauche("pandoc", os.path.splitext(ziel)[1])
    vorlage = VORLAGEN.get(os.path.splitext(ziel)[1][1:])
    lauf(["pandoc", quelle, "-f", "markdown", "-o", ziel, f"--resource-path={os.path.dirname(os.path.abspath(original))}", *extra,
          *(["--reference-doc", vorlage] if vorlage and os.path.isfile(vorlage) else [])])

ZAHL = re.compile(r"^(-?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?\s*(%|€|EUR)?$")

def zelle(c):
    """Markdown-Zelle -> (Wert, Zahlenformat, fett). Deutsche Zahlen, Prozent, Euro, Formeln mit =."""
    fett = bool(re.fullmatch(r"\*\*.+\*\*", c))
    c = re.sub(r"\*\*(.+?)\*\*", r"\1", c).replace("\\|", "|").strip()
    if c.startswith("="):
        return c, None, fett
    m = ZAHL.match(c)
    if not m:
        return c, None, fett
    wert = float(m[1] + m[2].replace(".", "") + ("." + m[3] if m[3] else ""))
    stellen = len(m[3] or "")
    fmt = "#,##0" + ("." + "0" * stellen if stellen else "")
    if m[4] == "%":
        return wert / 100, "0" + ("." + "0" * stellen if stellen else "") + "%", fett
    if m[4]:
        return wert, fmt + ' "€"', fett
    tausender = "." in m[2]          # nur wer 1.234 schreibt, bekommt Tausenderpunkte (2026 bleibt eine Jahreszahl)
    return (int(wert) if not stellen else wert), (fmt if stellen or tausender else None), fett

def tabelle_blaetter(text):
    """## Blattname, darunter eine Markdown-Tabelle. Text ausserhalb von Tabellen bleibt Notiz und kommt nicht ins Blatt."""
    blaetter, name = [], None
    for z in ohne_kommentare(text).splitlines():
        if m := re.match(r"^##\s+(.+)", z):
            name = re.sub(r"[\\/*?:\[\]]", "", m[1]).strip()[:31]
            blaetter.append([name, []])
        elif z.startswith("|") and blaetter:
            if re.match(r"^\|[\s:|-]+\|?$", z):
                continue
            blaetter[-1][1].append([c.strip() for c in re.split(r"(?<!\\)\|", z.strip().strip("|"))])
    return [b for b in blaetter if b[1]]

def xlsx(quelle, ziel, probe):
    try:
        import openpyxl
        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter
    except ImportError:
        abbruch("openpyxl fehlt (pip install openpyxl). Siehe python3 tools/umgebung.py")
    blaetter = tabelle_blaetter(lies(quelle))
    if not blaetter:
        abbruch(f"{quelle}: keine Tabelle unter einer ##-Ueberschrift gefunden (Aufbau: formate/tabelle.md)")
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    if probe:
        ws = wb.create_sheet("PROBE")
        ws["A1"] = STEMPEL
        ws["A1"].font = Font(bold=True, size=16, color="C00000")
    for name, reihen in blaetter:
        ws = wb.create_sheet(name)
        for r, reihe in enumerate(reihen, 1):
            for s, roh in enumerate(reihe, 1):
                wert, fmt, fett = zelle(roh)
                c = ws.cell(row=r, column=s, value=wert)
                if fmt:
                    c.number_format = fmt
                if fett or r == 1:
                    c.font = Font(bold=True)
        ws.freeze_panes = "A2"
        for s in range(1, max(len(x) for x in reihen) + 1):
            breite = max(len(str(x[s - 1])) if s <= len(x) else 0 for x in reihen)
            ws.column_dimensions[get_column_letter(s)].width = min(60, max(10, breite + 2))
    wb.save(ziel)

# ---------- Video ----------
def szenen(text):
    """## Szene N: Titel, darunter - Dauer: 6 s, - Bild:, - Bilddatei:, - Einblendung:, - Sprechertext: (Folgezeilen eingerueckt)."""
    aus = []
    for block in re.split(r"^## ", ohne_kommentare(text), flags=re.M)[1:]:
        titel, _, rumpf = block.partition("\n")
        felder, schluessel = {}, None
        for z in rumpf.splitlines():
            if m := re.match(r"^- ([A-Za-zÄÖÜäöüß]+):\s*(.*)$", z):
                schluessel = m[1].lower()
                felder[schluessel] = m[2].strip()
            elif z.startswith((" ", "\t")) and z.strip() and schluessel:
                felder[schluessel] += " " + z.strip()
        m = re.search(r"([\d,.]+)", felder.get("dauer", ""))
        felder["sekunden"] = float(m[1].replace(",", ".")) if m else 5.0
        felder["titel"] = titel.strip()
        aus.append(felder)
    return aus

def sprechertext(quelle, ziel):
    teile, gesamt = [], 0.0
    for k, s in enumerate(szenen(lies(quelle)), 1):
        text = s.get("sprechertext", "")
        noetig = len(text.split()) / VIDEO["woerter_je_sekunde"]
        gesamt += max(s["sekunden"], noetig)
        if noetig > s["sekunden"] + 0.5:
            WARNUNGEN.append(f"Szene {k}: Sprechertext braucht etwa {noetig:.0f} s, geplant sind {s['sekunden']:.0f} s")
        teile.append(f"{s['titel']} ({s['sekunden']:.0f} s geplant)\n{text}\n")
    schreib(ziel, "\n".join(teile) + f"\nGesamtdauer mit Sprechertext etwa {gesamt:.0f} s\n")

def karte_html(s, probe, w, h):
    import html as H
    bild = s.get("bilddatei", "")
    hinter = (f"background:#000 url('file:///{os.path.abspath(bild).replace(os.sep, '/').lstrip('/')}') center/cover no-repeat;"
              if bild and os.path.isfile(bild) else "background:#1d2733;")
    if bild and not os.path.isfile(bild):
        WARNUNGEN.append(f"Bilddatei fehlt: {bild}")
    text = H.escape(s.get("einblendung", "") or s["titel"])
    unten = "bottom:8%;left:6%;right:6%;background:rgba(0,0,0,.55);padding:24px 36px;" if bild else "top:50%;left:8%;right:8%;transform:translateY(-50%);"
    stempel = (f'<div style="position:absolute;top:20px;left:0;right:0;text-align:center;font-size:28px;color:#ffd24d">'
               f'{H.escape(STEMPEL)}</div>') if probe else ""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}'
            f'body{{{hinter}font-family:Helvetica,Arial,sans-serif;color:#fff;position:relative}}</style></head><body>'
            f'<div style="position:absolute;{unten}font-size:{h // 14}px;line-height:1.25">{text}</div>{stempel}</body></html>')

def dauer(p):
    try:
        return float(lauf(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
    except ValueError:
        return 0.0

def mp4(quelle, ziel, probe):
    import md2pdf as M
    brauche("ffmpeg", "Rohvideo")
    brauche("ffprobe", "Rohvideo")
    b = M.browser()
    if not b:
        abbruch("kein Browser fuer die Bildkarten (Edge, Chrome oder Chromium)")
    w, h = VIDEO["breite"], VIDEO["hoehe"]
    liste = szenen(lies(quelle))
    if not liste:
        abbruch(f"{quelle}: keine Szenen (## Szene N: Titel, Aufbau: formate/video.md)")
    with tempfile.TemporaryDirectory() as t:
        stuecke = []
        for k, s in enumerate(liste, 1):
            seite, png = os.path.join(t, f"k{k}.html"), os.path.join(t, f"k{k}.png")
            schreib(seite, karte_html(s, probe, w, h))
            with tempfile.TemporaryDirectory() as profil:
                lauf([b, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", f"--user-data-dir={profil}",
                      f"--window-size={w},{h}", f"--screenshot={png}", "file:///" + seite.replace(os.sep, "/").lstrip("/")],
                     timeout=120)
            ton = next((os.path.join(VIDEO["ton"], f"szene-{k:02d}.{e}") for e in ("m4a", "mp3", "wav", "aiff")
                        if os.path.isfile(os.path.join(VIDEO["ton"], f"szene-{k:02d}.{e}"))), None)
            if not ton and VIDEO["sprachausgabe"] and platform.system() == "Darwin" and s.get("sprechertext"):
                ton = os.path.join(t, f"t{k}.aiff")
                lauf(["say", "-o", ton, s["sprechertext"]])
            lang = max(s["sekunden"], dauer(ton) + 0.5 if ton else 0)
            teil = os.path.join(t, f"s{k}.mp4")
            eingang = ["-i", ton] if ton else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            lauf(["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", png, *eingang, "-af", "apad", "-t", f"{lang:.2f}",
                  "-vf", f"scale={w}:{h},format=yuv420p", "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac",
                  "-ar", "48000", "-ac", "2", teil])
            stuecke.append(teil)
        lst = os.path.join(t, "liste.txt")
        schreib(lst, "".join(f"file '{p.replace(os.sep, '/')}'\n" for p in stuecke))   # Windows: keine Backslashes
        lauf(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", ziel])

def ergebnis(e, probe):
    name, fmt, quelle = e["name"], e.get("format", "frei"), e["quelle"]
    platzhalter(quelle, probe)
    erzeugt = []
    with tempfile.TemporaryDirectory() as t:
        for aus in e.get("ausgaben", ["pdf"]):
            endung = "txt" if aus == "sprechertext" else aus
            ziel = f"ausgabe/{name}{'-sprechertext' if aus == 'sprechertext' else ''}{'-probe' if probe else ''}.{endung}"
            if os.path.exists(ziel):
                os.remove(ziel)          # nie ein altes Ergebnis als neues durchgehen lassen
            if aus == "pdf" and fmt == "tabelle":
                q = os.path.join(t, "lesen.md")
                schreib(q, (f"**{STEMPEL}**\n\n" if probe else "") + re.sub(r"^## ", "### ", ohne_kommentare(lies(quelle)), flags=re.M))
                md2pdf(q, ziel)
            elif aus == "pdf" and fmt == "praesentation":   # Stempel oben auf jeder Folie
                md2pdf(mit_stempel(quelle, False, t), ziel, folien=True, stempel=STEMPEL if probe else "")
            elif aus == "pdf":
                md2pdf(mit_stempel(quelle, probe, t), ziel)
            elif aus == "pptx":
                pandoc(mit_stempel(quelle, probe, t, "folien"), ziel, quelle, "--slide-level=2")
            elif aus == "xlsx":
                xlsx(quelle, ziel, probe)
            elif aus == "mp4":
                mp4(quelle, ziel, probe)
            elif aus == "sprechertext":
                sprechertext(quelle, ziel)
            else:                        # docx und alles, was pandoc schreiben kann
                pandoc(mit_stempel(quelle, probe, t), ziel, quelle, "--standalone")
            erzeugt.append(ziel)
    return erzeugt

def main():
    ap = argparse.ArgumentParser(description="Baut Paket und Ergebnisse")
    ap.add_argument("--final", action="store_true", help="Endfassung ohne Stempel (nur auf Anweisung)")
    ap.add_argument("--nur", help='nur dieses Ergebnis bauen ("paket" = PDF-Paket)')
    a = ap.parse_args()
    probe = not (a.final or os.environ.get("FINAL") == "1")
    os.makedirs("ausgabe", exist_ok=True)
    namen = ["paket"] * bool(ARBEIT) + [e["name"] for e in ERGEBNISSE]
    if a.nur and a.nur not in namen:
        abbruch(f"--nur {a.nur}: unbekannt. Vorhanden: {', '.join(namen) or 'nichts'}")
    gebaut, pruefen = [], []
    if ARBEIT and a.nur in (None, "paket"):
        gebaut.append(paket(probe))
        pruefen.append(ARBEIT)
    for e in ERGEBNISSE:
        if a.nur in (None, e["name"]):
            gebaut += ergebnis(e, probe)
            pruefen.append(e["quelle"])
    if not gebaut:
        abbruch("nichts zu bauen: ARBEIT ist leer und ERGEBNISSE hat keinen Eintrag")
    print("Gebaut:\n" + "\n".join("  " + g for g in gebaut))
    for w in WARNUNGEN:
        print("WARNUNG: " + w, file=sys.stderr)
    print("Jetzt: jedes Ergebnis ansehen (PDF-Seiten als Bild: pdftoppm -r 60 -png <datei> <zielordner>/seite).")
    if subprocess.run([PY, os.path.join(HIER, "stil-check.py"), *pruefen]).returncode:
        print("Stil-Check meldet KI-Muster im Text (siehe oben, Regeln: tools/STIL.md).")
    if subprocess.run([PY, os.path.join(HIER, "pflege-check.py")]).returncode:
        print("Pflege-Check meldet Befunde (siehe oben).")

if __name__ == "__main__":
    main()
