// 📺 Canais: lista os canais do YouTube, a pasta de cada um e a situação de cada vídeo pronto. Aqui NADA é postado:
// o botão Programar só escreve o pedido no chat, e quem posta é o studio.mjs, com a aprovação da pessoa.
import fs from 'node:fs';
import path from 'node:path';
import { execFile, spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { CONFIG_DIR } from './sistema.mjs';
import { janelaEscolher, responderJanela } from './pasta.mjs';
import { lerCadastro, gravarCadastro, lerListas, marcarPublicados, lerMetricas, dataDoVideo, emUso } from './youtube/lista_de_canais.mjs';

const YT = path.join(path.dirname(fileURLToPath(import.meta.url)), 'youtube'), CAPAS = path.join(CONFIG_DIR, 'youtube-capas');
const norm = (s) => String(s).normalize('NFC').replace(/\s+/g, ' ').trim().toLowerCase();

const semTags = (s) => norm(s).replace(/(\s+#(?!\d+(\s|$))[^\s#]+)+$/u, '');

// nome da série no fim do título: "… | O Cavaleiro Entregador #2" → "o cavaleiro entregador" (sem nome, vazio)
const serie = (s) => /\|\s*([^|#]+?)\s*#\d+\s*$/.exec(semTags(s))?.[1] || '';

// título e descrição do "Descrição - <Nome>.txt" (TÍTULO: … DESCRIÇÃO: …)
export function lerTexto(t) {
  const m = /T[ÍI]TULO\s*:\s*([^\n]+?)\s*\n[\s\S]*?DESCRI[ÇC][ÃA]O\s*:\s*([\s\S]*)/i.exec(String(t).normalize('NFC').replace(/\r/g, ''));
  return m ? { titulo: m[1].trim(), descricao: m[2].trim() } : { titulo: '', descricao: '' };
}

// cada subpasta "<N> - <Nome>" com um .mp4 é um vídeo pronto
export function lerPasta(pasta) {
  const out = [];
  for (const d of fs.readdirSync(pasta, { withFileTypes: true })) {
    const n = /^(\d+) - (.+)$/.exec(d.name.normalize('NFC'));
    if (!d.isDirectory() || !n || n[1] === '0') continue;
    const dir = path.join(pasta, d.name), fs_ = fs.readdirSync(dir).filter((f) => !f.startsWith('.'));
    const videos = fs_.filter((f) => /\.(mp4|mov)$/i.test(f)), txt = fs_.find((f) => /\.txt$/i.test(f)), capa = fs_.find((f) => /\.(png|jpe?g)$/i.test(f));
    const { titulo, descricao } = txt ? lerTexto(fs.readFileSync(path.join(dir, txt), 'utf8')) : { titulo: '', descricao: '' };
    const falta = [videos.length !== 1 && (videos.length ? 'só um vídeo na pasta' : 'vídeo'), !titulo && 'título', !descricao && 'descrição'].filter(Boolean);
    out.push({ n: Number(n[1]), nome: n[2], titulo, descricao, falta, dir, video: videos[0] ? path.join(dir, videos[0]) : '', capa: capa ? path.join(dir, capa) : '' });
  }
  // série de verdade = o mesmo nome em 2 ou mais vídeos da pasta (no resto, o nome depois do "|" é só o do vídeo)
  for (const v of out) { const s = serie(v.titulo); if (s && out.filter((x) => serie(x.titulo) === s).length > 1) v.serie = s; }
  return out.sort((a, b) => b.n - a.n);
}

// situação: vale o que está DE VERDADE no canal (última conferência); sem conferência não dá para dizer que está pronto
export function situacao(v, lista) {
  // no canal o título pode ter ganhado hashtags no fim ("… | #23 #humor"); "#23" é o número do vídeo e fica
  const no = v.titulo && lista?.videos.find((x) => semTags(x.titulo) === semTags(v.titulo));
  if (no) {
    const oque = `${no.vis} ${no.data}`;
    return { tipo: /programad/i.test(oque) ? (no.atrasado ? 'atrasado' : 'programado') : /rascunho/i.test(oque) ? 'rascunho' : /privado|não listado/i.test(no.vis) ? 'oculto' : 'publicado', quando: no.data.replace(/\s*(Programado|Publicado|Data de envio|Enviado).*$/i, ''), id: no.id };
  }
  const daSerie = (t) => !v.serie || norm(t).includes(v.serie); // numa série, só desconfia de vídeo que tenha o nome dela
  const num = lista?.videos.find((x) => new RegExp('#' + v.n + '(?!\\d)').test(x.titulo) && daSerie(x.titulo)); // mesmo número com outro título: pode ser repetido
  if (num) return { tipo: 'parecido', quando: num.titulo };
  if (v.falta.length) return { tipo: 'falta' };
  if (!lista) return { tipo: 'conferir' };
  // dois vídeos com o mesmo título no canal: um deles pode ser este, publicado com o nome errado (aconteceu com um #15)
  const vistos = new Set(), dobro = lista.videos.filter((x) => daSerie(x.titulo)).find((x) => vistos.size === vistos.add(semTags(x.titulo)).size);
  return dobro ? { tipo: 'parecido', quando: 'Título repetido no canal: ' + dobro.titulo } : { tipo: 'pronto' };
}

// Programado cujo dia chegou: pergunta ao endereço PÚBLICO do YouTube se já foi ao ar (sem login e sem abrir o Opera).
const perguntado = new Map(); // id → última resposta (vale 1 minuto)
// 200 = no ar · 403/400/404 = fechado · resto (sem internet, 401 = incorporação desligada) = não dá para saber
const noAr = (id) => fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent('https://www.youtube.com/watch?v=' + id)}`, { signal: AbortSignal.timeout(5000) }).then((r) => (r.ok ? true : [400, 403, 404].includes(r.status) ? false : null), () => null);
export async function confirmarPostados(lista, { agora = Date.now(), perguntar = noAr } = {}) {
  const hoje = new Date(agora).setHours(0, 0, 0, 0), saiu = [];
  await Promise.all((lista?.videos || []).filter((v) => v.id && /programad/i.test(v.vis) && (dataDoVideo(v.data) ?? Infinity) <= hoje).slice(0, 40).map(async (v) => {
    const u = perguntado.get(v.id), r = u && agora - u.quando < 60000 ? u.r : await perguntar(v.id);
    if (r !== u?.r || !u || agora - u.quando >= 60000) perguntado.set(v.id, { quando: agora, r });
    if (r) { v.vis = 'Público'; v.data = v.data.replace(/Programado/i, 'Publicado'); saiu.push(v.id); }
    else if (r === false && dataDoVideo(v.data) < hoje) v.atrasado = true; // passou do dia e continua fechado
  }));
  return saiu;
}

let trabalho = null; // leitura do YouTube em andamento
// 1ª vez num computador que veio sem a peça que controla o navegador: instala sozinha (uns 10 MB)
const temPeca = () => [path.join(YT, 'node_modules'), path.join(YT, '..', 'ferramentas', 'node_modules')].some((d) => fs.existsSync(path.join(d, 'playwright-core', 'package.json')));
function sincronizar(args, script = 'sincronizar.mjs') {
  if (trabalho?.rodando) return false;
  if (!temPeca()) {
    trabalho = { rodando: true, texto: 'Preparando esta parte pela primeira vez…' };
    const falhou = () => { trabalho = { rodando: false, erro: 'não consegui baixar a peça que controla o navegador. Confira a internet e tente de novo' }; };
    execFile(process.platform === 'win32' ? 'npm.cmd' : 'npm', ['install', '--no-audit', '--no-fund'], { cwd: YT, timeout: 300000, windowsHide: true, shell: process.platform === 'win32' }, (e) => { if (e || !temPeca()) return falhou(); trabalho = null; sincronizar(args, script); });
    return true;
  }
  trabalho = { rodando: true, texto: script === 'metricas.mjs' ? 'Lendo os números (1 a 3 minutos)…' : script === 'studio.mjs' ? 'Abrindo o navegador…' : 'Lendo o YouTube…' };
  const p = spawn(process.execPath, [path.join(YT, script), ...args], { cwd: YT, windowsHide: true });
  let s = ''; p.stdout.on('data', (d) => (s += d)); p.stderr.on('data', (d) => (s += d));
  p.on('error', (e) => { trabalho = { rodando: false, erro: e.message }; });
  p.on('close', (c) => { const l = s.trim().split('\n').filter((x) => /^(✅|❌)/.test(x)).join(' · '); trabalho = c ? { rodando: false, erro: (l || 'não consegui ler o YouTube').replace(/❌ /g, '') } : { rodando: false, texto: l, ...(script === 'studio.mjs' ? { aviso: 'Entre na sua conta do Google na janela que abriu. Depois clique em “↻ Buscar canais”.' } : {}) }; });
  return true;
}

export async function rotaCanais(req, res, url, json, corpo) {
  const p = url.pathname, cad = lerCadastro(), canal = cad.canais.find((c) => c.arroba === url.searchParams.get('canal'));
  if (p === '/api/canais' && req.method === 'GET') return json(res, 200, { canais: cad.canais, padrao: cad.padrao, trabalho, ocupado: emUso()?.fazendo || null, ferramenta: path.join(YT, 'studio.mjs') });
  if (p === '/api/canais/entrar' && req.method === 'POST') { // 🔐 abre o navegador só da Claudete: a senha é digitada no Google, nunca passa por aqui
    const t = emUso(); if (t) return json(res, 409, { erro: `O navegador da Claudete está ocupado (${t.fazendo}). Espere terminar.` });
    return sincronizar(['entrar'], 'studio.mjs') ? json(res, 200, { ok: true }) : json(res, 409, { erro: 'Já estou usando o navegador. Espere terminar.' });
  }
  if (p === '/api/canais/sincronizar' && req.method === 'POST') {
    const b = await corpo(req), t = emUso();
    if (t) return json(res, 409, { erro: `O Opera da Claudete está ocupado (${t.fazendo}). Espere terminar.` });
    if (b.canal && !cad.canais.some((c) => c.arroba === b.canal)) return json(res, 404, { erro: 'canal não encontrado' });
    return (b.canal && b.numeros ? sincronizar([b.canal], 'metricas.mjs') : sincronizar(b.canal ? ['videos', b.canal] : ['canais'])) ? json(res, 200, { ok: true }) : json(res, 409, { erro: 'Já estou lendo o YouTube.' });
  }
  if (!canal) return json(res, 404, { erro: 'canal não encontrado' });
  if (p === '/api/canais/janela' && req.method === 'POST') { // 📁 janela do sistema: escolhe ou cria a pasta (só no computador)
    if (req.celular) return json(res, 403, { erro: 'A janela de escolher pasta só abre no computador.' });
    return responderJanela(res, janelaEscolher(`Escolha a pasta dos vídeos prontos do canal ${canal.nome}`, canal.pasta || '').then((r) => (r.ok ? { ...r, caminho: path.resolve(r.caminho) } : r)));
  }
  if (p === '/api/canais/ficha' && req.method === 'POST') {
    const b = await corpo(req), pasta = String(b.pasta || '').trim().replace(/^["']|["']$/g, '');
    if (pasta && !(path.isAbsolute(pasta) && fs.existsSync(pasta) && fs.statSync(pasta).isDirectory())) return json(res, 400, { erro: 'Não achei essa pasta. O SSD está conectado?' });
    canal.pasta = pasta; canal.playlist = String(b.playlist || '').trim().slice(0, 150);
    canal.tags = [...new Set(String(b.tags || '').split(',').map((t) => t.trim()).filter(Boolean))];
    if (b.categoria !== undefined) canal.categoria = String(b.categoria).trim().slice(0, 60);
    gravarCadastro(cad); return json(res, 200, canal);
  }
  if (p === '/api/canais/numeros') { // 📊 desempenho dos vídeos públicos
    const lista = lerListas()[canal.arroba], m = lerMetricas()[canal.arroba], pub = (lista?.videos || []).filter((v) => /^Público/i.test(v.vis));
    return json(res, 200, { quando: m?.quando || null, publicos: pub.length, videos: pub.filter((v) => m?.videos[v.id]).map((v) => ({ id: v.id, titulo: v.titulo, tipo: v.tipo, dia: dataDoVideo(v.data), ...m.videos[v.id] })) });
  }
  if (p === '/api/canais/videos') {
    const lista = lerListas()[canal.arroba] || null;
    const saiu = await confirmarPostados(lista);
    if (saiu.length && !emUso()) marcarPublicados(canal.arroba, saiu);
    if (!canal.pasta) return json(res, 200, { videos: [], conferido: lista?.quando || null, noCanal: lista?.videos.length ?? null, aviso: 'Escolha a pasta deste canal. Se ela ainda não existir, dá para criar na própria janela.' });
    let v; try { v = lerPasta(canal.pasta); } catch { return json(res, 200, { videos: [], conferido: lista?.quando || null, aviso: 'Não consegui abrir a pasta. O SSD está conectado?' }); }
    return json(res, 200, { conferido: lista?.quando || null, noCanal: lista?.videos.length ?? null, videos: v.map(({ dir, video, capa, ...x }) => ({ ...x, situacao: situacao({ ...x }, lista) })) });
  }
  if (p === '/api/canais/capa') { // miniatura: a capa da pasta ou, sem ela, o 1º quadro do vídeo
    let v; try { v = lerPasta(canal.pasta).find((x) => x.n === Number(url.searchParams.get('n'))); } catch {}
    const de = v && (v.capa || v.video); if (!de) return json(res, 404, { erro: 'sem capa' });
    const st = fs.statSync(de), f = path.join(CAPAS, `${canal.arroba.replace(/[^\p{L}\p{N}_-]/gu, '')}-${v.n}-${Math.round(st.mtimeMs)}-${st.size}.jpg`);
    const mandar = () => { res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Cache-Control': 'max-age=3600' }); res.end(fs.readFileSync(f)); };
    if (fs.existsSync(f)) return mandar();
    fs.mkdirSync(CAPAS, { recursive: true });
    return new Promise((ok) => execFile('ffmpeg', ['-v', 'error', '-y', '-i', de, '-frames:v', '1', '-vf', 'scale=180:-2', f], { windowsHide: true, timeout: 20000 }, (e) => { if (e) json(res, 404, { erro: 'sem miniatura' }); else mandar(); ok(); }));
  }
  return json(res, 404, { erro: 'não encontrado' });
}
