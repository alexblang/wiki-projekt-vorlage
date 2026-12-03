# Profil: video

**Für:** Erklär- oder Präsentationsvideo. Standard ist das Drehbuch-Paket; ein Rohvideo zum Abstimmen gibt es auf Wunsch.

## Arbeitsfassung `wiki/drehbuch.md`
```
# Titel des Videos

Ziel, Publikum, Länge, Ton (ein Absatz).

## Szene 1: Einstieg
- Dauer: 6 s
- Bild: was zu sehen ist (Beschreibung oder Bildprompt)
- Bilddatei: rohquellen/bilder/titel.jpg
- Einblendung: Kurzer Text auf dem Bild
- Sprechertext: Was gesprochen wird. Längerer Text darf
  eingerückt in der nächsten Zeile weitergehen.
```
- Eine `##`-Überschrift ist eine Szene. Felder als Liste `- Name: Wert`; `Bilddatei` ist optional (Pfad ab Projektordner).
- Sprechtempo etwa 2,2 Wörter je Sekunde (Annahme für Deutsch, in `VIDEO` einstellbar). Der Build warnt, wenn ein Sprechertext nicht in die geplante Dauer passt.
- Fakten im Sprechertext tragen ihre Fundstelle als Kommentar `<!-- Quelle: … -->` (wird nicht gedruckt).

## Build
`{"name": "video", "format": "video", "quelle": "wiki/drehbuch.md", "ausgaben": ["pdf", "sprechertext", "mp4"]}`.
- `pdf`: Drehbuch zum Lesen und Abstimmen.
- `sprechertext`: reiner Text je Szene zum Einsprechen, mit Gesamtdauer.
- `mp4`: Rohvideo. Je Szene eine Bildkarte (Einblendung, auf Wunsch über der Bilddatei), Dauer aus dem Drehbuch. Ton aus `rohquellen/ton/szene-01.m4a` usw., wenn vorhanden. Auf dem Mac mit `"sprachausgabe": True` in `VIDEO` liest die Systemstimme vor. Braucht ffmpeg und einen Browser.

## Prüfperspektiven (Endprüfung)
Zuschauer ohne Vorwissen (versteht man es ohne Ton? ohne Bild?), Auftraggeber (Kernbotschaft in den ersten zehn Sekunden?), Sprecher (lässt sich der Text sprechen?).

## Grenzen
Das Rohvideo ist ein Abstimmungsstand, kein fertiger Film: kein Schnitt, keine Musik, keine Animation. Für den fertigen Film gehen Drehbuch, Sprechertext und Bilder an ein Schnittprogramm oder einen Dienstleister.
