# Wiki-Projekt-Vorlage

**Darum geht's:** Vorlage und Claude-Skill für Projekte mit Unterlagen und einem Ergebnis: Schreiben an eine Stelle, Strategie oder Konzept, Präsentation, Tabelle, Video oder ein freies Format. Leerer oder schon gefüllter Ordner, allein oder mit mehreren Personen in einem geteilten Ordner, auf macOS und Windows. Claude führt das Projekt-Wiki und den Nutzer; der Nutzer beantwortet nur Klickfragen.

## Inhalt
| Ordner | Was |
|---|---|
| `vorlage/` | wird in jedes neue Projekt kopiert: Schema (`CLAUDE.md`), Kochbuch, Gerüst, Prompts, Werkzeuge |
| `skill/wiki-projekt-start/` | Claude-Skill, setzt ein Projekt im leeren oder gefüllten Ordner auf |
| `docs/` | Pläne zur Weiterentwicklung |

## Einrichten auf einem Rechner (einmal)
```bash
git clone https://github.com/<konto>/wiki-projekt-vorlage.git ~/Developer/wiki-projekt-vorlage
```
```bash
mkdir -p ~/.claude/skills
```
```bash
ln -s ~/Developer/wiki-projekt-vorlage/skill/wiki-projekt-start ~/.claude/skills/wiki-projekt-start
```
**Windows** (PowerShell; Ordner-Verknüpfung statt Symlink, braucht keine Adminrechte):
```powershell
git clone https://github.com/<konto>/wiki-projekt-vorlage.git $HOME\Developer\wiki-projekt-vorlage
```
```powershell
New-Item -ItemType Directory -Force $HOME\.claude\skills
```
```powershell
cmd /c mklink /J "%USERPROFILE%\.claude\skills\wiki-projekt-start" "%USERPROFILE%\Developer\wiki-projekt-vorlage\skill\wiki-projekt-start"
```
Danach einmal `python $HOME\Developer\wiki-projekt-vorlage\vorlage\tools\umgebung.py`: zeigt, was für welche Ausgabe fehlt, mit `winget`-Befehl. PDF druckt unter Windows Edge (vorinstalliert).

Optional: `~/.config/wiki-projekt/umfeld.md` für diesen Rechner anlegen (Name für gemeinsame Projekte, Anrede, Notizsystem, Scanner, Vorgaben zum Versandweg; siehe `skill/wiki-projekt-start/SKILL.md`, Abschnitt „Umfeld-Datei“).

Danach: Projektordner wählen (leer oder mit Dateien), dort Claude Code starten, `/wiki-projekt-start` tippen.

## Regeln für dieses Repo
- **Nie Projektdaten** hier ablegen (Rohquellen, Entwürfe, Pakete, persönliche Angaben). Die Projekte liegen lokal in eigenen Ordnern. `.gitignore` sperrt die üblichen Orte zusätzlich.
- **Themenfrei:** keine Namen, Stellen, Kennzeichen, Fälle, keine persönlichen Vorlieben. Was nur für ein Umfeld gilt (Anrede, Scanner, Notizsystem, Versandweg), ist ein Platzhalter in `vorlage/CLAUDE.md` oder steht in der lokalen Umfeld-Datei `~/.config/wiki-projekt/umfeld.md`, die nie ins Repo kommt.
- **Änderungen testen** an einer Kopie in einem Testordner (`python3 vorlage/tools/aufsetzen.py <testordner>`), nie in der Vorlage selbst. Danach `python3 vorlage/tools/stil-check.py` auf die geänderten Dateien.
- **Arbeit:** eigene Kopie im Umfeld des Arbeitgebers, nach dessen Regeln. Keine Arbeitsinhalte in dieses Repo. Verbesserungen nur themenfrei und bewusst übertragen.

## Herkunft
Entstanden aus der Retrospektive eines abgeschlossenen Projekts (11/2026). Die Lehren stehen mit Kürzeln (A1, H3 …) in `vorlage/KOCHBUCH.md`.
