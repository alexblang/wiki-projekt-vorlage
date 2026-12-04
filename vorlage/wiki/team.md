# Team

> **Wozu:** Wer arbeitet am Projekt mit, in welcher Rolle. Nur bei „Zusammenarbeit: gemeinsam“.
> **Wann pflegen:** beim Aufsetzen und wenn jemand dazukommt oder geht.

| Name | Rolle | Arbeitet mit | Beiträge in |
|---|---|---|---|
| | schreibt (hält zeitweise die Schreibsperre) | Claude | `beitraege/<name>/` |

Rollen: **schreibt** (eigene Claude-Session, nimmt die Sperre), **liefert zu** (Unterlagen und Rückmeldungen, mit oder ohne Claude), **liest** (Probe-Ergebnisse in `ausgabe/`, Rückmeldung als Beitrag).

## Office-Dateien (`dokumente/`)
| Datei | Wer arbeitet darin | gemeinsam bearbeitet (Microsoft 365, gleichzeitig)? | Ort (OneDrive, SharePoint, Teams) |
|---|---|---|---|
| | | ja / nein | |

Ist eine Datei „gemeinsam bearbeitet“, fragt Claude vor der ersten Änderung einer Session, ob gerade jemand darin ist, und schreibt sonst in eine Kopie unter `beitraege/claude/`.

## Absprachen
- Schreibsperre: `python3 tools/sperre.py status`. Vorgabe 3 Stunden, abgelaufene darf übernommen werden. Sie gilt für das Wiki und für Claudes Änderungen an Office-Dateien, nicht für Menschen, die direkt in Office arbeiten.
- Wer entscheidet inhaltlich, wenn Beiträge sich widersprechen:
