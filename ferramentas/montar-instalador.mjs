// 📦 Monta o instalador do Windows aqui no Mac. Tudo o que é pesado fica no SSD.
//   node estudio/ferramentas/montar-instalador.mjs baixar          → Node, Git e navegador invisível (uma vez; confere sha256)
//   node estudio/ferramentas/montar-instalador.mjs montar pessoal  → "Instalar Claudete (pessoal).exe", com as chaves TRANCADAS
//   node estudio/ferramentas/montar-instalador.mjs montar publico  → "Instalar Claudete.exe", sem nada do dono
// O código que abre as chaves fica só neste Mac (Mesa e pasta de configuração), nunca no SSD nem junto do instalador.
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { CANAIS, montarCanal } from '../canais.mjs';
import { CONFIG_DIR } from '../sistema.mjs';
import { aplicarChaves, SERVICOS } from '../chaves.mjs';
import { lerTokenReserva } from '../login.mjs';
import { trancar, destrancar, novoCodigo } from '../chaves-trancadas.mjs';

const AQUI = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(AQUI, '..'), NSI = path.join(APP, 'instalador-win');
const BASE = process.env.CLAUDETE_INSTALADOR || '/Volumes/SSD 2T/Claudete/5 - Programas e modelos/instalador-windows', em = (...p) => path.join(BASE, ...p);
if (!fs.existsSync(path.dirname(BASE))) { console.error('Ligue o SSD primeiro.'); process.exit(1); }
const NODE = 'node-v26.15.1-win-x64', GIT = 'PortableGit-2.56.1.2-64-bit.7z.exe';
const ARQS = [
  [`https://nodejs.org/dist/v26.15.1/${NODE}.zip`, 'd2547f11d5f9b9d227c73ae32ce7c47ea9acfdf1fe77421268909c5e0c37de1e'],
  [`https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.2/${GIT}`, '61c3b2828a05e801c8b0f70abfd6df3d8af8c25dfd117d96aadb28f6f326f391'],
];
const sha = (f) => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const zerar = (d) => { fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true }); };

async function baixar() {
  fs.mkdirSync(em('baixados'), { recursive: true });
  await Promise.all([...ARQS.map(async ([url, soma]) => {
    const f = em('baixados', path.basename(url));
    if (!fs.existsSync(f) || sha(f) !== soma) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); fs.writeFileSync(f, Buffer.from(await r.arrayBuffer())); }
    if (sha(f) !== soma) throw new Error('arquivo diferente do oficial: ' + f);
    console.log('✅', path.basename(f), Math.round(fs.statSync(f).size / 1e6), 'MB');
  })]);
  zerar(em('node')); execFileSync('/usr/bin/tar', ['-xf', em('baixados', NODE + '.zip'), '-C', em('node')]);
  execFileSync(process.execPath, [path.join(AQUI, 'node_modules/playwright/cli.js'), 'install', 'webkit'], { stdio: 'inherit', env: { ...process.env, PLAYWRIGHT_HOST_PLATFORM_OVERRIDE: 'win64', PLAYWRIGHT_BROWSERS_PATH: em('navegador') } });
  console.log('✅ navegador:', fs.readdirSync(em('navegador')).join(', '));
}

function codigo() { // o mesmo em todas as montagens, para não confundir
  const f = path.join(CONFIG_DIR, 'codigo-instalador.txt');
  if (!fs.existsSync(f)) fs.writeFileSync(f, novoCodigo(), { mode: 0o600 });
  const c = fs.readFileSync(f, 'utf8').trim();
  fs.writeFileSync(path.join(os.homedir(), 'Desktop', 'Código da Claudete no Windows.txt'), `Código das suas chaves (digite na primeira vez que abrir a Claudete no Windows):\n\n${c}\n\nNão guarde este código no mesmo pendrive do instalador.\n`, { mode: 0o600 });
  return c;
}

function montar(nome) {
  const canal = CANAIS.find((c) => c.nome === nome); if (!canal) throw new Error('use: montar pessoal | montar publico');
  const { dir, arquivos, problemas } = montarCanal(canal);
  if (problemas.length) throw new Error('NÃO montei: ' + problemas.join(' · '));
  const carga = em('carga'), app = path.join(carga, 'app'); zerar(carga);
  fs.cpSync(dir, app, { recursive: true }); // com o .git: é por ele que as atualizações chegam
  const git = (...a) => execFileSync('git', ['-C', app, ...a], { encoding: 'utf8' }).trim();
  for (const [k, v] of [['core.autocrlf', 'false'], ['core.fileMode', 'false'], ['core.longpaths', 'true'], ['core.symlinks', 'false']]) git('config', k, v);
  git('add', '-A'); if (git('status', '--porcelain')) git('commit', '-q', '-m', 'instalador'); git('gc', '-q', '--prune=now');
  if (/:[^/]*@|gh[opsu]_/.test(fs.readFileSync(path.join(app, '.git/config'), 'utf8'))) throw new Error('o endereço do GitHub tem senha dentro');
  fs.rmSync(path.join(app, '.git/hooks'), { recursive: true, force: true });
  for (const m of ['playwright', 'playwright-core']) fs.cpSync(path.join(AQUI, 'node_modules', m), path.join(app, 'ferramentas/node_modules', m), { recursive: true });
  fs.cpSync(em('node', NODE), path.join(carga, 'programas/node'), { recursive: true });
  fs.cpSync(em('navegador'), path.join(carga, 'programas/navegador'), { recursive: true });
  const todos = fs.readdirSync(carga, { recursive: true }).map(String), falta = ['app/.git/HEAD', 'app/server.mjs', 'app/iniciar.ps1', 'app/relatorio.mjs', 'app/chaves-trancadas.mjs', 'app/instalador-win/instalar.ps1', 'app/instalador-win/claudete.ico', 'app/ferramentas/node_modules/playwright/index.mjs', 'app/skills', 'programas/node/node.exe', 'programas/node/npx.cmd'].filter((f) => !todos.includes(f));
  if (falta.length) throw new Error('faltou no pacote: ' + falta.join(', ') + ' (rode a cópia de segurança antes)');
  const semBom = todos.filter((f) => /^app\/(?!.*node_modules).*\.ps1$/.test(f) && fs.readFileSync(path.join(carga, f)).subarray(0, 3).toString('hex') !== 'efbbbf');
  if (semBom.length) throw new Error('sem BOM (os acentos quebram no Windows): ' + semBom.join(', '));
  const comprido = todos.reduce((a, b) => (b.length > a.length ? b : a)); // o Windows só aceita 260 letras no caminho todo
  if (comprido.length > 190) throw new Error('caminho comprido demais para o Windows: ' + comprido);
  console.log(`✅ ${todos.length} itens; caminho mais comprido: ${comprido.length} letras`);
  const versao = JSON.parse(fs.readFileSync(path.join(app, 'versao.json'), 'utf8')).versao;
  const saida = em(nome === 'pessoal' ? 'Instalar Claudete (pessoal).exe' : 'Instalar Claudete.exe');
  const defs = { CARGA: carga, GIT: em('baixados', GIT), SAIDA: saida, VERSAO: versao };
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'claudete-inst-'));
  try {
    if (nome === 'pessoal') {
      aplicarChaves();
      const chaves = Object.fromEntries(SERVICOS.filter((s) => process.env[s.env]).map((s) => [s.env, process.env[s.env]])), token = lerTokenReserva(), c = codigo();
      try { for (const [k, v] of Object.entries(JSON.parse(fs.readFileSync(path.join(CONFIG_DIR, 'chaves.json'), 'utf8')))) chaves[k] = v; } catch {}
      let github = ''; try { github = fs.readFileSync(path.join(CONFIG_DIR, 'github-leitura-do-windows'), 'utf8'); } catch {}
      console.log(github ? '🔄 vai com o acesso de leitura às atualizações' : '⚠️ SEM acesso às atualizações do GitHub');
      if (!token) throw new Error('não achei o token de 1 ano no Keychain');
      defs.CHAVES = path.join(tmp, 'chaves.json'); fs.writeFileSync(defs.CHAVES, trancar({ chaves, token, github }, c), { mode: 0o600 });
      if (destrancar(fs.readFileSync(defs.CHAVES, 'utf8'), c).token !== token) throw new Error('as chaves trancadas não abriram');
      console.log(`🔒 ${Object.keys(chaves).length} chaves + token de 1 ano, trancados (${Object.keys(chaves).join(', ')})`);
      // nada de chave solta no meio do programa
      const segredos = [token, ...Object.values(chaves), ...(github ? [github.split('\n')[2]] : [])].map((s) => Buffer.from(s));
      (function olhar(d) { for (const n of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, n.name); if (n.isDirectory()) olhar(p); else if (n.isFile()) { const b = fs.readFileSync(p); if (segredos.some((s) => b.includes(s))) throw new Error('chave solta em ' + p); } } })(carga);
      console.log('✅ nenhuma chave solta dentro do programa');
    }
    execFileSync('makensis', ['-V2', '-INPUTCHARSET', 'UTF8', ...Object.entries(defs).map(([k, v]) => `-D${k}=${v}`), path.join(NSI, 'claudete.nsi')], { cwd: NSI, stdio: 'inherit' });
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
  console.log(`📦 ${saida}\n   versão ${versao}, ${arquivos} arquivos do app, ${Math.round(fs.statSync(saida).size / 1e6)} MB\n   sha256 ${sha(saida)}`);
}
const [acao, qual] = process.argv.slice(2);
await (acao === 'baixar' ? baixar() : acao === 'montar' ? montar(qual) : console.log('use: baixar | montar pessoal | montar publico'));
