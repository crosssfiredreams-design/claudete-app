// Skills: lista as skills instaladas (projeto, pessoais e de plugins), mostra o SKILL.md e baixa a pasta em .zip
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';

const HOME = os.homedir();
const PULAR = new Set(['node_modules', '.git', '__pycache__', '.DS_Store', '.venv']);

function frontmatter(txt) {
  const m = txt.match(/^---\s*\n([\s\S]*?)\n---/);
  const o = {};
  if (!m) return o;
  for (const l of m[1].split('\n')) {
    const k = l.match(/^(\w[\w-]*):\s*(.*)$/);
    if (k) o[k[1]] = k[2].replace(/^["']|["']$/g, '').trim();
  }
  return o;
}

function tamanho(dir) {
  let bytes = 0, arquivos = 0;
  const andar = (d) => {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      if (PULAR.has(e.name)) continue;
      const p = path.join(d, e.name);
      if (e.isDirectory() || (e.isSymbolicLink() && (() => { try { return fs.statSync(p).isDirectory(); } catch { return false; } })())) andar(p); else { try { bytes += fs.statSync(p).size; arquivos++; } catch {} }
    }
  };
  try { andar(dir); } catch {}
  return { bytes, arquivos };
}

// acha SKILL.md até certa profundidade
function procurar(raiz, prof, achados = []) {
  let itens; try { itens = fs.readdirSync(raiz, { withFileTypes: true }); } catch { return achados; }
  if (itens.some((e) => e.isFile() && e.name === 'SKILL.md')) { achados.push(raiz); return achados; }
  if (prof <= 0) return achados;
  // atalhos (link simbólico) para pastas também contam: a skill animado do projeto é um atalho para meu-ambiente/skills/animado
  const ehPasta = (e) => e.isDirectory() || (e.isSymbolicLink() && (() => { try { return fs.statSync(path.join(raiz, e.name)).isDirectory(); } catch { return false; } })());
  for (const e of itens) if (ehPasta(e) && !PULAR.has(e.name)) procurar(path.join(raiz, e.name), prof - 1, achados);
  return achados;
}

function nomePlugin(dir) {
  let d = dir;
  for (let i = 0; i < 6; i++) {
    d = path.dirname(d);
    try { return JSON.parse(fs.readFileSync(path.join(d, '.claude-plugin', 'plugin.json'), 'utf8')).name || path.basename(d); } catch {}
  }
  return path.basename(path.dirname(path.dirname(dir)));
}

let cache = { quando: 0, lista: [], porId: new Map() };
export function listarSkills(workdir) {
  if (Date.now() - cache.quando < 5000) return cache.lista;
  const fontes = [
    { origem: 'Projeto', raiz: path.join(workdir, '.claude', 'skills'), prof: 1 },
    { origem: 'Pessoal', raiz: path.join(HOME, '.claude', 'skills'), prof: 1 },
    // plugins instalados pela conta (claude.ai); "marketplaces" é só o catálogo, não entra
    { origem: 'Conta', raiz: path.join(HOME, '.claude', 'plugins', 'synced'), prof: 5 },
  ];
  const vistos = new Map();
  for (const f of fontes) {
    for (const dir of procurar(f.raiz, f.prof)) {
      let txt = ''; try { txt = fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8'); } catch { continue; }
      const fm = frontmatter(txt);
      const nome = fm.name || path.basename(dir);
      const plugin = f.origem === 'Conta' ? nomePlugin(dir) : null;
      const chave = `${f.origem}:${plugin || ''}:${nome}`;
      const mtime = fs.statSync(path.join(dir, 'SKILL.md')).mtimeMs;
      const ant = vistos.get(chave);
      if (ant && ant.mtime >= mtime) continue; // plugins podem ter várias versões em cache: fica a mais nova
      vistos.set(chave, { nome, plugin, origem: f.origem, descricao: fm.description || '', dir, mtime, ...tamanho(dir) });
    }
  }
  const ordem = { Projeto: 0, Pessoal: 1, Conta: 2 };
  const lista = [...vistos.values()].sort((a, b) => ordem[a.origem] - ordem[b.origem] || a.nome.localeCompare(b.nome))
    .map((s) => ({ ...s, id: Buffer.from(s.dir).toString('base64url') }));
  cache = { quando: Date.now(), lista, porId: new Map(lista.map((s) => [s.id, s])) };
  return lista;
}

// devolve true se a rota foi tratada
export function rotaSkills(req, res, url, workdir, json) {
  const p = url.pathname;
  if (!p.startsWith('/api/skills')) return false;
  const lista = listarSkills(workdir);
  if (p === '/api/skills') {
    json(res, 200, lista.map(({ dir, mtime, ...s }) => ({ ...s, pasta: dir.replace(HOME, '~'), atualizado: mtime })));
    return true;
  }
  const s = cache.porId.get(url.searchParams.get('id') || '');
  if (!s) { json(res, 404, { erro: 'skill não encontrada' }); return true; }
  if (p === '/api/skills/ver') {
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end(fs.readFileSync(path.join(s.dir, 'SKILL.md'), 'utf8'));
    return true;
  }
  if (p === '/api/skills/baixar') {
    const nomeZip = `${(s.plugin ? s.plugin + '-' : '') + s.nome}.zip`.replace(/[^\w.-]+/g, '_');
    res.writeHead(200, { 'Content-Type': 'application/zip', 'Content-Disposition': `attachment; filename="${nomeZip}"` });
    // zipa a pasta inteira com o nome da skill na raiz (pronto para colar em .claude/skills/)
    const z = spawn('zip', ['-r', '-q', '-', path.basename(s.dir), '-x', '*/node_modules/*', '*/.git/*', '*/__pycache__/*', '*.DS_Store'],
      { cwd: path.dirname(s.dir) });
    z.stdout.pipe(res);
    z.on('error', () => res.end());
    return true;
  }
  if (p === '/api/skills/apagar' && req.method === 'POST') {
    // skills da conta voltam na sincronização: só se apagam em claude.ai
    if (s.origem === 'Conta') { json(res, 400, { erro: 'skill da conta: apague em claude.ai → Settings → Capabilities → Skills' }); return true; }
    const raizes = [path.join(workdir, '.claude', 'skills'), path.join(HOME, '.claude', 'skills')];
    if (!raizes.includes(path.dirname(s.dir))) { json(res, 403, { erro: 'pasta fora das skills' }); return true; }
    // vai para a Lixeira do Mac (recuperável), nunca apaga de vez
    const lixeira = path.join(HOME, '.Trash');
    let destino = path.join(lixeira, path.basename(s.dir));
    if (fs.existsSync(destino)) destino += ' ' + new Date().toISOString().replace(/[:.]/g, '-');
    try { fs.renameSync(s.dir, destino); } catch (e) { json(res, 500, { erro: e.message }); return true; }
    cache.quando = 0;
    json(res, 200, { ok: true, lixeira: destino });
    return true;
  }
  json(res, 404, { erro: 'rota desconhecida' });
  return true;
}
