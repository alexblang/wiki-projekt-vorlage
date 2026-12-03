# Formate

**Darum geht's:** Was am Ende entsteht, ist frei wählbar. Die Arbeitsfassung ist immer Markdown in `wiki/`, damit Zitat-Prüfung, Stil-Check, Änderungsliste und Vergleich für jedes Format gleich funktionieren. Erst `tools/build.py` macht daraus PDF, Word, PowerPoint, Excel oder Video.
**Das tust du:** nichts. Claude wählt beim Aufsetzen mit dir das Profil und trägt das Ergebnis in `tools/build.py` ein.

| Profil | Für | Ausgaben |
|---|---|---|
| [schreiben](schreiben.md) | Schreiben an eine Stelle, mit Anlagen | PDF-Paket |
| [dokument](dokument.md) | Strategie, Konzept, Bericht, Entscheidungsvorlage | PDF, Word |
| [praesentation](praesentation.md) | Folien für einen Termin, auf Wunsch im Design der Mastervorlage | PowerPoint, PDF |
| [tabelle](tabelle.md) | Vergleich, Budget, Kalkulation, Entscheidungsmatrix | Excel, PDF |
| [video](video.md) | Erklär- oder Präsentationsvideo | Drehbuch-PDF, Sprechertext, Rohvideo |
| [frei](frei.md) | alles andere | jedes Format von pandoc, PDF |

- Ein Projekt darf mehrere Ergebnisse haben (z. B. Strategiepapier und Folien dazu). Je Ergebnis ein Eintrag in `ERGEBNISSE` in `tools/build.py` und eine Zeile `**Arbeitsfassung (name):**` in `wiki/overview.md`.
- Gestaltungsvorlagen (z. B. die Mastervorlage der Firma für PowerPoint oder Word) kommen nach `formate/vorlagen/` als `vorlage.potx`/`vorlage.pptx` oder `vorlage.dotx`/`vorlage.docx`. Präsentationen entstehen dann direkt aus den Layouts des Masters.
- Welche Ausgaben auf diesem Rechner gehen: `python3 tools/umgebung.py`.
