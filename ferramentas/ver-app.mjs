// Abre a Claudete num navegador invisível (WebKit, o motor do Safari) e tira fotos, sem mexer na tela do usuário.
// Uso:
//   node estudio/ferramentas/ver-app.mjs                         → foto da tela inteira do app
//   node estudio/ferramentas/ver-app.mjs --hover "#mascote .m-boneco" --recorte "footer"
//   node estudio/ferramentas/ver-app.mjs --clicar "#seta" --esperar 600 --recorte "header"
//   node estudio/ferramentas/ver-app.mjs --js "document.body.classList.add('x')" --nome teste
//   node estudio/ferramentas/ver-app.mjs --escuro                 → modo escuro
//   node estudio/ferramentas/ver-app.mjs --video 4000             → grava 4 s de vídeo (animações)
// Opções podem se repetir na ordem em que devem acontecer (--clicar A --esperar 300 --clicar B).
// As fotos saem em estudio/ferramentas/fotos/<nome>.png (padrão: app.png) e o caminho é impresso no fim.
import { fileURLToPath } from 'node:url';
import { webkit } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const pasta = path.join(path.dirname(fileURLToPath(import.meta.url)), 'fotos');
fs.mkdirSync(pasta, { recursive: true });

const args = process.argv.slice(2);
const passos = []; const op = { url: 'http://localhost:4545/', largura: 1280, altura: 800, nome: 'app', escuro: false, recorte: null, video: 0 };
for (let i = 0; i < args.length; i++) {
  const a = args[i], v = args[i + 1];
  if (a === '--url') { op.url = v; i++; }
  else if (a === '--largura') { op.largura = +v; i++; }
  else if (a === '--altura') { op.altura = +v; i++; }
  else if (a === '--nome') { op.nome = v; i++; }
  else if (a === '--recorte') { op.recorte = v; i++; }
  else if (a === '--escuro') op.escuro = true;
  else if (a === '--video') { op.video = +v; i++; }
  else if (['--clicar', '--hover', '--esperar', '--js', '--digitar', '--foto'].includes(a)) { passos.push([a.slice(2), v]); i++; }
}

const navegador = await webkit.launch();
const contexto = await navegador.newContext({
  viewport: { width: op.largura, height: op.altura }, deviceScaleFactor: 2, colorScheme: op.escuro ? 'dark' : 'light',
  ...(op.video ? { recordVideo: { dir: pasta, size: { width: op.largura, height: op.altura } } } : {}),
});
const pagina = await contexto.newPage();
const erros = [];
pagina.on('pageerror', (e) => erros.push('Erro na página: ' + e.message));
pagina.on('console', (m) => m.type() === 'error' && erros.push('Console: ' + m.text()));

const saidas = [];
async function foto(nome) {
  const arq = path.join(pasta, nome + '.png');
  if (op.recorte) await pagina.locator(op.recorte).first().screenshot({ path: arq });
  else await pagina.screenshot({ path: arq });
  saidas.push(arq);
}

try {
  await pagina.goto(op.url, { waitUntil: 'networkidle', timeout: 15000 });
} catch (e) {
  console.error('Não consegui abrir ' + op.url + ' — a Claudete está ligada? (' + e.message.split('\n')[0] + ')');
  await navegador.close(); process.exit(1);
}
await pagina.waitForTimeout(800);
let n = 0;
for (const [tipo, valor] of passos) {
  if (tipo === 'clicar') await pagina.locator(valor).first().click();
  else if (tipo === 'hover') await pagina.locator(valor).first().hover();
  else if (tipo === 'esperar') await pagina.waitForTimeout(+valor);
  else if (tipo === 'js') console.log('js →', JSON.stringify(await pagina.evaluate(valor)));
  else if (tipo === 'digitar') await pagina.keyboard.type(valor);
  else if (tipo === 'foto') await foto(valor || op.nome + '-' + ++n);
}
if (op.video) await pagina.waitForTimeout(op.video);
await foto(op.nome);
const video = op.video ? await pagina.video()?.path() : null;
await contexto.close(); await navegador.close();
if (video) { const destino = path.join(pasta, op.nome + '.webm'); fs.renameSync(video, destino); saidas.push(destino); }
for (const e of erros) console.log('⚠️ ' + e);
for (const s of saidas) console.log('📸 ' + s);
