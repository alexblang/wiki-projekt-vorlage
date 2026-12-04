# Formate

**Darum geht's:** Was am Ende entsteht, ist frei wählbar. Jedes Ergebnis beginnt als Markdown in `wiki/`, damit Zitat-Prüfung, Stil-Check, Änderungsliste und Vergleich für jedes Format gleich funktionieren. `tools/build.py` macht daraus PDF, Word, PowerPoint, Excel oder Video. Willst du in der PowerPoint oder im Word-Dokument selbst weiterarbeiten, wird diese Datei zur Arbeitsfassung (siehe unten).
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
- Gestaltungsvorlagen (z. B. die Mastervorlage der Firma für PowerPoint oder Word) kommen nach `formate/vorlagen/` als `vorlage.potx`/`vorlage.pptx` oder `vorlage.dotx`/`vorlage.docx`. Bei Präsentationen sind die Beispielfolien der Vorlage die Referenz: Folien entstehen als Kopie des passenden Musters, sonst aus den Layouts des Masters (`praesentation.md`).
- **Selbst in der Office-Datei arbeiten:** Sag Claude, dass du in der PowerPoint oder im Word-Dokument weiterarbeiten willst, oder ändere einfach die gebaute Datei in `ausgabe/`. Claude fragt dann einmal, ob ab jetzt diese Datei gilt. Danach liegt sie in `dokumente/`, du und dein Team arbeiten darin (auch gleichzeitig in Microsoft 365), und Claude ändert sie nur nachvollziehbar: in Word als nachverfolgte Änderungen von „Claude“, in PowerPoint mit Sicherung und Eintrag in `wiki/aenderungen.md`. Das Markdown ist dann eingefroren.
- Welche Ausgaben auf diesem Rechner gehen: `python3 tools/umgebung.py`.
