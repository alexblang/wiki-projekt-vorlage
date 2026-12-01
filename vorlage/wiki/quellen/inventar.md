# Inventar

> **Wozu:** Jede Rohquelle mit Prüfsumme. Findet Dubletten und still ersetzte Dateien.
> **Wann pflegen:** bei jedem Ingest, bevor die Quelle ausgewertet wird.
> Prüfsumme: `shasum -a 256 <Datei>` (erste 12 Zeichen). Pfad ab Projektordner.
> Große Bildserie: eine Sammelzeile mit Ordnerpfad und `/` am Ende, ohne Prüfsumme je Bild.
> Format genau so (Pfad in Backticks, sonst erkennt der Pflege-Check die Zeile nicht):
> `| \`rohquellen/ordner/2026-01-31_Absender_Dokumentart.pdf\` | 2026-01-31 | 1a2b3c4d5e6f | 3 | Link auf die Quellenseite | |`

| Pfad | Datum | SHA-256 (12) | Seiten | Quellenseite | Duplikat von / Notiz |
|---|---|---|---|---|---|
