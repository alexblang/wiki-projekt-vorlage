#!/usr/bin/env python3
"""Beispielfolien einer Mastervorlage als Referenz: Katalog, Vorschaubilder und Folien als Kopie eines Musters.
Wird von tools/folien.py (Bau, --katalog) und tools/office.py (folie) benutzt; nicht direkt aufrufen.

Eine Folie nach Muster im Markdown (formate/praesentation.md):
  ## Titel der Folie
  <!-- muster: 7 -->            Beispielfolie 7 der Vorlage kopieren (Nummer wie im Katalog)
  <!-- feld: 3 -->              was folgt, kommt in Feld 3 (Text, Liste, Tabelle oder Bild)
  - Punkt
  <!-- leer: 5, 6 -->           Felder 5 und 6 leeren (Form bleibt stehen)
  <!-- weg: 8, 9 -->            Felder 8 und 9 ganz entfernen (z. B. ein ueberzaehliger Agendapunkt samt Nummer)
Der Titel geht in den Titelplatz, ohne Titelplatz in das Feld, das im Katalog „nimmt den Titel“ hat.
Inhalt vor dem ersten <!-- feld --> geht in das erste freie Feld seiner Art (Text, Tabelle, Bild). Felder ohne neuen Inhalt behalten den
Mustertext; der Bau warnt dann."""
import copy, io, os, re, sys

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
RT_LAYOUT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout"
RT_NOTES = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"
RT_BILD = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
FUSS = (13, 15, 16)                      # Platzhalter Foliennummer, Fusszeile, Datum: kommen aus dem Layout

# ---------- Felder einer Folie ----------
def _absolut(s, eltern):
    """Position einer Form auf der Folie, auch in Gruppen (Gruppen haben eigene Koordinaten)."""
    x, y = s.left or 0, s.top or 0
    for g in reversed(eltern):
        xfrm = g._element.grpSpPr.find(f"{{{A_NS}}}xfrm")
        if xfrm is None:
            continue
        off, ext = xfrm.find(f"{{{A_NS}}}off"), xfrm.find(f"{{{A_NS}}}ext")
        choff, chext = xfrm.find(f"{{{A_NS}}}chOff"), xfrm.find(f"{{{A_NS}}}chExt")
        if None in (off, ext, choff, chext) or not int(chext.get("cx")) or not int(chext.get("cy")):
            continue
        x = int(off.get("x")) + (x - int(choff.get("x"))) * int(ext.get("cx")) / int(chext.get("cx"))
        y = int(off.get("y")) + (y - int(choff.get("y"))) * int(ext.get("cy")) / int(chext.get("cy"))
    return x, y

def _alle(shapes, eltern=()):
    for s in shapes:
        if s.shape_type == 6:                                # Gruppe
            yield from _alle(s.shapes, eltern + (s,))
        else:
            yield s, eltern

def art(s):
    if s.is_placeholder and s.placeholder_format.type in FUSS:
        return None
    if getattr(s, "has_chart", False) and s.has_chart:
        return "diagramm"
    if getattr(s, "has_table", False) and s.has_table:
        return "tabelle"
    if s.shape_type == 13 or (s.is_placeholder and s.placeholder_format.type == 18):
        return "bild"
    if s._element.tag == f"{{{P_NS}}}graphicFrame":
        return "objekt"                                      # SmartArt, eingebettete Objekte
    if s.has_text_frame:
        return "text"
    return None

def felder(folie):
    """Felder in Lesereihenfolge (oben nach unten, links nach rechts): [(form, art)]."""
    hoehe = folie.part.package.presentation_part.presentation.slide_height or 6858000
    zeile = hoehe / 24
    liste = []
    for s, eltern in _alle(folie.shapes):
        a = art(s)
        if a:
            x, y = _absolut(s, eltern)
            liste.append((round(y / zeile), x, s, a))
    liste.sort(key=lambda e: (e[0], e[1]))
    return [(s, a) for _, _, s, a in liste]

def titelfeld(folie, fl):
    """Nummer (ab 1) des Feldes, das den Titel bekommt."""
    for i, (s, a) in enumerate(fl, 1):
        if s.is_placeholder and s.placeholder_format.type in (1, 3, 5):      # Titel, Titel zentriert, senkrecht
            return i
    return next((i for i, (s, a) in enumerate(fl, 1) if a == "text"), None)

def beschreibe(s, a):
    t = ""
    if a == "text":
        absaetze = [p for p in s.text_frame.paragraphs if p.text.strip()]
        t = " / ".join(p.text.strip() for p in absaetze)
        t = (t[:90] + " …") if len(t) > 90 else t
        ebenen = sorted({p.level for p in absaetze})
        extra = f"{len(absaetze)} " + ("Absatz" if len(absaetze) == 1 else "Absätze") + (f", Ebenen {ebenen[0]} bis {ebenen[-1]}" if len(ebenen) > 1 else "")
        return f"„{t}“ ({extra})" if t else "(leer)"
    if a == "tabelle":
        return f"Tabelle {len(s.table.rows)} x {len(s.table.columns)}, Kopf: " + " | ".join(c.text for c in s.table.rows[0].cells)
    if a == "bild":
        return "Bild" + (" (leerer Bildplatz)" if s.is_placeholder and s.shape_type != 13 else "")
    if a == "diagramm":
        return f"Diagramm ({s.chart.chart_type}); Daten nur in PowerPoint pflegen"
    return "Objekt (z. B. SmartArt); Inhalt nur in PowerPoint pflegen"

# ---------- Katalog ----------
def katalog(prs, quelle, ziel_md, bilder=None):
    from folien import platzhalter_typen
    zeilen = [f"# Katalog der Vorlage `{os.path.basename(quelle)}`", "",
              "> Vom Werkzeug erzeugt (`python3 tools/folien.py --katalog --vorlage <datei>`), nicht von Hand ändern.",
              "> Die Beispielfolien sind die Referenz: Jede Folie, für die ein Muster passt, entsteht als Kopie davon",
              "> (`<!-- muster: N -->`, Felder wie unten, Schreibweise in `formate/praesentation.md`).", ""]
    layouts = [l for m in prs.slide_masters for l in m.slide_layouts]
    ohne = [l.name for l in layouts if not platzhalter_typen(l)["koerper"] and not platzhalter_typen(l)["titel"]]
    folien = list(prs.slides)
    frei = sum(1 for f in folien if any(a == "text" and not s.is_placeholder for s, a in felder(f)))
    versteckt = sum(1 for f in folien if f._element.get("show") == "0")
    zeilen += ["## Befund", "",
               f"- Folienformat {prs.slide_width / 360000:.2f} x {prs.slide_height / 360000:.2f} cm.",
               f"- Layouts: {len(layouts)}; ohne Titel- und Textplatz: {len(ohne)}" + (f" ({', '.join(ohne)})" if ohne else "") + ".",
               f"- Beispielfolien: {len(folien)}" + (f", davon {versteckt} ausgeblendet" if versteckt else "") +
               f"; {frei} mit frei gezeichneten Textfeldern (die gehen nur über Muster, nicht über Layouts).",
               "- Empfehlung: " + ("Folien als Kopie der passenden Beispielfolie bauen; Layouts nur, wo kein Muster passt."
                                    if folien else "Keine Beispielfolien: Folien entstehen aus den Layouts."), ""]
    if bilder:
        zeilen += [f"Vorschaubilder: `{bilder}` (Übersichten `uebersicht-*.png`, einzeln `muster-NN.png`). "
                   "Vor der Wahl eines Musters ansehen.", ""]
    for i, f in enumerate(folien, 1):
        fl = felder(f)
        tf = titelfeld(f, fl)
        name = (fl[tf - 1][0].text_frame.text.strip().split("\n")[0][:60] if tf else "") or "(ohne Titel)"
        merk = [f"Layout „{f.slide_layout.name}“"] + (["ausgeblendet"] if f._element.get("show") == "0" else [])
        zeilen += [f"## Muster {i}: {name}", "", ", ".join(merk), ""]
        for k, (s, a) in enumerate(fl, 1):
            zeilen.append(f"{k}. `{s.name}` {beschreibe(s, a)}" + (" **nimmt den Titel**" if k == tf else ""))
        if f.has_notes_slide and f.notes_slide.notes_text_frame.text.strip():
            zeilen += ["", "Hinweis in den Notizen: " + " ".join(f.notes_slide.notes_text_frame.text.split())]
        zeilen.append("")
    os.makedirs(os.path.dirname(os.path.abspath(ziel_md)), exist_ok=True)
    with open(ziel_md, "w", encoding="utf8") as h:
        h.write("\n".join(zeilen))
    return len(folien)

def vorschau(pptx_pfad, ordner, n):
    """Jede Beispielfolie als Bild (auch ausgeblendete), dazu Uebersichten zu je 12. False ohne Konverter."""
    import shutil, subprocess, tempfile, zipfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build
    from PIL import Image, ImageDraw
    os.makedirs(ordner, exist_ok=True)
    for f in os.listdir(ordner):
        if f.endswith(".png"):
            os.remove(os.path.join(ordner, f))
    with tempfile.TemporaryDirectory() as t:
        offen = os.path.join(t, "alle.pptx")              # ausgeblendete Folien einblenden, sonst fehlen sie im PDF
        with zipfile.ZipFile(pptx_pfad) as zi, zipfile.ZipFile(offen, "w", zipfile.ZIP_DEFLATED) as zo:
            for e in zi.infolist():
                d = zi.read(e.filename)
                if re.match(r"ppt/slides/slide\d+\.xml$", e.filename):
                    d = re.sub(rb'(<p:sld\b[^>]*?)\sshow="(0|false)"', rb"\1", d)
                zo.writestr(e, d)
        pdf = os.path.join(t, "alle.pdf")
        if not build.pptx_zu_pdf(offen, pdf) or not shutil.which("pdftoppm"):
            return False
        subprocess.run(["pdftoppm", "-r", "40", "-png", pdf, os.path.join(t, "s")], check=True)
        seiten = sorted(f for f in os.listdir(t) if f.startswith("s") and f.endswith(".png"))
        bilder = []
        for i, f in enumerate(seiten[:n], 1):
            ziel = os.path.join(ordner, f"muster-{i:02d}.png")
            shutil.copyfile(os.path.join(t, f), ziel)
            bilder.append(ziel)
    for b in range(0, len(bilder), 12):
        teil = [Image.open(p) for p in bilder[b:b + 12]]
        w, h = teil[0].size
        blatt = Image.new("RGB", (4 * (w + 10) + 10, ((len(teil) + 3) // 4) * (h + 34) + 10), "white")
        d = ImageDraw.Draw(blatt)
        for k, im in enumerate(teil):
            x, y = 10 + (k % 4) * (w + 10), 10 + (k // 4) * (h + 34)
            d.text((x, y), f"Muster {b + k + 1}", fill="black")
            blatt.paste(im, (x, y + 16))
            d.rectangle([x - 1, y + 15, x + w, y + 16 + h], outline="gray")
        blatt.save(os.path.join(ordner, f"uebersicht-{b // 12 + 1}.png"))
    return True

# ---------- Folie kopieren ----------
def _freier_name(paket, vorlage, reserviert):
    from pptx.opc.packuri import PackURI
    vorhanden = {str(p.partname) for p in paket.iter_parts()} | reserviert
    i = 1
    while vorlage % i in vorhanden:
        i += 1
    reserviert.add(vorlage % i)
    return PackURI(vorlage % i)

def kopiere_teil(teil, paket, reserviert):
    """Teil (Diagramm, SmartArt, eingebettete Datei ...) samt Unterteilen ins Paket kopieren, rIds bleiben gleich."""
    from pptx.opc.package import _Relationship
    name = str(teil.partname)
    vorlage = re.sub(r"\d*(\.\w+)$", r"%d\1", name) if re.search(r"\.\w+$", name) else name + "%d"
    neu = type(teil).load(_freier_name(paket, vorlage, reserviert), teil.content_type, paket, teil.blob)
    for rid, rel in teil.rels.items():
        ziel = rel.target_ref if rel.is_external else kopiere_teil(rel.target_part, paket, reserviert)
        neu.rels._rels[rid] = _Relationship(neu.rels._base_uri, rid, rel.reltype, rel._target_mode, ziel)
    return neu

def klone(prs, quelle):
    """Neue Folie am Ende von prs als Kopie von quelle (auch aus einer anderen Praesentation, z. B. der Vorlage)."""
    gleich = quelle.part.package is prs.part.package
    layout = quelle.slide_layout
    if not gleich:
        nach_name = {l.name: l for m in prs.slide_masters for l in m.slide_layouts}
        layout = nach_name.get(layout.name) or prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
    neu = prs.slides.add_slide(layout)
    for s in list(neu.shapes):
        s._element.getparent().remove(s._element)
    reserviert, zuordnung = set(), {}
    for rid, rel in quelle.part.rels.items():
        if rel.reltype in (RT_LAYOUT, RT_NOTES):
            continue
        if rel.is_external:
            zuordnung[rid] = neu.part.rels.get_or_add_ext_rel(rel.reltype, rel.target_ref)
        elif rel.reltype == RT_BILD:
            zuordnung[rid] = neu.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))[1]
        else:
            zuordnung[rid] = neu.part.relate_to(kopiere_teil(rel.target_part, neu.part.package, reserviert), rel.reltype)
    baum = neu.shapes._spTree
    for e in quelle.shapes._spTree:
        if e.tag.split("}")[1] not in ("nvGrpSpPr", "grpSpPr"):
            baum.append(copy.deepcopy(e))
    csld = quelle._element.find(f"{{{P_NS}}}cSld")
    if csld is not None and csld.find(f"{{{P_NS}}}bg") is not None:
        neu._element.find(f"{{{P_NS}}}cSld").insert(0, copy.deepcopy(csld.find(f"{{{P_NS}}}bg")))
    for e in neu._element.iter():
        for k, v in list(e.attrib.items()):
            if k.startswith(f"{{{R_NS}}}") and v in zuordnung:
                e.set(k, zuordnung[v])
    return neu

def entferne(prs, folien):
    """Folien aus prs nehmen, samt Verweisen in Abschnitten und zielgerichteten Vorfuehrungen
    (sonst meldet PowerPoint beim Oeffnen einen Fehler und repariert)."""
    liste = prs.slides._sldIdLst
    weg = {f.slide_id for f in folien}
    for sid in list(liste):
        if int(sid.get("id")) in weg:
            prs.part.drop_rel(sid.rId)
            liste.remove(sid)
    wurzel = prs.part._element
    for e in list(wurzel.iter(f"{{{P14}}}sldId")):
        if int(e.get("id")) in weg:
            e.getparent().remove(e)
    for e in list(wurzel.iter(f"{{{P_NS}}}sld")):
        rid = e.get(f"{{{R_NS}}}id")
        if rid and rid not in prs.part.rels.keys():
            e.getparent().remove(e)

def abschnitte_ordnen(prs):
    """Abschnitte (p14:sectionLst) konsistent halten: Folien ohne Abschnitt in den Abschnitt davor (sonst den
    ersten), leere Abschnitte entfernen, ohne Abschnitte die ganze Liste entfernen."""
    wurzel = prs.part._element
    sl = next(wurzel.iter(f"{{{P14}}}sectionLst"), None)
    if sl is None:
        return
    reihe = [int(s.get("id")) for s in prs.slides._sldIdLst]
    abschnitte = list(sl.findall(f"{{{P14}}}section"))
    zu = {}
    for a in abschnitte:
        for e in a.iter(f"{{{P14}}}sldId"):
            zu[int(e.get("id"))] = a
    if not abschnitte:
        sl.getparent().getparent().remove(sl.getparent())
        return
    from lxml import etree
    letzter = abschnitte[0]
    for i in reihe:
        if i in zu:
            letzter = zu[i]
            continue
        lst = letzter.find(f"{{{P14}}}sldIdLst")
        if lst is None:
            lst = etree.SubElement(letzter, f"{{{P14}}}sldIdLst")
        # hinter die letzte schon eingetragene Folie davor setzen, damit die Reihenfolge stimmt
        vorher = [e for e in lst.findall(f"{{{P14}}}sldId") if reihe.index(int(e.get("id"))) < reihe.index(i)
                  if int(e.get("id")) in reihe]
        neu = etree.Element(f"{{{P14}}}sldId", id=str(i))
        (vorher[-1].addnext(neu) if vorher else lst.insert(0, neu))
        zu[i] = letzter
    for a in abschnitte:
        if not a.findall(f".//{{{P14}}}sldId"):
            sl.remove(a)
    if not sl.findall(f"{{{P14}}}section"):
        ext = sl.getparent()
        ext.getparent().remove(ext)

# ---------- Muster fuellen ----------
def _vorbilder(tf_el):
    """Je Ebene: (pPr, rPr) des ersten Absatzes dieser Ebene, als Formatvorbild."""
    vb = {}
    for p in tf_el.findall(f"{{{A_NS}}}p"):
        ppr = p.find(f"{{{A_NS}}}pPr")
        ebene = int(ppr.get("lvl", "0")) if ppr is not None else 0
        r = p.find(f"{{{A_NS}}}r")
        rpr = r.find(f"{{{A_NS}}}rPr") if r is not None else p.find(f"{{{A_NS}}}endParaRPr")
        if ebene not in vb or (vb[ebene][1] is None and rpr is not None):
            vb[ebene] = (ppr, rpr)
    return vb

def _lauf(p, text, rpr, fett=False, kursiv=False):
    from lxml import etree
    r = etree.SubElement(p, f"{{{A_NS}}}r")
    neu = copy.deepcopy(rpr) if rpr is not None else etree.Element(f"{{{A_NS}}}rPr")
    if neu.tag != f"{{{A_NS}}}rPr":
        neu.tag = f"{{{A_NS}}}rPr"
    if fett:
        neu.set("b", "1")
    if kursiv:
        neu.set("i", "1")
    r.append(neu)
    t = etree.SubElement(r, f"{{{A_NS}}}t")
    t.text = text

def fuelle_text(tf, zeilen):
    """Text ersetzen, Formatierung (Schrift, Farbe, Aufzaehlung je Ebene) aus dem Muster behalten."""
    from lxml import etree
    el = tf._txBody
    vb = _vorbilder(el)
    ende = None
    for p in el.findall(f"{{{A_NS}}}p"):
        ende = p.find(f"{{{A_NS}}}endParaRPr") if ende is None else ende
        el.remove(p)
    if not zeilen:
        zeilen = [(0, "absatz", "")]
    for ebene, _, text in zeilen:
        ppr, rpr = vb.get(ebene) or vb.get(min(vb, key=lambda e: abs(e - ebene))) if vb else (None, None)
        p = etree.SubElement(el, f"{{{A_NS}}}p")
        if ppr is not None:
            p.append(copy.deepcopy(ppr))
        if ebene and (ppr is None or int(ppr.get("lvl", "0")) != ebene):
            q = p.find(f"{{{A_NS}}}pPr")
            if q is None:
                q = etree.SubElement(p, f"{{{A_NS}}}pPr")
            q.set("lvl", str(min(ebene, 8)))
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        for teil in re.split(r"(\*\*[^*]+\*\*|(?<!\*)\*[^*\s][^*]*\*(?!\*)|`[^`]+`)", text):
            if not teil:
                continue
            if teil.startswith("**") and teil.endswith("**"):
                _lauf(p, teil[2:-2], rpr, fett=True)
            elif len(teil) > 2 and teil.startswith("*") and teil.endswith("*"):
                _lauf(p, teil[1:-1], rpr, kursiv=True)
            else:
                _lauf(p, teil.strip("`") if teil.startswith("`") else teil, rpr)
        if ende is not None:
            p.append(copy.deepcopy(ende))

def fuelle_tabelle(form, reihen, warn):
    tab = form.table
    tr = tab._tbl.findall(f"{{{A_NS}}}tr")
    while len(tr) < len(reihen):                          # fehlende Zeilen: letzte Zeile mit Format kopieren
        neu = copy.deepcopy(tr[-1])
        tr[-1].addnext(neu)
        tr.append(neu)
    if len(reihen[0]) > len(tab.columns):
        warn(f"Tabelle hat {len(tab.columns)} Spalten, der Text {len(reihen[0])}; überzählige Spalten fehlen")
    for r, zeile in enumerate(tab.rows):
        for c, zelle in enumerate(zeile.cells):
            wert = reihen[r][c] if r < len(reihen) and c < len(reihen[r]) else ""
            fuelle_text(zelle.text_frame, [(0, "absatz", wert)])

def setze_bild(folie, form, pfad, warn):
    from PIL import Image
    if form.is_placeholder and form.shape_type != 13 and hasattr(form, "insert_picture"):
        form.insert_picture(pfad)
        return
    _, rid = folie.part.get_or_add_image_part(pfad)
    blip = form._element.find(f".//{{{A_NS}}}blip")
    if blip is None:
        warn(f"Feld „{form.name}“ ist kein Bild")
        return
    blip.set(f"{{{R_NS}}}embed", rid)
    src = form._element.find(f".//{{{A_NS}}}srcRect")
    if src is not None:
        src.getparent().remove(src)
    with Image.open(pfad) as im:
        w, h = im.size
    l, o, b, hh = form.left, form.top, form.width, form.height
    f = min(b / w, hh / h)
    form.width, form.height = int(w * f), int(h * f)
    form.left, form.top = l + (b - form.width) // 2, o + (hh - form.height) // 2

def bloecke(zeilen):
    """Markdown-Zeilen einer Folie -> (muster, {feld: block}, {"leer": {...}, "weg": {...}})."""
    muster, leer, aktuell, teile_ = None, {"leer": set(), "weg": set()}, 0, {0: []}
    for z in zeilen:
        if m := re.match(r"^<!--\s*muster:\s*(\d+)\s*-->\s*$", z):
            muster = int(m[1])
        elif m := re.match(r"^<!--\s*(leer|weg):\s*([\d,\s]+)-->\s*$", z):
            leer[m[1]] |= {int(x) for x in re.findall(r"\d+", m[2])}
        elif m := re.match(r"^<!--\s*feld:\s*(\d+)\s*-->\s*$", z):
            aktuell = int(m[1])
            teile_.setdefault(aktuell, [])
        else:
            teile_[aktuell].append(z)
    return muster, {k: "\n".join(v) for k, v in teile_.items()}, leer

def fuege_muster(prs, f, muster_folien, basis, warn, stempel_text=""):
    """Folie f (aus folien.lies_folien) als Kopie von Muster f['muster'] ans Ende von prs."""
    import folien as fo
    n = f["muster"]
    if not 1 <= n <= len(muster_folien):
        sys.exit(f"ABBRUCH: Folie „{f['titel']}“: Muster {n} gibt es nicht (Vorlage hat {len(muster_folien)} Beispielfolien)")
    folie = klone(prs, muster_folien[n - 1])
    fl = felder(folie)
    _, bl, leer = bloecke(f["zeilen"])
    tf = titelfeld(folie, fl)
    w = lambda t: warn(f"„{f['titel']}“ (Muster {n}): {t}")
    belegt = set()
    if tf and tf not in bl:
        fuelle_text(fl[tf - 1][0].text_frame, [(0, "absatz", f["titel"])])
        belegt.add(tf)
    zuteilung = [(k, st) for k, block in bl.items() if k for st in fo.teile(block)]
    vergeben = set(bl) | {tf} | leer["leer"] | leer["weg"]
    for st in fo.teile(bl.get(0, "")):                     # ohne Feldangabe: erstes freies Feld passender Art
        passt = {"text": "text", "tabelle": "tabelle", "bild": "bild"}[st[0]]
        k = next((i for i, (s, a) in enumerate(fl, 1) if a == passt and i not in vergeben), None)
        if k:
            zuteilung.append((k, st))
            vergeben.add(k)
        else:
            w(f"kein freies Feld der Art {passt} für Inhalt ohne <!-- feld -->")
    for k, st in zuteilung:
        if not 1 <= k <= len(fl):
            w(f"Feld {k} gibt es nicht (Muster hat {len(fl)} Felder)")
            continue
        form, a = fl[k - 1]
        for st in [st]:
            if st[0] == "text" and a == "text":
                fuelle_text(form.text_frame, st[1])
                if len(st[1]) > fo.GRENZEN["punkte"]:
                    w(f"Feld {k}: {len(st[1])} Zeilen, läuft womöglich über")
            elif st[0] == "tabelle" and a == "tabelle":
                fuelle_tabelle(form, st[1], w)
            elif st[0] == "bild" and a == "bild":
                pfad = os.path.normpath(os.path.join(basis, st[2]))
                if not os.path.isfile(pfad):
                    sys.exit(f"ABBRUCH: Bild fehlt: {pfad} (Folie „{f['titel']}“)")
                setze_bild(folie, form, pfad, w)
            else:
                w(f"Feld {k} ist {a}, der Inhalt aber {st[0]}; nicht gesetzt")
        belegt.add(k)
    for k in leer["leer"]:
        if 1 <= k <= len(fl) and fl[k - 1][1] == "text":
            fuelle_text(fl[k - 1][0].text_frame, [])
            belegt.add(k)
    for k in leer["weg"]:
        if 1 <= k <= len(fl):
            e = fl[k - 1][0]._element
            e.getparent().remove(e)
            belegt.add(k)
    for k, (s, a) in enumerate(fl, 1):
        if k in belegt:
            continue
        if a == "text" and s.text_frame.text.strip() and not re.fullmatch(r"[\dIVX.]{1,3}", s.text_frame.text.strip()):
            w(f"Feld {k} behält den Mustertext „{s.text_frame.text.strip()[:40]}“")
        elif a in ("diagramm", "objekt"):
            w(f"Feld {k} ({a}) aus dem Muster übernommen; Inhalt in PowerPoint pflegen")
    if fo.FUSSZEILE:
        fo.fusszeilen(folie, folie.slide_layout)
    if f.get("notizen"):
        folie.notes_slide.notes_text_frame.text = re.sub(r"<!--.*?-->", "", f["notizen"], flags=re.S).strip()
    if stempel_text:
        fo.stempel(folie, prs, stempel_text)
    return folie
