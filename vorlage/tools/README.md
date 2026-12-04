# Werkzeuge

**Darum geht's:** Alle Werkzeuge liegen fertig da. Die für Tag 1 laufen sofort, die übrigen schaltet Claude ein, wenn der Auslöser da ist.
**Das tust du:** Oben in jedem Skript den Block „KONFIGURATION“ prüfen. Unter Windows `python` statt `python3`; die `.sh`-Skripte laufen dort in Git Bash. Was auf dem Rechner fehlt: `python3 tools/umgebung.py`.

## Fertig
| Skript | Tut | Einrichten |
|---|---|---|
| `pflege-check.py` | meldet nur: Inventar (auch Bestand an Ort und Stelle), Sync-Konfliktkopien, unbearbeitete Beiträge, Schreibsperre, veraltete Ergebnisse, Prüfsummen, Dubletten, tote Links, Waisen, Index, Temp-Pfade, Seitenzitate, Platzhalter, Überholt-Kennzeichen, Wegweiser, Build gegen Arbeitsfassung, veraltetes Paket, Reste im Drucktext, Probe-Stempel | Python 3, für PDF-Prüfungen poppler |
| `zitat-check.py` | jedes „…“-Zitat gegen die Textebene der Quelle (Word, PowerPoint, Excel, Mails über die Lesefassung), Fundstelle gegen Seitenzahl; meldet falsche Seite, falsche Zuordnung, nur sekundär Belegtes, fehlende Textebene | Python 3, poppler; `KURZNAMEN`, `ANLAGEN` oben pflegen |
| `build.py` | baut alles: das PDF-Paket (`ARBEIT`, `TEILE`; Scans rastern, begradigen, drehen, beschriften; Seitentabelle samt Unterschriftsseiten nach `ausgabe/seiten.md`) und jedes Ergebnis aus `ERGEBNISSE` (PDF, Word, PowerPoint, Excel, Rohvideo, Sprechertext, alle pandoc-Formate). Probe mit Stempel, Endfassung mit `--final`, einzeln mit `--nur NAME`. Von Hand geänderte Ergebnisse in `ausgabe/` bleiben unberührt (Prüfsummen in `ausgabe/.gebaut.json`), der Build schlägt die Übernahme vor. Ist die Quelle eine Office-Datei, entsteht nur das PDF (Windows über PowerPoint oder Word, sonst LibreOffice). `build.sh` ruft es nur auf | Python 3; je Ausgabe: poppler, ImageMagick (Scans), pandoc (Word, PowerPoint, frei), openpyxl (Excel), ffmpeg (Video), Browser oder Swift (PDF) |
| `md2pdf.py` | Markdown zu A4-Briefsatz-PDF (Silbentrennung, Überschriften bleiben beim Text), mit `--folien` 16:9-Folien. Bricht bei nicht unterstütztem Markdown ab. macOS druckt über `html2pdf.swift` (WebKit), sonst über Edge, Chrome oder Chromium im Hintergrund (`WIKI_PDF=browser` erzwingt das, `WIKI_BROWSER` nennt den Pfad) | Satzbild und Ränder oben in `md2pdf.py`; macOS: `xcode-select -p` muss etwas anzeigen; Seitenzahlen im Browser-Weg ab Chrome/Edge 131 |
| `folien.py` | Markdown zu PowerPoint im Design einer Mastervorlage (`.potx`/`.pptx` in `formate/vorlagen/`): Folien als Kopie der Beispielfolien (`<!-- muster: N -->`, Felder füllen, leeren, entfernen; Formen, Gruppen, Diagramme bleiben), sonst Layouts nach Namen oder Platzhaltern, Fußzeile und Foliennummer aus dem Layout, Abschnitte aufgeräumt, Listen, Tabellen, Bilder, zwei Spalten, Notizen, Probe-Stempel; warnt bei zu viel Text. `--layouts` zeigt die Zuordnung, `--katalog` analysiert die Vorlage (`formate/vorlagen/katalog.md`, Bilder in `muster/`). Die Muster-Logik steht in `muster.py` | python-pptx, Pillow; für Bilder PowerPoint (Windows) oder LibreOffice; `LAYOUTS`, `GRENZEN` oben |
| `office.py` | Office-Arbeitsfassungen in `dokumente/`: `uebernehmen` (Ergebnis wird PowerPoint- oder Word-Datei, Markdown eingefroren), `text` (Inhalt mit Stellen-Nummern und offenen Vorschlägen), `ersetzen`, `einfuegen`, `loeschen`, `notiz`, `folie` (neue Folie im Layout der Vorlage), `zurueck`. Word: nachverfolgte Änderungen von „Claude“; PowerPoint: Sicherung plus `wiki/aenderungen.md`. Schreibt nie in eine geöffnete oder seit dem Lesen geänderte Datei; `--ziel` schreibt in eine Kopie | python-pptx, python-docx; `ORDNER`, `AUTOR` oben |
| `lesefassung.py` | macht aus jeder Quelle (Rohquellen, Eingang, Bestand) eine kompakte Markdown-Lesefassung in `lesefassung/`, ohne Tokens: PDF mit Seitenmarken und ohne Kopf-/Fußzeilen, Texterkennung für Scans, Word mit Kommentaren, PowerPoint mit Notizen und Diagrammdaten, Excel und CSV (lange gekürzt, Formeln ohne Wert als Formel), Outlook-Mails `.msg` und `.eml` mit Anhängen und markiertem Verlauf, ZIP auch verschachtelt, alte Formate über LibreOffice. `lesefassung/INDEX.md` nennt Umfang, Tokens und Probleme. Nur Neues und Geändertes wird verarbeitet; `--pruefen` meldet nur | Python 3, poppler; je Format pandoc oder python-docx, python-pptx, openpyxl, olefile; optional LibreOffice, tesseract |
| `umgebung.py` | zeigt, welche Programme da sind, welche Ausgaben gehen und wie Fehlendes installiert wird (brew, winget, apt). Installiert nichts | Python 3 |
| `aufsetzen.py` | kopiert die Vorlage in einen Projektordner, überschreibt nichts (Ersatz für rsync, auch unter Windows) | Python 3 |
| `bestand.py` | Bestandsaufnahme eines Ordners mit Dateien: Art, Prüfsumme, Dubletten, Konfliktkopien, ausgelagerte Dateien, Office-Sperrdateien; Empfehlung „Bestand bleibt“ oder „einsortieren“ und die Liste `BESTAND`. Ändert nichts | Python 3 |
| `stil-check.py` | meldet typische KI-Muster (Gedankenstrich als Einschub, „·“, Pfeile, Emojis, Floskeln DE/EN); Zitate, Code und Bis-Striche sind ausgenommen. Regeln und Quellen: [STIL.md](STIL.md). Läuft bei jedem Build für die Arbeitsfassung | Python 3; eigene Muster in `EIGENE_FLOSKELN` |
| `aendern.py` | ändert Texte mit Ankerprüfung: jeder alte Text genau einmal, sonst bleibt alles unverändert; nur in `wiki/` (ohne Archiv) und `START-HIER.md` | Python 3 |

- [ ] Eine bekannte Pflege-Check-Meldung vor dem ersten Entwurf: nur noch offene `{{…}}`.
- [ ] Am ersten Tag einmal eine Testseite bauen und ansehen.

**Grenzen des Konverters:** keine Bilder (im Folien-PDF steht die Bildbeschreibung, die PowerPoint-Datei zeigt das Bild), kein HTML, keine Codeblöcke, Überschriften nur bis `###`. Seitenzahlen „Seite k von n“ unten rechts, abschaltbar oben in `md2pdf.py` (`SEITENZAHL`). Nach jedem Build die Seiten als Bild ansehen.

## Ändern mit Ankerprüfung
Zuerst nur prüfen, dann ohne `--probe` ändern:

```bash
python3 tools/aendern.py wiki/entwurf.md wiki/aenderung.txt --probe
```

Aufbau der Änderungsdatei:

```
=== ALT
alter Text, wörtlich, auch mehrzeilig
=== NEU
neuer Text (leer = streichen)
=== ENDE
```

- [ ] Mehrere Blöcke wirken nacheinander. Passt einer nicht, wird **nichts** geändert.
- [ ] Danach Nummer und Status in `wiki/aenderungen.md` eintragen. Das macht das Skript nicht.

## Zitat-Prüfung benutzen
Ab dem ersten Entwurf, im Projektordner:

```bash
python3 tools/zitat-check.py
```

- [ ] Fundstellen so schreiben: `` `datei.pdf` S. 4 ``, `Kurzname S. 4`, `Anlage 2, S. 3`.
- [ ] Kurznamen, Namen ohne Seitenzahl (`OHNE_SEITE`: Normen, Standards) und Anlagen oben im Skript eintragen. Bei geschwärzten Anlagen das **Original**.
- [ ] Mit `--paket` zusätzlich: Ist jedes Zitat im Probe-Paket angekommen?
- [ ] Ab „prüfen“ abwärts jede Zeile ansehen. Nur „OK“ ist erledigt.

**Grenzen:** Es prüft den Wortlaut, nicht Datum, Urheber oder Zusammenhang (dafür Belegkatalog). Bei Auslassungen prüft es nicht die Reihenfolge. Erkannt werden nur „…“-Zitate; bei “…” und »…« gibt es einen Hinweis. Seiten zählen ab der ersten PDF-Seite. Weicht die gedruckte Seitenzahl ab (Fachliteratur), den Versatz oben in `SEITENVERSATZ` eintragen. Geschwärzte Anlagen vergleicht es mit dem Original, nicht mit der geschwärzten Datei.

## Fertig, aber erst bei Bedarf einschalten
| Skript | Auslöser | Tut | Einrichten |
|---|---|---|---|
| `anlagen-check.py` | Anlagen im Paket | meldet nur: Nennungen „Anlage N“ im Text gegen Anlagenliste und Paket (`TEILE`), Seitenplan gegen Paket und `ausgabe/seiten.md`, Upload-Dateien; mit `--bild ORDNER` Kontaktbogen der Anlagenköpfe | `ANLAGEN_UEBERSCHRIFT`, `NACHGEREICHT`, `WEITERE_TEXTE` oben |
| `verzeichnis.py` | Orientierung im Paket nötig | schreibt `wiki/verzeichnis.md`: Abschnitte und Anlagen mit Seiten im Text und im Paket, zitiert wo; nur für den Nutzer | in `build.py` `VERZEICHNIS = True`, Seite in `wiki/index.md` eintragen |
| `sperre.py` | Zusammenarbeit „gemeinsam“ | Schreibsperre `SCHREIBSPERRE.md`: `status`, `nehmen`, `verlaengern`, `pruefen` (vor jedem Schreiben), `abgeben`; abgelaufene darf übernommen werden. Eine Absprache, kein technisches Schloss | Name per `--name`, `WIKI_NAME` oder `Name: …` in der Umfeld-Datei; `STUNDEN` oben |
| `sicherung.py` | Zusammenarbeit „gemeinsam“ (statt Git) | ZIP von Schema, Wiki, Werkzeugen und Text-Beiträgen nach `~/.local/share/wiki-projekt/sicherungen/` (Windows `%LOCALAPPDATA%`), behält 50; `--liste`, `--auspacken` in einen neuen Ordner | `INHALT`, `BEHALTEN` oben |
| `schwaerzen.sh` | Anlagen mit Daten Dritter | schwärzt gerastert, Balken weiß beschriftet (was, warum), prüft leere Textebene; `--gitter` zum Ablesen der Koordinaten, `--pruefe` für fertige PDFs; Ausgabe `ausgabe/geschwaerzt/`, danach als `scan`-Teil in `TEILE` | Block `SCHWAERZEN` oben; Ergebnis immer als Bild ansehen |
| `upload-split.sh` | Versandweg begrenzt Größe oder Dateizahl | teilt `ausgabe/paket.pdf` in `ausgabe/upload/`, bevorzugt an Teilgrenzen, ohne Kompression, Namen `JJJJ-MM-TT_Dokumentart_Thema_Teil-k-von-n.pdf`, prüft Seitensumme und Text | `DOKUMENTART`, `THEMA`, `MAX_MB`, `MAX_DATEIEN` oben |

**Reihenfolge vor dem Versand:** `python3 tools/build.py --final`, dann `python3 tools/anlagen-check.py`, dann `bash tools/upload-split.sh`, dann nochmal `anlagen-check.py` (prüft den Upload mit).
