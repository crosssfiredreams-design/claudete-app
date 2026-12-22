#!/usr/bin/env node
// Postagem no YouTube pelo Upload-Post (upload-post.com): o canal é conectado lá, com um clique,
// e aqui só precisamos da chave (UPLOAD_POST_API_KEY, colada na aba 🔑 APIs da Claudete).
// A chave fica FORA da Claudete: ~/Library/Application Support/Claudete/chaves.json.
//
// Uso:
//   node uploadpost.mjs conta                      testa a chave, mostra o plano, o canal conectado e o que já está agendado
//   node uploadpost.mjs planejar <pasta-do-lote>   monta a agenda (não envia nada) → <pasta>/plano.json
//   node uploadpost.mjs enviar <pasta-do-lote>     envia e agenda o que está no plano (retoma de onde parou)
//   node uploadpost.mjs cancelar <job_id>          cancela um agendamento
//
// Pasta do lote: o mesmo lote.json do youtube.mjs:
//   { "itens": [ { "video": "v01.mp4", "capa": "v01.jpg", "titulo": "...", "descricao": "...", "tags": ["..."],
//      "formato": "short" | "longo" (opcional) } ], "categoria": "22", "ia": false }
// Agenda: shorts/reels (9:16) 1 por dia às 9h; vídeos longos (16:9) toda quarta às 9h (horário de Brasília),
// pulando dias que já têm vídeo agendado.
import { CONFIG_DIR } from '../sistema.mjs';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { proximosHorarios } from './youtube.mjs';

const BASE = 'https://api.upload-post.com/api';
const FUSO = 'America/Sao_Paulo';
const DIAS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
const mostrarData = (iso) => { const d = new Date(iso); return `${DIAS[d.getDay()]} ${d.toLocaleDateString('pt-BR')} ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`; };
const dataLocal = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

function chave() {
  let k = process.env.UPLOAD_POST_API_KEY;
  if (!k) try { k = JSON.parse(fs.readFileSync(path.join(CONFIG_DIR, 'chaves.json'), 'utf8')).UPLOAD_POST_API_KEY; } catch {}
  if (!k) throw new Error('Falta a chave do Upload-Post. Cole em 🔑 APIs → Upload-Post (YouTube) na Claudete.');
  return k;
}
async function api(rota, opts = {}) {
  const r = await fetch(BASE + rota, { ...opts, headers: { Authorization: 'Apikey ' + chave(), ...(opts.headers || {}) } });
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch { j = { message: t.slice(0, 300) }; }
  if (!r.ok || j.success === false) {
    const msg = r.status === 401 ? 'chave inválida ou vencida — gere outra em app.upload-post.com/api-keys'
      : r.status === 429 || /limit/i.test(j.message || '') ? 'limite de envios do plano atingido (' + (j.message || r.status) + ')'
      : (j.message || j.error || 'erro ' + r.status);
    const e = new Error('Upload-Post: ' + msg); e.status = r.status; throw e;
  }
  return j;
}

// perfil do Upload-Post que tem o YouTube conectado (ou o definido em UPLOAD_POST_USER)
async function perfil() {
  const { profiles = [] } = await api('/uploadposts/users');
  const quer = process.env.UPLOAD_POST_USER;
  const p = quer ? profiles.find((x) => x.username === quer) : profiles.find((x) => x.social_accounts?.youtube) || profiles[0];
  if (!p) throw new Error('Nenhum perfil no Upload-Post. Crie um em app.upload-post.com/manage-users e conecte o YouTube.');
  if (!p.social_accounts?.youtube) throw new Error(`O perfil "${p.username}" ainda não tem o YouTube conectado. Conecte em app.upload-post.com/manage-users.`);
  // trava de segurança: só posta no canal combinado com o usuário (canal.json ao lado deste arquivo)
  let esperado = ''; try { esperado = JSON.parse(fs.readFileSync(new URL('./canal.json', import.meta.url), 'utf8')).canal || ''; } catch {}
  const atual = nomeCanal(p.social_accounts.youtube);
  const norm = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  if (esperado && norm(atual) !== norm(esperado) && process.argv[2] !== 'conta')
    throw new Error(`O YouTube conectado é "${atual}", mas o combinado é "${esperado}". Nada foi enviado. Reconecte o canal certo em app.upload-post.com/manage-users.`);
  p.canalOk = !esperado || norm(atual) === norm(esperado); p.canalEsperado = esperado;
  return p;
}
const nomeCanal = (yt) => (typeof yt === 'object' ? yt.display_name || yt.username || yt.name || 'conectado' : 'conectado');

async function agendados(usuario) {
  const j = await api('/uploadposts/schedule?' + new URLSearchParams({ profile_username: usuario, limit: '200' }));
  return (j.scheduled_posts || []).filter((s) => !s.platforms || s.platforms.includes('youtube')).map((s) => {
    const [, formato] = String(s.external_id || '').split('|'); // gravamos "claudete|short|v01.mp4"
    return { job: s.job_id, titulo: s.title, publishAt: s.scheduled_date, formato: formato || 'short' };
  }).sort((a, b) => String(a.publishAt).localeCompare(String(b.publishAt)));
}

async function conta() {
  const me = await api('/uploadposts/me');
  const u = me.api_usage || {};
  console.log(`✅ Chave funcionando · plano ${me.plan} · ${u.used ?? '?'} de ${u.limit ?? '?'} envios usados no mês${u.resets_at ? ' (renova ' + new Date(u.resets_at).toLocaleDateString('pt-BR') + ')' : ''}`);
  const p = await perfil();
  console.log(`📺 YouTube conectado: ${nomeCanal(p.social_accounts.youtube)} (perfil "${p.username}")`);
  if (!p.canalOk) console.log(`⚠️ CANAL ERRADO: o combinado é "${p.canalEsperado}". Enquanto não trocar, a postagem fica bloqueada.`);
  const ag = await agendados(p.username);
  console.log(ag.length ? `🗓️ Já agendados (${ag.length}):\n` + ag.map((v) => `   ${mostrarData(v.publishAt)}  [${v.formato}]  ${v.titulo}   (id ${v.job})`).join('\n') : '🗓️ Nenhum vídeo agendado no momento.');
}

function formatoDoVideo(arq) {
  try {
    const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', arq], { encoding: 'utf8' }).trim().split(',').map(Number);
    return h > w ? 'short' : 'longo';
  } catch { return null; }
}
const lerEnviados = (pasta) => { try { return JSON.parse(fs.readFileSync(path.join(pasta, 'enviados.json'), 'utf8')); } catch { return {}; } };

async function planejar(pasta) {
  const lote = JSON.parse(fs.readFileSync(path.join(pasta, 'lote.json'), 'utf8'));
  const enviados = lerEnviados(pasta);
  let ocupados = [];
  try { ocupados = await agendados((await perfil()).username); } catch (e) { console.log('⚠️ Não consegui ler a agenda (' + e.message.slice(0, 160) + '). Planejando sem ela.'); }
  const oc = new Set([...ocupados, ...Object.values(enviados)].map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato));
  const faltam = lote.itens.filter((it) => !enviados[it.video]);
  for (const it of faltam) {
    if (!fs.existsSync(path.join(pasta, it.video))) throw new Error('vídeo não encontrado: ' + it.video);
    if (it.capa && !fs.existsSync(path.join(pasta, it.capa))) throw new Error('capa não encontrada: ' + it.capa);
    if (!it.titulo || it.titulo.length > 100) throw new Error('título vazio ou com mais de 100 letras: ' + it.video);
    if ((it.descricao || '').length > 5000) throw new Error('descrição com mais de 5000 letras: ' + it.video);
    it.formato = it.formato || formatoDoVideo(path.join(pasta, it.video));
    if (!it.formato) throw new Error(`não consegui descobrir se ${it.video} é short ou longo — coloque "formato" no lote.json`);
  }
  const horarios = proximosHorarios(faltam.map((it) => it.formato), oc);
  const plano = faltam.map((it, i) => ({ ...it, publishAt: horarios[i] }));
  fs.writeFileSync(path.join(pasta, 'plano.json'), JSON.stringify({ criado: new Date().toISOString(), plano }, null, 2));
  console.log(`🗓️ Plano (${plano.length} vídeos; ${Object.keys(enviados).length} já enviados antes):`);
  for (const p of plano) console.log(`   ${mostrarData(p.publishAt)}  [${p.formato}]  ${p.titulo}`);
  console.log(`\nNada foi enviado. Para enviar: node uploadpost.mjs enviar "${pasta}"`);
}

async function enviar(pasta) {
  const arqPlano = path.join(pasta, 'plano.json');
  if (!fs.existsSync(arqPlano)) throw new Error('Faça o plano antes: node uploadpost.mjs planejar "' + pasta + '"');
  const { plano } = JSON.parse(fs.readFileSync(arqPlano, 'utf8'));
  const lote = JSON.parse(fs.readFileSync(path.join(pasta, 'lote.json'), 'utf8'));
  const enviados = lerEnviados(pasta);
  const usuario = (await perfil()).username;
  for (const p of plano) {
    if (enviados[p.video]) continue;
    let quando = p.publishAt;
    if (new Date(quando) < new Date(Date.now() + 15 * 60000)) { // o plano ficou velho: empurra para o próximo dia livre
      const oc = new Set(Object.values(enviados).map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato));
      quando = proximosHorarios([p.formato], oc)[0];
    }
    console.log(`▶︎ ${p.titulo}  →  ${mostrarData(quando)} [${p.formato}]`);
    const fd = new FormData();
    fd.append('user', usuario);
    fd.append('platform[]', 'youtube');
    fd.append('video', await fs.openAsBlob(path.join(pasta, p.video), { type: 'video/mp4' }), path.basename(p.video));
    fd.append('title', p.titulo);
    fd.append('description', p.descricao || '');
    for (const t of p.tags || []) fd.append('tags[]', t);
    fd.append('categoryId', String(p.categoria || lote.categoria || '22'));
    fd.append('privacyStatus', 'public'); // fica público só na data agendada
    fd.append('selfDeclaredMadeForKids', 'false');
    fd.append('containsSyntheticMedia', String(!!(p.ia ?? lote.ia)));
    fd.append('defaultLanguage', 'pt-BR'); fd.append('defaultAudioLanguage', 'pt-BR');
    if (p.capa) fd.append('thumbnail', await fs.openAsBlob(path.join(pasta, p.capa)), path.basename(p.capa));
    fd.append('scheduled_date', quando);
    fd.append('external_id', `claudete|${p.formato}|${p.video}`);
    try {
      const j = await api('/upload', { method: 'POST', body: fd, headers: { 'Idempotency-Key': `claudete-${usuario}-${p.video}-${quando}` } });
      enviados[p.video] = { job: j.job_id || j.request_id, publishAt: quando, formato: p.formato, titulo: p.titulo };
      fs.writeFileSync(path.join(pasta, 'enviados.json'), JSON.stringify(enviados, null, 2));
      console.log(`   ✅ agendado (id ${j.job_id || j.request_id})`);
    } catch (e) {
      if (/limite/.test(e.message)) { console.log(`\n⏸️ ${e.message}\n${Object.keys(enviados).length} já foram. Quando o limite renovar, rode o mesmo comando que ele continua daqui.`); return; }
      throw e;
    }
  }
  console.log('\n🎉 Lote concluído. Veja a agenda com: node uploadpost.mjs conta');
}

// ---------- comandos
const [cmd, arg] = process.argv.slice(2);
if (import.meta.url === `file://${process.argv[1]}`) {
  try {
    if (cmd === 'conta') await conta();
    else if (cmd === 'planejar') await planejar(path.resolve(arg || '.'));
    else if (cmd === 'enviar') await enviar(path.resolve(arg || '.'));
    else if (cmd === 'cancelar') { const j = await api('/uploadposts/schedule/' + encodeURIComponent(arg || ''), { method: 'DELETE' }); console.log('🗑️ Agendamento cancelado.', j.message || ''); }
    else console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 17).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  } catch (e) { console.error('❌ ' + e.message); process.exit(1); }
}
