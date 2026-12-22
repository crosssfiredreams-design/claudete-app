// Prepara a abertura para o WINDOWS: grava a mesma animação do Mac quadro a quadro, com fundo transparente, e junta tudo em
//   abertura-win/quadros.bin (as imagens PNG, uma atrás da outra) · quadros.json (tamanho de cada uma + luzes) · som.wav
// As luzes grandes (sombra e brilho atrás do mascote) não vão na imagem (pesariam muito): vão como números e o Windows desenha.
// Quem toca é abertura-win/abertura.ps1. Rodar de novo sempre que mudar public/abertura/blocos.js ou base.js:
//   node estudio/ferramentas/empacotar-abertura.mjs [nome]      (padrão: blocos; precisa do ffmpeg)
import { webkit } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PAGINA = pathToFileURL(path.resolve(AQUI, '../public/abertura/ver.html')).href;
const SAIDA = path.resolve(AQUI, '../abertura-win');
const nome = (process.argv.slice(2).find((a) => !a.startsWith('--')) || 'blocos').replace(/[^a-z]/g, '');
const L = 1280, A = 720, FPS = 30, JUNTOS = 5;
fs.mkdirSync(SAIDA, { recursive: true });

// Deixa o PNG leve sem perder a transparência suave: onde o ponto é quase invisível, a cor exata não aparece, então
// arredonda a cor mais forte ali (e só um pouquinho nas partes cheias). O PNG comprime muito melhor.
const ff = (args, entrada) => new Promise((ok, falha) => {
  const p = spawn('ffmpeg', ['-loglevel', 'error', '-threads', '1', ...args]), saiu = [];
  p.stdout.on('data', (d) => saiu.push(d)); p.on('error', falha);
  p.on('close', (c) => (c ? falha(new Error('ffmpeg saiu com ' + c)) : ok(Buffer.concat(saiu))));
  p.stdin.end(entrada);
});
async function simplificar(png) {
  const d = await ff(['-f', 'png_pipe', '-i', '-', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], png);
  for (let i = 0; i < d.length; i += 4) {
    const a = d[i + 3] >= 253 ? 255 : Math.round(d[i + 3] / 3) * 3;
    if (a < 3) { d[i] = d[i + 1] = d[i + 2] = d[i + 3] = 0; continue; }
    const passo = Math.max(3, Math.min(128, 900 / a));
    for (let c = 0; c < 3; c++) d[i + c] = Math.min(255, Math.round(Math.round(d[i + c] / passo) * passo));
    d[i + 3] = a;
  }
  return ff(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${L}x${A}`, '-i', '-', '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-compression_level', '9', '-pred', 'mixed', '-'], d);
}

const nav = await webkit.launch();
async function abrir() {
  const pag = await nav.newPage({ viewport: { width: L, height: A }, deviceScaleFactor: 1 });
  await pag.goto(`${PAGINA}?gravar=1&n=${nome}&transparente&semluz`);
  await pag.waitForFunction(() => typeof window.quadro === 'function', null, { timeout: 15000 });
  await pag.evaluate(() => document.fonts?.ready);
  return pag;
}
const paginas = await Promise.all(Array.from({ length: JUNTOS }, abrir));
const DUR = await paginas[0].evaluate(() => window.DUR);
const som = await paginas[0].evaluate(() => window.somWav && window.somWav());
if (som) fs.writeFileSync(path.join(SAIDA, 'som.wav'), Buffer.from(som, 'base64'));

const total = Math.round(DUR * FPS), partes = [], luzes = [];
let proximo = 0;
await Promise.all(paginas.map(async (pag) => {
  while (proximo <= total) {
    const i = proximo++;
    luzes[i] = await pag.evaluate((t) => { window.LUZES.length = 0; window.quadro(t); return window.LUZES; }, i / FPS);
    partes[i] = await simplificar(await pag.screenshot({ type: 'png', omitBackground: true }));
    if (process.argv.includes('--comparar') && i % 45 === 0) fs.writeFileSync(path.join(AQUI, 'fotos', `abertura-${i}-leve.png`), partes[i]);
  }
}));
await nav.close();
// no fim tudo some junto (0,4 s): a imagem já vem sumindo, as luzes precisam acompanhar
const sumir = (t) => { const x = Math.max(0, Math.min(1, (t - (DUR - 0.4)) / 0.4)); return 1 - (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2); };
const luz = (tipo) => {
  const l = luzes.flat().find((x) => x.tipo === tipo);
  return l && { x: l.x, y: l.y, rx: l.rx, ry: l.ry, forca: luzes.map((q, i) => +((q.find((x) => x.tipo === tipo)?.a || 0) * sumir(i / FPS)).toFixed(3)) };
};
fs.writeFileSync(path.join(SAIDA, 'quadros.bin'), Buffer.concat(partes));
fs.writeFileSync(path.join(SAIDA, 'quadros.json'), JSON.stringify({ nome, largura: L, altura: A, fps: FPS, duracao: DUR, halo: luz('halo'), brilho: luz('brilho'), tamanhos: partes.map((p) => p.length) }));
console.log(`🪟 ${partes.length} quadros · ${(partes.reduce((a, p) => a + p.length, 0) / 1e6).toFixed(1)} MB · som ${som ? 'ok' : 'não tem'}`);
