#!/usr/bin/env python3
"""Stil-Pruefung: findet typische KI-Muster (Zeichen und Floskeln, siehe tools/STIL.md). Aendert nichts.
Start: python3 tools/stil-check.py [datei.md ...]
Ohne Angabe: alle .md in wiki/ (ohne Archiv) und START-HIER.md.
Ausgenommen: woertliche Zitate „…“, Codebloecke, `Code`, HTML-Kommentare, Links (nur das Ziel).
Exit 0 = nichts gefunden, 1 = Treffer, 2 = Datei fehlt."""
import argparse, os, re, sys

# ===== KONFIGURATION (Pfade ab Projektordner) =====
ORDNER = ["wiki"]
EINZELN = ["START-HIER.md"]
AUSLASSEN = ["wiki/archiv", "wiki/quellen/angaben-nutzer.md"]   # Archiv; Nutzerworte bleiben wortlich
EIGENE_FLOSKELN = []                                               # weitere Muster (Regex, ohne Gross/klein)
# ==================================================

ZEICHEN = [
    ("Gedankenstrich als Einschub", r"\S\s+[–—]\s+\S|\S—\S"),
    ("Mittelpunkt als Trenner", r"·"),
    ("Pfeil", r"[→⇒➜➔⟶]"),
    ("Symbol", r"[✅✓✔✗≈─═]"),
    ("Emoji", r"[\U0001F300-\U0001FAFF\u2600-\u260F\u2613-\u26FF]"),   # ohne Ankreuz-Kaestchen (U+2610 bis U+2612)
]
BIS = re.compile(r"(\d|§)\s*[–—]\s*\d")   # „S. 4 – 6“ ist ein Bis-Strich

FLOSKELN_DE = [
    r"nicht nur\b.{1,80}?\bsondern auch", r"es ist wichtig,? (?:zu|dass)", r"zusammenfassend (?:lässt sich|kann man)",
    r"letztlich hängt es", r"grundsätzlich gilt", r"betrachten wir", r"darüber hinaus", r"ein weiterer aspekt",
    r"in der heutigen zeit", r"nächste level", r"gamechanger", r"perfekt geeignet", r"optimal abgestimmt",
    r"integraler bestandteil", r"vielfältige möglichkeiten", r"revolutionier", r"zeichnet sich dadurch aus, dass",
    r"eine weitere dimension", r"\bspannend", r"tauchen wir ein", r"mehr als (?:ein|eine|nur)\b.{1,60}?, (?:es|sie|er|das) ist",
    r"\bfungiert als\b",
]
FLOSKELN_EN = [
    r"\bdelv(?:e|es|ed|ing)\b", r"\btapestry\b", r"\bintricate", r"\bmeticulous", r"\bpivotal\b", r"\bcrucial\b",
    r"\bunderscor", r"\bshowcas", r"\btestament\b", r"\bvibrant\b", r"\binterplay\b", r"\bgarner", r"\bbolster",
    r"\bleverag", r"\bmultifaceted\b", r"evolving landscape", r"\bserves? as an?\b", r"it'?s (?:important|worth) (?:to )?not",
    r"\bthis matters\b", r"\blooking ahead\b", r"great question", r"\bin conclusion\b", r"not (?:only|just)\b.{1,80}?\bbut also",
]
FLOSKELN = [re.compile(m, re.I) for m in FLOSKELN_DE + FLOSKELN_EN + EIGENE_FLOSKELN]
UEBERSCHRIFT = re.compile(r"^#{1,6}\s*(?:Fazit|Zusammenfassung|Ausblick|Herausforderungen|Conclusion|Summary|Key Takeaways)\s*:?\s*$", re.I)

START = os.getcwd()                        # Angaben auf der Befehlszeile gelten ab hier
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def leeren(t):
    """Ausnahmen durch Leerzeichen ersetzen, Zeilennummern bleiben."""
    weg = lambda m: re.sub(r"[^\n]", " ", m[0])
    t = re.sub(r"```.*?```|<!--.*?-->", weg, t, flags=re.S)
    t = re.sub(r"`[^`\n]*`", weg, t)
    t = re.sub(r"„[^“”\n]*[“”]", weg, t)
    return re.sub(r"\]\([^)\n]*\)", weg, t)

def dateien():
    aus = [os.path.normpath(a) for a in AUSLASSEN]
    erg = [p for p in EINZELN if os.path.isfile(p)]
    for o in ORDNER:
        for d, _, fs in os.walk(o):
            for f in sorted(fs):
                p = os.path.normpath(os.path.join(d, f))
                if f.endswith(".md") and not any(p == a or p.startswith(a + os.sep) for a in aus):
                    erg.append(p)
    return erg

def main():
    ap = argparse.ArgumentParser(description="Typische KI-Muster finden (tools/STIL.md)")
    ap.add_argument("dateien", nargs="*")
    a = ap.parse_args()
    ab_start = lambda p: os.path.join(START, p) if os.path.isfile(os.path.join(START, p)) else p   # sonst ab Projektordner
    liste = [ab_start(p) for p in a.dateien] or dateien()
    fehlt = [p for p in liste if not os.path.isfile(p)]
    if fehlt:
        print("ABBRUCH: fehlt: " + ", ".join(fehlt))
        return 2
    treffer = 0
    for p in liste:
        with open(p, encoding="utf8") as h:
            roh = h.read()
        for nr, (z, original) in enumerate(zip(leeren(roh).split("\n"), roh.split("\n")), 1):
            funde = []
            for name, muster in ZEICHEN:
                for m in re.finditer(muster, z):
                    if name.startswith("Gedankenstrich") and BIS.search(z[max(0, m.start() - 2):m.end() + 2]):
                        continue
                    funde.append(name)
            funde += [f"Floskel „{m[0]}“" for f in FLOSKELN for m in [f.search(z)] if m]
            if UEBERSCHRIFT.search(z):
                funde.append("Leere Abschluss-Überschrift?")
            for f in dict.fromkeys(funde):
                treffer += 1
                print(f"{p}:{nr}: {f}: {original.strip()[:110]}")
    print("OK: keine typischen KI-Muster." if not treffer else f"{treffer} Treffer. Regeln: tools/STIL.md")
    return 1 if treffer else 0

if __name__ == "__main__":
    sys.exit(main())
