#!/usr/bin/env python3
"""Anlagen-Abgleich: Text <-> Anlagenliste <-> Paket <-> Upload-Dateien. Aendert nichts, meldet nur.
Start im Projektordner oder von ueberall: python3 tools/anlagen-check.py [--paket PDF] [--bild ORDNER]
Exit 0 = nichts zu tun, 1 = Befunde, 2 = Pruefung nicht moeglich (z. B. keine Arbeitsfassung).

Quelle der Anlagen ist die Teileliste TEILE in tools/build.py: jeder Teil mit Beschriftung „Anlage N“
(auch „Anlage 5a“) zaehlt. Es gibt keine zweite Liste zu pflegen.
Geprueft wird:
  1. Text: jede Nennung („Anlage 3“, „Anlagen 1–3“, „Anlagen 2 und 5a“, „Anlagen 1 bis 3“) in der Arbeitsfassung (und WEITERE_TEXTE)
     gegen das Paket und gegen die Anlagenliste der Arbeitsfassung; jede Anlage im Paket gegen die Nennungen;
     Nummerierung lueckenlos; Singular/Plural („Anlage 1–3“ ist falsch); Reihenfolge im Paket aufsteigend.
     Die Anlagenliste selbst zaehlt nicht als Nennung. Sie ist der Abschnitt, dessen Ueberschrift
     ANLAGEN_UEBERSCHRIFT enthaelt, mit Zeilen wie „1. Titel“, „5a) Titel“ oder „- Anlage 2: Titel“.
  2. Seitenplan: aus TEILE (Scans: Seitenzahl der Quelle, Textteile: „Seite 1 von N“ im Paket) gegen die Seitenzahl
     des Pakets und gegen ausgabe/seiten.md; Seitenzahl-Fuss je Textseite.
  3. Upload-Dateien (nur wenn der Ordner existiert; Grenzen und Namensmuster aus tools/upload-split.sh):
     Dateizahl, Groesse, Seitensumme, Namensmuster, Arbeitsbegriffe im Namen, Teilung mitten in einem Teil.
Mit --bild ORDNER legt es einen Kontaktbogen der Kopfzeilen aller Anlagenseiten (Scans) ab; die Beschriftung
„Anlage N, Seite k von n“ steht im Bild, nicht in der Textebene, und muss am Bogen angesehen werden.
Grenzen: prueft Zahlen und Nennungen, nicht den Inhalt. Nennungen in Bildern oder Fussnoten-PDFs sieht es nicht.
Braucht poppler (pdfinfo, pdftotext, pdftoppm), fuer --bild ImageMagick."""
import argparse, os, re, subprocess, sys

# ===== KONFIGURATION (Pfade ab Projektordner) =====
STATUS = "wiki/overview.md"                 # nennt: **Arbeitsfassung:** `wiki/datei.md`
BUILD = "tools/build.py"                    # enthaelt TEILE = [ ... ] und ARBEIT = "..."
SEITEN = "ausgabe/seiten.md"                # schreibt build.py bei jedem Bau
UPLOAD_SKRIPT = "tools/upload-split.sh"     # dort stehen Grenzen und Namensmuster
PAKETE = ["ausgabe/paket.pdf", "ausgabe/probe.pdf"]   # Reihenfolge, falls seiten.md keins nennt
WEITERE_TEXTE = []                          # weitere Texte, die Anlagen nennen, z. B. ["wiki/begleitschreiben.md"]
ANLAGEN_UEBERSCHRIFT = "Anlagen"            # Teil der Ueberschrift mit der Anlagenliste; "" = es gibt keine Liste
NACHGEREICHT = []                           # Anlagen ohne Teil im Paket, z. B. ["7", "9"]
SEITENFORMAT = "Seite {k} von {n}"          # wie in tools/md2pdf.py (SEITENZAHL); "" = keine Seitenzahlen
SCHRIFT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"   # fuer die Beschriftung des Kontaktbogens (--bild)
ARBEITSBEGRIFFE = r"(?<![a-z])(entwurf|probe|test|final|neu|alt|v\d+)(?![a-z])"   # darf in Upload-Namen nicht vorkommen
# ==================================================

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--paket", help="Paket-PDF (sonst das in ausgabe/seiten.md genannte)")
ap.add_argument("--bild", metavar="ORDNER", help="Kontaktbogen der Kopfzeilen der Anlagenseiten dort ablegen")
ARGS = ap.parse_args()
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
befunde = []


def bef(s):
    befunde.append(s)
    print("BEFUND:", s)


def hinweis(s):
    print("Hinweis:", s)


def abbruch(s):
    print("ABBRUCH:", s)
    sys.exit(2)


def lies(p):
    if not os.path.isfile(p):
        abbruch(f"{p} fehlt")
    with open(p, encoding="utf8") as h:
        return h.read()


def pdf(*befehl):
    return subprocess.run(befehl, capture_output=True, text=True).stdout


def seiten_von(p):
    m = re.search(r"^Pages:\s+(\d+)", pdf("pdfinfo", p), re.M)
    return int(m[1]) if m else 0


def ptext(p, a):
    return pdf("pdftotext", "-f", str(a), "-l", str(a), "-layout", p, "-")


# ---------- Anlagen-Kennungen ----------
NUM = r"\d{1,3}[a-z]?(?![\dA-Za-z])"
TRENNER = r"(?:,\s*| und | sowie |/)"
BEREICH = rf"{NUM}(?:\s*(?:[–-]|bis)\s*{NUM})?"
NENN = re.compile(rf"Anlagen? ({BEREICH}(?:{TRENNER}{BEREICH})*)")


def grund(k):
    return re.match(r"\d+", k)[0]


def kennungen(roh):
    """'1–3, 5a und 7' -> ['1','2','3','5a','7']; zweiter Rueckgabewert: Zahl der aufgefuehrten Angaben."""
    ids, angaben = [], 0
    for teil in re.split(TRENNER, roh):
        r = re.match(rf"({NUM})\s*(?:[–-]|bis)\s*({NUM})$", teil.strip())
        angaben += 2 if r else 1
        if r and r[1].isdigit() and r[2].isdigit():
            ids += [str(i) for i in range(int(r[1]), int(r[2]) + 1)]
        elif r:
            ids += [r[1], r[2]]
        else:
            ids.append(teil.strip())
    return ids, angaben


def deckt(menge, x):
    """x ist in menge enthalten; „5“ deckt 5a und 5b und umgekehrt; „5a“ deckt „5b“ nicht."""
    if x in menge:
        return True
    if x.isdigit():
        return any(grund(k) == x for k in menge)
    return grund(x) in menge


def sortschluessel(k):
    return (int(grund(k)), k)


assert kennungen("1–3, 5a und 7")[0] == ["1", "2", "3", "5a", "7"] and kennungen("2 bis 4")[0] == ["2", "3", "4"]
assert deckt({"5a", "5b"}, "5") and deckt({"5"}, "5a") and not deckt({"5b"}, "5a") and not deckt({"4"}, "5")

# ---------- Arbeitsfassung und Teileliste ----------
m = re.search(r"\*\*Arbeitsfassung:\*\*\s*`([^`]+)`", re.sub(r"<!--.*?-->", "", lies(STATUS), flags=re.S))
if not m:
    abbruch(f"{STATUS} nennt keine Arbeitsfassung (Zeile: **Arbeitsfassung:** `wiki/datei.md`)")
ARBEIT = m[1]
text_roh = re.sub(r"<!--.*?-->", "", lies(ARBEIT), flags=re.S)

build = lies(BUILD)
blk = re.search(r"^TEILE\s*=\s*[(\[](.*?)^[)\]]", build, re.M | re.S)
if not blk:
    abbruch(f"{BUILD}: Block TEILE = [ ... ] nicht gefunden")
va = re.search(r'^ARBEIT\s*=\s*"([^"]+)"', build, re.M)
teile = []   # (art, quelle, beschriftung)
for z in blk[1].splitlines():
    z = z.strip()
    if not z or z.startswith("#"):
        continue
    z = z.rstrip(",").strip('"').replace("${ARBEIT}", va[1] if va else "").replace("$ARBEIT", va[1] if va else "")
    art, _, rest = z.partition("|")
    quelle, _, label = rest.partition("|")
    teile.append((art, quelle, label or os.path.basename(quelle)))
if not teile:
    abbruch(f"{BUILD}: TEILE ist leer")
if not any(a == "md" and q == ARBEIT for a, q, _ in teile):
    bef(f"Arbeitsfassung {ARBEIT} steht nicht als „md“-Teil in TEILE ({BUILD})")

paket_ids = []   # Kennungen der Anlagen-Teile in Reihenfolge
for art, q, label in teile:
    r = re.match(r"Anlagen? (\d{1,3}[a-z]?)(?![\dA-Za-z])", label)
    if r:
        paket_ids.append(r[1])
paket_set = set(paket_ids)
print("Anlagen im Paket (TEILE):", ", ".join(sorted(paket_set, key=sortschluessel)) or "keine")
reihe = [sortschluessel(k) for k in paket_ids]
if reihe != sorted(reihe):
    bef(f"Anlagen im Paket nicht in aufsteigender Reihenfolge: {', '.join(paket_ids)}")

# ---------- 1. Liste und Nennungen ----------
body, liste = text_roh, {}
if ANLAGEN_UEBERSCHRIFT:
    koepfe = [(h.start(), h.end(), len(h[1]), h[2]) for h in re.finditer(r"^(#{1,6})\s+(.*)$", text_roh, re.M)]
    for i, (a, e, ebene, titel) in enumerate(koepfe):
        if ANLAGEN_UEBERSCHRIFT.lower() in titel.lower():
            ende = next((b for b, _, eb, _ in koepfe[i + 1:] if eb <= ebene), len(text_roh))
            body = text_roh[:a] + text_roh[ende:]
            for z in re.finditer(r"^\s*(?:[-*]\s+)?(?:Anlage\s+)?(\d{1,3}[a-z]?)[.):]\s+(.+)$", text_roh[e:ende], re.M):
                if z[1] in liste:
                    bef(f"Anlagenliste: Nr. {z[1]} doppelt")
                liste[z[1]] = z[2].strip()
            if not liste:
                bef(f"Abschnitt „{titel}“ in {ARBEIT} enthaelt keine Anlagenzeilen (Muster „1. Titel“)")
            break
    else:
        hinweis(f"keine Ueberschrift mit „{ANLAGEN_UEBERSCHRIFT}“ in {ARBEIT}: Anlagenliste nicht geprueft")
if liste:
    print("Anlagenliste:", ", ".join(sorted(liste, key=sortschluessel)))
    nummern = sorted({int(grund(k)) for k in liste})
    if nummern != list(range(1, nummern[-1] + 1)):
        bef(f"Anlagenliste nicht lueckenlos: {nummern}")

nachg = set(NACHGEREICHT)
texte = {ARBEIT: body}
for p in WEITERE_TEXTE:
    texte[p] = re.sub(r"<!--.*?-->", "", lies(p), flags=re.S)
genannt = {}   # Kennung -> {Datei}
for datei, t in texte.items():
    for tr in NENN.finditer(t):
        ids, angaben = kennungen(tr[1])
        for k in ids:
            genannt.setdefault(k, set()).add(datei)
            if not (deckt(paket_set, k) or deckt(nachg, k)):
                bef(f"{datei}: „Anlage {k}“ genannt, aber nicht im Paket (TEILE) und nicht in NACHGEREICHT ({tr[0]})")
            if liste and not deckt(set(liste), k):
                bef(f"{datei}: „Anlage {k}“ genannt, steht nicht in der Anlagenliste ({tr[0]})")
        if angaben > 1 and tr[0].startswith("Anlage "):
            bef(f"{datei}: Singular bei mehreren Anlagen: „{tr[0]}“")
        if angaben == 1 and tr[0].startswith("Anlagen "):
            bef(f"{datei}: Plural bei einer Anlage: „{tr[0]}“")
gen_set = set(genannt)
for k in sorted(paket_set, key=sortschluessel):
    if not deckt(gen_set, k):
        bef(f"Anlage {k} liegt im Paket, wird im Text aber nirgends genannt")
    if liste and not deckt(set(liste), k):
        bef(f"Anlage {k} liegt im Paket, steht aber nicht in der Anlagenliste")
for k in sorted(liste, key=sortschluessel):
    if not (deckt(paket_set, k) or deckt(nachg, k)):
        bef(f"Anlage {k} steht in der Anlagenliste, liegt aber nicht im Paket (nachgereicht? dann in NACHGEREICHT eintragen)")
    if not deckt(gen_set, k):
        bef(f"Anlage {k} steht in der Anlagenliste, wird im Text aber nirgends genannt")
if genannt:
    print("Nennungen je Anlage:", "; ".join(f"{k}: {', '.join(sorted(v))}" for k, v in sorted(genannt.items(), key=lambda x: sortschluessel(x[0]))))

# ---------- Paket bestimmen ----------
reg = []   # (von, bis, beschriftung) aus seiten.md
paket = ARGS.paket
if os.path.isfile(SEITEN):
    s = lies(SEITEN)
    for z in re.finditer(r"^\| (\d+)–(\d+) \| (.+?) \|$", s, re.M):
        reg.append((int(z[1]), int(z[2]), z[3]))
    if not paket:
        mp = re.search(r"Paket: `([^`]+)`", s)
        paket = mp[1] if mp else None
if not paket:
    paket = next((p for p in PAKETE if os.path.isfile(p)), None)
if not paket or not os.path.isfile(paket):
    hinweis("kein Paket gebaut (python3 tools/build.py): Seitenplan und Upload nicht geprueft")
    paket = None

karte = []   # (art, quelle, label, von, bis)
if paket:
    n_paket = seiten_von(paket)
    print(f"Paket: {paket}, {n_paket} Seiten")
    fuss = re.escape(SEITENFORMAT).replace(r"\{k\}", r"(\d+)").replace(r"\{n\}", r"(\d+)") if SEITENFORMAT else ""
    pos = 1
    for i, (art, q, label) in enumerate(teile):
        if art == "scan":
            if not os.path.isfile(q):
                bef(f"Scan-Teil fehlt: {q}")
                n = 0
            else:
                n = seiten_von(q)
        else:
            n = 0
            if fuss and pos <= n_paket:
                mf = re.search(fuss, ptext(paket, pos))
                n = int(mf[2]) if mf and mf[1] == "1" else 0
            if not n:
                z = next((r for r in reg if r[0] == pos), None)
                n = z[1] - z[0] + 1 if z else 0
                hinweis(f"Seitenzahl von „{label}“ nicht am Seitenfuss ablesbar" + (", nehme seiten.md" if z else ""))
            if not n:
                bef(f"Seitenzahl von „{label}“ nicht ermittelbar")
        karte.append((art, q, label, pos, pos + n - 1))
        pos += n
    print("Seitenplan:")
    for art, q, label, von, bis in karte:
        print(f"  {label:28s} S. {von}–{bis} ({bis - von + 1} S., {art}: {os.path.basename(q)})")
    if pos - 1 != n_paket:
        bef(f"Seitenplan ergibt {pos - 1} S., das Paket hat {n_paket} S. (Paket veraltet oder TEILE geaendert: neu bauen)")
    else:
        print(f"Paket: {n_paket} S. = Seitenplan")
    if reg:
        plan = [(v, b) for _, _, _, v, b in karte]
        if [(v, b) for v, b, _ in reg] != plan:
            bef(f"{SEITEN} weicht vom Seitenplan ab (veraltet? neu bauen)")
    else:
        hinweis(f"{SEITEN} fehlt oder hat keine Tabelle")
    # Seitenzahl-Fuss je Textseite
    if fuss:
        for art, q, label, von, bis in karte:
            if art != "md":
                continue
            n = bis - von + 1
            for i, p in enumerate(range(von, bis + 1), 1):
                if SEITENFORMAT.format(k=i, n=n) not in ptext(paket, p):
                    bef(f"{label}: S. {p} ohne Fuss „{SEITENFORMAT.format(k=i, n=n)}“")

    # Kontaktbogen der Kopfzeilen
    if ARGS.bild:
        os.makedirs(ARGS.bild, exist_ok=True)
        crops = []
        for art, q, label, von, bis in karte:
            if art != "scan" or not label.startswith("Anlage"):
                continue
            n = bis - von + 1
            for i, p in enumerate(range(von, bis + 1), 1):
                basis = f"{ARGS.bild}/k-{p:03d}"
                subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "70", "-gray", "-png", "-singlefile", paket, basis])
                soll = label if n == 1 else f"{label}, Seite {i} von {n}"
                subprocess.run(["magick", basis + ".png", "-gravity", "NorthEast", "-crop", "60%x20%+0+0", "+repage", basis + "-c.png"])
                crops.append((basis + "-c.png", f"S. {p} soll: {soll}"))
        for j in range(0, len(crops), 12):
            args = []
            for o, lab in crops[j:j + 12]:
                args += ["-label", lab, o]
            subprocess.run(["magick", "montage", *args, "-font", SCHRIFT, "-tile", "3x", "-geometry", "+6+6", "-pointsize", "14", f"{ARGS.bild}/kontakt-{j // 12 + 1}.png"])
        print(f"Kontaktbogen: {ARGS.bild}/kontakt-*.png ({len(crops)} Anlagenseiten). Ansehen und Beschriftung mit „soll“ vergleichen.")

    # ---------- 3. Upload ----------
    cfg = lies(UPLOAD_SKRIPT) if os.path.isfile(UPLOAD_SKRIPT) else ""

    def wert(name, vorgabe):
        mm = re.search(rf'^{name}="?([^"\n#]+?)"?\s*(?:#.*)?$', cfg, re.M)
        return mm[1].strip() if mm else vorgabe

    ordner = wert("UPLOAD_ORDNER", "ausgabe/upload")
    max_mb = float(wert("MAX_MB", "9.5"))
    max_n = int(wert("MAX_DATEIEN", "6"))
    muster = wert("NAME_MUSTER", "{datum}_{art}_{thema}_Teil-{k}-von-{n}.pdf")
    if not os.path.isdir(ordner):
        hinweis(f"kein Upload-Ordner {ordner} (tools/upload-split.sh noch nicht gelaufen)")
    else:
        teile_re = "".join(
            {"{datum}": r"\d{4}-\d{2}-\d{2}", "{art}": r".+?", "{thema}": r".+?", "{k}": r"(?P<k>\d+)", "{n}": r"(?P<n>\d+)"}.get(t, re.escape(t))
            for t in re.split(r"(\{\w+\})", muster))
        ups = sorted(f for f in os.listdir(ordner) if f.lower().endswith(".pdf"))
        print(f"Upload: {len(ups)} Dateien in {ordner}")
        if not ups:
            bef(f"{ordner} enthaelt keine PDF")
        if len(ups) > max_n:
            bef(f"Upload: {len(ups)} Dateien, erlaubt sind {max_n}")
        geordnet = []
        for f in ups:
            mm = re.fullmatch(teile_re, f)
            if not mm:
                bef(f"Upload-Dateiname passt nicht zum Muster {muster}: {f}")
                geordnet.append((10**6, f))
            else:
                geordnet.append((int(mm["k"]) if "k" in mm.groupdict() else 0, f))
                if "n" in mm.groupdict() and int(mm["n"]) != len(ups):
                    bef(f"Upload {f}: nennt {mm['n']} Teile, im Ordner liegen {len(ups)} (Reste eines frueheren Laufs?)")
            if re.search(ARBEITSBEGRIFFE, f.lower()):
                bef(f"Upload-Dateiname mit Arbeitsbegriff: {f}")
        geordnet.sort()
        ks = [k for k, _ in geordnet if k < 10**6]
        if ks and ks != list(range(1, len(ks) + 1)):
            bef(f"Upload: Teilnummern nicht lueckenlos 1 bis {len(ks)}: {ks}")
        grenzen = {v for _, _, _, v, _ in karte} | {n_paket + 1}
        summe, start = 0, 1
        for _, f in geordnet:
            p = f"{ordner}/{f}"
            n, gr = seiten_von(p), os.path.getsize(p)
            summe += n
            print(f"  {f}: {n} S., {gr / 1048576:.1f} MB")
            if gr > max_mb * 1048576:
                bef(f"Upload {f}: {gr / 1048576:.1f} MB, Grenze {max_mb} MB")
            if start not in grenzen or (start + n) not in grenzen:
                hinweis(f"{f}: S. {start}–{start + n - 1} beginnt oder endet mitten in einem Teil (nur bei sehr grossen Teilen unvermeidbar)")
            start += n
        if summe != n_paket:
            bef(f"Upload-Seitensumme {summe} ist nicht die Seitenzahl des Pakets {n_paket}")
        else:
            print(f"Upload-Seitensumme {summe} = Paket")
print(f"\n{len(befunde)} Befund(e).")
sys.exit(1 if befunde else 0)
