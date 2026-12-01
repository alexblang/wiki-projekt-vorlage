// HTML-Datei -> A4-PDF mit Seitenumbruch (WebKit-Druck). Wird von md2pdf.py aufgerufen.
// Aufruf: html2pdf quelle.html ziel.pdf oben unten links rechts [seitenzahl]
//   Raender in Punkt; seitenzahl z. B. "Seite {k} von {n}" (leer oder weggelassen = keine Seitenzahlen)
import Cocoa
import PDFKit
import WebKit

let args = CommandLine.arguments
guard args.count == 7 || args.count == 8 else { fputs("Aufruf: html2pdf quelle ziel oben unten links rechts [seitenzahl]\n", stderr); exit(2) }
let muster = args.count == 8 ? args[7] : ""
let quelle = URL(fileURLWithPath: args[1])
let ziel = URL(fileURLWithPath: args[2])
let rand = args[3...6].map { CGFloat(Double($0) ?? 56) }
let papier = NSSize(width: 595.28, height: 841.89)
let breite = papier.width - rand[2] - rand[3]

// Schreibt die Seitenzahl unten rechts (im unteren Rand) auf jede Seite. Text und Textebene bleiben erhalten.
func nummerieren(_ url: URL) -> Bool {
    guard let doc = PDFDocument(url: url) else { return false }
    let n = doc.pageCount
    let tmp = url.deletingLastPathComponent().appendingPathComponent(".nummer-" + url.lastPathComponent)
    var box = CGRect(origin: .zero, size: papier)
    guard let ctx = CGContext(tmp as CFURL, mediaBox: &box, nil) else { return false }
    let schrift: [NSAttributedString.Key: Any] = [.font: NSFont(name: "Helvetica", size: 9) ?? NSFont.systemFont(ofSize: 9),
                                                  .foregroundColor: NSColor.black]
    for i in 0..<n {
        guard let seite = doc.page(at: i) else { return false }
        var b = seite.bounds(for: .mediaBox)
        ctx.beginPage(mediaBox: &b)
        seite.draw(with: .mediaBox, to: ctx)
        let text = NSAttributedString(string: muster.replacingOccurrences(of: "{k}", with: "\(i + 1)")
                                                    .replacingOccurrences(of: "{n}", with: "\(n)"), attributes: schrift)
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)
        text.draw(at: NSPoint(x: b.width - rand[3] - text.size().width, y: rand[1] / 2 - text.size().height / 2))
        NSGraphicsContext.restoreGraphicsState()
        ctx.endPage()
    }
    ctx.closePDF()
    do { _ = try FileManager.default.replaceItemAt(url, withItemAt: tmp); return true }
    catch { try? FileManager.default.removeItem(at: tmp); return false }
}

final class Drucker: NSObject, WKNavigationDelegate {
    let ansicht = WKWebView(frame: NSRect(x: 0, y: 0, width: breite, height: papier.height))
    let fenster = NSWindow(contentRect: NSRect(x: 0, y: 0, width: breite, height: papier.height),
                           styleMask: [.borderless], backing: .buffered, defer: false)

    func start() {
        fenster.contentView = ansicht
        ansicht.navigationDelegate = self
        ansicht.loadFileURL(quelle, allowingReadAccessTo: quelle.deletingLastPathComponent())
    }

    func webView(_ w: WKWebView, didFinish navigation: WKNavigation!) {
        let info = NSPrintInfo(dictionary: [
            .jobDisposition: NSPrintInfo.JobDisposition.save,
            .jobSavingURL: ziel,
        ])
        info.paperSize = papier
        info.topMargin = rand[0]
        info.bottomMargin = rand[1]
        info.leftMargin = rand[2]
        info.rightMargin = rand[3]
        info.horizontalPagination = .clip
        info.verticalPagination = .automatic
        info.isHorizontallyCentered = false
        info.isVerticallyCentered = false
        let druck = w.printOperation(with: info)
        druck.showsPrintPanel = false
        druck.showsProgressPanel = false
        druck.view?.frame = w.bounds
        druck.runModal(for: fenster, delegate: self,
                       didRun: #selector(fertig(_:success:contextInfo:)), contextInfo: nil)
    }

    func webView(_ w: WKWebView, didFail navigation: WKNavigation!, withError error: Error) { abbruch(error) }
    func webView(_ w: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { abbruch(error) }
    func abbruch(_ error: Error) { fputs("Laden fehlgeschlagen: \(error)\n", stderr); exit(1) }

    @objc func fertig(_ operation: NSPrintOperation, success: Bool, contextInfo: UnsafeMutableRawPointer?) {
        if success && !muster.isEmpty && !nummerieren(ziel) {
            fputs("Seitenzahlen konnten nicht gesetzt werden\n", stderr); exit(1)
        }
        exit(success ? 0 : 1)
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let drucker = Drucker()
drucker.start()
app.run()
