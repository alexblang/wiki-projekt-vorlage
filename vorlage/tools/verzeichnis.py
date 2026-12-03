#!/usr/bin/env python3
"""Schreibt wiki/verzeichnis.md: Inhaltsverzeichnis (Abschnitt -> Seite im Text und im Paket, zitierte Anlagen)
und Anlagenverzeichnis (Nr., Titel, Seiten im Paket, zitiert in Abschnitt, Datei) der Arbeitsfassung. Nur fuer dich, nicht zum Versand.
Start im Projektordner oder von ueberall:  python3 tools/verzeichnis.py [--paket PDF] [--seiten ausgabe/seiten.md]
Optional am Ende von tools/build.py:      python3 tools/verzeichnis.py || echo "Verzeichnis nicht erzeugt"
Exit 0 = geschrieben, 1 = geschrieben, aber Pruefhinweise (siehe Ende der Datei und Konsole), 2 = nicht moeglich.

Liest nur: Arbeitsfassung (wiki/overview.md), TEILE in tools/build.py, ausgabe/seiten.md, das Paket.
Schreibt nur die eine Ausgabedatei AUSGABE. Seite einer Ueberschrift = Textsuche im Bereich der Arbeitsfassung im Paket.
Grenzen: nur Ueberschriften bis Ebene 3; findet es eine Ueberschrift nicht (z. B. weil der Satz sie anders umbricht), steht „?“
und ein Pruefhinweis da. Anlagen werden aus „Anlage N“ im Text erkannt (wie tools/anlagen-check.py). Das Paket muss zur
Arbeitsfassung passen: nach jeder Aenderung neu bauen. Braucht poppler (pdftotext, pdfinfo)."""
import argparse, datetime, os, re, subprocess, sys, urllib.parse

# ===== KONFIGURATION (Pfade ab Projektordner) =====
STATUS = "wiki/overview.md"                 # nennt: **Arbeitsfassung:** `wiki/datei.md`
BUILD = "tools/build.py"                    # enthaelt TEILE = [ ... ] und ARBEIT = "..."
SEITEN = "ausgabe/seiten.md"                # schreibt build.py bei jedem Bau
AUSGABE = "wiki/verzeichnis.md"             # einzige Ausgabedatei (in wiki/index.md eintragen)
ANLAGEN_UEBERSCHRIFT = "Anlagen"            # Teil der Ueberschrift mit der Anlagenliste; "" = es gibt keine Liste
EBENEN = 3                                  # Ueberschriften bis zu dieser Ebene
# ==================================================

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--paket", help="Paket-PDF (sonst das in ausgabe/seiten.md genannte)")
ap.add_argument("--seiten", default=None, help=f"Seitentabelle des Builds (Vorgabe: {SEITEN})")
a = ap.parse_args()
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def abbruch(s):
    print("ABBRUCH:", s)
    sys.exit(2)


def lies(p):
    if not os.path.isfile(p):
        abbruch(f"{p} fehlt")
    with open(p, encoding="utf8") as h:
        return h.read()


# ---------- Anlagen-Kennungen (wie in anlagen-check.py) ----------
NUM = r"\d{1,3}[a-z]?(?![\dA-Za-z])"
TRENNER = r"(?:,\s*| und | sowie |/)"
BEREICH = rf"{NUM}(?:\s*(?:[–-]|bis)\s*{NUM})?"
NENN = re.compile(rf"Anlagen? ({BEREICH}(?:{TRENNER}{BEREICH})*)")


def grund(k):
    return re.match(r"\d+", k)[0]


def kennungen(roh):
    ids = []
    for teil in re.split(TRENNER, roh):
        r = re.match(rf"({NUM})\s*(?:[–-]|bis)\s*({NUM})$", teil.strip())
        if r and r[1].isdigit() and r[2].isdigit():
            ids += [str(i) for i in range(int(r[1]), int(r[2]) + 1)]
        elif r:
            ids += [r[1], r[2]]
        else:
            ids.append(teil.strip())
    return ids


def deckt(menge, x):
    if x in menge:
        return True
    if x.isdigit():
        return any(grund(k) == x for k in menge)
    return grund(x) in menge


def sortschluessel(k):
    return (int(grund(k)), k)


def s(a, b):
    return f"S. {a}" if a == b else f"S. {a}–{b}"


# ---------- Eingaben ----------
m = re.search(r"\*\*Arbeitsfassung:\*\*\s*`([^`]+)`", re.sub(r"<!--.*?-->", "", lies(STATUS), flags=re.S))
if not m:
    abbruch(f"{STATUS} nennt keine Arbeitsfassung (Zeile: **Arbeitsfassung:** `wiki/datei.md`)")
ARBEIT = m[1]
text = re.sub(r"<!--.*?-->", "", lies(ARBEIT), flags=re.S)

build = lies(BUILD)
blk = re.search(r"^TEILE\s*=\s*[(\[](.*?)^[)\]]", build, re.M | re.S)
if not blk:
    abbruch(f"{BUILD}: Block TEILE = [ ... ] nicht gefunden")
va = re.search(r'^ARBEIT\s*=\s*"([^"]+)"', build, re.M)
teile = []
for z in blk[1].splitlines():
    z = z.strip()
    if not z or z.startswith("#"):
        continue
    z = z.rstrip(",").strip('"').replace("${ARBEIT}", va[1] if va else "").replace("$ARBEIT", va[1] if va else "")
    art, _, rest = z.partition("|")
    quelle, _, label = rest.partition("|")
    teile.append((art, quelle, label or os.path.basename(quelle)))

seiten_datei = a.seiten or SEITEN
st = lies(seiten_datei)
reg = [(int(z[1]), int(z[2]), z[3]) for z in re.finditer(r"^\| (\d+)–(\d+) \| (.+?) \|$", st, re.M)]
if not reg:
    abbruch(f"{seiten_datei} enthaelt keine Seitentabelle (python3 tools/build.py)")
if len(reg) != len(teile):
    abbruch(f"{seiten_datei} hat {len(reg)} Teile, TEILE in {BUILD} hat {len(teile)}: neu bauen")
paket = a.paket
if not paket:
    mp = re.search(r"Paket: `([^`]+)`", st)
    paket = mp[1] if mp else None
if not paket or not os.path.isfile(paket):
    abbruch(f"Paket nicht gefunden ({paket}): neu bauen oder --paket angeben")
n_paket = int(re.search(r"^Pages:\s+(\d+)", subprocess.run(["pdfinfo", paket], capture_output=True, text=True).stdout, re.M)[1])
if reg[-1][1] != n_paket:
    abbruch(f"Paket hat {n_paket} Seiten, {seiten_datei} endet bei {reg[-1][1]}: Paket und Tabelle gehoeren nicht zusammen")
fund = next(((v, b) for (v, b, _), (art, q, _) in zip(reg, teile) if art == "md" and q == ARBEIT), None)
if not fund:
    abbruch(f"Arbeitsfassung {ARBEIT} ist kein „md“-Teil in TEILE")
b0, b1 = fund

# ---------- Gliederung, Anlagenliste, Nennungen ----------
koepfe = [(h.start(), h.end(), len(h[1]), h[2].strip()) for h in re.finditer(r"^(#{1,6})\s+(.*)$", text, re.M)]
liste, sperr = {}, None   # sperr = (von, bis) Zeichenbereich der Anlagenliste
if ANLAGEN_UEBERSCHRIFT:
    for i, (a_, e, ebene, titel) in enumerate(koepfe):
        if ANLAGEN_UEBERSCHRIFT.lower() in titel.lower():
            ende = next((b for b, _, eb, _ in koepfe[i + 1:] if eb <= ebene), len(text))
            sperr = (a_, ende)
            for z in re.finditer(r"^\s*(?:[-*]\s+)?(?:Anlage\s+)?(\d{1,3}[a-z]?)[.):]\s+(.+)$", text[e:ende], re.M):
                liste[z[1]] = z[2].strip()
            break

gliederung = []   # [ebene, nr, titel, {anlagen}, seite]
sichtbar = [k for k in koepfe if k[2] <= EBENEN]
for i, (a_, e, ebene, titel) in enumerate(sichtbar):
    ende = sichtbar[i + 1][0] if i + 1 < len(sichtbar) else len(text)
    rumpf = text[e:ende]
    if sperr and sperr[0] <= a_ < sperr[1]:
        rumpf = ""   # die Liste selbst zaehlt nicht als Nennung
    ids = set()
    for tr in NENN.finditer(rumpf):
        ids.update(kennungen(tr[1]))
    titel_klar = re.sub(r"[*_`]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", titel))
    mn = re.match(r"(\d+(?:\.\d+)*)\.?\s", titel_klar)
    nr = mn[1] if mn else ("Anfang" if ebene == 1 else titel_klar[:25])
    gliederung.append([ebene, nr, titel_klar, ids, None])


def norm(t):
    return re.sub(r"[\s­\-–]", "", t)


roh = subprocess.run(["pdftotext", "-f", str(b0), "-l", str(b1), paket, "-"], capture_output=True, text=True).stdout.split("\f")
p = 0
for g in gliederung:
    such = norm(g[2])[:40]
    for k in range(p, len(roh)):
        if such and such in norm(roh[k]):
            g[4], p = k, k
            break

# ---------- Anlagen: Teile je Kennung ----------
anl = {}   # Kennung -> [(Beschriftung, Quelle, von, bis)]
for (art, q, label), (v, b, _) in zip(teile, reg):
    r = re.match(r"Anlagen? (\d{1,3}[a-z]?)(?![\dA-Za-z])", label)
    if r:
        anl.setdefault(r[1], []).append((label, q, v, b))
# „5“ in der Liste und „Anlage 5a“, „5b“ im Paket gehoeren in eine Zeile
alle = sorted(set(liste) | {k for k in anl if k in liste or not (grund(k) in liste and not k.isdigit())}, key=sortschluessel)
zitiert_in = {k: [g[1] for g in gliederung if deckt(g[3], k)] for k in alle}
genannt = set().union(*[g[3] for g in gliederung]) if gliederung else set()

# ---------- Ausgabe ----------
stand = datetime.datetime.fromtimestamp(os.path.getmtime(paket)).strftime("%d.%m.%Y, %H:%M")
art_paket = "Probe (nicht versenden)" if "probe" in os.path.basename(paket).lower() else "Endfassung"


def link(q):
    return f"[{os.path.basename(q)}](../{urllib.parse.quote(q)})" + (" (geschwärzt)" if "geschwaerzt" in q or "geschwärzt" in q else "")


o = ["# Verzeichnis der Arbeitsfassung", "",
     "> **Nicht versenden.** Nur zum Nachschlagen. Wird bei jedem Bau neu geschrieben (`tools/verzeichnis.py`), von Hand ändern lohnt nicht.", "",
     f"Stand: {stand} · Quelle: [{os.path.basename(ARBEIT)}]({os.path.relpath(ARBEIT, 'wiki')}) · Paket: `{os.path.basename(paket)}` ({art_paket}, {s(1, n_paket)})", "",
     "**Darum geht's:** Wo steht was im Text, und welche Anlage gehört wozu.",
     "**Das tust du:** Nachschlagen. „Text“ = Seitenzahl unten auf der Textseite, „Paket“ = Seite im ganzen PDF.", "",
     "## Aufbau des Pakets", "", "| Teil | Paket |", "|---|---|"]
o += [f"| {label} | {s(v, b)} |" for v, b, label in reg]
o += ["", "## Inhalt", "", "| Abschnitt | Text | Paket | zitiert Anlagen |", "|---|---|---|---|"]
for ebene, nr, titel, ids, k in gliederung:
    t = ("&nbsp;&nbsp;&nbsp;" * (ebene - 2) + titel) if ebene > 2 else titel
    if ebene <= 2:
        t = f"**{t}**"
    ts, ps = (f"S. {k + 1}", f"S. {b0 + k}") if k is not None else ("?", "?")
    o.append(f"| {t} | {ts} | {ps} | {', '.join(sorted(ids, key=sortschluessel))} |")
o += ["", "## Anlagen", "", "| Nr. | Was | Paket | zitiert in Abschnitt | Datei |", "|---|---|---|---|---|"]
for k in alle:
    teile_k = anl.get(k) or [t for kk, ts in anl.items() if kk != k and k.isdigit() and grund(kk) == k and kk not in liste for t in ts]
    was = liste.get(k) or (teile_k[0][0] if teile_k else "")
    seite = s(min(v for _, _, v, _ in teile_k), max(b for _, _, _, b in teile_k)) if teile_k else "nicht im Paket"
    dateien = "<br>".join(link(q) for _, q, _, _ in teile_k) or "–"
    o.append(f"| {k} | {was} | {seite} | {', '.join(zitiert_in[k]) or '–'} | {dateien} |")

hinweise = []
nie = [k for k in alle if k in anl and not any(deckt(g[3], k) for g in gliederung)]
hinweise.append(f"Anlagen im Paket, die im Text nirgends zitiert werden: {', '.join(nie)}." if nie else "Jede Anlage im Paket wird im Text zitiert.")
fehlt = sorted((k for k in genannt if not deckt(set(anl), k)), key=sortschluessel)
hinweise.append(f"Im Text zitiert, aber nicht im Paket: {', '.join(fehlt)}." if fehlt else "Jede zitierte Anlage liegt im Paket.")
if liste:
    ohne_liste = sorted((k for k in anl if not deckt(set(liste), k)), key=sortschluessel)
    hinweise.append(f"Im Paket, aber nicht in der Anlagenliste: {', '.join(ohne_liste)}." if ohne_liste else "Jede Anlage im Paket steht in der Anlagenliste.")
ohne = [g[2] for g in gliederung if g[4] is None]
hinweise.append("Überschriften ohne gefundene Seite: " + "; ".join(ohne) + "." if ohne else "Alle Überschriften im Paket gefunden.")
o += ["", "## Prüfhinweise (automatisch)", ""] + [f"- {h}" for h in hinweise]
with open(AUSGABE, "w", encoding="utf8") as h:
    h.write("\n".join(o) + "\n")
print(f"{AUSGABE}: geschrieben ({len(gliederung)} Abschnitte, {len(alle)} Anlagen)")
auffaellig = nie or fehlt or ohne or (liste and ohne_liste)
for h_ in hinweise:
    if not h_.startswith(("Jede", "Alle")):
        print("Hinweis:", h_)
sys.exit(1 if auffaellig else 0)
