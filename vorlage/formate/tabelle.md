# Profil: tabelle

**Für:** Vergleich, Budget, Kalkulation, Entscheidungsmatrix.

## Arbeitsfassung `wiki/<name>.md`
```
# Titel

Kurzer Text zur Einordnung (kommt nicht ins Blatt, nur ins PDF).

## Vergleich
| Kriterium | Gewicht | Option A | Option B |
|---|---|---|---|
| Kosten | 40 % | 1.200,00 € | 950,00 € |
| Summe | | =SUMPRODUCT(B2:B3,C2:C3) | |
```
- Jede `##`-Überschrift wird ein Blatt (höchstens 31 Zeichen). Darunter genau eine Tabelle; die erste Zeile ist der Kopf.
- Zahlen deutsch schreiben: `1.234,50`, `12 %`, `950,00 €`. Sie kommen als Zahl mit Format an.
- Formeln beginnen mit `=` und stehen in **englischer** Schreibweise mit Komma als Trenner, z. B. `=SUM(B2:B4)`. Zellbezüge zählen die Kopfzeile als Zeile 1. Formelergebnisse prüft der Nutzer in Excel; der Build rechnet nicht.
- Herkunft jeder Zahl als Fundstelle im Text unter der Tabelle oder in einer Spalte „Quelle“.

## Build
`{"name": "kalkulation", "format": "tabelle", "quelle": "wiki/kalkulation.md", "ausgaben": ["xlsx", "pdf"]}`. Braucht `openpyxl`.

## Prüfperspektiven (Endprüfung)
Controlling (jede Zahl belegt, Summen stimmen), Entscheider (was ist die Aussage?), Nachnutzer (versteht jemand die Tabelle ohne Erklärung?).

## Grenzen
Keine Diagramme, keine verbundenen Zellen, keine bedingte Formatierung. Wer das braucht, baut es danach in Excel; dann ist die `.xlsx` die Arbeitsfassung.
