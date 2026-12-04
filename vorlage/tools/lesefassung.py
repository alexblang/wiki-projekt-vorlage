#!/usr/bin/env python3
"""Lesefassungen: macht aus jeder Rohquelle (und jedem Bestand) eine kompakte Markdown-Datei, maschinell, ohne Tokens.
Claude liest danach nur noch Lesefassungen, und davon nur, was es braucht (erst Index und Kopf, dann gezielt suchen).
  python3 tools/lesefassung.py                 alle neuen und geaenderten Quellen (schnell, wenn nichts neu ist)
  python3 tools/lesefassung.py --datei PFAD    nur diese Datei oder diesen Ordner
  python3 tools/lesefassung.py --pruefen       nur melden, was fehlt oder veraltet ist (Exit 1), nichts schreiben
  python3 tools/lesefassung.py --alle          alles neu (z. B. nach einem Update dieses Werkzeugs)
Ergebnis: lesefassung/<pfad der quelle>.md, Inhalt von Archiven und Mail-Anhaengen in lesefassung/<pfad der quelle>/,
Uebersicht in lesefassung/INDEX.md (Umfang und geschaetzte Tokens je Datei, Probleme oben).
Kann: PDF (Seitenmarken, Kopf- und Fusszeilen entfernt, Texterkennung fuer Scans wenn tesseract da ist), Word (auch
Kommentare), PowerPoint (Folien in Lesereihenfolge, Notizen, Tabellen, Diagrammdaten), Excel und CSV (Tabellen, lange
gekuerzt), Outlook-Mails .msg und .eml (mit Anhaengen, Verlauf markiert), ZIP (auch verschachtelt), Ordner, HTML,
Text, Bilder (nur mit Texterkennung), alte Formate .doc/.ppt/.xls/.rtf/.od* ueber LibreOffice.
Nie geaendert werden die Quellen selbst. Zitiert wird immer das Original mit Seite, Folie oder Blatt."""
import argparse, ast, csv, datetime, email, email.policy, hashlib, html, io, json, os, re, shutil, struct, subprocess
import sys, tempfile, zipfile

# ===== KONFIGURATION =====
QUELLEN = ["rohquellen"]               # dazu kommt BESTAND aus tools/pflege-check.py
ZIEL = "lesefassung"
AUSLASSEN = ["_duplikate"]             # Dubletten werden nicht ausgewertet
TABELLE_ZEILEN = 200                   # Excel/CSV: so viele Zeilen je Blatt, Rest nur gezaehlt
TABELLE_SPALTEN = 30
TEXT_ZEICHEN = 300000                  # laengere Texte werden gekuerzt (Hinweis im Kopf)
TEXTERKENNUNG = "auto"                 # "auto" = wenn tesseract da ist, "aus" = nie
TEXTERKENNUNG_SPRACHEN = "deu+eng"
TEXTERKENNUNG_MAX_SEITEN = 60          # je Datei
WIEDERHOLUNG = 0.6                     # Zeilen auf mindestens 60 % der Seiten/Folien gelten als Kopf-/Fusszeile
ARCHIV_TIEFE = 3
ARCHIV_MAX_BYTES = 2 * 1024 ** 3
ZEICHEN_JE_TOKEN = 3.5                 # grobe Schaetzung fuer deutschen Text
# =========================

HIER = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HIER, ".."))
STAND = os.path.join(ZIEL, ".stand.json")
OCR_CACHE = os.path.join(ZIEL, ".texterkennung")
UNSICHTBAR = {".ds_store", "thumbs.db", "desktop.ini", "liesmich.md", ".gitkeep"}   # auch Hinweisdateien der Vorlage
VERSION = 1

class Ergebnis:
    """Text einer Quelle plus Kennzahlen fuer Kopf und Index."""
    def __init__(self, art):
        self.art, self.umfang, self.hinweise, self.teile, self.text = art, "", [], [], ""

# ---------- Hilfen ----------
def lauf(befehl, **kw):
    return subprocess.run(befehl, capture_output=True, **kw)

def zahl(n):
    return f"{n:,}".replace(",", ".")

def mal(n, eins, viele):
    return f"{n} {eins if n == 1 else viele}"

def html_reste(t):
    """Was pandoc als HTML stehen laesst (komplexe Tabellen, Spans): in knappen Text wandeln."""
    t = re.sub(r"</t[dh]>\s*", " | ", t, flags=re.I)
    t = re.sub(r"</tr>\s*", "\n", t, flags=re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"</?(table|thead|tbody|tfoot|tr|td|th|colgroup|col|div|span|font|u|sup|sub|o:p|p)\b[^>]*>", "", t, flags=re.I)
    return t

def verdichte(t):
    """Token sparen ohne Inhalt zu verlieren: Zeilenenden, Mehrfach-Leerzeichen, Leerzeilen."""
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ").replace("\u200b", "")
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"(?<=\S)[ \t]{2,}(?=\S)", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r"^\|[-:| ]+\|$", lambda m: re.sub(r"-{3,}", "---", m[0].replace(" ", "")), t, flags=re.M)
    return t.strip()

def zelle(v):
    if v is None:
        return ""
    if isinstance(v, float):
        v = int(v) if v.is_integer() else round(v, 6)
    if isinstance(v, (datetime.datetime, datetime.date)):
        v = v.isoformat()[:19].replace("T00:00:00", "")
    return str(v).replace("|", "/").replace("\n", " ").strip()

def md_tabelle(reihen):
    reihen = [[zelle(c) for c in r] for r in reihen]
    reihen = [r for r in reihen if any(r)]
    if not reihen:
        return ""
    breite = max(len(r) for r in reihen)
    while breite and not any(len(r) >= breite and r[breite - 1] for r in reihen):
        breite -= 1
    reihen = [(r + [""] * breite)[:breite] for r in reihen]
    kopf = "| " + " | ".join(reihen[0]) + " |"
    return "\n".join([kopf, "|" + "---|" * breite] + ["| " + " | ".join(r) + " |" for r in reihen[1:]])

SEITENZAHL = re.compile(r"(?i)^\W*((seite|page|s\.|folie|slide)\s*)?\d+(\s*(von|of|/)\s*\d+)?\W*$")

def wiederholte(seiten, nur_rand=True):
    """Kopf- und Fusszeilen entfernen: Zeilen, die WORTGLEICH auf vielen Seiten stehen, und reine Seitenzahlen.
    nur_rand: nur die ersten und letzten drei Zeilen einer Seite pruefen (PDF). Inhalt mit wechselnden Zahlen bleibt."""
    if len(seiten) < 4:
        return seiten, []
    def rand(s):
        z = [x.strip() for x in s.split("\n") if x.strip()]
        return set(z[:3] + z[-3:]) if nur_rand else set(z)
    zaehl = {}
    for s in seiten:
        for k in rand(s):
            zaehl[k] = zaehl.get(k, 0) + 1
    weg = {k for k, n in zaehl.items() if n >= max(3, WIEDERHOLUNG * len(seiten)) and len(k) <= 100}
    aus, seitenzahl = [], False
    for s in seiten:
        r = rand(s)
        zeilen = []
        for x in s.split("\n"):
            k = x.strip()
            if k in weg and k in r:
                continue
            if k in r and SEITENZAHL.match(k):
                seitenzahl = True
                continue
            zeilen.append(x)
        aus.append("\n".join(zeilen))
    return aus, sorted(weg) + (["Seitenzahlen"] if seitenzahl else [])

def html_zu_text(roh):
    if isinstance(roh, bytes):
        m = re.search(rb'charset=["\']?([\w-]+)', roh[:3000])
        try:
            roh = roh.decode(m[1].decode() if m else "utf-8")
        except (LookupError, UnicodeDecodeError):
            roh = roh.decode("cp1252", errors="replace")
    if shutil.which("pandoc"):
        r = lauf(["pandoc", "-f", "html", "-t", "gfm", "--wrap=none"], input=roh.encode("utf8"))
        if r.returncode == 0:
            t = r.stdout.decode("utf8", errors="replace")
            t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
            return html_reste(t)
    t = re.sub(r"<(script|style|head)[^>]*>.*?</\1>", "", roh, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</h\d>|</li>|</tr>", "\n", t, flags=re.I)
    t = re.sub(r"</td>|</th>", " | ", t, flags=re.I)
    return html.unescape(re.sub(r"<[^>]+>", "", t))

_TESS = []
def texterkennung_da():
    """Pfad zu tesseract (auch im Windows-Standardordner) oder None."""
    if TEXTERKENNUNG == "aus":
        return None
    if not _TESS:
        p = shutil.which("tesseract") or next((x for x in (r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                                                             "/opt/homebrew/bin/tesseract") if os.path.isfile(x)), None)
        sprachen = []
        if p:
            r = lauf([p, "--list-langs"], text=True)
            da = set(r.stdout.split()[1:]) if r.returncode == 0 else set()
            sprachen = [x for x in TEXTERKENNUNG_SPRACHEN.split("+") if x in da] or (["eng"] if "eng" in da else [])
        _TESS.extend([p, "+".join(sprachen)])
    return _TESS[0] if _TESS[1] else None

def texterkennung(bild_pfad, schluessel):
    os.makedirs(OCR_CACHE, exist_ok=True)
    cache = os.path.join(OCR_CACHE, schluessel + ".txt")
    if os.path.isfile(cache):
        return open(cache, encoding="utf8").read()
    r = lauf([texterkennung_da(), bild_pfad, "-", "-l", _TESS[1]], text=True)
    t = r.stdout if r.returncode == 0 else ""
    with open(cache, "w", encoding="utf8") as h:
        h.write(t)
    return t

def libreoffice():
    for p in [shutil.which("soffice"), shutil.which("libreoffice"), "/Applications/LibreOffice.app/Contents/MacOS/soffice",
              r"C:\Program Files\LibreOffice\program\soffice.exe"]:
        if p and os.path.isfile(p):
            return p
    return None

def umwandeln(pfad, ziel_endung, t):
    so = libreoffice()
    if not so:
        return None
    profil = "file:///" + os.path.join(t, "lo-profil").replace(os.sep, "/").lstrip("/")
    lauf([so, f"-env:UserInstallation={profil}", "--headless", "--convert-to", ziel_endung, "--outdir", t, pfad], timeout=300)
    neu = os.path.join(t, os.path.splitext(os.path.basename(pfad))[0] + "." + ziel_endung)
    return neu if os.path.isfile(neu) else None

def als_dokument(pfad, t):
    """Vorlagen (.dotx/.potx/.xltx) als Dokument lesbar machen: nur der Inhaltstyp unterscheidet sich."""
    e = pfad.lower().rsplit(".", 1)[-1]
    if e not in ("dotx", "dotm", "potx", "potm", "xltx", "xltm"):
        return pfad
    neu = os.path.join(t, "vorlage." + {"d": "docx", "p": "pptx", "x": "xlsx"}[e[0]])
    with zipfile.ZipFile(pfad) as zi, zipfile.ZipFile(neu, "w") as zo:
        for i in zi.infolist():
            d = zi.read(i.filename)
            if i.filename == "[Content_Types].xml":
                d = re.sub(rb"(wordprocessingml|presentationml|spreadsheetml)\.template(\.macroEnabled)?\.main\+xml",
                           lambda m: m[1] + (b".document.main+xml" if m[1] == b"wordprocessingml" else
                                             b".presentation.main+xml" if m[1] == b"presentationml" else b".sheet.main+xml"), d)
            zo.writestr(i, d)
    return neu

def verschluesselt(pfad):
    with open(pfad, "rb") as h:
        return h.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

# ---------- Formate ----------
def lies_pdf(pfad, e, sha):
    e.art = "PDF"
    r = lauf(["pdftotext", "-enc", "UTF-8", pfad, "-"])
    if r.returncode:
        msg = r.stderr.decode("utf8", errors="replace")
        e.hinweise.append("verschluesselt (Kennwort)" if "ncrypt" in msg or "assword" in msg else "nicht lesbar: " + msg.strip()[:80])
        return
    seiten = r.stdout.decode("utf8", errors="replace").split("\f")
    if len(seiten) > 1 and not seiten[-1].strip():
        seiten = seiten[:-1]
    leer = [i for i, s in enumerate(seiten, 1) if len(s.strip()) < 25]
    erkannt = []
    if leer and texterkennung_da() and shutil.which("pdftoppm"):
        with tempfile.TemporaryDirectory() as t:
            for i in leer[:TEXTERKENNUNG_MAX_SEITEN]:
                lauf(["pdftoppm", "-r", "250", "-gray", "-png", "-f", str(i), "-l", str(i), pfad, os.path.join(t, "s")])
                bild = next((os.path.join(t, f) for f in os.listdir(t) if f.endswith(".png")), None)
                if bild:
                    text = texterkennung(bild, f"{sha[:16]}-{i}")
                    os.remove(bild)
                    if text.strip():
                        seiten[i - 1] = "(Texterkennung, Wortlaut am Seitenbild prüfen)\n" + text
                        erkannt.append(i)
    seiten, weg = wiederholte(seiten)
    e.umfang = mal(len(seiten), "Seite", "Seiten")
    rest = [i for i in leer if i not in erkannt]
    if rest:
        e.hinweise.append(f"ohne Textebene: S. {kurzliste(rest)}" + ("" if texterkennung_da() else " (Texterkennung nicht installiert)"))
    if erkannt:
        e.hinweise.append(f"Texterkennung: S. {kurzliste(erkannt)}")
    if weg:
        e.hinweise.append("Kopf-/Fußzeilen entfernt: " + "; ".join(f"„{w[:40]}“" for w in weg[:4]))
    e.text = "\n\n".join(f"## Seite {i}\n{verdichte(s)}" for i, s in enumerate(seiten, 1))

def kurzliste(zahlen):
    """[1,2,3,7] -> 1–3, 7"""
    aus, start = [], None
    for i, z in enumerate(zahlen):
        if start is None:
            start = z
        if i + 1 == len(zahlen) or zahlen[i + 1] != z + 1:
            aus.append(str(start) if start == z else f"{start}–{z}")
            start = None
    return ", ".join(aus)

def lies_docx(pfad, e, sha):
    e.art = "Word"
    with tempfile.TemporaryDirectory() as t:
        p = als_dokument(pfad, t)
        text = None
        if shutil.which("pandoc"):
            r = lauf(["pandoc", "-f", "docx", "-t", "gfm", "--wrap=none", "--track-changes=accept", p])
            if r.returncode == 0:
                text = r.stdout.decode("utf8", errors="replace")
                n = len(re.findall(r"!\[[^\]]*\]\([^)]*\)", text))
                text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", lambda m: f"[Bild: {m[1]}]" if m[1].strip() else "[Bild]", text)
                text = html_reste(text)
                if n:
                    e.hinweise.append(mal(n, "Bild", "Bilder") + " (nur als Platzhalter)")
        if text is None:
            import docx
            d = docx.Document(p)
            teile = []
            for blk in d.element.body.iterchildren():
                if blk.tag.endswith("}p"):
                    import docx.text.paragraph as tp
                    par = tp.Paragraph(blk, d)
                    st = par.style.name if par.style is not None else ""
                    m = re.match(r"(Heading|Überschrift)\s*(\d)", st)
                    teile.append(("#" * int(m[2]) + " " if m else "") + par.text)
                elif blk.tag.endswith("}tbl"):
                    import docx.table as dt
                    tab = dt.Table(blk, d)
                    teile.append(md_tabelle([[c.text for c in r.cells] for r in tab.rows]))
            text = "\n\n".join(teile)
        kommentare = word_kommentare(p)
    if kommentare:
        text += "\n\n## Kommentare im Dokument\n" + "\n".join(kommentare)
        e.hinweise.append(mal(len(kommentare), "Kommentar", "Kommentare") + " (am Ende)")
    n = len(re.findall(r"^#", text, re.M))
    e.umfang = mal(n, "Überschrift", "Überschriften") if n else "ohne Überschriften"
    e.text = verdichte(text)

def word_kommentare(pfad):
    try:
        with zipfile.ZipFile(pfad) as z:
            if "word/comments.xml" not in z.namelist():
                return []
            x = z.read("word/comments.xml").decode("utf8")
    except zipfile.BadZipFile:
        return []
    aus = []
    for m in re.finditer(r'<w:comment\b([^>]*)>(.*?)</w:comment>', x, re.S):
        autor = re.search(r'w:author="([^"]*)"', m[1])
        text = " ".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", m[2]))
        if text.strip():
            aus.append(f"- {html.unescape(autor[1]) if autor else '?'}: {html.unescape(text.strip())}")
    return aus

def lies_pptx(pfad, e, sha):
    e.art = "PowerPoint"
    sys.path.insert(0, HIER)
    import muster
    from pptx import Presentation
    with tempfile.TemporaryDirectory() as t:
        prs = Presentation(als_dokument(pfad, t))
        folien, notizen, bilder, versteckt = [], [], 0, []
        for i, f in enumerate(prs.slides, 1):
            zeilen = []
            for s, a in muster.felder(f):
                if a == "text":
                    for p in s.text_frame.paragraphs:
                        if p.text.strip():
                            zeilen.append(("  " * p.level + "- " if p.level else "") + p.text.strip())
                elif a == "tabelle":
                    zeilen.append(md_tabelle([[c.text for c in r.cells] for r in s.table.rows]))
                elif a == "diagramm":
                    zeilen.append(diagramm(s.chart))
                elif a == "bild":
                    alt = s._element.xpath(".//p:cNvPr/@descr") if hasattr(s._element, "xpath") else []
                    gut = alt and alt[0].strip() and not re.fullmatch(r"(?i).*\.(png|jpe?g|gif|emf|wmf|svg|tiff?|bmp)|(picture|grafik|bild|image|graphic)\s*\d*", alt[0].strip())
                    zeilen.append(f"[Bild: {alt[0].strip()}]" if gut else "[Bild]")
                    bilder += 1
                else:
                    zeilen.append("[Objekt, z. B. SmartArt: " + " / ".join(x for x in s._element.itertext() if x.strip())[:300] + "]")
            n = f.notes_slide.notes_text_frame.text.strip() if f.has_notes_slide else ""
            if f._element.get("show") == "0":
                versteckt.append(i)
            folien.append("\n".join(zeilen))
            notizen.append(n)
    folien, weg = wiederholte(folien, nur_rand=False)
    teile = []
    for i, (inhalt, n) in enumerate(zip(folien, notizen), 1):
        erste = inhalt.split("\n", 1)
        kopf = f"## Folie {i}" + (" (ausgeblendet)" if i in versteckt else "") + (f": {erste[0][:90]}" if erste[0] else "")
        rumpf = erste[1] if len(erste) > 1 else ""
        teile.append(kopf + ("\n" + rumpf if rumpf.strip() else "") + (f"\nNotiz: {' '.join(n.split())}" if n else ""))
    e.umfang = mal(len(folien), "Folie", "Folien")
    if versteckt:
        e.hinweise.append(f"ausgeblendet: Folie {kurzliste(versteckt)}")
    if weg:
        e.hinweise.append("auf fast jeder Folie gleich, entfernt: " + "; ".join(f"„{w[:40]}“" for w in weg[:4]))
    e.text = verdichte("\n\n".join(teile))

def diagramm(c):
    try:
        plot = c.plots[0]
        kat = [str(k) for k in plot.categories]
        reihen = [[s.name] + [zelle(v) for v in s.values] for p in c.plots for s in p.series]
        titel = c.chart_title.text_frame.text if c.has_title else ""
        return f"Diagramm{': ' + titel if titel else ''}\n" + md_tabelle([["Reihe"] + kat] + reihen)
    except Exception:
        return "[Diagramm, Daten nicht lesbar]"

def lies_xlsx(pfad, e, sha):
    e.art = "Excel"
    import openpyxl
    with tempfile.TemporaryDirectory() as t:
        q = als_dokument(pfad, t)
        wb = openpyxl.load_workbook(q, read_only=True, data_only=True)
        fb = openpyxl.load_workbook(q, read_only=True, data_only=False)
        teile, gekuerzt, formeln = [], [], 0
        for ws, fs in zip(wb.worksheets, fb.worksheets):
            reihen, gesamt = [], 0
            for r, rf in zip(ws.iter_rows(values_only=True), fs.iter_rows(values_only=True)):
                if any(v is None and isinstance(f, str) and f.startswith("=") for v, f in zip(r, rf)):
                    r = tuple(f if v is None and isinstance(f, str) and f.startswith("=") else v for v, f in zip(r, rf))
                    formeln += 1
                if not any(v is not None and str(v).strip() for v in r):
                    continue
                gesamt += 1
                if len(reihen) < TABELLE_ZEILEN:
                    reihen.append(list(r[:TABELLE_SPALTEN]))
            # leere Spalten links abschneiden
            while reihen and all(not zelle(r[0]) for r in reihen if r):
                reihen = [r[1:] for r in reihen]
            zust = "" if ws.sheet_state == "visible" else " (ausgeblendet)"
            kopf = f"## Blatt {ws.title}{zust}: {mal(gesamt, 'Zeile', 'Zeilen')} mit Inhalt"
            if gesamt > TABELLE_ZEILEN:
                gekuerzt.append(ws.title)
                kopf += f", hier die ersten {TABELLE_ZEILEN}"
            teile.append(kopf + "\n" + md_tabelle(reihen))
        e.umfang = mal(len(wb.worksheets), "Blatt", "Blätter")
        wb.close()
        fb.close()
    if formeln:
        e.hinweise.append("Formeln ohne gespeicherten Wert als Formel gezeigt (Datei nie in Excel berechnet)")
    if gekuerzt:
        e.hinweise.append(f"gekürzt: {', '.join(gekuerzt)} (ganze Daten mit Python/openpyxl am Original abfragen)")
    e.text = "\n\n".join(teile)

def lies_csv(daten, e):
    e.art = "CSV"
    for kod in ("utf-8-sig", "cp1252"):
        try:
            text = daten.decode(kod)
            break
        except UnicodeDecodeError:
            continue
    try:
        dialekt = csv.Sniffer().sniff(text[:5000], delimiters=";,\t|")
    except csv.Error:
        dialekt = csv.excel
    reihen = list(csv.reader(io.StringIO(text), dialekt))
    e.umfang = mal(len(reihen), "Zeile", "Zeilen")
    if len(reihen) > TABELLE_ZEILEN:
        e.hinweise.append(f"gekürzt auf {TABELLE_ZEILEN} Zeilen")
    e.text = md_tabelle([r[:TABELLE_SPALTEN] for r in reihen[:TABELLE_ZEILEN]])

# ---------- Mails ----------
VERLAUF = re.compile(r"^(-{2,}\s*(Urspr(ü|ue)ngliche Nachricht|Original Message)\s*-{2,}|(Von|From):\s.+\n(Gesendet|Sent|Datum|Date):\s"
                     r"|Am .{5,80} schrieb .{1,80}:\s*$|On .{5,80} wrote:\s*$)", re.M | re.I)

def mail_text(kopf, body, anhaenge):
    m = VERLAUF.search(body)
    if m and m.start() > 0:
        body = body[:m.start()].rstrip() + "\n\n### Zitierter Verlauf (ältere Nachrichten)\n" + body[m.start():]
    zeilen = [f"- **{k}:** {v}" for k, v in kopf if v]
    if anhaenge:
        zeilen.append("- **Anhänge:** " + ", ".join(anhaenge))
    return "\n".join(zeilen) + "\n\n" + verdichte(body)

def lies_eml(daten, e, sha, ordner, tiefe):
    e.art = "E-Mail"
    m = email.message_from_bytes(daten, policy=email.policy.default)
    body = m.get_body(preferencelist=("plain", "html"))
    text = ""
    if body is not None:
        text = body.get_content() if body.get_content_type() == "text/plain" else html_zu_text(body.get_content())
    namen = []
    for a in m.iter_attachments():
        name = a.get_filename() or "anhang"
        inhalt = a.get_payload(decode=True)
        if inhalt is None and a.get_content_type() == "message/rfc822":
            inhalt = a.get_payload(0).as_bytes() if a.is_multipart() else a.get_content().as_bytes()
            name = name if name.endswith(".eml") else name + ".eml"
        if inhalt is None:
            continue
        namen.append(name)
        e.teile.append((name, inhalt))
    e.umfang = mal(len(namen), "Anhang", "Anhänge") if namen else "ohne Anhang"
    e.text = mail_text([("Von", m.get("From")), ("An", m.get("To")), ("Cc", m.get("Cc")), ("Datum", m.get("Date")),
                        ("Betreff", m.get("Subject"))], text, namen)

class Msg:
    """Outlook .msg (OLE-Datei) ohne Zusatzpaket ausser olefile."""
    def __init__(self, ole, prefix=""):
        self.o, self.p = ole, prefix
    def s(self, tag):
        for typ, kod in (("001F", "utf-16-le"), ("001E", "cp1252")):
            n = f"{self.p}__substg1.0_{tag}{typ}"
            if self.o.exists(n):
                return self.o.openstream(n).read().decode(kod, errors="replace").rstrip("\x00")
        return ""
    def b(self, tag):
        n = f"{self.p}__substg1.0_{tag}0102"
        return self.o.openstream(n).read() if self.o.exists(n) else None
    def zeit(self, tag):
        n = f"{self.p}__properties_version1.0"
        if not self.o.exists(n):
            return ""
        d = self.o.openstream(n).read()
        start = 32 if not self.p else 24
        for i in range(start, len(d) - 15, 16):
            typ, pid = struct.unpack("<HH", d[i:i + 4])
            if pid == tag and typ == 0x0040:
                ft = struct.unpack("<Q", d[i + 8:i + 16])[0]
                if ft:
                    return (datetime.datetime(1601, 1, 1) + datetime.timedelta(microseconds=ft // 10)).strftime("%Y-%m-%d %H:%M UTC")
        return ""
    def anhaenge(self):
        tiefe = len(self.p.split("/")) - 1                 # "" -> 0, "a/b/" -> 2
        stores = sorted({e[tiefe] for e in self.o.listdir(storages=True, streams=True)
                         if len(e) > tiefe and "/".join(e).startswith(self.p) and e[tiefe].startswith("__attach_version1.0_")})
        for st in stores:
            a = Msg(self.o, f"{self.p}{st}/")
            name = a.s("3707") or a.s("3704") or a.s("3001") or "anhang"
            if self.o.exists(f"{self.p}{st}/__substg1.0_3701000D"):
                yield (name if name.lower().endswith(".msg") else name + ".msg", Msg(self.o, f"{self.p}{st}/__substg1.0_3701000D/"))
            else:
                daten = a.b("3701")
                if daten is not None:
                    yield name, daten

def lies_msg(pfad_oder_msg, e, sha, ordner, tiefe):
    import olefile
    e.art = "Outlook-Mail"
    m = pfad_oder_msg if isinstance(pfad_oder_msg, Msg) else Msg(olefile.OleFileIO(pfad_oder_msg))
    body = m.s("1000")
    if not body.strip():
        h = m.b("1013") or m.s("1013").encode("utf8")
        body = html_zu_text(h) if h else ""
    namen = []
    for name, inhalt in m.anhaenge():
        namen.append(name)
        e.teile.append((name, inhalt))
    von = m.s("0C1A") or m.s("0042")
    adresse = m.s("5D01") or m.s("0C1F") or m.s("0065")
    e.umfang = mal(len(namen), "Anhang", "Anhänge") if namen else "ohne Anhang"
    e.text = mail_text([("Von", f"{von} <{adresse}>" if adresse and adresse not in von else von), ("An", m.s("0E04")),
                        ("Cc", m.s("0E03")), ("Datum", m.zeit(0x0039) or m.zeit(0x0E06)), ("Betreff", m.s("0037"))],
                       body, namen)

# ---------- Verteiler ----------
ARTEN = {
    "pdf": "pdf", "docx": "docx", "docm": "docx", "dotx": "docx", "dotm": "docx",
    "pptx": "pptx", "pptm": "pptx", "potx": "pptx", "potm": "pptx", "ppsx": "pptx", "ppsm": "pptx",
    "xlsx": "xlsx", "xlsm": "xlsx", "xltx": "xlsx", "xltm": "xlsx",
    "doc": "alt:docx", "rtf": "alt:docx", "odt": "alt:docx", "wpd": "alt:docx",
    "ppt": "alt:pptx", "pps": "alt:pptx", "odp": "alt:pptx", "key": "alt:pptx",
    "xls": "alt:xlsx", "ods": "alt:xlsx", "xlsb": "alt:xlsx", "numbers": "alt:xlsx",
    "csv": "csv", "tsv": "csv", "eml": "eml", "msg": "msg", "zip": "zip",
    "html": "html", "htm": "html", "mht": "html", "mhtml": "html",
    "txt": "text", "md": "text", "json": "text", "xml": "text", "log": "text", "ini": "text", "yaml": "text", "yml": "text",
    "png": "bild", "jpg": "bild", "jpeg": "bild", "tif": "bild", "tiff": "bild", "gif": "bild", "bmp": "bild",
    "heic": "bild", "webp": "bild",
}
NICHT = {"pst": "Outlook-Postfach: einzelne Mails als .msg speichern", "ost": "Outlook-Postfach: einzelne Mails als .msg speichern",
         "one": "OneNote: Seiten als PDF exportieren", "vsd": "Visio: als PDF exportieren", "vsdx": "Visio: als PDF exportieren",
         "7z": "7z-Archiv: entpacken und die Dateien ablegen", "rar": "RAR-Archiv: entpacken und die Dateien ablegen",
         "mp3": "Audio: kein Text", "m4a": "Audio: kein Text", "wav": "Audio: kein Text",
         "mp4": "Video: kein Text", "mov": "Video: kein Text", "avi": "Video: kein Text"}

def lies(pfad, name, e, sha, ordner, tiefe):
    """pfad: echte Datei; name: Anzeigename (fuer die Endung)."""
    endung = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    art = ARTEN.get(endung)
    if endung in NICHT:
        e.art, e.hinweise = endung.upper(), [f"nicht lesbar: {NICHT[endung]}"]
        return
    if art in ("docx", "pptx", "xlsx") and verschluesselt(pfad):
        e.art, e.hinweise = endung.upper(), ["verschlüsselt (Vertraulichkeitsbezeichnung oder Kennwort): nur in Office lesbar"]
        return
    if art == "pdf":
        return lies_pdf(pfad, e, sha)
    if art == "docx":
        return lies_docx(pfad, e, sha)
    if art == "pptx":
        return lies_pptx(pfad, e, sha)
    if art == "xlsx":
        return lies_xlsx(pfad, e, sha)
    if art and art.startswith("alt:"):
        with tempfile.TemporaryDirectory() as t:
            neu = umwandeln(pfad, art[4:], t)
            if not neu:
                e.art, e.hinweise = endung.upper(), ["altes Format: LibreOffice fehlt zum Umwandeln"]
                return
            lies(neu, os.path.basename(neu), e, sha, ordner, tiefe)
            e.art += f" (aus .{endung})"
            return
    daten = open(pfad, "rb").read()
    if art == "csv":
        return lies_csv(daten, e)
    if art == "eml":
        return lies_eml(daten, e, sha, ordner, tiefe)
    if art == "msg":
        return lies_msg(pfad, e, sha, ordner, tiefe)
    if art == "zip":
        return lies_zip(pfad, e, tiefe)
    if art == "html":
        e.art = "HTML"
        e.text = verdichte(html_zu_text(daten))
        return
    if art == "bild":
        e.art = "Bild"
        try:
            from PIL import Image
            with Image.open(pfad) as im:
                e.umfang = f"{im.size[0]} x {im.size[1]} px" + (f", {im.n_frames} Seiten" if getattr(im, "n_frames", 1) > 1 else "")
        except Exception:
            pass
        if texterkennung_da():
            t = texterkennung(pfad, sha[:16] + "-bild")
            if t.strip():
                e.text = "(Texterkennung, Wortlaut am Bild prüfen)\n" + verdichte(t)
                e.hinweise.append("Texterkennung")
                return
        e.hinweise.append("kein Text" + ("" if texterkennung_da() else " (Texterkennung nicht installiert)"))
        return
    # Text oder Unbekanntes: lesbar, wenn es nach Text aussieht
    try:
        text = daten.decode("utf-8")
    except UnicodeDecodeError:
        text = daten.decode("cp1252", errors="replace")
    if art == "text" or (daten[:4000] and sum(c < 9 for c in daten[:4000]) == 0):
        e.art = "Text"
        e.text = verdichte(text)
    else:
        e.art, e.hinweise = (endung or "ohne Endung").upper(), ["nicht lesbar: unbekanntes Format"]

def lies_zip(pfad, e, tiefe):
    e.art = "ZIP"
    try:
        z = zipfile.ZipFile(pfad)
    except zipfile.BadZipFile:
        e.hinweise.append("beschädigtes Archiv")
        return
    with z:
        infos = [i for i in z.infolist() if not i.is_dir() and "__MACOSX" not in i.filename
                 and os.path.basename(i.filename).lower() not in UNSICHTBAR and not os.path.basename(i.filename).startswith("~$")]
        if sum(i.file_size for i in infos) > ARCHIV_MAX_BYTES:
            e.hinweise.append("zu groß zum Lesen (Schutz vor Archiv-Bomben): entpacken und ablegen")
            return
        e.umfang = mal(len(infos), "Datei", "Dateien")
        for i in infos:
            if i.flag_bits & 0x1:
                e.hinweise.append("mit Kennwort geschützt")
                return
            name = i.filename if i.flag_bits & 0x800 else _cp437(i.filename)
            e.teile.append((name, z.read(i)))
    e.text = "Inhalt:\n" + "\n".join(f"- {n}" for n, _ in e.teile)

def _cp437(n):
    try:
        return n.encode("cp437").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return n

# ---------- Schreiben ----------
def ziel_von(rel):
    return os.path.join(ZIEL, rel + ".md")

def schreibe(rel, quelle_anzeige, e, sha):
    tokens = int(len(e.text) / ZEICHEN_JE_TOKEN)
    if len(e.text) > TEXT_ZEICHEN:
        e.text = e.text[:TEXT_ZEICHEN] + "\n\n[gekürzt: Rest nur im Original]"
        e.hinweise.append(f"gekürzt auf {TEXT_ZEICHEN} Zeichen")
    kopf = (f"# {os.path.basename(rel)}\n\n"
            f"> Lesefassung von `{quelle_anzeige}`, maschinell erzeugt, nicht bearbeiten. Zitiert wird das Original "
            f"(Seite, Folie, Blatt).\n"
            f"> {e.art}" + (f", {e.umfang}" if e.umfang else "") + f"; {zahl(len(e.text))} Zeichen, etwa {zahl(tokens)} Tokens; "
            f"SHA-256 {sha[:12]}\n")
    if e.hinweise:
        kopf += "> Hinweise: " + "; ".join(e.hinweise) + "\n"
    if e.teile:
        kopf += f"> Inhalt einzeln: `{os.path.join(ZIEL, rel).replace(os.sep, '/')}/`\n"
    ziel = ziel_von(rel)
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, "w", encoding="utf8") as h:
        h.write(kopf + "\n" + e.text + "\n")
    return {"art": e.art, "umfang": e.umfang, "tokens": tokens, "hinweise": e.hinweise, "ziel": ziel.replace(os.sep, "/")}

def verarbeite(pfad, rel, quelle_anzeige, sha, tiefe=0):
    """Eine Datei (echter Pfad) lesen und schreiben, Teile (Anhaenge, Archivinhalt) rekursiv. Gibt Index-Zeilen zurueck."""
    e = Ergebnis("?")
    try:
        lies(pfad, os.path.basename(rel), e, sha, os.path.join(ZIEL, rel), tiefe)
    except Exception as x:                     # eine kaputte Datei darf den Lauf nicht stoppen
        if isinstance(x, ModuleNotFoundError):
            e.hinweise.append(f"nicht lesbar: Python-Paket {x.name} fehlt (python3 tools/umgebung.py)")
            return [(rel, schreibe(rel, quelle_anzeige, e, sha))]
        kaputt = type(x).__name__ in ("PackageNotFoundError", "BadZipFile", "KeyError", "InvalidFileException")
        e.hinweise.append("beschädigt oder kein gültiges Dateiformat" if kaputt else f"Fehler beim Lesen: {type(x).__name__}: {str(x)[:100]}")
    zeilen = [(rel, schreibe(rel, quelle_anzeige, e, sha))]
    if e.teile and tiefe < ARCHIV_TIEFE:
        with tempfile.TemporaryDirectory() as t:
            for k, (name, inhalt) in enumerate(e.teile):
                sicher = re.sub(r'[<>:"\\|?*\x00-\x1f]', "_", name).lstrip("/").replace("../", "")
                teil_rel = f"{rel}/{sicher}"
                if isinstance(inhalt, Msg):
                    sub = Ergebnis("?")
                    try:
                        lies_msg(inhalt, sub, sha, None, tiefe + 1)
                    except Exception as x:
                        sub.hinweise.append(f"Fehler beim Lesen: {type(x).__name__}")
                    zeilen.append((teil_rel, schreibe(teil_rel, f"{quelle_anzeige} > {name}", sub, sha)))
                    for n2, i2 in sub.teile:
                        if isinstance(i2, bytes):
                            p2 = os.path.join(t, f"{k}-{os.path.basename(n2)}")
                            open(p2, "wb").write(i2)
                            zeilen += verarbeite(p2, f"{teil_rel}/{n2}", f"{quelle_anzeige} > {name} > {n2}",
                                                 hashlib.sha256(i2).hexdigest(), tiefe + 2)
                    continue
                p = os.path.join(t, f"{k}-{os.path.basename(sicher) or 'teil'}")
                with open(p, "wb") as h:
                    h.write(inhalt)
                zeilen += verarbeite(p, teil_rel, f"{quelle_anzeige} > {name}", hashlib.sha256(inhalt).hexdigest(), tiefe + 1)
    return zeilen

# ---------- Lauf ----------
def bestand():
    try:
        for k in ast.parse(open(os.path.join(HIER, "pflege-check.py"), encoding="utf8").read()).body:
            if isinstance(k, ast.Assign) and getattr(k.targets[0], "id", "") == "BESTAND":
                return list(ast.literal_eval(k.value))
    except (OSError, SyntaxError, ValueError):
        pass
    return []

def quellen(nur=None):
    wurzeln = [nur] if nur else QUELLEN + bestand()
    aus = []
    for w in wurzeln:
        if os.path.isfile(w):
            aus.append(w)
            continue
        for d, ds, fs in os.walk(w):
            ds[:] = [x for x in ds if not x.startswith(".") and os.path.join(d, x).replace(os.sep, "/") not in AUSLASSEN
                     and not os.path.join(d, x).replace(os.sep, "/").startswith(tuple(a + "/" for a in AUSLASSEN))]
            for f in fs:
                if f.startswith(("~$", ".~lock", ".")) or f.lower() in UNSICHTBAR:
                    continue
                aus.append(os.path.join(d, f))
    return sorted(p.replace(os.sep, "/") for p in aus
                  if not p.replace(os.sep, "/").startswith(tuple(a + "/" for a in AUSLASSEN)))

def summe(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def index(stand):
    zeilen, probleme, gesamt = [], [], 0
    for q in sorted(stand):
        for rel, info in stand[q]["eintraege"]:
            gesamt += info["tokens"]
            hinweis = "; ".join(info["hinweise"])
            zeilen.append(f"| [{rel}](<{os.path.relpath(info['ziel'], ZIEL).replace(os.sep, '/')}>) | {info['art']} | "
                          f"{info['umfang']} | {zahl(info['tokens'])} | {hinweis.replace('|', '/')} |")
            if re.search(r"nicht lesbar|verschlüsselt|ohne Textebene|Fehler|Kennwort|beschädigt|gültiges|fehlt|zu groß|LibreOffice fehlt", hinweis):
                probleme.append(f"- `{rel}`: {hinweis}")
    text = ("# Lesefassungen: Übersicht\n\n> Vom Werkzeug erzeugt (`python3 tools/lesefassung.py`), nicht bearbeiten. "
            "Lesen: erst diese Übersicht, dann den Kopf einer Lesefassung, dann gezielt suchen (`grep -n`) und "
            "nur die passenden Abschnitte lesen.\n\n"
            f"{len(zeilen)} Lesefassungen, zusammen etwa {zahl(gesamt)} Tokens.\n\n")
    if probleme:
        text += "## Probleme (dem Nutzer melden)\n" + "\n".join(probleme) + "\n\n"
    text += "## Alle\n| Lesefassung | Art | Umfang | Tokens etwa | Hinweise |\n|---|---|---|---|---|\n" + "\n".join(zeilen) + "\n"
    with open(os.path.join(ZIEL, "INDEX.md"), "w", encoding="utf8") as h:
        h.write(text)
    return len(probleme)

def main():
    ap = argparse.ArgumentParser(description="Lesefassungen aller Quellen erzeugen")
    ap.add_argument("--datei")
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--alle", action="store_true")
    a = ap.parse_args()
    stand = json.load(open(STAND, encoding="utf8")) if os.path.isfile(STAND) else {}
    if stand.get("_version") != VERSION:
        stand = {}
    stand.pop("_version", None)
    jetzt = quellen(a.datei)
    if a.datei and not jetzt:
        sys.exit(f"ABBRUCH: {a.datei} gibt es nicht")
    offen = []
    for q in jetzt:
        st = os.stat(q)
        alt = stand.get(q)
        if not a.alle and alt and alt["groesse"] == st.st_size and alt["mtime"] == int(st.st_mtime) \
                and all(os.path.isfile(i["ziel"]) for _, i in alt["eintraege"]):
            continue
        sha = summe(q)
        if not a.alle and alt and alt["sha"] == sha and all(os.path.isfile(i["ziel"]) for _, i in alt["eintraege"]):
            alt["mtime"] = int(st.st_mtime)
            continue
        offen.append((q, sha, st))
    weg = [q for q in stand if q not in jetzt and not a.datei]
    if a.pruefen:
        for q, _, _ in offen:
            print(f"fehlt oder veraltet: {q}")
        for q in weg:
            print(f"Quelle weg, Lesefassung noch da: {q}")
        sys.exit(1 if offen or weg else 0)
    for q in weg:                                  # nur selbst Erzeugtes entfernen
        for _, i in stand[q]["eintraege"]:
            if os.path.isfile(i["ziel"]):
                os.remove(i["ziel"])
        teil = os.path.join(ZIEL, q)
        if os.path.isdir(teil):
            shutil.rmtree(teil)
        del stand[q]
    for n, (q, sha, st) in enumerate(offen, 1):
        teil = os.path.join(ZIEL, q)
        if os.path.isdir(teil):
            shutil.rmtree(teil)
        eintraege = verarbeite(q, q, q, sha)
        stand[q] = {"sha": sha, "groesse": st.st_size, "mtime": int(st.st_mtime), "eintraege": eintraege}
        print(f"[{n}/{len(offen)}] {q}: {eintraege[0][1]['art']}, etwa {eintraege[0][1]['tokens']} Tokens"
              + (f", {len(eintraege) - 1} Teile" if len(eintraege) > 1 else ""))
    os.makedirs(ZIEL, exist_ok=True)
    with open(STAND, "w", encoding="utf8") as h:
        json.dump({"_version": VERSION, **stand}, h, ensure_ascii=False, indent=0)
    probleme = index(stand)
    print(f"Fertig: {len(offen)} neu oder geändert, {len(weg)} entfernt, {len(stand)} Quellen. Übersicht: {ZIEL}/INDEX.md"
          + (f"; {probleme} Probleme (oben in der Übersicht)" if probleme else ""))
    if not texterkennung_da() and any("Texterkennung nicht installiert" in "; ".join(i["hinweise"])
                                      for s in stand.values() for _, i in s["eintraege"]):
        print("Hinweis: Scans ohne Textebene gefunden; Texterkennung braucht tesseract (python3 tools/umgebung.py).")

if __name__ == "__main__":
    main()
