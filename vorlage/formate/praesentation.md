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
Liegt `formate/vorlagen/vorlage.potx` oder `vorlage.pptx`, entstehen die Folien aus deren Layouts: Schriften, Farben, Logo, Fußzeile und Foliennummer kommen aus dem Master, Titel und Text landen in den Platzhaltern. Beispielfolien der Vorlage fallen weg.
1. Vorlage ins Projekt kopieren (Weg laut Umfeld-Datei `Folienvorlage: …`, sonst legt der Nutzer sie ab).
2. `python3 tools/folien.py --layouts --vorlage formate/vorlagen/vorlage.potx` zeigt alle Layouts und welches für Titel, Abschnitt, Inhalt, zwei Spalten, Bild und „Nur Titel“ gewählt ist. Erkannt wird nach deutschen und englischen Standardnamen, sonst nach Platzhaltern. Passt eine Zuordnung nicht, trägst du den Layoutnamen in `LAYOUTS` oben in `tools/folien.py` ein.
3. Probe bauen und **jede Folie ansehen**: Textmenge (der Build warnt ab 7 Zeilen und bei langen Zeilen), Fußzeile, Logo, Bilder.
Das PDF entsteht dann aus der PowerPoint-Datei: unter Windows über PowerPoint, sonst über LibreOffice. Fehlen Schriften der Firma auf dem Rechner, ersetzt LibreOffice sie; maßgeblich ist das PowerPoint-Bild. Ohne beides gibt es ein schlichtes PDF und eine Warnung.

## Build
`{"name": "folien", "format": "praesentation", "quelle": "wiki/folien.md", "ausgaben": ["pptx", "pdf"]}`. PowerPoint über `tools/folien.py` (python-pptx). PDF: mit Mastervorlage aus der PowerPoint-Datei, ohne Vorlage schlicht über den Browser (16:9, eine Folie je Seite, ohne Notizen).

## Prüfperspektiven (Endprüfung)
Publikum in der letzten Reihe (lesbar, eine Botschaft je Folie), Entscheider (wo ist die Bitte?), kritische Rückfrage nach jeder Zahl, Vortragende Person (tragen die Notizen?).

## Grenzen
Keine Animationen, keine frei gesetzten Formen, keine Diagramme aus Daten (Diagramm als Bild einbinden). Text, der nicht in den Platzhalter passt, läuft über; deshalb Warnung und Sichtprüfung. Vertraulichkeitskennzeichnung (Label) setzt der Nutzer in PowerPoint, falls der Arbeitgeber sie verlangt. Feinschliff danach in PowerPoint: Die `.pptx` wird mit `tools/office.py uebernehmen folien` zur Arbeitsfassung in `dokumente/` (`CLAUDE.md`, Abschnitt „Office-Arbeitsfassungen“). Wer die gebaute Datei in `ausgabe/` ändert, verliert nichts: Der Build lässt sie unberührt und schlägt die Übernahme vor.
