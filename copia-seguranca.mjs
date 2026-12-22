// 💾 Cópia de segurança da Claudete — roda sozinha pelo servidor (a cada 3 h) ou na mão: node copia-seguranca.mjs
//  1) HISTÓRICO (git, só neste Mac, sem internet): cada mudança nos arquivos vira um "ponto de volta".
//  2) SSD: cópia do dia em "SSD 2T/Claudete/6 - Backup do app Claudete/cópias diárias/AAAA-MM-DD"
//     (app + skills + memória + scripts locais). Guarda os últimos 30 dias. SSD desligado = pula e tenta depois.
// Senhas/chaves NUNCA entram: as chaves ficam em ~/Library/Application Support/Claudete e o token no Keychain;
// e antes de salvar o histórico, ele procura chaves nos arquivos — se achar, NÃO salva e avisa.
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const APP = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(APP, '..');
const MEMORIA = path.join(os.homedir(), '.claude/projects/-Users-apple-Documents-meu-ambiente/memory');
const SSD = '/Volumes/SSD 2T/Claudete/6 - Backup do app Claudete';
const DIARIAS = path.join(SSD, 'cópias diárias');
const GUARDAR_DIAS = 30;
const LOG = path.join(APP, 'data', 'copia-seguranca.log');

const IGNORAR = `# o que NÃO entra no histórico (pesado, muda toda hora, ou é particular)
node_modules/
data/navegador-pesquisa/
data/conversas/
data/*.log
data/*.json
.DS_Store
*.log
# dados do SEU canal e prints de trabalho: ficam só no Mac/SSD, nunca vão pro GitHub
youtube/analise/
youtube/*.png
youtube/*.jpg
youtube/canal.json
youtube/ajuste*.json
ferramentas/fotos/
`;
const CHAVE = /sk-ant-(oat|api)\d\d-[\w-]{20,}|AIza[\w-]{30,}|\bsk-(proj-)?[A-Za-z0-9_-]{40,}|\bxi-[a-f0-9]{30,}|\bgh[opsu]_[A-Za-z0-9]{30,}/;

const git = (...a) => execFileSync('git', ['-C', APP, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
const agora = () => new Date().toLocaleString('pt-BR');
const dia = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
function anotar(t) { try { fs.mkdirSync(path.dirname(LOG), { recursive: true }); fs.appendFileSync(LOG, `[${agora()}] ${t}\n`); } catch {} }

// ---------- 1) histórico (git) ----------
export function historico(mensagem) {
  if (!fs.existsSync(path.join(APP, '.git'))) {
    git('init', '-q');
    git('config', 'user.name', 'Claudete (cópia automática)');
    git('config', 'user.email', 'copia@claudete.local'); // e-mail falso de propósito: nada pessoal no histórico
  }
  fs.writeFileSync(path.join(APP, '.gitignore'), IGNORAR);
  git('add', '-A');
  const mudados = git('diff', '--cached', '--name-only').split('\n').filter(Boolean);
  if (!mudados.length) return 'sem mudanças desde a última cópia';
  // trava: nenhum arquivo com chave/senha entra
  const perigosos = mudados.filter((f) => { try { const p = path.join(APP, f); return fs.statSync(p).size < 5e6 && CHAVE.test(fs.readFileSync(p, 'utf8')); } catch { return false; } });
  if (perigosos.length) { git('reset', '-q'); throw new Error('NÃO salvei o histórico: achei algo parecido com chave/senha em ' + perigosos.join(', ')); }
  git('commit', '-q', '-m', mensagem || `cópia automática ${agora()} (${mudados.length} arquivo${mudados.length > 1 ? 's' : ''})`);
  return `${mudados.length} arquivo(s) salvos no histórico`;
}

// ---------- 2) cópia no SSD ----------
function rsync(origem, destino, extras = []) {
  if (!fs.existsSync(origem)) return;
  fs.mkdirSync(destino, { recursive: true });
  execFileSync('rsync', ['-a', '--delete', '--exclude', 'node_modules', '--exclude', '.DS_Store', ...extras, origem.replace(/\/?$/, '/'), destino.replace(/\/?$/, '/')], { stdio: 'ignore', timeout: 10 * 60 * 1000 });
}
function copiaSSD() {
  if (!fs.existsSync(SSD)) return 'SSD desligado — fica pra próxima';
  const dest = path.join(DIARIAS, dia());
  rsync(APP, path.join(dest, 'estudio (app Claudete)'), ['--exclude', 'data/navegador-pesquisa']);
  rsync(path.join(RAIZ, 'skills'), path.join(dest, 'skills'));
  rsync(MEMORIA, path.join(dest, 'memoria'));
  rsync(path.join(RAIZ, 'local'), path.join(dest, 'scripts locais (voz e roteiro offline)'), ['--exclude', '*/', '--exclude', '*.wav']); // só os scripts, sem modelos nem áudios de teste
  fs.writeFileSync(path.join(DIARIAS, 'LEIA-ME.txt'), `CÓPIAS DIÁRIAS DA CLAUDETE (feitas sozinhas pela Claudete a cada 3 horas enquanto ela está ligada)

Cada pasta AAAA-MM-DD é o app como estava naquele dia. Ficam os últimos ${GUARDAR_DIAS} dias.
  estudio (app Claudete) ... o app (sem node_modules e sem o navegador de pesquisa). Tem também o histórico (.git).
  skills ................... as skills
  memoria .................. a memória do Claude sobre você e o app
  scripts locais ........... scripts de voz/roteiro offline (os modelos pesados ficam em "5 - Programas e modelos")

As CHAVES (senhas de API) e o token do Claude NÃO ficam aqui: continuam só no Mac.

COMO VOLTAR: peça ao Claude "restaura a Claudete da cópia do dia AAAA-MM-DD". Ele copia de volta e roda "npm install"
onde precisar. (Na mão: copie a pasta "estudio (app Claudete)" para Documentos/meu-ambiente/estudio.)
`);
  // apaga cópias mais velhas que GUARDAR_DIAS
  const pastas = fs.readdirSync(DIARIAS).filter((n) => /^\d{4}-\d\d-\d\d$/.test(n)).sort();
  const velhas = pastas.slice(0, Math.max(0, pastas.length - GUARDAR_DIAS));
  for (const v of velhas) fs.rmSync(path.join(DIARIAS, v), { recursive: true, force: true });
  return `copiado para o SSD (${dia()})${velhas.length ? `, ${velhas.length} cópia(s) antiga(s) apagada(s)` : ''}`;
}

export function fazerCopia() {
  const r = {};
  try { r.historico = historico(); } catch (e) { r.historico = 'erro: ' + String(e.message).split('\n')[0]; }
  try { r.ssd = copiaSSD(); } catch (e) { r.ssd = 'erro: ' + String(e.message).split('\n')[0]; }
  anotar(`histórico: ${r.historico} · SSD: ${r.ssd}`);
  return r;
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  const r = fazerCopia();
  console.log('💾 Histórico:', r.historico);
  console.log('💾 SSD:', r.ssd);
}
