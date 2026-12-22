// Conectores (MCP): catálogo escolhido a dedo + busca no registro oficial; instala/remove com `claude mcp add-json`.
// Instalados ficam no escopo "user" (~/.claude.json) e valem em qualquer pasta.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { WIN, ambienteClaude, executarClaude, cfgConector } from './sistema.mjs';

const HOME = os.homedir();
const CONTA_URL = 'https://claude.ai/settings/connectors';

// tipo: 'conta' = conecta com login no claude.ai (Google, Canva…); 'local' = roda no computador (um clique);
//       'chave' = grátis, mas pede um token/chave de cadastro; preco: 'gratis' | 'creditos' | 'pago'
export const CATALOGO = [
  // ---- da conta (login no site, sem instalar nada)
  { id: 'gmail', nome: 'Gmail', ic: '📧', cat: 'Google', tipo: 'conta', preco: 'gratis', conta: 'Gmail', desc: 'Ler, buscar e resumir seus e-mails; rascunhar respostas.' },
  { id: 'gcal', nome: 'Google Agenda', ic: '📅', cat: 'Google', tipo: 'conta', preco: 'gratis', conta: 'Google Calendar', desc: 'Ver e organizar compromissos da agenda.' },
  { id: 'gdrive', nome: 'Google Drive', ic: '🗂️', cat: 'Google', tipo: 'conta', preco: 'gratis', conta: 'Google Drive', desc: 'Buscar, ler e criar arquivos no seu Drive.' },
  { id: 'gsheets', nome: 'Google Planilhas', ic: '📊', cat: 'Google', tipo: 'conta', preco: 'gratis', conta: 'Google Sheets', desc: 'Ler e editar planilhas.' },
  { id: 'canva', nome: 'Canva', ic: '🎨', cat: 'Design', tipo: 'conta', preco: 'gratis', conta: 'Canva', desc: 'Criar e editar designs, buscar e exportar seus projetos do Canva (conta grátis funciona).' },
  { id: 'figma', nome: 'Figma', ic: '🖌️', cat: 'Design', tipo: 'conta', preco: 'gratis', conta: 'Figma', desc: 'Ler e criar telas, componentes e diagramas no Figma.' },
  { id: 'notion', nome: 'Notion', ic: '📓', cat: 'Organização', tipo: 'conta', preco: 'gratis', conta: 'Notion', desc: 'Ler e escrever páginas e bancos de dados do Notion.' },
  { id: 'hf', nome: 'Hugging Face', ic: '🤗', cat: 'IA grátis', tipo: 'conta', preco: 'gratis', conta: 'Hugging Face', desc: 'Milhares de modelos de IA abertos: gerar imagens (FLUX), transcrever, remover fundo… com cota grátis diária.' },
  { id: 'unsplash', nome: 'Unsplash', ic: '📷', cat: 'Design', tipo: 'conta', preco: 'gratis', conta: 'Unsplash', desc: 'Fotos profissionais grátis para usar em projetos.' },
  { id: 'adobe', nome: 'Adobe (Express, Firefly, PDF)', ic: '🅰️', cat: 'Design', tipo: 'conta', preco: 'creditos', conta: 'Adobe', desc: 'Editar imagens, vídeos e PDFs; parte grátis, parte usa créditos Adobe.' },
  { id: 'eleven', nome: 'ElevenLabs', ic: '🔊', cat: 'Áudio', tipo: 'conta', preco: 'creditos', conta: 'ElevenLabs', desc: 'Vozes, música e efeitos sonoros com IA (gasta créditos).' },
  { id: 'magnific', nome: 'Magnific / Freepik', ic: '✨', cat: 'IA paga', tipo: 'conta', preco: 'pago', conta: 'Magnific', desc: 'Imagens, vídeos, upscale e banco de imagens Freepik (plano pago).' },
  { id: 'heygen', nome: 'HyperFrames (HeyGen)', ic: '🎬', cat: 'Vídeo', tipo: 'conta', preco: 'creditos', conta: 'HyperFrames by HeyGen', desc: 'Efeitos prontos em cima dos seus vídeos.' },
  { id: 'videodb', nome: 'VideoDB', ic: '🎞️', cat: 'Vídeo', tipo: 'conta', preco: 'creditos', conta: 'VideoDB', desc: 'Buscar dentro de vídeos, cortar e editar por texto.' },

  // ---- locais, grátis, um clique
  { id: 'playwright', nome: 'Navegador automático (Playwright)', ic: '🌐', cat: 'Navegador', tipo: 'local', preco: 'gratis', desc: 'A Claudete abre sites, clica, preenche formulários e tira prints sozinha.',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@playwright/mcp@latest'] } },
  { id: 'chrome-devtools', nome: 'Chrome DevTools', ic: '🧪', cat: 'Navegador', tipo: 'local', preco: 'gratis', desc: 'Controla o Google Chrome: testar sites, ver erros, medir velocidade.',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', 'chrome-devtools-mcp@latest'] } },
  { id: 'memoria', nome: 'Memória compartilhada', ic: '🧠', cat: 'Cérebro', tipo: 'local', preco: 'gratis', desc: 'Memória em grafo (pessoas, projetos, fatos) num arquivo seu — base para o "cérebro reserva" do app.',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@modelcontextprotocol/server-memory'], env: { MEMORY_FILE_PATH: path.join(path.dirname(fileURLToPath(import.meta.url)), 'data', 'memoria-grafo.jsonl') } } },
  { id: 'context7', nome: 'Context7 (documentação)', ic: '📚', cat: 'Programação', tipo: 'local', preco: 'gratis', desc: 'Documentação sempre atualizada de bibliotecas e ferramentas (Remotion, three.js…).',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@upstash/context7-mcp'] } },
  { id: 'graficos', nome: 'Gráficos (AntV)', ic: '📈', cat: 'Design', tipo: 'local', preco: 'gratis', desc: 'Gera gráficos bonitos (barras, pizza, mapas, fluxos) como imagem.',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@antv/mcp-server-chart'] } },
  { id: 'blender', nome: 'Blender (3D e arquitetura)', ic: '🧊', cat: '3D', tipo: 'local', preco: 'gratis', desc: 'Cria e edita cenas 3D, maquetes e ambientes no Blender. Precisa do Blender aberto com o add-on "blender-mcp" ativo.',
    cfg: { type: 'stdio', command: 'uvx', args: ['blender-mcp'] }, link: 'https://github.com/ahujasid/blender-mcp' },
  { id: 'pensamento', nome: 'Pensamento passo a passo', ic: '🪜', cat: 'Cérebro', tipo: 'local', preco: 'gratis', desc: 'Ajuda a planejar tarefas longas em etapas (útil para modelos mais fracos).',
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@modelcontextprotocol/server-sequential-thinking'] } },
  { id: 'fetch', nome: 'Leitor de páginas (Fetch)', ic: '🔗', cat: 'Navegador', tipo: 'local', preco: 'gratis', desc: 'Baixa páginas da web e converte em texto limpo.',
    cfg: { type: 'stdio', command: 'uvx', args: ['mcp-server-fetch'] } },

  // ---- grátis com chave/token
  { id: 'github', nome: 'GitHub', ic: '🐙', cat: 'Programação', tipo: 'chave', preco: 'gratis', desc: 'Repositórios, issues e pull requests do seu GitHub.',
    chaves: [{ nome: 'GITHUB_TOKEN', rotulo: 'Token do GitHub (Settings → Developer settings → Personal access tokens)', link: 'https://github.com/settings/tokens' }],
    cfg: { type: 'http', url: 'https://api.githubcopilot.com/mcp/', headers: { Authorization: 'Bearer {GITHUB_TOKEN}' } } },
  { id: 'brave', nome: 'Busca Brave', ic: '🦁', cat: 'Navegador', tipo: 'chave', preco: 'gratis', desc: 'Pesquisa na web, notícias e imagens (2.000 buscas grátis/mês).',
    chaves: [{ nome: 'BRAVE_API_KEY', rotulo: 'Chave da Brave Search API (plano Free)', link: 'https://api-dashboard.search.brave.com/' }],
    cfg: { type: 'stdio', command: 'npx', args: ['-y', '@brave/brave-search-mcp-server'], env: { BRAVE_API_KEY: '{BRAVE_API_KEY}' } } },
  { id: 'firecrawl', nome: 'Firecrawl', ic: '🔥', cat: 'Navegador', tipo: 'chave', preco: 'creditos', desc: 'Raspa sites inteiros e extrai dados (créditos grátis no início, depois pago).',
    chaves: [{ nome: 'FIRECRAWL_API_KEY', rotulo: 'Chave da Firecrawl', link: 'https://www.firecrawl.dev/app/api-keys' }],
    cfg: { type: 'stdio', command: 'npx', args: ['-y', 'firecrawl-mcp'], env: { FIRECRAWL_API_KEY: '{FIRECRAWL_API_KEY}' } } },
];

// ---------- configuração atual
function lerClaudeJson() { try { return JSON.parse(fs.readFileSync(path.join(HOME, '.claude.json'), 'utf8')); } catch { return {}; } }
export function instaladosUser() { return lerClaudeJson().mcpServers || {}; }
function contasConectadas() { return (lerClaudeJson().claudeAiMcpEverConnected || []).map((n) => n.replace(/^claude\.ai /, '')); }

function rodarClaude(claudeBin, args, timeout = 60000) {
  const env = ambienteClaude();
  return new Promise((ok) => executarClaude(args, { cwd: HOME, env, timeout, maxBuffer: 4e6 },
    (e, out, err) => ok({ ok: !e, saida: String(out || '') + String(err || ''), erro: e?.message }), claudeBin));
}

const preencher = (v, valores) => (typeof v === 'string' ? v.replace(/\{(\w+)\}/g, (_, k) => valores[k] ?? '') : v);
function montarCfg(cfg, valores) {
  const c = JSON.parse(JSON.stringify(cfg));
  for (const campo of ['env', 'headers']) if (c[campo]) for (const k of Object.keys(c[campo])) c[campo][k] = preencher(c[campo][k], valores);
  if (c.args) c.args = c.args.map((a) => preencher(a, valores));
  return cfgConector(c);
}
const nomeValido = (n) => String(n || '').toLowerCase().replace(/[^a-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);

// ---------- registro oficial (registry.modelcontextprotocol.io) → item do catálogo
function doRegistro(s) {
  const pk = (s.packages || []).find((p) => p.registryType === 'npm' || p.registryType === 'pypi');
  const rm = (s.remotes || []).find((r) => r.type === 'streamable-http' || r.type === 'sse');
  let cfg = null, chaves = [];
  if (pk) {
    const ver = pk.version && pk.version !== 'latest' ? pk.version : '';
    const ident = pk.registryType === 'npm' ? pk.identifier + (ver ? '@' + ver : '') : pk.identifier + (ver ? '==' + ver : '');
    const args = pk.registryType === 'npm' ? ['-y', ident] : [ident];
    for (const a of pk.packageArguments || []) if (a.type === 'positional' && a.value) args.push(a.value);
    const env = {};
    for (const e of pk.environmentVariables || []) {
      if (e.isRequired || e.isSecret) { chaves.push({ nome: e.name, rotulo: e.description || e.name }); env[e.name] = `{${e.name}}`; }
      else if (e.default) env[e.name] = e.default;
    }
    cfg = { type: 'stdio', command: pk.registryType === 'npm' ? 'npx' : 'uvx', args, ...(Object.keys(env).length ? { env } : {}) };
  } else if (rm) {
    const headers = {};
    for (const h of rm.headers || []) {
      const vars = [...String(h.value || '').matchAll(/\{(\w+)\}/g)].map((m) => m[1]);
      for (const v of vars) chaves.push({ nome: v, rotulo: h.description || v });
      headers[h.name] = h.value || `{${h.name}}`;
      if (!vars.length && h.isRequired) chaves.push({ nome: h.name, rotulo: h.description || h.name });
    }
    cfg = { type: rm.type === 'sse' ? 'sse' : 'http', url: rm.url, ...(Object.keys(headers).length ? { headers } : {}) };
  }
  const curto = s.name.split('/').pop();
  return { id: nomeValido(curto), nome: s.title || curto, ic: '🧩', cat: 'Catálogo oficial', tipo: chaves.length ? 'chave' : pk ? 'local' : 'remoto',
    preco: chaves.length ? '?' : 'gratis', desc: s.description || '', origem: s.name, link: s.repository?.url || s.websiteUrl, chaves, cfg };
}

const temPrograma = (nome) => [...(process.env.PATH || '').split(path.delimiter), path.join(HOME, '.local', 'bin')].some((d) => d && fs.existsSync(path.join(d.replace(/"/g, ''), WIN ? nome + '.exe' : nome)));
const SEM_UV = 'este conector precisa do programa gratuito uv. ' + (WIN ? 'Abra o PowerShell e rode: irm https://astral.sh/uv/install.ps1 | iex' : 'Abra o Terminal e rode: curl -LsSf https://astral.sh/uv/install.sh | sh') + ' — depois feche e abra a Claudete e instale de novo.';

// ---------- rotas
export async function rotaConectores(req, res, url, json, corpo, claudeBin) {
  const p = url.pathname;
  if (p === '/api/conectores' && req.method === 'GET') {
    const inst = instaladosUser(), contas = contasConectadas();
    const lista = CATALOGO.map((c) => ({ ...c, cfg: undefined,
      instalado: c.tipo === 'conta' ? contas.includes(c.conta) : !!inst[c.id] }));
    const extras = Object.keys(inst).filter((n) => !CATALOGO.some((c) => c.id === n))
      .map((n) => ({ id: n, nome: n, ic: '🧩', cat: 'Instalado', tipo: 'local', preco: '?', desc: [inst[n].command, ...(inst[n].args || []), inst[n].url].filter(Boolean).join(' '), instalado: true }));
    return json(res, 200, { lista: [...lista, ...extras], contaUrl: CONTA_URL });
  }
  if (p === '/api/conectores/buscar' && req.method === 'GET') {
    const q = url.searchParams.get('q') || '';
    const r = await fetch(`https://registry.modelcontextprotocol.io/v0/servers?search=${encodeURIComponent(q)}&limit=40`, { signal: AbortSignal.timeout(15000) });
    if (!r.ok) return json(res, 502, { erro: 'catálogo oficial fora do ar (' + r.status + ')' });
    const j = await r.json(), inst = instaladosUser(), vistos = new Set();
    const lista = (j.servers || []).map((x) => x.server).filter((s) => s && !vistos.has(s.name) && vistos.add(s.name))
      .map(doRegistro).filter((c) => c.cfg && !vistos.has('id:' + c.id) && vistos.add('id:' + c.id))
      .sort((a, b) => (a.chaves.length > 0) - (b.chaves.length > 0)) // os que não pedem chave primeiro
      .map((c) => ({ ...c, instalado: !!inst[c.id] }));
    return json(res, 200, { lista });
  }
  if (p === '/api/conectores/instalar' && req.method === 'POST') {
    const b = await corpo(req);
    const item = b.item?.cfg ? b.item : CATALOGO.find((c) => c.id === b.id);
    if (!item?.cfg) return json(res, 400, { erro: 'conector desconhecido' });
    const valores = b.valores || {};
    const faltando = (item.chaves || []).filter((k) => !String(valores[k.nome] || '').trim());
    if (faltando.length) return json(res, 400, { erro: 'falta preencher: ' + faltando.map((k) => k.nome).join(', ') });
    if (item.cfg.command === 'uvx' && !temPrograma('uvx')) return json(res, 400, { erro: SEM_UV });
    const nome = nomeValido(item.id);
    await rodarClaude(claudeBin, ['mcp', 'remove', '-s', 'user', nome], 20000); // reinstalar = trocar a config
    const r = await rodarClaude(claudeBin, ['mcp', 'add-json', '-s', 'user', nome, JSON.stringify(montarCfg(item.cfg, valores))]);
    if (!r.ok) return json(res, 500, { erro: r.saida || r.erro });
    return json(res, 200, { ok: true, nome, saida: r.saida.trim() });
  }
  if (p === '/api/conectores/remover' && req.method === 'POST') {
    const b = await corpo(req);
    const r = await rodarClaude(claudeBin, ['mcp', 'remove', '-s', 'user', nomeValido(b.id)], 20000);
    return json(res, r.ok ? 200 : 500, r.ok ? { ok: true } : { erro: r.saida || r.erro });
  }
  if (p === '/api/conectores/testar' && req.method === 'POST') {
    const r = await rodarClaude(claudeBin, ['mcp', 'list'], 120000);
    const status = {};
    for (const l of r.saida.split('\n')) {
      const m = l.match(/^(.+?):\s.*-\s*(✓|✗|⚠|!)?\s*(.+)$/);
      if (m) status[m[1].replace(/^claude\.ai /, '').trim()] = (m[2] || '') + ' ' + m[3].trim();
    }
    return json(res, 200, { status, bruto: r.saida });
  }
  return json(res, 404, { erro: 'rota de conectores desconhecida' });
}
