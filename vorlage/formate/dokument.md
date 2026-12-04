# Profil: dokument

**Für:** Strategie, Konzept, Bericht, Entscheidungsvorlage. Längerer Text, der gelesen und weitergegeben wird.

## Arbeitsfassung `wiki/<name>.md`
Gerüst (Abschnitte weglassen, die nichts tragen):
```
# Titel
## Auf einen Blick          (drei bis fünf Sätze: Lage, Empfehlung, was jetzt zu entscheiden ist)
## Ausgangslage
## Ziel
## Optionen                 (je Option: was, Aufwand, Nutzen, Risiko)
## Bewertung                (Kriterien offen, gern als Tabelle)
## Empfehlung               (eine, mit der tragenden Annahme und was passiert, wenn sie kippt)
## Umsetzung                (Schritte, wer, bis wann)
## Offene Fragen
```
- Fakten mit Fundstelle wie immer. Setzungen und Ideen des Nutzers stehen als solche da („Annahme“, „Vorgabe des Auftraggebers“).
- Die Empfehlung steht vorn („Auf einen Blick“), nicht erst am Ende.

## Build
`{"name": "strategie", "format": "dokument", "quelle": "wiki/strategie.md", "ausgaben": ["pdf", "docx"]}`. Firmenvorlage: `formate/vorlagen/vorlage.docx`.

## Prüfperspektiven (Endprüfung)
Entscheider mit fünf Minuten Zeit, skeptische Fachperson, wer die Umsetzung tragen muss, Controlling (Zahlen, Annahmen).

## Grenzen
PDF wie beim Schreiben. Word über pandoc: Tabellen und Überschriften kommen sauber an, Feinsatz (Seitenumbrüche, Kopfzeilen) macht die Gestaltungsvorlage. Wer im Word-Dokument weiterarbeiten will: `tools/office.py uebernehmen strategie`; ab dann ist `dokumente/strategie.docx` die Arbeitsfassung, Claude ändert nur noch als nachverfolgte Änderung, und das PDF entsteht aus dem Word-Dokument.
