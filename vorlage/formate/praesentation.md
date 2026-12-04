# Profil: praesentation

**Für:** Folien für einen Termin (Vorstellung, Entscheidungsrunde, Vortrag).

## Arbeitsfassung `wiki/<name>.md`
```
---
title: Titel der Präsentation
subtitle: Anlass, Datum
---

# Abschnitt (wird eine Trennfolie)

## Folientitel als Aussage, nicht als Thema
- höchstens fünf Punkte, je eine Zeile

::: notes
Sprechernotiz: was gesagt wird, mit Fundstellen.
:::
```
- Eine `##`-Überschrift ist eine Folie. Der Titel sagt die Botschaft („Option B spart 30 % Zeit“), nicht das Thema („Optionen“).
- Belege und Fundstellen in die Sprechernotizen, nicht auf die Folie.
- Bilder nur, wenn sie im Projekt liegen: `![Beschreibung](../rohquellen/bilder/datei.png)` (Pfad ab `wiki/`). Eine Folie nur mit Bild oder Tabelle bekommt das Layout „Nur Titel“, Text und Bild zusammen „Zwei Inhalte“ (Text links, Bild rechts).
- Zwei Spalten: `<!-- spalte -->` zwischen die beiden Teile. Ein bestimmtes Layout der Vorlage für eine Folie: `<!-- layout: Name -->` unter die Überschrift.

## Mastervorlage (Firmendesign)
Liegt `formate/vorlagen/vorlage.potx` oder `vorlage.pptx`, kommen Schriften, Farben, Logo, Fußzeile und Foliennummer aus dem Master. **Die Beispielfolien der Vorlage sind die Referenz:** Agenda, Prozess, Matrix, Diagramm, Tabelle und was die Firma sonst vorgibt. Jede Folie, für die ein Muster passt, entsteht als Kopie dieser Beispielfolie, mit allen Formen, Gruppen, Farben und Diagrammen; nur der Inhalt ist neu. Layouts mit Platzhaltern sind der Rückfall, wenn kein Muster passt. In der fertigen Datei stehen nur die eigenen Folien; die Beispielfolien bleiben in der Vorlage.
1. Vorlage ins Projekt kopieren (Weg laut Umfeld-Datei `Folienvorlage: …`, sonst legt der Nutzer sie ab).
2. **Vorlage analysieren:** `python3 tools/folien.py --katalog --vorlage formate/vorlagen/vorlage.potx`. Das schreibt `formate/vorlagen/katalog.md` (Befund: Platzhalter oder frei gezeichnete Textfelder, Layouts, ausgeblendete Folien; je Beispielfolie die Felder in Lesereihenfolge mit Mustertext und die Hinweise aus den Notizen) und legt jede Beispielfolie als Bild nach `formate/vorlagen/muster/` (`uebersicht-*.png` zum Durchsehen). Katalog lesen und **die Übersichten ansehen**, bevor die erste Folie entsteht. Dem Nutzer den Befund in zwei, drei Sätzen nennen.
3. Layouts für Folien ohne Muster: `python3 tools/folien.py --layouts --vorlage …` zeigt die Zuordnung (deutsche und englische Standardnamen, sonst Platzhalter). Passt eine nicht, den Layoutnamen in `LAYOUTS` oben in `tools/folien.py` eintragen.
4. Probe bauen und **jede Folie ansehen**: Textmenge (der Build warnt ab 7 Zeilen und bei langen Zeilen), Fußzeile, Logo, Bilder, und bei Mustern, ob Mustertext stehen geblieben ist (der Build warnt).

### Folie nach Muster
```
## Einführung in drei Phasen
<!-- muster: 7 -->
<!-- feld: 2 -->
Analyse
<!-- feld: 5 -->
- Bestand erfassen
  - fünf Systeme
<!-- weg: 8, 9 -->
```
- `<!-- muster: N -->`: Kopie von Beispielfolie N (Nummer wie im Katalog, ausgeblendete zählen mit).
- `<!-- feld: K -->`: Was folgt, kommt in Feld K: Text und Listen (Schrift, Farbe, Aufzählung je Ebene bleiben wie im Muster), eine Tabelle (fehlende Zeilen werden im Format der letzten ergänzt) oder ein Bild (füllt den Bildrahmen, Seitenverhältnis bleibt).
- Inhalt ohne `feld` geht in das erste freie Feld seiner Art. Der Folientitel geht in das Feld, das im Katalog „nimmt den Titel“ hat.
- `<!-- leer: K -->` leert ein Feld, `<!-- weg: K -->` entfernt es ganz (z. B. der vierte Agendapunkt samt Nummer, wenn es nur drei gibt).
- Diagramme und SmartArt kommen mit, ihre Daten pflegt der Nutzer in PowerPoint (der Build sagt es).
- Felder ohne neuen Inhalt behalten den Mustertext; der Build warnt. Vor dem Zeigen muss jede solche Warnung geklärt sein.
- Titelfolie nach Muster: `muster: N` in den YAML-Kopf.
- Hinweise der Firma in den Notizen der Beispielfolien (z. B. „höchstens vier Punkte“) gelten wie Regeln dieses Profils.
Das PDF entsteht dann aus der PowerPoint-Datei: unter Windows über PowerPoint, sonst über LibreOffice. Fehlen Schriften der Firma auf dem Rechner, ersetzt LibreOffice sie; maßgeblich ist das PowerPoint-Bild. Ohne beides gibt es ein schlichtes PDF und eine Warnung.

## Build
`{"name": "folien", "format": "praesentation", "quelle": "wiki/folien.md", "ausgaben": ["pptx", "pdf"]}`. PowerPoint über `tools/folien.py` (python-pptx). PDF: mit Mastervorlage aus der PowerPoint-Datei, ohne Vorlage schlicht über den Browser (16:9, eine Folie je Seite, ohne Notizen).

## Prüfperspektiven (Endprüfung)
Publikum in der letzten Reihe (lesbar, eine Botschaft je Folie), Entscheider (wo ist die Bitte?), kritische Rückfrage nach jeder Zahl, Vortragende Person (tragen die Notizen?).

## Grenzen
Keine Animationen (auch nicht aus Mustern). Formen und Diagramme nur, soweit ein Muster sie mitbringt; neue Diagramme aus Daten als Bild einbinden oder in PowerPoint anlegen. Text, der nicht in den Platzhalter passt, läuft über; deshalb Warnung und Sichtprüfung. Vertraulichkeitskennzeichnung (Label) setzt der Nutzer in PowerPoint, falls der Arbeitgeber sie verlangt. Feinschliff danach in PowerPoint: Die `.pptx` wird mit `tools/office.py uebernehmen folien` zur Arbeitsfassung in `dokumente/` (`CLAUDE.md`, Abschnitt „Office-Arbeitsfassungen“). Wer die gebaute Datei in `ausgabe/` ändert, verliert nichts: Der Build lässt sie unberührt und schlägt die Übernahme vor.
