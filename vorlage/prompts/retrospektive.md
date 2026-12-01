# Prompt: Retrospektive

**Darum geht's:** Lehren sichern, während sie frisch sind.
**Das tust du:**
- [ ] Teil A: nach dem Versand; Teil B: sobald die Antwort vorliegt
- [ ] Neue Session, Modell: teuer (Opus)
- [ ] Den passenden Block kopieren

## Teil A: Bilanz
```
<einstieg>
Lies wiki/overview.md, wiki/log.md, wiki/aenderungen.md, wiki/entscheidungen.md.
</einstieg>
<auftrag>
Bilanz aus den Blickwinkeln: Schema, Belege, Fassungen, Übergaben, Modelle und Kosten, Werkzeuge,
meine Rolle, Endprodukt, Aufwand gegen Nutzen, Zeitplan, Beinahe-Fehler, hat Claude genug dagegengehalten.
Benenne offen, was schlecht lief, auch deinen Anteil. Jede Aussage mit Fundstelle.
</auftrag>
<ergebnis>
wiki/retrospektive.md (in index eintragen). Darin ein eigener Abschnitt „Übertragbare Lehren“:
themenfrei, ohne Namen und persönliche Angaben, je Lehre eine Marke
[Tag 1] / [ab Größe X] / [Falle] / [weglassen]. Dazu bewährte Prompt-Muster und Werkzeuge.
</ergebnis>
```

## Teil B: Nachretrospektive
**Vorher:** Antwort in `rohquellen/eingang/` legen.

```
<einstieg>
Lies wiki/overview.md, dann KOCHBUCH.md Rezept 2.6. Die Antwort auf unser Ergebnis liegt vor: {{DATEI}}.
Abgeschickte Fassung: {{ENDFASSUNG}}. Frühe Vergleichsfassung: {{FRUEHE_FASSUNG}}.
Prüfberichte: {{PRUEFBERICHTE}}. Dazu wiki/aenderungen.md, wiki/quellen/belegkatalog.md, wiki/entscheidungen.md.
</einstieg>
<auftrag>
1. Lies die Antwort als neue Quelle ein (Ingest nach CLAUDE.md).
2. Folgeschritte und neue Fristen nennst du mir zuerst, ohne selbst zu entscheiden.
3. Beantworte jede Prüffrage aus Rezept 2.6. Nur mit Fundstelle. Trenne Belegtes von Vermutung:
   Dass etwas nicht erwähnt wird, beweist nicht, dass es wirkungslos war.
4. Welche Lehre aus wiki/retrospektive.md stimmt nicht mehr, welche ist neu?
</auftrag>
<ergebnis>
wiki/retrospektive.md themenfrei ergänzen und Änderungen an der Blueprint-Vorlage vorschlagen,
am besten als Skript oder Vorlage.
</ergebnis>
```
