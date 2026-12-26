// 📱 Claudete no celular: o celular abre a tela da Claudete e tudo roda aqui, no computador.
// Caminho: celular → Tailscale (rede particular, https) → porta só do celular (127.0.0.1) → servidor de sempre.
// Segurança, em camadas:
//   1. A porta do celular é SEPARADA da normal e só escuta dentro do computador: quem traz a conexão é o Tailscale.
//   2. Só passa quem vier identificado pelo Tailscale (pela internet aberta, "Funnel", essa identificação não existe).
//   3. Só entra aparelho conectado pelo QR code: vale uma vez, por 5 minutos, com limite de tentativas.
//   4. No celular só funciona o que está em PERMITIDO: chaves, login, atualização e pasta são só no computador.
// Aqui ficam guardados só RESUMOS (sha256) dos acessos: quem copiar o arquivo não consegue entrar com ele.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { CONFIG_DIR, abrirLink, programaTailscale, rodarTailscale, abrirTailscale, instalarTailscale, manterAcordado, SITE_TAILSCALE } from './sistema.mjs';
import { qrSvg } from './qr.mjs';

const PUBLIC = path.join(path.dirname(fileURLToPath(import.meta.url)), 'public');
const PORTA = Number(process.env.PORT || 4545) + 10;
const ALVO = `http://127.0.0.1:${PORTA}`;
const ARQ = path.join(CONFIG_DIR, 'celular.json');
const DIA = 864e5, VALE_QR = 5 * 60000, VALE_INSTALAR = DIA, SEM_USO = 180 * DIA, MAX_ERROS = 10;
const COOKIE = '__Host-claudete';

// ---------- o que fica guardado ----------
let cfg = { ligado: false, acordado: true, https: 443, aparelhos: [] };
try { cfg = { ...cfg, ...JSON.parse(fs.readFileSync(ARQ, 'utf8')) }; } catch {}
function salvar() {
  fs.mkdirSync(CONFIG_DIR, { recursive: true });
  fs.writeFileSync(ARQ + '.novo', JSON.stringify(cfg, null, 2), { mode: 0o600 }); fs.renameSync(ARQ + '.novo', ARQ);
}
const resumo = (t) => crypto.createHash('sha256').update(String(t)).digest('hex');
const igual = (a, b) => crypto.timingSafeEqual(Buffer.from(resumo(a)), Buffer.from(resumo(b)));
const segredo = () => crypto.randomBytes(32).toString('base64url');

// ---------- código do QR ----------
const LETRAS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; // sem 0/O, 1/I/L
let codigo = null; // { texto, ate, erros } — só na memória: reiniciou, perdeu o valor
function novoCodigo() {
  codigo = { texto: Array.from({ length: 8 }, () => LETRAS[crypto.randomInt(LETRAS.length)]).join(''), ate: Date.now() + VALE_QR, erros: 0 };
  return codigo;
}
const codigoVivo = () => (codigo && Date.now() < codigo.ate ? codigo : (codigo = null));

const nomeDoAparelho = (ua = '') => (/iPhone/.test(ua) ? 'iPhone' : /iPad/.test(ua) ? 'iPad' : /Android/.test(ua) ? 'Android' : 'Aparelho');
function novaSessao(a) { const s = segredo(); a.sessoes = [resumo(s), ...(a.sessoes || [])].slice(0, 4); a.visto = Date.now(); salvar(); return s; }

// entra com o código do QR (aparelho novo) ou com o passe do ícone da Tela de Início (o iPhone não leva o login do Safari para o ícone)
function entrar({ codigo: c, instalar: i }, dono, ua) {
  if (i) {
    const h = resumo(i), a = cfg.aparelhos.find((x) => x.dono === dono && x.instalar?.some((p) => p.h === h && p.ate > Date.now()));
    if (!a) return null;
    a.instalar = a.instalar.filter((p) => p.h !== h); return novaSessao(a);
  }
  const vivo = codigoVivo(); if (!vivo) return null;
  const limpo = String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (!igual(limpo, vivo.texto)) { if (++vivo.erros >= MAX_ERROS) codigo = null; return null; }
  codigo = null; // vale uma vez só
  const a = { id: crypto.randomUUID(), nome: nomeDoAparelho(ua), dono, criado: Date.now(), sessoes: [], instalar: [] };
  cfg.aparelhos.push(a); return novaSessao(a);
}
function quemE(req, dono) {
  const m = String(req.headers.cookie || '').match(new RegExp('(?:^|;\\s*)' + COOKIE + '=([\\w-]+)')); if (!m) return null;
  const h = resumo(m[1]), a = cfg.aparelhos.find((x) => x.sessoes.includes(h));
  if (!a || a.dono !== dono || Date.now() - a.visto > SEM_USO) return null;
  if (Date.now() - a.visto > 60000) { a.visto = Date.now(); salvar(); }
  return a;
}

// ---------- a porta do celular ----------
const PERMITIDO = [
  ['GET', /^\/api\/(vivo|info|uso|offline|skills|skills\/ver)$/],
  ['GET', /^\/arquivo$/],
  ['GET POST', /^\/api\/conversas$/],
  ['GET PATCH DELETE', /^\/api\/conversas\/[\w-]+$/],
  ['POST', /^\/api\/conversas\/[\w-]+\/(enviar|parar)$/],
  ['GET POST', /^\/api\/fila$/],
  ['POST', /^\/api\/fila\/f[a-z0-9]+\/(tirar|agora)$/],
  ['POST', /^\/api\/papo\/[\w-]+\/(abrir|falar|fechar|imagem|imagem-errada|desfazer-nota)$/],
  ['GET', /^\/api\/papo\/foto\/[a-f0-9]+\.(jpg|png|webp)$/],
  ['GET', /^\/api\/lives$/], ['POST', /^\/api\/lives\/(ligar|desligar)$/],
  ['POST', /^\/api\/(anexo|tts|ouvir|ouvir\/preparar|voz\/corrigir)$/],
];
const PASSES = new Set(['/icone-180.png', '/icone-512.png', '/icone.png']); // antes de entrar, só o desenho do ícone
const json = (res, n, o) => { res.writeHead(n, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(o)); };
const html = (res, t, n = 200) => { res.writeHead(n, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(t); };
const lerPouco = (req) => new Promise((ok) => { let b = ''; req.on('data', (d) => { b += d; if (b.length > 2000) { ok({}); req.destroy(); } }); req.on('end', () => { try { ok(JSON.parse(b) || {}); } catch { ok({}); } }); req.on('error', () => ok({})); });

function paginaPrincipal(a, ua) {
  let passe = '';
  if (/iPhone|iPad|Macintosh/.test(ua)) { // o iPad se apresenta como Mac
    passe = segredo(); a.instalar = [{ h: resumo(passe), ate: Date.now() + VALE_INSTALAR }, ...(a.instalar || []).filter((p) => p.ate > Date.now())].slice(0, 6); salvar();
  }
  return fs.readFileSync(path.join(PUBLIC, 'index.html'), 'utf8')
    .replace('<meta name="viewport" content="width=device-width, initial-scale=1">', `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>window.CELULAR = true; document.documentElement.dataset.celular = '';</script>
<link rel="manifest" href="/celular.webmanifest${passe ? '?i=' + passe : ''}"><link rel="apple-touch-icon" href="/icone-180.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Claudete">`);
}
const manifesto = (i) => ({ name: 'Claudete', short_name: 'Claudete', lang: 'pt-BR', id: '/', scope: '/', start_url: '/entrar' + (i ? '?i=' + i : ''), display: 'standalone',
  background_color: '#faf9f5', theme_color: '#faf9f5', icons: [180, 512].map((t) => ({ src: `/icone-${t}.png`, sizes: `${t}x${t}`, type: 'image/png' })) });

async function porta(req, res, principal) {
  try {
    res.setHeader('X-Frame-Options', 'DENY'); res.setHeader('Referrer-Policy', 'no-referrer'); res.setHeader('X-Content-Type-Options', 'nosniff');
    const dono = req.headers['tailscale-user-login'];
    if (!dono) { res.writeHead(403); return res.end(); }
    const host = String(req.headers.host || ''), url = new URL(req.url, `http://${host}`), p = url.pathname, met = req.method, ua = String(req.headers['user-agent'] || '');
    // outro site aberto no celular não pode mandar pedidos no nome da pessoa
    if (met !== 'GET') {
      const o = req.headers.origin, deOnde = req.headers['sec-fetch-site'];
      let certo = false; try { certo = !!o && [host, cfg.host].includes(new URL(o).host); } catch {}
      if (!certo || (deOnde && deOnde !== 'same-origin')) return json(res, 403, { erro: 'pedido de outro site' });
    }
    if (met === 'GET' && PASSES.has(p)) return principal(req, res);
    if (met === 'GET' && p === '/celular.webmanifest') { res.writeHead(200, { 'Content-Type': 'application/manifest+json', 'Cache-Control': 'no-store' }); return res.end(JSON.stringify(manifesto((url.searchParams.get('i') || '').replace(/[^\w-]/g, '').slice(0, 64)))); }
    if (met === 'POST' && p === '/api/celular/entrar') {
      const s = entrar(await lerPouco(req), resumo(dono), ua);
      if (!s) return json(res, 401, { erro: 'Este código não vale mais. Gere outro no computador.' });
      res.setHeader('Set-Cookie', `${COOKIE}=${s}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=34560000`);
      return json(res, 200, { ok: true });
    }
    const a = quemE(req, resumo(dono));
    if (p === '/entrar') {
      if (a && !url.searchParams.has('trocar')) { res.writeHead(302, { Location: '/', 'Cache-Control': 'no-store' }); return res.end(); }
      return html(res, fs.readFileSync(path.join(PUBLIC, 'entrar.html'), 'utf8'));
    }
    if (!a) {
      if (met === 'GET' && !p.startsWith('/api/') && p !== '/arquivo') { res.writeHead(302, { Location: '/entrar', 'Cache-Control': 'no-store' }); return res.end(); }
      return json(res, 401, { erro: 'celular não conectado', entrar: true });
    }
    if (met === 'GET' && (p === '/' || p === '/index.html')) return html(res, paginaPrincipal(a, ua));
    if (met === 'GET' && p === '/api/pasta') return json(res, 200, { pronta: true }); // a tela de pasta é só do computador
    const api = p.startsWith('/api/') || p === '/arquivo';
    if (api ? !PERMITIDO.some(([m, r]) => m.split(' ').includes(met) && r.test(p)) : met !== 'GET') return json(res, 403, { erro: 'Isso só dá para mudar no computador.' });
    if (p === '/arquivo') res.setHeader('Content-Security-Policy', 'sandbox'); // arquivo aberto sozinho nunca roda código com o acesso da Claudete
    req.celular = a.id; vivas.set(res, a.id); res.on('close', () => vivas.delete(res));
    return await principal(req, res);
  } catch (e) { if (!res.headersSent) json(res, 500, { erro: e.message }); else res.end(); }
}

let servidor = null, principalGuardado = null, acordado = null;
const vivas = new Map(); // respostas em andamento → aparelho (desconectar corta na hora)
const abrirPorta = () => new Promise((ok, falha) => {
  if (servidor) return ok();
  const s = http.createServer((req, res) => porta(req, res, principalGuardado));
  s.once('error', (e) => falha(new Error(e.code === 'EADDRINUSE' ? 'outro programa está usando a porta do celular' : e.message)));
  s.listen(PORTA, '127.0.0.1', () => { servidor = s; ok(); });
});
function fecharPorta() { servidor?.close(); servidor?.closeAllConnections?.(); servidor = null; }
function cuidarDoSono() {
  const quer = cfg.ligado && cfg.acordado;
  if (quer && !acordado) { acordado = manterAcordado(); acordado?.on('exit', () => (acordado = null)); }
  else if (!quer && acordado) { acordado.kill(); acordado = null; }
}
// chamado quando a Claudete liga
export async function iniciarCelular(principal) {
  principalGuardado = principal;
  process.on('exit', () => { try { acordado?.kill(); } catch {} });
  if (!cfg.ligado) return;
  try { await abrirPorta(); } catch (e) { console.log('[celular]', e.message); }
  cuidarDoSono();
}

// ---------- Tailscale ----------
const ts = (args, espera = 15000) => new Promise((ok) => {
  let out = '', err = '', p; try { p = rodarTailscale(args); } catch (e) { return ok({ cod: -1, out, err: e.message }); }
  const t = setTimeout(() => p.kill(), espera);
  p.stdout.on('data', (d) => (out += d)); p.stderr.on('data', (d) => (err += d));
  p.on('error', (e) => { clearTimeout(t); ok({ cod: -1, out, err: e.message }); }); p.on('close', (cod) => { clearTimeout(t); ok({ cod, out, err }); });
});
const lerJson = (t) => { try { return JSON.parse(t); } catch { return null; } };
const semPonto = (d) => String(d || '').replace(/\.$/, '');
async function rede() {
  if (!programaTailscale()) return { fase: 'instalar' };
  const j = lerJson((await ts(['status', '--json'])).out);
  if (!j) return { fase: 'abrir' };
  if (j.BackendState === 'NeedsMachineAuth') return { fase: 'aprovar' };
  if (j.BackendState !== 'Running') return { fase: 'entrar' };
  return { fase: 'ligar', dns: semPonto(j.Self?.DNSName), https: !!j.CertDomains?.length,
    celulares: Object.values(j.Peer || {}).filter((x) => /ios|android/i.test(x.OS || '')).length };
}
async function publicado(dns) { // o que o Tailscale está repassando para a Claudete
  const j = lerJson((await ts(['serve', 'status', '--json'])).out) || {};
  const de = (n) => j.Web?.[`${dns}:${n}`]?.Handlers?.['/']?.Proxy;
  return { nosso: de(cfg.https) === ALVO, aberto: !!j.AllowFunnel?.[`${dns}:${cfg.https}`], livre: [443, 8443, 10000].find((n) => !de(n) && !j.TCP?.[n] || de(n) === ALVO) };
}
const endereco = (dns) => `https://${dns}${cfg.https === 443 ? '' : ':' + cfg.https}`;

let trabalho = null; // { texto, link, erro } do que está acontecendo agora
let pastaInstalador = null;
function comecar(texto, fn) {
  if (trabalho && !trabalho.fim) return;
  const t = (trabalho = { texto });
  fn(t).then(() => { t.fim = true; if (trabalho === t) trabalho = null; }, (e) => { t.fim = true; t.erro = e.message; });
}
async function ligar(t) {
  let r = await rede(); if (r.fase !== 'ligar') throw new Error('o Tailscale ainda não está pronto');
  // o nome do computador entra numa lista pública de certificados: troca por um que não diz nada sobre a pessoa ANTES de ligar o https
  if (!/^claudete(-\d+)?\./.test(r.dns)) {
    const s = await ts(['set', '--hostname=claudete']); if (s.cod) throw new Error('não consegui dar o nome "claudete" ao computador no Tailscale');
    for (let i = 0; i < 15 && !/^claudete(-\d+)?\./.test(r.dns); i++) { await new Promise((ok) => setTimeout(ok, 1000)); r = await rede(); }
    if (!/^claudete(-\d+)?\./.test(r.dns || '')) throw new Error('o Tailscale ainda não trocou o nome do computador. Espere um minuto e clique de novo');
  }
  const pub = await publicado(r.dns); if (!pub.livre) throw new Error('as portas do Tailscale já estão em uso por outro programa');
  cfg.https = pub.livre; await abrirPorta();
  await new Promise((ok, falha) => {
    let saida = '', p; try { p = rodarTailscale(['serve', '--bg', '--yes', `--https=${cfg.https}`, ALVO]); } catch (e) { return falha(e); }
    const limite = setTimeout(() => p.kill(), 10 * 60000);
    const ver = (d) => { saida += d; const l = saida.match(/https:\/\/login\.tailscale\.com\/[^\s"']+/); if (l && !t.link) { t.link = l[0]; t.texto = 'Falta uma permissão'; try { abrirLink(t.link); } catch {} } };
    p.stdout.on('data', ver); p.stderr.on('data', ver);
    p.on('error', (e) => { clearTimeout(limite); falha(e); });
    p.on('close', (c) => { clearTimeout(limite); if (!c) return ok(); console.log('[celular] tailscale serve:', saida.trim().slice(0, 500)); falha(new Error(t.link ? 'Depois de permitir na página que abriu, clique de novo em Ligar' : 'o Tailscale não aceitou ligar o acesso')); });
  });
  if ((await publicado(r.dns)).aberto) { await ts(['serve', `--https=${cfg.https}`, 'off']); throw new Error('o Tailscale estava com o acesso público ligado. Desliguei por segurança. Clique de novo'); }
  cfg.ligado = true; cfg.host = new URL(endereco(r.dns)).host; salvar(); cuidarDoSono();
}
async function desligar() {
  codigo = null; cfg.ligado = false; salvar(); fecharPorta(); cuidarDoSono();
  if (programaTailscale()) await ts(['serve', `--https=${cfg.https}`, 'off']);
}

// ---------- o painel 📱 do computador ----------
let conta = null;
async function estado() {
  const r = await rede(); let { fase } = r;
  if (fase !== 'instalar' && pastaInstalador) { fs.rmSync(pastaInstalador, { recursive: true, force: true }); pastaInstalador = null; }
  if (fase === 'ligar' && cfg.ligado) {
    const pub = await publicado(r.dns);
    if (pub.aberto) { await desligar(); trabalho = { fim: true, erro: 'O acesso público do Tailscale foi ligado por fora. Desliguei tudo por segurança.' }; }
    else if (pub.nosso && servidor) fase = r.https ? 'pronto' : 'https';
  }
  const c = fase === 'pronto' ? codigoVivo() : null, link = c && `${endereco(r.dns)}/entrar#c=${c.texto}`;
  return { fase, trabalho: trabalho && { texto: trabalho.texto, link: trabalho.link, erro: trabalho.erro }, ligado: cfg.ligado, acordado: cfg.acordado, celularesNaRede: r.celulares || 0,
    codigo: c && { texto: c.texto.slice(0, 4) + '-' + c.texto.slice(4), segundos: Math.round((c.ate - Date.now()) / 1000), qr: qrSvg(link), endereco: endereco(r.dns) },
    aparelhos: cfg.aparelhos.map(({ id, nome, criado, visto }) => ({ id, nome, criado, visto })) };
}
export async function rotaCelular(req, res, url, json, corpo) {
  const p = url.pathname;
  // só a própria tela da Claudete, neste computador, pode mexer aqui
  const local = (h) => /^(localhost|127\.0\.0\.1)(:\d+)?$/.test(h || '');
  let origem = true; try { origem = !req.headers.origin || local(new URL(req.headers.origin).host); } catch { origem = false; }
  if (req.celular || !local(req.headers.host) || !origem) return json(res, 403, { erro: 'Isso só dá para mudar no computador.' });
  if (p === '/api/celular' && req.method === 'GET') return json(res, 200, await (conta ||= estado().finally(() => (conta = null))));
  if (p === '/api/celular/qr-tailscale') return json(res, 200, { qr: qrSvg(SITE_TAILSCALE) });
  if (req.method !== 'POST') return json(res, 404, { erro: 'não encontrado' });
  if (p === '/api/celular/instalar') comecar('Baixando o Tailscale…', async () => { try { pastaInstalador = await instalarTailscale(); } catch (e) { abrirLink(SITE_TAILSCALE); throw new Error(`Não consegui abrir o instalador (${e.message}). Abri a página oficial: baixe por lá`); } });
  else if (p === '/api/celular/abrir') abrirTailscale();
  else if (p === '/api/celular/https') abrirLink('https://login.tailscale.com/admin/dns');
  else if (p === '/api/celular/ligar') comecar('Ligando…', ligar);
  else if (p === '/api/celular/desligar') await desligar();
  else if (p === '/api/celular/codigo') { if (!cfg.ligado) return json(res, 409, { erro: 'ligue o acesso primeiro' }); novoCodigo(); }
  else if (p === '/api/celular/acordado') { cfg.acordado = !!(await corpo(req)).ligado; salvar(); cuidarDoSono(); }
  else if (p === '/api/celular/desconectar') {
    const { id } = await corpo(req); cfg.aparelhos = cfg.aparelhos.filter((a) => a.id !== id); salvar();
    for (const [r, dono] of vivas) if (dono === id) r.destroy();
  } else return json(res, 404, { erro: 'não encontrado' });
  return json(res, 200, { ok: true });
}
