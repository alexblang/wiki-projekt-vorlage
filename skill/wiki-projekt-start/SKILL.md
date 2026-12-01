---
name: wiki-projekt-start
description: Setzt in einem leeren oder fast leeren Ordner ein komplettes Wiki-Projekt nach der Vorlage (~/Developer/wiki-projekt-vorlage/vorlage) auf und führt den Nutzer danach Schritt für Schritt. Claude macht alle Arbeit, der Nutzer beantwortet nur Klickfragen. Nutze diese Skill bei „/wiki-projekt-start“, „neues Wiki-Projekt“, „setz mir hier ein Projekt auf“, „neues Projekt mit Quellen und Frist“, „Vorlage aufsetzen“, „Blueprint aufsetzen“, und auch, wenn der Nutzer in einem leeren Ordner ein Vorhaben mit Unterlagen und Frist beschreibt (ein Schreiben mit Belegen, eine Abschlussarbeit, eine Kauf- oder Vertragsentscheidung). Nicht für Software-Projekte und nicht in einem Ordner, der schon ein Wiki-Projekt ist (dort gilt dessen CLAUDE.md; „weiter“ reicht).
---

# Wiki-Projekt aufsetzen und führen

**Darum geht's:** Der Nutzer will geführt werden. Er will nichts abhaken, nichts suchen, nichts in Dateien eintragen. Du setzt alles auf und führst ihn. Er beantwortet nur Fragen zum Anklicken und legt Dateien in einen Ordner.

**Vorlage:** `~/Developer/wiki-projekt-vorlage/vorlage/`. Dort steht in `KOCHBUCH.md` deine Checkliste. Die Begründung aller Regeln steht darin mit Kürzeln (A1, H3 …).

**Umfeld-Datei:** `~/.config/wiki-projekt/umfeld.md`, falls vorhanden. Sie liegt bewusst außerhalb dieses Repos und enthält, was nur für einen Rechner gilt: Anrede, externe Faktenquelle, Scanner-Weg, Vorgaben zum Versandweg, zusätzliche Klickfragen. Wo diese Skill „laut Umfeld-Datei“ sagt, gilt deren Inhalt. Fehlt sie, gelten die Vorgaben hier.

## Regeln für diese Skill
- Je Nachricht höchstens **ein** Handgriff für den Nutzer, mit genauem Ort. Fragen gebündelt über `AskUserQuestion`, Empfehlung immer als erste Option mit „(Empfohlen)“.
- Was keine Entscheidung braucht, machst du ohne zu fragen.
- Nichts installieren, nichts versenden, nichts unterschreiben oder datieren. Eine externe Faktenquelle nur lesen, nie hineinschreiben.
- Nach außen alles professionell, auch Dateinamen (`JJJJ-MM-TT_Dokumentart_Thema_Name`). Versandweg: wie der Empfänger ihn vorgibt, bei Fristen mit Nachweis des Eingangs. Weitere Vorgaben laut Umfeld-Datei.
- Schreibstil nach `tools/STIL.md` der Vorlage: keine Gedankenstriche als Einschub, kein „·“, keine Pfeile, keine KI-Floskeln. Auch in deinen Chat-Nachrichten.
- Halte offen dagegen, auch beim Zeitplan: Ist die Frist knapp, sag das am Anfang, nicht am Ende.

## Schritt 0: Lage prüfen (ohne Fragen, außer es hakt)
1. Laufendes Modell feststellen und in einem Satz nennen. Zum Aufsetzen reicht das mittlere Modell (Sonnet).
2. Umfeld-Datei lesen, falls vorhanden.
3. `pwd`, `ls -la`, `df -h .`
   - Ist der Ordner das Home-Verzeichnis, `~/Developer` selbst, `~/Documents` selbst oder ein Ordner mit eigener `CLAUDE.md`: **stoppen** und fragen, wo das Projekt hin soll (Vorschlag: `~/Developer/<kurzname>/`).
   - Liegt er in einem Cloud-Ordner, der Dateien auslagern kann (unter macOS iCloud: `~/Documents`, `~/Desktop` bei aktivem Sync oder `~/Library/Mobile Documents`): davor warnen (Lehre A8: Dateien werden bei vollem Speicher ausgelagert, Sessions blockieren). Umzug nach `~/Developer/<kurzname>/` als Klickfrage empfehlen.
   - Unter 5 GB frei: dem Nutzer sagen.
4. Dateien, die schon im Ordner liegen, merken. Sie werden in Schritt 4 eingelesen.

## Schritt 1: Worum geht's? (eine Nachricht, Freitext)
Hat der Nutzer beim Aufruf schon erzählt, worum es geht, überspringe das und fasse es in einem Satz zusammen. Sonst genau diese eine Frage:

> Erzähl mir in ein, zwei Sätzen: Worum geht es, was soll am Ende vorliegen, für wen, und bis wann? (Diktieren reicht.)

Seine Antwort trägst du später wörtlich in `wiki/quellen/angaben-nutzer.md` ein (B9).

## Schritt 2: Vorlage kopieren
```bash
rsync -a --ignore-existing --exclude .DS_Store --exclude /README.md ~/Developer/wiki-projekt-vorlage/vorlage/ ./
```
Überschreibt nichts; nur die oberste `README.md` der Vorlage (Anleitung zum Start) gehört nicht ins Projekt. Dann das lokale Git-Repo:
```bash
git init -q -b main && cp -n tools/projekt.gitignore .gitignore
```
Liegt schon ein `.git` im Ordner, nichts neu anlegen, nur die `.gitignore` ergänzen. Kein Remote, kein Push. Fehlt `git config user.name`, für dieses Repo setzen: `git config user.name "Projektwiki"` und `git config user.email "projektwiki@localhost"`. Danach prüfen, dass `CLAUDE.md`, `KOCHBUCH.md`, `tools/`, `wiki/`, `rohquellen/eingang/` da sind. Lies jetzt `CLAUDE.md` ganz und aus `KOCHBUCH.md` gezielt Abschnitt 1 und 2.1 (die Datei ist lang: mit `grep -n '^## ' KOCHBUCH.md` die Zeilen finden, dann nur diese Bereiche lesen). Ab hier gelten beide für dich, auch wenn sie in dieser Session nicht automatisch geladen wurden. Das gilt auch für die Regel „Sitzungstitel“: Gib dieser Session gleich einen Titel (Thema „Projekt aufsetzen“).

Die `{{…}}` in `prompts/` und `wiki/uebergabe-VORLAGE.md` bleiben stehen. Sie werden erst ausgefüllt, wenn ein Prompt gebraucht wird.

## Schritt 3: Klickfragen (ein `AskUserQuestion`-Aufruf, höchstens 4 Fragen)
Leite Empfehlungen aus Schritt 1 ab. Typisch:
1. **Versandweg:** Upload/Portal, Brief mit Nachweis, E-Mail, Abgabe persönlich, noch unklar. (Mehrfachauswahl, wenn sinnvoll.)
2. **Externe Faktenquelle:** Vorschlag laut Umfeld-Datei, sonst „keine“ oder „andere (unter Sonstiges nennen)“. Immer nur lesen.
3. **Größe:** nach Zahl der Quellen, die Dauer zählt nur nachrangig: unter 20 klein, 20 bis 99 dazwischen, ab 100 oder ein sehr umfangreiches Kerndokument groß (KOCHBUCH Abschnitt 0). Deine Einschätzung mit Begründung als Empfehlung.
4. **Ist der Inhalt für dich persönlich belastend?** ja, nein. Bei „ja“ gilt H10: Du schreibst die Entwürfe, der Nutzer liest in kleinen Portionen. Nennt die Umfeld-Datei eine eigene Fassung dieser Frage, nimm diese.

Fehlt in Schritt 1 die Frist, ist sie die erste Frage (Optionen: „Datum nenne ich unter Sonstiges“, „keine feste Frist“).

## Schritt 4: Alles ausfüllen (du allein)
1. **Fristen in den Quellen suchen:** Bindefristen, Angebotsfristen, Termine, Zahlungsziele aus allen vorhandenen Unterlagen. Jede kommt mit Fundstelle als eigene Zeile in die Termintabelle. Liegt eine vor der Hauptfrist und hängt das Ergebnis davon ab (z. B. ein Angebot läuft vorher ab), ist sie die erste Warnung in Schritt 5, und in Schritt 4.3 kommt die Frage „Termine auf diese frühere Frist ausrichten? (Empfohlen)“. Bei „ja“ rechnest du alle Termine von ihr aus.
2. **Termine rechnen** (H1, H2, H7, H8). L = Tage von heute bis zur Frist, alle Brüche **aufrunden**, immer `T-n = JJJJ-MM-TT`:
   - erstes versandfähiges Paket: heute + max(2, L/6) Tage
   - Lesedurchgang auf Papier durch den Nutzer: 2 Tage danach
   - Inhaltsstopp: T-max(3, L/6); bei L über 21 Tagen 5 Tage früher (das ist der Puffer für eine schlechte Woche)
   - Quellenschluss: 2 Tage vor dem Inhaltsstopp, entfällt bei „klein“
   - Druck- und Feedbacktag: T-2; Puffertag: T-1
   Beispiel L = 45: erstes Paket T-37, Lesedurchgang T-35, Quellenschluss T-15, Inhaltsstopp T-13 (8 + 5), Druck T-2, Puffer T-1.
   Ist L unter 7 Tagen: sag offen, was dafür wegfällt.
3. **Termine bestätigen lassen:** eine Klickfrage mit der Tabelle in der Frage („So übernehmen (Empfohlen)“, „Früher fertig werden“, „Mehr Puffer“). Keine weitere Rückfrage dazu.
4. **`CLAUDE.md`:** alle `{{…}}` füllen, Anleitungsblock oben löschen. Ist die externe Faktenquelle „keine“, lautet Regel 6 nur: „Es gibt keine externe Faktenquelle.“ `{{SCANNER}}` ohne Frage: laut Umfeld-Datei, sonst „keiner“. Unterordner für `{{ROHQUELLEN}}` aus dem Thema ableiten (z. B. `schriftverkehr/`, `belege/`, `literatur/`, `angebote/`) und anlegen.
5. **`START-HIER.md`**, **`wiki/overview.md`** (Termintabelle mit Datum und T-Wert, „Stand in drei Sätzen“, „Nächster Schritt“), **`wiki/quellen/angaben-nutzer.md`** (Antworten des Nutzers wörtlich, mit Datum).
6. **Lesen:** Textebene zuerst (`pdftotext -layout`, seitenweise). Nie ganze PDFs als Bild laden. Seitenbild nur bei fehlender oder unklarer Textebene, Unterschrift, Stempel, Handschrift. Eigene, schon korrigierte Scans des Nutzers nie neu vom Bild abschreiben. Gibt es einen Scanner-Weg und erwähnt der Nutzer Papierunterlagen, biete an, sie damit zu scannen.
7. **Vorhandene Dateien** aus Schritt 0 direkt in die passenden Unterordner einsortieren, nicht erst in den Eingang (Prüfsumme vorher und nachher, nie überschreiben). Dann Ingest nach `KOCHBUCH.md` 2.1. Dateinamen: Den Originalnamen behalten, außer er ist nichtssagend (z. B. `scan001.pdf`); dann `JJJJ-MM-TT_Absender_Dokumentart.pdf`. Ohne erkennbares Datum steht `undatiert` statt des Datums. Nie ein Datum erfinden. Inventarzeilen genau im Format der Beispielzeile in `wiki/quellen/inventar.md` (Pfad in Backticks), sonst erkennt der Pflege-Check sie nicht. Bei mehr als etwa 15 Dateien: Inventur an günstige Subagenten (Haiku), Quellenseiten an mittlere (Sonnet). Du prüfst Stichproben an der Quelle.
8. **Zitat-Prüfung einrichten**, sobald Quellen da sind: Block KONFIGURATION in `tools/zitat-check.py` (`KURZNAMEN`, `OHNE_SEITE`, `SEITENVERSATZ`, `ANLAGEN`). Im Entwurf (geht nach außen) stehen Fundstellen **nie als Dateipfad**, sondern so, wie der Empfänger sie versteht: „Gutachten S. 1“, „Anlage 2, S. 3“. Jeden solchen Kurznamen trägst du in `KURZNAMEN` ein. In Wiki-Seiten bleiben Dateipfade richtig.
9. **Gerüst und erstes Probe-Paket** (H1, F1): `wiki/entwurf.md` mit der Gliederung aus dem Ziel anlegen. Noch fehlender Inhalt als **eigene** Zeile `PLATZHALTER: …`, nie mitten in einem Satz mit Zitat (die Zitat-Prüfung überspringt Zeilen mit diesem Wort). In `overview.md` `**Arbeitsfassung:** \`wiki/entwurf.md\`` setzen, in `index.md` eintragen. `bash tools/build.sh`, dann jede Seite als Bild ansehen (`pdftoppm -r 60 -png ausgabe/probe.pdf <scratchpad>/seite`). So gibt es ab Tag 1 ein Paket, das wächst.
10. **Versandweg** (F7): Grenzen (Dateigröße, Anzahl, Format, Anmeldung) selbst recherchieren, wenn der Weg bekannt ist. Was nur der Nutzer prüfen kann (z. B. Testupload mit seiner Anmeldung), kommt in `wiki/offene-punkte.md` unter „Du“. Ist der Empfänger noch unbekannt: Annahme mit Begründung eintragen (z. B. E-Mail-Anhänge zusammen unter 10 MB), als „Annahme“ kennzeichnen und als Du-Punkt nachfragen lassen.
11. **Log:** `## [JJJJ-MM-TT] lint | Projekt aufgesetzt (Modell)` mit den Entscheidungen im Wortlaut.
12. `python3 tools/pflege-check.py` und alles Gemeldete beheben. Erwartet und richtig bleibt nur „Reste im gedruckten Text: PLATZHALTER“, solange das Gerüst Lücken hat.
13. **Erster Commit:** `git add -A && git commit -qm "Projekt aufgesetzt"`. Danach mit `git ls-files rohquellen ausgabe` prüfen, dass nichts davon im Repo ist.

## Schritt 5: Abschluss im Chat (höchstens 12 Zeilen)
- zuerst Warnungen, falls es welche gibt: Frist vor der Hauptfrist, knapper Zeitplan, inhaltlicher Stolperstein aus den Quellen (je ein Satz mit Fundstelle)
- ein Satz: Was steht jetzt (Ordner, Probe-Paket mit n Seiten)
- die drei nächsten Termine mit Datum (externe Fristen zählen mit)
- **ein** Handgriff für den Nutzer, mit genauem Ort. Meist: „Leg alle Unterlagen, die du hast, in `rohquellen/eingang/` (Finder: <voller Pfad>) und sag dann ‚weiter‘.“
- der Satz: „Ab jetzt reicht in jeder neuen Session in diesem Ordner: **weiter**.“

## Danach
Ab der nächsten Session lädt Claude die `CLAUDE.md` des Projekts automatisch. Sie enthält den Abschnitt „Führung“ (samt Regel, wann committet wird): Bei „weiter“ wird der „Nächste Schritt“ aus `overview.md` ausgeführt. Diese Skill wird dann nicht mehr gebraucht.

Wird die Skill in einem Ordner aufgerufen, der schon aufgesetzt ist (eigene `CLAUDE.md` mit gefülltem Projektnamen): nichts kopieren, nur prüfen, was aus Schritt 4 fehlt, und das nachholen.
