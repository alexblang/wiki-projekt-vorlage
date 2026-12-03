# Gestaltungsvorlagen

Optional. Liegt hier `vorlage.docx` oder `vorlage.pptx`, übernimmt `tools/build.py` daraus Schriften, Farben und Folienlayouts (pandoc `--reference-doc`). Ohne Datei gilt das schlichte Standardlayout von pandoc.

- Firmenvorlagen nur im Projekt ablegen, nie im Vorlagen-Repo.
- Nach dem Einlegen einmal bauen und das Ergebnis ansehen. Nicht jede Vorlage passt (pandoc nutzt die Layouts „Titelfolie“, „Titel und Inhalt“, „Abschnittsüberschrift“, „Zwei Inhalte“).
