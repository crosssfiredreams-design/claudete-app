// Abertura da Claudete por cima da área de trabalho (Mac).
// Abre uma janela invisível do tamanho da tela, sem fundo, que não pega clique,
// toca a animação (com som) e fecha sozinha no fim.
// Uso: Abertura <caminho do ver.html> "n=blocos&transparente&umavez"
import Cocoa
import WebKit
setvbuf(stdout, nil, _IOLBF, 0)   // registro sai na hora

final class Fim: NSObject, WKScriptMessageHandler {
  func userContentController(_ u: WKUserContentController, didReceive m: WKScriptMessage) {
    print("animação terminou")
    NSApp.terminate(nil)
  }
}

let args = CommandLine.arguments
guard args.count >= 2 else { print("uso: Abertura <ver.html> [consulta]"); exit(1) }
let pagina = URL(fileURLWithPath: args[1])
let consulta = args.count >= 3 ? args[2] : "n=blocos&transparente&umavez"

let app = NSApplication.shared
app.setActivationPolicy(.accessory)   // sem ícone no Dock

let tela = (NSScreen.main ?? NSScreen.screens[0]).frame
let janela = NSWindow(contentRect: tela, styleMask: .borderless, backing: .buffered, defer: false)
janela.isOpaque = false
janela.backgroundColor = .clear
janela.hasShadow = false
janela.level = .floating
janela.ignoresMouseEvents = true      // o clique passa pra área de trabalho
janela.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary]

let cfg = WKWebViewConfiguration()
cfg.mediaTypesRequiringUserActionForPlayback = []   // deixa o som tocar sozinho
let fim = Fim()
cfg.userContentController.add(fim, name: "abertura")
let web = WKWebView(frame: NSRect(origin: .zero, size: tela.size), configuration: cfg)
web.setValue(false, forKey: "drawsBackground")      // fundo transparente
janela.contentView = web

var partes = URLComponents(url: pagina, resolvingAgainstBaseURL: false)!
partes.query = consulta
web.loadFileURL(partes.url!, allowingReadAccessTo: pagina.deletingLastPathComponent())
janela.orderFrontRegardless()
print("janela aberta: \(Int(tela.width))x\(Int(tela.height))")

// segurança: fecha de qualquer jeito depois de 15 s
DispatchQueue.main.asyncAfter(deadline: .now() + 15) { NSApp.terminate(nil) }
app.run()
