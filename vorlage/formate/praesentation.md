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
- Bilder nur, wenn sie im Projekt liegen: `![Beschreibung](../rohquellen/bilder/datei.png)` (Pfad ab `wiki/`). Der PDF-Weg zeigt Bilder nicht; dort steht dann die Beschreibung. Folien mit Bild im PowerPoint ansehen.

## Build
`{"name": "folien", "format": "praesentation", "quelle": "wiki/folien.md", "ausgaben": ["pptx", "pdf"]}`. PowerPoint über pandoc, PDF (16:9, eine Folie je Seite, ohne Notizen) über den Browser. Firmenvorlage: `formate/vorlagen/vorlage.pptx`.

## Prüfperspektiven (Endprüfung)
Publikum in der letzten Reihe (lesbar, eine Botschaft je Folie), Entscheider (wo ist die Bitte?), kritische Rückfrage nach jeder Zahl, Vortragende Person (tragen die Notizen?).

## Grenzen
Folien bleiben schlicht. Feinschliff (Animation, freie Anordnung) danach in PowerPoint; dann ist die `.pptx` die Arbeitsfassung, und das steht in `wiki/overview.md`.
