# Profil: schreiben

**Für:** ein Schreiben an eine Stelle (Antrag, Widerspruch, Stellungnahme, Bewerbung) mit Anlagen. Das ursprüngliche Format der Vorlage.

## Arbeitsfassung `wiki/entwurf.md`
- Gliederung aus dem Ziel: Betreff, Anliegen in einem Absatz, Begründung in Abschnitten, Bitte oder Antrag, Anlagenliste.
- Fehlendes als eigene Zeile `PLATZHALTER: …`.
- Fundstellen so, wie der Empfänger sie versteht („Anlage 2, S. 3“), nie als Dateipfad.

## Build
In `tools/build.py`: `ARBEIT = "wiki/entwurf.md"` und die Teileliste `TEILE` (Text, dann Anlagen als `scan`). Ergebnis `ausgabe/probe.pdf`, Endfassung `ausgabe/paket.pdf`.

## Prüfperspektiven (Endprüfung)
Empfänger (Sachbearbeitung), kritische Gegenseite, Fachperson, Laie ohne Vorwissen.

## Grenzen
Markdown-Konverter: keine Bilder, kein HTML, Überschriften bis `###` (siehe `tools/README.md`).
