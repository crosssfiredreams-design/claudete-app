// Traz do YouTube (só leitura) a lista de canais da conta e o que cada canal já tem.
//   node sincronizar.mjs canais              atualiza a lista de canais (não apaga pasta, tags e playlist já escolhidas)
//   node sincronizar.mjs videos @a [@b ...]  guarda os vídeos e Shorts de cada canal, com a situação
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { conectarOpera } from './navegador.mjs';
import { trocarCanal, listarCanais } from './trocar_canal.mjs';
import { lerCadastro, gravarCadastro, gravarLista, canalPadrao, travar } from './lista_de_canais.mjs';

// o que está na tela agora: aba marcada, rodapé ("1–30 de 31") e linhas
const foto = (p) => p.evaluate(() => {
  const vis = (e) => !!e.getClientRects().length;
  const tx = (e) => (e?.textContent || '').replace(/\s+/g, ' ').trim();
  const achar = (s) => [...document.querySelectorAll(s)].find(vis);
  const linhas = [...document.querySelectorAll('ytcp-video-row')].filter(vis).map((r) => ({
    id: (r.querySelector('a[href*="/video/"]')?.getAttribute('href') || '').match(/video\/([^/]+)/)?.[1] || '',
    titulo: tx(r.querySelector('#video-title')), vis: tx(r.querySelector('.tablecell-visibility')), data: tx(r.querySelector('.tablecell-date')),
  }));
  const rodape = tx(achar('.page-description')), prox = achar('#navigate-after');
  const m = rodape.replace(/\./g, '').match(/(\d+)\D+(\d+)\D+(\d+)/) || [];
  const vazio = !linhas.length && [...document.querySelectorAll('*')].some((e) => !e.children.length && /Nenhum conteúdo disponível/.test(e.textContent) && vis(e));
  return { aba: tx(achar('[role=tab][aria-selected=true]')), de: +m[1] || 0, ate: +m[2] || 0, total: +m[3] || 0, vazio, linhas,
    aprox: /aproximad/i.test(rodape), fim: !prox || prox.hasAttribute('disabled') || prox.getAttribute('aria-disabled') === 'true' };
});

// lê todas as páginas de uma aba; só aceita se a aba for a certa e o total bater com o do YouTube.
// Canal com muitos vídeos mostra "aproximadamente 172": aí o total não serve, e o fim é o botão "próxima" desligado.
async function lerAba(p, tipo, nomeAba) {
  const achados = new Map();
  const proxima = () => p.locator('#navigate-after').filter({ visible: true }).first().click({ timeout: 10000 });
  for (let de = 1, veio = 0, grande = false; ;) {
    let f, antes = '';
    for (let i = 0; ; i++) {
      if (i > 80) console.error(`parou em ${de}:`, JSON.stringify({ ...f, linhas: f?.linhas.length, semTitulo: f?.linhas.filter((v) => !v.titulo).length }));
      if (i > 80) throw new Error(`a aba ${nomeAba} não carregou direito; lista antiga mantida`);
      await p.waitForTimeout(500);
      f = await foto(p).catch(() => null);
      if (i && i % 30 === 0 && de > 1 && f?.de === veio) await proxima().catch(() => {}); // o clique se perdeu: continua na página anterior
      if (f?.aprox) grande = true; // canal grande: a contagem do YouTube às vezes pula um número entre as páginas (329 → 331)
      if (i > 24 && de === 1 && f?.vazio && !f.aba && !f.linhas.length) return []; // canal que nunca teve Short: o YouTube esconde a aba e mostra "Nenhum conteúdo"
      const pronta = (f?.aba === nomeAba || (f && !f.aba && i > 24)) && (f.vazio || ((f.de === de || (grande && veio && f.de > de && f.de <= veio + 30)) && (f.linhas.length === f.ate - f.de + 1 || (grande && f.linhas.length >= f.ate - f.de - 1 && i > 10)) && f.linhas.every((v) => v.titulo && (v.id || i > 10)))); // sem link depois de ~5 s: é assim no YouTube (vídeo removido, por exemplo)
      const agora = pronta ? JSON.stringify(f) : '';
      if (agora && agora === antes) break; // igual duas vezes seguidas: parou de mudar
      antes = agora;
    }
    if (f.vazio) return [];
    f.linhas.forEach((v, n) => achados.set(v.id || `sem-link-${de + n}`, { ...v, tipo }));
    if (f.fim || (!f.aprox && f.ate >= f.total)) {
      if (grande ? achados.size < f.total - 5 : achados.size !== f.total) throw new Error(`li ${achados.size} de ${f.total} na aba ${nomeAba}; lista antiga mantida`);
      return [...achados.values()];
    }
    veio = f.de; de = f.ate + 1;
    await proxima();
  }
}

const [cmd, ...arrobas] = process.argv.slice(2);
if (!['canais', 'videos'].includes(cmd)) { console.log('Uso: canais | videos @arroba…'); process.exit(1); }
let b, p;
try {
  travar('lendo os canais');
  const vivo = await fetch('http://127.0.0.1:9333/json/version').then((r) => r.ok, () => false);
  if (!vivo) { // abre o navegador da Claudete; sem navegador ou sem login, já para com a explicação
    const r = spawnSync(process.execPath, [fileURLToPath(new URL('./studio.mjs', import.meta.url)), 'conferir'], { encoding: 'utf8', timeout: 90000, windowsHide: true });
    const ruim = /❌ (.+)/.exec((r.stdout || '') + (r.stderr || '')); if (ruim) throw new Error(ruim[1]);
  }
  b = await conectarOpera();
  p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com')) || await b.contexts()[0].newPage();
  if (cmd === 'canais') {
    const achados = await listarCanais(p), cad = lerCadastro();
    if (!achados.length) throw new Error('o YouTube não mostrou nenhum canal (falta entrar na conta?)');
    cad.canais = achados.map(({ nome, arroba, foto }) => ({ pasta: '', playlist: '', tags: [], id: '', ...cad.canais.find((c) => c.arroba === arroba), nome, arroba, foto }));
    gravarCadastro(cad);
    console.log(`✅ ${achados.length} canais`);
  } else for (const a of arrobas) {
    const c = await trocarCanal(p, a); p = c.pagina;
    const videos = [];
    for (const [aba, tipo, nomeAba] of [['short', 'short', 'Shorts'], ['upload', 'longo', 'Vídeos']]) {
      await p.goto(`https://studio.youtube.com/channel/${c.id}/videos/${aba}`, { waitUntil: 'domcontentloaded' });
      videos.push(...await lerAba(p, tipo, nomeAba));
    }
    gravarLista(a, videos);
    const cad = lerCadastro(), f = cad.canais.find((x) => x.arroba === a);
    if (f && f.id !== c.id) { f.id = c.id; gravarCadastro(cad); }
    console.log(`✅ ${c.nome}: ${videos.length} vídeos (${videos.filter((v) => v.tipo === 'short').length} Shorts)`);
  }
} catch (e) { if (/accounts\.google|ServiceLogin/.test(p?.url() || '')) e = new Error('Falta entrar na conta. Clique em 🔐 Entrar na conta.'); console.log('❌ ' + e.message.split('\n')[0]); process.exitCode = 1; } finally {
  if (cmd === 'videos' && b && canalPadrao()) await trocarCanal(p, canalPadrao()).catch(() => {});
  await b?.close().catch(() => {});
}
process.exit(process.exitCode || 0);
