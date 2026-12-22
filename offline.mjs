// 📴 Ferramentas para usar sem internet: a pessoa escolhe baixar (ou não) na primeira vez, ou depois em ⚙️ Configurações.
//   motor  = Ollama (roda o modelo)            modelo = conversa e enxerga imagens
//   python = Python próprio, só da Claudete    voz    = Kokoro (lê as respostas)
//   ouvir  = Whisper (ditado e áudios anexados)
// Fica tudo em <pasta da Claudete>/ferramentas-offline: não instala nada no computador e não mexe no que a pessoa já tem.
// Continua de onde parou (internet caiu, Claudete fechou) e confere cada arquivo (sha256) antes de usar.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { WIN, TAR, encerrar } from './sistema.mjs';
import { resolver, lerConfig, gravarConfig } from './pasta.mjs';

const APP = path.dirname(fileURLToPath(import.meta.url));
const GH = 'https://github.com/';
export const MODELO = 'qwen3-vl:4b-instruct';
const V_OLLAMA = 'v0.40.25', V_UV = '0.14.0';
const PACOTES = ['kokoro-onnx==0.6.1', 'onnxruntime==1.32.0', 'numpy==2.5.5', 'soundfile==0.14.0', 'pywhispercpp==1.5.1'];
// versões fixas: só entra arquivo igual ao que foi testado
const SISTEMAS = {
  'darwin-arm64': {
    motor: { url: `${GH}ollama/ollama/releases/download/${V_OLLAMA}/ollama-darwin.tgz`, tam: 195338844, sha: '156f23311c9c6fe4c103f9f8dcbb9333856993d670991ab77205cfe23eadd988' },
    uv: { url: `${GH}astral-sh/uv/releases/download/${V_UV}/uv-aarch64-apple-darwin.tar.gz`, tam: 14761448, sha: '9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1' },
    espaco: 6.5e9,
  },
  'win32-x64': {
    motor: { url: `${GH}ollama/ollama/releases/download/${V_OLLAMA}/ollama-windows-amd64.zip`, tam: 1808745969, sha: '200af8fb0c11526e1f35fff6302edd18908e571da77d30a228eeed49a73b0ec1' },
    uv: { url: `${GH}astral-sh/uv/releases/download/${V_UV}/uv-x86_64-pc-windows-msvc.zip`, tam: 15809813, sha: '4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f' },
    espaco: 11.5e9,
  },
};
const VOZ = [
  { nome: 'kokoro-v1.0.onnx', tam: 325532387, sha: '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5' },
  { nome: 'voices-v1.0.bin', tam: 28214398, sha: 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d' },
].map((a) => ({ ...a, url: `${GH}thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/${a.nome}` }));
const OUVIR = { nome: 'ggml-large-v3-turbo-q5_0.bin', tam: 574041195, sha: '394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2',
  url: 'https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-large-v3-turbo-q5_0.bin' };
const TAM_MODELO = 3.3e9, TAM_PYTHON = 120e6;
const S = SISTEMAS[`${process.platform}-${process.arch}`] || null;
const TOTAL = S ? S.motor.tam + S.uv.tam + TAM_PYTHON + VOZ[0].tam + VOZ[1].tam + OUVIR.tam + TAM_MODELO : 0;
const PARTES = [['motor', 'o motor'], ['python', 'os programas da voz'], ['voz', 'a voz'], ['ouvir', 'o ouvido'], ['modelo', 'o modelo de conversa']];

// ---------- onde fica e o que já tem ----------
export function pastaKit() {
  const p = process.env.CLAUDETE_KIT || lerConfig().kit;
  if (p) return p;
  const r = resolver();
  return r.workdir && r.pronta ? path.join(r.workdir, 'ferramentas-offline') : null;
}
const em = (...p) => path.join(pastaKit(), ...p);
const exe = (n) => (WIN ? n + '.exe' : n);
const achar = (dir, nome) => { // o programa pode vir dentro de uma subpasta do pacote
  if (!fs.existsSync(dir)) return null;
  for (const n of fs.readdirSync(dir, { withFileTypes: true })) {
    if (n.isFile() && n.name === nome) return path.join(dir, nome);
    if (n.isDirectory()) { const a = achar(path.join(dir, n.name), nome); if (a) return a; }
  }
  return null;
};
const PY = () => em('python', 'venv', ...(WIN ? ['Scripts', 'python.exe'] : ['bin', 'python']));
const VERSAO = { motor: V_OLLAMA, python: PACOTES.join(), voz: 'v1.0', ouvir: OUVIR.nome, modelo: MODELO };
const lerPronto = () => { try { return JSON.parse(fs.readFileSync(em('pronto.json'), 'utf8')); } catch { return {}; } };
const marcarPronto = (k) => fs.writeFileSync(em('pronto.json'), JSON.stringify({ ...lerPronto(), [k]: VERSAO[k] }, null, 2));
export function tem(parte) {
  if (!S || !pastaKit() || lerPronto()[parte] !== VERSAO[parte]) return false;
  if (parte === 'motor') return fs.existsSync(em('motor')) && !!achar(em('motor'), exe('ollama'));
  if (parte === 'python') return fs.existsSync(PY());
  if (parte === 'voz') return VOZ.every((a) => fs.existsSync(em('voz', a.nome)));
  if (parte === 'ouvir') return fs.existsSync(em('ouvir', OUVIR.nome));
  return fs.existsSync(em('modelos', 'manifests'));
}
export const cerebroPronto = () => tem('motor') && tem('modelo');
export const vozPronta = () => tem('python') && tem('voz');
export const ouvirPronto = () => tem('python') && tem('ouvir');
const completo = () => PARTES.every(([p]) => tem(p));

// ---------- ligar o que foi baixado ----------
const PORTA_OLLAMA = 11436, PORTA_VOZ = 4548;
const filhos = new Set();
function abrirFilho(prog, args, env) {
  const p = spawn(prog, args, { env: { ...process.env, ...env }, stdio: 'ignore', windowsHide: true });
  filhos.add(p); p.on('error', () => filhos.delete(p)); p.on('exit', () => filhos.delete(p));
  return p;
}
const desligarTudo = () => { for (const p of filhos) { try { encerrar(p); } catch {} } filhos.clear(); };
process.on('exit', desligarTudo);
const responde = async (url) => { try { return (await fetch(url, { signal: AbortSignal.timeout(900) })).ok; } catch { return false; } };
const ligando = {};
function ligar(nome, url, abrir, segundos) { // um de cada tipo por vez
  return (ligando[nome] ??= (async () => {
    if (await responde(url)) return url;
    const p = abrir();
    for (let i = 0; i < segundos * 3; i++) { await new Promise((r) => setTimeout(r, 333)); if (await responde(url)) return url; if (p.exitCode !== null) break; }
    throw new Error(`não consegui ligar ${nome}`);
  })().finally(() => { delete ligando[nome]; }));
}
export const ligarOllama = () => ligar('o motor offline', `http://127.0.0.1:${PORTA_OLLAMA}`, () => abrirFilho(achar(em('motor'), exe('ollama')), ['serve'],
  { OLLAMA_HOST: `127.0.0.1:${PORTA_OLLAMA}`, OLLAMA_MODELS: em('modelos') }), 30);
export const ligarVoz = () => ligar('a voz offline', `http://127.0.0.1:${PORTA_VOZ}`, () => abrirFilho(PY(), [path.join(APP, 'ferramentas', 'voz-offline.py'), pastaKit(), String(PORTA_VOZ)], { PYTHONUTF8: '1' }), 60);

// ---------- baixar ----------
let estado = null; // { fase, texto, feito, erro }
let ctl = null;
const espera = (ms) => new Promise((ok, nao) => { const t = setTimeout(ok, ms); ctl?.signal.addEventListener('abort', () => { clearTimeout(t); nao(new Error('pausado')); }, { once: true }); });
class Fixo extends Error {} // erro que não adianta tentar de novo
async function insistir(f) { // internet caiu: espera e continua, sem a pessoa fazer nada
  for (let n = 0; ; n++) {
    try { const r = await f(); estado.semNet = false; return r; }
    catch (e) {
      if (ctl.signal.aborted) throw new Error('pausado');
      if (e instanceof Fixo || ['ENOSPC', 'EACCES', 'EPERM', 'ENOENT', 'EIO', 'EROFS'].includes(e.code)) throw e;
      if (n >= 3 && !estado.semNet) console.log('[offline]', e.message);
      estado.semNet = /^resposta \d/.test(e.message) ? 'O site está com problema: tento de novo sozinho' : 'Sem internet: continuo quando ela voltar'; await espera(Math.min(30000, 2000 * 2 ** Math.min(n, 4)));
    }
  }
}
async function sha256(arq) { const h = crypto.createHash('sha256'); for await (const p of fs.createReadStream(arq)) h.update(p); return h.digest('hex'); }
async function baixar({ url, tam, sha }, destino, base) {
  if (fs.existsSync(destino) && fs.statSync(destino).size === tam) { estado.feito = base + tam; return; }
  const parte = destino + '.parte';
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  let tortos = 0;
  await insistir(async () => {
    let ja = fs.existsSync(parte) ? fs.statSync(parte).size : 0;
    if (ja > tam) { fs.rmSync(parte); ja = 0; }
    if (ja < tam) {
      const parado = new AbortController(); let relogio = setTimeout(() => parado.abort(), 30000); // 30 s sem chegar nada = tenta de novo
      try {
        const r = await fetch(url, { headers: ja ? { Range: `bytes=${ja}-` } : {}, signal: AbortSignal.any([ctl.signal, parado.signal]) });
        if (r.status === 404 || r.status === 410) throw new Fixo('um dos arquivos saiu do ar. Atualize a Claudete e tente de novo.');
        if (!r.ok) throw new Error('resposta ' + r.status);
        if (ja && r.status !== 206) ja = 0; // o site não sabe continuar: recomeça este arquivo
        const saida = await fs.promises.open(parte, ja ? 'a' : 'w');
        try { for await (const p of r.body) { clearTimeout(relogio); relogio = setTimeout(() => parado.abort(), 30000); await saida.write(p); ja += p.length; estado.feito = base + ja; estado.semNet = false; } }
        finally { await saida.close(); }
      } finally { clearTimeout(relogio); }
      if (ja < tam) throw new Error('veio incompleto');
    }
    if (await sha256(parte) !== sha) { fs.rmSync(parte); if (++tortos >= 2) throw new Fixo('um arquivo chegou com defeito duas vezes. Tente de novo mais tarde.'); throw new Error('arquivo com defeito'); }
    fs.renameSync(parte, destino);
  });
}
const rodar = (prog, args, env = {}) => new Promise((ok, nao) => {
  const p = spawn(prog, args, { env: { ...process.env, ...env }, windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] }); let err = '';
  filhos.add(p); const parar = () => encerrar(p); ctl.signal.addEventListener('abort', parar, { once: true });
  p.stderr.on('data', (d) => (err = (err + d).slice(-1500)));
  p.on('error', nao); p.on('close', (c) => { filhos.delete(p); ctl?.signal.removeEventListener('abort', parar); c ? nao(new Error(err.trim() || 'código ' + c)) : ok(); });
});
async function pacote(info, nome, pasta, base) { // baixa, abre numa pasta provisória e só então põe no lugar
  const arq = em('baixando', path.basename(info.url)), novo = em('baixando', nome);
  await baixar(info, arq, base);
  fs.rmSync(novo, { recursive: true, force: true }); fs.mkdirSync(novo, { recursive: true });
  estado.texto = 'Preparando…'; await rodar(TAR, ['-xf', arq, '-C', novo]);
  fs.rmSync(pasta, { recursive: true, force: true }); fs.mkdirSync(path.dirname(pasta), { recursive: true });
  for (let i = 0; ; i++) { // no Windows o antivírus pode segurar a pasta recém-aberta por alguns segundos
    try { fs.renameSync(novo, pasta); break; } catch (e) { if (i >= 20 || !['EPERM', 'EACCES', 'EBUSY'].includes(e.code)) throw e; await espera(500); }
  }
  fs.rmSync(arq, { force: true });
}
const FAZER = {
  motor: (base) => pacote(S.motor, 'motor', em('motor'), base),
  async python(base) {
    await pacote(S.uv, 'uv', em('python', 'uv'), base);
    const uv = achar(em('python', 'uv'), exe('uv')), venv = em('python', 'venv');
    const env = { UV_CACHE_DIR: em('baixando', 'cache'), UV_PYTHON_INSTALL_DIR: em('python', 'base'), UV_PYTHON_PREFERENCE: 'only-managed', UV_NO_CONFIG: '1', UV_LINK_MODE: 'copy', VIRTUAL_ENV: '', PYTHONPATH: '', PYTHONHOME: '' };
    let n = 0;
    await insistir(async () => {
      try {
        fs.rmSync(venv, { recursive: true, force: true });
        await rodar(uv, ['venv', '--python', '3.12', venv], env);
        await rodar(uv, ['pip', 'install', '--only-binary', ':all:', '--python', PY(), ...PACOTES], env);
      } catch (e) { if (++n >= 6) throw new Fixo('não consegui preparar os programas da voz: ' + e.message.slice(-300)); throw e; }
    });
    fs.rmSync(em('baixando', 'cache'), { recursive: true, force: true });
  },
  async voz(base) { for (const a of VOZ) { await baixar(a, em('voz', a.nome), base); base += a.tam; } },
  ouvir: (base) => baixar(OUVIR, em('ouvir', OUVIR.nome), base),
  async modelo(base) {
    let n = 0;
    await insistir(async () => {
      const u = await ligarOllama().catch((e) => { throw new Fixo(e.message); });
      const r = await fetch(u + '/api/pull', { method: 'POST', body: JSON.stringify({ model: MODELO }), signal: ctl.signal });
      const camadas = {}; let buf = '', fim = false; const dec = new TextDecoder();
      for await (const p of r.body) {
        buf += dec.decode(p, { stream: true });
        for (let i; (i = buf.indexOf('\n')) >= 0;) {
          const l = buf.slice(0, i); buf = buf.slice(i + 1); if (!l.trim()) continue;
          const o = JSON.parse(l);
          if (o.error) { if (/no space/i.test(o.error)) throw new Fixo('acabou o espaço no disco.'); if (/not exist|not found/i.test(o.error) && ++n >= 3) throw new Fixo('o modelo saiu do ar. Atualize a Claudete e tente de novo.'); throw new Error(o.error); }
          if (o.digest && o.completed) { camadas[o.digest] = o.completed; estado.semNet = false; estado.feito = base + Object.values(camadas).reduce((a, b) => a + b, 0); }
          if (o.status === 'success') fim = true;
        }
      }
      if (!fim) throw new Error('modelo incompleto');
    });
  },
};
const TAMS = { motor: () => S.motor.tam, python: () => S.uv.tam + TAM_PYTHON, voz: () => VOZ[0].tam + VOZ[1].tam, ouvir: () => OUVIR.tam, modelo: () => TAM_MODELO };
const falta = () => PARTES.filter(([p]) => !tem(p)).reduce((s, [p]) => s + TAMS[p](), 0);
function espacoLivre(p = pastaKit()) { // a pasta pode ainda não existir: mede o disco da mais próxima que existe
  if (!p) return null;
  while (!fs.existsSync(p) && path.dirname(p) !== p) p = path.dirname(p);
  try { const s = fs.statfsSync(p); return s.bavail * s.bsize; } catch { return null; }
}
const gb = (b) => (b / 1e9).toFixed(1).replace('.', ',') + ' GB';

// frase pronta se não couber; null se couber
export function faltaEspaco(pasta, parte = 1) {
  const livre = espacoLivre(pasta), precisa = (S?.espaco || 0) * parte;
  return livre !== null && livre < precisa ? `Falta espaço no disco: precisa de ${gb(precisa)} livres e só tem ${gb(livre)}.` : null;
}

export function comecar() {
  if (!S) return { ok: false, erro: 'as ferramentas offline ainda não existem para este tipo de computador' };
  if (!pastaKit()) return { ok: false, erro: 'escolha a pasta da Claudete primeiro' };
  if (ctl) return { ok: true };
  const semEspaco = faltaEspaco(pastaKit(), falta() / TOTAL);
  if (semEspaco) { estado = { erro: semEspaco }; gravarConfig({ querOffline: false }); return { ok: false, erro: semEspaco }; }
  gravarConfig({ querOffline: true });
  ctl = new AbortController(); estado = { fase: 'baixando', feito: 0, texto: 'Começando…' };
  (async () => {
    try {
      fs.mkdirSync(em('baixando'), { recursive: true });
      let base = 0;
      for (const [p, nome] of PARTES) {
        estado.texto = 'Baixando ' + nome;
        if (!tem(p)) { await FAZER[p](base); marcarPronto(p); }
        base += TAMS[p](); estado.feito = base;
      }
      fs.rmSync(em('baixando'), { recursive: true, force: true });
      gravarConfig({ querOffline: false }); estado = null;
    } catch (e) {
      if (e.message === 'pausado' || ctl.signal.aborted) estado = null;
      else { console.log('[offline]', e.message); estado = { erro: e.code === 'ENOSPC' ? 'Acabou o espaço no disco.' : e instanceof Fixo ? e.message[0].toUpperCase() + e.message.slice(1) : 'Não deu certo: ' + e.message.slice(0, 200) }; gravarConfig({ querOffline: false }); }
    } finally { ctl = null; }
  })();
  return { ok: true };
}
// tem (ou está baixando) as ferramentas? ao trocar de pasta, elas vão junto
export const querKit = () => !!pastaKit() && (!!ctl || !!lerConfig().querOffline || completo());
export function pausar() { gravarConfig({ querOffline: false }); ctl?.abort(); return { ok: true }; }
async function apagar() {
  pausar(); for (let i = 0; ctl && i < 50; i++) await new Promise((r) => setTimeout(r, 100));
  desligarTudo(); await new Promise((r) => setTimeout(r, 800)); // o Windows só solta os arquivos depois que os programas fecham
  // só o que a Claudete baixou, nunca a pasta inteira
  for (const n of ['pronto.json', 'baixando', 'motor', 'python', 'voz', 'ouvir', 'modelos']) fs.rmSync(em(n), { recursive: true, force: true, maxRetries: 5, retryDelay: 400 });
  try { fs.rmdirSync(pastaKit()); } catch {}
  estado = null; return { ok: true };
}
// fechou no meio do download? continua sozinho ao abrir
export const retomar = () => { if (lerConfig().querOffline && !completo()) comecar(); };

export function situacao(jaTem = false) {
  const aqui = pastaKit();
  return { suporta: !!S, pasta: aqui, pronto: !!aqui && completo(), jaTem, baixando: !!ctl, total: TOTAL, falta: aqui ? falta() : TOTAL, espaco: S?.espaco || 0, livre: espacoLivre(),
    parcial: !!aqui && fs.existsSync(aqui) && !completo(), feito: estado?.feito || 0, texto: estado?.semNet || estado?.texto || '', erro: estado?.erro || null };
}
// ---------- 🎤 ouvir: o ditado e os áudios anexados viram texto aqui mesmo, sem internet ----------
export async function ouvirAudio(dados, prazo = 60000) {
  const r = await fetch(await ligarVoz() + '/ouvir', { method: 'POST', body: dados, signal: AbortSignal.timeout(prazo) });
  if (!r.ok) throw new Error('não consegui entender este áudio');
  return (await r.json()).texto;
}
const AUDIOS = /(?:\/|\b[A-Za-z]:\\)[^\n"'`<>|]+?\.(?:wav|mp3|ogg|opus|oga|flac)\b/gi; // os que abrem sem precisar de outro programa
export const audiosDoTexto = (t = '') => [...new Set(String(t).match(AUDIOS) || [])].filter((c) => fs.existsSync(c)).slice(0, 4);
export async function rotaOuvir(req, res, p, json) {
  if (req.method !== 'POST') return json(res, 404, { erro: 'rota desconhecida' });
  if (!ouvirPronto()) return json(res, 503, { erro: 'as ferramentas sem internet não foram baixadas' });
  if (p === '/api/ouvir/preparar') { const r = await fetch(await ligarVoz() + '/preparar', { method: 'POST', signal: AbortSignal.timeout(120000) }); return json(res, r.ok ? 200 : 500, { ok: r.ok }); }
  const partes = []; let n = 0;
  for await (const d of req) { if ((n += d.length) > 5e6) return json(res, 413, { erro: 'áudio grande demais' }); partes.push(d); }
  return json(res, 200, { texto: await ouvirAudio(Buffer.concat(partes)) });
}

export async function rotaOffline(req, res, p, json, jaTem) {
  if (p === '/api/offline' && req.method === 'GET') return json(res, 200, situacao(await jaTem()));
  if (req.method !== 'POST') return json(res, 404, { erro: 'rota desconhecida' });
  if (p === '/api/offline/baixar') { const r = comecar(); return json(res, r.ok ? 200 : 400, r); }
  if (p === '/api/offline/pausar') return json(res, 200, pausar());
  if (p === '/api/offline/apagar') return json(res, 200, await apagar());
  return json(res, 404, { erro: 'rota desconhecida' });
}
