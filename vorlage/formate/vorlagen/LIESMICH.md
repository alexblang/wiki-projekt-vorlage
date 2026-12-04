# Gestaltungsvorlagen

Optional. Hier liegt die offizielle Vorlage, in deren Design gebaut wird:

| Datei | Wirkt auf | Wie |
|---|---|---|
| `vorlage.potx` oder `vorlage.pptx` | Präsentationen | Die Beispielfolien sind die Referenz: Folien entstehen als Kopie der passenden Beispielfolie, sonst aus den Layouts des Masters (`tools/folien.py`). Logo, Farben, Schriften, Fußzeile bleiben erhalten |
| `katalog.md`, `muster/` | Claude | vom Werkzeug erzeugt: Analyse der Vorlage und jede Beispielfolie als Bild |
| `vorlage.dotx` oder `vorlage.docx` | Word-Ausgaben | pandoc übernimmt die Formatvorlagen (Überschriften, Standard, Tabellen); Kopf- und Fußzeilen der Vorlage bleiben |

- Firmenvorlagen nur im Projekt ablegen, nie im Vorlagen-Repo. Ein fester Ort für die Firmenvorlage gehört in die Umfeld-Datei (`Folienvorlage: <pfad>`, `Wordvorlage: <pfad>`); dann kopiert Claude sie beim Aufsetzen hierher.
- Vorlage analysieren: `python3 tools/folien.py --katalog --vorlage formate/vorlagen/vorlage.potx` (neu, sobald eine andere Vorlage eingelegt wird).
- Layout-Zuordnung prüfen: `python3 tools/folien.py --layouts --vorlage formate/vorlagen/vorlage.potx`.
- Nach dem Einlegen einmal bauen und jede Folie ansehen.
