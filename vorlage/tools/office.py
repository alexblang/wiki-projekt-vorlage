#!/usr/bin/env python3
"""Arbeit in Office-Dateien (PowerPoint, Word), sobald sie die Arbeitsfassung sind. Start im Projektordner:
  python3 tools/office.py uebernehmen NAME [--aus DATEI]   Ergebnis NAME aus build.py wird zur Office-Arbeitsfassung
                                                           dokumente/NAME.pptx|.docx (Markdown ist danach eingefroren)
  python3 tools/office.py text DATEI                       Inhalt mit Stellen-Nummern lesen (vor jeder Aenderung)
  python3 tools/office.py pruefen DATEI                    darf jetzt geschrieben werden? Exit 0 ja, 2 nein
  python3 tools/office.py ersetzen DATEI --alt X --neu Y [--stelle N] [--alle]
  python3 tools/office.py einfuegen DATEI.docx --nach N --text T [--stil NAME]     neuer Absatz nach Absatz N
  python3 tools/office.py loeschen DATEI --stelle N         Word: Absatz N, PowerPoint: Folie N
  python3 tools/office.py notiz DATEI.pptx --stelle N --text T                    Sprechernotiz von Folie N ersetzen
  python3 tools/office.py folie DATEI.pptx --nach N --md "## Titel ..."           neue Folie; mit <!-- muster: N -->
                                                           als Kopie einer Beispielfolie der Mastervorlage
  python3 tools/office.py zurueck DATEI [--liste]           letzte Sicherung zurueckholen
Jede Aenderung: erst pruefen, dann Sicherung ausserhalb des Projektordners, dann schreiben, dann Zeile in
wiki/aenderungen.md. Word-Aenderungen erscheinen als nachverfolgte Aenderungen von „Claude“ (annehmen oder ablehnen
in Word: Ueberpruefen). PowerPoint kennt das nicht; dort sind Sicherung und Aenderungsliste die Spur.
Optionen fuer alle Aenderungen: --grund TEXT (fuer die Aenderungsliste), --ziel DATEI (Ergebnis in eine andere Datei,
das Original bleibt unberuehrt; fuer Zeiten, in denen jemand die Datei offen hat)."""
import argparse, copy, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile

# ===== KONFIGURATION =====
ORDNER = "dokumente"                    # hier liegen die Office-Arbeitsfassungen
AUTOR = "Claude"                        # Name an den nachverfolgten Aenderungen in Word
SICHERUNGEN_JE_DATEI = 30
AENDERUNGEN = "wiki/aenderungen.md"
# =========================

HIER = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HIER, ".."))
sys.path.insert(0, HIER)
PY = sys.executable
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
ENDUNG = {"praesentation": ".pptx", "dokument": ".docx"}

def abbruch(t, code=1):
    print("ABBRUCH: " + t, file=sys.stderr)
    sys.exit(code)

def art(datei):
    e = os.path.splitext(datei)[1].lower()
    if e not in (".pptx", ".docx"):
        abbruch(f"{datei}: nur .pptx und .docx (Excel-Dateien bearbeitet Claude nicht mit diesem Werkzeug)")
    import zipfile
    if os.path.isfile(datei) and not zipfile.is_zipfile(datei):
        abbruch(f"{datei} ist verschluesselt (Vertraulichkeitsbezeichnung mit Verschluesselung oder Kennwort) und laesst "
                "sich nur in Office oeffnen. Dort arbeiten; Claude liefert Text zum Einfuegen")
    return e[1:]

def summe(p):
    with open(p, "rb") as h:
        return hashlib.sha256(h.read()).hexdigest()

# ---------- Stand, Sicherung, Sperre ----------
def ablage(*teil):
    import sicherung
    return os.path.join(sicherung.ordner(), "office", *teil)

def stand(datei, neu=None):
    """Pruefsumme beim letzten Lesen oder Schreiben durch dieses Werkzeug."""
    p = ablage("stand.json")
    d = json.load(open(p, encoding="utf8")) if os.path.isfile(p) else {}
    k = os.path.abspath(datei)
    if neu is not None:
        d[k] = neu
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf8") as h:
            json.dump(d, h, indent=1)
    return d.get(k)

def offen_von(datei):
    """Sperrdateien, die Office (~$...) oder LibreOffice (.~lock...#) neben einer geoeffneten Datei anlegt."""
    o, n = os.path.split(os.path.abspath(datei))
    treffer = []
    for f in os.listdir(o):
        if f.startswith("~$") and len(f) > 2 and n.endswith(f[2:]) and len(f[2:]) >= len(n) - 2:
            treffer.append(f)
        if f == f".~lock.{n}#":
            treffer.append(f)
    return treffer

def pruefen(datei, still=False):
    """Liste der Gruende, warum jetzt nicht geschrieben werden darf (leer = darf)."""
    gruende = []
    if not os.path.isfile(datei):
        return [f"{datei} gibt es nicht"]
    for f in offen_von(datei):
        gruende.append(f"die Datei ist gerade geoeffnet (Sperrdatei {f}). Erst in Office schliessen")
    alt = stand(datei)
    if alt is None:
        gruende.append(f"noch nicht gelesen. Erst: python3 tools/office.py text {datei}")
    elif alt != summe(datei):
        gruende.append("die Datei hat sich seit dem letzten Lesen geaendert (jemand hat gespeichert). Erst neu lesen")
    if os.path.isfile("SCHREIBSPERRE.md"):
        r = subprocess.run([PY, os.path.join(HIER, "sperre.py"), "pruefen"], capture_output=True, text=True)
        if r.returncode:
            gruende.append((r.stdout or r.stderr).strip())
    return gruende

def sichern(datei):
    o = ablage("sicherungen")
    os.makedirs(o, exist_ok=True)
    stamm, endung = os.path.splitext(os.path.basename(datei))
    ziel = os.path.join(o, f"{stamm}_{datetime.datetime.now():%Y-%m-%d_%H%M%S_%f}{endung}")
    shutil.copy2(datei, ziel)
    alle = sorted(f for f in os.listdir(o) if f.startswith(stamm + "_") and f.endswith(endung))
    for f in alle[:-SICHERUNGEN_JE_DATEI]:
        os.remove(os.path.join(o, f))
    return ziel

def sicherungen(datei):
    o = ablage("sicherungen")
    stamm, endung = os.path.splitext(os.path.basename(datei))
    return sorted(os.path.join(o, f) for f in os.listdir(o)
                  if re.fullmatch(re.escape(stamm) + r"_\d{4}-\d\d-\d\d_\d{6}_\d{6}" + re.escape(endung), f)) if os.path.isdir(o) else []

def schreiben(obj, datei, ziel):
    """Speichern. In die Originaldatei wird der Inhalt hineinkopiert (gleiche Datei fuer OneDrive und SharePoint,
    Versionsverlauf bleibt). ziel: andere Datei statt des Originals."""
    with tempfile.TemporaryDirectory() as t:
        tmp = os.path.join(t, "neu" + os.path.splitext(datei)[1])
        obj.save(tmp)
        if not ziel:
            print("Sicherung: " + sichern(datei))
        if ziel:
            os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
            shutil.copyfile(tmp, ziel)
        else:
            shutil.copyfile(tmp, datei)
            stand(datei, summe(datei))

def aenderung(datei, stelle, alt, neu, grund, status):
    if not os.path.isfile(AENDERUNGEN):
        return
    text = open(AENDERUNGEN, encoding="utf8").read()
    nummern = [int(n) for n in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M)]
    zelle = lambda s: (s or "").replace("|", "/").replace("\n", " ").strip()[:300]
    zeile = (f"| {max(nummern, default=0) + 1} | {datetime.date.today():%Y-%m-%d} | {zelle(os.path.basename(datei))}, "
             f"{zelle(stelle)} | {zelle(alt)} | {zelle(neu)} | {zelle(grund)} | {status} |\n")
    with open(AENDERUNGEN, "a", encoding="utf8") as h:
        h.write(("" if text.endswith("\n") else "\n") + zeile)

def vorbereiten(a):
    if a.ziel:
        return
    gruende = pruefen(a.datei)
    if gruende:
        abbruch("Nicht schreiben: " + "; ".join(gruende) + ". Ausweg: --ziel <andere Datei>", 2)

# ---------- Word ----------
def w(tag):
    return W + tag

def word_absaetze(doc):
    return list(doc.element.body.iter(w("p")))

def word_laeufe(p):
    """[(lauf, frei)] in Lesereihenfolge. frei=False: steckt schon in einer nachverfolgten Aenderung."""
    aus = []
    for k in p:
        if k.tag == w("r"):
            aus.append((k, True))
        elif k.tag == w("hyperlink"):
            aus += [(r, True) for r in k if r.tag == w("r")]
        elif k.tag in (w("ins"), w("moveTo")):
            aus += [(r, False) for r in k.iter(w("r"))]
    return aus

def lauf_text(r):
    t = []
    for e in r:
        if e.tag == w("t"):
            t.append(e.text or "")
        elif e.tag == w("tab"):
            t.append("\t")
        elif e.tag in (w("br"), w("cr")):
            t.append("\n")
    return "".join(t)

def absatz_text(p):
    return "".join(lauf_text(r) for r, _ in word_laeufe(p))

def markiert(p):
    """Absatz mit sichtbaren Vorschlaegen: [-geloescht-] und [+eingefuegt+]."""
    aus = []
    for k in p:
        if k.tag in (w("r"), w("hyperlink")):
            aus.append("".join(lauf_text(r) for r in ([k] if k.tag == w("r") else k.iter(w("r")))))
        elif k.tag in (w("ins"), w("moveTo")):
            aus.append("[+" + "".join(lauf_text(r) for r in k.iter(w("r"))) + "+]")
        elif k.tag in (w("del"), w("moveFrom")):
            aus.append("[-" + "".join(t.text or "" for t in k.iter(w("delText"))) + "-]")
    marke = p.find(w("pPr") + "/" + w("rPr"))
    if marke is not None and marke.find(w("del")) is not None:
        aus.append(" [Absatz zum Loeschen vorgeschlagen]")
    return "".join(aus)

def hat_revision(p):
    return any(True for _ in p.iter(w("ins"), w("del"), w("moveFrom"), w("moveTo")))

def stilname(doc, p):
    ps = p.find(w("pPr") + "/" + w("pStyle"))
    if ps is None:
        return ""
    sid = ps.get(w("val"))
    for s in doc.styles:
        if s.style_id == sid:
            return s.name
    return sid

def word_text(datei):
    import docx
    doc = docx.Document(datei)
    for i, p in enumerate(word_absaetze(doc), 1):
        t = absatz_text(p)
        rev = hat_revision(p)
        if not t.strip() and not rev:
            continue
        merk = [m for m in (stilname(doc, p), "Tabelle" if any(x.tag == w("tc") for x in p.iterancestors()) else "",
                            "enthaelt nachverfolgte Aenderungen" if hat_revision(p) else "") if m]
        print(f"[{i}]" + (f" ({', '.join(merk)})" if merk else "") + " " + t)
        if rev:
            print("     Vorschlaege: " + markiert(p))

def naechste_id(doc):
    ids = [int(v) for e in doc.element.iter() for k, v in e.attrib.items() if k == w("id") and v.lstrip("-").isdigit()]
    return max(ids, default=0) + 1

class Revision:
    def __init__(self, doc):
        self.n = naechste_id(doc)
        self.datum = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    def neu(self, tag):
        from lxml import etree
        e = etree.Element(w(tag))
        e.set(w("id"), str(self.n))
        e.set(w("author"), AUTOR)
        e.set(w("date"), self.datum)
        self.n += 1
        return e

def setze_t(r, text, tag="t"):
    for e in list(r):
        if e.tag in (w("t"), w("delText")):
            r.remove(e)
    from lxml import etree
    t = etree.SubElement(r, w(tag))
    t.text = text
    t.set(XML_SPACE, "preserve")

def nur_text(r):
    return all(e.tag in (w("rPr"), w("t")) for e in r) and sum(e.tag == w("t") for e in r) == 1

def teile_lauf(r, k):
    """Lauf r an Zeichen k teilen; gibt (links, rechts) zurueck."""
    if not nur_text(r):
        abbruch("Die Stelle beginnt oder endet mitten in einem Lauf mit Tab, Umbruch oder Bild. Den Text etwas "
                "anders waehlen (bis zur Grenze davor oder danach)")
    t = lauf_text(r)
    rechts = copy.deepcopy(r)
    setze_t(r, t[:k])
    setze_t(rechts, t[k:])
    r.addnext(rechts)
    return r, rechts

def schneide(p, von, bis):
    """Laeufe so teilen, dass [von, bis) genau aus ganzen Laeufen besteht; gibt diese Laeufe zurueck."""
    for grenze in (bis, von):
        pos = 0
        for r, frei in word_laeufe(p):
            n = len(lauf_text(r))
            if pos < grenze < pos + n:
                if not frei:
                    abbruch("Die Stelle beruehrt schon nachverfolgte Aenderungen. Diese erst in Word annehmen oder ablehnen")
                teile_lauf(r, grenze - pos)
                break
            pos += n
    aus, pos = [], 0
    for r, frei in word_laeufe(p):
        n = len(lauf_text(r))
        if von <= pos and pos + n <= bis and n:
            if not frei:
                abbruch("Die Stelle beruehrt schon nachverfolgte Aenderungen. Diese erst in Word annehmen oder ablehnen")
            aus.append(r)
        pos += n
    return aus

def als_geloescht(r, rev):
    for e in r:
        if e.tag == w("t"):
            e.tag = w("delText")
            e.set(XML_SPACE, "preserve")
        elif e.tag == w("instrText"):
            e.tag = w("delInstrText")
    d = rev.neu("del")
    r.addprevious(d)
    d.append(r)
    return d

def neuer_lauf(vorbild, text):
    from lxml import etree
    r = etree.Element(w("r"))
    rpr = vorbild.find(w("rPr")) if vorbild is not None else None
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    setze_t(r, text)
    return r

def kern(alt, neu):
    """Nur den Teil aendern, der sich unterscheidet (auf Wortgrenzen gerundet): (vorn, hinten) gleiche Zeichen."""
    def grenze(t, i):
        return i <= 0 or i >= len(t) or not (t[i - 1].isalnum() and t[i].isalnum())
    v = 0
    while v < min(len(alt), len(neu)) and alt[v] == neu[v]:
        v += 1
    while v and not (grenze(alt, v) and grenze(neu, v)):
        v -= 1
    h = 0
    while h < min(len(alt), len(neu)) - v and alt[-1 - h] == neu[-1 - h]:
        h += 1
    while h and not (grenze(alt, len(alt) - h) and grenze(neu, len(neu) - h)):
        h -= 1
    return v, h

def word_ersetzen(doc, alt, neu, stelle, alle):
    absaetze = word_absaetze(doc)
    funde = []
    for i, p in enumerate(absaetze, 1):
        if stelle and i != stelle:
            continue
        t = absatz_text(p)
        funde += [(i, p, m.start()) for m in re.finditer(re.escape(alt), t)]
    pruefe_funde(funde, alt, alle)
    rev = Revision(doc)
    v, h = kern(alt, neu)
    rein = neu[v:len(neu) - h]
    for i, p, start in sorted(funde, key=lambda f: (f[0], -f[2])):     # im Absatz von hinten, Positionen bleiben gueltig
        von, bis = start + v, start + len(alt) - h
        laeufe = schneide(p, von, bis)
        if len({etree_text(r.find(w("rPr"))) for r in laeufe}) > 1:
            print(f"HINWEIS: Absatz {i}: die ersetzte Stelle hatte gemischte Formatierung; der neue Text hat die des "
                  "ersten Teils. In Word ansehen.", file=sys.stderr)
        dels = [als_geloescht(r, rev) for r in laeufe]
        if not rein:
            continue
        ins = rev.neu("ins")
        if dels:
            ins.append(neuer_lauf(laeufe[0], rein))
            dels[-1].addnext(ins)
        else:                                       # reines Einfuegen an Position von
            davor = None
            pos = 0
            for r, _ in word_laeufe(p):
                n = len(lauf_text(r))
                if pos + n == von and n:
                    davor = r
                pos += n
            ins.append(neuer_lauf(davor, rein))
            if davor is not None:
                davor.addnext(ins)
            else:
                ppr = p.find(w("pPr"))
                ppr.addnext(ins) if ppr is not None else p.insert(0, ins)
    return [f"Absatz {i}" for i, _, _ in funde]

def etree_text(e):
    from lxml import etree
    return b"" if e is None else etree.tostring(e)

def word_einfuegen(doc, nach, texte, stil):
    absaetze = word_absaetze(doc)
    if not 1 <= nach <= len(absaetze):
        abbruch(f"--nach {nach}: es gibt die Absaetze 1 bis {len(absaetze)}")
    vorbild = absaetze[nach - 1]
    rev = Revision(doc)
    stil_id = None
    if stil:
        try:
            stil_id = doc.styles[stil].style_id
        except KeyError:
            abbruch(f"Formatvorlage „{stil}“ gibt es im Dokument nicht")
    from lxml import etree
    letzter = vorbild
    for text in texte:
        p = etree.Element(w("p"))
        ppr = vorbild.find(w("pPr"))
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(w("pPr"))
        for alt in ppr.findall(w("rPr")) + ppr.findall(w("sectPr")):
            ppr.remove(alt)
        if stil_id:
            ps = ppr.find(w("pStyle"))
            if ps is None:
                ps = etree.Element(w("pStyle"))
                ppr.insert(0, ps)
            ps.set(w("val"), stil_id)
        rpr = etree.SubElement(ppr, w("rPr"))
        rpr.append(rev.neu("ins"))                    # die Absatzmarke selbst ist neu
        p.append(ppr)
        ins = rev.neu("ins")
        ersters = next((r for r, _ in word_laeufe(vorbild)), None)
        ins.append(neuer_lauf(ersters, text))
        p.append(ins)
        letzter.addnext(p)
        letzter = p
    return f"nach Absatz {nach}"

def word_loeschen(doc, stelle):
    absaetze = word_absaetze(doc)
    if not 1 <= stelle <= len(absaetze):
        abbruch(f"--stelle {stelle}: es gibt die Absaetze 1 bis {len(absaetze)}")
    p = absaetze[stelle - 1]
    alt = absatz_text(p)
    if any(not frei for _, frei in word_laeufe(p)):
        abbruch("Der Absatz enthaelt schon nachverfolgte Aenderungen. Diese erst in Word annehmen oder ablehnen")
    rev = Revision(doc)
    for r, _ in word_laeufe(p):
        als_geloescht(r, rev)
    from lxml import etree
    ppr = p.find(w("pPr"))
    if ppr is None:
        ppr = etree.Element(w("pPr"))
        p.insert(0, ppr)
    rpr = ppr.find(w("rPr"))
    if rpr is None:
        rpr = etree.SubElement(ppr, w("rPr"))
    rpr.append(rev.neu("del"))
    return alt

# ---------- PowerPoint ----------
def formen(shapes):
    for s in shapes:
        if s.shape_type == 6:                  # Gruppe
            yield from formen(s.shapes)
        else:
            yield s

def pptx_absaetze(prs, nur=None):
    """[(folie_nr, wo, absatz)] fuer alle Texte inkl. Tabellen und Notizen."""
    aus = []
    for i, folie in enumerate(prs.slides, 1):
        if nur and i != nur:
            continue
        for s in formen(folie.shapes):
            if s.has_text_frame:
                aus += [(i, s.name, p) for p in s.text_frame.paragraphs]
            if getattr(s, "has_table", False) and s.has_table:
                for z in s.table.rows:
                    for c in z.cells:
                        aus += [(i, s.name + " (Tabelle)", p) for p in c.text_frame.paragraphs]
        if folie.has_notes_slide:
            aus += [(i, "Notiz", p) for p in folie.notes_slide.notes_text_frame.paragraphs]
    return aus

def pptx_text(datei):
    from pptx import Presentation
    prs = Presentation(datei)
    for i, folie in enumerate(prs.slides, 1):
        versteckt = folie._element.get("show") == "0"
        print(f"\n## Folie {i} (Layout: {folie.slide_layout.name}){' VERSTECKT' if versteckt else ''}")
        for s in formen(folie.shapes):
            if s.is_placeholder and s.placeholder_format.type in (15, 16, 13):   # Fusszeile, Datum, Foliennummer
                continue
            if s.has_text_frame and s.text_frame.text.strip():
                print(f"[{s.name}] " + " / ".join(p.text for p in s.text_frame.paragraphs if p.text.strip()))
            elif getattr(s, "has_table", False) and s.has_table:
                for z in s.table.rows:
                    print(f"[{s.name}] | " + " | ".join(c.text for c in z.cells) + " |")
            elif s.shape_type == 13:
                print(f"[{s.name}] (Bild)")
        if folie.has_notes_slide and folie.notes_slide.notes_text_frame.text.strip():
            print("Notiz: " + folie.notes_slide.notes_text_frame.text.strip())

def pptx_laeufe(p):
    return [r for r in p._p if r.tag == A + "r"]

def pptx_teile(r, k):
    t = r.find(A + "t")
    rechts = copy.deepcopy(r)
    text = t.text or ""
    t.text = text[:k]
    rechts.find(A + "t").text = text[k:]
    r.addnext(rechts)

def pptx_ersetzen(prs, alt, neu, stelle, alle):
    funde = []
    for i, wo, p in pptx_absaetze(prs, stelle):
        text = "".join(r.find(A + "t").text or "" for r in pptx_laeufe(p))
        funde += [(i, wo, p, m.start()) for m in re.finditer(re.escape(alt), text)]
    pruefe_funde([(f[0], f[2], f[3]) for f in funde], alt, alle, "Folie")
    v, h = kern(alt, neu)
    neu = neu[v:len(neu) - h]
    for i, wo, p, start in sorted(funde, key=lambda f: (f[0], id(f[2]), -f[3])):
        von, bis = start + v, start + len(alt) - h
        if von == bis:                              # reines Einfuegen
            pos = 0
            for r in pptx_laeufe(p):
                t = r.find(A + "t")
                n = len(t.text or "")
                if pos <= von <= pos + n:
                    t.text = (t.text or "")[:von - pos] + neu + (t.text or "")[von - pos:]
                    break
                pos += n
            continue
        for grenze in (bis, von):
            pos = 0
            for r in pptx_laeufe(p):
                n = len(r.find(A + "t").text or "")
                if pos < grenze < pos + n:
                    pptx_teile(r, grenze - pos)
                    break
                pos += n
        pos, betroffen = 0, []
        for r in pptx_laeufe(p):
            n = len(r.find(A + "t").text or "")
            if von <= pos and pos + n <= bis and n:
                betroffen.append(r)
            pos += n
        betroffen[0].find(A + "t").text = neu
        for r in betroffen[1:] if neu else betroffen:
            r.getparent().remove(r)
    return [f"Folie {f[0]}, {f[1]}" for f in funde]

def pptx_loeschen(prs, stelle):
    import muster
    if not 1 <= stelle <= len(prs.slides):
        abbruch(f"--stelle {stelle}: es gibt die Folien 1 bis {len(prs.slides)}")
    folie = prs.slides[stelle - 1]
    titel = folie.shapes.title.text if folie.shapes.title is not None else ""
    muster.entferne(prs, [folie])
    muster.abschnitte_ordnen(prs)
    return titel

def pptx_folie(prs, nach, md, datei):
    """Neue Folie(n) nach Folie nach. Mit <!-- muster: N --> als Kopie der Beispielfolie N der Vorlage."""
    import folien, muster
    neu = folien.lies_folien(md)
    if not neu:
        abbruch("--md enthaelt keine Folie (## Titel, darunter Punkte; Format wie in formate/praesentation.md)")
    wahl, _ = folien.waehle_layouts(prs)
    folien.FLAECHE = folien.inhaltsflaeche(prs, wahl["inhalt"])
    nach_name = {l.name.strip().lower(): l for m in prs.slide_masters for l in m.slide_layouts}
    liste = prs.slides._sldIdLst
    if not 0 <= nach <= len(liste):
        abbruch(f"--nach {nach}: es gibt die Folien 1 bis {len(liste)} (0 = ganz vorn)")
    beispiele = []
    with tempfile.TemporaryDirectory() as t:
        if any(f.get("muster") for f in neu):
            import build
            from pptx import Presentation
            vorlage = build.vorlage_fuer("pptx")
            if not vorlage:
                abbruch("<!-- muster --> braucht die Mastervorlage in formate/vorlagen/ (Katalog: formate/vorlagen/katalog.md)")
            beispiele = list(Presentation(folien.als_pptx(vorlage, t)).slides)
        basis = os.path.dirname(os.path.abspath(datei))
        for k, f in enumerate(neu):
            if f.get("muster"):
                muster.fuege_muster(prs, f, beispiele, basis, folien.WARNUNGEN.append)
            else:
                folien.fuege_folie(prs, f, wahl, nach_name, basis)
            sid = liste[-1]
            liste.remove(sid)
            liste.insert(nach + k, sid)
    muster.abschnitte_ordnen(prs)
    for x in folien.WARNUNGEN:
        print("WARNUNG: " + x, file=sys.stderr)
    return [f["titel"] for f in neu]

# ---------- gemeinsam ----------
def pruefe_funde(funde, alt, alle, einheit="Absatz"):
    if not funde:
        abbruch(f"„{alt}“ nicht gefunden (Text exakt wie in „office.py text“, ohne Zeilenumbruch ueber Absaetze)")
    if len(funde) > 1 and not alle:
        abbruch(f"„{alt}“ kommt {len(funde)}-mal vor ({einheit} " + ", ".join(sorted({str(f[0]) for f in funde}, key=int)) +
                "). Mit --stelle N eingrenzen oder --alle")

def laden(datei):
    if art(datei) == "docx":
        import docx
        return docx.Document(datei)
    from pptx import Presentation
    return Presentation(datei)

# ---------- uebernehmen ----------
def uebernehmen(name, aus):
    import ast, build
    eintrag = next((e for e in build.ERGEBNISSE if e["name"] == name), None)
    if not eintrag:
        abbruch(f"Ergebnis „{name}“ steht nicht in ERGEBNISSE in tools/build.py")
    quelle = eintrag["quelle"]
    if not quelle.endswith(".md"):
        abbruch(f"„{name}“ ist schon eine Office-Arbeitsfassung: {quelle}")
    endung = ENDUNG.get(eintrag.get("format"))
    if not endung:
        abbruch(f"Format „{eintrag.get('format')}“: uebernehmen geht fuer praesentation (.pptx) und dokument (.docx)")
    ziel = os.path.join(ORDNER, name + endung).replace(os.sep, "/")
    if os.path.exists(ziel):
        abbruch(f"{ziel} gibt es schon")
    os.makedirs(ORDNER, exist_ok=True)
    if aus:
        if not aus.lower().endswith(endung):
            abbruch(f"--aus muss eine {endung}-Datei sein")
        shutil.copyfile(aus, ziel)
        hinweis = f"aus {aus}"
        if "-probe" in os.path.basename(aus):
            entstempeln(ziel)
    else:
        with tempfile.TemporaryDirectory() as t:
            if endung == ".pptx":
                build.folien(quelle, ziel, False)
            else:
                build.pandoc(build.mit_stempel(quelle, False, t), ziel, quelle, "--standalone")
        hinweis = f"frisch gebaut aus {quelle}"
    # build.py: Quelle umstellen, Ausgabe nur noch PDF
    with open(os.path.join(HIER, "build.py"), encoding="utf8") as h:
        code = h.read()
    muster = re.compile(r'^(\s*\{[^\n]*"name":\s*"' + re.escape(name) + r'"[^\n]*)$', re.M)
    m = muster.search(code)
    if not m:
        abbruch(f"Eintrag „{name}“ in build.py nicht gefunden. Quelle dort von Hand auf {ziel} setzen")
    zeile = re.sub(r'"quelle":\s*"[^"]*"', f'"quelle": "{ziel}"', m[1])
    zeile = re.sub(r'"ausgaben":\s*\[[^\]]*\]', '"ausgaben": ["pdf"]', zeile)
    code = code[:m.start(1)] + zeile + code[m.end(1):]
    ast.parse(code)
    with open(os.path.join(HIER, "build.py"), "w", encoding="utf8") as h:
        h.write(code)
    # Markdown einfrieren
    heute = f"{datetime.date.today():%d.%m.%Y}"
    text = open(quelle, encoding="utf8").read()
    vermerk = (f"> **Eingefroren am {heute}.** Arbeitsfassung ist jetzt `{ziel}`. Diese Seite nicht mehr ändern; "
               f"Inhalt lesen mit `python3 tools/office.py text {ziel}`.\n\n")
    kopf = re.match(r"\A---\n.*?\n---\n", text, re.S)
    text = (kopf[0] + "\n" + vermerk + text[kopf.end():].lstrip("\n")) if kopf else vermerk + text
    with open(quelle, "w", encoding="utf8") as h:
        h.write(text)
    stand(ziel, summe(ziel))
    uebersicht = "wiki/overview.md"
    if os.path.isfile(uebersicht):
        t = open(uebersicht, encoding="utf8").read()
        zeile = re.compile(r"(\*\*Arbeitsfassung \(" + re.escape(name) + r"\):\*\* )`[^`]+`")
        if zeile.search(t):
            t = zeile.sub(lambda m: m[1] + f"`{ziel}`", t)
        else:
            t = t.rstrip("\n") + f"\n- **Arbeitsfassung ({name}):** `{ziel}`\n"
        with open(uebersicht, "w", encoding="utf8") as h:
            h.write(t)
    if os.path.isfile("wiki/log.md"):
        with open("wiki/log.md", "a", encoding="utf8") as h:
            h.write(f"\n## [{datetime.date.today():%Y-%m-%d}] uebergabe | {name} wird Office-Arbeitsfassung\n"
                    f"{ziel} ({hinweis}), Pruefsumme {summe(ziel)[:12]}. {quelle} eingefroren.\n")
    print(f"Arbeitsfassung: {ziel} ({hinweis})\nbuild.py: Quelle umgestellt, Ausgabe nur noch PDF\n{quelle}: eingefroren")
    print("wiki/overview.md: Arbeitsfassung eingetragen")
    print("Naechste Schritte: in wiki/team.md festhalten, wer in der Datei arbeitet; die Datei in Office ansehen.")

def entstempeln(datei):
    """Stempel aus einer Probe entfernen (PowerPoint: Form „Stempel“, Word: erster Absatz mit dem Stempeltext)."""
    import build
    if datei.endswith(".pptx"):
        from pptx import Presentation
        prs = Presentation(datei)
        for folie in prs.slides:
            for s in list(folie.shapes):
                if s.name == "Stempel":
                    s._element.getparent().remove(s._element)
        prs.save(datei)
    else:
        import docx
        doc = docx.Document(datei)
        for p in doc.paragraphs[:3]:
            if p.text.strip() == build.STEMPEL:
                p._p.getparent().remove(p._p)
        doc.save(datei)

# ---------- Start ----------
def main():
    ap = argparse.ArgumentParser(description="Office-Arbeitsfassungen lesen und nachvollziehbar aendern")
    ap.add_argument("aktion", choices=["uebernehmen", "text", "pruefen", "ersetzen", "einfuegen", "loeschen", "notiz",
                                       "folie", "zurueck"])
    ap.add_argument("datei", help="Office-Datei (bei uebernehmen: Name des Ergebnisses)")
    ap.add_argument("--aus"); ap.add_argument("--alt"); ap.add_argument("--neu", default=None)
    ap.add_argument("--stelle", type=int); ap.add_argument("--nach", type=int)
    ap.add_argument("--text", action="append", help="bei einfuegen mehrfach moeglich: ein Absatz je --text")
    ap.add_argument("--stil"); ap.add_argument("--md"); ap.add_argument("--alle", action="store_true")
    ap.add_argument("--grund", default=""); ap.add_argument("--ziel"); ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    if a.aktion == "uebernehmen":
        return uebernehmen(a.datei, a.aus)
    typ = art(a.datei)
    if not os.path.isfile(a.datei):
        abbruch(f"{a.datei} gibt es nicht")
    if a.aktion == "text":
        (word_text if typ == "docx" else pptx_text)(a.datei)
        stand(a.datei, summe(a.datei))
        if offen_von(a.datei):
            print(f"\nHINWEIS: Die Datei ist gerade geoeffnet ({', '.join(offen_von(a.datei))}).", file=sys.stderr)
        return
    if a.aktion == "pruefen":
        g = pruefen(a.datei)
        print("Darf geschrieben werden." if not g else "NICHT SCHREIBEN: " + "; ".join(g))
        print("Nicht erkennbar: ob jemand die Datei gerade im Browser oder auf einem anderen Rechner bearbeitet.")
        sys.exit(2 if g else 0)
    if a.aktion == "zurueck":
        s = sicherungen(a.datei)
        if a.liste or not s:
            print("\n".join(s) or "keine Sicherung")
            return
        vorbereiten(argparse.Namespace(datei=a.datei, ziel=None))
        print("Sicherung des jetzigen Stands: " + sichern(a.datei))
        shutil.copyfile(s[-1], a.datei)
        stand(a.datei, summe(a.datei))
        print(f"Zurueckgeholt: {s[-1]}")
        aenderung(a.datei, "ganze Datei", "", "Sicherung zurueckgeholt", a.grund, "erledigt")
        return
    vorbereiten(a)
    obj = laden(a.datei)
    if a.aktion == "ersetzen":
        if not a.alt or a.neu is None:
            abbruch("ersetzen braucht --alt und --neu (--neu \"\" loescht)")
        stellen = (word_ersetzen if typ == "docx" else pptx_ersetzen)(obj, a.alt, a.neu, a.stelle, a.alle)
        protokoll = [(", ".join(stellen), a.alt, a.neu)]
    elif a.aktion == "einfuegen":
        if typ != "docx" or not a.nach or not a.text:
            abbruch("einfuegen: nur Word, mit --nach N und --text (PowerPoint: folie oder ersetzen)")
        protokoll = [(word_einfuegen(obj, a.nach, a.text, a.stil), "", " / ".join(a.text))]
    elif a.aktion == "loeschen":
        if not a.stelle:
            abbruch("loeschen braucht --stelle N")
        if typ == "docx":
            protokoll = [(f"Absatz {a.stelle}", word_loeschen(obj, a.stelle), "")]
        else:
            protokoll = [(f"Folie {a.stelle}", "Folie „" + pptx_loeschen(obj, a.stelle) + "“", "")]
    elif a.aktion == "notiz":
        if typ != "pptx" or not a.stelle or a.text is None:
            abbruch("notiz: nur PowerPoint, mit --stelle N und --text")
        folie = obj.slides[a.stelle - 1]
        alt = folie.notes_slide.notes_text_frame.text if folie.has_notes_slide else ""
        folie.notes_slide.notes_text_frame.text = "\n".join(a.text)
        protokoll = [(f"Folie {a.stelle}, Notiz", alt, "\n".join(a.text))]
    elif a.aktion == "folie":
        if typ != "pptx" or a.nach is None or not a.md:
            abbruch("folie: nur PowerPoint, mit --nach N und --md")
        titel = pptx_folie(obj, a.nach, a.md.replace("\\n", "\n"), a.datei)
        protokoll = [(f"nach Folie {a.nach}", "", "neue Folie „" + "“, „".join(titel) + "“")]
    schreiben(obj, a.datei, a.ziel)
    status = "vorgeschlagen (Word: nachverfolgt)" if typ == "docx" else "eingetragen (PowerPoint, Sicherung vorhanden)"
    if a.ziel:
        status = f"vorgeschlagen in {a.ziel}"
    for stelle, alt, neu in protokoll:
        aenderung(a.datei, stelle, alt, neu, a.grund, status)
    print(f"Geschrieben: {a.ziel or a.datei} ({len(protokoll)} Aenderung, {protokoll[0][0]})")

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:          # Ausgabe in head o. ae. umgeleitet
        sys.stderr.close()
