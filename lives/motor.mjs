// 🔴 Motor das lives: programa separado do servidor, para as lives NÃO caírem quando a Claudete reinicia ou fecha.
// Lê lives.json, deixa um ffmpeg transmitindo para cada live ligada e religa sozinho o que cair. Sem nada para fazer, fecha.
// O vídeo é convertido UMA vez (cópia "pronto para live"); depois é só enviar, o que quase não usa o processador.
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { spawn, execFile } from 'node:child_process';
import { encerrar, manterAcordado, linhaDoPrograma } from '../sistema.mjs';
import { lerLives, lerEstado, gravarEstado, copiaPronta, QUALIDADES, YOUTUBE, LOG } from './comum.mjs';

const MARCA = 'claudete-live';
const ESPERAS = [2, 5, 10, 30, 60].map((s) => s * 1000);
const PARADA = Number(process.env.LIVES_PARADA || 30000); // tanto tempo sem enviar nada = travou
const RENOVAR = 20 * 864e5; // o relógio do formato da live estoura perto de 24 dias: religa antes
const PORTA = Number(process.env.LIVES_PORTA || 4565);

// um motor só: quem segura a porta é o motor (ela se solta sozinha se ele morrer)
await new Promise((ok) => { const s = net.createServer((c) => c.destroy()); s.once('error', () => process.exit(0)); s.listen(PORTA, '127.0.0.1', ok); });

try { if (fs.statSync(LOG).size > 2e6) fs.renameSync(LOG, LOG + '.velho'); } catch {}
const vivos = new Map(); // id → { proc, desde, ultimo, tentativas, proxima, ... }
const est = {};          // id → o que a tela mostra
const anterior = lerEstado().lives || {};
let lives = [], preparo = null, fechando = false;

const semChave = (t) => lives.reduce((s, l) => (l.chave ? s.replaceAll(l.chave, '•••') : s), String(t));
function anotar(l, texto) {
  const e = est[l.id]; e.historico = [{ quando: Date.now(), texto }, ...(e.historico || [])].slice(0, 30);
  try { fs.appendFileSync(LOG, `${new Date().toISOString()} [${l.nome}] ${semChave(texto)}\n`, { mode: 0o600 }); } catch {}
}
function erro(l, texto) { const e = est[l.id]; if (e.erro !== texto) anotar(l, '⚠️ ' + texto); e.erro = texto; }

// o motor anterior morreu de repente: os envios dele ficaram soltos e brigariam com os novos pela mesma live
for (const e of Object.values(anterior)) for (const pid of [e.pid, e.pidPreparo]) {
  if (pid && (await linhaDoPrograma(pid)).includes(MARCA)) try { process.kill(pid); } catch {}
}

// ---------- preparar o vídeo (uma vez só, um de cada vez) ----------
const sonda = (f) => new Promise((ok, falha) => execFile('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,duration:stream_side_data=rotation', '-of', 'json', f], { windowsHide: true, timeout: 30000 },
  (e, out) => { if (e) return falha(new Error(e.code === 'ENOENT' ? 'falta o ffmpeg neste computador. Peça no chat: “instale o ffmpeg”' : 'não consegui ler este vídeo')); try { ok(JSON.parse(out)); } catch (x) { falha(x); } }));

async function preparar(l, destino) {
  const e = est[l.id], parte = destino.replace(/\.mp4$/, '.parte.mp4');
  const noAr = () => vivos.has(l.id); // trocou o vídeo com a live ligada: a antiga segue no ar até a cópia nova ficar pronta
  e.pct = 0; if (!noAr()) Object.assign(e, { fase: 'preparando', erro: null });
  preparo = { id: l.id, destino, proc: null };
  try {
    const s = await sonda(l.video), v = s.streams.find((x) => x.codec_type === 'video'), som = s.streams.some((x) => x.codec_type === 'audio');
    if (!v) throw new Error('este arquivo não tem vídeo');
    const dur = Math.floor(Number(v.duration || s.format.duration) * 30) / 30;
    if (!(dur >= 1)) throw new Error('não consegui saber a duração deste vídeo');
    const mbps = QUALIDADES[l.qualidade].mbps, disco = fs.statfsSync(path.dirname(l.video)), precisa = (dur * (mbps + 0.2) * 1e6) / 8;
    if (disco.bavail * disco.bsize < precisa * 1.05 + 5e8) throw new Error(`falta espaço no disco do vídeo (precisa de ${(precisa / 1e9).toFixed(1)} GB)`);
    const girado = (v.side_data_list || []).some((x) => Math.abs(x.rotation) % 180 === 90), emPe = girado ? v.width > v.height : v.height > v.width;
    const [w, h] = emPe ? [1080, 1920] : [1920, 1080];
    fs.mkdirSync(path.dirname(destino), { recursive: true });
    if (fechando || preparo.cancelado) return;
    const args = ['-hide_banner', '-nostdin', '-v', 'error', '-y', '-progress', 'pipe:1', '-i', l.video, ...(som ? [] : ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo']),
      '-map', '0:v:0', '-map', som ? '0:a:0' : '1:a:0',
      '-vf', `scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p`, '-af', 'aresample=async=1:first_pts=0,apad',
      // ritmo constante e quadro inteiro a cada 2 s, como o YouTube pede; sem quadros B a emenda da repetição fica limpa
      '-c:v', 'libx264', '-preset', 'veryfast', '-threads', String(Math.max(2, Math.floor(os.cpus().length / 2))), '-b:v', mbps + 'M', '-minrate', mbps + 'M', '-maxrate', mbps + 'M', '-bufsize', mbps * 2 + 'M',
      '-x264-params', 'nal-hrd=cbr:force-cfr=1', '-g', '60', '-keyint_min', '60', '-sc_threshold', '0', '-bf', '0',
      '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '2', '-t', String(dur), '-map_metadata', '-1', '-metadata', 'comment=' + MARCA, '-movflags', '+faststart', parte];
    await new Promise((ok, falha) => {
      const p = (preparo.proc = spawn('ffmpeg', args, { windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] })); let err = '';
      e.pidPreparo = p.pid; try { os.setPriority(p.pid, 10); } catch {} // as lives no ar têm preferência
      p.stdout.on('data', (d) => { const m = [...String(d).matchAll(/out_time_us=(\d+)/g)].pop(); if (m) e.pct = Math.min(99, Math.round(m[1] / 1e4 / dur)); });
      p.stderr.on('data', (d) => (err = (err + d).slice(-1500)));
      p.on('error', (x) => falha(new Error(x.code === 'ENOENT' ? 'falta o ffmpeg neste computador. Peça no chat: “instale o ffmpeg”' : x.message)));
      p.on('close', (c) => (c === 0 ? ok() : falha(new Error(preparo?.cancelado ? 'cancelado' : 'a preparação do vídeo falhou: ' + (err.trim().split('\n').pop() || 'código ' + c)))));
    });
    fs.renameSync(parte, destino); anotar(l, '✅ Vídeo pronto para transmitir');
  } catch (x) {
    try { fs.rmSync(parte, { force: true }); } catch {}
    if (!preparo?.cancelado) { erro(l, x.message); e.naoPreparar = Date.now() + 60000; }
  } finally { delete e.pidPreparo; delete e.pct; if (!noAr()) e.fase = 'parada'; preparo = null; }
}

// ---------- transmitir ----------
function transmitir(l, arquivo) {
  const e = est[l.id], r = vivos.get(l.id) || { tentativas: 0 };
  vivos.set(l.id, r);
  Object.assign(r, { desde: Date.now(), ultimo: Date.now(), pos: 0, chave: l.chave, arquivo, firme: false });
  e.fase = e.noAr ? 'reconectando' : 'conectando';
  const p = (r.proc = spawn('ffmpeg', ['-hide_banner', '-nostdin', '-v', 'warning', '-progress', 'pipe:1', '-stats_period', '2', '-re', '-stream_loop', '-1', '-fflags', '+genpts', '-i', arquivo,
    '-map', '0:v:0', '-map', '0:a:0', '-c', 'copy', '-metadata', 'comment=' + MARCA, '-flvflags', 'no_duration_filesize', '-f', 'flv', `${l.servidor || YOUTUBE}/${l.chave}`], { windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] }));
  let err = ''; e.pid = p.pid;
  p.stderr.on('data', (d) => (err = (err + d).slice(-1500)));
  p.stdout.on('data', (d) => {
    const m = [...String(d).matchAll(/out_time_us=(\d+)/g)].pop(); if (!m) return;
    const pos = Number(m[1]); if (pos <= r.pos) return;
    r.pos = pos; r.ultimo = Date.now();
    if (pos < 5e6 || r.firme) return; // 5 s enviados = conectou de verdade
    r.firme = true; anotar(l, e.noAr ? '🟢 Voltou a transmitir' : '🔴 Transmitindo'); e.noAr ||= Date.now(); e.fase = 'no-ar'; e.erro = null;
  });
  p.on('error', (x) => { err = x.code === 'ENOENT' ? 'falta o ffmpeg neste computador. Peça no chat: “instale o ffmpeg”' : x.message; });
  p.on('close', () => {
    delete e.pid; r.proc = null;
    if (r.parar) { vivos.delete(l.id); if (r.parar === 'fim') { Object.assign(e, { fase: 'parada', erro: null }); delete e.noAr; delete e.publico; anotar(l, '⏹ Parada'); } return; }
    if (Date.now() - r.desde > 60000) r.tentativas = 0;
    const espera = ESPERAS[Math.min(r.tentativas++, ESPERAS.length - 1)]; r.proxima = Date.now() + espera;
    if (r.renovar) { r.renovar = false; r.proxima = Date.now() + 2000; } else {
      if (r.firme) e.quedas = (e.quedas || 0) + 1;
      try { fs.appendFileSync(LOG, `${new Date().toISOString()} [${l.nome}] ffmpeg: ${semChave(err.trim()).slice(-600)}\n`); } catch {}
      erro(l, /falta o ffmpeg/.test(err) ? err : /resolve|network is unreachable|no route/i.test(err) ? 'Sem internet. Volto sozinha quando ela voltar.'
        : !r.firme && r.tentativas > 2 ? 'O YouTube não está aceitando. Confira se a chave está certa e se o canal está liberado para fazer live.' : 'A transmissão caiu. Religando sozinha.');
    }
    e.fase = 'reconectando';
  });
}
function parar(id, motivo) { const r = vivos.get(id); if (!r) return; r.parar = motivo; if (r.proc) encerrar(r.proc, 'SIGTERM'); else { vivos.delete(id); if (motivo === 'fim') { Object.assign(est[id], { fase: 'parada', erro: null }); delete est[id].noAr; delete est[id].publico; } } }

// ---------- quantas pessoas estão vendo (página pública do canal, sem login) ----------
async function verPublico(l) {
  const e = est[l.id]; if (!l.canalId || !e.noAr) return;
  try {
    const t = await (await fetch(`https://www.youtube.com/channel/${encodeURIComponent(l.canalId)}/live`, { headers: { 'accept-language': 'pt-BR', cookie: 'SOCS=CAI' }, signal: AbortSignal.timeout(15000) })).text();
    if (!e.noAr) return;
    const no = /"isLive":true/.test(t), n = /"originalViewCount":"(\d+)"/.exec(t), v = /"videoDetails":\{"videoId":"([\w-]{11})"/.exec(t);
    e.publico = { quando: Date.now(), aberta: no, vendo: no && n ? Number(n[1]) : null, video: no && v ? v[1] : null };
  } catch {} // sem resposta: fica o último número, com a hora dele
}

// ---------- a cada segundo: compara o que a pessoa quer com o que está acontecendo ----------
function volta() {
  if (fechando) return;
  try { lives = lerLives(); } catch (e) { return console.log('lives.json ilegível:', e.message); } // não mexe em nada até dar para ler
  const agora = Date.now(); let fazer = false;
  for (const id of Object.keys(est)) if (!lives.some((l) => l.id === id)) { parar(id, 'sumiu'); if (preparo?.id === id) { preparo.cancelado = true; encerrar(preparo.proc, 'SIGTERM'); } if (!vivos.has(id) && preparo?.id !== id) delete est[id]; }
  for (const l of lives) {
    const e = (est[l.id] ||= { fase: 'parada', historico: anterior[l.id]?.historico || [], quedas: l.ligada ? anterior[l.id]?.quedas || 0 : 0 });
    const r = vivos.get(l.id);
    if (!l.ligada && r) { parar(l.id, 'fim'); fazer = true; }
    if (!l.ligada && !r && !['parada', 'preparando'].includes(e.fase)) { e.fase = 'parada'; delete e.noAr; delete e.publico; }
    if (!l.video) continue;
    let arq; try { arq = copiaPronta(l); } catch {
      if (l.ligada) { fazer = true; if (!r?.proc) e.fase = 'reconectando'; erro(l, 'Não achei o vídeo. O disco está conectado?'); }
      else { e.pronto = false; e.erro = 'Não achei o vídeo. O disco está conectado?'; }
      continue;
    }
    e.pronto = fs.existsSync(arq);
    if (!l.ligada && /^Não achei o vídeo/.test(e.erro || '')) e.erro = null;
    if (preparo?.id === l.id && preparo.destino !== arq && !preparo.cancelado) { preparo.cancelado = true; encerrar(preparo.proc, 'SIGTERM'); } // trocou o vídeo no meio
    if (!e.pronto) { fazer = true; if (!preparo && agora > (e.naoPreparar || 0)) preparar(l, arq); else if (preparo && preparo.id !== l.id && !r) e.fase = 'fila'; continue; }
    if (e.fase === 'fila') e.fase = 'parada';
    if (!l.ligada || preparo?.id === l.id) continue;
    fazer = true;
    if (!r) { e.quedas = 0; transmitir(l, arq); }
    else if (r.proc) {
      if (agora - r.ultimo > PARADA) { r.ultimo = agora; anotar(l, 'Ficou sem enviar; religando'); encerrar(r.proc, 'SIGKILL'); }
      else if (r.chave !== l.chave || r.arquivo !== arq) { if (!r.renovar) { r.renovar = true; encerrar(r.proc, 'SIGTERM'); } }
      else if (agora - r.desde > RENOVAR && !r.renovar) { r.renovar = true; encerrar(r.proc, 'SIGTERM'); }
    } else if (!r.parar && agora >= r.proxima) transmitir(l, arq);
  }
  gravarEstado({ quando: agora, pid: process.pid, lives: est });
  if (fazer || preparo || vivos.size) ocioso = agora; else if (agora - ocioso > 15000) sair();
}
let ocioso = Date.now(), acordado = manterAcordado(); // com live no ar o computador não pode dormir
function sair() {
  if (fechando) return; fechando = true;
  for (const r of vivos.values()) if (r.proc) { r.parar = 'motor'; encerrar(r.proc, 'SIGTERM'); }
  if (preparo) { preparo.cancelado = true; encerrar(preparo.proc, 'SIGTERM'); }
  try { acordado?.kill(); } catch {}
  setTimeout(() => process.exit(0), 1500);
}
for (const s of ['SIGTERM', 'SIGINT']) process.on(s, sair);
process.on('SIGHUP', () => {}); // fechar o Terminal não derruba as lives
setInterval(() => { try { volta(); } catch (e) { console.log('volta:', e.message); } }, 1000); volta();
setInterval(() => { for (const l of lives) verPublico(l); }, 60000);
