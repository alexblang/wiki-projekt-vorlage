# Profil: frei

**Für:** alles, wofür es noch kein Profil gibt (Webseite, Handout, Newsletter, E-Book, Formular, Fragebogen …).

## So legt Claude es an (beim Aufsetzen, mit dem Nutzer)
1. Dieses Profil nach `formate/<name>.md` kopieren und ausfüllen: Für, Arbeitsfassung (Gerüst), Build, Prüfperspektiven, Grenzen.
2. Ausgabeformat wählen: `pdf` plus jedes Ausgabeformat von pandoc (`pandoc --list-output-formats`), z. B. `html`, `odt`, `epub`, `rtf`, `docx`.
3. Eintrag in `tools/build.py`: `{"name": "<name>", "format": "frei", "quelle": "wiki/<name>.md", "ausgaben": ["html", "pdf"]}`.
4. Einmal bauen, ansehen, Grenzen eintragen.

Reicht das nicht (z. B. ein Format, das pandoc nicht schreibt), sagt Claude das offen und schlägt den nächstbesten Weg vor, statt etwas nachzubauen. Taucht ein Format in mehreren Projekten auf, wird es ein eigenes Profil in der Vorlage.

## Arbeitsfassung
Markdown in `wiki/<name>.md`, Gerüst aus dem Ziel.

## Prüfperspektiven
Aus dem Zweck ableiten: wer liest oder nutzt es, wer prüft es, wer könnte es missverstehen.
