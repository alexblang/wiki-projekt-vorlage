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
**Einstieg jeder Session:** `wiki/overview.md`, dann `wiki/index.md`. Nennt `overview.md` eine Übergabe, gilt diese zuerst. Quellen über ihre Lesefassung in `lesefassung/` lesen, gezielt statt ganz (Regel 8).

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
| `lesefassung/` | maschinelle Textfassung jeder Quelle (auch Bestand, Mail-Anhänge, Archivinhalt); `INDEX.md` mit Umfang, Tokens, Problemen | nur `tools/lesefassung.py` schreibt hier; keine Fundstelle, zitiert wird das Original |
| `rohquellen/` | {{ROHQUELLEN}} | nie inhaltlich ändern |
| Bestand (siehe Eckdaten) | Dateien, die vor dem Aufsetzen da waren und bleiben, wo sie sind | wie Rohquellen; andere dürfen darin weiterarbeiten |
| `beitraege/<name>/` | Zulieferungen anderer Personen (Notizen, kommentierte Dateien) | nur die Person selbst legt hinein; Eingearbeitetes nach `erledigt/` |
| `formate/` | Profile je Ergebnisart, Gestaltungsvorlagen | Profil vor dem ersten Entwurf lesen |
| `_duplikate/` | inhaltsgleiche Kopien unter altem Pfad | nicht auswerten, nicht zitieren |
| `wiki/` | von Claude gepflegt | Schreibort |
| `wiki/archiv/` | alte Fassungen, Pakete, Übergaben | nicht als gültig verwenden |
| `dokumente/` | Office-Arbeitsfassungen (PowerPoint, Word), sobald ein Ergebnis übernommen ist | Nutzer und Team arbeiten direkt darin; Claude ändert nur über `tools/office.py` |
| `ausgabe/` | gebaute Pakete und Ergebnisse | nur das Build-Skript schreibt hier |
| `SCHREIBSPERRE.md` | wer gerade das Wiki ändern darf (nur gemeinsam) | nur `tools/sperre.py` ändert sie |
| `CLAUDE.md` | dieses Schema | nur auf Anweisung des Nutzers ändern |
| `START-HIER.md` | Wegweiser | nur Orte, keine Inhalte |

## Harte Regeln
1. Rohquellen und Bestand nie inhaltlich ändern oder löschen. Rohquellen verschieben oder umbenennen nur beim Einlesen, mit Prüfsumme (SHA-256) vorher und nachher, nie überschreiben. Bestand, der an Ort und Stelle bleibt, wird nie verschoben oder umbenannt.
2. Claude schreibt nur in `wiki/` und `START-HIER.md`. `ausgabe/` füllt das Build-Skript, `lesefassung/` das Werkzeug `tools/lesefassung.py`. Ausnahmen: Einsortieren beim Ingest, die Blöcke KONFIGURATION in `tools/build.py`, `tools/folien.py` (Layout-Zuordnung der Mastervorlage), `tools/zitat-check.py` und (nur `BESTAND`) `tools/pflege-check.py`, Gestaltungsvorlagen nach `formate/vorlagen/` kopieren und dort mit `tools/folien.py --katalog` analysieren, Office-Arbeitsfassungen in `dokumente/` nur über `tools/office.py` (Abschnitt „Office-Arbeitsfassungen“), eingearbeitete Beiträge nach `beitraege/<name>/erledigt/` verschieben, `SCHREIBSPERRE.md` über `tools/sperre.py`.
3. Jede Aussage trägt eine Fundstelle: Datei, bei PDFs mit Seite, bei PowerPoint mit Folie, bei Excel mit Blatt, bei Mails mit Datum und Absender. Unbelegtes heißt „unbelegt“. Eine offene Lücke ist besser als eine glatte Erfindung. Setzungen und Ideen des Nutzers sind Angaben des Nutzers (Regel 9) und stehen auch so im Text; Beiträge anderer tragen „Beitrag Name, Datum“.
4. Zitate wörtlich aus der Primärquelle oder erkennbar umschrieben. Nie Umformuliertes in Anführungszeichen. Sekundärquellen kennzeichnen. Normen und Messwerte nur aus dem Primärtext.
5. Nichts versenden, unterschreiben oder datieren. Das macht der Nutzer.
6. Externe Quelle: {{EXTERNE_FAKTENQUELLE}}. Dort nur lesen. Die Primärquelle schlägt die Notiz; Abweichungen in die Nachtragsliste in `wiki/offene-punkte.md`.
7. Weichen Quellen voneinander ab: beide Fundstellen nach `wiki/quellenkonflikte.md`, mit Status. Claude entscheidet nichts.
8. **Lesen: Lesefassung zuerst, und nur, was du brauchst.** Jede Quelle (PDF, Word, PowerPoint, Excel, Mail samt Anhängen, ZIP, Ordner, alte Formate) hat eine maschinelle Lesefassung in `lesefassung/`; sie entsteht ohne Tokens mit `python3 tools/lesefassung.py`. Reihenfolge: `lesefassung/INDEX.md` (Art, Umfang, geschätzte Tokens, Probleme), dann der Kopf der Lesefassung, dann `grep -n` nach dem Gesuchten und nur die passenden Abschnitte (`## Seite N`, `## Folie N`, `## Blatt …`, `### Zitierter Verlauf` bei Mails). Lesefassungen über etwa 5.000 Tokens liest du nie ganz. Office-Dateien und Mails nie roh oder als Bild öffnen. Ein Seitenbild (`pdftoppm -f N -l N -r 100 -png`) nur, wo der Index „ohne Textebene“ oder „Texterkennung“ meldet, wo der Text verstümmelt oder unklar ist, und bei Unterschrift, Stempel, Handschrift, Kästchen, Schwärzung. Nie ein ganzes PDF als Bilder laden. Texterkennung ist unsicher: Zitate daraus am Seitenbild prüfen. Vom Nutzer korrigierte Texterkennung (eigene Scans) ist die Hauptfassung: nie neu vom Bild abschreiben. Probleme aus dem Index (verschlüsselt, Postfachdatei, Scan ohne Texterkennung, beschädigt) meldest du dem Nutzer, bevor du teuer am Original liest. Die Lesefassung ist keine Fundstelle: Zitiert wird das Original mit Seite, Folie oder Blatt.
9. Angaben und Entscheidungen des Nutzers wörtlich nach `wiki/quellen/angaben-nutzer.md`.
10. Papier: {{SCANNER}}. Gescanntes kopierst du nach `rohquellen/eingang/` (Ausnahme zu Regel 2), das Original bleibt am Scan-Ort.

## Dubletten
Dublette heißt: gleiche SHA-256. Gleicher Text mit anderer Prüfsumme bleibt liegen und wird im Inventar vermerkt. Behalten wird die einsortierte Datei mit dem sprechenden Namen. Die andere geht nach `_duplikate/<alter Pfad>`. Inventar und Log nachziehen. Dateien aus der Teileliste von `tools/build.py` nicht verschieben. Im Bestand wird nichts verschoben: Die Dublette bekommt im Inventar die Notiz „Duplikat von …“ und wird nicht ausgewertet.

## Gültigkeit
- Arbeitsfassung und Überholtes stehen **nur** in `wiki/overview.md`. Bei mehreren Ergebnissen je eine Zeile `**Arbeitsfassung (name):**`, `name` wie in `ERGEBNISSE` in `tools/build.py`.
- Jedes Ergebnis beginnt als Markdown in `wiki/` (`formate/LIESMICH.md`). Präsentation und Dokument können danach zur Office-Datei in `dokumente/` werden; ab dann gilt nur noch diese (Abschnitt „Office-Arbeitsfassungen“). Es gibt nie zwei gültige Fassungen nebeneinander.
- Nur die aktuelle Fassung bleibt im Arbeitsordner. Altes sofort nach `wiki/archiv/`, mit Kopfzeile `> **ÜBERHOLT**`.
- Freigabe-Status einer Änderung steht **nur** in `wiki/aenderungen.md`.

## Office-Arbeitsfassungen (PowerPoint, Word)
Der Nutzer arbeitet oft selbst in der PowerPoint oder im Word-Dokument, im Team auch gleichzeitig mit anderen (Microsoft 365, OneDrive oder SharePoint). Dann ist die Office-Datei die Arbeitsfassung, nicht mehr das Markdown. Das Wiki bleibt die Wissensbasis (Quellen, Belege, Entscheidungen); die Office-Datei ist das Produkt.
- **Umstellen:** Will der Nutzer in der Datei weiterarbeiten, oder meldet der Build „von Hand geändert“, fragst du einmal: „Soll ab jetzt die Office-Datei gelten?“ (Empfehlung: ja). Dann `python3 tools/office.py uebernehmen NAME` (frisch gebaut) oder `--aus ausgabe/NAME-probe.pptx` (die von Hand geänderte Datei, der Probe-Stempel wird entfernt). Das Werkzeug legt `dokumente/NAME.pptx|.docx` an, stellt `tools/build.py` um (nur noch PDF), friert das Markdown ein und trägt die Arbeitsfassung in `overview.md` und das Log ein. Zurück zu Markdown geht nur auf ausdrücklichen Wunsch.
- **Lesen:** Vor jeder Aussage über den Inhalt und vor jeder Änderung `python3 tools/office.py text DATEI`, jedes Mal frisch. Andere arbeiten darin; dein letzter Stand kann veraltet sein. Die Ansicht zeigt Stellen-Nummern (Word: Absatz, PowerPoint: Folie) und offene Vorschläge als `[-alt-][+neu+]`.
- **Ändern nur über `tools/office.py`:** `ersetzen` (kleinste Stelle, Text wörtlich aus der Leseansicht), `einfuegen` und `loeschen` (Word: Absatz), `folie` (neue Folie, wo möglich als Kopie einer Beispielfolie der Vorlage: `<!-- muster: N -->`, Markdown wie in `formate/praesentation.md`), `notiz`, `loeschen` (PowerPoint: Folie). Immer mit `--grund`, darin die Fundstelle. In Word erscheint jede Änderung als nachverfolgte Änderung von „Claude“, die der Nutzer annimmt oder ablehnt. PowerPoint kennt das nicht: Das Werkzeug sichert vorher außerhalb des Ordners, und jede Änderung steht in `wiki/aenderungen.md`. Rückgängig: `office.py zurueck DATEI`.
- **Nicht selbst basteln:** Layout, Formen, Diagramme, Farben, Animationen, Formatierung. Dafür beschreibst du dem Nutzer den Handgriff in PowerPoint oder Word (ein Handgriff je Nachricht, mit genauem Ort).
- **Schreiben nur, wenn niemand drin ist:** `office.py` prüft vor jedem Schreiben selbst und bricht ab, wenn die Datei auf diesem Rechner offen ist (Sperrdatei `~$…`), wenn seit deinem letzten Lesen jemand gespeichert hat, oder wenn im gemeinsamen Projekt die Schreibsperre fehlt. **Nicht erkennbar** ist, ob gerade jemand im Browser oder auf einem anderen Rechner in der Datei arbeitet. Deshalb gilt: Steht die Datei in `wiki/team.md` als „gemeinsam bearbeitet“, fragst du vor der ersten Änderung einer Session: „Ist gerade jemand in der Datei? (In Office oben rechts zu sehen.)“ Ja oder unklar: mit `--ziel beitraege/claude/NAME_vorschlag.docx` in eine Kopie schreiben; der Nutzer übernimmt sie in Word mit Überprüfen, Vergleichen, Kombinieren, bei PowerPoint von Hand.
- **Auf diesem Rechner offen:** Bitte den Nutzer, die Datei kurz zu schließen, oder schreib mit `--ziel` in eine Kopie. Nie in eine geöffnete Datei schreiben.
- **Verschlüsselte Dateien** (Vertraulichkeitsbezeichnung mit Verschlüsselung): `office.py` kann sie nicht öffnen und sagt das. Dann arbeitet der Nutzer in Office, du lieferst Text zum Einfügen.
- **PDF:** `python3 tools/build.py --nur NAME` erzeugt es aus der Office-Datei (Windows über PowerPoint oder Word, sonst LibreOffice; maßgeblich ist das PDF aus Office). Ungespeicherte Änderungen fehlen darin; der Build warnt, wenn die Datei offen ist.

## Abläufe (Schritte: `KOCHBUCH.md`, Abschnitt 2)
- **Ingest:** Pflege-Check; `python3 tools/lesefassung.py` (auch der Eingang); prüfen, ob neue Fassung oder Dublette; einsortieren (danach Lesefassungen nachziehen, Texterkennung wird nicht wiederholt); Inventar, Quellenseite aus der Lesefassung, Belegkatalog; betroffene Seiten, Index, Log.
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
- **Menschen ohne Claude** lesen `START-HIER.md` und die Probe-Ergebnisse in `ausgabe/`, legen Unterlagen in `rohquellen/eingang/` und Rückmeldungen (Notiz, kommentiertes PDF oder Word) in `beitraege/<name>/`. In Office-Arbeitsfassungen (`dokumente/`) arbeiten sie direkt mit, auch gleichzeitig; die Schreibsperre gilt dafür nicht, sie regelt nur das Wiki und deine Änderungen.
- **Konfliktkopien** (Pflege-Check „Sync-Konfliktkopie“): beide Fassungen vergleichen, Unterschiede dem Nutzer zeigen, nichts selbst verwerfen. Danach bleibt eine Fassung; die andere nach `wiki/archiv/`.
- **Offene Office-Dateien** (`~$…`): Die Datei nicht gleichzeitig ändern oder verschieben.
- **Von Hand geänderte Ergebnisse:** Ändert jemand eine Datei in `ausgabe/`, lässt der Build sie unberührt und warnt. Dann fragst du, ob ab jetzt diese Datei gelten soll (Abschnitt „Office-Arbeitsfassungen“).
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
