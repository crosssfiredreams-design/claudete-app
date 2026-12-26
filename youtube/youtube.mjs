#!/usr/bin/env node
// Postagem no YouTube pela porta oficial (YouTube Data API v3), sem dependências.
// As credenciais e a autorização ficam FORA da Claudete, só neste usuário do Mac:
//   ~/Library/Application Support/Claudete/google/   (nunca vão junto com o app nem para outra máquina)
//
// Uso:
//   node youtube.mjs configurar ~/Downloads/client_secret_XXXX.json   guarda o "cliente OAuth" baixado do Google Cloud
//   node youtube.mjs entrar                                           abre o navegador para você autorizar o SEU canal
//   node youtube.mjs canal                                            mostra qual canal está conectado e o que já está agendado
//   node youtube.mjs planejar <pasta-do-lote>                         monta a agenda (não envia nada) → <pasta>/plano.json
//   node youtube.mjs enviar <pasta-do-lote>                           envia e agenda o que está no plano (retoma de onde parou)
//   node youtube.mjs sair                                             apaga a autorização deste Mac
//
// Pasta do lote: lote.json = { "itens": [ { "video": "v01.mp4", "capa": "v01.jpg", "titulo": "...", "descricao": "...",
//   "tags": ["..."], "formato": "short" | "longo" (opcional: descobre pelo tamanho do vídeo) } ], "categoria": "1", "ia": false }
// Agenda padrão: shorts/reels (9:16) 1 por dia às 9h; vídeos longos (16:9) toda quarta às 9h — pulando dias já ocupados no canal.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { CONFIG_DIR, abrirLink } from '../sistema.mjs';

const PASTA = path.join(CONFIG_DIR, 'google');
const CLIENTE = path.join(PASTA, 'cliente.json');
const TOKEN = path.join(PASTA, 'token-youtube.json');
const ESCOPOS = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube.readonly'];
const AGENDA = { hora: 9, minuto: 0, diaLongo: 3 /* quarta */ };
const API = 'https://www.googleapis.com/youtube/v3';
const CHUNK = 32 * 1024 * 1024; // múltiplo de 256 KB

const b64url = (b) => b.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const salvarPrivado = (arq, obj) => { fs.mkdirSync(PASTA, { recursive: true, mode: 0o700 }); fs.writeFileSync(arq, JSON.stringify(obj, null, 2), { mode: 0o600 }); };
const dataLocal = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const DIAS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
const mostrarData = (iso) => { const d = new Date(iso); return `${DIAS[d.getDay()]} ${d.toLocaleDateString('pt-BR')} ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`; };

function lerCliente() {
  if (!fs.existsSync(CLIENTE)) throw new Error('Falta o cliente OAuth. Rode: node youtube.mjs configurar <arquivo client_secret...json>');
  const j = JSON.parse(fs.readFileSync(CLIENTE, 'utf8'));
  const c = j.installed || j.web || j;
  if (!c.client_id || !c.client_secret) throw new Error('cliente.json inválido (baixe o JSON do cliente OAuth do tipo "App para computador").');
  return c;
}
async function erroGoogle(r) {
  const t = await r.text(); let motivo = '';
  try { const j = JSON.parse(t); motivo = j.error?.errors?.[0]?.reason || j.error?.status || j.error || ''; } catch {}
  const e = new Error(`Google ${r.status} ${motivo}: ${t.slice(0, 400)}`); e.motivo = String(motivo); return e;
}

// ---------- login (OAuth com PKCE, redirecionando para este Mac)
async function entrar() {
  const c = lerCliente();
  const verificador = b64url(crypto.randomBytes(32));
  const desafio = b64url(crypto.createHash('sha256').update(verificador).digest());
  const estado = b64url(crypto.randomBytes(16));
  const srv = http.createServer();
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const redirect = `http://127.0.0.1:${srv.address().port}`;
  const url = 'https://accounts.google.com/o/oauth2/v2/auth?' + new URLSearchParams({ client_id: c.client_id, redirect_uri: redirect, response_type: 'code',
    scope: ESCOPOS.join(' '), access_type: 'offline', prompt: 'consent select_account', code_challenge: desafio, code_challenge_method: 'S256', state: estado });
  console.log('Abrindo o navegador para você escolher o SEU e-mail particular (o dono do canal)…\nSe não abrir, copie este link:\n' + url);
  abrirLink(url);
  const code = await new Promise((ok, falha) => {
    const t = setTimeout(() => falha(new Error('tempo esgotado (5 min) esperando a autorização')), 300000);
    srv.on('request', (req, res) => {
      const q = new URL(req.url, redirect).searchParams;
      if (!q.get('code') && !q.get('error')) { res.end(); return; }
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(`<meta charset="utf-8"><body style="font:18px -apple-system;padding:40px">${q.get('error') ? '❌ Autorização cancelada.' : '✅ Pronto! O canal foi conectado à Claudete. Pode fechar esta aba.'}</body>`);
      clearTimeout(t);
      if (q.get('state') !== estado) return falha(new Error('resposta de autorização inválida (state)'));
      q.get('error') ? falha(new Error('autorização cancelada: ' + q.get('error'))) : ok(q.get('code'));
    });
  }).finally(() => srv.close());
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: c.client_id, client_secret: c.client_secret, code, code_verifier: verificador, redirect_uri: redirect, grant_type: 'authorization_code' }) });
  if (!r.ok) throw await erroGoogle(r);
  const j = await r.json();
  salvarPrivado(TOKEN, { ...j, expira: Date.now() + j.expires_in * 1000 });
  console.log('✅ Autorizado.');
  await canal();
}
async function token() {
  if (!fs.existsSync(TOKEN)) throw new Error('Canal ainda não conectado. Rode: node youtube.mjs entrar');
  const t = JSON.parse(fs.readFileSync(TOKEN, 'utf8'));
  if (t.expira > Date.now() + 60000) return t.access_token;
  const c = lerCliente();
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: c.client_id, client_secret: c.client_secret, refresh_token: t.refresh_token, grant_type: 'refresh_token' }) });
  if (!r.ok) { const e = await erroGoogle(r); if (/invalid_grant/.test(e.message)) e.message = 'A autorização venceu ou foi removida. Rode de novo: node youtube.mjs entrar'; throw e; }
  const j = await r.json();
  try { salvarPrivado(TOKEN, { ...t, ...j, expira: Date.now() + j.expires_in * 1000 }); } catch {} // sem permissão de gravar: segue com o token na memória
  return j.access_token;
}
async function get(rota, params) {
  const r = await fetch(`${API}/${rota}?${new URLSearchParams(params)}`, { headers: { Authorization: 'Bearer ' + (await token()) } });
  if (!r.ok) throw await erroGoogle(r);
  return r.json();
}

// ---------- canal e vídeos já agendados
async function agendadosNoCanal() {
  const ch = (await get('channels', { part: 'contentDetails', mine: 'true' })).items?.[0];
  const uploads = ch?.contentDetails?.relatedPlaylists?.uploads; if (!uploads) return [];
  const ids = []; let pg = '';
  for (let i = 0; i < 4; i++) { // últimos ~200 envios
    const j = await get('playlistItems', { part: 'contentDetails', playlistId: uploads, maxResults: '50', ...(pg ? { pageToken: pg } : {}) });
    ids.push(...j.items.map((x) => x.contentDetails.videoId)); pg = j.nextPageToken; if (!pg) break;
  }
  const out = [];
  for (let i = 0; i < ids.length; i += 50) {
    const j = await get('videos', { part: 'status,contentDetails,snippet', id: ids.slice(i, i + 50).join(',') });
    for (const v of j.items) if (v.status.publishAt && new Date(v.status.publishAt) > new Date()) {
      const seg = duracao(v.contentDetails.duration);
      out.push({ id: v.id, titulo: v.snippet.title, publishAt: v.status.publishAt, formato: seg <= 180 ? 'short' : 'longo' });
    }
  }
  return out.sort((a, b) => a.publishAt.localeCompare(b.publishAt));
}
const duracao = (iso) => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(iso || '') || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
async function canal() {
  const ch = (await get('channels', { part: 'snippet,statistics', mine: 'true' })).items?.[0];
  if (!ch) return console.log('⚠️ Esta conta Google não tem canal do YouTube.');
  console.log(`📺 Canal conectado: ${ch.snippet.title} ${ch.snippet.customUrl || ''} — ${ch.statistics.videoCount} vídeos, ${ch.statistics.subscriberCount} inscritos`);
  const ag = await agendadosNoCanal();
  console.log(ag.length ? `🗓️ Já agendados (${ag.length}):\n` + ag.map((v) => `   ${mostrarData(v.publishAt)}  [${v.formato}]  ${v.titulo}`).join('\n') : '🗓️ Nenhum vídeo agendado no momento.');
}

// ---------- plano: formato de cada vídeo e horários livres
function formatoDoVideo(arq) {
  try {
    const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', arq], { encoding: 'utf8' }).trim().split(',').map(Number);
    return h > w ? 'short' : 'longo';
  } catch { return null; }
}
export function proximosHorarios(formatos, ocupados, agora = new Date()) {
  // formatos: ['short','longo',…] na ordem do lote; ocupados: Set de 'AAAA-MM-DD|formato'
  const usados = new Set(ocupados), out = [];
  const cursor = { short: null, longo: null };
  for (const f of formatos) {
    let d = cursor[f] ? new Date(cursor[f]) : new Date(agora);
    if (!cursor[f]) { d.setHours(AGENDA.hora, AGENDA.minuto, 0, 0); if (d <= new Date(agora.getTime() + 60 * 60000)) d.setDate(d.getDate() + 1); }
    for (;;) {
      if ((f === 'short' || d.getDay() === AGENDA.diaLongo) && !usados.has(dataLocal(d) + '|' + f)) break;
      d.setDate(d.getDate() + 1);
    }
    usados.add(dataLocal(d) + '|' + f); out.push(d.toISOString());
    cursor[f] = new Date(d); cursor[f].setDate(cursor[f].getDate() + 1);
  }
  return out;
}
async function planejar(pasta) {
  const lote = JSON.parse(fs.readFileSync(path.join(pasta, 'lote.json'), 'utf8'));
  const enviados = lerEnviados(pasta);
  let ocupados = [];
  try { ocupados = await agendadosNoCanal(); } catch (e) { console.log('⚠️ Não consegui ler a agenda do canal (' + e.message.slice(0, 120) + '). Planejando sem ela.'); }
  const oc = new Set([...ocupados.map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato), ...Object.values(enviados).map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato)]);
  const faltam = lote.itens.filter((it) => !enviados[it.video]);
  for (const it of faltam) {
    if (!fs.existsSync(path.join(pasta, it.video))) throw new Error('vídeo não encontrado: ' + it.video);
    if (it.capa && !fs.existsSync(path.join(pasta, it.capa))) throw new Error('capa não encontrada: ' + it.capa);
    if (!it.titulo || it.titulo.length > 100) throw new Error(`título vazio ou com mais de 100 letras: ${it.video}`);
    if ((it.descricao || '').length > 5000) throw new Error('descrição com mais de 5000 letras: ' + it.video);
    it.formato = it.formato || formatoDoVideo(path.join(pasta, it.video));
    if (!it.formato) throw new Error(`não consegui descobrir se ${it.video} é short ou longo — coloque "formato" no lote.json`);
  }
  const horarios = proximosHorarios(faltam.map((it) => it.formato), oc);
  const plano = faltam.map((it, i) => ({ ...it, publishAt: horarios[i] }));
  fs.writeFileSync(path.join(pasta, 'plano.json'), JSON.stringify({ criado: new Date().toISOString(), plano }, null, 2));
  console.log(`🗓️ Plano (${plano.length} vídeos; ${Object.keys(enviados).length} já enviados antes):`);
  for (const p of plano) console.log(`   ${mostrarData(p.publishAt)}  [${p.formato}]  ${p.titulo}`);
  console.log(`\nNada foi enviado. Para enviar: node youtube.mjs enviar "${pasta}"`);
}

// ---------- envio
const lerEnviados = (pasta) => { try { return JSON.parse(fs.readFileSync(path.join(pasta, 'enviados.json'), 'utf8')); } catch { return {}; } };
async function enviarArquivo(arq, meta) {
  const tam = fs.statSync(arq).size;
  const r = await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', { method: 'POST',
    headers: { Authorization: 'Bearer ' + (await token()), 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Length': String(tam), 'X-Upload-Content-Type': 'video/*' },
    body: JSON.stringify(meta) });
  if (!r.ok) throw await erroGoogle(r);
  const local = r.headers.get('location');
  const fd = fs.openSync(arq, 'r');
  try {
    let ini = 0;
    while (ini < tam) {
      const n = Math.min(CHUNK, tam - ini), buf = Buffer.alloc(n);
      fs.readSync(fd, buf, 0, n, ini);
      const p = await fetch(local, { method: 'PUT', headers: { 'Content-Range': `bytes ${ini}-${ini + n - 1}/${tam}` }, body: buf });
      if (p.status === 308) { const rg = p.headers.get('range'); ini = rg ? Number(rg.split('-')[1]) + 1 : ini + n; process.stdout.write(`\r   enviando… ${Math.round((ini / tam) * 100)}%`); continue; }
      if (!p.ok) throw await erroGoogle(p);
      process.stdout.write('\r   enviando… 100%\n');
      return p.json();
    }
  } finally { fs.closeSync(fd); }
}
async function enviar(pasta) {
  const arqPlano = path.join(pasta, 'plano.json');
  if (!fs.existsSync(arqPlano)) throw new Error('Faça o plano antes: node youtube.mjs planejar "' + pasta + '"');
  const { plano } = JSON.parse(fs.readFileSync(arqPlano, 'utf8'));
  const lote = JSON.parse(fs.readFileSync(path.join(pasta, 'lote.json'), 'utf8'));
  const enviados = lerEnviados(pasta);
  for (const p of plano) {
    if (enviados[p.video]) continue;
    if (new Date(p.publishAt) < new Date(Date.now() + 15 * 60000)) throw new Error(`o horário de "${p.titulo}" já passou — refaça o plano (planejar).`);
    console.log(`▶︎ ${p.titulo}  →  ${mostrarData(p.publishAt)} [${p.formato}]`);
    const meta = {
      snippet: { title: p.titulo, description: p.descricao || '', tags: p.tags || [], categoryId: String(lote.categoria || '1'), defaultLanguage: 'pt-BR', defaultAudioLanguage: 'pt-BR' },
      status: { privacyStatus: 'private', publishAt: p.publishAt, selfDeclaredMadeForKids: !!lote.paraCriancas, containsSyntheticMedia: !!lote.ia },
    };
    let v;
    try { v = await enviarArquivo(path.join(pasta, p.video), meta); }
    catch (e) {
      if (/quotaExceeded|uploadLimitExceeded|rateLimitExceeded/.test(e.motivo)) {
        console.log(`\n⏸️ O Google atingiu o limite de envios de hoje. ${Object.keys(enviados).length} já foram. Rode o mesmo comando amanhã que ele continua daqui.`);
        return;
      }
      throw e;
    }
    enviados[p.video] = { id: v.id, publishAt: p.publishAt, formato: p.formato, titulo: p.titulo };
    fs.writeFileSync(path.join(pasta, 'enviados.json'), JSON.stringify(enviados, null, 2));
    if (p.capa) {
      const capa = path.join(pasta, p.capa);
      const r = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${v.id}&uploadType=media`, { method: 'POST',
        headers: { Authorization: 'Bearer ' + (await token()), 'Content-Type': /\.png$/i.test(capa) ? 'image/png' : 'image/jpeg' }, body: fs.readFileSync(capa) });
      if (!r.ok) console.log('   ⚠️ capa não aplicada (o canal precisa estar verificado por telefone, e a imagem até 2 MB): ' + (await erroGoogle(r)).message.slice(0, 160));
      else console.log('   🖼️ capa aplicada');
    }
    const st = (await get('videos', { part: 'status', id: v.id })).items?.[0]?.status || {};
    console.log(st.publishAt ? `   ✅ agendado — https://youtu.be/${v.id}` : `   ⚠️ enviado, mas o Google deixou PRIVADO sem agendamento (projeto ainda não aprovado pelo Google). Agende no YouTube Studio. https://youtu.be/${v.id}`);
  }
  console.log('\n🎉 Lote concluído.');
}

// ---------- comandos
const [cmd, arg] = process.argv.slice(2);
if (path.resolve(process.argv[1] || '') === fileURLToPath(import.meta.url)) {
  try {
    if (cmd === 'configurar') {
      if (!arg) throw new Error('Informe o arquivo: node youtube.mjs configurar ~/Downloads/client_secret_....json');
      const j = JSON.parse(fs.readFileSync(arg.replace(/^~/, os.homedir()), 'utf8'));
      if (!(j.installed || j.web)?.client_id) throw new Error('Esse arquivo não parece o JSON do cliente OAuth.');
      salvarPrivado(CLIENTE, j);
      console.log('✅ Cliente guardado em', CLIENTE, '\nAgora rode: node youtube.mjs entrar\n(Pode apagar o arquivo de Downloads.)');
    } else if (cmd === 'entrar') await entrar();
    else if (cmd === 'canal') await canal();
    else if (cmd === 'planejar') await planejar(path.resolve(arg || '.'));
    else if (cmd === 'enviar') await enviar(path.resolve(arg || '.'));
    else if (cmd === 'sair') { fs.rmSync(TOKEN, { force: true }); console.log('Autorização apagada deste Mac. Para cortar de vez: myaccount.google.com/connections'); }
    else console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 17).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  } catch (e) { console.error('❌ ' + e.message); process.exit(1); }
}
