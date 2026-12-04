---
name: wiki-projekt-start
description: Setzt in einem leeren ODER schon gefüllten Ordner ein komplettes Wiki-Projekt nach der Vorlage (~/Developer/wiki-projekt-vorlage/vorlage) auf und führt den Nutzer danach Schritt für Schritt. Ergebnis frei wählbar (Schreiben mit Anlagen, Strategie oder Konzept, Präsentation, Tabelle, Video, Sonstiges), allein oder mit mehreren Personen in einem geteilten Ordner. Claude macht alle Arbeit, der Nutzer beantwortet nur Klickfragen. Nutze diese Skill bei „/wiki-projekt-start“, „neues Wiki-Projekt“, „setz mir hier ein Projekt auf“, „mach aus diesem Ordner ein Projekt“, „neues Projekt mit Quellen und Frist“, „Vorlage aufsetzen“, „Blueprint aufsetzen“, und auch, wenn der Nutzer in einem Ordner ein Vorhaben mit Unterlagen und einem Ergebnis beschreibt (ein Schreiben mit Belegen, eine Abschlussarbeit, eine Strategie, eine Präsentation, eine Kauf- oder Vertragsentscheidung). Nicht für Software-Projekte und nicht in einem Ordner, der schon ein Wiki-Projekt ist (dort gilt dessen CLAUDE.md; „weiter“ reicht).
---

# Wiki-Projekt aufsetzen und führen

**Darum geht's:** Der Nutzer will geführt werden. Er will nichts abhaken, nichts suchen, nichts in Dateien eintragen. Du setzt alles auf und führst ihn. Er beantwortet nur Fragen zum Anklicken und legt Dateien in einen Ordner.

**Vorlage:** `~/Developer/wiki-projekt-vorlage/vorlage/` (Windows: `%USERPROFILE%\Developer\wiki-projekt-vorlage\vorlage\`; steht ein anderer Ort in der Umfeld-Datei, gilt der). Unten heißt sie `<vorlage>`. Dort steht in `KOCHBUCH.md` deine Checkliste. Die Begründung aller Regeln steht darin mit Kürzeln (A1, H3 …). Die Ergebnisarten stehen in `formate/`.

**Umfeld-Datei:** `~/.config/wiki-projekt/umfeld.md`, falls vorhanden. Sie liegt bewusst außerhalb dieses Repos und enthält, was nur für einen Rechner gilt: Name des Nutzers (`Name: …`, für gemeinsame Projekte), Pfad der offiziellen Vorlagen (`Folienvorlage: …`, `Wordvorlage: …`), Anrede, externe Faktenquelle, Scanner-Weg, Vorgaben zum Versandweg, zusätzliche Klickfragen. Wo diese Skill „laut Umfeld-Datei“ sagt, gilt deren Inhalt. Fehlt sie, gelten die Vorgaben hier.

**Python:** unter macOS und Linux `python3`, unter Windows `python`. Unten steht immer `python3`.

## Regeln für diese Skill
- Je Nachricht höchstens **ein** Handgriff für den Nutzer, mit genauem Ort. Fragen gebündelt über `AskUserQuestion`, Empfehlung immer als erste Option mit „(Empfohlen)“.
- Was keine Entscheidung braucht, machst du ohne zu fragen.
- Nichts installieren, nichts versenden, nichts unterschreiben oder datieren. Eine externe Faktenquelle nur lesen, nie hineinschreiben.
- **Vorhandene Dateien:** vor der Klickfrage in Schritt 3 nichts verschieben, umbenennen oder überschreiben.
- Nach außen alles professionell, auch Dateinamen (`JJJJ-MM-TT_Dokumentart_Thema_Name`). Versandweg: wie der Empfänger ihn vorgibt, bei Fristen mit Nachweis des Eingangs. Weitere Vorgaben laut Umfeld-Datei.
- Schreibstil nach `tools/STIL.md` der Vorlage: keine Gedankenstriche als Einschub, kein „·“, keine Pfeile, keine KI-Floskeln. Auch in deinen Chat-Nachrichten.
- Halte offen dagegen, auch beim Zeitplan: Ist die Frist knapp, sag das am Anfang, nicht am Ende.

## Schritt 0: Lage prüfen (ohne Fragen, außer es hakt)
1. Laufendes Modell feststellen und in einem Satz nennen. Zum Aufsetzen reicht das mittlere Modell (Sonnet).
2. Umfeld-Datei lesen, falls vorhanden.
3. `pwd`, Inhalt des Ordners, freier Speicher.
   - Ist der Ordner das Home-Verzeichnis, `~/Developer` selbst, `~/Documents` selbst oder ein Ordner mit eigener `CLAUDE.md`, die kein Wiki-Projekt ist: **stoppen** und fragen, wo das Projekt hin soll (Vorschlag: `~/Developer/<kurzname>/`).
   - Ist es schon ein Wiki-Projekt (gefüllte `CLAUDE.md` mit „Schema: Wiki-Projekt“): nichts kopieren, nur prüfen, was aus Schritt 4 fehlt, und das nachholen.
   - Unter 5 GB frei: dem Nutzer sagen.
4. `python3 <vorlage>/tools/umgebung.py`. Fehlt die Grundausstattung, sag es jetzt; was nur einzelnen Formaten fehlt, merkst du dir für Schritt 4.
5. Liegen Dateien im Ordner: `python3 <vorlage>/tools/bestand.py . --kurz` (bei bis zu 50 Dateien ohne `--kurz`). Merke dir Empfehlung, Liste `BESTAND`, eigene Arbeit, Dubletten, Konfliktkopien, Office-Sperrdateien, ausgelagerte Dateien.
   - Ausgelagerte Dateien: Den Nutzer bitten, den Ordner auf „Immer auf diesem Gerät behalten“ zu stellen (Lehre A8), bevor du einliest.
   - Liegt der Ordner in einem Cloud-Ordner, der Dateien auslagern kann (iCloud `~/Documents`, `~/Desktop`, `~/Library/Mobile Documents`, OneDrive, Dropbox), und arbeitet der Nutzer **allein**: Umzug nach `~/Developer/<kurzname>/` als Klickfrage empfehlen. Ist der Ordner **zum Teilen** dort, bleibt er, mit „Immer auf diesem Gerät behalten“.

## Schritt 1: Worum geht's? (eine Nachricht, Freitext)
Hat der Nutzer beim Aufruf schon erzählt, worum es geht, überspringe das und fasse es in einem Satz zusammen. Sonst genau diese eine Frage:

> Erzähl mir in ein, zwei Sätzen: Worum geht es, was soll am Ende vorliegen (ein Schreiben, ein Papier, Folien, eine Tabelle, ein Video …), für wen, bis wann, und arbeitest du allein oder mit anderen daran? (Diktieren reicht.)

Seine Antwort trägst du später wörtlich in `wiki/quellen/angaben-nutzer.md` ein (B9).

## Schritt 2: Vorlage kopieren
```bash
python3 <vorlage>/tools/aufsetzen.py .
```
Überschreibt nichts und meldet, was schon da war. Die oberste `README.md` der Vorlage (Anleitung zum Start) gehört nicht ins Projekt. Git legst du erst in Schritt 4 an, wenn klar ist, ob jemand mitarbeitet. Danach prüfen, dass `CLAUDE.md`, `KOCHBUCH.md`, `formate/`, `tools/`, `wiki/`, `rohquellen/eingang/` da sind. Lies jetzt `CLAUDE.md` ganz und aus `KOCHBUCH.md` gezielt Abschnitt 1 und 2.1 (die Datei ist lang: mit `grep -n '^## ' KOCHBUCH.md` die Zeilen finden, dann nur diese Bereiche lesen). Ab hier gelten beide für dich, auch wenn sie in dieser Session nicht automatisch geladen wurden. Das gilt auch für die Regel „Sitzungstitel“: Gib dieser Session gleich einen Titel (Thema „Projekt aufsetzen“).

Die `{{…}}` in `prompts/` und `wiki/uebergabe-VORLAGE.md` bleiben stehen. Sie werden erst ausgefüllt, wenn ein Prompt gebraucht wird.

## Schritt 3: Klickfragen (höchstens zwei `AskUserQuestion`-Aufrufe zu je höchstens 4 Fragen)
Leite Empfehlungen aus Schritt 0 und 1 ab. Was Schritt 1 schon klar beantwortet hat, fragst du nicht.

**Runde 1: Lage**
1. **Ergebnis:** Profile aus `formate/` als Optionen (schreiben, dokument, praesentation, tabelle, video; Rest unter „Sonstiges“, dann Profil `frei`). Mehrfachauswahl. Die Empfehlung kommt aus Schritt 1.
2. **Zusammenarbeit:** „allein“ oder „gemeinsam, im geteilten Ordner“. Bei „gemeinsam“ in derselben Runde oder in Runde 2: Wer macht mit, in welcher Rolle (schreibt mit Claude, liefert zu, liest)? Namen unter „Sonstiges“.
3. **Bestand** (nur wenn Dateien da sind): „Bestand bleibt, wo er liegt“ oder „einsortieren nach `rohquellen/`“. Empfehlung laut `bestand.py`; bei „gemeinsam“ immer „bleibt“.
4. **Frist**, wenn sie in Schritt 1 fehlt: „Datum nenne ich unter Sonstiges“, „keine feste Frist“.

**Runde 2: Arbeitsweise**
1. **Versandweg:** Upload/Portal, Brief mit Nachweis, E-Mail, Abgabe persönlich, Vortrag oder Termin, noch unklar. (Mehrfachauswahl, wenn sinnvoll.)
2. **Externe Faktenquelle:** Vorschlag laut Umfeld-Datei, sonst „keine“ oder „andere (unter Sonstiges nennen)“. Immer nur lesen.
3. **Größe:** nach Zahl der Quellen, die Dauer zählt nur nachrangig: unter 20 klein, 20 bis 99 dazwischen, ab 100 oder ein sehr umfangreiches Kerndokument groß (KOCHBUCH Abschnitt 0). Deine Einschätzung mit Begründung als Empfehlung.
4. **Ist der Inhalt für dich persönlich belastend?** ja, nein. Bei „ja“ gilt H10: Du schreibst die Entwürfe, der Nutzer liest in kleinen Portionen. Nennt die Umfeld-Datei eine eigene Fassung dieser Frage, nimm diese.

Ist eine Präsentation oder ein Dokument gewählt und nennt die Umfeld-Datei keine Vorlage, gehört in Runde 2: **„Gibt es eine offizielle Vorlage (Mastervorlage, Wordvorlage), in deren Design es aussehen soll?“** (ja, ich lege sie ab; nein, schlichtes Design). Bei „ja“ ist das Ablegen in `formate/vorlagen/` der eine Handgriff in Schritt 5.

Hat `bestand.py` eigene Arbeit gefunden (Entwurf, Folien, Notizen), ersetzt in Runde 2 die Frage mit der klarsten Antwort durch: **„Soll `<Datei>` die Ausgangsfassung werden?“** Ist es eine PowerPoint oder ein Word-Dokument: (ja, ich arbeite in der Datei weiter (Empfohlen); ja, als Markdown neu aufbauen; nein, nur als Quelle). Sonst: (ja, als Ausgangsfassung (Empfohlen, wenn der Name danach klingt); nein, nur als Quelle).

## Schritt 4: Alles ausfüllen (du allein)
1. **Versionierung:**
   - **allein:** `git init -q -b main` (liegt schon ein `.git` im Ordner, nichts neu anlegen), dann `tools/projekt.gitignore` als `.gitignore`, ohne eine vorhandene zu überschreiben (dann ergänzen). Kein Remote, kein Push. Fehlt `git config user.name`, für dieses Repo setzen: `git config user.name "Projektwiki"` und `git config user.email "projektwiki@localhost"`.
   - **gemeinsam:** kein Git im Ordner. Liegt schon eins dort, dem Nutzer einmal sagen, dass Sync-Dienste `.git` beschädigen können, und es nicht anfassen. Sicherung: `python3 tools/sicherung.py`.
2. **Fristen in den Quellen suchen:** Bindefristen, Angebotsfristen, Termine, Zahlungsziele aus allen vorhandenen Unterlagen. Jede kommt mit Fundstelle als eigene Zeile in die Termintabelle. Liegt eine vor der Hauptfrist und hängt das Ergebnis davon ab (z. B. ein Angebot läuft vorher ab), ist sie die erste Warnung in Schritt 5, und in Schritt 4.4 kommt die Frage „Termine auf diese frühere Frist ausrichten? (Empfohlen)“. Bei „ja“ rechnest du alle Termine von ihr aus.
3. **Termine rechnen** (H1, H2, H7, H8). L = Tage von heute bis zur Frist, alle Brüche **aufrunden**, immer `T-n = JJJJ-MM-TT`:
   - erstes versandfähiges Paket (bei anderen Formaten: erste Probe des Ergebnisses): heute + max(2, L/6) Tage
   - Lesedurchgang auf Papier (Folien: einmal durchklicken, Video: einmal ansehen) durch den Nutzer: 2 Tage danach
   - Inhaltsstopp: T-max(3, L/6); bei L über 21 Tagen 5 Tage früher (das ist der Puffer für eine schlechte Woche)
   - Quellenschluss: 2 Tage vor dem Inhaltsstopp, entfällt bei „klein“
   - Druck- und Feedbacktag: T-2; Puffertag: T-1
   Beispiel L = 45: erstes Paket T-37, Lesedurchgang T-35, Quellenschluss T-15, Inhaltsstopp T-13 (8 + 5), Druck T-2, Puffer T-1.
   Ist L unter 7 Tagen: sag offen, was dafür wegfällt.
   **Keine feste Frist:** Schlag einen Zieltermin vor (Umfang ehrlich geschätzt) und rechne von ihm wie oben, aber nenne ihn überall „Zieltermin“. Ein Projekt ohne jedes Datum bleibt erfahrungsgemäß offen.
4. **Termine bestätigen lassen:** eine Klickfrage mit der Tabelle in der Frage („So übernehmen (Empfohlen)“, „Früher fertig werden“, „Mehr Puffer“). Keine weitere Rückfrage dazu.
5. **`CLAUDE.md`:** alle `{{…}}` füllen, Anleitungsblock oben löschen. `{{ZUSAMMENARBEIT}}` beginnt mit „allein“ oder „gemeinsam“ (das liest der Pflege-Check). Ist die externe Faktenquelle „keine“, lautet Regel 6 nur: „Es gibt keine externe Faktenquelle.“ `{{SCANNER}}` ohne Frage: laut Umfeld-Datei, sonst „keiner“. Unterordner für `{{ROHQUELLEN}}` aus dem Thema ableiten (z. B. `schriftverkehr/`, `belege/`, `literatur/`, `angebote/`) und anlegen. Bei „allein“ den Abschnitt „Gemeinsam arbeiten“ stehen lassen (er gilt dann nicht), `wiki/team.md` und seine Index-Zeile löschen.
6. **`START-HIER.md`**, **`wiki/overview.md`** (Termintabelle mit Datum und T-Wert, „Stand in drei Sätzen“, „Nächster Schritt“), **`wiki/quellen/angaben-nutzer.md`** (Antworten des Nutzers wörtlich, mit Datum). Bei „gemeinsam“ zusätzlich `wiki/team.md` (Namen, Rollen, wer bei Widersprüchen entscheidet) und für jede Person einen Ordner `beitraege/<name>/`.
7. **Lesen:** Zuerst `python3 tools/lesefassung.py` (alle Rohquellen, Eingang und Bestand, auch Mails mit Anhängen, ZIPs und alte Formate; kostet keine Tokens). Dann `lesefassung/INDEX.md`: Umfang und Tokens je Datei; Probleme (verschlüsselt, Postfachdatei, Scan ohne Texterkennung) nennst du dem Nutzer in Schritt 5. Jede Quelle liest du über ihre Lesefassung: Kopf, dann gezielt mit `grep -n`, große nie ganz (Schema, Regel 8). Seitenbild nur bei fehlender oder unklarer Textebene, Texterkennung, Unterschrift, Stempel, Handschrift. Eigene, schon korrigierte Scans des Nutzers nie neu vom Bild abschreiben. Gibt es einen Scanner-Weg und erwähnt der Nutzer Papierunterlagen, biete an, sie damit zu scannen.
8. **Vorhandene Dateien** aus Schritt 0, je nach Klickfrage:
   - **einsortieren:** direkt in die passenden Unterordner, nicht erst in den Eingang (Prüfsumme vorher und nachher, nie überschreiben). Dateinamen: den Originalnamen behalten, außer er ist nichtssagend (z. B. `scan001.pdf`); dann `JJJJ-MM-TT_Absender_Dokumentart.pdf`. Ohne erkennbares Datum steht `undatiert` statt des Datums. Nie ein Datum erfinden.
   - **Bestand bleibt:** nichts verschieben, nichts umbenennen. `BESTAND = [...]` aus `bestand.py` in den Block KONFIGURATION von `tools/pflege-check.py`, ohne Konfliktkopien und Sperrdateien. Inventarzeilen mit dem echten Pfad. Dubletten bekommen „Duplikat von …“ in der Notizspalte. Konfliktkopien und offene Office-Dateien meldest du dem Nutzer, statt sie einzulesen.
   - **Ausgangsfassung, in der Datei weiterarbeiten** (PowerPoint, Word): Die Datei bleibt, wo sie ist, und wird selbst die Arbeitsfassung, auch im geteilten Ordner (so gibt es keine zweite Fassung). Sie kommt nicht in `BESTAND`, sondern als Office-Arbeitsfassung nach `ERGEBNISSE` (`"quelle": "<pfad>"`, `"ausgaben": ["pdf"]`) und in `overview.md`. Kein Markdown-Gerüst für dieses Ergebnis; gelesen und geändert wird nur über `tools/office.py` (Schema, Abschnitt „Office-Arbeitsfassungen“). Bei „gemeinsam“ in `wiki/team.md` unter „Office-Dateien“ eintragen, ob andere gleichzeitig darin arbeiten.
   - **Ausgangsfassung als Markdown:** die Datei nach Markdown wandeln (`pandoc <datei> -t gfm -o wiki/<name>.md`, bei Folien je Folie eine `##`-Überschrift), oben eine Zeile „Übernommen aus `<pfad>`, Stand JJJJ-MM-TT“. Das Original bleibt unverändert und steht im Inventar. Bei „gemeinsam“ in `wiki/team.md` unter Absprachen: „Ab JJJJ-MM-TT gilt `wiki/<name>.md`; Änderungen am Original bitte als Beitrag.“ Sonst arbeiten andere im Original weiter, und zwei Fassungen laufen auseinander.
   Dann Ingest nach `KOCHBUCH.md` 2.1. Inventarzeilen genau im Format der Beispielzeile in `wiki/quellen/inventar.md` (Pfad in Backticks), sonst erkennt der Pflege-Check sie nicht. Bei mehr als etwa 15 Dateien: Inventur an günstige Subagenten (Haiku), Quellenseiten an mittlere (Sonnet). Du prüfst Stichproben an der Quelle.
9. **Zitat-Prüfung einrichten**, sobald Quellen da sind: Block KONFIGURATION in `tools/zitat-check.py` (`KURZNAMEN`, `OHNE_SEITE`, `SEITENVERSATZ`, `ANLAGEN`). Im Ergebnis (geht nach außen) stehen Fundstellen **nie als Dateipfad**, sondern so, wie der Empfänger sie versteht: „Gutachten S. 1“, „Anlage 2, S. 3“. Jeden solchen Kurznamen trägst du in `KURZNAMEN` ein. In Wiki-Seiten bleiben Dateipfade richtig. Ohne Quellen bleibt die Zitat-Prüfung aus.
10. **Gerüst und erste Probe je Ergebnis** (H1, F1): Profil in `formate/<profil>.md` lesen und dessen Gerüst als Arbeitsfassung anlegen (`wiki/entwurf.md` beim Schreiben, sonst `wiki/<name>.md`). Noch fehlender Inhalt als **eigene** Zeile `PLATZHALTER: …`, nie mitten in einem Satz mit Zitat (die Zitat-Prüfung überspringt Zeilen mit diesem Wort).
    - Offizielle Vorlage: aus dem Pfad der Umfeld-Datei oder vom Nutzer nach `formate/vorlagen/vorlage.potx` (oder `.pptx`, `.dotx`, `.docx`) kopieren. Bei Folien die Vorlage analysieren: `python3 tools/folien.py --katalog --vorlage <datei>`, dann `formate/vorlagen/katalog.md` lesen und die Übersichten in `formate/vorlagen/muster/` ansehen. Die Beispielfolien sind die Referenz: Folien entstehen als Kopie des passenden Musters (`formate/praesentation.md`). Den Befund (Platzhalter oder frei gezeichnete Felder, Zahl der Muster) nennst du dem Nutzer in Schritt 5 in einem Satz. Zusätzlich `--layouts` für Folien ohne Muster; passt eine Zuordnung nicht, den Layoutnamen in `LAYOUTS` in `tools/folien.py` eintragen.
    - In `tools/build.py`: beim Schreiben `ARBEIT` und `TEILE`, sonst `ARBEIT = ""` (kein Paket) und je Ergebnis ein Eintrag in `ERGEBNISSE` mit den Ausgaben aus dem Profil. Profil `frei`: erst `formate/<name>.md` nach dem Muster anlegen.
    - In `overview.md` je Ergebnis die Zeile `**Arbeitsfassung:**` (Paket) oder `**Arbeitsfassung (name):**`, in `index.md` eintragen.
    - Fehlt für eine Ausgabe ein Programm (Schritt 0.4), kommt der Installationsbefehl als Du-Punkt nach `wiki/offene-punkte.md`; die übrigen Ausgaben baust du trotzdem.
    - `python3 tools/build.py`, dann jedes Ergebnis ansehen: PDF-Seiten als Bild (`pdftoppm -r 60 -png ausgabe/<datei>.pdf <scratchpad>/seite`), Folien über ihr PDF (mit Vorlage: Logo, Fußzeile, Textmenge je Folie), Excel-Blätter auslesen, beim Video ein Bild je Szene. So gibt es ab Tag 1 etwas, das wächst.
11. **Versandweg** (F7): Grenzen (Dateigröße, Anzahl, Format, Anmeldung) selbst recherchieren, wenn der Weg bekannt ist. Was nur der Nutzer prüfen kann (z. B. Testupload mit seiner Anmeldung), kommt in `wiki/offene-punkte.md` unter „Du“. Ist der Empfänger noch unbekannt: Annahme mit Begründung eintragen (z. B. E-Mail-Anhänge zusammen unter 10 MB), als „Annahme“ kennzeichnen und als Du-Punkt nachfragen lassen.
12. **Log:** `## [JJJJ-MM-TT] lint | Projekt aufgesetzt (Modell)` mit den Entscheidungen im Wortlaut.
13. `python3 tools/pflege-check.py` und alles Gemeldete beheben. Erwartet und richtig bleibt nur „Reste im gedruckten Text: PLATZHALTER“, solange das Gerüst Lücken hat, und bei „Bestand bleibt“ alles, was du dem Nutzer schon gemeldet hast (Konfliktkopien).
14. **Abschluss sichern:**
    - **allein:** `git add -A && git commit -qm "Projekt aufgesetzt"`. Danach mit `git ls-files rohquellen ausgabe` prüfen, dass nichts davon im Repo ist.
    - **gemeinsam:** `python3 tools/sicherung.py`, dann einmal `python3 tools/sperre.py nehmen --name <Name>` und `abgeben`, damit `SCHREIBSPERRE.md` im Ordner liegt und „frei“ zeigt. Fehlt der Name in der Umfeld-Datei, schlag dem Nutzer vor, `Name: <Vorname>` dort einzutragen (ein Handgriff in Schritt 5, falls es der einzige ist).

## Schritt 5: Abschluss im Chat (höchstens 12 Zeilen)
- zuerst Warnungen, falls es welche gibt: Frist vor der Hauptfrist, knapper Zeitplan, inhaltlicher Stolperstein aus den Quellen, Konfliktkopien im Bestand, fehlende Programme für ein gewähltes Format (je ein Satz mit Fundstelle)
- ein Satz: Was steht jetzt (Ordner, je Ergebnis die erste Probe mit Umfang)
- die drei nächsten Termine mit Datum (externe Fristen zählen mit)
- **ein** Handgriff für den Nutzer, mit genauem Ort. Meist: „Leg alle Unterlagen, die du hast, in `rohquellen/eingang/` (Finder bzw. Explorer: <voller Pfad>) und sag dann ‚weiter‘.“
- bei „gemeinsam“ ein Satz für die anderen: „Für alle anderen steht in `START-HIER.md`, wo sie lesen und wohin sie liefern.“
- der Satz: „Ab jetzt reicht in jeder neuen Session in diesem Ordner: **weiter**.“

## Danach
Ab der nächsten Session lädt Claude die `CLAUDE.md` des Projekts automatisch. Sie enthält den Abschnitt „Führung“ (samt Regel, wann committet oder gesichert wird) und bei gemeinsamen Projekten „Gemeinsam arbeiten“ (Schreibsperre, Beiträge). Bei „weiter“ wird der „Nächste Schritt“ aus `overview.md` ausgeführt. Diese Skill wird dann nicht mehr gebraucht.

Wird die Skill in einem Ordner aufgerufen, der schon aufgesetzt ist (eigene `CLAUDE.md` mit gefülltem Projektnamen): nichts kopieren, nur prüfen, was aus Schritt 4 fehlt, und das nachholen. Kommt ein Ergebnis dazu (z. B. Folien zum fertigen Papier): Profil lesen, Schritt 4.10 für dieses Ergebnis.
