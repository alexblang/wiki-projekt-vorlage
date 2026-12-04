# Kochbuch: Wiki-Projekt mit Claude

> **Für Claude:** Das ist deine Checkliste. Du arbeitest sie selbst ab und fragst den Nutzer nur, was nur er entscheiden oder liefern kann (als Klickfrage mit Empfehlung). „Das tust du“ heißt in diesem Kochbuch: Das tut Claude, außer es steht „Nutzer“ dabei.

Die Kürzel in Klammern (A1, H3 …) nennen die Lehre, aus der ein Punkt stammt.

**Inhalt:** [0 Größe](#0-zuerst-wie-groß-ist-das-projekt), [1 Tag 1](#1-checkliste-tag-1), [2 Rezepte](#2-rezepte), [3 Stopp-Regel](#3-stopp-regel-für-fassungen), [4 Modelle](#4-modelle-und-subagenten), [5 Erst wenn nötig](#5-erst-bauen-wenn-nötig), [6 Fallen](#6-fallen-mit-gegenmittel), [7 Weglassen](#7-was-du-weglässt), [8 Ehrlich dagegenhalten](#8-claude-soll-ehrlich-dagegenhalten)

---

## 0. Zuerst: Wie groß ist das Projekt?

**Darum geht's:** Das volle Wiki lohnt sich nicht immer.
**Das tust du:** Größe aus dem, was der Nutzer erzählt, selbst einschätzen und ihm als Klickfrage mit Empfehlung vorlegen.

Maßstab ist vor allem die Zahl der Quellen, die Dauer zählt nachrangig.

- [ ] **Klein** (unter 20 Quellen, ein Ergebnis, z. B. ein Brief): nur Quellenseiten, ein Entwurf, eine Prüfrunde aus mehreren Perspektiven, ein Build-Skript. **Keine** Fassungen, **keine** Übergaben. (I3)
- [ ] **Dazwischen** (20 bis 99 Quellen): volles Gerüst, aber ohne Themenseiten. Übergaben erst, wenn die Sessions wechseln. (I1–I3)
- [ ] **Groß** (ab 100 Quellen oder ein sehr umfangreiches Kerndokument, wechselnde Sessions): volles Gerüst. (I2)

**Bei „klein“ lässt du weg** (in Abschnitt 1 mit ◆ markiert): Seitenregister, Übergaben, neue Session je Aufgabe, Vergleichskopien, Liste der Quellenkonflikte (erst bei Bedarf). Zeitplan nur mit Inhaltsstopp, erstem Paket, Lesedurchgang und einem Puffertag. Die Änderungsliste bleibt.

Läuft nebenbei ein kleineres Parallelprojekt: Es wird zuerst fertig und schreibt seine Lehren auf, während sich das große noch ändern lässt. Übertrage sie als Skript oder Vorlage, nicht nur als Text. (I4)

---

## 1. Checkliste „Tag 1“

**Darum geht's:** Was früh steht, trägt bis zum Schluss.
**Das tust du:** Beim Aufsetzen (Skill `/wiki-projekt-start`) von oben nach unten selbst erledigen. Bei „klein“ entfallen die Punkte mit ◆. Termine rechnest du aus und legst sie dem Nutzer einmal zur Bestätigung vor.

### Umfang
- [ ] Größe in Abschnitt 0 angekreuzt. Klein heißt: keine Fassungen, keine Übergaben. (I3)
- [ ] Ein kleineres Parallelprojekt wird zuerst fertig und gibt seine Lehren als Skript oder Vorlage weiter. (I4)

### Ordner und Schema
- [ ] Projektordner liegt **immer lokal** (Cloud-Option „Speicher optimieren“ aus dafür). Liegt er bewusst in einem geteilten Cloud-Ordner (OneDrive, SharePoint, Dropbox): auf „Immer auf diesem Gerät behalten“ stellen. Freien Speicher prüfen. (A8)
- [ ] Lagen schon Dateien im Ordner: `tools/bestand.py` gelaufen, Klickfrage „Bestand bleibt“ oder „einsortieren“ entschieden, Ergebnis unter „Bestand“ im Schema. Bei „bleibt“: `BESTAND` im Pflege-Check gesetzt, Inventar mit den echten Pfaden, nichts verschoben. Eigene Arbeit des Nutzers nur auf seine Klickfrage hin als Ausgangsfassung übernommen: als Markdown (Original unverändert) oder, bei PowerPoint und Word, die Datei selbst als Office-Arbeitsfassung.
- [ ] Rohquellen liegen in Unterordnern nach Herkunft unter `rohquellen/`. Neues kommt in `rohquellen/eingang/`. Nichts lose im Hauptordner. (A5)
- [ ] Papier: Gibt es einen Scanner-Weg (z. B. Skill `/scan`), steht er in `CLAUDE.md`. Hat der Nutzer etwas auf Papier, scannst du es damit, statt ihn abtippen oder fotografieren zu lassen.
- [ ] `CLAUDE.md` ausgefüllt. Harte Regeln stehen drin. (A1)
- [ ] Im Schema steht nur Dauerhaftes. Was gerade gilt, steht in `wiki/overview.md`. (A2)
- [ ] Frist, Inhaltsstopp-Tag, Versandweg mit Grenzen und Ort des Wegweisers stehen im Schema. (A3)
- [ ] `START-HIER.md` ausgefüllt (nur Orte). Wer mag: Farbmarken „gilt“ und „überholt“. (A4)
- [ ] `wiki/archiv/` ist der Platz für alles Alte. (A7)

### Zugänge und Kanal
- [ ] Die Arbeitsumgebung kann Dateien direkt lesen und schreiben, Skripte starten und ein Log führen. (E8)
- [ ] Versandweg mit einer **Testdatei** geprüft: Größe, Anzahl, Format, Anmeldung. (F7)

### Zeitplan (rückwärts von der Frist, als T-Tage)
- [ ] ◆ Quellenschluss: T-___ (H2)
- [ ] Inhaltsstopp: T-___ (H2)
- [ ] ◆ Druck- und Feedbacktag: T-___ (H2)
- [ ] Ein unverplanter Puffertag: T-___ (H2)
- [ ] ◆ Puffer für eine schlechte Woche (Ausfall, Überlastung) kurz vor der Frist: T-___ (H7)
- [ ] Termin für das **erste versandfähige Paket**, so früh wie möglich: T-___ (H1)
- [ ] Termin, an dem du das ausgedruckte Paket einmal ganz liest, früh: T-___ (H8)

### Belege
- [ ] `wiki/quellen/inventar.md` mit Prüfsumme je Datei. (B1)
- [ ] ◆ Je umfangreichem Dokument eine Eckdaten-Seite mit Seitenregister. Spätere Sessions lesen das Register, nicht das Original. (B3)
- [ ] Belegkatalog je tragender Quelle: verwendet / vorgeschlagen / bewusst nicht + Grund. (B4)
- [ ] Deine Angaben und Entscheidungen stehen **wörtlich** in `wiki/quellen/angaben-nutzer.md`. (B9)
- [ ] Am Bild geprüft wird nur, wo die Textebene lügen kann: fremde Scans, Unterschrift, Stempel, Handschrift, Kästchen, Schwärzung. Selbst korrigierte Texterkennung gilt als Hauptfassung. (B5)
- [ ] Primärquelle schlägt persönliche Notiz. Abweichungen kommen in eine Nachtragsliste fürs Notizsystem (in `wiki/offene-punkte.md`), abgearbeitet nach Projektende. (I5)

### Fassungen und Übergaben
- [ ] Eine Arbeitsdatei, eine Änderungsliste (`wiki/aenderungen.md`), Nummern laufen über alle Fassungen weiter. (C1)
- [ ] Der Freigabe-Status steht **nur** in der Änderungsliste. (C6)
- [ ] Änderungen laufen mit `tools/aendern.py` (Ankerprüfung). (C4)
- [ ] `wiki/log.md`: nur anhängen. (D1)
- [ ] Allein: lokales Git-Repo (`git init`, `tools/projekt.gitignore` als `.gitignore`, erster Commit). Kein Remote. Rohquellen und Pakete sind ausgenommen. Gemeinsam: kein Git im geteilten Ordner, stattdessen `tools/sicherung.py`.
- [ ] `wiki/overview.md`: nur überschreiben. (D2)
- [ ] ◆ Übergabe = Auftrag mit Startsatz zum Kopieren. (D3)
- [ ] ◆ Pro Aufgabe eine neue Session. (E7)

### Ergebnis und Format
- [ ] Je Ergebnis ein Profil aus `formate/` gewählt (schreiben, dokument, praesentation, tabelle, video, frei) und gelesen. Mehrere Ergebnisse sind erlaubt.
- [ ] Je Ergebnis: Arbeitsfassung als Markdown in `wiki/`, Eintrag in `ERGEBNISSE` (oder `ARBEIT`/`TEILE` beim Paket) in `tools/build.py`, Zeile `**Arbeitsfassung (name):**` in `overview.md`.
- [ ] Gibt es eine offizielle Vorlage (Mastervorlage für PowerPoint, Wordvorlage): nach `formate/vorlagen/`, bei Folien mit `tools/folien.py --katalog` analysiert (Katalog gelesen, Musterbilder angesehen; die Beispielfolien sind die Referenz), Layout-Zuordnung mit `--layouts` geprüft und eine Probe angesehen.
- [ ] `python3 tools/umgebung.py`: Was fehlt für die gewählten Ausgaben, kommt mit Installationsbefehl als Du-Punkt in `offene-punkte.md`.
- [ ] Ohne Quellen: Zitat-Prüfung bleibt aus. Ohne Frist: Zieltermin vorschlagen, Meilensteine ohne T-Werte.

### Gemeinsam (nur bei „Zusammenarbeit: gemeinsam“)
- [ ] `wiki/team.md` mit Namen und Rollen. Jede Person mit Claude hat ihren Namen in der eigenen Umfeld-Datei (`Name: …`).
- [ ] Ordner `beitraege/` erklärt (steht in `beitraege/LIESMICH.md`), Menschen ohne Claude wissen, wo sie lesen und wohin sie liefern.
- [ ] Schreibsperre einmal genommen und abgegeben (`tools/sperre.py`), Sicherung einmal gelaufen (`tools/sicherung.py`).
- [ ] Wer entscheidet, wenn Beiträge sich widersprechen, steht in `team.md`.
- [ ] Office-Arbeitsfassungen in `team.md` unter „Office-Dateien“: wer darin arbeitet, ob gleichzeitig (Microsoft 365), wo sie liegt.

### Werkzeuge
- [ ] `tools/build.py` baut Probe-Paket und Probe-Ergebnisse mit Stempel. Endfassung nur per Schalter. Einmal testen und jedes Ergebnis ansehen. (F1)
- [ ] Das Build-Skript liest immer die Arbeitsdatei. (C3)
- [ ] Seiten zum Unterschreiben oder Ausfüllen schreibt der Build in eine Tabelle. (F5)
- [ ] `tools/pflege-check.py` läuft. (F3)
- [ ] `tools/zitat-check.py` eingerichtet, bevor der erste Entwurf wächst (siehe [tools/README.md](tools/README.md)). (F2)

### Modelle
- [ ] Hauptmodell je Session bewusst gewählt und im Log vermerkt. (E1)
- [ ] Aufteilung aus Abschnitt 4 steht im Schema. (E3)
- [ ] Subagenten-Befunde prüft die Hauptsession stichprobenweise an der Quelle. (E2)

### Zusammenarbeit
- [ ] Entscheidungen kommen als Ankreuzliste: „Jetzt / Problem / Neu“, eine Empfehlung, Stelle wörtlich. (G1)
- [ ] Claude sagt bei heiklen Aussagen von selbst, wie sicher sie sind und welche Quelle sie trägt. (G7)
- [ ] Nach jedem Feedback: Liste „eingebaut / nicht eingebaut, warum“, samt mitgezogener Stellen (Anlagen, Tabellen, Verzeichnisse). (G8)
- [ ] Fehlt Claude ein Zugriff: sofort melden, mit allen Links. (G9)
- [ ] Zitate wörtlich oder erkennbar umschrieben. Nie Umformuliertes in Anführungszeichen. (G10)
- [ ] Dokumente für dich oder zum Weitergeben ohne Arbeitsvermerke von Claude. (G11)
- [ ] Alles nach außen professionell, auch Dateinamen und Metadaten: `JJJJ-MM-TT_Dokumentart_Thema_Name`. (G4)
- [ ] Claude prüft vor dem Zeigen selbst am Bild: Umbruch, Drehung, Schräglage, Schwärzung, Reihenfolge. (G3)
- [ ] Unbeaufsichtigte Läufe: nicht anhalten, inhaltlich nichts entscheiden, Ergebnis trotzdem bauen, offene Punkte als Liste. (G5)
- [ ] Ist der Inhalt für dich persönlich belastend, ist er die Hauptlast: Claude entwirft, du kreuzt an und liest in kleinen Portionen. (H10)
- [ ] Eine eigene Prüfrunde mit deinen Lesefragen ist eingeplant (Abschnitt 3). (G13, H3)

---

## 2. Rezepte

### 2.1 Ingest (neue Datei)

**Darum geht's:** Jede Quelle wird einmal gründlich erfasst.
**Das tust du:** Liegt etwas Neues in `rohquellen/eingang/` (der Pflege-Check meldet es), liest du es ein, ohne zu fragen. Nutzer: Datei hineinlegen und „weiter“ sagen. Für große Stapel gibt es [Prompt Ingest](prompts/ingest.md).

- [ ] `python3 tools/pflege-check.py`: Was ist neu? Was ist doppelt?
- [ ] `python3 tools/lesefassung.py`, dann `lesefassung/INDEX.md`: Umfang und Tokens je Datei, Probleme (verschlüsselt, Postfachdatei, Scan ohne Texterkennung) sofort dem Nutzer melden.
- [ ] Ist es eine **neue Fassung** einer bekannten Quelle? Prüfsumme und Datum vergleichen, vor jeder Auswertung. (B6)
- [ ] Dublette (gleiche Prüfsumme): nach `_duplikate/<alter Pfad>`.
- [ ] Sonst sofort in den passenden Unterordner einsortieren. Prüfsumme vorher und nachher vergleichen, nie überschreiben. (A5, A6)
- [ ] Zeile im Inventar. (B1)
- [ ] Quellenseite: Kerninhalt, Zitate mit Seite, Nutzen fürs Ziel.
- [ ] Umfangreiches Dokument: Seitenregister anlegen. (B3)
- [ ] Belegkatalog ergänzen. (B4)
- [ ] Lesen: Lesefassung zuerst, erst Kopf, dann gezielt mit `grep -n`; große nie ganz. Seitenbild nur für unklare Stellen, Texterkennung, Unterschrift, Stempel, Handschrift. Eigene, korrigierte Scans des Nutzers nie neu abschreiben. (B5)
- [ ] Wer sagt was, wann, wo belegt? Datum, Urheber, Zusammenhang prüfen. (B8)
- [ ] `offene-punkte.md`, `entscheidungen.md`, `quellenkonflikte.md`, `index.md` nachziehen.
- [ ] Log-Eintrag (`ingest`), dann committen.

### 2.2 Lint (Pflege)

**Darum geht's:** Erst das Skript, dann der Kopf.
**Das tust du:** Nach jedem Ingest kurz, vor jeder Prüfrunde gründlich. Für eine eigene Session: [Prompt Lint](prompts/lint.md).

- [ ] `python3 tools/pflege-check.py`
- [ ] Abweichungen zwischen Quellen suchen. Erledigtes in `quellenkonflikte.md` schließen. (B7)
- [ ] Unbelegtes markieren.
- [ ] Satz-für-Satz-Abgleich: Welche starke Aussage liegt ungenutzt? Richtigkeitsprüfungen finden keine Lücken. (B4)
- [ ] Zitate: Wortlaut **und** Zuordnung (Datum, Urheber, Zusammenhang). (B8)
- [ ] `python3 tools/stil-check.py`: keine KI-Muster im Wiki ([Regeln](tools/STIL.md)).
- [ ] Überholtes gekennzeichnet und archiviert? (A7)
- [ ] Stimmt `overview.md` mit der Arbeitsfassung überein? Wurde Status gestapelt? (D2)
- [ ] Log-Eintrag (`lint`).

### 2.3 Neue Fassung

**Darum geht's:** Normalfall ist **keine** neue Datei.
**Das tust du:** Nur bei echtem Strukturbruch eine neue anlegen. (C1)

Normale Änderung:
- [ ] Arbeitsdatei neu lesen, direkt vor dem Schreiben. Parallele Sessions nur lesend. (C5)
- [ ] Mit `tools/aendern.py` ändern, zuerst mit `--probe`. Jeder alte Text kommt **genau einmal** vor, sonst Abbruch. (C4)
- [ ] Fortlaufende Nummer und Freigabe-Status in `aenderungen.md`. (C1, C6)

Prüfpunkt:
- [ ] ◆ Vergleichskopie nach `wiki/archiv/` legen, nie mehr ändern. (C1)

Strukturbruch:
- [ ] Neue Datei. Die alte sofort ins Archiv, Kopfzeile `> **ÜBERHOLT**`. (A7)
- [ ] In `overview.md` die Zeile „Arbeitsfassung“ ändern. `CLAUDE.md` bleibt unberührt. (A2)
- [ ] `ARBEIT` oder die `quelle` in `ERGEBNISSE` oben in `tools/build.py` umstellen. (C3)
- [ ] `START-HIER.md` nachziehen. (A4)

Zuerst der Inhalt, dann die Form. (C2)

### 2.4 Session-Übergabe

**Darum geht's:** Die Übergabe ist ein Auftrag, kein zweiter Statusort. (D3)
**Das tust du:** Am Ende jeder Session von selbst, ohne Aufforderung. (Vorlage: [Prompt Übergabe](prompts/session-uebergabe.md).) Der Nutzer startet die nächste Session mit „weiter“.

- [ ] `overview.md` überschreiben (Stand).
- [ ] Log-Eintrag.
- [ ] Neue Übergabe aus `wiki/uebergabe-VORLAGE.md`, mit Startsatz zum Kopieren.
- [ ] Keine Wochentage. Relativ zur Frist („T-3“) oder als Bedingung („sobald X vorliegt“). (D4)
- [ ] Alte Übergabe archivieren oder löschen. Markieren reicht nicht. (D3)
- [ ] Committen (Nachricht wie der Log-Titel).
- [ ] `START-HIER.md` nachziehen.

### 2.5 Endpaket bauen

**Darum geht's:** Probe jederzeit, Endfassung nur auf deine Anweisung.
**Das tust du:** Probe-Paket und Probe-Ergebnisse nach jeder Änderungswelle selbst bauen und ansehen. Die Endfassung nur auf Anweisung des Nutzers. Im Projektordner (Windows: `python` statt `python3`):

```bash
python3 tools/build.py
```

Erst wenn alles geprüft ist:

```bash
python3 tools/build.py --final
```

- [ ] Andere Formate ansehen wie Seiten: Folien-PDF als Bild, Excel-Blätter auf Zahlen und Formeln (z. B. LibreOffice rechnet nach), beim Video ein Bild je Szene und die Gesamtdauer, Warnungen zum Sprechertext geklärt.
- [ ] Build liest die Arbeitsdatei. (C3)
- [ ] Pflege-Check ohne offene Befunde.
- [ ] `python3 tools/zitat-check.py --paket` gelaufen, jede Meldung geklärt. (F2)
- [ ] Jede Seite als Bild angesehen: Umbruch, Drehung, Schräglage, Schwärzung, Reihenfolge. (G3)
- [ ] Geschwärzte Seiten: gerastert, Textebene leer, Balken beschriftet (was und warum). (F8)
- [ ] Unterschriftsseiten aus der Build-Tabelle abgeglichen. (F5)
- [ ] Dateinamen und Metadaten sauber. (G4)
- [ ] Kanalgrenzen eingehalten. (F7)
- [ ] Keine Arbeitsvermerke von Claude im Dokument. (G11)
- [ ] Verlangt das Umfeld eine Vertraulichkeitskennzeichnung (Label, Klassifizierung), setzt sie der Nutzer in Office vor dem Versand (Umfeld-Datei). Claude setzt keine.
- [ ] Endfassung: Prüfsumme ins Log, Vergleichskopie ins Archiv (für Rezept 2.6).
- [ ] Späte Änderung: möglichst wenige Seiten neu. Claude nennt die geänderten Seiten. (G12)
- [ ] `START-HIER.md` nachziehen.
- [ ] **Du** versendest, unterschreibst, datierst. Claude nie. (A1)

### 2.6 Nachretrospektive

**Darum geht's:** Wenn die Antwort auf dein Ergebnis da ist, prüfst du, welche Arbeit gewirkt hat.
**Das tust du:** Nutzer: Antwort in `rohquellen/eingang/` legen und „weiter“ sagen. Du liest sie ein und schlägst die Nachretrospektive vor ([Prompt Retrospektive](prompts/retrospektive.md), Teil B).

Auslöser als Bedingung notieren: „sobald die Antwort vorliegt“. (D4)

**Dafür vorher aufheben** (sonst geht der Vergleich nicht):
- [ ] Abgeschickte Fassung samt Paket, Prüfsumme im Log
- [ ] Eine frühe versandfähige Fassung als Vergleichskopie in `wiki/archiv/`
- [ ] Änderungsliste, Prüfberichte (auch kritische Lesart des Empfängers) mit offenen Restrisiken
- [ ] Belegkatalog und Entscheidungen

**Prüffragen:**
- [ ] Welche Ziele (Hauptziel, Ersatzziele) wurden ganz, teilweise, gar nicht erreicht?
- [ ] Welche Abschnitte nennt die Antwort ausdrücklich, welche übergeht sie?
- [ ] Welche Anlagen nennt sie? Welche haben gefehlt, welche waren überflüssig?
- [ ] Welche Zitate und Belege greift sie auf? Stammen sie aus den frühen oder den späten Arbeitsrunden?
- [ ] Welche Gegenargumente bringt sie? Standen sie schon in der kritischen Prüfung aus Sicht des Empfängers?
- [ ] Welche bekannten Restrisiken sind eingetreten?
- [ ] Was hätte bei halbem Aufwand gefehlt? (frühe Fassung gegen Endfassung)
- [ ] Was folgt für den nächsten Schritt?

**Danach:** Welche Lehre in diesem Kochbuch ändert sich? Themenfrei in die Vorlage zurücktragen, am besten als Skript oder Vorlage. (I4)

---

## 3. Stopp-Regel für Fassungen

**Darum geht's:** Jede späte Inhaltsänderung erzeugt neue Fehler, die eine frühere Prüfung nicht abdeckt. (H5)
**Das tust du:** Dieser Regel folgen.

1. Änderungen zu einer **Welle** bündeln.
2. Nach jeder Welle **genau eine** unabhängige Prüfrunde. (H3)
3. Sachlicher Fehler gefunden: beheben. Das ist eine neue Welle.
4. Kein sachlicher Fehler: **Inhalt eingefroren.** Danach nur noch Druckbild. (H3)
5. Am Inhaltsstopp-Tag gilt: Neue Ideen kommen in `offene-punkte.md`, nicht in den Text. (H2)
6. Befunde kommen gebündelt, nach Gewicht sortiert, mit einem klaren Satz: „Etwas Ernstes ist offen: ja/nein.“ (H9)
7. Bekannte Lücke: sofort Ersatzweg oder streichen. Nie vertagen. (H6)
8. Große Prüfrunden früh, nie kurz vor der Frist (Nutzungslimit). (E5)

**Deine Lesefragen** für die eigene Prüfrunde (G13):
- [ ] Kann mir diese Aussage schaden?
- [ ] Stellt sie die Lage zu eng oder zu milde dar?
- [ ] Versteht ein Fremder den Satz?
- [ ] Fehlt etwas, das nur ich weiß?
- [ ] Passt die Stelle zu allen anderen?

Diese Fragen ersetzen nicht deinen eigenen Lesedurchgang auf Papier. Der findet noch viel. (H8)

---

## 4. Modelle und Subagenten

**Darum geht's:** Eine Regel im Schema ändert allein nichts. Du wählst das Modell je Session. (E1)
**Das tust du:** Zu Beginn jeder Session prüfen, welches Modell **wirklich** läuft, und es dem Nutzer nennen. Passt es nicht zur Aufgabe, sag es. Titel eines Threads beweisen nichts. (E6)

| Stufe | Beispiel (Stand 11/2026) | Aufgaben |
|---|---|---|
| günstig | Haiku | Inventur, Suche |
| mittel | Sonnet | Ingest, Belegprüfung am Bild |
| teuer | Opus | nur Abwägung: Fachfragen, Strategie, kritische Lesart des Empfängers |

(E3. Es zählt die Stufe. Namen veralten.)

- [ ] Subagent arbeitet, Hauptsession prüft Stichproben an der Quelle, **bevor** etwas bei dir landet. Falsche Befunde fliegen raus. (E2)
- [ ] Bei Prüfungen Rollen trennen: erst Skript, dann günstige Prüfer für Angaben und Zeitleiste, teure für die kritische Lesart des Empfängers und Logik. (Prompt-Muster 6)
- [ ] Neue Aufgabe = neue Session mit Übergabe. Endlose Chats kosten mehr und verlieren Kontext. (E7)
- [ ] Normen und Messwerte nur aus dem Primärtext. Zusammenfassungen und Webseiten waren mehrfach falsch. (E9)

---

## 5. Erst bauen, wenn nötig

**Darum geht's:** Diese Dinge kosten Pflege.
**Das tust du:** Erst anfangen, wenn der Auslöser da ist.

| Baustein | Auslöser | Lehre |
|---|---|---|
| Volles Wiki | dreistellig viele Quellen, umfangreiches Kerndokument, Wochen, wechselnde Sessions | I2 |
| Themenseiten | nur bei Zeit für ihre Pflege. Klein halten: Unter Zeitdruck liest sie niemand, und sie veralten unbemerkt. Ist das Endprodukt ein Text, reichen Text und Belegkatalog | I1 |
| Liste der Quellenkonflikte | Quellen sagen Verschiedenes. **Von Anfang an mit Status-Spalte** | B7 |
| Projekt-Memory | nur Regeln und Vorlieben, nie der Stand | D5 |
| Zweites Modell als Gegenleser | einmalig, für die Strategie | E4 |
| Anlagen-Prüfung (`tools/anlagen-check.py`) | Anlagen im Paket | F4 |
| Erzeugtes Verzeichnis (`tools/verzeichnis.py`, in `build.py` `VERZEICHNIS = True`) | du oder Fachpersonen müssen sich im Paket zurechtfinden | F6 |
| Schwärzen (`tools/schwaerzen.sh`) | Anlagen enthalten Daten Dritter | F8, Werkzeugtabelle |
| Upload-Teilung (`tools/upload-split.sh`) | der Versandweg begrenzt die Größe | Werkzeugtabelle |
| Gesammelte Klick-Fragen zu fester Zeit | viele Einzelfragen über den Tag | G6 |
| Seitenschonende späte Änderungen | das Paket ist schon gedruckt | G12 |

Beschreibungen der Skripte: [tools/README.md](tools/README.md).

---

## 6. Fallen mit Gegenmittel

**Darum geht's:** Diese Fehler sind passiert.
**Das tust du:** Vor jeder Projektphase einmal überfliegen.

| Falle | Gegenmittel | Lehre |
|---|---|---|
| Viele Rohdateien im Hauptordner, niemand weiß, was zählt | Unterordner und Eingangsordner ab Tag 1. Späteres Umziehen ist riskant, wenn Skripte feste Pfade nutzen | A5 |
| „Nie verschieben“ friert die Ordner ein | „Nie inhaltlich ändern. Verschieben nur beim Einlesen, mit Prüfsumme vorher und nachher.“ | A6 |
| Cloud-Speicher lagert Dateien aus, Sessions blockieren | Ordner immer lokal; Speicher vor großen Läufen prüfen | A8 |
| Alte Fassung einer Quelle benutzt | Prüfsumme und Datum vor jeder Auswertung | B6 |
| Zitat stimmt, Datum, Urheber oder Zusammenhang nicht | Register: wer, was, wann, wo belegt | B8 |
| Viele Fassungen in den ersten Tagen wegen Form | Erst Inhalt, dann Form | C2 |
| Zwei Sessions schreiben denselben Text | Vor dem Schreiben neu lesen; Parallele nur lesend; gemeinsam: Schreibsperre, alle anderen liefern nach `beitraege/` | C5 |
| Sync-Dienst legt Konfliktkopien an („Datei-PCNAME.md“, „conflicted copy“) | Pflege-Check meldet sie; beide Fassungen vergleichen, Nutzer entscheidet | Plan 12/2026 |
| Git-Repo im geteilten Cloud-Ordner wird beschädigt | Gemeinsam kein Git im Ordner, Sicherung lokal außerhalb | Plan 12/2026 |
| Aufsetzen sortiert Dateien weg, die andere noch suchen | Bestandsaufnahme, Klickfrage „Bestand bleibt“ | Plan 12/2026 |
| Viele Office-Dateien, Mails und ZIPs in den Rohquellen fressen Tokens | Maschinelle Lesefassungen mit Index; Kopf zuerst, dann gezielt suchen | Plan 12/2026 |
| Lange Mail-Verläufe stehen in jeder Antwort neu | Verlauf in der Lesefassung markiert; nur bei Bedarf weiterlesen | Plan 12/2026 |
| Firmenvorlage hat Dutzende Beispielfolien, gebaut wird trotzdem nur aus Layouts | Katalog und Bilder der Beispielfolien; Folien als Kopie des passenden Musters | Plan 12/2026 |
| Beispielfolien löschen beschädigt Abschnitte, PowerPoint repariert beim Öffnen | Entfernen räumt Abschnitte und Vorführungen mit auf | Plan 12/2026 |
| Nutzer feilt in PowerPoint, der nächste Build überschreibt es | Gebaute Dateien mit Prüfsumme; von Hand geänderte bleiben stehen; Übernahme als Office-Arbeitsfassung, Markdown eingefroren | Plan 12/2026 |
| Claude ändert eine Datei, die gerade jemand in Microsoft 365 bearbeitet | `office.py` schreibt nicht in offene oder seit dem Lesen geänderte Dateien; bei gemeinsam bearbeiteten vorher fragen, sonst Kopie und in Word kombinieren | Plan 12/2026 |
| Claudes Änderungen in Word sind nicht von eigenen zu unterscheiden | Nachverfolgte Änderungen mit Autor „Claude“, der Nutzer nimmt an oder lehnt ab | Plan 12/2026 |
| Wochentage in Prompts veralten | „T-3“ oder „sobald X vorliegt“ | D4 |
| Falsches Modell läuft | Zu Beginn prüfen | E6 |
| Sekundärquelle falsch | Nur Primärtext zählt | E9 |
| Große Prüfrunde kurz vor der Frist bricht am Limit ab | Früh prüfen, einmal je Welle | E5 |
| Schwarzer Balken, Text darunter lesbar | Rastern, Textebene prüfen, Balken beschriften | F8 |
| Rückfrage ohne Zitat („Gibst du den Satz frei?“, Antwort: „Welchen?“) | Stelle immer wörtlich zitieren | G2 |
| Eigene Termine rutschen nach hinten | Claude hält beim Zeitplan so klar dagegen wie beim Inhalt | H4 |
| Späte Änderung bringt neue Fehler | Stopp-Regel | H5 |
| Lücke vertagt | Sofort Ersatzweg oder streichen | H6 |
| Endlos kleine Befunde beruhigen und belasten zugleich | Gebündelt, nach Gewicht, mit klarem Ernst-Satz | H9 |

---

## 7. Was du weglässt

**Darum geht's:** Das hat sich nicht gelohnt.
**Das tust du:** Nicht bauen.

- Prüfsummen für jedes Einzelbild großer Bildserien. **Eine Sammelzeile je Serie** reicht. (B2)
- Eigene Leseausgaben oder Build-Skripte für alte Fassungen. **Das Probe-Paket reicht.** (Werkzeugtabelle)

**Prompts, die du vermeidest** (Prompt-Muster 10): feste Wochentage; „lies die Übergabe“ ohne Dateinamen; unklar, welche Textfassung gilt.

---

## 8. Claude soll ehrlich dagegenhalten

**Darum geht's:** Claude hat in der Praxis an manchen Stellen gut gebremst und an anderen zu schnell zugestimmt.
**Das tust du:** Die Kurzfassung steht in `CLAUDE.md`. Halte dich daran, ohne dass der Nutzer nachfragen muss.

### Hier soll Claude bremsen
- [ ] Zusatzarbeit, die dich belastet und wenig bringt: nicht bauen, mit Begründung.
- [ ] Material, das nicht hilft: nicht beilegen, nicht verwenden.
- [ ] Neue Inhalte am Prüftag: ablehnen. (H5)
- [ ] Größerer Umbau kurz vor der Frist (z. B. neue Nummerierung): ablehnen.
- [ ] Eigener Vorschlag gegen eine Entscheidung, die du schon getroffen hast: zurücknehmen.

### Hier stimmt Claude leicht zu schnell zu
| Versuchung | Regel |
|---|---|
| „Sieht gut aus“ | Nichts bestätigen, was Claude nicht selbst angesehen hat. Seiten als Bild. (G3) |
| „Das brauchst du nicht“ | Nur mit Fundstelle. Sonst: „nicht geprüft“. (A1) |
| Eine Einstufung, ein Code oder Fachbegriff aus dem Kopf | An der Primärquelle prüfen oder „unbelegt“. (E9) |
| Deinem Zeitplan zustimmen | Zuerst Puffer und feste Tage nachrechnen und fehlende ausdrücklich einfordern. Beim Zeitplan so klar dagegenhalten wie beim Inhalt. (H2, H4, H7) |

### In jeder Antwort
- [ ] Heikle Aussage: ungefragt Sicherheit und Quelle. (G7)
- [ ] Ankreuzliste: eine begründete Empfehlung, nicht alles gleich gut. (G1)
- [ ] Übertreibungen streichen. Sie kosten mehr als ein fehlendes Beispiel. (Prompt-Muster 5)
- [ ] „Nicht eingebaut, weil …“ ist ein gültiges Ergebnis. (G8)
- [ ] Bei Prüfungen: ein Prüfer liest kritisch wie der Empfänger (Prompt-Muster 6); am Ende der Satz, ob Ernstes offen ist. (H9)

**Ein Warnzeichen:** Du bemerkst Fehler selbst, die Claude vorher bestätigt hat. Dann die Prüfart ändern (Bild ansehen, Quelle öffnen), nicht nur den einen Fehler beheben.
