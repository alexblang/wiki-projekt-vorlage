# Plan: Weiterentwicklung der Vorlage (12/2026)

**Darum geht's:** Die Vorlage soll drei Dinge zusätzlich können. Erstens Ordner übernehmen, in denen schon Dateien liegen. Zweitens mehrere Menschen gleichzeitig im selben Ordner arbeiten lassen. Drittens am Ende neben dem PDF-Schreiben auch Präsentation, Strategiepapier, Tabelle, Video oder etwas liefern, das heute noch niemand kennt.

## Ausgangslage (Stand vor diesem Plan)
- Die Skill rechnet mit einem leeren oder fast leeren Ordner und sortiert vorhandene Dateien nach `rohquellen/` um.
- Parallele Sessions dürfen nur lesen (Regel C5). Versioniert wird mit einem lokalen Git-Repo im Projektordner.
- Der Build kann Markdown und Scans zu einem PDF-Paket bauen, der Markdown-Teil nur unter macOS (Swift und WebKit).
- Quellen und Frist sind Pflicht; ohne sie passen Terminplan und Zitat-Prüfung nicht.

## Deine Antworten (03.12.2026)
| Frage | Antwort |
|---|---|
| Was liegt in gefüllten Ordnern? | lose Unterlagen, eigene angefangene Arbeit |
| Darf Claude umsortieren? | je Ordner fragen |
| Wer arbeitet mit? | andere mit Claude, andere ohne Claude |
| Wo liegt der gemeinsame Ordner? | Cloud-Ordner (OneDrive, SharePoint und ähnliche), Netzlaufwerk |
| Welche Ergebnisse? | Präsentation, Strategie oder Konzept, Video, Tabelle, und Dinge, an die heute noch keiner denkt |
| Video heißt? | beides: Drehbuch-Paket als Standard, Rohvideo auf Wunsch |
| Rechner? | macOS und Windows |
| Projekte ohne Quellen oder Frist? | ja, beides optional |

## Baustein 1: Ordner mit Bestand

**Ziel:** Ein Ordner mit Dateien wird genauso sauber aufgesetzt wie ein leerer, ohne dass etwas verloren geht oder andere ihre Dateien nicht mehr finden.

1. **Bestandsaufnahme ohne Änderung.** Neues Werkzeug `tools/bestand.py` listet alles, was vor dem Aufsetzen im Ordner liegt: Pfad, Größe, Art, Prüfsumme, Vorschlag „Unterlage“ oder „eigene Arbeit“. Es meldet Auffälliges: ausgelagerte Cloud-Dateien, Sync-Konfliktkopien, Office-Sperrdateien (`~$…`), fremde `CLAUDE.md`, `.git` in einem Sync-Ordner. Es schreibt nichts.
2. **Klickfrage je Ordner:** „Bestand bleibt, wo er liegt“ oder „einsortieren wie bisher“. Empfehlung:
   - Bestand bleibt, sobald der Ordner gemeinsam genutzt wird oder Unterordner hat, die jemand kennt.
   - Einsortieren, wenn du allein bist und die Dateien lose obenauf liegen.
3. **Modus „Bestand bleibt“:** Das Gerüst (`CLAUDE.md`, `wiki/`, `tools/` …) legt sich daneben, nichts wird überschrieben. Die vorhandenen Ordner gelten als Rohquellen an Ort und Stelle: Sie stehen in `BESTAND` im Pflege-Check, das Inventar nennt ihren echten Pfad. Neues kommt weiter über `rohquellen/eingang/`.
   - Ändert jemand eine Bestandsdatei später (im gemeinsamen Ordner normal), meldet der Pflege-Check „Bestand geändert, neu einlesen“ statt Alarm.
4. **Eigene Arbeit** (Entwurf als Word, Folien, Notizen): Klickfrage je Datei, ob sie **Ausgangsfassung** wird. Dann wandelt Claude sie in Markdown (`wiki/<name>.md`, mit Herkunftszeile), das Original bleibt unverändert als Quelle liegen. Sonst ist sie nur Quelle.
5. **Ordner mit eigener `CLAUDE.md`**, die kein Wiki-Projekt ist: Stopp und Frage, wie heute.

## Baustein 2: Mehrere Menschen im selben Ordner

### Die Optionen
| Option | So geht's | Stärke | Schwäche |
|---|---|---|---|
| A. Ohne Regeln | alle arbeiten im geteilten Ordner | nichts einzurichten | Zwei Claude-Sessions schreiben dieselbe Seite. Der Sync macht Konfliktkopien, Log und Übersicht laufen auseinander. |
| B. Ein Schreiber, viele Zulieferer | Wer das Wiki ändert, hält eine Schreibsperre. Alle anderen liefern in eigene Ordner zu. | passt zu Cloud-Ordner und Netzlaufwerk, keine Git-Kenntnisse nötig, auch Menschen ohne Claude machen mit | Es schreibt immer nur einer. Die Sperre ist eine Absprache, kein technisches Schloss (Sync dauert Sekunden bis Minuten). |
| C. Git mit gemeinsamem Remote | jeder hat eine lokale Kopie, Abgleich über ein privates Repo | beste Auflösung von Konflikten, volle Geschichte | Git-Kenntnisse für alle, Rohquellen gehören nicht ins Repo und brauchen trotzdem einen zweiten Ort; Menschen ohne Claude schwer einzubinden. Passt nicht zu deiner Antwort „Cloud-Ordner, Netzlaufwerk“. |
| D. Aufteilen nach Teilen | jede Person führt einen eigenen Teil-Entwurf, einer fügt zusammen | wenig Reibung bei klar getrennten Teilen | Zusammenführen ist Handarbeit; ohne Regel für das gemeinsame Wiki entsteht trotzdem A. |

### Empfehlung: B, bei Bedarf mit D kombiniert
**Tragende Annahme:** Der Sync liefert Änderungen binnen Minuten, und die Beteiligten halten sich an die Sperre. **Kippt sie** (zwei nehmen die Sperre fast gleichzeitig, oder jemand arbeitet offline), entstehen Konfliktkopien. Dagegen meldet der Pflege-Check jede Konfliktkopie, und die Sicherung erlaubt den Schritt zurück.

So sieht es aus:
1. **Modus im Schema:** `CLAUDE.md` bekommt die Eckdate „Zusammenarbeit: allein“ oder „gemeinsam“. Allein bleibt alles wie bisher, inklusive Git.
2. **Schreibsperre** `SCHREIBSPERRE.md` im Projektordner, geführt von `tools/sperre.py` (`status`, `nehmen`, `verlaengern`, `abgeben`). Sie nennt Person, Rechner, Beginn und Ablauf (Vorgabe 3 Stunden). Eine abgelaufene Sperre darf übernommen werden. Claude prüft sie zu Beginn jeder Session, nimmt sie nur zum Schreiben und gibt sie am Ende ab.
3. **Ohne Sperre** arbeitet eine Claude-Session nur lesend und schreibt ihr Ergebnis als Beitrag nach `beitraege/<name>/` (eine Datei je Beitrag, Name mit Datum). Dort gibt es keine Konflikte, weil jede Person nur in ihren eigenen Ordner schreibt.
4. **Menschen ohne Claude** legen Unterlagen in `rohquellen/eingang/` und Rückmeldungen (Notiz, kommentiertes PDF oder Word) in `beitraege/<name>/`. Sie lesen `START-HIER.md` und die Probe-Pakete in `ausgabe/`.
5. **Wer die Sperre hat, arbeitet Beiträge ein:** Inhalt ins Wiki mit Fundstelle „Beitrag Name, Datum“, Unterlagen per Ingest nach `rohquellen/`, die Beitragsdatei danach nach `beitraege/<name>/erledigt/`. Der Pflege-Check meldet unbearbeitete Beiträge.
6. **Personen und Rollen** stehen in `wiki/team.md`: wer schreibt mit Claude, wer liefert zu, wer liest nur.
7. **Kein Git im geteilten Ordner.** Ein `.git` in OneDrive oder Dropbox kann beschädigt werden; die gängige Empfehlung ist, Repos außerhalb von Sync-Ordnern zu halten (Quellen unten). Stattdessen sichert `tools/sicherung.py` den Wiki-Stand als ZIP **lokal außerhalb** des geteilten Ordners (macOS und Linux `~/.local/share/wiki-projekt/sicherungen/`, Windows `%LOCALAPPDATA%\wiki-projekt\sicherungen\`). Gesichert wird dort, wo bisher committet wurde. Dazu kommt der Versionsverlauf des Cloud-Dienstes.
8. **Sync-Konfliktkopien** (OneDrive hängt den Gerätenamen an, Dropbox und andere schreiben „conflicted copy“ oder „Konflikt“ in den Namen) meldet der Pflege-Check. Die Muster stehen oben im Skript und lassen sich ergänzen.
9. **Cloud-Ordner:** Projektordner auf „Immer auf diesem Gerät behalten“ stellen, sonst blockieren ausgelagerte Dateien die Session (Lehre A8). Die Skill sagt das beim Aufsetzen.
10. **Arbeit:** Gemeinsame Projekte im Arbeitgeber-Umfeld laufen nach dessen Regeln (README). Die Vorlage bleibt themenfrei.

## Baustein 3: Flexibles Endergebnis

**Grundsatz:** Die Arbeitsfassung ist immer Markdown im Wiki. Nur dort greifen Zitat-Prüfung, Stil-Check, Änderungsliste und Diff. Das Format entscheidet erst der Build. So bleibt die ganze Qualitätssicherung für jedes Format gleich.

1. **Format-Profile** in `formate/`: je Format eine Datei mit Zweck, Gerüst der Arbeitsfassung, Schreibregeln, Prüfperspektiven für die Endprüfung, Ausgaben und Grenzen.
   | Profil | Arbeitsfassung | Ausgaben |
   |---|---|---|
   | `schreiben` | Brief oder Schreiben mit Anlagen (wie bisher) | PDF-Paket mit Scans |
   | `dokument` | Strategie, Konzept, Bericht | PDF, Word |
   | `praesentation` | eine `##`-Überschrift je Folie, Sprechernotizen | PowerPoint, PDF (16:9) |
   | `tabelle` | `##` je Blatt, darunter eine Markdown-Tabelle, Formeln mit `=` | Excel, PDF zum Lesen |
   | `video` | Drehbuch mit Szenen (Dauer, Bild, Einblendung, Sprechertext) | Drehbuch-PDF, Sprechertext, auf Wunsch Rohvideo (MP4) |
   | `frei` | legt Claude beim Aufsetzen mit dir fest | jedes Format, das pandoc kennt (z. B. HTML, ODT, EPUB), dazu PDF |
2. **Mehrere Ergebnisse je Projekt** (z. B. Strategiepapier und Präsentation dazu). `wiki/overview.md` nennt je Ergebnis eine Zeile `**Arbeitsfassung (name):**`.
3. **`tools/build.py`** ersetzt `build.sh` als Hauptweg und läuft auf macOS und Windows. Oben im Block KONFIGURATION: das bisherige Paket (`ARBEIT`, `TEILE`) und die Liste `ERGEBNISSE`. Probe und Endfassung wie bisher (`--final` nur auf Anweisung). Probe-Stempel in jedem Format. `build.sh` bleibt als dünner Aufruf.
4. **Rohvideo:** Je Szene eine Bildkarte (Einblendung als Text, oder ein eigenes Bild aus der Szene), Dauer aus dem Drehbuch, Ton aus Aufnahmen `szene-01.*` in einem Ordner, auf dem Mac auf Wunsch per Sprachausgabe. Zusammengesetzt mit ffmpeg. Das ist ein Rohschnitt zum Abstimmen, kein fertig produziertes Video.
5. **Unbekannte Formate:** Profil `frei` als Muster. Taucht ein Format öfter auf, wird daraus ein eigenes Profil.

### Quellen und Frist optional
- Keine Frist: Termintabelle mit Meilensteinen ohne Datum, kein Inhaltsstopp nach T-Werten. Claude schlägt trotzdem einen Zieltermin vor, damit das Projekt nicht ewig offen bleibt.
- Keine Quellen: Zitat-Prüfung bleibt aus, Regel 3 gilt für Fakten weiter. Eigene Ideen und Setzungen stehen als „Angabe des Nutzers“ in `angaben-nutzer.md`.

## Baustein 4: macOS und Windows
1. **PDF ohne Swift:** `md2pdf.py` druckt auf macOS weiter über WebKit. Ohne Swift (Windows) oder mit `WIKI_PDF=browser` druckt es über Edge, Chrome oder Chromium im Hintergrund. Seitenzahlen über CSS-Seitenränder, die Chrome ab Version 131 beim Drucken unterstützt.
2. **`tools/umgebung.py`** prüft, was installiert ist (Python, pandoc, poppler, ImageMagick, ffmpeg, Browser, Swift, LibreOffice, Python-Pakete), sagt je Ausgabeformat „geht“ oder „fehlt“ und nennt den Installationsbefehl für macOS (`brew`) und Windows (`winget`). Die Skill ruft es in Schritt 0 auf und installiert selbst nichts.
3. **Bash-Werkzeuge** (`schwaerzen.sh`, `upload-split.sh`) laufen unter Windows mit Git Bash. Ein Umbau nach Python folgt erst, wenn sie unter Windows wirklich gebraucht werden (Kochbuch Abschnitt 5: erst bauen, wenn nötig).
4. **Einrichten unter Windows** im README: Ordner-Verknüpfung statt Symlink (`mklink /J`), `python` statt `python3`.

## Reihenfolge der Umsetzung
1. Plattform: PDF über Browser, `umgebung.py`.
2. Formate: Profile, `build.py`, Anpassung von Pflege-, Anlagen- und Verzeichnis-Prüfung an `build.py`.
3. Bestand: `bestand.py`, Modus im Pflege-Check und in der Skill.
4. Zusammenarbeit: `sperre.py`, `sicherung.py`, Beitragsordner, `team.md`, Konfliktkopien im Pflege-Check.
5. Skill, Schema, Kochbuch, READMEs nachziehen.
6. Test an Kopien in einem Testordner: leerer Ordner allein; gefüllter Ordner gemeinsam mit Präsentation, Tabelle und Video; Stil-Check auf alle geänderten Texte.

## Stand der Umsetzung (03.12.2026)
Umgesetzt sind alle vier Bausteine. Getestet unter Linux an Kopien in einem Testordner:
- leerer Ordner: Vorlage kopiert, Pflege-Check meldet nur offene Platzhalter und fehlendes Git;
- alle Formate in einem Projekt: Paket-PDF, Strategie als PDF, Word und ODT, Folien als PowerPoint (mit Notizen und Bild) und PDF (Stempel auf jeder Folie), Excel (Zahlen, Prozent, Euro; Formeln von LibreOffice nachgerechnet), Drehbuch-PDF, Sprechertext mit Warnung bei zu langem Text, Rohvideo;
- gefüllter Ordner, gemeinsam: Bestandsaufnahme mit Dublette, Konfliktkopien und Office-Sperrdatei, Bestand an Ort und Stelle, geänderte Bestandsdatei, Beitrag, Schreibsperre (nehmen, belegt, abgelaufen übernehmen, abgeben), Sicherung.

**Noch offen, weil hier nicht prüfbar:** ein echter Lauf unter macOS (WebKit-Druck unverändert, Sprachausgabe fürs Video neu) und unter Windows (Edge-Druck, Pfade, `winget`-Befehle aus `umgebung.py`), und ein echter geteilter OneDrive- oder SharePoint-Ordner mit zwei Personen.

## Nachtrag: Offizielle Mastervorlage (03.12.2026)
Präsentationen entstehen jetzt im Design der Firmenvorlage, nicht mehr im Browser.
- **Ablage:** Die Vorlage (`.potx` oder `.pptx`) kommt nach `formate/vorlagen/`. Liegt sie zentral auf dem Rechner, steht ihr Pfad als `Folienvorlage:` in der Umfeld-Datei. Für Word gilt dasselbe mit `.dotx` oder `.docx` und `Wordvorlage:`.
- **Bau:** `tools/folien.py` füllt die Layouts der Vorlage. Titel, Abschnitt, Inhalt, Zwei Spalten, Bild und Nur Titel werden über deutsche und englische Layoutnamen gefunden, sonst über die Art der Platzhalter. Logo, Hintergrund, Schriften und Farben kommen aus dem Master. Fußzeile, Datum und Foliennummer werden aus dem Layout übernommen. Beispielfolien der Vorlage fliegen raus.
- **Kontrolle:** `python3 tools/folien.py --layouts --vorlage <datei>` zeigt, welches Layout wofür genommen wird. Passt eine Zuordnung nicht, wird sie in der KONFIGURATION von `folien.py` per Nummer festgelegt.
- **PDF im Design:** unter Windows über PowerPoint selbst, sonst über LibreOffice. Ohne beides entsteht ein schlichtes Browser-PDF mit Warnung.
- **Warnungen statt stiller Fehler:** zu viele Punkte, zu lange Zeilen oder Titel meldet der Build, damit nichts unbemerkt aus dem Platzhalter läuft.

Getestet mit einer selbst gebauten Testvorlage (deutsche Layoutnamen, Logobalken, Fußzeile „Vertraulich“, fünf Beispielfolien) und ohne Vorlage. **Tragende Annahme:** Die Firmenvorlage nutzt echte Platzhalter in ihren Layouts. Hat sie stattdessen nur frei gezeichnete Textfelder, findet `folien.py` keine Inhaltsfläche und fällt auf Standardpositionen zurück; dann muss die Zuordnung von Hand festgelegt werden.

## Review aus mehreren Perspektiven (03.12.2026)
Befunde aus dem Durchgang nach der Umsetzung. „Behoben“ heißt: geändert und an Kopien getestet.

| Perspektive | Befund | Stand |
| --- | --- | --- |
| Nutzer im Alltag | Ein Bild im Dokument brach den PDF-Bau ab. | behoben: Bilder werden eingebettet |
| Nutzer im Alltag | Zwei Klickrunden beim Aufsetzen sind Reibung. | offen, deine Entscheidung (siehe unten) |
| Kollegin ohne Claude | Von Hand nachbearbeitete PowerPoint in `ausgabe/` wäre beim nächsten Build überschrieben worden. | behoben: Prüfsummen in `ausgabe/.gebaut.json`, geänderte Dateien wandern nach `beitraege/aus-ausgabe/` |
| Team mit Claude | Die Sperre konnte mitten in einer langen Session ablaufen. | behoben: `sperre.py pruefen` vor jedem Schreiben, verlängert selbst; Build nur mit Sperre |
| Team mit Claude | Ausgangsfassung und Original laufen auseinander, wenn jemand weiter im Original arbeitet. | behoben: Absprache in `wiki/team.md`, welche Fassung gilt |
| Technik | Konfliktmuster schlugen bei Namen wie „Konfliktanalyse.md“ oder kurzen Rechnernamen an. | behoben: Muster eingeengt; „ (1)“ bleibt nur ein Verdacht in der Bestandsaufnahme |
| Technik | Die Sperre ist eine Datei, kein Schloss. Zwei fast gleichzeitige Zugriffe erzeugen eine Konfliktkopie. | offen, bewusst so; der Pflege-Check meldet die Kopie |
| Design | LibreOffice ersetzt Firmenschriften, die nicht installiert sind. | offen: maßgeblich ist das PDF aus PowerPoint oder die PPTX |
| Design | Text kann aus einem Platzhalter laufen. | teilweise: Warnungen im Build, keine automatische Verkleinerung |
| IT und Firmenrechner | Python, pandoc und Co. sind auf Firmen-Windows oft nicht installierbar, `winget` gesperrt. | offen: mit der IT klären; `umgebung.py` zeigt, was ohne geht |
| Datenschutz | Arbeitsinhalte dürfen nur in die vom Arbeitgeber erlaubten Werkzeuge. | offen, Regel des Arbeitgebers; die Vorlage selbst bleibt themenfrei |
| Kennzeichnung | Vertraulichkeitsstufen (Microsoft Purview o. ä.) setzt das Werkzeug nicht. | Hinweis im Kochbuch: Label von Hand in Office setzen |

## Was bewusst nicht drin ist
- Echtzeit-Zusammenarbeit wie in Google Docs. Das leistet ein Ordner mit Dateien nicht; dafür gibt es die Sperre.
- Fertig produziertes Video mit Schnitt, Musik und Animation. Das Rohvideo dient zum Abstimmen.
- Automatisches Installieren von Programmen.

## Quellen (Websuche dieser Session, 03.12.2026)
- Git in Sync-Ordnern: [Microsoft Tech Community, „OneDrive is corrupting my git repositories“](https://techcommunity.microsoft.com/discussions/onedriveforbusiness/onedrive-is-corrupting-my-git-repositories/3898283), [MathWorks, Projects, Git and OneDrive](https://www.mathworks.com/matlabcentral/answers/2056649-projects-git-and-onedrive-repository-corruption), [Version Control and Cloud Drives](https://nolongerset.com/version-control-and-cloud-drives/). Überwiegend Erfahrungsberichte, keine offizielle Herstellerangabe.
- OneDrive-Konfliktkopien mit Gerätenamen: [Microsoft, Troubleshoot sync issues](https://docs.microsoft.com/en-us/sharepoint/troubleshoot/sync/troubleshoot-sync-issues), [Microsoft Support, Duplicate files in OneDrive](https://support.microsoft.com/en-us/onedrive/duplicate-files-in-onedrive).
- Seitenränder beim Drucken in Chrome ab 131: [Chrome for Developers, print margins](https://developer.chrome.com/blog/print-margins).
- PowerPoint-Export als PDF über COM (`SaveAs` mit Format 32) und LibreOffice headless: Erinnerung, nicht gesucht. Unter Windows nicht getestet.
- Namensmuster von Dropbox, Google Drive und Nextcloud: Erinnerung, nicht gesucht. Im Pflege-Check als ergänzbare Liste angelegt.
