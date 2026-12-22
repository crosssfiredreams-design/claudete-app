// Lê o texto de uma imagem (print) com o reconhecimento de texto da Apple (Vision), 100% offline.
// Uso: ler-texto <imagem> [<imagem> ...]   → imprime o texto de cada uma, linha por linha.
// Mudou este arquivo? Rode ferramentas/montar-programas-mac.mjs (o programa vai pronto no pacote).
import Foundation
import Vision
import AppKit

for caminho in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: caminho),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("[não consegui abrir \(caminho)]"); continue
    }
    let pedido = VNRecognizeTextRequest()
    pedido.recognitionLevel = .accurate
    pedido.recognitionLanguages = ["pt-BR", "en-US"]
    pedido.usesLanguageCorrection = true
    do {
        try VNImageRequestHandler(cgImage: cg, options: [:]).perform([pedido])
        // ordena de cima pra baixo, da esquerda pra direita
        let linhas = (pedido.results ?? []).sorted {
            abs($0.boundingBox.midY - $1.boundingBox.midY) > 0.01 ? $0.boundingBox.midY > $1.boundingBox.midY : $0.boundingBox.minX < $1.boundingBox.minX
        }.compactMap { $0.topCandidates(1).first?.string }
        print(linhas.joined(separator: "\n"))
    } catch {
        print("[erro ao ler \(caminho): \(error.localizedDescription)]")
    }
}
