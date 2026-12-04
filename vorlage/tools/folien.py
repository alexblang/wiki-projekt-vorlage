#!/usr/bin/env python3
"""Markdown -> PowerPoint im Design einer Mastervorlage (.pptx oder .potx). Folien entstehen aus den Layouts der Vorlage,
Titel und Text landen in deren Platzhaltern; Schriften, Farben, Logos und Fusszeilen kommen aus dem Master.
  python3 tools/folien.py quelle.md ziel.pptx [--vorlage DATEI] [--stempel TEXT]
  python3 tools/folien.py --layouts --vorlage DATEI     Layouts der Vorlage mit Platzhaltern und Zuordnung zeigen
  python3 tools/folien.py --katalog --vorlage DATEI     Beispielfolien katalogisieren (formate/vorlagen/katalog.md)
                                                        und als Bilder ablegen (formate/vorlagen/muster/)
Die Beispielfolien der Vorlage sind die Referenz: Mit <!-- muster: N --> entsteht eine Folie als Kopie von
Beispielfolie N, mit allen Formen, Gruppen, Farben und Diagrammen; <!-- feld: K --> fuellt deren Felder (tools/muster.py).
Aufbau der Quelle (formate/praesentation.md): YAML-Kopf (title, subtitle, author, date) wird die Titelfolie,
# Abschnitt wird eine Abschnittsfolie, ## Titel eine Inhaltsfolie. Darunter Listen (auch eingerueckt und 1.),
Absaetze, eine Tabelle, Bilder ![Beschreibung](pfad), ::: notes ... ::: fuer Sprechernotizen.
Steuerung je Folie: <!-- muster: N --> mit <!-- feld: K -->, sonst <!-- layout: Name --> und <!-- spalte --> (zwei Spalten).
YAML-Kopf mit muster: N baut auch die Titelfolie als Kopie eines Musters.
Braucht python-pptx (pip install python-pptx). Ohne Vorlage: schlichtes 16:9-Standardlayout."""
import argparse, copy, os, re, shutil, sys, tempfile, zipfile

# ===== KONFIGURATION =====
# Layout je Folienart. Leer = automatisch (nach Namen, dann nach Platzhaltern). Namen wie in --layouts.
LAYOUTS = {"titel": "", "abschnitt": "", "inhalt": "", "zwei": "", "bild": "", "nur_titel": ""}
NAMEN = {                                  # werden der Reihe nach gesucht (Gross-/Kleinschreibung egal)
    "titel": ["Titelfolie", "Title Slide", "Titel"],
    "abschnitt": ["Abschnittsüberschrift", "Section Header", "Kapiteltrenner", "Trennfolie", "Abschnitt"],
    "inhalt": ["Titel und Inhalt", "Title and Content", "Inhalt"],
    "zwei": ["Zwei Inhalte", "Two Content", "Vergleich", "Comparison"],
    "bild": ["Bild mit Überschrift", "Picture with Caption", "Bild"],
    "nur_titel": ["Nur Titel", "Title Only"],
}
VORLAGE_FOLIEN_BEHALTEN = False            # Beispielfolien dienen als Muster; in der fertigen Datei stehen nur die eigenen
                                           # Folien. True = Beispielfolien zusaetzlich am Ende behalten
FUSSZEILE = True                           # Fusszeile, Foliennummer und Datum aus dem Layout uebernehmen
GRENZEN = {"punkte": 7, "zeichen_zeile": 110, "zeichen_titel": 70}   # darueber: Warnung (Text laeuft sonst ueber)
# =========================

WARNUNGEN = []

def importiere():
    try:
        import pptx  # noqa: F401
    except ImportError:
        sys.exit("ABBRUCH: python-pptx fehlt (pip install python-pptx). Siehe python3 tools/umgebung.py")

def als_pptx(pfad, t):
    """.potx (Vorlage) in eine .pptx-Kopie wandeln: nur der Inhaltstyp im Paket unterscheidet sich."""
    if not pfad.lower().endswith((".potx", ".potm")):
        return pfad
    ziel = os.path.join(t, "vorlage.pptx")
    with zipfile.ZipFile(pfad) as zin, zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as zout:
        for e in zin.infolist():
            daten = zin.read(e.filename)
            if e.filename == "[Content_Types].xml":
                daten = re.sub(rb"presentationml\.template(\.macroEnabled)?\.main\+xml", b"presentationml.presentation.main+xml", daten)
            zout.writestr(e, daten)
    return ziel

# ---------- Markdown lesen ----------
def lies_folien(text):
    text = text.replace("\r\n", "\n")
    kopf, folien = {}, []
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if m:
        kopf = {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+):\s*(.*)$", m[1], re.M)}
        text = text[m.end():]
    if kopf.get("title"):
        folien.append({"art": "titel", "titel": kopf["title"],
                       "text": [x for x in (kopf.get("subtitle"), kopf.get("author"), kopf.get("date")) if x]})
        if kopf.get("muster", "").isdigit():
            folien[-1].update(muster=int(kopf["muster"]), zeilen=folien[-1]["text"])
    aktuell = None
    notiz = False
    for z in text.split("\n"):
        if notiz:
            if re.match(r"^:::+\s*$", z):
                notiz = False
            else:
                aktuell["notizen"].append(z)
            continue
        if m := re.match(r"^(#{1,2})\s+(.*)$", z):
            aktuell = {"art": "abschnitt" if len(m[1]) == 1 else "inhalt", "titel": m[2].strip(),
                       "zeilen": [], "notizen": [], "layout": ""}
            folien.append(aktuell)
        elif aktuell is None:
            continue
        elif re.match(r"^:::+\s*\{?\.?notes\}?\s*$", z):
            notiz = True
        elif m := re.match(r"^<!--\s*layout:\s*(.+?)\s*-->\s*$", z):
            aktuell["layout"] = m[1]
        elif m := re.match(r"^<!--\s*muster:\s*(\d+)\s*-->\s*$", z):
            aktuell["muster"] = int(m[1])
        else:
            aktuell["zeilen"].append(z)
    for f in folien:
        if f["art"] == "titel":
            continue
        f["spalten"] = [teile(b) for b in re.split(r"^<!--\s*spalte\s*-->\s*$", "\n".join(f["zeilen"]), flags=re.M)]
        f["notizen"] = "\n".join(f["notizen"]).strip()
    return folien

def teile(block):
    """Block -> Liste von ("text", [(ebene, art, text)]) | ("tabelle", reihen) | ("bild", alt, pfad)."""
    block = re.sub(r"<!--.*?-->", "", block, flags=re.S)
    aus, text, tab = [], [], []
    def text_fertig():
        if text:
            aus.append(("text", text[:]))
            text.clear()
    def tab_fertig():
        if tab:
            reihen = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
                      for r in tab if not re.match(r"^\|[\s:|-]+\|?$", r)]
            aus.append(("tabelle", reihen))
            tab.clear()
    for z in block.split("\n"):
        if z.startswith("|"):
            text_fertig()
            tab.append(z)
            continue
        tab_fertig()
        if m := re.match(r"^\s*!\[([^\]]*)\]\(([^)\s]+)[^)]*\)\s*$", z):
            text_fertig()
            aus.append(("bild", m[1], m[2]))
        elif m := re.match(r"^( *)([-*+]|\d+[.)])\s+(.*)$", z):
            text.append((len(m[1]) // 2, "zahl" if m[2][0].isdigit() else "punkt", m[3].strip()))
        elif z.strip() and text and z.startswith("  ") and text[-1][1] != "absatz":
            e, a, t = text[-1]
            text[-1] = (e, a, t + " " + z.strip())
        elif z.strip():
            text.append((0, "absatz", z.strip()))
    tab_fertig()
    text_fertig()
    return aus

# ---------- Vorlage und Layouts ----------
def platzhalter_typen(layout):
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    typen = []
    for ph in layout.placeholders:
        typen.append(ph.placeholder_format.type)
    titel = any(t in (P.TITLE, P.CENTER_TITLE, P.VERTICAL_TITLE) for t in typen)
    koerper = [t for t in typen if t in (P.BODY, P.OBJECT, P.VERTICAL_BODY, P.VERTICAL_OBJECT)]
    return {"titel": titel, "center": P.CENTER_TITLE in typen, "untertitel": P.SUBTITLE in typen,
            "koerper": len(koerper), "bild": P.PICTURE in typen}

def waehle_layouts(prs):
    """Zuordnung Folienart -> Layout: Konfiguration, dann Namen, dann Platzhalter."""
    alle = [l for m in prs.slide_masters for l in m.slide_layouts]
    nach_name = {l.name.strip().lower(): l for l in alle}
    def nach_typ(art):
        for l in alle:
            t = platzhalter_typen(l)
            if art == "titel" and t["center"] and t["untertitel"]:
                return l
            if art == "inhalt" and t["titel"] and t["koerper"] == 1 and not t["center"]:
                return l
            if art == "zwei" and t["titel"] and t["koerper"] >= 2:
                return l
            if art == "bild" and t["titel"] and t["bild"]:
                return l
            if art == "nur_titel" and t["titel"] and t["koerper"] == 0 and not t["bild"] and not t["center"]:
                return l
        return None
    wahl = {}
    for art in LAYOUTS:
        if LAYOUTS[art]:
            l = nach_name.get(LAYOUTS[art].strip().lower())
            if not l:
                sys.exit(f"ABBRUCH: Layout „{LAYOUTS[art]}“ (LAYOUTS['{art}']) gibt es in der Vorlage nicht. "
                         "Namen: python3 tools/folien.py --layouts --vorlage <datei>")
            wahl[art] = l
            continue
        wahl[art] = next((nach_name[n.lower()] for n in NAMEN[art] if n.lower() in nach_name), None) or nach_typ(art)
    wahl["inhalt"] = wahl["inhalt"] or alle[min(1, len(alle) - 1)]
    wahl["titel"] = wahl["titel"] or wahl["inhalt"]
    wahl["abschnitt"] = wahl["abschnitt"] or wahl["titel"]
    for art in ("zwei", "bild", "nur_titel"):
        wahl[art] = wahl[art] or wahl["inhalt"]
    return wahl, alle

def zeige_layouts(prs):
    wahl, alle = waehle_layouts(prs)
    print(f"Foliengroesse: {prs.slide_width / 914400 * 2.54:.2f} x {prs.slide_height / 914400 * 2.54:.2f} cm, "
          f"{len(prs.slides)} Beispielfolie(n) in der Vorlage")
    for i, l in enumerate(alle):
        arten = [a for a, x in wahl.items() if x is l]
        ph = ", ".join(f"{p.placeholder_format.idx}:{str(p.placeholder_format.type).split('.')[-1].split(' ')[0]}"
                       for p in l.placeholders)
        print(f"{i:2}  {l.name:<35} {('<- ' + ', '.join(arten)) if arten else '':<28} [{ph}]")

def entferne_folien(prs, folien=None):
    """Folien entfernen (Vorgabe: alle), samt Verweisen in Abschnitten."""
    import muster
    muster.entferne(prs, list(prs.slides) if folien is None else folien)

# ---------- Folien fuellen ----------
def runs(absatz, text):
    """**fett**, *kursiv*, `code` als Formatierung; Links nur als Text."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    for teil in re.split(r"(\*\*[^*]+\*\*|(?<!\*)\*[^*\s][^*]*\*(?!\*)|`[^`]+`)", text):
        if not teil:
            continue
        r = absatz.add_run()
        if teil.startswith("**") and teil.endswith("**"):
            r.text, r.font.bold = teil[2:-2], True
        elif teil.startswith("`") and teil.endswith("`"):
            r.text = teil[1:-1]
        elif len(teil) > 2 and teil.startswith("*") and teil.endswith("*"):
            r.text, r.font.italic = teil[1:-1], True
        else:
            r.text = teil

def aufzaehlung(absatz, art):
    from pptx.oxml.ns import qn
    ppr = absatz._p.get_or_add_pPr()
    for k in list(ppr):
        if k.tag in (qn("a:buNone"), qn("a:buAutoNum"), qn("a:buChar")):
            ppr.remove(k)
    if art == "absatz":
        ppr.append(ppr.makeelement(qn("a:buNone"), {}))
        ppr.set("indent", "0")
        ppr.set("marL", "0")
    elif art == "zahl":
        ppr.append(ppr.makeelement(qn("a:buAutoNum"), {"type": "arabicPeriod"}))

def fuelle_text(tf, zeilen, titel):
    tf.clear()
    erste = True
    for ebene, art, text in zeilen:
        absatz = tf.paragraphs[0] if erste else tf.add_paragraph()
        erste = False
        absatz.level = min(ebene, 4)
        aufzaehlung(absatz, art)
        runs(absatz, text)
        if len(text) > GRENZEN["zeichen_zeile"]:
            WARNUNGEN.append(f"„{titel}“: Zeile mit {len(text)} Zeichen, läuft womöglich über")
    if len(zeilen) > GRENZEN["punkte"]:
        WARNUNGEN.append(f"„{titel}“: {len(zeilen)} Zeilen, mehr als {GRENZEN['punkte']} passen selten auf eine Folie")

FLAECHE = None                             # Inhaltsflaeche des Inhalt-Layouts, fuer Layouts ohne Platzhalter

def rechteck(ph):
    return (ph.left, ph.top, ph.width, ph.height) if ph is not None else FLAECHE

def inhaltsflaeche(prs, layout):
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    for ph in layout.placeholders:
        if ph.placeholder_format.type in (P.OBJECT, P.BODY):
            return ph.left, ph.top, ph.width, ph.height
    w, h = prs.slide_width, prs.slide_height
    return int(w * .06), int(h * .22), int(w * .88), int(h * .62)

def setze_bild(folie, ph, pfad, basis, titel):
    from PIL import Image
    voll = os.path.normpath(os.path.join(basis, pfad))
    if not os.path.isfile(voll):
        sys.exit(f"ABBRUCH: Bild fehlt: {voll} (Folie „{titel}“)")
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    if ph is not None and ph.is_placeholder and ph.placeholder_format.type == P.PICTURE:
        ph.insert_picture(voll)
        return
    links, oben, breite, hoehe = rechteck(ph)
    with Image.open(voll) as im:
        w, h = im.size
    f = min(breite / w, hoehe / h)
    bw, bh = int(w * f), int(h * f)
    folie.shapes.add_picture(voll, links + (breite - bw) // 2, oben + (hoehe - bh) // 2, bw, bh)
    if ph is not None and ph.is_placeholder:
        ph._element.getparent().remove(ph._element)

def setze_tabelle(folie, ph, reihen):
    links, oben, breite, hoehe = rechteck(ph)
    spalten = max(len(r) for r in reihen)
    zeilen_hoehe = min(hoehe // max(len(reihen), 1), 500000)
    form = folie.shapes.add_table(len(reihen), spalten, links, oben, breite, zeilen_hoehe * len(reihen))
    for i, r in enumerate(reihen):
        for j in range(spalten):
            zelle = form.table.cell(i, j)
            zelle.text_frame.clear()
            runs(zelle.text_frame.paragraphs[0], r[j] if j < len(r) else "")
    if ph is not None and ph.is_placeholder:
        ph._element.getparent().remove(ph._element)

def fusszeilen(folie, layout):
    """python-pptx uebernimmt Fusszeile, Foliennummer und Datum nicht; hier aus dem Layout kopieren."""
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    vorhanden = {p.placeholder_format.type for p in folie.placeholders}
    for ph in layout.placeholders:
        t = ph.placeholder_format.type
        if t in (P.FOOTER, P.SLIDE_NUMBER, P.DATE) and t not in vorhanden:
            folie.shapes._spTree.append(copy.deepcopy(ph._element))

def stempel(folie, prs, text):
    from pptx.dml.color import RGBColor
    from pptx.util import Pt
    box = folie.shapes.add_textbox(0, 0, prs.slide_width, Pt(22))
    box.name = "Stempel"
    p = box.text_frame.paragraphs[0]
    p.alignment = 2  # zentriert
    r = p.add_run()
    r.text, r.font.size, r.font.bold = text, Pt(12), True
    r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

def leer():
    """Ohne Vorlage: python-pptx-Standard, aber 16:9."""
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    return prs

def fuege_folie(prs, f, wahl, nach_name, basis, stempel_text=""):
    """Eine Folie (Eintrag aus lies_folien) ans Ende von prs setzen, im Layout der Vorlage. Gibt die Folie zurueck."""
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    spalten = f.get("spalten", [])
    bilder = [x for s in spalten for x in s if x[0] == "bild"]
    art = f["art"]
    gruppen = [s for s in spalten if s]
    if art == "inhalt" and len(gruppen) == 1 and bilder and len(bilder) < len(gruppen[0]):
        gruppen = [[x for x in gruppen[0] if x[0] != "bild"], bilder]   # Text links, Bild rechts
    if art == "inhalt" and len(gruppen) >= 2:
        art = "zwei"
    elif art == "inhalt" and gruppen and all(x[0] in ("bild", "tabelle") for x in gruppen[0]):
        art = "bild" if LAYOUTS["bild"] else "nur_titel"     # Titel oben, Bild oder Tabelle darunter
    layout = wahl[art]
    if f.get("layout"):
        layout = nach_name.get(f["layout"].strip().lower())
        if not layout:
            sys.exit(f"ABBRUCH: Folie „{f['titel']}“: Layout „{f['layout']}“ gibt es nicht (--layouts)")
    folie = prs.slides.add_slide(layout)
    phs = sorted(folie.placeholders, key=lambda p: p.placeholder_format.idx)
    titel_ph = next((p for p in phs if p.placeholder_format.type in (P.TITLE, P.CENTER_TITLE, P.VERTICAL_TITLE)), None)
    if titel_ph is not None:
        titel_ph.text_frame.text = f["titel"]
    else:
        WARNUNGEN.append(f"„{f['titel']}“: Layout „{layout.name}“ hat keinen Titelplatz, Titel fehlt auf der Folie")
    if len(f["titel"]) > GRENZEN["zeichen_titel"]:
        WARNUNGEN.append(f"„{f['titel']}“: Titel mit {len(f['titel'])} Zeichen, eher kürzen")
    frei = [p for p in phs if p is not titel_ph and p.placeholder_format.type in
            (P.BODY, P.OBJECT, P.SUBTITLE, P.PICTURE, P.TABLE, P.VERTICAL_BODY, P.VERTICAL_OBJECT)]
    frei.sort(key=lambda p: (p.placeholder_format.type == P.PICTURE, p.left, p.top))
    if f["art"] == "titel":
        if frei:
            fuelle_text(frei[0].text_frame, [(0, "absatz", x) for x in f["text"]], f["titel"])
            frei = frei[1:]
    else:
        if art != "zwei":
            gruppen = [[x for g in gruppen for x in g]]
        for gruppe in gruppen:
            for stueck in gruppe:
                if stueck[0] == "bild":
                    ziel_ph = next((p for p in frei if p.placeholder_format.type == P.PICTURE), None) or (frei[0] if frei else None)
                    if ziel_ph is not None:
                        frei.remove(ziel_ph)
                    setze_bild(folie, ziel_ph, stueck[2], basis, f["titel"])
                elif stueck[0] == "tabelle":
                    setze_tabelle(folie, frei.pop(0) if frei else None, stueck[1])
                else:
                    ziel_ph = next((p for p in frei if p.placeholder_format.type != P.PICTURE), None)
                    if ziel_ph is None:
                        WARNUNGEN.append(f"„{f['titel']}“: kein Textplatz im Layout „{layout.name}“, Text fehlt")
                        continue
                    frei.remove(ziel_ph)
                    fuelle_text(ziel_ph.text_frame, stueck[1], f["titel"])
    for rest in frei:                       # leere Platzhalter nicht stehen lassen
        rest._element.getparent().remove(rest._element)
    if FUSSZEILE:
        fusszeilen(folie, layout)
    if f.get("notizen"):
        folie.notes_slide.notes_text_frame.text = re.sub(r"<!--.*?-->", "", f["notizen"], flags=re.S).strip()
    if stempel_text:
        stempel(folie, prs, stempel_text)
    return folie

def baue(quelle, ziel, vorlage, stempel_text):
    importiere()
    from pptx import Presentation
    from pptx.enum.shapes import PP_PLACEHOLDER as P
    with open(quelle, encoding="utf8") as h:
        folien = lies_folien(h.read())
    if not folien:
        sys.exit(f"ABBRUCH: {quelle}: keine Folien (YAML-Kopf mit title, # oder ##)")
    basis = os.path.dirname(os.path.abspath(quelle))
    with tempfile.TemporaryDirectory() as t:
        if vorlage:
            prs = Presentation(als_pptx(vorlage, t))
        else:
            prs = leer()
        beispiele = list(prs.slides)              # die Muster; erst am Ende aus der Ausgabe nehmen
        if any(f.get("muster") for f in folien) and not beispiele:
            sys.exit("ABBRUCH: <!-- muster --> braucht eine Vorlage mit Beispielfolien (--vorlage)")
        wahl, _ = waehle_layouts(prs)
        global FLAECHE
        FLAECHE = inhaltsflaeche(prs, wahl["inhalt"])
        nach_name = {l.name.strip().lower(): l for m in prs.slide_masters for l in m.slide_layouts}
        import muster
        for f in folien:
            if f.get("muster"):
                folie = muster.fuege_muster(prs, f, beispiele, basis, WARNUNGEN.append, stempel_text)
            else:
                fuege_folie(prs, f, wahl, nach_name, basis, stempel_text)
        if beispiele and not VORLAGE_FOLIEN_BEHALTEN:
            entferne_folien(prs, beispiele)
            leere = prs.part._element                # Abschnitte der Vorlage sind jetzt leer: weg damit
            for sec in list(leere.iter("{http://schemas.microsoft.com/office/powerpoint/2010/main}section")):
                sec.getparent().remove(sec)
        elif beispiele:                            # Beispielfolien hinter die eigenen
            liste = prs.slides._sldIdLst
            for sid in list(liste)[:len(beispiele)]:
                liste.remove(sid)
                liste.append(sid)
        muster.abschnitte_ordnen(prs)
        if os.path.exists(ziel):
            os.remove(ziel)
        prs.save(ziel)
    for w in WARNUNGEN:
        print("WARNUNG: " + w, file=sys.stderr)

def main():
    ap = argparse.ArgumentParser(description="Markdown nach PowerPoint im Design einer Vorlage")
    ap.add_argument("quelle", nargs="?")
    ap.add_argument("ziel", nargs="?")
    ap.add_argument("--vorlage", help=".pptx oder .potx mit dem Master (Firmenvorlage)")
    ap.add_argument("--stempel", default="")
    ap.add_argument("--layouts", action="store_true", help="Layouts der Vorlage zeigen und beenden")
    ap.add_argument("--katalog", nargs="?", const="formate/vorlagen/katalog.md",
                    help="Beispielfolien katalogisieren (Vorgabe formate/vorlagen/katalog.md, Bilder daneben in muster/)")
    a = ap.parse_args()
    if a.vorlage and not os.path.isfile(a.vorlage):
        sys.exit(f"ABBRUCH: Vorlage fehlt: {a.vorlage}")
    if a.layouts:
        importiere()
        from pptx import Presentation
        with tempfile.TemporaryDirectory() as t:
            zeige_layouts(Presentation(als_pptx(a.vorlage, t)) if a.vorlage else leer())
        return
    if a.katalog:
        if not a.vorlage:
            sys.exit("ABBRUCH: --katalog braucht --vorlage")
        importiere()
        import muster
        from pptx import Presentation
        with tempfile.TemporaryDirectory() as t:
            pfad = als_pptx(a.vorlage, t)
            prs = Presentation(pfad)
            ordner = os.path.join(os.path.dirname(a.katalog) or ".", "muster")
            bilder = muster.vorschau(pfad, ordner, len(prs.slides)) if len(prs.slides) else False
            n = muster.katalog(prs, a.vorlage, a.katalog, ordner if bilder else None)
        print(f"Katalog: {a.katalog} ({n} Beispielfolien)" +
              (f", Bilder: {ordner}" if bilder else ", ohne Bilder (weder PowerPoint noch LibreOffice gefunden)"))
        return
    if not (a.quelle and a.ziel):
        ap.error("quelle und ziel fehlen")
    baue(a.quelle, a.ziel, a.vorlage, a.stempel)

if __name__ == "__main__":
    main()
