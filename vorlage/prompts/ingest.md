# Prompt: Ingest

**Darum geht's:** Neue Dateien einlesen.
**Das tust du:**
- [ ] Dateien in `rohquellen/eingang/` legen
- [ ] Modell wählen: mittel (Sonnet)
- [ ] Block unten kopieren

```
<kontext>
Projekt {{PROJEKTNAME}}. Ziel und Frist stehen in CLAUDE.md.
Mir bleiben nur Entscheidungen per Ankreuzen.
</kontext>
<einstieg>
Lies wiki/overview.md, dann wiki/index.md. Starte python3 tools/pflege-check.py.
</einstieg>
<auftrag>
Ich gebe frei: Du darfst neue Dateien aus rohquellen/eingang/ in Unterordner von rohquellen/ einsortieren
(Prüfsumme vorher und nachher, nie überschreiben) und Dubletten nach _duplikate/ verschieben. Löschen bleibt verboten.
Für jede neue Datei: Ingest nach CLAUDE.md. Prüfe zuerst, ob es eine neue Fassung einer bekannten Quelle ist.
Prüfe bei jeder wichtigen Aussage auch: wer, wann, in welchem Zusammenhang.
Starte python3 tools/lesefassung.py und lies lesefassung/INDEX.md. Lies jede Quelle über ihre Lesefassung: erst Kopf,
dann gezielt (grep -n), große nie ganz. Seitenbild nur, wo die Textebene fehlt oder unklar ist, bei Texterkennung,
Unterschrift, Stempel, Handschrift. Probleme aus dem Index meldest du mir zuerst. Meine eigenen korrigierten Scans nie neu abschreiben.
Fehlt dir ein Zugriff, sag es sofort mit allen Links.
Günstige Subagenten dürfen suchen und inventarisieren; du prüfst Stichproben an der Quelle.
</auftrag>
<ergebnis>
Inventar, Quellenseiten, Belegkatalog, Index, Log (mit Modell).
Im Chat nur: was neu ist, was meine Sache berührt, Abweichungen zwischen Quellen, offene Fragen als Ankreuzliste.
</ergebnis>
Zeig mir in höchstens 10 Zeilen den Plan, danach arbeite ohne weitere Rückfrage durch.
```
