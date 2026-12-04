#!/usr/bin/env python3
"""Zitat-Pruefung: jedes „…“-Zitat im Text gegen die Textebene seiner Quelle, Fundstelle gegen Seitenzahl.
Aendert nichts. Start: python3 tools/zitat-check.py [datei.md ...] [--md AUSGABE.md]
Ohne Dateiangabe: die Arbeitsfassung laut wiki/overview.md plus WEITERE_TEXTE.
Exit 0 = alles OK, 1 = etwas zu pruefen, 2 = Pruefung nicht moeglich. Braucht poppler (pdftotext) fuer PDFs.

Erkannte Fundstellen:
  `datei.pdf` S. 4      (auch S. 4–6 oder S. 4, 7; Dateiname oder Pfad; auch .md, .txt, .html ohne Seite)
  Kurzname S. 4         (Kurznamen unten eintragen)
  Name ohne Seite       (z. B. Norm oder Standard; in OHNE_SEITE eintragen, durchsucht die ganze Datei)
  Anlage 2, S. 3        (Zuordnung unten eintragen)
  S. 4                  (allein: gilt fuer die letzte davor im selben Absatz genannte Quelle)
Gedruckte Seitenzahlen (Fachliteratur): Versatz je Datei in SEITENVERSATZ eintragen.
Word, PowerPoint, Excel, Mails, Archive: geprueft gegen die Lesefassung (tools/lesefassung.py); bei PowerPoint gilt
„S. N“ als Folie N, bei Excel als Blatt N, Word und Mails haben keine Seiten.
Grenzen: Prueft nur den Wortlaut, NICHT Datum, Urheber oder Zusammenhang. Bei Auslassungen wird jeder
Teil einzeln gesucht, die Reihenfolge nicht. Nur „…“-Zitate werden erkannt."""
import argparse, collections, html, os, re, shutil, subprocess, sys, unicodedata
from functools import lru_cache

# ===== KONFIGURATION (Pfade ab Projektordner) =====
STATUS = "wiki/overview.md"                 # nennt: **Arbeitsfassung:** `wiki/datei.md`
WEITERE_TEXTE = []                          # weitere Texte, die nach aussen gehen
QUELLORDNER = ["rohquellen"]                # hier werden Dateinamen aus Fundstellen gesucht
KURZNAMEN = {}                              # z. B. {"Hauptdokument": "rohquellen/a/datei.pdf"}
OHNE_SEITE = {}                             # Namen ohne Seitenzahl (Normen, Standards), z. B. {"DIN 5008": "rohquellen/normen/din-5008.pdf"}
ANLAGEN = {}                                # z. B. {"1": ["rohquellen/a/datei.pdf"]}; bei geschwaerzten: das ORIGINAL
ERSATZTEXT = {}                             # Original ohne Textebene -> Abschrift; Treffer gilt NICHT als OK
EIGENE_QUELLEN = {"wiki/quellen/angaben-nutzer.md"}  # Dateien in wiki/, die als Primaerquelle zaehlen
SEITENVERSATZ = {}                          # gedruckte Seite = PDF-Seite + Versatz, z. B. {"rohquellen/lit/aufsatz.pdf": 230}
PAKET = "ausgabe/probe.pdf"                 # wird mit --paket geprueft: ist jedes Zitat angekommen?
# ==================================================

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

# ---------- Text holen und angleichen ----------
class NichtLesbar(Exception):
    pass

def pdf_seitentexte(pfad):
    if not shutil.which("pdftotext"):
        print("ABBRUCH: pdftotext fehlt (poppler installieren).")   # sonst saehe alles wie „nicht gefunden“ aus
        sys.exit(2)
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", pfad, "-"], capture_output=True, text=True)
    if r.returncode:
        raise NichtLesbar(f"{pfad}: {r.stderr.strip()[:80]}")
    seiten = r.stdout.split("\f")
    return seiten[:-1] if len(seiten) > 1 and not seiten[-1].strip() else seiten

def html_text(roh):
    try:
        t = roh.decode("utf-8")
    except UnicodeDecodeError:
        t = roh.decode("cp1252", errors="replace")
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", t, flags=re.S)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</h\d>|</dt>|</dd>|</li>|</tr>|</td>", "\n", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t))

@lru_cache(None)
def seiten(pfad):
    """Liste der Seitentexte (Markdown, HTML, TXT = eine Seite); None = Datei fehlt."""
    if not os.path.isfile(pfad):
        return None
    if pfad.lower().endswith(".pdf"):
        return pdf_seitentexte(pfad)
    if not pfad.lower().endswith((".md", ".txt", ".html", ".htm", ".csv")):
        lf = os.path.join("lesefassung", pfad) + ".md"
        if not os.path.isfile(lf):
            raise NichtLesbar(f"{pfad}: keine Lesefassung (python3 tools/lesefassung.py)")
        with open(lf, encoding="utf8") as h:
            text = h.read()
        text = re.sub(r"\A# [^\n]*\n\n(?:>[^\n]*\n)+", "", text, count=1)      # Kopf der Lesefassung
        teile = re.split(r"^## (?:Seite|Folie|Blatt) [^\n]*\n", text, flags=re.M)
        return teile[1:] if len(teile) > 1 else [text]
    with open(pfad, "rb") as h:
        roh = h.read()
    return [html_text(roh) if pfad.lower().endswith((".html", ".htm")) else roh.decode("utf-8", errors="replace")]

ZEICHEN = '„“”"‚‘’\'«»‹›`´'

@lru_cache(None)
def norm(s, stufe):
    """Stufe 1: nur Satzzeichen-Varianten und Umbrueche. 2: ohne Gross/klein. 3: nur Buchstaben und Ziffern."""
    s = unicodedata.normalize("NFKC", s)                       # Ligaturen
    s = s.replace("‐", "-").replace("‑", "-").replace("­", "").replace("​", "")
    s = re.sub(r"(\w)-\s*\n\s*(?=[a-zäöüß])", r"\1", s)       # Silbentrennung am Zeilenende
    s = s.replace("–", "-").replace("—", "-").replace("…", "...")
    for z in ZEICHEN:
        s = s.replace(z, "")
    s = re.sub(r"\s+", " ", s).strip()
    if stufe >= 2:
        s = s.lower()
    if stufe >= 3:
        s = re.sub(r"[^0-9a-zäöüß]", "", s)
    return s

def suche(teil, texte):
    """(stufe, index) des besten Treffers oder None."""
    for stufe in (1, 2, 3):
        n = norm(teil, stufe)
        for i, t in enumerate(texte):
            if n and n in norm(t, stufe):
                return stufe, i
    return None

def teile(zitat):
    z = re.sub(r"\[sic\]", "…", zitat)
    z = re.sub(r"\[([a-zA-ZäöüÄÖÜ])\]", r"\1", z)             # [a]ngepasster Anfangsbuchstabe
    stuecke = re.split(r"\[…\]|\[\.\.\.\]|…|\.\.\.|\[[^\]]{3,}\]", z)
    return [s.strip(" ,;:.") for s in stuecke if s.strip(" ,;:.")]

# ---------- Zitate und Fundstellen erkennen ----------
def leeren(t):
    """Kommentare, Codebloecke und Platzhalterzeilen leeren; Zeilennummern bleiben."""
    t = re.sub(r"<!--.*?-->|```.*?```", lambda m: "\n" * m[0].count("\n"), t, flags=re.S)
    return "\n".join("" if "PLATZHALTER" in z else z for z in t.split("\n"))

def zitate_in(text):
    """Aeusserste „…“-Zitate als (anfang, ende, inhalt)."""
    erg, tiefe, start = [], 0, 0
    for i, c in enumerate(text):
        if c == "„":
            if tiefe == 0:
                start = i
            tiefe += 1
        elif c in "“”" and tiefe:
            tiefe -= 1
            if tiefe == 0:
                erg.append((start, i + 1, text[start + 1:i]))
    return erg

SEITEN = r"(?P<{0}a>\d+)(?:\s?[–-]\s?(?P<{0}b>\d+))?(?P<{0}m>(?:, \d+(?:[–-]\d+)?)*)"
MUSTER = [r"`(?P<datei>[^`\n]+\.(?:pdf|md|txt|html?|docx?|docm|pptx?|pptm|xlsx?|xlsm|csv|eml|msg|rtf|odt|odp|ods))`(?:,? (?:S\.|Seite) ?" + SEITEN.format("d") + ")?",
          r"\bAnlage (?P<anl>\d+[a-z]?)(?:,? (?:S\.|Seite) ?" + SEITEN.format("n") + ")?"]
if KURZNAMEN:
    MUSTER.append(r"\b(?P<kurz>" + "|".join(map(re.escape, sorted(KURZNAMEN, key=len, reverse=True)))
                  + r"),? (?:S\.|Seite) ?" + SEITEN.format("k"))
if OHNE_SEITE:
    MUSTER.append(r"\b(?P<ohne>" + "|".join(map(re.escape, sorted(OHNE_SEITE, key=len, reverse=True))) + r")(?![\w/])")
MUSTER.append(r"(?<![\w.])(?<!\w )(?<!, )(?P<nackt>(?:S\.|Seite) ?" + SEITEN.format("s") + ")")   # „(S. 84)“: erbt die Quelle davor
FUNDSTELLE = re.compile("|".join(MUSTER))
SATZENDE = re.compile(r"(?<!\bS)(?<!Nr)(?<!Abs)(?<!z\. B)(?<!vgl)(?<!bzw)(?<!ca)(?<!Dr)(?<!\bf)(?<!ff)[.!?;:](?=\s+[A-ZÄÖÜ„(])")

def absatz(text, pos):
    a, b = text.rfind("\n", 0, pos) + 1, text.find("\n", pos)
    return a, len(text) if b < 0 else b

def waehle(text, za, ze, funde):
    """Fundstellen des Absatzes, die wahrscheinlichste zuerst: danach im Satz, davor im Satz, naechste im Absatz."""
    a, b = absatz(text, za)
    im_absatz = [m for m in funde if a <= m.start() < b]
    enden = [a] + [a + m.end() for m in SATZENDE.finditer(text[a:b])] + [b]
    s0 = max(e for e in enden if e <= za)
    s1 = min([e for e in enden if e >= ze] + [b])
    def rang(m):
        if ze <= m.start() < s1:
            return (0, m.start() - ze)
        if s0 <= m.start() < za:
            return (1, za - m.start())
        return (2 if m.start() >= ze else 3, abs(m.start() - ze))
    return sorted(im_absatz, key=rang)

def seitenliste(m, p):
    if not m[p + "a"]:
        return []
    erg = list(range(int(m[p + "a"]), int(m[p + "b"] or m[p + "a"]) + 1))
    for x, y in re.findall(r"(\d+)(?:[–-](\d+))?", m[p + "m"] or ""):
        erg += range(int(x), int(y or x) + 1)
    return erg

@lru_cache(None)
def dateiindex():
    idx = collections.defaultdict(list)
    for w in QUELLORDNER + ["wiki"]:
        for d, _, fs in os.walk(w):
            for f in fs:
                idx[f].append(os.path.join(d, f))
    return idx

def quellen(m, erbe=None):
    """(Liste (pfad, seiten), Fehlertext) zu einer Fundstelle; erbe = Fundstelle davor (fuer „S. N“ allein)."""
    g = m.groupdict()
    if g["nackt"]:
        if erbe is None:
            return [], "Seitenangabe ohne vorher genannte Quelle im Absatz"
        liste, fehler = quellen(erbe)
        return [(p, seitenliste(m, "s") if len(liste) == 1 else []) for p, _ in liste], fehler
    if g["datei"]:
        name, nr = g["datei"], seitenliste(m, "d")
        pfade = [name] if os.path.isfile(name) else dateiindex().get(name, [])
        if len(pfade) != 1:
            return [], ("Datei fehlt: " if not pfade else "Dateiname mehrdeutig, Pfad nennen: ") + name
    elif g["anl"]:
        pfade, nr = ANLAGEN.get(g["anl"], []), seitenliste(m, "n")
        if not pfade:
            return [], f"Anlage {g['anl']} fehlt in ANLAGEN"
        if len(pfade) > 1:
            nr = []                       # bei mehreren Dateien ist die Seite nicht eindeutig
    elif g.get("ohne"):
        pfade, nr = [OHNE_SEITE[g["ohne"]]], []
    else:
        pfade, nr = [KURZNAMEN[g["kurz"]]], seitenliste(m, "k")
    return [(p, nr) for p in pfade], ""

RANG = ["OK exakt", "OK angeglichen", "pruefen: Zuordnung der Fundstelle", "pruefen: nur Buchstabenfolge",
        "nur sekundaer belegt", "falsche Seite", "ohne Textebene: am Bild pruefen", "nicht gefunden",
        "Fundstelle unbrauchbar"]
OK_BIS = 1
(ZUORDNUNG, BUCHSTABEN, SEKUNDAER, SEITE_FALSCH, OHNE_TEXT, NICHT_DA, UNBRAUCHBAR) = range(2, 9)

def pruefe_teil(teil, liste):
    """(rang, detail) fuer einen Zitatteil gegen eine Liste (pfad, seiten)."""
    beste = (NICHT_DA, "")
    for pfad, nr in liste:
        texte = seiten(pfad)
        if texte is None:
            beste = min(beste, (UNBRAUCHBAR, f"Datei fehlt: {pfad}"))
            continue
        if sum(len(t.strip()) for t in texte) < 50 and pfad.lower().endswith(".pdf"):
            ersatz = ERSATZTEXT.get(pfad)
            if ersatz and seiten(ersatz) and suche(teil, seiten(ersatz)):
                beste = min(beste, (SEKUNDAER, f"nur in Abschrift {ersatz}"))
            else:
                beste = min(beste, (OHNE_TEXT, pfad))
            continue
        v = SEITENVERSATZ.get(os.path.normpath(pfad), 0)   # Fundstellen nennen die gedruckte Seite
        nr = [n - v for n in nr]
        zuviel = [n + v for n in nr if not 0 < n <= len(texte)]
        wahl = [n for n in nr if 0 < n <= len(texte)] if nr else list(range(1, len(texte) + 1))
        t = suche(teil, [texte[n - 1] for n in wahl])
        if not t and len(wahl) > 1:       # Zitat laeuft ueber den Seitenumbruch
            ganz = suche(teil, ["\n".join(texte[n - 1] for n in wahl)])
            t = ganz and (ganz[0], 0)
        if t:
            ort = f"{os.path.basename(pfad)} S. {wahl[t[1]] + v}"
            sekundaer = os.path.normpath(pfad).startswith("wiki" + os.sep) and os.path.normpath(pfad) not in EIGENE_QUELLEN
            rang = SEKUNDAER if sekundaer else {1: 0, 2: 1, 3: BUCHSTABEN}[t[0]]
            if zuviel:
                rang, ort = SEITE_FALSCH, ort + f", genannt auch S. {zuviel} (Datei reicht bis S. {len(texte) + v})"
            beste = min(beste, (rang, ort))
        else:
            woanders = suche(teil, texte)
            if woanders:
                beste = min(beste, (SEITE_FALSCH, f"steht auf S. {woanders[1] + 1 + v} von {os.path.basename(pfad)}"))
            elif zuviel:
                beste = min(beste, (UNBRAUCHBAR, f"S. {zuviel} liegt ausserhalb der Datei (S. {1 + v} bis {len(texte) + v})"))
    return beste

def pruefe(zitat, liste):
    ergebnisse = [pruefe_teil(t, liste) for t in teile(zitat)]
    return max(r for r, _ in ergebnisse), "; ".join(dict.fromkeys(d for _, d in ergebnisse if d))

def anderswo(zitat):
    """Wo steht der laengste Teil sonst in den Quellordnern?"""
    laengster = max(teile(zitat), key=len)
    treffer = []
    for name, pfade in sorted(dateiindex().items()):
        for p in pfade:
            if p.startswith("wiki" + os.sep) or not p.lower().endswith((".pdf", ".md", ".txt", ".html", ".htm")):
                continue
            try:
                t = suche(laengster, seiten(p) or [])
            except NichtLesbar:
                continue
            if t:
                treffer.append(f"{name} S. {t[1] + 1 + SEITENVERSATZ.get(os.path.normpath(p), 0)}")
    return ", ".join(treffer[:4])

def arbeitsfassung():
    if not os.path.isfile(STATUS):
        return None
    with open(STATUS, encoding="utf8") as h:
        m = re.search(r"\*\*Arbeitsfassung:\*\* `([^`]+\.md)`", leeren(h.read()))
    return m and m[1]

def main():
    ap = argparse.ArgumentParser(description="Zitate gegen Quellen pruefen")
    ap.add_argument("texte", nargs="*")
    ap.add_argument("--md", help="Ergebnis in diese Datei statt auf den Bildschirm")
    ap.add_argument("--paket", action="store_true", help=f"zusaetzlich: steht jedes Zitat in {PAKET}?")
    a = ap.parse_args()
    texte = a.texte or [t for t in [arbeitsfassung()] + WEITERE_TEXTE if t]
    fehlt = [t for t in texte if not os.path.isfile(t)]
    if not texte or fehlt:
        print(f"ABBRUCH: Kein Text zum Pruefen. {('Fehlt: ' + ', '.join(fehlt)) if fehlt else 'Keine Arbeitsfassung in ' + STATUS}")
        return 2
    paket = None
    if a.paket:
        if not os.path.isfile(PAKET):
            print(f"ABBRUCH: {PAKET} fehlt.")
            return 2
        paket = ["\n".join(seiten(PAKET))]
    zeilen, hinweise = [], []
    for datei in texte:
        with open(datei, encoding="utf8") as h:
            text = leeren(h.read())
        funde = list(FUNDSTELLE.finditer(text))
        erben, letzte = {}, None                   # „S. N“ allein -> letzte benannte Quelle im selben Absatz
        for m in funde:
            if m["nackt"]:
                if letzte and absatz(text, letzte.start()) == absatz(text, m.start()):
                    erben[m.start()] = letzte
            else:
                letzte = m
        gerade = len(re.findall(r'"[^"\n]{4,}"', text))
        if gerade:
            hinweise.append(f"{datei}: {gerade} Stelle(n) mit geraden Anfuehrungszeichen werden NICHT geprueft.")
        fremd = len(re.findall(r"“[^„“”\n]{4,}”|»[^»«\n]{4,}«|«[^«»\n]{4,}»", text))
        if fremd:
            hinweise.append(f"{datei}: {fremd} Stelle(n) mit “…” oder »…« werden NICHT geprueft.")
        if text.count("„") != sum(1 + z.count("„") for _, _, z in zitate_in(text)):
            hinweise.append(f"{datei}: Ein „ ohne schliessendes Zeichen. Danach wird nichts verlaesslich erkannt.")
        for za, ze, zitat in zitate_in(text):
            if not teile(zitat):
                continue
            rang, detail, ort = UNBRAUCHBAR, "keine Fundstelle im Absatz", "–"
            for i, m in enumerate(waehle(text, za, ze, funde)):
                liste, fehler = quellen(m, erben.get(m.start()))
                r, d = pruefe(zitat, liste) if liste else (UNBRAUCHBAR, fehler)
                if i == 0:
                    rang, detail, ort = r, d, m[0]
                    if r <= OK_BIS:
                        break
                elif r <= OK_BIS and rang > OK_BIS:   # nur eine andere Fundstelle im Absatz traegt das Zitat
                    rang, detail, ort = ZUORDNUNG, f"steht in {d}; naechste Fundstelle war {ort}", m[0]
                    break
            sonst = anderswo(zitat) if rang >= SEITE_FALSCH else ""
            drin = ""
            if paket:
                drin = "ja" if all(suche(t, paket) for t in teile(zitat)) else "NEIN"
            zeilen.append((rang, datei, text.count("\n", 0, za) + 1, zitat, ort, detail, sonst, drin))
    zeilen.sort(key=lambda z: (-z[0], z[1], z[2]))
    zahl = collections.Counter(z[0] for z in zeilen)
    kopf = f"Zitate gesamt: {len(zeilen)}" + "".join(f" · {RANG[r]}: {zahl[r]}" for r in sorted(zahl, reverse=True))
    zelle = lambda s: s.replace("|", "/").replace("\n", " ")
    aus = [kopf, *hinweise, "", "| Datei:Zeile | Zitat | Fundstelle | Ergebnis | Detail | Steht sonst in | Im Paket |", "|---|---|---|---|---|---|---|"]
    for rang, datei, nr, zitat, ort, detail, sonst, drin in zeilen:
        kurz = zitat if len(zitat) <= 90 else zitat[:87] + "…"
        aus.append(f"| {datei}:{nr} | „{zelle(kurz)}“ | {zelle(ort)} | **{RANG[rang]}** | {zelle(detail)} | {zelle(sonst)} | {drin} |")
    if a.md:
        with open(a.md, "w", encoding="utf8") as h:
            h.write("\n".join(aus) + "\n")
        print("\n".join([kopf, *hinweise]))
    else:
        print("\n".join(aus))
    return 1 if hinweise or any(z[0] > OK_BIS or z[7] == "NEIN" for z in zeilen) else 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except NichtLesbar as e:
        print(f"ABBRUCH: PDF nicht lesbar: {e}")
        sys.exit(2)
