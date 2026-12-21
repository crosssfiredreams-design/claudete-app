// 🔑 Login da Claudete: login normal (conta do Mac) + login reserva (token de 1 ano no Keychain).
// Os tokens só ficam no servidor/Keychain e NUNCA vão para o navegador.
import { execFile, execFileSync, spawn } from 'node:child_process';

const RESERVA = ['-a', 'claudete', '-s', 'claudete-windows-claude-token'];
const USO = 'https://api.anthropic.com/api/oauth/usage'; // consulta grátis: serve pra testar se um login vale

let ultimoErro = null; // { quando, texto } — último erro de login visto numa conversa
export const marcarErroLogin = (texto) => { ultimoErro = texto ? { quando: new Date().toISOString(), texto } : null; };

export function lerTokenReserva() {
  try {
    const t = execFileSync('security', ['find-generic-password', ...RESERVA, '-w'], { encoding: 'utf8', timeout: 5000 }).trim();
    return t.startsWith('sk-ant-oat') ? t : '';
  } catch { return ''; }
}

const credNormal = () => new Promise((ok) => execFile('security', ['find-generic-password', '-s', 'Claude Code-credentials', '-w'], { timeout: 10000 },
  (e, out) => { try { ok(e ? null : JSON.parse(out).claudeAiOauth); } catch { ok(null); } }));

// O token de 1 ano (setup-token) só tem permissão de CONVERSAR (não de ver o uso da conta),
// então o teste dele é mandar uma mensagem mínima pelo próprio Claude Code (modelo haiku, gasto quase zero).
const ERRO_LOGIN = /401|403|unauthori|authenticat|\/login|not logged|oauth|revok|revog|expired|invalid.{0,20}(key|token|credential)/i;
let cacheReserva = { quando: 0, token: '', res: null };
function testarReserva(token, { forcar = false } = {}) {
  if (!forcar && cacheReserva.token === token && Date.now() - cacheReserva.quando < 15 * 60e3) return Promise.resolve(cacheReserva.res);
  const env = { ...process.env };
  for (const k of Object.keys(env)) if (k === 'CLAUDECODE' || k.startsWith('CLAUDE_CODE_')) delete env[k];
  delete env.ANTHROPIC_API_KEY; delete env.ANTHROPIC_AUTH_TOKEN;
  env.CLAUDE_CODE_OAUTH_TOKEN = token;
  return new Promise((ok) => {
    execFile(process.env.CLAUDE_BIN || 'claude', ['-p', '--model', 'haiku', '--output-format', 'json', 'Responda só: ok'],
      { env, cwd: '/tmp', timeout: 90000, maxBuffer: 1e6 }, (e, out, errOut) => {
        let res;
        let j = null; try { j = JSON.parse(out); } catch {}
        if (j && !j.is_error) res = { ok: true };
        else {
          const msg = String((j && j.result) || errOut || e?.message || '');
          res = ERRO_LOGIN.test(msg) ? { ok: false, info: 'não funciona (vencido ou cancelado)' }
            : { ok: null, info: 'não deu pra testar agora (' + msg.trim().slice(0, 80) + ')' };
        }
        if (res.ok !== null) cacheReserva = { quando: Date.now(), token, res };
        ok(res);
      });
  });
}

async function testar(token) {
  try {
    const r = await fetch(USO, { headers: { Authorization: 'Bearer ' + token, 'anthropic-beta': 'oauth-2025-04-20' }, signal: AbortSignal.timeout(12000) });
    if (r.ok) return { ok: true };
    if (r.status === 401 || r.status === 403) return { ok: false, info: 'não funciona (vencido ou cancelado)' };
    return { ok: null, info: `o site do Claude respondeu ${r.status}, não deu pra testar agora` };
  } catch (e) { return { ok: null, info: 'sem internet pra testar agora' }; }
}

async function status() {
  const c = await credNormal();
  let normal;
  if (!c?.accessToken) normal = { ok: false, info: 'não há login feito neste Mac' };
  else {
    const t = await testar(c.accessToken);
    // o código do login normal vence a cada poucas horas e se renova sozinho; 401 aqui não quer dizer que caiu
    normal = t.ok === false && c.refreshToken ? { ok: true, info: 'conectado (renova sozinho na próxima mensagem)' } : t.ok ? { ok: true, info: 'conectado' } : t;
  }
  const tok = lerTokenReserva();
  const reserva = tok ? await testarReserva(tok) : { ok: false, info: 'nenhum token salvo' };
  if (reserva.ok) reserva.info = 'funcionando';
  return { normal, reserva, ultimoErro };
}

function abrirTerminal(comando) {
  const script = `tell application "Terminal"\nactivate\ndo script ${JSON.stringify(comando)}\nend tell`;
  return new Promise((ok, falha) => execFile('osascript', ['-e', script], { timeout: 15000 }, (e) => (e ? falha(e) : ok())));
}
const COMANDOS = {
  normal: `clear; echo; echo "  👉 Quando o Claude abrir, digite  /login  e aperte Enter."; echo "  👉 Escolha a opção da ASSINATURA (Claude account with subscription)."; echo "  👉 Depois de 'Login successful', digite  /exit  e aperte Enter."; echo; env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN claude`,
  token: `clear; echo; echo "  👉 O navegador vai abrir: entre na conta e clique em Authorize."; echo "  👉 Depois copie o código que começa com sk-ant-oat01- e cole na aba 🔐 Login da Claudete."; echo; env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN claude setup-token`,
};

// ---------- token reserva AUTOMÁTICO ----------
// Roda o "claude setup-token" escondido (num terminal de mentira, pra ele achar que está num Terminal de verdade),
// espera o usuário clicar em Authorize no navegador, pega o código sozinho, TESTA e só então troca o do Keychain.
// O login normal nunca é tocado; se o token novo não funcionar, o antigo continua lá.
// O código nunca é escrito em log, tela ou arquivo.
let auto = null; // { fase, info, link, inicio, proc }
const semCores = (s) => s.replace(/\x1b\[[0-9;?]*[ -\/]*[@-~]/g, '').replace(/\x1b\][^\x07]*\x07/g, '').replace(/\r/g, '\n');
function estadoAuto() { return auto ? { fase: auto.fase, info: auto.info, link: auto.link || null, segundos: Math.round((Date.now() - auto.inicio) / 1000) } : { fase: 'parado' }; }
function iniciarAuto() {
  if (auto && ['abrindo', 'esperando', 'testando'].includes(auto.fase)) return; // já tem um rodando
  const env = { ...process.env };
  for (const k of Object.keys(env)) if (k === 'CLAUDECODE' || k.startsWith('CLAUDE_CODE_')) delete env[k];
  delete env.ANTHROPIC_API_KEY; delete env.ANTHROPIC_AUTH_TOKEN;
  env.COLUMNS = '500'; // linha larga: o código não quebra no meio
  const bin = process.env.CLAUDE_BIN || 'claude';
  const pty = new URL('./ferramentas/pty-rodar.py', import.meta.url).pathname;
  const proc = spawn('python3', ['-I', pty, bin, 'setup-token'], { env, cwd: '/tmp' });
  const a = auto = { fase: 'abrindo', info: 'Abrindo o navegador…', inicio: Date.now(), proc, saida: '', enter: false };
  const acabar = (fase, info) => { if (a.fase === 'ok' || a.fase === 'erro') return; a.fase = fase; a.info = info; a.saida = ''; try { proc.kill(); } catch {} clearTimeout(a.timer); };
  a.timer = setTimeout(() => acabar('erro', 'Passaram 5 minutos sem autorizar. Clique de novo quando quiser tentar.'), 5 * 60e3);
  proc.stdout.on('data', async (d) => {
    a.saida = (a.saida + semCores(String(d))).slice(-20000);
    const link = a.saida.match(/https:\/\/\S*(?:oauth|authorize)\S*/i)?.[0];
    if (link && !a.link) { a.link = link; a.fase = 'esperando'; a.info = 'Navegador aberto: clique em Authorize (Autorizar).'; }
    if (!a.enter && /press enter|pressione enter/i.test(a.saida)) { a.enter = true; proc.stdin.write('\r'); }
    // ("Paste code here if prompted" aparece sempre como opção extra: não é erro, segue esperando o Authorize)
    const token = a.saida.match(/sk-ant-oat01-[A-Za-z0-9_-]{60,}(?=\s)/)?.[0]; // só pega quando a linha do código terminou
    if (!token || a.fase === 'testando') return;
    a.fase = 'testando'; a.info = 'Código recebido! Testando se funciona…'; a.saida = '';
    try { proc.kill(); } catch {}
    const t = await testarReserva(token, { forcar: true });
    if (t.ok === false) return acabar('erro', 'O token novo não funcionou. O antigo continua salvo, nada foi mexido.');
    try { execFileSync('security', ['add-generic-password', '-U', ...RESERVA, '-w', token], { timeout: 10000 }); }
    catch (e) { return acabar('erro', 'Não consegui salvar no Keychain: ' + e.message); }
    acabar('ok', t.ok ? '✅ Token novo gerado, testado e salvo sozinho!' : '✅ Token novo salvo (não deu pra testar agora, sem internet).');
  });
  let errTxt = '';
  proc.stderr.on('data', (d) => (errTxt = (errTxt + semCores(String(d))).slice(-500)));
  proc.on('close', (code) => { if (a.fase === 'abrindo' || a.fase === 'esperando') acabar('erro', `O gerador fechou antes de terminar (código ${code}${errTxt.trim() ? ': ' + errTxt.trim().slice(0, 200) : ''}). Use o jeito manual.`); });
  proc.on('error', (e) => acabar('erro', 'Não consegui rodar o gerador: ' + e.message));
}

export async function rotaLogin(req, res, url, json, corpo) {
  if (url.pathname === '/api/login/auto') {
    if (req.method === 'POST') { iniciarAuto(); return json(res, 200, estadoAuto()); }
    if (req.method === 'DELETE') { if (auto?.proc) try { auto.proc.kill(); } catch {} auto = null; return json(res, 200, { fase: 'parado' }); }
    return json(res, 200, estadoAuto());
  }
  const p = url.pathname;
  if (p === '/api/login' && req.method === 'GET') return json(res, 200, await status());
  if (p === '/api/login/abrir' && req.method === 'POST') {
    const { qual } = await corpo(req);
    if (!COMANDOS[qual]) return json(res, 400, { erro: 'opção inválida' });
    try { await abrirTerminal(COMANDOS[qual]); return json(res, 200, { ok: true }); }
    catch (e) { return json(res, 500, { erro: 'Não consegui abrir o Terminal: ' + e.message }); }
  }
  if (p === '/api/login/reserva' && req.method === 'POST') {
    const token = String((await corpo(req)).token || '').trim();
    if (!/^sk-ant-oat01-[\w-]{20,}$/.test(token)) return json(res, 400, { erro: 'Isso não parece o token. Ele começa com sk-ant-oat01- e é bem comprido. Copie de novo do Terminal.' });
    const t = await testarReserva(token, { forcar: true });
    if (t.ok === false) return json(res, 400, { erro: 'Esse token não funciona (vencido ou cancelado). Gere outro com o botão "Gerar token novo".' });
    try { execFileSync('security', ['add-generic-password', '-U', ...RESERVA, '-w', token], { timeout: 10000 }); }
    catch (e) { return json(res, 500, { erro: 'Não consegui salvar no Keychain: ' + e.message }); }
    return json(res, 200, { ok: true, testado: t.ok === true });
  }
  return json(res, 404, { erro: 'rota de login desconhecida' });
}
