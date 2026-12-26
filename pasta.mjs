// 📁 "Pasta da Claudete": onde ficam as conversas, as skills, os anexos e tudo o que o Claude cria.
// Cada pessoa escolhe na primeira vez que abre o app (tela de boas-vindas) e pode trocar depois.
// Só o "endereço" da pasta fica guardado na pasta de configuração do sistema (config.json):
//   Mac: ~/Library/Application Support/Claudete · Windows: %APPDATA%\Claudete · Linux: ~/.config/claudete
// Dentro da pasta escolhida:  conversas/ (as conversas) · .claude/skills/ (as skills) · entrada/ (anexos) · o resto é do Claude.
// Se a pasta estiver num disco que não está ligado, a Claudete AVISA e espera — nunca cria uma pasta vazia no lugar.
// Sem pasta escolhida: no Mac mestre continua como sempre foi (pasta acima do app + data/conversas);
// no app instalado (cliente) aparece a tela de boas-vindas.
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFile } from 'node:child_process';
import { CONFIG_DIR, powershell, abrirPasta } from './sistema.mjs';

const APP = path.dirname(fileURLToPath(import.meta.url));
const CONFIG = path.join(CONFIG_DIR, 'config.json');

export const lerConfig = () => { try { return JSON.parse(fs.readFileSync(CONFIG, 'utf8')); } catch { return {}; } };
export function gravarConfig(mudar) {
  fs.mkdirSync(CONFIG_DIR, { recursive: true });
  fs.writeFileSync(CONFIG, JSON.stringify({ ...lerConfig(), ...mudar }, null, 2));
}
function souMestre() {
  if (process.env.CLAUDETE_PAPEL) return process.env.CLAUDETE_PAPEL === 'mestre';
  try { return JSON.parse(fs.readFileSync(path.join(APP, 'data', 'papel.json'), 'utf8')).papel === 'mestre'; } catch { return false; }
}
const externo = (p) => (process.platform === 'win32' ? !/^c:/i.test(p) : /^\/Volumes\//.test(p));

// onde a Claudete deve trabalhar agora. { workdir, conversas, escolhida, pronta, motivo }
export function resolver() {
  if (process.env.WORKDIR) return { workdir: process.env.WORKDIR, conversas: path.join(APP, 'data', 'conversas'), escolhida: false, pronta: true, modo: 'variavel' };
  const { pasta } = lerConfig();
  if (pasta) {
    const ligada = fs.existsSync(pasta);
    return {
      workdir: pasta, conversas: path.join(pasta, 'conversas'), escolhida: true, externo: externo(pasta),
      pronta: ligada,
      motivo: ligada ? null : externo(pasta) ? 'disco desligado' : 'pasta não encontrada',
    };
  }
  if (souMestre()) return { workdir: path.resolve(APP, '..'), conversas: path.join(APP, 'data', 'conversas'), escolhida: false, pronta: true, modo: 'como-sempre' };
  return { workdir: null, conversas: null, escolhida: false, pronta: false, motivo: 'primeira vez' };
}

// a pessoa pode escolher um disco inteiro (D:\\) ou uma pasta que já tem outras coisas: aí a Claudete fica numa pasta "Claudete" lá dentro
export function pastaCerta(p) {
  if (p === path.parse(p).root || p === os.homedir()) return path.join(p, 'Claudete');
  let itens; try { itens = fs.readdirSync(p).filter((n) => !/^(\.|desktop\.ini$|thumbs\.db$|\$recycle|system volume)/i.test(n)); } catch { return p; } // ainda não existe
  const nossa = /^claudete/i.test(path.basename(p)) || fs.existsSync(path.join(p, 'LEIA-ME (Claudete).txt')) || (fs.existsSync(path.join(p, 'conversas')) && fs.existsSync(path.join(p, '.claude')));
  return !itens.length || nossa ? p : path.join(p, 'Claudete');
}

// confere se dá pra usar a pasta (existe ou dá pra criar, dá pra escrever, não é dentro do programa)
export function validar(caminho, { exato = false } = {}) {
  let p = String(caminho || '').trim().replace(/^["']|["']$/g, '');
  if (!p) return { ok: false, erro: 'escolha ou cole o caminho de uma pasta' };
  if (p.startsWith('~')) p = path.join(os.homedir(), p.slice(1));
  if (!path.isAbsolute(p)) return { ok: false, erro: 'o caminho tem que ser completo (ex.: /Users/voce/Documents/Claudete ou C:\\Claudete)' };
  p = path.resolve(p); if (!exato) p = pastaCerta(p);
  const dentro = (a, b) => a === b || a.startsWith(b + path.sep);
  // compara pelo caminho REAL (no Mac /tmp é atalho de /private/tmp; atalhos não podem enganar a trava)
  const real = (x) => { let atual = x; const resto = []; while (!fs.existsSync(atual) && path.dirname(atual) !== atual) { resto.unshift(path.basename(atual)); atual = path.dirname(atual); }
    try { return path.join(fs.realpathSync(atual), ...resto); } catch { return x; } };
  const appReal = (() => { try { return fs.realpathSync(APP); } catch { return APP; } })();
  if (dentro(p, APP) || dentro(real(p), appReal)) return { ok: false, erro: 'essa pasta é dentro do próprio programa — escolha outra (a atualização apagaria tudo)' };
  if (!fs.existsSync(p)) {
    const pai = path.dirname(p);
    if (!fs.existsSync(pai)) return { ok: false, erro: externo(p) ? 'esse disco não está ligado (ou o caminho está errado)' : 'esse caminho não existe' };
  }
  // confere se dá pra gravar SEM criar nada (só conferir não pode deixar pasta pra trás)
  try {
    if (fs.existsSync(p)) { const t = path.join(p, `.claudete-teste-${Date.now()}`); fs.writeFileSync(t, 'ok'); fs.unlinkSync(t); }
    else fs.accessSync(path.dirname(p), fs.constants.W_OK);
  } catch { return { ok: false, erro: 'não tenho permissão para gravar nessa pasta' }; }
  return { ok: true, caminho: p, externo: externo(p), nova: !fs.existsSync(p) };
}

// prepara a pasta escolhida (subpastas) e grava o endereço
export function usar(caminho, opcoes) {
  const v = validar(caminho, opcoes);
  if (!v.ok) return v;
  for (const d of ['conversas', 'entrada', path.join('.claude', 'skills')]) fs.mkdirSync(path.join(v.caminho, d), { recursive: true });
  const leia = path.join(v.caminho, 'LEIA-ME (Claudete).txt');
  if (!fs.existsSync(leia)) fs.writeFileSync(leia, `Esta é a pasta da Claudete.\n\nconversas/ ......... suas conversas\n.claude/skills/ .... as skills (pasta escondida)\nentrada/ ........... arquivos que você anexa no chat\no resto ............ o que o Claude cria para você\n\nPara trocar de lugar, use o botão 📁 Pasta dentro da Claudete (ela copia tudo e confere).\nNão apague esta pasta sem antes copiar o que quer guardar.\n`);
  gravarConfig({ pasta: v.caminho, escolhidaEm: new Date().toISOString() });
  return { ok: true, caminho: v.caminho, externo: v.externo };
}

// janela do sistema para escolher (ou criar) uma pasta (Mac: Finder · Windows: janela de pastas)
// comeco = pasta em que a janela já abre. O texto e o caminho vão como dados, nunca dentro do comando.
let janelaAberta = false;
const JANELA_MAC = ['on run argv', 'tell me to activate', 'if (item 2 of argv) is "" then', 'return POSIX path of (choose folder with prompt (item 1 of argv))', 'else', 'return POSIX path of (choose folder with prompt (item 1 of argv) default location (POSIX file (item 2 of argv)))', 'end if', 'end run'];
export function janelaEscolher(titulo = 'Escolha a pasta da Claudete (conversas, skills e arquivos)', comeco = '') {
  if (janelaAberta) return Promise.resolve({ ok: false, erro: 'A janela de escolher pasta já está aberta. Procure por ela atrás das outras janelas.' });
  janelaAberta = true;
  while (comeco && !fs.existsSync(comeco)) { const pai = path.dirname(comeco); comeco = pai === comeco ? '' : pai; } // a pasta sumiu: abre na de cima
  return new Promise((ok) => {
    const fim = (e, out) => ok(e ? { ok: false, cancelou: /-128|cancel/i.test(String(e.message) + out), erro: 'a janela de escolher pasta não abriu' } : (String(out).trim() ? { ok: true, caminho: String(out).trim() } : { ok: false, cancelou: true }));
    if (process.platform === 'darwin') {
      execFile('osascript', [...JANELA_MAC.flatMap((l) => ['-e', l]), titulo, comeco], { timeout: 300000 }, (e, out) => fim(e, out));
    } else if (process.platform === 'win32') {
      const txt = (s) => "'" + String(s).replace(/['‘’‚‛]/g, '$&$&') + "'"; // o PowerShell também fecha o texto com aspas curvas
      const ps = `Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.FolderBrowserDialog; $f.Description=${txt(titulo)}; $f.SelectedPath=${txt(comeco)}; $f.ShowNewFolderButton=$true; $dono=New-Object System.Windows.Forms.Form; $dono.TopMost=$true; if($f.ShowDialog($dono) -eq 'OK'){ [Console]::Write($f.SelectedPath) }`;
      powershell(ps, { timeout: 300000 }).then((out) => fim(null, out), (e) => fim(e, '')); // na frente do navegador e com os acentos certos
    } else ok({ ok: false, erro: 'cole o caminho da pasta no campo' });
  }).finally(() => { janelaAberta = false; });
}
// o mesmo, para escolher um VÍDEO
const ARQUIVO_MAC = ['on run argv', 'tell me to activate', 'return POSIX path of (choose file with prompt (item 1 of argv) of type {"public.movie"})', 'end run'];
export function janelaArquivo(titulo) {
  if (janelaAberta) return Promise.resolve({ ok: false, erro: 'Já tem uma janela de escolher aberta. Procure por ela atrás das outras janelas.' });
  janelaAberta = true;
  return new Promise((ok) => {
    const fim = (e, out) => ok(e ? { ok: false, cancelou: /-128|cancel/i.test(String(e.message)), erro: 'a janela de escolher vídeo não abriu' } : (String(out).trim() ? { ok: true, caminho: String(out).trim() } : { ok: false, cancelou: true }));
    if (process.platform === 'darwin') execFile('osascript', [...ARQUIVO_MAC.flatMap((l) => ['-e', l]), titulo], { timeout: 300000 }, fim);
    else if (process.platform === 'win32') powershell("Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.OpenFileDialog; $f.Title=$env:CLAUDETE_TITULO; $f.Filter='Videos|*.mp4;*.mov;*.mkv;*.webm;*.m4v;*.avi'; $dono=New-Object System.Windows.Forms.Form; $dono.TopMost=$true; if($f.ShowDialog($dono) -eq 'OK'){ [Console]::Write($f.FileName) }", { env: { CLAUDETE_TITULO: titulo }, timeout: 300000 }).then((out) => fim(null, out), (e) => fim(e, ''));
    else ok({ ok: false, erro: 'este sistema não tem janela de escolher' });
  }).finally(() => { janelaAberta = false; });
}
// o Safari derruba pedido parado por ~60 s: enquanto a pessoa escolhe com calma, vai mandando espaços (não atrapalham o JSON)
export async function responderJanela(res, janela) {
  res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.write(' ');
  const pulso = setInterval(() => res.write(' '), 15000);
  let r; try { r = await janela; } catch (e) { r = { ok: false, erro: e.message }; } finally { clearInterval(pulso); }
  res.end(JSON.stringify(r));
}

// ---------- trocar de pasta: copia tudo, confere e só então troca ----------
let trocando = null; // { de, para, total, copiados, bytes, fase, erro }
function listarArquivos(raiz, pular) {
  const out = [];
  (function andar(d) {
    let itens; try { itens = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const n of itens) {
      const p = path.join(d, n.name);
      if (pular(p, n.name)) continue;
      if (n.isDirectory()) andar(p);
      else if (n.isFile()) { try { out.push({ p, tam: fs.statSync(p).size }); } catch {} }
    }
  })(raiz);
  return out;
}
function oQueCopiar() {
  const r = resolver();
  if (!r.workdir) return { erro: 'ainda não há pasta para trocar' };
  const fontes = [];
  // a pasta de trabalho (sem o programa e sem node_modules) → raiz da nova
  // ferramentas offline: leva só os arquivos grandes (modelo, voz e ouvido); os programas são refeitos na pasta nova
  const kit = path.join(r.workdir, 'ferramentas-offline'), leva = ['modelos', 'voz', 'ouvir'].map((n) => path.join(kit, n));
  const pular = (p, nome) => (path.dirname(p) === kit && !leva.includes(p)) || p === APP || nome === 'node_modules' || nome === '.DS_Store' || nome === '.Trash';
  for (const f of listarArquivos(r.workdir, pular)) fontes.push({ ...f, rel: path.relative(r.workdir, f.p) });
  // conversas que ficavam dentro do programa (Mac mestre, modo "como sempre") → conversas/
  if (!r.conversas.startsWith(r.workdir + path.sep) || r.conversas.startsWith(APP + path.sep)) {
    for (const f of listarArquivos(r.conversas, () => false)) fontes.push({ ...f, rel: path.join('conversas', path.relative(r.conversas, f.p)) });
  }
  return { de: r.workdir, fontes, bytes: fontes.reduce((s, f) => s + f.tam, 0) };
}
export function previaTroca() {
  const o = oQueCopiar();
  if (o.erro) return { ok: false, erro: o.erro };
  return { ok: true, de: o.de, arquivos: o.fontes.length, bytes: o.bytes };
}
export function situacaoTroca() { return trocando; }

export async function trocar(destino, querOffline = false) {
  if (trocando && !trocando.fim) return { ok: false, erro: 'já estou copiando — espere terminar' };
  const v = validar(destino);
  if (!v.ok) return v;
  const o = oQueCopiar();
  if (o.erro) return { ok: false, erro: o.erro };
  if (v.caminho === o.de || v.caminho.startsWith(o.de + path.sep)) return { ok: false, erro: 'a Claudete já está nessa pasta (ou ela fica dentro da atual). Escolha outro lugar' };
  try { // espaço no disco novo
    let d = v.caminho; while (!fs.existsSync(d)) d = path.dirname(d);
    const s = fs.statfsSync(d), livre = s.bavail * s.bsize;
    if (livre < o.bytes * 1.02 + 50e6) return { ok: false, erro: `não cabe: precisa de ${(o.bytes / 1e9).toFixed(1)} GB e o disco tem ${(livre / 1e9).toFixed(1)} GB livres` };
  } catch {}
  trocando = { de: o.de, para: v.caminho, total: o.fontes.length, copiados: 0, bytes: o.bytes, fase: 'copiando' };
  (async () => {
    try {
      for (const f of o.fontes) {
        const alvo = path.join(v.caminho, f.rel);
        await fs.promises.mkdir(path.dirname(alvo), { recursive: true });
        try { await fs.promises.copyFile(f.p, alvo); }
        catch (e) { if (e.code === 'ENOENT' && !fs.existsSync(f.p)) f.sumiu = true; else throw new Error(`não consegui copiar "${f.rel}" (${e.code || e.message}). NÃO troquei de pasta, a antiga continua valendo`); }
        trocando.copiados++;
      }
      trocando.fase = 'conferindo';
      const errado = (f) => { try { return fs.statSync(path.join(v.caminho, f.rel)).size !== fs.statSync(f.p).size; } catch { return !f.sumiu && fs.existsSync(f.p); } };
      for (const f of o.fontes.filter(errado)) await fs.promises.copyFile(f.p, path.join(v.caminho, f.rel)).catch(() => {}); // mudou durante a cópia: copia de novo
      const faltando = o.fontes.filter(errado);
      if (faltando.length) throw new Error(`${faltando.length} arquivo(s) não copiaram direito — NÃO troquei de pasta, a antiga continua valendo`);
      const u = usar(v.caminho, { exato: true }); if (!u.ok) throw new Error(u.erro);
      try { // o modelo e a voz já foram conferidos: não baixa de novo
        const { modelo, voz, ouvir } = JSON.parse(fs.readFileSync(path.join(o.de, 'ferramentas-offline', 'pronto.json'), 'utf8'));
        fs.writeFileSync(path.join(v.caminho, 'ferramentas-offline', 'pronto.json'), JSON.stringify({ modelo, voz, ouvir }, null, 2));
      } catch {}
      gravarConfig({ querOffline, ultimaTroca: { de: o.de, para: v.caminho, arquivos: o.fontes.length, bytes: o.bytes, quando: new Date().toISOString() } });
      trocando.fase = 'pronto'; trocando.fim = true;
    } catch (e) { gravarConfig({ querOffline }); trocando.fase = 'erro'; trocando.erro = e.message; trocando.fim = true; }
  })();
  return { ok: true, iniciado: true, arquivos: o.fontes.length, bytes: o.bytes };
}

// ---------- rotas /api/pasta ----------
export async function rotaPasta(req, res, url, json, corpo, { ocupado, reiniciar }) {
  const p = url.pathname;
  if (p === '/api/pasta' && req.method === 'GET') return json(res, 200, { ...resolver(), trancadas: fs.existsSync(path.join(CONFIG_DIR, 'chaves-trancadas.json')), configurada: lerConfig().pasta || null, troca: trocando, ultimaTroca: lerConfig().ultimaTroca || null, sistema: process.platform, sugestao: path.join(os.homedir(), 'Documents', 'Claudete') });
  if (p === '/api/pasta/janela' && req.method === 'POST') return responderJanela(res, janelaEscolher().then((r) => (r.ok ? { ...r, caminho: pastaCerta(path.resolve(r.caminho)) } : r)));
  if (p === '/api/pasta/abrir' && req.method === 'POST') { const r = resolver(); if (!r.pronta) return json(res, 400, { erro: 'a pasta não está disponível' }); abrirPasta(r.workdir); return json(res, 200, { ok: true }); }
  if (p === '/api/pasta/validar' && req.method === 'POST') { const b = await corpo(req); return json(res, 200, validar(b.caminho)); }
  if (p === '/api/pasta/usar' && req.method === 'POST') { // 1ª vez (ou disco desligado → escolher outra)
    const b = await corpo(req);
    if (b.offline) { // a pessoa marcou "baixar as ferramentas": confere o espaço antes; o download começa quando a Claudete religar
      const v = validar(b.caminho), semEspaco = v.ok && (await import('./offline.mjs')).faltaEspaco(v.caminho);
      if (semEspaco) return json(res, 400, { ok: false, erro: semEspaco + ' Escolha outro disco ou desmarque as ferramentas.' });
    }
    const r = usar(b.caminho); if (r.ok) gravarConfig({ querOffline: !!b.offline }); json(res, r.ok ? 200 : 400, r);
    if (r.ok) reiniciar();
    return;
  }
  if (p === '/api/pasta/previa' && req.method === 'GET') return json(res, 200, previaTroca());
  if (p === '/api/pasta/trocar' && req.method === 'POST') {
    if (ocupado()) return json(res, 409, { erro: 'tem conversa rodando — espere ela terminar' });
    const b = await corpo(req);
    const off = await import('./offline.mjs'), quer = off.querKit(); off.pausar();
    const r = await trocar(b.caminho, quer); if (!r.ok) gravarConfig({ querOffline: quer }); return json(res, r.ok ? 200 : 400, r);
  }
  if (p === '/api/pasta/religar' && req.method === 'POST') { json(res, 200, { ok: true }); reiniciar(); return; }
  return json(res, 404, { erro: 'rota de pasta desconhecida' });
}
