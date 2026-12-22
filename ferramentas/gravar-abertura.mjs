// Grava as aberturas da Claudete quadro a quadro (liso, sem travar) e monta o MP4.
// Uso:  node estudio/ferramentas/gravar-abertura.mjs tornado blocos …         → MP4 em meu-ambiente/abertura-testes/
//       node estudio/ferramentas/gravar-abertura.mjs tornado --fotos 1,2.5,4   → só fotos desses segundos (pra conferir)
import { fileURLToPath } from 'node:url';
import { webkit } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PAGINA = path.resolve(AQUI, '../public/abertura/ver.html');
const SAIDA = path.resolve(AQUI, '../../abertura-testes');
const args = process.argv.slice(2);
const iFotos = args.indexOf('--fotos');
const fotos = iFotos >= 0 ? args[iFotos + 1].split(',').map(Number) : null;
const nomes = args.filter((a, i) => !a.startsWith('--') && (iFotos < 0 || i !== iFotos + 1));
const transp = args.includes('--transparente'); // fotos sem fundo (PNG transparente)
const L = 1600, A = 900, FPS = 30;
fs.mkdirSync(SAIDA, { recursive: true });

const nav = await webkit.launch();
const pag = await nav.newPage({ viewport: { width: L, height: A }, deviceScaleFactor: 1 });
for (const n of nomes) {
  await pag.goto(`file://${PAGINA}?gravar=1&n=${n}${transp ? '&transparente' : ''}`);
  await pag.waitForFunction(() => typeof window.quadro === 'function', null, { timeout: 15000 });
  await pag.evaluate(() => document.fonts?.ready);
  const DUR = await pag.evaluate(() => window.DUR);
  if (fotos) {
    for (const t of fotos) {
      await pag.evaluate((t) => window.quadro(t), t);
      const f = path.join(SAIDA, `${n}${transp ? '-transp' : ''}-${t}s.png`);
      await pag.screenshot({ path: f, omitBackground: transp }); console.log('📸', f);
    }
    continue;
  }
  const mp4 = path.join(SAIDA, `${n}.mp4`);
  // som da abertura (se tiver)
  const b64 = await pag.evaluate(() => window.somWav && window.somWav());
  const wav = b64 ? path.join(SAIDA, `.${n}-som.wav`) : null;
  if (wav) fs.writeFileSync(wav, Buffer.from(b64, 'base64'));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    ...(wav ? ['-i', wav, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(DUR * FPS);
  const t0 = Date.now();
  for (let i = 0; i <= total; i++) {
    await pag.evaluate((t) => window.quadro(t), i / FPS);
    const png = await pag.screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  if (wav) fs.unlinkSync(wav);
  console.log(`🎬 ${mp4}  (${DUR}s, ${total + 1} quadros, ${((Date.now() - t0) / 1000).toFixed(0)}s pra gravar)`);
}
await nav.close();
