#!/usr/bin/env python3
"""Prueft, welche Programme auf diesem Rechner da sind und welche Ausgaben damit gehen. Aendert und installiert nichts.
Start: python3 tools/umgebung.py   (Windows: python tools\\umgebung.py)
Exit 0 = alles fuer die Grundausstattung da, 1 = etwas fehlt (Liste mit Installationsbefehl)."""
import importlib.util, os, platform, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SYSTEM = {"Darwin": "macos", "Windows": "windows"}.get(platform.system(), "linux")

# Programm: (Pruefung, Installationsbefehl macOS, Windows, Linux, wofuer)
PROGRAMME = {
    "poppler": (lambda: shutil.which("pdftotext") and shutil.which("pdfinfo") and shutil.which("pdftoppm"),
                "brew install poppler", "winget install oschwartz10612.Poppler", "apt install poppler-utils",
                "PDFs lesen, Seiten als Bild, Pakete pruefen"),
    "pandoc": (lambda: shutil.which("pandoc"), "brew install pandoc", "winget install JohnMacFarlane.Pandoc",
               "apt install pandoc", "Word, PowerPoint, freie Formate, Bestand aus Word uebernehmen"),
    "ImageMagick": (lambda: shutil.which("magick"), "brew install imagemagick", "winget install ImageMagick.ImageMagick",
                    "apt install imagemagick", "Scans im Paket, Schwaerzen"),
    "ffmpeg": (lambda: shutil.which("ffmpeg") and shutil.which("ffprobe"), "brew install ffmpeg", "winget install Gyan.FFmpeg",
               "apt install ffmpeg", "Rohvideo"),
    "Browser (Edge/Chrome)": (lambda: __import__("md2pdf").browser(), "Google Chrome installieren",
                              "Edge ist vorinstalliert", "apt install chromium", "PDF unter Windows, Folien-PDF, Bildkarten fuers Video"),
    "Swift (nur macOS)": (lambda: shutil.which("swiftc"), "xcode-select --install", "nicht noetig", "nicht noetig",
                          "PDF-Briefsatz unter macOS"),
    "LibreOffice": (lambda: shutil.which("soffice") or shutil.which("libreoffice") or os.path.exists(
                        "/Applications/LibreOffice.app") or os.path.exists(r"C:\Program Files\LibreOffice\program\soffice.exe"),
                    "brew install --cask libreoffice", "winget install TheDocumentFoundation.LibreOffice",
                    "apt install libreoffice", "Folien-PDF im Design der Mastervorlage (Windows: PowerPoint reicht)"),
    "PowerPoint (nur Windows)": (lambda: SYSTEM == "windows" and (os.path.exists(r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE")
                                 or os.path.exists(r"C:\Program Files (x86)\Microsoft Office\root\Office16\POWERPNT.EXE")),
                                 "nicht noetig", "Microsoft Office", "nicht noetig", "Folien-PDF im Design der Mastervorlage"),
    "Word (nur Windows)": (lambda: SYSTEM == "windows" and (os.path.exists(r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE")
                           or os.path.exists(r"C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE")),
                           "nicht noetig", "Microsoft Office", "nicht noetig", "PDF aus einem Word-Dokument in dokumente/"),
    "python-docx (Python)": (lambda: importlib.util.find_spec("docx"), "pip3 install python-docx", "py -m pip install python-docx",
                             "pip3 install python-docx", "Word-Arbeitsfassung lesen und mit nachverfolgten Aenderungen bearbeiten"),
    "python-pptx (Python)": (lambda: importlib.util.find_spec("pptx"), "pip3 install python-pptx", "py -m pip install python-pptx",
                             "pip3 install python-pptx", "PowerPoint, auch im Design einer Mastervorlage"),
    "olefile (Python)": (lambda: importlib.util.find_spec("olefile"), "pip3 install olefile", "py -m pip install olefile",
                         "pip3 install olefile", "Outlook-Mails (.msg) lesen"),
    "Texterkennung (tesseract)": (lambda: shutil.which("tesseract") or os.path.exists(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
                                  "brew install tesseract tesseract-lang", "winget install --id UB-Mannheim.TesseractOCR --exact",
                                  "apt install tesseract-ocr tesseract-ocr-deu", "Scans und Fotos ohne Textebene lesen (optional)"),
    "openpyxl (Python)": (lambda: importlib.util.find_spec("openpyxl"), "pip3 install openpyxl", "py -m pip install openpyxl",
                          "pip3 install openpyxl", "Excel-Tabellen"),
}
# Ausgabe: noetige Programme
AUSGABEN = {
    "Lesen: PDF": ["poppler"],
    "Lesen: Word, PowerPoint, Excel": ["pandoc|python-docx (Python)", "python-pptx (Python)", "openpyxl (Python)"],
    "Lesen: Outlook-Mails (.msg)": ["olefile (Python)"],
    "Lesen: alte Formate (.doc, .ppt, .xls, .rtf, .odt)": ["LibreOffice"],
    "Lesen: Scans und Fotos": ["Texterkennung (tesseract)"],
    "PDF-Paket (schreiben)": ["poppler", "Swift (nur macOS)|Browser (Edge/Chrome)"],
    "Scans im Paket": ["poppler", "ImageMagick"],
    "dokument: PDF + Word": ["Swift (nur macOS)|Browser (Edge/Chrome)", "pandoc"],
    "praesentation: PowerPoint": ["python-pptx (Python)"],
    "praesentation: PDF im Design der Vorlage": ["python-pptx (Python)", "LibreOffice|PowerPoint (nur Windows)"],
    "praesentation: PDF schlicht (ohne Vorlage)": ["Browser (Edge/Chrome)"],
    "Office-Arbeitsfassung PowerPoint: lesen, aendern": ["python-pptx (Python)"],
    "Office-Arbeitsfassung Word: lesen, aendern": ["python-docx (Python)"],
    "Office-Arbeitsfassung: PDF": ["LibreOffice|PowerPoint (nur Windows)|Word (nur Windows)"],
    "tabelle: Excel": ["openpyxl (Python)"],
    "video: Drehbuch": ["Swift (nur macOS)|Browser (Edge/Chrome)"],
    "video: Rohvideo": ["ffmpeg", "Browser (Edge/Chrome)"],
    "frei: weitere Formate": ["pandoc"],
}
GRUND = ["poppler", "Swift (nur macOS)|Browser (Edge/Chrome)"]   # ohne das geht kein Projekt

def da(name):
    return any(bool(PROGRAMME[n][0]()) for n in name.split("|"))

def main():
    print(f"Rechner: {platform.system()} {platform.release()}, Python {platform.python_version()}")
    if sys.version_info < (3, 9):
        print("FEHLT: Python ab 3.9")
    spalte = {"macos": 1, "windows": 2, "linux": 3}[SYSTEM]
    fehlt = []
    for n, eintrag in PROGRAMME.items():
        ok = bool(eintrag[0]())
        if not ok and ((n.startswith("Swift") and SYSTEM != "macos") or (n.startswith(("PowerPoint", "Word")) and SYSTEM != "windows")):
            continue
        print(f"  {'da   ' if ok else 'fehlt'}  {n}: {eintrag[4]}")
        if not ok:
            fehlt.append((n, eintrag[spalte]))
    print("\nAusgaben:")
    for a, noetig in AUSGABEN.items():
        luecke = [n for n in noetig if not da(n)]
        print(f"  {'geht ' if not luecke else 'fehlt'}  {a}" + (f" (braucht: {', '.join(luecke)})" if luecke else ""))
    if fehlt:
        print("\nInstallieren (nur wenn das Format gebraucht wird; Claude installiert nichts selbst):")
        for n, befehl in fehlt:
            print(f"  {n}: {befehl}")
    grund_ok = all(da(n) for n in GRUND)
    print("\nGrundausstattung " + ("vollstaendig." if grund_ok else "UNVOLLSTAENDIG (siehe oben)."))
    sys.exit(0 if grund_ok else 1)

if __name__ == "__main__":
    main()
