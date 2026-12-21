// Visão offline da Claudete: ler prints/imagens sem internet.
//  - lerTexto(): texto exato da imagem com o reconhecimento de texto da Apple (ferramentas/ler-texto.swift)
//  - imagensDoTexto(): acha os anexos de imagem citados na mensagem (entrada/…png)
//  - base64(): a imagem pronta pra mandar pro modelo local que enxerga (gemma3)
import fs from 'node:fs';
import path from 'node:path';
import { execFile } from 'node:child_process';

const DIR = path.dirname(new URL(import.meta.url).pathname);
const FONTE = path.join(DIR, 'ferramentas', 'ler-texto.swift');
const BIN = path.join(DIR, 'ferramentas', 'ler-texto');
const EXT = /\.(png|jpe?g|heic|webp|gif|bmp|tiff?)$/i;

const rodar = (cmd, args, timeout) => new Promise((ok, falha) =>
  execFile(cmd, args, { timeout, maxBuffer: 4e6 }, (e, out, err) => (e ? falha(new Error(String(err || e.message).trim())) : ok(out))));

let compilando = null;
async function garantirLeitor() {
  const precisa = !fs.existsSync(BIN) || fs.statSync(BIN).mtimeMs < fs.statSync(FONTE).mtimeMs;
  if (!precisa) return;
  compilando ??= rodar('swiftc', ['-O', FONTE, '-o', BIN], 240000).finally(() => (compilando = null));
  await compilando;
}

// caminhos de imagem citados na mensagem (anexos da Claudete ficam em entrada/; aceita qualquer caminho absoluto que exista)
export function imagensDoTexto(texto = '') {
  const achados = String(texto).match(/\/[^\n"'`<>|]+?\.(?:png|jpe?g|heic|webp|gif|bmp|tiff?)\b/gi) || [];
  return [...new Set(achados.map((c) => c.trim()))].filter((c) => EXT.test(c) && fs.existsSync(c)).slice(0, 4);
}

export async function lerTexto(caminhos) {
  if (!caminhos.length) return [];
  await garantirLeitor();
  const res = [];
  for (const c of caminhos) {
    try { res.push({ caminho: c, texto: (await rodar(BIN, [c], 60000)).trim() }); }
    catch (e) { res.push({ caminho: c, texto: '', erro: e.message }); }
  }
  return res;
}

// o Ollama aceita PNG/JPEG; HEIC/WEBP etc. viram JPEG com o "sips" do próprio Mac
export async function base64(caminho) {
  let arq = caminho;
  if (!/\.(png|jpe?g)$/i.test(caminho)) {
    arq = path.join('/tmp', 'claudete-img-' + path.basename(caminho) + '.jpg');
    await rodar('sips', ['-s', 'format', 'jpeg', caminho, '--out', arq], 30000);
  }
  return fs.readFileSync(arq).toString('base64');
}
