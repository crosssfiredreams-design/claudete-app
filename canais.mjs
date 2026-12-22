// 📦 Canais de atualização: o "📤 Enviar atualização" do Mac mestre monta e envia DUAS versões de uma vez.
//   • pessoal  → GitHub PRIVADO  (o app pessoal do dono: tudo, inclusive os trechos marcados como só do dono)
//   • publico  → GitHub PÚBLICO  (a versão de todo mundo: sem os trechos SO-PESSOAL e sem nada do dono)
// Cada canal tem uma cópia (git) em ~/Library/Application Support/Claudete/canais/<nome>, fora da pasta do app.
// O que vai: os arquivos do app que estão no histórico (git ls-files — já sem chaves, conversas, prints, dados do canal)
// menos a pasta testes/, mais as skills de meu-ambiente/skills (na pasta skills/ do pacote).
// Trechos entre linhas com "SO-PESSOAL-INICIO" e "SO-PESSOAL-FIM" saem da versão pública.
// Antes de enviar, cada canal passa por uma trava: chave/senha → não envia; no público, palavras pessoais
// (lista local em data/pessoal.json, que nunca sai deste Mac) → não envia.
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const APP = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(APP, '..');
const SKILLS = path.join(RAIZ, 'skills');
const BASE = path.join(os.homedir(), 'Library/Application Support/Claudete/canais');
const DONO = 'crosssfiredreams-design';

export const CANAIS = [
  { nome: 'pessoal', repo: `${DONO}/claudete`, publico: false },
  { nome: 'publico', repo: `${DONO}/claudete-app`, publico: true },
];

const FORA = [/^testes\//, /(^|\/)\.DS_Store$/, /(^|\/)__pycache__\//, /\.pyc$/];
const CHAVE = /sk-ant-(oat|api)\d\d-[\w-]{20,}|AIza[\w-]{30,}|\bsk-(proj-)?[A-Za-z0-9_-]{40,}|\bxi-[a-f0-9]{30,}|\bgh[opsu]_[A-Za-z0-9]{30,}/;
const TEXTO = /\.(m?js|json|md|txt|py|sh|command|html|css|ts|tsx|swift|ya?ml|bat|cmd|ps1)$|(^|\/)\.gitignore$/i;

// postBuffer: o padrão do Git é 1 MB; envio maior que isso (a abertura animada tem 13 MB) o GitHub derrubava no meio
const git = (dir, ...a) => execFileSync('git', ['-c', 'http.postBuffer=524288000', '-C', dir, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 300000 }).trim();

function listarSkills(dir = SKILLS, base = 'skills') {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const n of fs.readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, n.name), rel = `${base}/${n.name}`;
    if (n.name === 'node_modules' || n.name === '.git') continue;
    if (n.isDirectory()) out.push(...listarSkills(abs, rel));
    else if (n.isFile()) out.push({ rel, abs });
  }
  return out;
}

// arquivos que entram no pacote: [{ rel, abs }]
// skill com o arquivo ".so-pessoal" dentro = do negócio do dono: vai só no canal pessoal
const skillsPessoais = () => (fs.existsSync(SKILLS) ? fs.readdirSync(SKILLS) : []).filter((n) => fs.existsSync(path.join(SKILLS, n, '.so-pessoal')));
export function arquivosDoPacote({ publico = false } = {}) {
  const app = git(APP, 'ls-files').split('\n').filter(Boolean).map((rel) => ({ rel, abs: path.join(APP, rel) }));
  const fora = publico ? skillsPessoais().map((n) => `skills/${n}/`) : [];
  return [...app, ...listarSkills()].filter((f) => !FORA.some((r) => r.test(f.rel)) && !fora.some((p) => f.rel.startsWith(p)) && fs.existsSync(f.abs));
}

// o marcador só vale como COMENTÁRIO no começo da linha (<!-- … -->, // … ou # …)
const MARCA_INI = /^\s*(<!--|\/\/|#)\s*SO-PESSOAL-INICIO/, MARCA_FIM = /^\s*(<!--|\/\/|#)\s*SO-PESSOAL-FIM/;
export function tirarPessoal(texto) {
  const linhas = texto.split('\n'), out = [];
  let dentro = false;
  for (const l of linhas) {
    if (MARCA_INI.test(l)) { dentro = true; continue; }
    if (MARCA_FIM.test(l)) { dentro = false; continue; }
    if (!dentro) out.push(l);
  }
  if (dentro) throw new Error('tem um SO-PESSOAL-INICIO sem o FIM (o resto do arquivo sumiria)');
  return out.join('\n');
}

function palavrasPessoais() {
  try { return (JSON.parse(fs.readFileSync(path.join(APP, 'data', 'pessoal.json'), 'utf8')).palavras || []).filter(Boolean); }
  catch { return []; }
}

const LEIA_ME = `# Claudete

App de conversa e voz que usa o **Claude Code** no seu próprio computador (Mac ou Windows).

- Você usa o **seu** login do Claude e as **suas** chaves (ElevenLabs, Magnific, Gemini…) — nada vem preenchido.
- As atualizações chegam sozinhas: botão **🔄 Atualizar** dentro do app. Se uma versão nova não ligar, ela volta sozinha para a anterior.
- Suas conversas, chaves e arquivos ficam só no seu computador; a atualização troca apenas o programa.
`;

// prepara a cópia do canal: clona (1ª vez) e alinha com o GitHub
function prepararCopia(c) {
  const dir = path.join(BASE, c.nome);
  if (!fs.existsSync(path.join(dir, '.git'))) {
    fs.mkdirSync(BASE, { recursive: true });
    fs.rmSync(dir, { recursive: true, force: true });
    execFileSync('git', ['clone', '-q', `https://github.com/${c.repo}.git`, dir], { stdio: 'pipe', timeout: 180000 });
    git(dir, 'config', 'user.name', 'Claudete');
    git(dir, 'config', 'user.email', 'atualizacao@claudete.local'); // e-mail falso de propósito: nada pessoal no histórico
  }
  try { git(dir, 'fetch', '-q', 'origin'); git(dir, 'reset', '-q', '--hard', 'origin/main'); } catch { /* repositório vazio (1º envio) */ }
  try { git(dir, 'checkout', '-q', '-B', 'main'); } catch {}
  return dir;
}

// monta o canal na cópia dele e devolve { dir, arquivos } — NÃO envia
export function montarCanal(c) {
  const dir = prepararCopia(c);
  for (const n of fs.readdirSync(dir)) if (n !== '.git') fs.rmSync(path.join(dir, n), { recursive: true, force: true });
  const proibidas = c.publico ? palavrasPessoais() : [];
  const problemas = [];
  const arquivos = arquivosDoPacote({ publico: c.publico });
  for (const f of arquivos) {
    const destino = path.join(dir, f.rel);
    fs.mkdirSync(path.dirname(destino), { recursive: true });
    if (TEXTO.test(f.rel) && fs.statSync(f.abs).size < 5e6) {
      let t = fs.readFileSync(f.abs, 'utf8');
      if (c.publico) t = tirarPessoal(t);
      if (CHAVE.test(t)) problemas.push(`${f.rel}: parece ter chave/senha`);
      const achou = proibidas.find((p) => t.toLowerCase().includes(p.toLowerCase()));
      if (achou) problemas.push(`${f.rel}: tem algo pessoal ("${achou.slice(0, 3)}…")`);
      fs.writeFileSync(destino, t, { mode: fs.statSync(f.abs).mode }); // sem isto o Mac não abre o .command
    } else fs.copyFileSync(f.abs, destino);
  }
  if (c.publico) fs.writeFileSync(path.join(dir, 'LEIA-ME.md'), LEIA_ME);
  return { dir, arquivos: arquivos.length, problemas };
}

// monta e envia um canal com a versão `versao` (tag vX.Y.Z)
export function enviarCanal(c, versao, mensagem) {
  const { dir, arquivos, problemas } = montarCanal(c);
  if (problemas.length) return { canal: c.nome, ok: false, erro: 'NÃO enviei: ' + problemas.slice(0, 5).join(' · ') };
  git(dir, 'add', '-A');
  const mudou = git(dir, 'status', '--porcelain');
  if (mudou) git(dir, 'commit', '-q', '-m', mensagem);
  git(dir, 'tag', '-f', `v${versao}`);
  git(dir, 'push', '-q', '-u', 'origin', 'main');
  git(dir, 'push', '-q', '-f', 'origin', `v${versao}`);
  return { canal: c.nome, ok: true, arquivos };
}

// uso na mão: node canais.mjs conferir  → monta os dois canais sem enviar e mostra os problemas
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  for (const c of CANAIS) {
    const r = montarCanal(c);
    console.log(`${c.nome}: ${r.arquivos} arquivos em ${r.dir}`, r.problemas.length ? r.problemas : '✅ sem problemas');
  }
}
