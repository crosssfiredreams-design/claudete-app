// Visão offline da Claudete: ler prints/imagens sem internet.
//  - lerTexto(): texto exato da imagem com o leitor do próprio sistema (Mac: ferramentas/ler-texto.swift · Windows: o que já vem nele)
//  - imagensDoTexto(): acha os anexos de imagem citados na mensagem (entrada/…png)
//  - base64(): a imagem pronta pra mandar pro modelo local que enxerga (gemma3)
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { WIN, TEMP, lerTextoWindows, paraJpeg } from './sistema.mjs';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const BIN = path.join(DIR, 'ferramentas', 'ler-texto'); // já vai pronto (ferramentas/montar-programas-mac.mjs)
const EXT = /\.(png|jpe?g|heic|webp|gif|bmp|tiff?)$/i;

const rodar = (cmd, args, timeout) => new Promise((ok, falha) =>
  execFile(cmd, args, { timeout, maxBuffer: 4e6 }, (e, out, err) => (e ? falha(new Error(String(err || e.message).trim())) : ok(out))));

// caminhos de imagem citados na mensagem (anexos da Claudete ficam em entrada/; aceita qualquer caminho absoluto que exista)
export function imagensDoTexto(texto = '') {
  const achados = String(texto).match(/(?:\/|\b[A-Za-z]:\\)[^\n"'`<>|]+?\.(?:png|jpe?g|heic|webp|gif|bmp|tiff?)\b/gi) || [];
  return [...new Set(achados.map((c) => c.trim()))].filter((c) => EXT.test(c) && fs.existsSync(c)).slice(0, 4);
}

export async function lerTexto(caminhos) {
  if (!caminhos.length) return [];
  const res = [];
  for (const c of caminhos) {
    try { res.push({ caminho: c, texto: (WIN ? await lerTextoWindows(c) : await rodar(BIN, [c], 60000)).trim() }); }
    catch (e) { res.push({ caminho: c, texto: '', erro: e.message }); }
  }
  return res;
}

// o Ollama aceita PNG/JPEG; HEIC/WEBP etc. viram JPEG com o conversor do próprio sistema
export async function base64(caminho) {
  let arq = caminho;
  if (!/\.(png|jpe?g)$/i.test(caminho)) {
    arq = path.join(TEMP, 'claudete-img-' + path.basename(caminho) + '.jpg');
    await paraJpeg(caminho, arq);
  }
  return fs.readFileSync(arq).toString('base64');
}
