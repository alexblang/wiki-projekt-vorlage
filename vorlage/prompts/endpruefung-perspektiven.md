# Prompt: Endprüfung aus mehreren Perspektiven

**Darum geht's:** Die eine Prüfrunde nach einer Änderungswelle. Früh genug, nie kurz vor der Frist.
**Das tust du:**
- [ ] Modell der Hauptsession: teuer (Opus). Prüfen, ob es wirklich läuft
- [ ] Block unten kopieren
- [ ] Danach deine fünf Lesefragen selbst durchgehen (KOCHBUCH, Abschnitt 3)

```
<kontext>
Ziel, Frist und Empfänger stehen in CLAUDE.md.
</kontext>
<einstieg>
Lies wiki/overview.md und die dort genannten Arbeitsfassungen. Andere Fassungen gelten nicht.
Je Ergebnis das Profil in formate/ (Abschnitt „Prüfperspektiven“) und das gebaute Probe-Ergebnis in ausgabe/.
</einstieg>
<ausgangslage>
Was schon geprüft ist und welche Änderungen seit der letzten Prüfrunde dazukamen, ermittelst du selbst
aus wiki/log.md und wiki/aenderungen.md. Nenne beides in deinem Plan.
</ausgangslage>
<massstab>
Ein Befund zählt nur, wenn er dem Ziel hilft oder Schaden verhindert.
Nicht auf die Liste: Geschmacksfragen, Übertreibungen. Eine Übertreibung kostet mehr als ein fehlendes Beispiel.
</massstab>
<rollen>
1. Zuerst die Skripte (tools/pflege-check.py, tools/zitat-check.py).
2. Günstige Prüfer: Angaben, Zahlen, Zeitleiste, Fundstellen.
3. Teure Prüfer: a) kritische Lesart des Empfängers, b) Logik, c) die Fragen eines Lesers:
   Kann die Aussage mir schaden? Stellt sie die Lage zu eng oder zu milde dar? Versteht ein Fremder den Satz?
   Fehlt ein Fakt, den nur ich kenne (dann fragen)? Stimmt die Stelle mit allen anderen überein?
Du selbst prüfst jeden übernommenen Befund an der Quelle. Falsche verwirfst du.
</rollen>
<grenzen>
Falls ich nicht da bin: nicht anhalten, inhaltlich nichts entscheiden, Ergebnis trotzdem bauen,
Bericht mit Handlungsliste, Benachrichtigung aufs Telefon (falls eingerichtet).
</grenzen>
<ergebnis>
Datei wiki/pruefung-JJJJ-MM-TT.md mit heutigem Datum (in index eintragen): Befunde gebündelt, nach Gewicht, je Punkt
Jetzt (wörtlich) / Problem / Neu, Empfehlung, Sicherheit, Quelle, Ankreuzfeld. Änderungsnummern ab der nächsten freien Nummer in wiki/aenderungen.md.
Erster Satz im Chat: Ist etwas Ernstes offen, ja oder nein? Kein sachlicher Fehler = Inhalt eingefroren.
</ergebnis>
Zeig mir in höchstens 10 Zeilen den Plan, danach ohne weitere Rückfrage weiter.
```
