// Monta os dois programinhas do Mac (abertura e leitor de prints) que vão PRONTOS no pacote.
// Só roda no Mac onde a Claudete é criada, depois de mudar um dos .swift: quem instala não precisa das ferramentas da Apple.
// Cada um serve para Mac com chip Apple e com Intel, do macOS 12 em diante.
//   node estudio/ferramentas/montar-programas-mac.mjs
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'claudete-swift-'));
const em = (n) => path.join(tmp, n);
for (const [fonte, pronto] of [['ferramentas/ler-texto.swift', 'ferramentas/ler-texto'], ['abertura-mac/abertura.swift', 'abertura-mac/Abertura']]) {
  for (const chip of ['arm64', 'x86_64']) execFileSync('swiftc', ['-O', '-target', `${chip}-apple-macos12.0`, path.join(APP, fonte), '-o', em(chip)], { stdio: 'inherit' });
  execFileSync('lipo', ['-create', em('arm64'), em('x86_64'), '-output', em('pronto')]);
  execFileSync('codesign', ['-f', '-s', '-', em('pronto')], { stdio: 'ignore' });
  fs.rmSync(path.join(APP, pronto), { force: true }); // arquivo novo: o Mac recusa programa assinado regravado por cima
  fs.copyFileSync(em('pronto'), path.join(APP, pronto)); fs.chmodSync(path.join(APP, pronto), 0o755);
  console.log('pronto:', pronto, fs.statSync(path.join(APP, pronto)).size, 'bytes');
}
fs.rmSync(tmp, { recursive: true, force: true });
