#!/usr/bin/env python3
"""Markdown -> A4-PDF im Briefsatz. Start: python3 tools/md2pdf.py quelle.md ziel.pdf [--html zwischen.html] [--folien]
Druckweg: macOS ueber Swift + WebKit (Command Line Tools). Ohne swiftc (Windows, Linux) oder mit WIKI_PDF=browser
ueber Edge, Chrome oder Chromium im Hintergrund (Pfad notfalls in WIKI_BROWSER). --folien: Querformat 16:9,
jede ##-Ueberschrift beginnt eine neue Folie, Bloecke ::: notes ... ::: (Sprechernotizen) werden weggelassen.

Kann: # bis ###, Absaetze, **fett**, *kursiv*, `code`, [Link](ziel) (nur der Text wird gedruckt),
Listen mit - oder 1. (eingerueckt auch verschachtelt), Tabellen, > Zitatblock, --- als Linie,
Zeilenumbruch durch Backslash oder zwei Leerzeichen am Zeilenende, <!-- Kommentare --> (werden entfernt),
![Beschreibung](pfad) fuer PNG, JPG, GIF, SVG, WEBP (eingebettet; Pfad relativ zur Quelle oder zu --basis).
Bei allem anderen bricht es ab, statt es roh zu drucken."""
import argparse, hashlib, html, os, re, subprocess, sys, tempfile

# ===== KONFIGURATION: Satzbild =====
CSS = """
body{font:10.5pt/1.35 Helvetica,Arial,sans-serif;margin:0;color:#000;background:#fff}
h1{font-size:13.5pt;margin:20px 0 12px}h2{font-size:12pt;margin:20px 0 8px}h3{font-size:10.5pt;margin:16px 0 5px}
h1,h2,h3{break-after:avoid;page-break-after:avoid;line-height:1.3}
p{margin:0 0 10px;text-align:justify;-webkit-hyphens:auto;hyphens:auto;orphans:3;widows:3}
li{margin:4px 0;-webkit-hyphens:auto;hyphens:auto;orphans:3;widows:3}ul,ol{margin:6px 0 10px;padding-left:1.5em}
table{border-collapse:collapse;width:99.5%;margin:6px 0 12px}
td,th{border:1px solid #999;padding:4px 6px;text-align:left;vertical-align:top;font-size:9.5pt}
tr{break-inside:avoid;page-break-inside:avoid}
blockquote{margin:6px 0 10px 1.5em}hr{border:0;border-top:1px solid #ccc;margin:22px 0 16px}
code{font:inherit}img.bild{display:block;max-width:100%;max-height:120mm;margin:8px auto;break-inside:avoid}
/* WebKit ignoriert break-after:avoid. Deshalb nimmt der Block Platz fuer den Folgetext mit (Polster + negativer Rand). */
.kh{break-inside:avoid;page-break-inside:avoid;padding-bottom:4.5em;margin-bottom:-4.5em}
.ki{break-inside:avoid;page-break-inside:avoid;padding-bottom:3.2em;margin-bottom:-3.2em}
"""
RAENDER_MM = {"oben": 20, "unten": 20, "links": 25, "rechts": 20}
SEITENZAHL = "Seite {k} von {n}"           # unten rechts; "" = keine Seitenzahlen
FOLIEN_CSS = """
body{font:20pt/1.35 Helvetica,Arial,sans-serif}h1{font-size:34pt;margin:0 0 18px}h2{font-size:28pt;margin:0 0 18px}
h3{font-size:22pt}p{text-align:left;hyphens:manual;-webkit-hyphens:manual}td,th{font-size:16pt}
h1,h2{break-before:page;page-break-before:always}body>:first-child{break-before:auto;page-break-before:auto}
"""
FOLIEN_MM = (338.7, 190.5)                 # 16:9 wie PowerPoint (13,33 x 7,5 Zoll)
BROWSER = [                                # erster gefundener gewinnt; WIKI_BROWSER geht vor
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "msedge", "google-chrome", "chromium", "chromium-browser", "/opt/pw-browsers/chromium",
]
# ===================================

class Unbekannt(Exception):
    pass

BASIS = "."                                # Ordner, gegen den Bildpfade aufgeloest werden (--basis)
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".svg": "image/svg+xml",
        ".webp": "image/webp"}

def bild(alt, pfad):
    """Bild als eingebettete Daten (geht in WebKit und Browser, ohne Dateizugriff)."""
    import base64
    voll = os.path.normpath(os.path.join(BASIS, urllib_unquote(pfad.strip("<>"))))
    art = MIME.get(os.path.splitext(voll)[1].lower())
    if not art:
        raise Unbekannt(f"Bildformat nicht unterstuetzt: {pfad} (PNG, JPG, GIF, SVG, WEBP)")
    if not os.path.isfile(voll):
        raise Unbekannt(f"Bild fehlt: {voll}")
    with open(voll, "rb") as h:
        daten = base64.b64encode(h.read()).decode()
    return f'<img class="bild" alt="{html.escape(alt)}" src="data:{art};base64,{daten}">'

def urllib_unquote(t):
    import urllib.parse
    return urllib.parse.unquote(t)

def inline(s):
    stuecke = []
    def merken(t):                      # Code vor weiterer Ersetzung schuetzen
        stuecke.append(t)
        return f"\x00{len(stuecke) - 1}\x00"
    s = re.sub(r"`([^`]+)`", lambda m: merken("<code>" + html.escape(m[1], quote=False) + "</code>"), s)
    s = re.sub(r"\\([\\`*_\[\]#>|-])", lambda m: merken(html.escape(m[1])), s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", lambda m: merken(bild(m[1], m[2])), s)
    if re.search(r"!\[|<[A-Za-z/]|\[\[|~~", s):
        raise Unbekannt("HTML, Wikilink, Durchstreichung oder unvollstaendiges Bild")
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])", r"<em>\1</em>", s)
    if "**" in s or "`" in s:
        raise Unbekannt("** oder ` ohne Gegenstueck")
    return re.sub(r"\x00(\d+)\x00", lambda m: stuecke[int(m[1])], s)

def verbinde(zeilen):
    """Zeilen eines Absatzes; Backslash oder zwei Leerzeichen am Ende = harter Umbruch."""
    teile, puffer = [], []
    for i, z in enumerate(zeilen):
        hart = i < len(zeilen) - 1 and (z.endswith("  ") or z.endswith("\\"))
        puffer.append(z.rstrip().removesuffix("\\").strip() if hart else z.strip())
        if hart:
            teile.append(" ".join(puffer))
            puffer = []
    teile.append(" ".join(puffer))
    return "<br>".join(inline(t) for t in teile)

PUNKT = re.compile(r"^( *)([-+*]|\d+[.)]) +(.*)$")
BLOCKSTART = re.compile(r"^(#{1,6} |>|\||```|~~~| *([-+*]|1[.)]) +| *(-{3,}|\*{3,}|_{3,}) *$)")

def liste(zeilen, i):
    """Liest eine (verschachtelte) Liste ab Zeile i; Rueckgabe (html, naechste Zeile)."""
    punkte = []                         # [einzug, art, start, [textzeilen]]
    while i < len(zeilen):
        z = zeilen[i]
        m = PUNKT.match(z)
        if m:
            zahl = m[2][:-1] if m[2][0].isdigit() else None
            punkte.append([len(m[1]), "ol" if zahl else "ul", zahl, [m[3]]])
        elif z.strip() and z.startswith(" ") and punkte:
            punkte[-1][3].append(z)     # Fortsetzungszeile
        elif not z.strip() and i + 1 < len(zeilen) and PUNKT.match(zeilen[i + 1]):
            pass                        # Leerzeile zwischen zwei Punkten
        else:
            break
        i += 1
    aus, stapel = [], []                # stapel: (einzug, art)
    for einzug, art, start, text in punkte:
        while stapel and einzug < stapel[-1][0]:
            aus.append(f"</li></{stapel.pop()[1]}>")
        if stapel and einzug == stapel[-1][0] and art != stapel[-1][1]:
            aus.append(f"</li></{stapel.pop()[1]}>")
        if stapel and einzug == stapel[-1][0]:
            aus.append("</li>")
        else:
            attr = f' start="{start}"' if art == "ol" and start != "1" else ""
            aus.append(f"<{art}{attr}>")
            stapel.append((einzug, art))
        aus.append("<li>" + verbinde(text))
    while stapel:
        aus.append(f"</li></{stapel.pop()[1]}>")
    return "".join(aus), i

def zellen(z):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z.strip().strip("|"))]

def wandle(zeilen):
    aus, i = [], 0
    while i < len(zeilen):
        z = zeilen[i]
        try:
            if not z.strip():
                i += 1
            elif re.match(r"^(```|~~~)", z) or re.match(r"^#{4,} ", z) or re.match(r"^ {4,}\S", z):
                raise Unbekannt("Codeblock, eingerueckter Text oder Ueberschrift ab ####")
            elif m := re.match(r"^(#{1,3}) +(.*)$", z):
                aus.append(f"<h{len(m[1])}>{inline(m[2].strip())}</h{len(m[1])}>")
                i += 1
            elif re.match(r"^ *(-{3,}|\*{3,}|_{3,}) *$", z):
                aus.append("<hr>")
                i += 1
            elif z.startswith(">"):
                block = []
                while i < len(zeilen) and zeilen[i].startswith(">"):
                    block.append(re.sub(r"^> ?", "", zeilen[i]))
                    i += 1
                aus.append("<blockquote>" + wandle(block) + "</blockquote>")
            elif z.startswith("|"):
                reihen = []
                while i < len(zeilen) and zeilen[i].startswith("|"):
                    reihen.append(zeilen[i])
                    i += 1
                if len(reihen) < 2 or not re.match(r"^[|:\- ]+$", reihen[1]):
                    raise Unbekannt("Tabelle ohne Trennzeile")
                kopf = "".join(f"<th>{inline(c)}</th>" for c in zellen(reihen[0]))
                rumpf = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in zellen(r)) + "</tr>" for r in reihen[2:])
                aus.append(f"<table><thead><tr>{kopf}</tr></thead><tbody>{rumpf}</tbody></table>")
            elif PUNKT.match(z):
                stueck, i = liste(zeilen, i)
                aus.append(stueck)
            else:
                block = [z]
                i += 1
                while i < len(zeilen) and zeilen[i].strip() and not BLOCKSTART.match(zeilen[i]):
                    block.append(zeilen[i])
                    i += 1
                aus.append("<p>" + verbinde(block) + "</p>")
        except Unbekannt as e:
            if e.args[0].startswith("bei „"):
                raise
            raise Unbekannt(f"bei „{z.strip()[:60]}“ (Anfang des betroffenen Blocks): {e}")
    return "\n".join(aus)

def zusammenhalten(s):
    """Ueberschriften nie allein am Seitenende; ebenso ein Einleitungssatz („…:“ oder „…,“) vor seiner Liste."""
    s = re.sub(r"((?:<h[1-3]>[^\n]*</h[1-3]>(?:\n|$))+)", lambda m: f'<div class="kh">{m[1].strip()}</div>\n', s)
    return re.sub(r"(<p>[^\n]*[,:]</p>)\n(?=<[ou]l\b)", r'<div class="ki">\1</div>\n', s)

def als_html(md, folien=False, seitencss=""):
    """folien: keine Ueberschriften-Gruppen, jede #- und ##-Ueberschrift beginnt eine Seite."""
    md = re.sub(r"<!--.*?-->", "", md.replace("\r\n", "\n").replace("\x00", ""), flags=re.S)
    if folien:
        md = re.sub(r"^:::+ *\{?\.?notes\}? *\n.*?^:::+ *$", "", md, flags=re.M | re.S)
    kopf = re.match(r"\A---\n(.*?)\n---\n", md, re.S)             # pandoc-Kopf (YAML): Titel drucken, Rest nicht
    if kopf:
        f = dict(re.findall(r"^(title|subtitle|author|date):\s*\"?(.*?)\"?\s*$", kopf[1], re.M))
        md = (f"# {f['title']}\n\n" if f.get("title") else "") + "".join(
            f"{f[k]}\n\n" for k in ("subtitle", "author", "date") if f.get(k)) + md[kopf.end():]
    if folien:
        md = re.sub(r"^<!--.*?-->\s*$", "", md, flags=re.M)
    return ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>' + CSS + (FOLIEN_CSS if folien else "") +
            seitencss + "</style></head><body>\n" + (wandle if folien else lambda z: zusammenhalten(wandle(z)))(md.split("\n")) +
            "\n</body></html>\n")

assert inline("**a** *b*") == "<strong>a</strong> <em>b</em>" and inline("2 * 3 * 4") == "2 * 3 * 4"

def drucker():
    """Uebersetzt html2pdf.swift einmal je Fassung der Quelle."""
    quelle = os.path.join(os.path.dirname(os.path.abspath(__file__)), "html2pdf.swift")
    with open(quelle, "rb") as h:
        marke = hashlib.sha256(h.read()).hexdigest()[:12]
    ziel = os.path.join(tempfile.gettempdir(), f"html2pdf-{marke}")
    if not os.path.exists(ziel):
        r = subprocess.run(["swiftc", "-O", "-o", ziel, quelle], capture_output=True, text=True)
        if r.returncode:
            sys.exit("ABBRUCH: html2pdf.swift laesst sich nicht uebersetzen:\n" + r.stderr[-1500:])
    return ziel

def browser():
    import shutil
    for b in [os.environ.get("WIKI_BROWSER", "")] + BROWSER:
        if b and (os.path.isfile(b) or shutil.which(b)):
            return b if os.path.isfile(b) else shutil.which(b)
    return None

def browser_css(folien, stempel=""):
    """Seitengroesse, Raender und Seitenzahl als CSS (Seitenrand-Boxen: Chrome und Edge ab Version 131)."""
    breite, hoehe = FOLIEN_MM if folien else (210, 297)
    r = {k: 12 for k in RAENDER_MM} if folien else RAENDER_MM
    zahl = ""
    if SEITENZAHL:
        teile = re.split(r"(\{k\}|\{n\})", SEITENZAHL)
        inhalt = " ".join({"{k}": "counter(page)", "{n}": "counter(pages)"}.get(t, '"' + t.replace('"', "") + '"')
                          for t in teile if t)
        zahl = f"@bottom-right{{content:{inhalt};font:9pt Helvetica,Arial,sans-serif;vertical-align:middle}}"
    if stempel:
        zahl += f"@top-center{{content:\"{stempel.replace(chr(34), '')}\";font:bold 10pt Helvetica,Arial,sans-serif;color:#c00000}}"
    return (f"@page{{size:{breite}mm {hoehe}mm;margin:{r['oben'] + (6 if stempel else 0)}mm {r['rechts']}mm {r['unten']}mm {r['links']}mm;{zahl}}}"
            "html{-webkit-print-color-adjust:exact}")

def drucke_browser(q, ziel):
    b = browser()
    if not b:
        sys.exit("ABBRUCH: kein Browser fuer den PDF-Druck gefunden (Edge, Chrome oder Chromium). "
                 "Pfad in WIKI_BROWSER setzen oder python3 tools/umgebung.py ansehen.")
    with tempfile.TemporaryDirectory() as profil:
        befehl = [b, "--headless", "--disable-gpu", "--no-sandbox", "--no-first-run", f"--user-data-dir={profil}",
                  "--no-pdf-header-footer", "--print-to-pdf-no-header", f"--print-to-pdf={ziel}",
                  "file:///" + os.path.abspath(q).replace(os.sep, "/").lstrip("/")]
        try:
            return subprocess.run(befehl, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            sys.exit("ABBRUCH: Browser-Druck haengt (120 s).")

def main():
    ap = argparse.ArgumentParser(description="Markdown nach A4-PDF")
    ap.add_argument("quelle")
    ap.add_argument("ziel")
    ap.add_argument("--html", help="Zwischenergebnis zusaetzlich speichern")
    ap.add_argument("--folien", action="store_true", help="Querformat 16:9, eine Folie je ##-Ueberschrift")
    ap.add_argument("--basis", help="Ordner fuer relative Bildpfade (Vorgabe: Ordner der Quelle)")
    ap.add_argument("--stempel", default="", help="Text oben auf jeder Seite (nur Browser-Druck, z. B. Probe-Stempel)")
    a = ap.parse_args()
    global BASIS
    BASIS = a.basis or os.path.dirname(os.path.abspath(a.quelle))
    import shutil
    weg = "browser" if a.folien or a.stempel or os.environ.get("WIKI_PDF") == "browser" or not shutil.which("swiftc") else "webkit"
    with open(a.quelle, encoding="utf8") as h:
        try:
            seite = als_html(h.read(), a.folien, browser_css(a.folien, a.stempel) if weg == "browser" else "")
        except Unbekannt as e:
            sys.exit(f"ABBRUCH: {a.quelle} {e}")
    if a.html:
        with open(a.html, "w", encoding="utf8") as h:
            h.write(seite)
    if os.path.exists(a.ziel):
        os.remove(a.ziel)               # damit nie ein altes PDF als Ergebnis durchgeht
    with tempfile.TemporaryDirectory() as t:
        q = os.path.join(t, "seite.html")
        with open(q, "w", encoding="utf8") as h:
            h.write(seite)
        punkte = [str(RAENDER_MM[k] * 72 / 25.4) for k in ("oben", "unten", "links", "rechts")]
        if weg == "browser":
            r = drucke_browser(q, os.path.abspath(a.ziel))
        else:
            try:
                r = subprocess.run([drucker(), q, os.path.abspath(a.ziel), *punkte, SEITENZAHL],
                                   capture_output=True, text=True, timeout=90)
            except subprocess.TimeoutExpired:
                sys.exit("ABBRUCH: Druck haengt (90 s). In einer Sitzung ohne grafische Anmeldung laeuft WebKit nicht.")
    if r.returncode or not os.path.exists(a.ziel) or os.path.getsize(a.ziel) == 0:
        sys.exit(f"ABBRUCH: kein PDF erzeugt. {r.stderr.strip()[-500:]}")

if __name__ == "__main__":
    main()
