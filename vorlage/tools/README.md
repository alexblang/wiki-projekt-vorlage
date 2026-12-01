# Werkzeuge

**Darum geht's:** Alle Werkzeuge liegen fertig da. Die für Tag 1 laufen sofort, die übrigen schaltet Claude ein, wenn der Auslöser da ist.
**Das tust du:** Oben in jedem Skript den Block „KONFIGURATION“ prüfen.

## Fertig
| Skript | Tut | Einrichten |
|---|---|---|
| `pflege-check.py` | meldet nur: Inventar, Prüfsummen, Dubletten, tote Links, Waisen, Index, Temp-Pfade, Seitenzitate, Platzhalter, Überholt-Kennzeichen, Wegweiser, Build gegen Arbeitsfassung, veraltetes Paket, Reste im Drucktext, Probe-Stempel | Python 3, für PDF-Prüfungen poppler |
| `zitat-check.py` | jedes „…“-Zitat gegen die Textebene der Quelle, Fundstelle gegen Seitenzahl; meldet falsche Seite, falsche Zuordnung, nur sekundär Belegtes, fehlende Textebene | Python 3, poppler; `KURZNAMEN`, `ANLAGEN` oben pflegen |
| `build.sh` | Probe-Paket mit Stempel oder Endfassung per Schalter; Scans rastern, begradigen, drehen, beschriften; Seitentabelle samt Unterschriftsseiten nach `ausgabe/seiten.md` | poppler, ImageMagick, Command Line Tools |
| `md2pdf.py` + `html2pdf.swift` | Markdown zu A4-Briefsatz-PDF (Silbentrennung, Überschriften bleiben beim Text). Bricht bei nicht unterstütztem Markdown ab. **Nur macOS.** | Satzbild und Ränder oben in `md2pdf.py`; `xcode-select -p` muss etwas anzeigen |
| `stil-check.py` | meldet typische KI-Muster (Gedankenstrich als Einschub, „·“, Pfeile, Emojis, Floskeln DE/EN); Zitate, Code und Bis-Striche sind ausgenommen. Regeln und Quellen: [STIL.md](STIL.md). Läuft bei jedem Build für die Arbeitsfassung | Python 3; eigene Muster in `EIGENE_FLOSKELN` |
| `aendern.py` | ändert Texte mit Ankerprüfung: jeder alte Text genau einmal, sonst bleibt alles unverändert; nur in `wiki/` (ohne Archiv) und `START-HIER.md` | Python 3 |

- [ ] Eine bekannte Pflege-Check-Meldung vor dem ersten Entwurf: nur noch offene `{{…}}`.
- [ ] Am ersten Tag einmal eine Testseite bauen und ansehen.

**Grenzen des Konverters:** keine Bilder, kein HTML, keine Codeblöcke, Überschriften nur bis `###`. Seitenzahlen „Seite k von n“ unten rechts, abschaltbar oben in `md2pdf.py` (`SEITENZAHL`). Nach jedem Build die Seiten als Bild ansehen.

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
| `verzeichnis.py` | Orientierung im Paket nötig | schreibt `wiki/verzeichnis.md`: Abschnitte und Anlagen mit Seiten im Text und im Paket, zitiert wo; nur für den Nutzer | in `build.sh` `VERZEICHNIS=1`, Seite in `wiki/index.md` eintragen |
| `schwaerzen.sh` | Anlagen mit Daten Dritter | schwärzt gerastert, Balken weiß beschriftet (was, warum), prüft leere Textebene; `--gitter` zum Ablesen der Koordinaten, `--pruefe` für fertige PDFs; Ausgabe `ausgabe/geschwaerzt/`, danach als `scan`-Teil in `TEILE` | Block `SCHWAERZEN` oben; Ergebnis immer als Bild ansehen |
| `upload-split.sh` | Versandweg begrenzt Größe oder Dateizahl | teilt `ausgabe/paket.pdf` in `ausgabe/upload/`, bevorzugt an Teilgrenzen, ohne Kompression, Namen `JJJJ-MM-TT_Dokumentart_Thema_Teil-k-von-n.pdf`, prüft Seitensumme und Text | `DOKUMENTART`, `THEMA`, `MAX_MB`, `MAX_DATEIEN` oben |

**Reihenfolge vor dem Versand:** `FINAL=1 bash tools/build.sh`, dann `python3 tools/anlagen-check.py`, dann `bash tools/upload-split.sh`, dann nochmal `anlagen-check.py` (prüft den Upload mit).
