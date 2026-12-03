# Vorlage: Wiki-Projekt mit Claude

**Darum geht's:** Ein Projekt mit Unterlagen und einem Ergebnis: ein Schreiben, ein Strategiepapier, eine Präsentation, eine Tabelle, ein Video oder etwas anderes. Claude führt das Wiki und dich. Allein oder mit anderen zusammen.
**Das tust du:** Nur das hier:

1. Einen Ordner wählen. Leer oder schon mit Dateien, beides geht. Liegt er nicht in einem geteilten Ordner, dann lokal, nicht in iCloud (z. B. unter `~/Developer/`).
2. In diesem Ordner eine Claude-Code-Session starten und tippen: **`/wiki-projekt-start`**
3. Claude schaut sich an, was schon da ist, fragt dich ein paar Dinge zum Anklicken und setzt alles auf. Vorhandene Dateien bleiben, wo sie sind, wenn du das willst.
4. Später in jeder neuen Session nur: **„weiter“**. Claude weiß aus `wiki/overview.md`, was dran ist.

**Mit anderen zusammen** (geteilter Cloud-Ordner oder Netzlaufwerk): Immer nur eine Person ändert das Wiki, Claude regelt das über `SCHREIBSPERRE.md`. Alle anderen legen Unterlagen in `rohquellen/eingang/` und Rückmeldungen in `beitraege/<name>/`. Das steht auch in `START-HIER.md`.

Alles andere in diesem Ordner (Kochbuch, Formate, Prompts, Werkzeuge) ist **Claudes** Arbeitsmaterial. Du musst es nicht lesen.

Ohne Skill: `python3 tools/aufsetzen.py <projektordner>` aus der Vorlage heraus, dann Claude im Projektordner sagen: „Setz das Projekt nach CLAUDE.md und KOCHBUCH.md auf.“
