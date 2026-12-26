// Estúdio — interface de chat local que executa tudo pelo Claude Code (CLI) nesta máquina.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { pipeline } from 'node:stream';
import { WIN, TEMP, ambienteClaude, rodarClaude, encerrar, abrirLink } from './sistema.mjs'; // 🖥️ diferenças entre Mac e Windows
import { lerTokenReserva, tokenSemLogin, marcarErroLogin, rotaLogin } from './login.mjs'; // 🔑 login normal + reserva
import { fileURLToPath } from 'node:url';
import { tts, elevenConectado } from './eleven.mjs'; // voz do ElevenLabs (opcional)
import * as reserva from './reserva.mjs'; // plano B offline: cérebro (Ollama) e voz locais
import { iniciarFila, rotaFila, temFila, retomarDepois } from './fila.mjs'; // ⏳ mensagens mandadas enquanto o chat ainda trabalhava
import { rotaPapo, comPapo, papoEntregue, fecharPapo } from './papo.mjs'; // 🗣️ papo rápido por voz com o mascote

const ROOT = path.dirname(fileURLToPath(import.meta.url));
// 📁 pasta da Claudete (pasta.mjs): escolhida pela pessoa; sem escolha, no Mac mestre fica como sempre foi
const PASTA = (await import('./pasta.mjs')).resolver();
const WORKDIR = PASTA.workdir;
const DATA = PASTA.conversas;
const PUBLIC = path.join(ROOT, 'public');
const PORT = Number(process.env.PORT || 4545);
// chaves de API salvas pela aba 🔑 (ficam fora da Claudete, na pasta de configuração do sistema)
try { (await import('./chaves.mjs')).aplicarChaves(); } catch (e) { console.log('chaves não carregadas:', e.message); }
const CLAUDE_BIN = process.env.CLAUDE_BIN || 'claude';
if (PASTA.pronta) fs.mkdirSync(DATA, { recursive: true }); // disco desligado/1ª vez: NUNCA cria pasta vazia
else console.log(`📁 Pasta da Claudete: ${PASTA.motivo} — esperando a pessoa resolver na tela.`);
// sair limpo faz o vigia religar (com a pasta/versão nova)
const religar = () => { if (process.env.CLAUDETE_VIGIA) setTimeout(() => process.exit(0), 1500); else console.log('Reinicie a Claudete para aplicar.'); };

const SEM_CLAUDE = 'o Claude Code não está instalado neste computador. ' + (WIN ? 'Abra o PowerShell e rode: irm https://claude.ai/install.ps1 | iex' : 'Abra o Terminal e rode: curl -fsSL https://claude.ai/install.sh | bash');
const rodando = new Map(); // id da conversa -> processo do claude

// ---------- armazenamento ----------
const arq = (id) => path.join(DATA, `${id.replace(/[^a-zA-Z0-9-]/g, '')}.json`);
const ler = (id) => { try { return JSON.parse(fs.readFileSync(arq(id), 'utf8')); } catch { return null; } };
const nomes = new Map(); // nome que a pessoa escolheu: quem está respondendo tem a conversa antiga na mão e não pode desfazer
const salvar = (c, { mexeu = true } = {}) => {
  if (nomes.has(c.id)) { c.titulo = nomes.get(c.id); c.renomeada = true; }
  if (mexeu) c.atualizado = Date.now();
  try { fs.writeFileSync(arq(c.id), JSON.stringify(c, null, 2)); }
  catch (e) { console.error(`Falha ao salvar conversa ${c.id}: ${e.code || e.message}`); }
};
function listar() {
  return fs.readdirSync(DATA).filter((f) => f.endsWith('.json'))
    .map((f) => { try { const c = JSON.parse(fs.readFileSync(path.join(DATA, f), 'utf8'));
      return { id: c.id, titulo: c.titulo, atualizado: c.atualizado, rodando: rodando.has(c.id) }; } catch { return null; } })
    .filter(Boolean).sort((a, b) => b.atualizado - a.atualizado);
}

// ---------- utilidades http ----------
const json = (res, code, obj) => { res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(obj)); };
const corpo = (req) => new Promise((ok) => { let b = ''; req.on('data', (d) => (b += d)); req.on('end', () => { try { ok(b ? JSON.parse(b) : {}); } catch { ok({}); } }); });
// ✨ carimbo da tela: muda quando algum arquivo dela muda; a página aberta percebe e se recarrega (nova-versao.js)
let carimbo = { quando: 0, valor: '' };
function telaAtual() {
  if (Date.now() - carimbo.quando > 2000) try {
    const h = crypto.createHash('sha256'); for (const n of fs.readdirSync(PUBLIC).sort()) { const s = fs.statSync(path.join(PUBLIC, n)); if (s.isFile()) h.update(`${n}:${s.size}:${s.mtimeMs};`); }
    carimbo = { quando: Date.now(), valor: h.digest('hex').slice(0, 12) };
  } catch {} // arquivo sendo trocado agora: fica o anterior
  return carimbo.valor;
}
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.mp4': 'video/mp4', '.mp3': 'audio/mpeg', '.wav': 'audio/wav' };

function enviarArquivo(res, p, faixa) {
  fs.stat(p, (e, st) => {
    if (e || !st.isFile()) return json(res, 404, { erro: 'não encontrado' });
    const tipo = MIME[path.extname(p).toLowerCase()] || 'application/octet-stream';
    // o iPhone só toca vídeo se puder pedir um pedaço de cada vez ("Range")
    const f = /^bytes=(\d*)-(\d*)$/.exec(faixa || '');
    if (f && (f[1] || f[2]) && st.size) {
      const ini = f[1] ? Number(f[1]) : Math.max(0, st.size - Number(f[2])), fim = f[1] && f[2] ? Math.min(Number(f[2]), st.size - 1) : st.size - 1;
      if (ini > fim) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}` }); return res.end(); }
      res.writeHead(206, { 'Content-Type': tipo, 'Accept-Ranges': 'bytes', 'Content-Range': `bytes ${ini}-${fim}/${st.size}`, 'Content-Length': fim - ini + 1 });
      return pipeline(fs.createReadStream(p, { start: ini, end: fim }), res, () => {});
    }
    res.writeHead(200, { 'Content-Type': tipo, 'Accept-Ranges': 'bytes', 'Content-Length': st.size });
    pipeline(fs.createReadStream(p), res, () => {}); // fecha o arquivo mesmo se o navegador desistir no meio
  });
}

// ---------- execução do Claude Code ----------

// LOGIN RESERVA: token de 1 ano (claude setup-token) guardado no cofre do sistema (código em login.mjs).
// Só é usado quando o login normal (digital/claude.ai) falha por problema de login.
const pareceErroDeLogin = (s) => /401|unauthori|authenticat|\/login|not logged|log ?in|oauth|token.{0,30}(expir|revog|revok|invalid)|invalid.{0,20}(key|token|credential)/i.test(String(s || ''));

const pareceRede = (s) => /connection (error|refused|reset|closed)|unable to connect|fetch failed|ENOTFOUND|ECONN|ETIMEDOUT|EAI_AGAIN|ENETUNREACH|EHOSTUNREACH|network|socket|request timed out/i.test(String(s || ''));
const RETOMAR = `<aviso_do_aplicativo>A internet caiu no meio do seu trabalho nesta conversa e agora voltou. Continue o último pedido de onde parou. Antes, confira o que já ficou pronto, para não fazer nada em dobro (envio, postagem e compra principalmente). Se já estava tudo pronto ou a pessoa mudou de ideia, só diga isso. Faça apenas esse pedido: não comece ideias que ficaram para depois.</aviso_do_aplicativo>`;

function executar(conv, texto, opcoes, res, usandoReserva = false) {
  const args = ['-p', '--output-format', 'stream-json', '--verbose', '--include-partial-messages',
    '--permission-mode', opcoes.modo || 'acceptEdits'];
  if (opcoes.modelo) args.push('--model', opcoes.modelo);
  // conectores instalados pela aba 🔌 (escopo user): libera as ferramentas deles sem pedir permissão
  try {
    const mcps = Object.keys(JSON.parse(fs.readFileSync(path.join(os.homedir(), '.claude.json'), 'utf8')).mcpServers || {});
    if (mcps.length) args.push('--allowedTools', mcps.map((n) => 'mcp__' + n).join(','));
  } catch {}
  if (conv.sessionId) args.push('--resume', conv.sessionId);

  // remove variáveis de uma sessão "pai" para o claude filho rodar como sessão independente
  // (login da assinatura, nunca créditos da API). Por padrão usa o login normal; o token de 1 ano entra na segunda tentativa,
  // ou direto quando este computador só tem ele.
  const env = ambienteClaude(usandoReserva ? lerTokenReserva() : '');
  if (WIN) env.PYTHONUTF8 = '1'; // scripts das skills leem e escrevem com acento certo no Windows

  const proc = rodarClaude(args, { cwd: WORKDIR, env }, CLAUDE_BIN);
  rodando.set(conv.id, proc);
  proc.stdin.on('error', () => {}); // o Claude pode nem abrir, ou fechar antes de ler
  proc.stdin.end(comPapo(conv, texto)); // leva junto o que foi combinado por voz

  const msg = { papel: 'assistente', partes: [], inicio: Date.now() };
  conv.mensagens.push(msg);
  const ferramentas = new Map();
  const ev = (o) => { if (!res.writableEnded) res.write(`data: ${JSON.stringify(o)}\n\n`); };
  let buf = '', stderr = '', terminou = false, reservaMotivo = null, sintetico = '', caiu = false;
  // 📡 a internet caiu com o trabalho já começado: não refaz do zero nem passa para o reserva, continua quando ela voltar
  const cortou = (e) => {
    if (caiu || proc.killed || !temTexto() || !pareceRede(e) || !retomarDepois({ conv: conv.id, modo: opcoes.modo, modelo: opcoes.modelo, vezes: opcoes.vezes })) return caiu;
    caiu = true; const av = '📡 A internet caiu no meio. Continuo sozinha de onde parei quando ela voltar.'; msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av }); return true;
  };
  const temTexto = () => msg.partes.some((x) => x.tipo === 'texto' || x.tipo === 'ferramenta');

  const linha = (l) => {
    let o; try { o = JSON.parse(l); } catch { return; }
    if (o.type === 'system' && o.subtype === 'init') {
      conv.sessionId = o.session_id; salvar(conv);
      ev({ t: 'inicio', modelo: o.model });
    } else if (o.type === 'stream_event' && !o.parent_tool_use_id) {
      const e = o.event;
      if (e?.type === 'content_block_delta' && e.delta?.type === 'text_delta') ev({ t: 'delta', texto: e.delta.text });
    } else if (o.type === 'assistant' && o.message?.model === '<synthetic>') {
      sintetico = (o.message.content || []).map((b) => b.text || '').join('') || sintetico; // aviso do programa, não resposta: decide no 'result'
    } else if (o.type === 'assistant' && !o.parent_tool_use_id) {
      for (const b of o.message?.content || []) {
        if (b.type === 'text' && b.text) msg.partes.push({ tipo: 'texto', texto: b.text });
        else if (b.type === 'tool_use') {
          const p = { tipo: 'ferramenta', id: b.id, nome: b.name, entrada: b.input };
          ferramentas.set(b.id, p); msg.partes.push(p);
          ev({ t: 'ferramenta', id: b.id, nome: b.name, entrada: b.input });
        }
      }
      salvar(conv);
    } else if (o.type === 'user') {
      for (const b of (Array.isArray(o.message?.content) ? o.message.content : [])) {
        if (b.type !== 'tool_result') continue;
        let c = b.content;
        if (Array.isArray(c)) c = c.map((x) => (x.type === 'text' ? x.text : `[${x.type}]`)).join('\n');
        c = String(c ?? '').slice(0, 6000);
        const p = ferramentas.get(b.tool_use_id);
        if (p) { p.resultado = c; p.erro = !!b.is_error; }
        ev({ t: 'resultado', id: b.tool_use_id, conteudo: c, erro: !!b.is_error });
      }
      salvar(conv);
    } else if (o.type === 'result') {
      terminou = true;
      if (o.session_id) conv.sessionId = o.session_id;
      // Claude caiu (rede, limite, sobrecarga) sem responder nada → passa a vez pro cérebro reserva local
      if (o.is_error && !temTexto() && (reserva.pareceFalha(o.result || o.subtype) || pareceErroDeLogin(o.result))) { reservaMotivo = o.result || o.subtype; return; }
      if (!o.is_error && !msg.partes.length && sintetico) msg.partes.push({ tipo: 'texto', texto: sintetico });
      if (!o.is_error) { marcarErroLogin(null); papoEntregue(conv); } // respondeu: o login está bom, e ele já sabe do papo por voz
      if (usandoReserva && !o.is_error) msg.login = 'reserva';
      msg.custo = o.total_cost_usd; msg.duracao = o.duration_ms; if (o.is_error) msg.erro = String(o.result || o.subtype).slice(0, 300); // o cérebro reserva conta à pessoa que parou no meio
      if (o.is_error) cortou(o.result || o.subtype);
      if (o.is_error && !msg.partes.length) msg.partes.push({ tipo: 'texto', texto: `⚠️ ${o.result || o.subtype}` });
      salvar(conv);
      ev({ t: 'fim', custo: o.total_cost_usd, duracao: o.duration_ms, erro: o.is_error && !caiu ? (o.result || o.subtype) : null });
    }
  };

  proc.stdout.on('data', (d) => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { linha(buf.slice(0, i)); buf = buf.slice(i + 1); } });
  proc.stderr.on('data', (d) => (stderr += d));
  proc.on('error', (e) => { stderr += e.code === 'ENOENT' ? SEM_CLAUDE : e.message; });
  proc.on('close', (code) => {
    if (buf.trim()) linha(buf);
    rodando.delete(conv.id);
    // login normal caiu → tenta de novo com o login reserva (token de 1 ano), sem o usuário perceber
    if (!usandoReserva && !proc.killed && !temTexto() && pareceErroDeLogin(reservaMotivo || stderr) && lerTokenReserva()) {
      console.log(`[login] login normal falhou (${String(reservaMotivo || stderr).trim().slice(0, 120)}) → usando o login reserva`);
      conv.mensagens.splice(conv.mensagens.indexOf(msg), 1);
      return executar(conv, texto, opcoes, res, true);
    }
    if (opcoes.retomar && !proc.killed && !temTexto() && pareceRede(reservaMotivo || stderr) && retomarDepois({ conv: conv.id, ...opcoes })) { // caiu de novo antes de começar: tira a tentativa do chat e espera
      conv.mensagens.splice(conv.mensagens.indexOf(msg) - 1, 2); salvar(conv); return res.end();
    }
    if (!proc.killed && !temTexto() && pareceErroDeLogin(reservaMotivo || stderr)) {
      const falhou = usandoReserva ? 'O login normal caiu e o login reserva também não funcionou' : 'O login normal caiu e não há login reserva salvo';
      console.log('[login] ' + falhou);
      marcarErroLogin(String(reservaMotivo || stderr).trim().slice(0, 300));
      const nunca = !usandoReserva && /not logged/i.test(reservaMotivo || stderr);
      const aviso = nunca ? '🔑 Falta entrar na sua conta do Claude neste computador. Abra 🔐 Login na barra da esquerda e clique em "Entrar de novo (login normal)".'
        : `🔑 ${falhou}. Abra 🔐 Login na barra da esquerda pra entrar de novo — ou pergunte aqui que eu explico o passo a passo.`;
      msg.partes.push({ tipo: 'aviso', texto: aviso }); ev({ t: 'aviso', texto: aviso });
    }
    if (!opcoes.retomar && !proc.killed && !temTexto() && (reservaMotivo || (!terminou && (stderr.includes(SEM_CLAUDE) || reserva.pareceFalha(stderr || 'falha') || pareceErroDeLogin(stderr))))) {
      return comReserva(conv, texto, res, { motivo: reservaMotivo || stderr.trim().slice(0, 250) || `claude saiu com código ${code}`, msg });
    }
    if (!terminou && cortou(stderr)) { msg.erro = stderr.trim().slice(0, 300); salvar(conv); ev({ t: 'fim' }); }
    else if (!terminou || (opcoes.retomar && !msg.partes.length)) {
      const erro = proc.killed ? 'Interrompido.' : (reservaMotivo || stderr.trim() || `claude saiu com código ${code}`);
      msg.partes.push({ tipo: 'aviso', texto: erro });
      salvar(conv);
      ev({ t: 'fim', erro });
    }
    res.end();
  });
  res.on('close', () => { /* se a aba fechar, o claude continua e salva no arquivo */ });
}

// o cérebro reserva também conta como "trabalhando neste chat" (senão a próxima da fila podia começar por cima) e o ■ para a resposta dele
async function comReserva(conv, texto, res, o) {
  const vaga = { ctl: new AbortController(), kill() { this.killed = true; this.ctl.abort(); } }; rodando.set(conv.id, vaga);
  try { return await reserva.executarLocal(conv, texto, res, { ...o, salvar, sinal: vaga.ctl.signal }); }
  finally { if (rodando.get(conv.id) === vaga) rodando.delete(conv.id); }
}

// põe a mensagem na conversa e escolhe quem responde (vem da tela ou da fila)
async function mandar(conv, b, res) {
  const texto = String(b.texto).trim(); rodando.set(conv.id, { kill() { this.killed = true; } });
  try {
    if (!conv.mensagens.length && !conv.renomeada) conv.titulo = texto.replace(/\s+/g, ' ').slice(0, 60);
    conv.mensagens.push({ papel: 'usuario', texto, quando: Date.now(), ...(b.retomar ? { retomada: true } : {}), ...(b.ditado ? { ditado: String(b.ditado).slice(0, 8000) } : {}) }); // ditado: como o microfone ouviu, antes do corretor
    salvar(conv);
    // "🏠 Local" escolhido no seletor, ou sem internet → cérebro reserva no próprio Mac
    if (String(b.modelo || '').startsWith('local')) {
      const mod = String(b.modelo).split(':').slice(1).join(':') || reserva.MODELO_RESERVA;
      return await comReserva(conv, texto, res, { modelo: mod, soLocal: true });
    }
    if (b.retomar) return executar(conv, RETOMAR, { modo: b.modo, modelo: b.modelo, vezes: b.vezes, retomar: true }, res, !!(await tokenSemLogin()));
    if (!(await reserva.online())) return await comReserva(conv, texto, res, { motivo: 'sem internet' });
    return executar(conv, texto, { modo: b.modo, modelo: b.modelo }, res, !!(await tokenSemLogin()));
  } catch (e) { rodando.delete(conv.id); throw e; }
}

// ---------- rotas ----------
const atender = async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const p = url.pathname;
  const m = p.match(/^\/api\/conversas\/([\w-]+)(\/\w+)?$/);
  try {
    if (p === '/api/vivo') return json(res, 200, { ok: true, tela: telaAtual(), ocupado: rodando.size > 0 || temFila() });
    if (p.startsWith('/api/pasta')) return (await import('./pasta.mjs')).rotaPasta(req, res, url, json, corpo, { ocupado: () => rodando.size > 0, reiniciar: religar });
    if (p.startsWith('/api/celular')) return await (await import('./celular.mjs')).rotaCelular(req, res, url, json, corpo); // 📱
    if (p === '/api/trancadas') return await (await import('./chaves-trancadas.mjs')).rotaTrancadas(req, res, json, corpo);
    if (p === '/api/relatorio') return json(res, 200, { texto: await (await import('./relatorio.mjs')).relatorio(req.headers['user-agent']) });
    // 📴 ferramentas para usar sem internet (código em offline.mjs)
    if (p.startsWith('/api/offline')) return (await import('./offline.mjs')).rotaOffline(req, res, p, json, reserva.jaTemOffline);
    if (p === '/api/ouvir' || p === '/api/ouvir/preparar') return await (await import('./offline.mjs')).rotaOuvir(req, res, p, json);
    // sem pasta pronta (1ª vez ou disco desligado): só a tela de pasta funciona
    if (!PASTA.pronta && (p.startsWith('/api/') || p === '/arquivo') && !['/api/info', '/api/atualizar', '/api/login'].some((x) => p.startsWith(x)))
      return json(res, 503, { erro: PASTA.motivo === 'primeira vez' ? 'escolha a pasta da Claudete primeiro' : `a pasta da Claudete não está disponível (${PASTA.motivo})`, pasta: true });
    if (p === '/api/info') return json(res, 200, { sistema: process.platform, workdir: WORKDIR, pastaPronta: PASTA.pronta, elevenlabs: elevenConectado(), vozLocal: reserva.vozLocalInstalada(), ouvirOffline: reserva.ouvirOffline(), ...(await (async () => { const [ms, online] = await Promise.all([reserva.modelosNaTela(), reserva.online()]); return { ollama: !!ms, modelosLocais: ms || [], online }; })()) });
    if (p === '/api/conversas' && req.method === 'GET') return json(res, 200, listar());
    if (p === '/api/conversas' && req.method === 'POST') {
      const c = { id: crypto.randomUUID(), titulo: 'Nova conversa', mensagens: [], sessionId: null, criado: Date.now() };
      salvar(c); return json(res, 200, c);
    }
    if (m) {
      const conv = ler(m[1]);
      if (!conv) return json(res, 404, { erro: 'conversa não encontrada' });
      const acao = m[2];
      if (!acao && req.method === 'GET') return json(res, 200, { ...conv, rodando: rodando.has(conv.id) });
      if (!acao && req.method === 'PATCH') { // renomear não conta como conversa nova: o chat fica no mesmo lugar da lista
        const t = String((await corpo(req)).titulo || '').replace(/\s+/g, ' ').trim().slice(0, 120), c = ler(conv.id); if (!c) return json(res, 404, { erro: 'conversa não encontrada' });
        if (t) { nomes.set(c.id, t); salvar(c, { mexeu: false }); } return json(res, 200, c);
      }
      if (!acao && req.method === 'DELETE') { encerrar(rodando.get(conv.id)); fecharPapo(conv.id); fs.unlinkSync(arq(conv.id)); return json(res, 200, { ok: true }); }
      if (acao === '/parar' && req.method === 'POST') { encerrar(rodando.get(conv.id), 'SIGINT'); return json(res, 200, { ok: true }); }
      if (acao === '/enviar' && req.method === 'POST') {
        if (rodando.has(conv.id)) return json(res, 409, { erro: 'já está rodando' });
        const b = await corpo(req);
        const texto = String(b.texto || '').trim();
        if (!texto) return json(res, 400, { erro: 'texto vazio' });
        if (rodando.has(conv.id)) return json(res, 409, { erro: 'já está rodando' }); // começou enquanto o pedido chegava
        res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache', Connection: 'keep-alive' });
        // o Safari derruba a conexão se passar ~60s sem chegar nada (ex.: Claude rodando um comando longo);
        // um "ping" a cada 15s mantém a conexão viva (o app ignora linhas que não começam com "data: ")
        const ping = setInterval(() => { if (!res.writableEnded) res.write(': ping\n\n'); }, 15000);
        res.on('close', () => clearInterval(ping));
        return await mandar(conv, b, res);
      }
    }
    if (p.startsWith('/api/fila')) return await rotaFila(req, res, p, json, corpo);
    if (p.startsWith('/api/papo/')) return await rotaPapo(req, res, p, json, corpo, { ler, salvar, rodando, bin: CLAUDE_BIN });
    // anexos: o navegador manda o arquivo cru; salvamos em <pasta de trabalho>/entrada/ e devolvemos o caminho
    if (p === '/api/anexo' && req.method === 'POST') {
      const pasta = path.join(WORKDIR, 'entrada');
      fs.mkdirSync(pasta, { recursive: true });
      const bruto = path.basename(String(url.searchParams.get('nome') || 'arquivo'));
      const ext = path.extname(bruto).toLowerCase().replace(/[^.\w]/g, '');
      const base = path.basename(bruto, path.extname(bruto)).normalize('NFD').replace(/[\u0300-\u036f]/g, '')
        .replace(/[^\w-]+/g, '_').slice(0, 60) || 'arquivo';
      const carimbo = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
      const destino = path.join(pasta, `${carimbo}-${base}${ext}`);
      const out = fs.createWriteStream(destino);
      req.pipe(out);
      return out.on('finish', () => json(res, 200, { caminho: destino, tamanho: fs.statSync(destino).size }))
        .on('error', (e) => json(res, 500, { erro: e.message }));
    }
    // 📊 uso da assinatura e 🔑 chaves de API (código em uso.mjs e chaves.mjs)
    if (p === '/api/uso' && req.method === 'GET') return (await import('./uso.mjs')).rotaUso(req, res, json, DATA);
    if (p.startsWith('/api/login')) return rotaLogin(req, res, url, json, corpo);
    // 🔄 atualizações pelo GitHub privado (código em atualizar.mjs)
    if (p.startsWith('/api/atualizar')) return (await import('./atualizar.mjs')).rotaAtualizar(req, res, url, json, corpo, {
      ocupado: () => rodando.size > 0,
      reiniciar: religar, // sob o vigia: religa já com o código novo (e desfaz sozinho se não ligar)
    });
    if (p.startsWith('/api/chaves')) return (await import('./chaves.mjs')).rotaChaves(req, res, url, json, corpo);
    // aba Conectores (MCP): catálogo, busca no registro oficial, instalar/remover/testar (código em conectores.mjs)
    if (p.startsWith('/api/conectores')) return (await import('./conectores.mjs')).rotaConectores(req, res, url, json, corpo, CLAUDE_BIN);
    if (p.startsWith('/api/canais')) return await (await import('./youtube-canais.mjs')).rotaCanais(req, res, url, json, corpo); // 📺 canais do YouTube
    if (p.startsWith('/api/lives')) return await (await import('./lives.mjs')).rotaLives(req, res, url, json, corpo); // 🔴 lives 24 h
    // atalho Skills: listar, ver SKILL.md e baixar .zip (código em skills.mjs)
    if (p.startsWith('/api/skills')) return (await import('./skills.mjs')).rotaSkills(req, res, url, WORKDIR, json);
    // comandos de voz que pedem o Claude (acentuação, ortografia, reescrever) — código em voz.mjs
    if (p.startsWith('/api/voz/')) return (await import('./voz.mjs')).rotaVoz(req, res, p, json, CLAUDE_BIN);
    if (p === '/api/tts' && req.method === 'POST') {
      const b = await corpo(req);
      const texto = String(b.texto || '');
      if (b.motor !== 'local') {
        try { const audio = await tts(texto); res.writeHead(200, { 'Content-Type': 'audio/mpeg', 'X-Voz': 'elevenlabs' }); return res.end(audio); }
        catch (e) { console.log('ElevenLabs falhou, usando voz local:', e.message); }
      }
      // voz reserva local (Kokoro/Piper/Mac), sem internet
      const audio = await reserva.ttsLocal(texto, { motor: b.vozLocalMotor, voz: b.vozLocal });
      res.writeHead(200, { 'Content-Type': 'audio/wav', 'X-Voz': 'local' }); return res.end(audio);
    }
    // arquivos da pasta de trabalho (para pré-visualizar imagens/vídeos gerados)
    if (p === '/arquivo') {
      const alvo = path.resolve(WORKDIR, url.searchParams.get('p') || '');
      const dentro = (raiz) => (WIN ? alvo.toLowerCase().startsWith((raiz + path.sep).toLowerCase()) : alvo.startsWith(raiz + path.sep)); // no Windows maiúscula e minúscula são iguais
      if (!dentro(WORKDIR) && !dentro(WIN ? TEMP : '/tmp')) return json(res, 403, { erro: 'fora da pasta de trabalho' });
      return enviarArquivo(res, alvo, req.headers.range);
    }
    const f = path.resolve(PUBLIC, '.' + (p === '/' ? '/index.html' : p));
    if (!f.startsWith(PUBLIC)) return json(res, 403, {});
    res.setHeader('Cache-Control', 'no-cache'); // recarregou = vem a tela nova, nunca a guardada
    return enviarArquivo(res, f, req.headers.range);
  } catch (e) {
    if (!res.headersSent) json(res, 500, { erro: e.message }); else res.end();
  }
};
const server = http.createServer(atender);
if (PASTA.pronta) iniciarFila({ ler, rodando, mandar, online: reserva.online }, DATA);

for (const s of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(s, () => process.exit(0)); // sair sempre fecha a voz e o motor offline
server.listen(PORT, '127.0.0.1', () => {
  const u = `http://localhost:${PORT}`;
  console.log(`Claudete rodando em ${u}\nPasta de trabalho do Claude: ${WORKDIR}`);
  if (process.env.ABRIR !== '0') abrirLink(u);
  import('./celular.mjs').then((c) => c.iniciarCelular(atender)).catch((e) => console.log('[celular]', e.message)); // 📱 porta separada, com trava própria
  if (PASTA.pronta) import('./lives.mjs').then((l) => l.iniciarLives()).catch((e) => console.log('[lives]', e.message)); // 🔴 religa as lives que estavam no ar
  // ficou de pé 20 s depois de uma atualização → a versão nova "provou que liga"
  setTimeout(async () => { try { (await import('./atualizar.mjs')).confirmarQueLigou(); } catch {} }, 20000).unref();
  // app instalado: garante as skills do pacote dentro da pasta da Claudete (útil logo depois de escolher/trocar a pasta)
  if (PASTA.pronta) import('./atualizar.mjs').then((a) => a.instalarSkills()).catch(() => {});
  if (PASTA.pronta) import('./offline.mjs').then((o) => o.retomar()).catch((e) => console.log('[offline]', e.message)); // download que ficou no meio
});

// 💾 cópia de segurança sozinha: 5 min depois de ligar e depois a cada 3 h (histórico git + cópia do dia no SSD).
// Roda num processo separado pra não travar o chat. Resultado em data/copia-seguranca.log.
// Só no computador MESTRE: no app instalado (cliente) o código tem que ficar igual ao do GitHub.
async function copiaDeSeguranca() {
  try { if ((await import('./atualizar.mjs')).papel() !== 'mestre') return; } catch { return; }
  const p = spawn(process.execPath, [path.join(path.dirname(fileURLToPath(import.meta.url)), 'copia-seguranca.mjs')], { stdio: 'ignore', windowsHide: true });
  p.on('error', () => {});
}
setTimeout(copiaDeSeguranca, 5 * 60 * 1000).unref();
setInterval(copiaDeSeguranca, 3 * 60 * 60 * 1000).unref();
