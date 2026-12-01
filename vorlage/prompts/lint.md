# Prompt: Lint

**Darum geht's:** Das Wiki auf Fehler und Lücken prüfen.
**Das tust du:**
- [ ] Modell wählen: teuer (Opus), wenn abgewogen werden muss, sonst mittel
- [ ] Block unten kopieren

```
<einstieg>
Lies wiki/overview.md, dann wiki/index.md. Gültig ist nur die dort genannte Arbeitsfassung.
</einstieg>
<ausgangslage>
Was schon geprüft ist, ermittelst du selbst aus wiki/log.md (letzte lint-Einträge). Nenne es in deinem Plan.
Prüfe nichts doppelt.
</ausgangslage>
<auftrag>
1. python3 tools/pflege-check.py, python3 tools/stil-check.py und, falls es einen Entwurf gibt, python3 tools/zitat-check.py
2. Von Hand: Abweichungen zwischen Quellen (Erledigtes schließen), Unbelegtes, ungenutzte starke Aussagen
   (Satz-für-Satz-Abgleich mit dem Belegkatalog), Zitat-Zuordnung (Datum, Urheber, Zusammenhang),
   Überholtes ohne Kennzeichen, Stand in overview.md gegen die Arbeitsfassung, gestapelter Status.
3. Inhaltlich nichts ändern ohne mich. Ordnungsfehler darfst du beheben.
</auftrag>
<ergebnis>
Befunde gebündelt, nach Gewicht sortiert, mit Ankreuzliste (Jetzt / Problem / Neu, Empfehlung).
Erster Satz: Ist etwas Ernstes offen, ja oder nein? Log-Eintrag (lint).
</ergebnis>
Zeig mir in höchstens 10 Zeilen den Plan, danach ohne weitere Rückfrage weiter.
```
