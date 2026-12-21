// 📁 "Pasta da Claudete": onde ficam as conversas, as skills, os anexos e tudo o que o Claude cria.
// Cada pessoa escolhe na primeira vez que abre o app (tela de boas-vindas) e pode trocar depois.
// Só o "endereço" da pasta fica guardado na pasta de configuração do sistema (config.json):
//   Mac: ~/Library/Application Support/Claudete · Windows: %APPDATA%\Claudete · Linux: ~/.config/claudete
// Dentro da pasta escolhida:  conversas/ (as conversas) · .claude/skills/ (as skills) · entrada/ (anexos) · o resto é do Claude.
// Se a pasta estiver num disco que não está ligado, a Claudete AVISA e espera — nunca cria uma pasta vazia no lugar.
// Sem pasta escolhida: no Mac mestre continua como sempre foi (pasta acima do app + data/conversas);
// no app instalado (cliente) aparece a tela de boas-vindas.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFile } from 'node:child_process';

const APP = path.dirname(new URL(import.meta.url).pathname);
const CONFIG_DIR = process.platform === 'darwin' ? path.join(os.homedir(), 'Library/Application Support/Claudete')
  : process.platform === 'win32' ? path.join(process.env.APPDATA || path.join(os.homedir(), 'AppData/Roaming'), 'Claudete')
  : path.join(os.homedir(), '.config/claudete');
const CONFIG = path.join(CONFIG_DIR, 'config.json');

const lerConfig = () => { try { return JSON.parse(fs.readFileSync(CONFIG, 'utf8')); } catch { return {}; } };
function gravarConfig(mudar) {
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

// confere se dá pra usar a pasta (existe ou dá pra criar, dá pra escrever, não é dentro do programa)
export function validar(caminho) {
  let p = String(caminho || '').trim().replace(/^["']|["']$/g, '');
  if (!p) return { ok: false, erro: 'escolha ou cole o caminho de uma pasta' };
  if (p.startsWith('~')) p = path.join(os.homedir(), p.slice(1));
  if (!path.isAbsolute(p)) return { ok: false, erro: 'o caminho tem que ser completo (ex.: /Users/voce/Documents/Claudete ou C:\\Claudete)' };
  p = path.resolve(p);
  const dentro = (a, b) => a === b || a.startsWith(b + path.sep);
  // compara pelo caminho REAL (no Mac /tmp é atalho de /private/tmp; atalhos não podem enganar a trava)
  const real = (x) => { let atual = x; const resto = []; while (!fs.existsSync(atual) && path.dirname(atual) !== atual) { resto.unshift(path.basename(atual)); atual = path.dirname(atual); }
    try { return path.join(fs.realpathSync(atual), ...resto); } catch { return x; } };
  const appReal = (() => { try { return fs.realpathSync(APP); } catch { return APP; } })();
  if (dentro(p, APP) || dentro(real(p), appReal)) return { ok: false, erro: 'essa pasta é dentro do próprio programa — escolha outra (a atualização apagaria tudo)' };
  if (p === path.parse(p).root || p === os.homedir()) return { ok: false, erro: 'escolha (ou crie) uma pasta só da Claudete, não o disco ou a pasta do usuário inteira' };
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
export function usar(caminho) {
  const v = validar(caminho);
  if (!v.ok) return v;
  for (const d of ['conversas', 'entrada', path.join('.claude', 'skills')]) fs.mkdirSync(path.join(v.caminho, d), { recursive: true });
  const leia = path.join(v.caminho, 'LEIA-ME (Claudete).txt');
  if (!fs.existsSync(leia)) fs.writeFileSync(leia, `Esta é a pasta da Claudete.\n\nconversas/ ......... suas conversas\n.claude/skills/ .... as skills (pasta escondida)\nentrada/ ........... arquivos que você anexa no chat\no resto ............ o que o Claude cria para você\n\nPara trocar de lugar, use o botão 📁 Pasta dentro da Claudete (ela copia tudo e confere).\nNão apague esta pasta sem antes copiar o que quer guardar.\n`);
  gravarConfig({ pasta: v.caminho, escolhidaEm: new Date().toISOString() });
  return { ok: true, caminho: v.caminho, externo: v.externo };
}

// janela do sistema para escolher a pasta (Mac: Finder · Windows: janela de pastas)
export function janelaEscolher() {
  return new Promise((ok) => {
    const fim = (e, out) => ok(e ? { ok: false, cancelou: /-128|cancel/i.test(String(e.message) + out), erro: 'a janela de escolher pasta não abriu' } : (String(out).trim() ? { ok: true, caminho: String(out).trim() } : { ok: false, cancelou: true }));
    if (process.platform === 'darwin') {
      execFile('osascript', ['-e', 'POSIX path of (choose folder with prompt "Escolha a pasta da Claudete (conversas, skills e arquivos)")'], { timeout: 300000 }, (e, out) => fim(e, out));
    } else if (process.platform === 'win32') {
      const ps = "Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.FolderBrowserDialog; $f.Description='Escolha a pasta da Claudete'; $f.ShowNewFolderButton=$true; if($f.ShowDialog() -eq 'OK'){ $f.SelectedPath }";
      execFile('powershell', ['-NoProfile', '-STA', '-Command', ps], { timeout: 300000 }, (e, out) => fim(e, out));
    } else ok({ ok: false, erro: 'cole o caminho da pasta no campo' });
  });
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
  const pular = (p, nome) => p === APP || nome === 'node_modules' || nome === '.DS_Store' || nome === '.Trash';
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

export async function trocar(destino) {
  if (trocando && !trocando.fim) return { ok: false, erro: 'já estou copiando — espere terminar' };
  const v = validar(destino);
  if (!v.ok) return v;
  const o = oQueCopiar();
  if (o.erro) return { ok: false, erro: o.erro };
  if (v.caminho === o.de || v.caminho.startsWith(o.de + path.sep)) return { ok: false, erro: 'a pasta nova não pode ser a mesma (nem ficar dentro da atual)' };
  trocando = { de: o.de, para: v.caminho, total: o.fontes.length, copiados: 0, bytes: o.bytes, fase: 'copiando' };
  (async () => {
    try {
      for (const f of o.fontes) {
        const alvo = path.join(v.caminho, f.rel);
        await fs.promises.mkdir(path.dirname(alvo), { recursive: true });
        await fs.promises.copyFile(f.p, alvo);
        trocando.copiados++;
      }
      trocando.fase = 'conferindo';
      const faltando = o.fontes.filter((f) => { try { return fs.statSync(path.join(v.caminho, f.rel)).size !== f.tam; } catch { return true; } });
      if (faltando.length) throw new Error(`${faltando.length} arquivo(s) não copiaram direito — NÃO troquei de pasta, a antiga continua valendo`);
      usar(v.caminho);
      trocando.fase = 'pronto'; trocando.fim = true;
    } catch (e) { trocando.fase = 'erro'; trocando.erro = e.message; trocando.fim = true; }
  })();
  return { ok: true, iniciado: true, arquivos: o.fontes.length, bytes: o.bytes };
}

// ---------- rotas /api/pasta ----------
export async function rotaPasta(req, res, url, json, corpo, { ocupado, reiniciar }) {
  const p = url.pathname;
  if (p === '/api/pasta' && req.method === 'GET') return json(res, 200, { ...resolver(), configurada: lerConfig().pasta || null, troca: trocando, sistema: process.platform, sugestao: path.join(os.homedir(), 'Documents', 'Claudete') });
  if (p === '/api/pasta/janela' && req.method === 'POST') return json(res, 200, await janelaEscolher());
  if (p === '/api/pasta/validar' && req.method === 'POST') { const b = await corpo(req); return json(res, 200, validar(b.caminho)); }
  if (p === '/api/pasta/usar' && req.method === 'POST') { // 1ª vez (ou disco desligado → escolher outra)
    const b = await corpo(req);
    const r = usar(b.caminho); json(res, r.ok ? 200 : 400, r);
    if (r.ok) reiniciar();
    return;
  }
  if (p === '/api/pasta/previa' && req.method === 'GET') return json(res, 200, previaTroca());
  if (p === '/api/pasta/trocar' && req.method === 'POST') {
    if (ocupado()) return json(res, 409, { erro: 'tem conversa rodando — espere ela terminar' });
    const b = await corpo(req);
    const r = await trocar(b.caminho); return json(res, r.ok ? 200 : 400, r);
  }
  if (p === '/api/pasta/religar' && req.method === 'POST') { json(res, 200, { ok: true }); reiniciar(); return; }
  return json(res, 404, { erro: 'rota de pasta desconhecida' });
}
