# Schema: Wiki-Projekt {{PROJEKTNAME}}

> **Ausfüllen** (macht Claude beim Aufsetzen mit `/wiki-projekt-start`; diesen Block danach löschen)
> - [ ] `{{PROJEKTNAME}}`: kurzer Name.
> - [ ] `{{ZIEL}}`: ein Satz. Was liegt am Ende vor, und für wen?
> - [ ] `{{FRIST}}`: Datum, bis wann es beim Empfänger sein muss, oder „keine feste Frist, Zieltermin JJJJ-MM-TT“. Weitere Fristen in die Termintabelle von `wiki/overview.md`.
> - [ ] `{{INHALTSSTOPP}}`: ab diesem Tag keine neuen Inhalte (z. B. „T-5 = Datum“); ohne Frist „entfällt“.
> - [ ] `{{ERGEBNISSE}}`: je Ergebnis Name, Profil aus `formate/` und Ausgaben, z. B. „strategie (dokument: PDF, Word), folien (praesentation: PowerPoint, PDF)“.
> - [ ] `{{ZUSAMMENARBEIT}}`: „allein“ oder „gemeinsam (Cloud-Ordner|Netzlaufwerk), Personen in `wiki/team.md`“. Das erste Wort liest der Pflege-Check.
> - [ ] `{{BESTAND}}`: „keiner“, „einsortiert nach `rohquellen/`“ oder „bleibt an Ort und Stelle: <Ordner>“ (dann auch `BESTAND` in `tools/pflege-check.py`).
> - [ ] `{{VERSANDWEG}}`: Weg und Grenzen (Dateigröße, Dateizahl, Format, Anmeldung). Mit Testdatei prüfen.
> - [ ] `{{ROHQUELLEN}}`: Unterordner unter `rohquellen/` nach Herkunft, je mit einem Halbsatz.
> - [ ] `{{EXTERNE_FAKTENQUELLE}}`: System außerhalb des Ordners, das als Quelle zählt, oder „keine“.
> - [ ] `{{SCANNER}}`: Weg für Papier, z. B. „Skill `/scan`, Ergebnis im Scan-Ordner“, oder „keiner“. Steht der Weg in `~/.config/wiki-projekt/umfeld.md`, gilt er.
> - [ ] Prüfen: `python3 tools/pflege-check.py` meldet keine offenen `{{…}}` mehr.
>
> Hier steht nur Dauerhaftes. **Was gerade gilt, steht in `wiki/overview.md`.** Das darf Claude pflegen.

## Zweck
Ziel: {{ZIEL}}
**Einstieg jeder Session:** `wiki/overview.md`, dann `wiki/index.md`. Nennt `overview.md` eine Übergabe, gilt diese zuerst. Originale nur gezielt seitenweise lesen.

## Eckdaten
- **Frist:** {{FRIST}}
- **Inhaltsstopp:** {{INHALTSSTOPP}}
- **Versandweg und Grenzen:** {{VERSANDWEG}}
- **Ergebnisse:** {{ERGEBNISSE}}
- **Zusammenarbeit:** {{ZUSAMMENARBEIT}}
- **Bestand:** {{BESTAND}}
- **Wegweiser für den Nutzer:** `START-HIER.md`

## Ordnerkarte
| Ort | Inhalt | Regel |
|---|---|---|
| `rohquellen/eingang/` | neu Hereingekommenes | beim Einlesen sofort einsortieren |
| `rohquellen/` | {{ROHQUELLEN}} | nie inhaltlich ändern |
| Bestand (siehe Eckdaten) | Dateien, die vor dem Aufsetzen da waren und bleiben, wo sie sind | wie Rohquellen; andere dürfen darin weiterarbeiten |
| `beitraege/<name>/` | Zulieferungen anderer Personen (Notizen, kommentierte Dateien) | nur die Person selbst legt hinein; Eingearbeitetes nach `erledigt/` |
| `formate/` | Profile je Ergebnisart, Gestaltungsvorlagen | Profil vor dem ersten Entwurf lesen |
| `_duplikate/` | inhaltsgleiche Kopien unter altem Pfad | nicht auswerten, nicht zitieren |
| `wiki/` | von Claude gepflegt | Schreibort |
| `wiki/archiv/` | alte Fassungen, Pakete, Übergaben | nicht als gültig verwenden |
| `ausgabe/` | gebaute Pakete und Ergebnisse | nur das Build-Skript schreibt hier |
| `SCHREIBSPERRE.md` | wer gerade das Wiki ändern darf (nur gemeinsam) | nur `tools/sperre.py` ändert sie |
| `CLAUDE.md` | dieses Schema | nur auf Anweisung des Nutzers ändern |
| `START-HIER.md` | Wegweiser | nur Orte, keine Inhalte |

## Harte Regeln
1. Rohquellen und Bestand nie inhaltlich ändern oder löschen. Rohquellen verschieben oder umbenennen nur beim Einlesen, mit Prüfsumme (SHA-256) vorher und nachher, nie überschreiben. Bestand, der an Ort und Stelle bleibt, wird nie verschoben oder umbenannt.
2. Claude schreibt nur in `wiki/` und `START-HIER.md`. `ausgabe/` füllt das Build-Skript. Ausnahmen: Einsortieren beim Ingest, die Blöcke KONFIGURATION in `tools/build.py`, `tools/folien.py` (Layout-Zuordnung der Mastervorlage), `tools/zitat-check.py` und (nur `BESTAND`) `tools/pflege-check.py`, Gestaltungsvorlagen nach `formate/vorlagen/` kopieren, eingearbeitete Beiträge nach `beitraege/<name>/erledigt/` verschieben, `SCHREIBSPERRE.md` über `tools/sperre.py`.
3. Jede Aussage trägt eine Fundstelle: Datei, bei PDFs mit Seite. Unbelegtes heißt „unbelegt“. Eine offene Lücke ist besser als eine glatte Erfindung. Setzungen und Ideen des Nutzers sind Angaben des Nutzers (Regel 9) und stehen auch so im Text; Beiträge anderer tragen „Beitrag Name, Datum“.
4. Zitate wörtlich aus der Primärquelle oder erkennbar umschrieben. Nie Umformuliertes in Anführungszeichen. Sekundärquellen kennzeichnen. Normen und Messwerte nur aus dem Primärtext.
5. Nichts versenden, unterschreiben oder datieren. Das macht der Nutzer.
6. Externe Quelle: {{EXTERNE_FAKTENQUELLE}}. Dort nur lesen. Die Primärquelle schlägt die Notiz; Abweichungen in die Nachtragsliste in `wiki/offene-punkte.md`.
7. Weichen Quellen voneinander ab: beide Fundstellen nach `wiki/quellenkonflikte.md`, mit Status. Claude entscheidet nichts.
8. **Lesen: Textebene zuerst.** PDFs mit Textebene liest du mit `pdftotext -layout -f N -l N`, seitenweise und nur, was du brauchst. Nie ein ganzes PDF als Bilder laden. Ein Seitenbild (`pdftoppm -f N -l N -r 100 -png`) nur, wo die Textebene fehlt, verstümmelt oder unklar ist, und bei Unterschrift, Stempel, Handschrift, Kästchen, Schwärzung in fremden Dokumenten. Vom Nutzer korrigierte Texterkennung (eigene Scans) ist die Hauptfassung: nie neu vom Bild abschreiben. Ein PDF ganz ohne Textebene meldest du dem Nutzer, bevor du es seitenweise als Bild liest.
9. Angaben und Entscheidungen des Nutzers wörtlich nach `wiki/quellen/angaben-nutzer.md`.
10. Papier: {{SCANNER}}. Gescanntes kopierst du nach `rohquellen/eingang/` (Ausnahme zu Regel 2), das Original bleibt am Scan-Ort.

## Dubletten
Dublette heißt: gleiche SHA-256. Gleicher Text mit anderer Prüfsumme bleibt liegen und wird im Inventar vermerkt. Behalten wird die einsortierte Datei mit dem sprechenden Namen. Die andere geht nach `_duplikate/<alter Pfad>`. Inventar und Log nachziehen. Dateien aus der Teileliste von `tools/build.py` nicht verschieben. Im Bestand wird nichts verschoben: Die Dublette bekommt im Inventar die Notiz „Duplikat von …“ und wird nicht ausgewertet.

## Gültigkeit
- Arbeitsfassung und Überholtes stehen **nur** in `wiki/overview.md`. Bei mehreren Ergebnissen je eine Zeile `**Arbeitsfassung (name):**`, `name` wie in `ERGEBNISSE` in `tools/build.py`.
- Die Arbeitsfassung ist immer Markdown in `wiki/`, egal welches Format am Ende entsteht (`formate/LIESMICH.md`). Wird ein Ergebnis danach von Hand in Word, PowerPoint oder Excel weitergeführt, steht in `overview.md`, dass ab jetzt diese Datei gilt.
- Nur die aktuelle Fassung bleibt im Arbeitsordner. Altes sofort nach `wiki/archiv/`, mit Kopfzeile `> **ÜBERHOLT**`.
- Freigabe-Status einer Änderung steht **nur** in `wiki/aenderungen.md`.

## Abläufe (Schritte: `KOCHBUCH.md`, Abschnitt 2)
- **Ingest:** Pflege-Check; prüfen, ob neue Fassung oder Dublette; einsortieren; Inventar, Quellenseite, Belegkatalog; betroffene Seiten, Index, Log.
- **Query:** `overview.md`, dann `index.md`, dann Quellenseiten. Taugliche Antworten als Seite ablegen.
- **Lint:** Pflege-Check, dann Handprüfung.
- **Ändern:** direkt vorher neu lesen; mit `tools/aendern.py` (Ankerprüfung: jeder alte Text genau einmal, sonst Abbruch). Parallele Sessions nur lesend; im gemeinsamen Projekt schreibt nur, wer die Schreibsperre hat.
- **Status:** `log.md` nur anhängen, `overview.md` nur überschreiben. Übergabe = Auftrag mit Startsatz.
- **Wegweiser:** bei neuer Fassung, Paket oder Übergabe `START-HIER.md` nachziehen.
- **Build:** `python3 tools/build.py` (Probe aller Ergebnisse), `--final` nur auf Anweisung, `--nur NAME` für ein Ergebnis. Jedes Ergebnis vor dem Zeigen ansehen (PDF-Seiten als Bild, Folien, Tabelle, Videoausschnitt). Zitate: `python3 tools/zitat-check.py`.
- **Windows:** `python` statt `python3`, Pfade mit `\`. Was auf dem Rechner geht: `python3 tools/umgebung.py`.
- **Stopp:** je Änderungswelle genau eine unabhängige Prüfrunde. Ohne sachlichen Fehler ist der Inhalt eingefroren.

## Führung (der Nutzer will geführt werden, nicht suchen)
- **Sitzungstitel:** Gleich zu Beginn jeder Session gibst du ihr einen sprechenden Titel, auch wenn der Nutzer nur „weiter“ schreibt (Werkzeug `set_session_title`, `session_id` „self“, bei Bedarf erst per ToolSearch laden; fehlt es, lass den Schritt weg). Muster „Projektkürzel TT.MM.: Thema“, das Kürzel bleibt im ganzen Projekt gleich, das Thema kommt aus dem „Nächsten Schritt“. Wechselt das Thema deutlich, passt du den Titel an.
- **Du führst.** Sagt der Nutzer „weiter“ oder nichts Konkretes: `wiki/overview.md` lesen und den „Nächsten Schritt“ ausführen.
- **Zu Beginn jeder Session:** Modell nennen; im gemeinsamen Projekt die Schreibsperre klären (Abschnitt „Gemeinsam arbeiten“); das heutige Datum gegen die Termine in `overview.md` halten; fällige oder gerissene Termine zuerst nennen; `python3 tools/pflege-check.py` laufen lassen und Gemeldetes selbst erledigen (z. B. Neues im Eingang einlesen, Beiträge einarbeiten).
- **Selbst machen, ohne zu fragen:** alles ohne inhaltliche Entscheidung, also Ingest, Pflege-Check, Index, Log, Wegweiser, Probe-Build samt Sichtprüfung, Zitat-Prüfung. `KOCHBUCH.md` ist deine Checkliste, nicht die des Nutzers.
- **Fragen:** nur, was der Nutzer entscheiden oder liefern muss. Gebündelt als Klickfragen, Empfehlung zuerst. Je Nachricht höchstens **ein** Handgriff für den Nutzer, mit genauem Ort.
- **Versionierung:** Bei „allein“ ist der Projektordner ein lokales Git-Repo ohne Remote. Du committest von selbst nach dem Aufsetzen, nach jedem Ingest, nach jeder Änderungswelle und am Ende jeder Session; Nachricht wie der Log-Titel. Rohquellen und Pakete bleiben draußen (`.gitignore`). Nie einen Remote anlegen oder pushen, außer der Nutzer verlangt es. Bei „gemeinsam“ gibt es kein Git im Ordner; an denselben Stellen läuft `python3 tools/sicherung.py`.
- **Am Ende jeder Session:** `overview.md` überschreiben, „Nächster Schritt“ als ein Satz (wer, was), dann committen oder sichern, im gemeinsamen Projekt danach die Sperre abgeben. Im Chat zuletzt: „Nächstes Mal reicht: weiter“.
- Steht eine eigene Session an (Prüfrunde, Gegenprüfung, Retrospektive), füllst du den Prompt aus `prompts/` selbst aus und gibst ihn als einen Block zum Kopieren, mit Modell.

## Gemeinsam arbeiten (nur bei „Zusammenarbeit: gemeinsam“)
Grundsatz: **ein Schreiber, viele Zulieferer.** Wer die Schreibsperre hat, ändert das Wiki. Alle anderen lesen und liefern zu. Personen und Rollen stehen in `wiki/team.md`.
- **Wer bin ich:** Name laut Umfeld-Datei (`Name: …`) oder Umgebungsvariable `WIKI_NAME`. Fehlt beides, einmal fragen und `--name` mitgeben.
- **Session-Beginn:** `python3 tools/sperre.py status`. Frei oder abgelaufen: `python3 tools/sperre.py nehmen` und normal arbeiten. Belegt: dem Nutzer sagen, wer bis wann schreibt; dann nur lesen und das Ergebnis der Session als Beitrag nach `beitraege/<eigener name>/JJJJ-MM-TT_thema.md` schreiben (Fundstellen wie im Wiki). Sonst nichts ändern.
- **Vor jedem Schreiben** (Änderungswelle, Ingest, Build, Sicherung): `python3 tools/sperre.py pruefen`. Exit 0 heißt weiter (verlängert bei Bedarf selbst), sonst nichts schreiben und dem Nutzer sagen, wer die Sperre hat. Auch `tools/build.py` läuft nur mit Sperre, sonst überschreiben sich zwei Builds in `ausgabe/`.
- **Beiträge einarbeiten** (nur mit Sperre, bei jedem Pflege-Check-Befund „Beitrag nicht eingearbeitet“): Unterlagen per Ingest nach `rohquellen/`, Inhalte ins Wiki mit Fundstelle „Beitrag Name, Datum“, Entscheidungen anderer nicht übernehmen, sondern als Frage an den Nutzer. Danach die Datei nach `beitraege/<name>/erledigt/` und eine Zeile ins Log.
- **Menschen ohne Claude** lesen `START-HIER.md` und die Probe-Ergebnisse in `ausgabe/`, legen Unterlagen in `rohquellen/eingang/` und Rückmeldungen (Notiz, kommentiertes PDF oder Word) in `beitraege/<name>/`.
- **Konfliktkopien** (Pflege-Check „Sync-Konfliktkopie“): beide Fassungen vergleichen, Unterschiede dem Nutzer zeigen, nichts selbst verwerfen. Danach bleibt eine Fassung; die andere nach `wiki/archiv/`.
- **Offene Office-Dateien** (`~$…`): Die Datei nicht gleichzeitig ändern oder verschieben.
- **Von Hand geänderte Ergebnisse:** Ändert jemand eine Datei in `ausgabe/` (z. B. Folien in PowerPoint), rettet der Build sie nach `beitraege/aus-ausgabe/`, statt sie zu überschreiben. Die Änderungen arbeitest du wie einen Beitrag in die Arbeitsfassung ein. Soll ab jetzt die Office-Datei gelten, entscheidet der Nutzer (siehe Gültigkeit).
- **Bestand im gemeinsamen Ordner:** Andere arbeiten darin weiter. „Bestand geändert“ heißt neu lesen, nicht Alarm.
- **Session-Ende:** Sicherung, dann `python3 tools/sperre.py abgeben`.

## Zusammenarbeit mit dem Nutzer
- Entscheidungen als Ankreuzliste: „Jetzt / Problem / Neu“, Stelle wörtlich, eine begründete Empfehlung.
- Halte offen dagegen, beim Zeitplan so klar wie beim Inhalt: Fehlende Puffer einfordern, bevor du einem Plan zustimmst.
- Bremse bei Zusatzarbeit ohne Nutzen und bei Umbauten oder Neuem kurz vor der Frist. Entschiedenes nicht erneut aufrollen, außer bei neuem Beleg oder sachlichem Fehler: dann einmal melden, mit Fundstelle.
- Übernimmt der Nutzer deine Empfehlung („wie empfohlen“), gilt sie als ungeprüft und gehört in die nächste unabhängige Prüfrunde.
- Einwände nennst du, bevor du anfängst, nicht erst im Bericht.
- Ungefragt: Sicherheit und Quelle heikler Aussagen; fehlende Zugriffe mit Links.
- Nach Feedback: „eingebaut / nicht eingebaut, warum“, samt mitgezogener Stellen.
- Nichts bestätigen („passt“, „brauchst du nicht“), was du nicht selbst angesehen oder belegt hast. Vor dem Zeigen am Bild prüfen.
- Befunde gebündelt, nach Gewicht, mit dem Satz, ob Ernstes offen ist. Lücken sofort schließen oder streichen.
- Nach außen professionell, auch Dateinamen und Metadaten (`JJJJ-MM-TT_Dokumentart_Thema_Name`). Fundstellen im Entwurf nie als Dateipfad, sondern als Kurzname oder „Anlage N, S. k“ (in `tools/zitat-check.py` eintragen). Keine Arbeitsvermerke in Dokumenten für Nutzer oder Dritte.
- Unbeaufsichtigt: nicht anhalten, inhaltlich nichts entscheiden, Ergebnis bauen, offene Punkte listen.
- Keine Wochentage: „T-3“ oder „sobald X vorliegt“.
- **Schreibstil** nach `tools/STIL.md`: keine Gedankenstriche als Einschub, keine Mittelpunkte „·“, keine Pfeile, keine KI-Floskeln. Gilt für Wiki, Entwürfe und Chat. Vor dem Zeigen `python3 tools/stil-check.py`.
- Projekt-Memory nur für Regeln und Vorlieben, nie für den Stand.

## Modelle und Log
- Zu Beginn das laufende Modell prüfen.
- Günstig: Inventur, Suche. Mittel: Ingest, Belegprüfung am Bild. Teuer: nur Abwägung (Fachfragen, Strategie, kritische Lesart des Empfängers). Beispiele Stand 11/2026: Haiku, Sonnet, Opus.
- Subagenten-Befunde stichprobenweise an der Quelle prüfen, bevor sie beim Nutzer landen.
- `wiki/log.md`: nur anhängen, knapp (Datei, Prüfsumme, Entscheidung im Wortlaut): `## [JJJJ-MM-TT] ingest|query|lint | Titel (Modell)`
