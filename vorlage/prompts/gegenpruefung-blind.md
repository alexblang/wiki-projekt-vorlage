# Prompt: Blinde Gegenprüfung

> **Noch nicht erprobt.** Diese Vorlage ist aus Einzellehren abgeleitet. Nach dem ersten Einsatz anpassen.

**Darum geht's:** Ein Leser ohne Vorwissen aus dem Projekt. Am besten ein **anderes Modell**, einmalig.
**Das tust du:**
- [ ] Neue Session. Anderes Modell als bei der Arbeit
- [ ] Keine Übergabe, keine früheren Prüfberichte mitgeben
- [ ] Für echte Blindheit: Dokument und Quellen in einen leeren Ordner kopieren und die Session dort starten. Im Projektordner lädt Claude `CLAUDE.md` (Ziel, Regeln) automatisch mit
- [ ] Block unten kopieren

```
<kontext>
Du bist ein unabhängiger Gegenleser. Ziel des Dokuments: {{ZIEL}}. Empfänger: {{EMPFAENGER}}.
</kontext>
<einstieg>
Lies nur: {{DOKUMENT}} und die Originalquellen unter {{QUELLORDNER}}.
Lies NICHT: wiki/overview.md, Log, Übergaben, Entscheidungen, frühere Prüfungen.
Die Regel „zuerst overview.md lesen“ gilt hier nicht. Du änderst keine bestehende Datei.
Fehlt dir eine Datei, sag es sofort.
</einstieg>
<auftrag>
1. Lies das Dokument wie der Empfänger, danach wie ein kritischer Leser, der Schwächen sucht.
2. Prüfe Strategie, Logik, Lücken, Aussagen, die schaden können.
3. Prüfe Stichproben der Zitate an der Primärquelle, auch Datum, Urheber, Zusammenhang.
   Ein umformuliertes Zitat in Anführungszeichen ist ein Fehler, auch wenn der Sinn stimmt.
4. Nenne Einwände offen. Lob ist kein Ergebnis.
</auftrag>
<ergebnis>
Neue Datei gegenpruefung-JJJJ-MM-TT.md (heutiges Datum; im Projektordner unter wiki/): die wichtigsten Einwände
nach Gewicht, je Einwand Stelle wörtlich, Grund, Vorschlag, Sicherheit, Fundstelle.
Am Ende ein Satz: Würdest du es so versenden, und wenn nein, warum? Im Chat nur dieser Satz und der Dateiname.
</ergebnis>
```

**Danach:** Datei nach `wiki/` legen (falls im leeren Ordner entstanden). Die Arbeits-Session prüft jeden Einwand an der Quelle und meldet „eingebaut / nicht eingebaut, warum“.
