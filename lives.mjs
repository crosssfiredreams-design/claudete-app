// 🔴 Lives: o painel. Só anota o que a pessoa quer; quem transmite é o lives/motor.mjs, que segue vivo se a Claudete reiniciar.
// A chave de transmissão entra e NUNCA volta para a tela.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { CONFIG_DIR } from './sistema.mjs';
import { janelaArquivo, responderJanela } from './pasta.mjs';
import { lerCadastro } from './youtube/lista_de_canais.mjs';
import { lerLives, gravarLives, lerEstado, motorVivo, QUALIDADES } from './lives/comum.mjs';

const MOTOR = path.join(path.dirname(fileURLToPath(import.meta.url)), 'lives', 'motor.mjs');
let chamado = 0;
function chamarMotor() {
  if (motorVivo() || Date.now() - chamado < 5000) return;
  chamado = Date.now(); fs.mkdirSync(CONFIG_DIR, { recursive: true });
  const saida = fs.openSync(path.join(CONFIG_DIR, 'lives-motor.log'), 'a');
  const p = spawn(process.execPath, [MOTOR], { detached: true, stdio: ['ignore', saida, saida], windowsHide: true });
  p.on('error', (e) => console.log('[lives]', e.message)); p.unref(); fs.closeSync(saida);
}
// a Claudete ligou (ou o computador reiniciou): o que estava ligado volta. Depois confere sempre, caso o motor caia.
export function iniciarLives() {
  const ver = () => { try { if (lerLives().some((l) => l.ligada)) chamarMotor(); } catch (e) { console.log('[lives]', e.message); } };
  ver(); setInterval(ver, 15000).unref();
}

// acha o canal pela página pública (sem login): número, nome e foto. null = não existe; undefined = sem resposta
export async function acharCanal(texto) {
  let s = String(texto || '').trim(); try { s = decodeURI(s); } catch {}
  const a = /@?([\p{L}\p{N}._·-]{3,60})\/?$/u.exec(s.replace(/[?#].*$/, ''))?.[1]; if (!a) return null;
  if (process.env.LIVES_SEM_REDE) return undefined; // só nos testes
  try {
    const r = await fetch('https://www.youtube.com/@' + encodeURIComponent(a), { headers: { 'accept-language': 'pt-BR', cookie: 'SOCS=CAI' }, signal: AbortSignal.timeout(15000) });
    if (r.status === 404) return null;
    const t = await r.text(), id = /<link rel="canonical" href="https:\/\/www\.youtube\.com\/channel\/(UC[\w-]{22})"/.exec(t)?.[1]; if (!id) return undefined;
    const meta = (n) => (new RegExp(`<meta property="og:${n}" content="([^"]*)"`).exec(t)?.[1] || '').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
    return { id, arroba: '@' + a, nome: meta('title') || a, foto: /^https:/.test(meta('image')) ? meta('image') : '' };
  } catch { return undefined; }
}

const paraTela = ({ chave, servidor, ...l }, e, vivo) => {
  const { pid, pidPreparo, naoPreparar, ...s } = e || {};
  return { ...l, temChave: !!chave, nomeVideo: l.video ? path.basename(l.video) : '', estado: vivo ? { fase: 'parada', ...s } : { fase: l.ligada ? 'conectando' : 'parada', pronto: s.pronto, erro: s.erro, historico: s.historico } };
};

// os da tela 📺 Canais e os que a pessoa escreveu aqui pelo @
const todosCanais = (lives) => { const c = [...lerCadastro().canais]; for (const l of lives) if (!c.some((x) => x.arroba === l.arroba)) c.push({ nome: l.nome, arroba: l.arroba, foto: l.foto, id: l.canalId }); return c; };

export async function rotaLives(req, res, url, json, corpo) {
  const p = url.pathname;
  if (!req.celular) { // outro site aberto no navegador não pode ligar nem desligar lives
    const local = (h) => /^(localhost|127\.0\.0\.1)(:\d+)?$/.test(h || '');
    let certo = local(req.headers.host); try { certo &&= !req.headers.origin || local(new URL(req.headers.origin).host); } catch { certo = false; }
    if (!certo) return json(res, 403, { erro: 'pedido de outro site' });
  }
  let lives = lerLives();
  if (p === '/api/lives' && req.method === 'GET') {
    const e = lerEstado(), vivo = motorVivo(e);
    return json(res, 200, { lives: lives.map((l) => paraTela(l, e.lives[l.id], vivo)), qualidades: QUALIDADES, canais: todosCanais(lives).map(({ nome, arroba, foto }) => ({ nome, arroba, foto })) });
  }
  if (req.method !== 'POST') return json(res, 404, { erro: 'não encontrado' });
  if (p === '/api/lives/janela') {
    if (req.celular) return json(res, 403, { erro: 'A janela de escolher vídeo só abre no computador.' });
    return responderJanela(res, janelaArquivo('Escolha o vídeo que vai ficar repetindo na live'));
  }
  const b = await corpo(req); lives = lerLives(); let l = lives.find((x) => x.id === b.id);
  if (p === '/api/lives/salvar') {
    if (req.celular) return json(res, 403, { erro: 'Isso só dá para mudar no computador.' });
    let canal = todosCanais(lives).find((c) => c.arroba === b.arroba);
    const video = String(b.video || '').trim(), chave = String(b.chave || '').trim();
    if (b.arroba === 'outro') {
      canal = await acharCanal(b.outro);
      if (!canal) return json(res, 400, { erro: canal === null ? 'Não achei esse canal. Copie o @ igual aparece na página dele.' : 'O YouTube não respondeu agora. Tente de novo.' });
    } else if (canal && !canal.id) canal = { ...canal, id: (await acharCanal(canal.arroba))?.id || '' }; // sem o número não dá para saber quantos estão vendo
    if (!canal) return json(res, 400, { erro: 'Escolha o canal.' });
    lives = lerLives(); l = lives.find((x) => x.id === b.id); // enquanto o YouTube respondia, outra live pode ter mudado
    if (!(path.isAbsolute(video) && fs.existsSync(video) && fs.statSync(video).isFile())) return json(res, 400, { erro: 'Não achei esse vídeo. O disco está conectado?' });
    if (!Object.hasOwn(QUALIDADES, b.qualidade)) return json(res, 400, { erro: 'Escolha a qualidade.' });
    if (chave && !/^[\w-]{8,100}$/.test(chave)) return json(res, 400, { erro: 'Essa chave não parece certa. Copie de novo no YouTube Studio (é a “chave de transmissão”, não o endereço).' });
    if (chave && lives.some((x) => x.id !== b.id && x.chave === chave)) return json(res, 400, { erro: 'Essa chave já está em outra live. Cada canal tem a sua.' });
    if (!l && !chave) return json(res, 400, { erro: 'Cole a chave de transmissão.' });
    if (b.id && !l) return json(res, 404, { erro: 'live não encontrada' });
    if (l && l.arroba !== canal.arroba && !chave) return json(res, 400, { erro: 'Mudou de canal: cole a chave de transmissão do canal novo.' });
    const novo = { arroba: canal.arroba, nome: canal.nome, foto: canal.foto, canalId: canal.id, video, qualidade: b.qualidade, ...(chave ? { chave } : {}) };
    if (l) Object.assign(l, novo); else lives.push({ id: crypto.randomUUID(), ligada: false, ...novo });
    gravarLives(lives); chamarMotor(); return json(res, 200, { ok: true }); // já começa a preparar o vídeo
  }
  if (!l) return json(res, 404, { erro: 'live não encontrada' });
  if (p === '/api/lives/ligar') l.ligada = true;
  else if (p === '/api/lives/desligar') l.ligada = false;
  else if (p === '/api/lives/apagar') {
    if (req.celular) return json(res, 403, { erro: 'Isso só dá para mudar no computador.' });
    if (l.ligada) return json(res, 409, { erro: 'Pare a live antes de tirar da lista.' });
    lives.splice(lives.indexOf(l), 1);
  } else return json(res, 404, { erro: 'não encontrado' });
  gravarLives(lives); if (l.ligada) chamarMotor();
  return json(res, 200, { ok: true });
}
