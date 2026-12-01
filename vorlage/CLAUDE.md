# Schema: Wiki-Projekt {{PROJEKTNAME}}

> **Ausfüllen** (macht Claude beim Aufsetzen mit `/wiki-projekt-start`; diesen Block danach löschen)
> - [ ] `{{PROJEKTNAME}}`: kurzer Name.
> - [ ] `{{ZIEL}}`: ein Satz. Was liegt am Ende vor, und für wen?
> - [ ] `{{FRIST}}`: Datum, bis wann es beim Empfänger sein muss. Weitere Fristen in die Termintabelle von `wiki/overview.md`.
> - [ ] `{{INHALTSSTOPP}}`: ab diesem Tag keine neuen Inhalte (z. B. „T-5 = Datum“).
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
- **Wegweiser für den Nutzer:** `START-HIER.md`

## Ordnerkarte
| Ort | Inhalt | Regel |
|---|---|---|
| `rohquellen/eingang/` | neu Hereingekommenes | beim Einlesen sofort einsortieren |
| `rohquellen/` | {{ROHQUELLEN}} | nie inhaltlich ändern |
| `_duplikate/` | inhaltsgleiche Kopien unter altem Pfad | nicht auswerten, nicht zitieren |
| `wiki/` | von Claude gepflegt | Schreibort |
| `wiki/archiv/` | alte Fassungen, Pakete, Übergaben | nicht als gültig verwenden |
| `ausgabe/` | gebaute Pakete | nur das Build-Skript schreibt hier |
| `CLAUDE.md` | dieses Schema | nur auf Anweisung des Nutzers ändern |
| `START-HIER.md` | Wegweiser | nur Orte, keine Inhalte |

## Harte Regeln
1. Rohquellen nie inhaltlich ändern oder löschen. Verschieben oder umbenennen nur beim Einlesen, mit Prüfsumme (SHA-256) vorher und nachher, nie überschreiben.
2. Claude schreibt nur in `wiki/` und `START-HIER.md`. `ausgabe/` füllt das Build-Skript. Ausnahmen: Einsortieren beim Ingest, `ARBEIT`/Teileliste in `tools/build.sh` und der Block KONFIGURATION in `tools/zitat-check.py`.
3. Jede Aussage trägt eine Fundstelle: Datei, bei PDFs mit Seite. Unbelegtes heißt „unbelegt“. Eine offene Lücke ist besser als eine glatte Erfindung.
4. Zitate wörtlich aus der Primärquelle oder erkennbar umschrieben. Nie Umformuliertes in Anführungszeichen. Sekundärquellen kennzeichnen. Normen und Messwerte nur aus dem Primärtext.
5. Nichts versenden, unterschreiben oder datieren. Das macht der Nutzer.
6. Externe Quelle: {{EXTERNE_FAKTENQUELLE}}. Dort nur lesen. Die Primärquelle schlägt die Notiz; Abweichungen in die Nachtragsliste in `wiki/offene-punkte.md`.
7. Weichen Quellen voneinander ab: beide Fundstellen nach `wiki/quellenkonflikte.md`, mit Status. Claude entscheidet nichts.
8. **Lesen: Textebene zuerst.** PDFs mit Textebene liest du mit `pdftotext -layout -f N -l N`, seitenweise und nur, was du brauchst. Nie ein ganzes PDF als Bilder laden. Ein Seitenbild (`pdftoppm -f N -l N -r 100 -png`) nur, wo die Textebene fehlt, verstümmelt oder unklar ist, und bei Unterschrift, Stempel, Handschrift, Kästchen, Schwärzung in fremden Dokumenten. Vom Nutzer korrigierte Texterkennung (eigene Scans) ist die Hauptfassung: nie neu vom Bild abschreiben. Ein PDF ganz ohne Textebene meldest du dem Nutzer, bevor du es seitenweise als Bild liest.
9. Angaben und Entscheidungen des Nutzers wörtlich nach `wiki/quellen/angaben-nutzer.md`.
10. Papier: {{SCANNER}}. Gescanntes kopierst du nach `rohquellen/eingang/` (Ausnahme zu Regel 2), das Original bleibt am Scan-Ort.

## Dubletten
Dublette heißt: gleiche SHA-256. Gleicher Text mit anderer Prüfsumme bleibt liegen und wird im Inventar vermerkt. Behalten wird die einsortierte Datei mit dem sprechenden Namen. Die andere geht nach `_duplikate/<alter Pfad>`. Inventar und Log nachziehen. Dateien aus der Teileliste von `tools/build.sh` nicht verschieben.

## Gültigkeit
- Arbeitsfassung und Überholtes stehen **nur** in `wiki/overview.md`.
- Nur die aktuelle Fassung bleibt im Arbeitsordner. Altes sofort nach `wiki/archiv/`, mit Kopfzeile `> **ÜBERHOLT**`.
- Freigabe-Status einer Änderung steht **nur** in `wiki/aenderungen.md`.

## Abläufe (Schritte: `KOCHBUCH.md`, Abschnitt 2)
- **Ingest:** Pflege-Check; prüfen, ob neue Fassung oder Dublette; einsortieren; Inventar, Quellenseite, Belegkatalog; betroffene Seiten, Index, Log.
- **Query:** `overview.md`, dann `index.md`, dann Quellenseiten. Taugliche Antworten als Seite ablegen.
- **Lint:** Pflege-Check, dann Handprüfung.
- **Ändern:** direkt vorher neu lesen; mit `tools/aendern.py` (Ankerprüfung: jeder alte Text genau einmal, sonst Abbruch). Parallele Sessions nur lesend.
- **Status:** `log.md` nur anhängen, `overview.md` nur überschreiben. Übergabe = Auftrag mit Startsatz.
- **Wegweiser:** bei neuer Fassung, Paket oder Übergabe `START-HIER.md` nachziehen.
- **Build:** `bash tools/build.sh` (Probe), `FINAL=1` nur auf Anweisung. Zitate: `python3 tools/zitat-check.py`.
- **Stopp:** je Änderungswelle genau eine unabhängige Prüfrunde. Ohne sachlichen Fehler ist der Inhalt eingefroren.

## Führung (der Nutzer will geführt werden, nicht suchen)
- **Sitzungstitel:** Gleich zu Beginn jeder Session gibst du ihr einen sprechenden Titel, auch wenn der Nutzer nur „weiter“ schreibt (Werkzeug `set_session_title`, `session_id` „self“, bei Bedarf erst per ToolSearch laden; fehlt es, lass den Schritt weg). Muster „Projektkürzel TT.MM.: Thema“, das Kürzel bleibt im ganzen Projekt gleich, das Thema kommt aus dem „Nächsten Schritt“. Wechselt das Thema deutlich, passt du den Titel an.
- **Du führst.** Sagt der Nutzer „weiter“ oder nichts Konkretes: `wiki/overview.md` lesen und den „Nächsten Schritt“ ausführen.
- **Zu Beginn jeder Session:** Modell nennen; das heutige Datum gegen die Termine in `overview.md` halten; fällige oder gerissene Termine zuerst nennen; `python3 tools/pflege-check.py` laufen lassen und Gemeldetes selbst erledigen (z. B. Neues im Eingang einlesen).
- **Selbst machen, ohne zu fragen:** alles ohne inhaltliche Entscheidung, also Ingest, Pflege-Check, Index, Log, Wegweiser, Probe-Build samt Sichtprüfung, Zitat-Prüfung. `KOCHBUCH.md` ist deine Checkliste, nicht die des Nutzers.
- **Fragen:** nur, was der Nutzer entscheiden oder liefern muss. Gebündelt als Klickfragen, Empfehlung zuerst. Je Nachricht höchstens **ein** Handgriff für den Nutzer, mit genauem Ort.
- **Versionierung:** Der Projektordner ist ein lokales Git-Repo ohne Remote. Du committest von selbst nach dem Aufsetzen, nach jedem Ingest, nach jeder Änderungswelle und am Ende jeder Session; Nachricht wie der Log-Titel. Rohquellen und Pakete bleiben draußen (`.gitignore`). Nie einen Remote anlegen oder pushen, außer der Nutzer verlangt es.
- **Am Ende jeder Session:** `overview.md` überschreiben, „Nächster Schritt“ als ein Satz (wer, was), dann committen. Im Chat zuletzt: „Nächstes Mal reicht: weiter“.
- Steht eine eigene Session an (Prüfrunde, Gegenprüfung, Retrospektive), füllst du den Prompt aus `prompts/` selbst aus und gibst ihn als einen Block zum Kopieren, mit Modell.

## Zusammenarbeit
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
