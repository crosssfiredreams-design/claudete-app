// 🔄 Atualizações da Claudete pelo GitHub. O mestre envia para DOIS canais de uma vez (canais.mjs):
//   versão pessoal (GitHub privado) e versão de todo mundo (GitHub público, sem nada do dono).
//
//  • MESTRE (o Mac onde a Claudete é criada): botão "📤 Enviar atualização" → confere se o código não tem erro,
//    sobe o número da versão, escreve as novidades, passa na trava de chaves e envia pro GitHub.
//  • CLIENTE (o app instalado no Windows/outro Mac): "🔄 Procurar atualização" / "Atualizar agora" → baixa a versão
//    nova, instala o que precisar (npm) e reinicia. "↩️ Voltar para a versão anterior" desfaz.
//    Se a versão nova NÃO ligar, o vigia.mjs volta sozinho para a anterior.
//
// O que a atualização NUNCA mexe: chaves (Application Support), token (Keychain), conversas e ajustes (pasta data/).
// Quem é mestre: arquivo data/papel.json {"papel":"mestre"} (não vai pro GitHub) ou CLAUDETE_PAPEL=mestre.
import { fileURLToPath } from 'node:url';
import { execFileSync, execFile } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { resolver as resolverPasta } from './pasta.mjs';
import { CONFIG_DIR } from './sistema.mjs';

const APP = path.dirname(fileURLToPath(import.meta.url));
const DADOS = path.join(APP, 'data');
const ARQ_VERSAO = path.join(APP, 'versao.json');
const PENDENTE = path.join(DADOS, 'atualizacao-pendente.json'); // existe enquanto a versão nova ainda não provou que liga
const ULTIMA = path.join(DADOS, 'atualizacao-ultima.json');     // a última troca de versão (pra poder voltar)
const ENVIO = path.join(DADOS, 'envio-incompleto.json');         // versão criada que ainda não chegou no GitHub (só no mestre)
const RASCUNHO = path.join(DADOS, 'atualizacao-rascunho.json'); // tamanho + novidades que o Claude já deixa preenchidos (só no mestre)
const DESFEITA = path.join(DADOS, 'atualizacao-desfeita.json'); // o vigia escreve aqui quando volta sozinho

// Windows: sem "credential.helper=" o Git abre uma janela em inglês (CredentialHelperSelector) e trava o servidor até alguém responder
const SEM_JANELA = process.platform === 'win32' ? ['-c', 'credential.helper='] : [];
// Instalador pessoal: chave que só LÊ o repositório privado (chega trancada, ver chaves-trancadas.mjs). Sem ela, fica como sempre.
const LEITURA = path.join(CONFIG_DIR, 'github-leitura'), CONHECIDOS = path.join(CONFIG_DIR, 'github-conhecidos');
const GITHUB = `github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl\n`; // identidade oficial (api.github.com/meta)
export function acessoLeitura() {
  if (!fs.existsSync(LEITURA)) return { args: [], env: {} };
  if (!fs.existsSync(CONHECIDOS)) fs.writeFileSync(CONHECIDOS, GITHUB);
  const b = (p) => p.replaceAll('\\', '/'), meu = path.resolve(APP, '..', 'programas', 'git', 'usr', 'bin', 'ssh.exe');
  return { args: ['-c', 'url.ssh://git@github.com/.insteadOf=https://github.com/'],
    env: { GIT_SSH_COMMAND: `"${fs.existsSync(meu) ? b(meu) : 'ssh'}" -F none -i "${b(LEITURA)}" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=yes -o 'UserKnownHostsFile="${b(CONHECIDOS)}"'` } };
}
const git = (...a) => execFileSync('git', [...SEM_JANELA, ...acessoLeitura().args, '-C', APP, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 300000, windowsHide: true, env: { ...process.env, GIT_TERMINAL_PROMPT: '0', GIT_ASKPASS: '', SSH_ASKPASS: '', ...acessoLeitura().env } }).trim();
const lerJSON = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
const gravarJSON = (f, o) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(o, null, 2)); };
const hoje = () => new Date().toLocaleString('pt-BR');

export function papel() {
  if (process.env.CLAUDETE_PAPEL) return process.env.CLAUDETE_PAPEL === 'mestre' ? 'mestre' : 'cliente';
  return lerJSON(path.join(DADOS, 'papel.json'))?.papel === 'mestre' ? 'mestre' : 'cliente';
}

function versaoDe(ref) {
  try { return ref ? JSON.parse(git('show', `${ref}:versao.json`)) : lerJSON(ARQ_VERSAO); } catch { return null; }
}
const numeros = (v) => String(v || '0.0.0').split('.').map((n) => parseInt(n, 10) || 0);
function maior(a, b) { // a > b ?
  const x = numeros(a), y = numeros(b);
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] > y[i];
  return false;
}
function subir(v, tipo) {
  const [M, m, p] = numeros(v);
  return tipo === 'grande' ? `${M + 1}.0.0` : tipo === 'media' ? `${M}.${m + 1}.0` : `${M}.${m}.${p + 1}`;
}

// erros do git/rede em português
function ptGit(e) {
  if (e?.code === 'ENOENT' || /xcode-select|developer tools/i.test(String(e?.stderr || ''))) return 'falta o programa Git neste computador — ' + (process.platform === 'win32' ? 'baixe em git-scm.com e instale' : 'abra o Terminal e rode: xcode-select --install');
  const t = String(e?.stderr || e?.message || e);
  if (/not a git repository/i.test(t)) return 'esta cópia da Claudete não foi instalada pelo GitHub, então não recebe atualização por aqui';
  if (/Could not resolve host|unable to access|Failed to connect|timed out|ETIMEDOUT/i.test(t)) return 'sem internet (ou o GitHub está fora do ar) — tente de novo daqui a pouco';
  if (/Authentication failed|could not read Username|403|denied|not found/i.test(t)) return 'o GitHub não liberou o acesso — o login do GitHub neste computador precisa ser refeito';
  if (/hung up|RPC failed|early EOF|connection reset|broken pipe/i.test(t)) return 'a ligação com o GitHub caiu no meio do envio';
  if (/rejected|non-fast-forward|fetch first/i.test(t)) return 'o GitHub tem uma versão que este computador não tem — chame o Claude pra resolver';
  return t.split('\n').filter(Boolean).slice(-1)[0]?.slice(0, 200) || 'erro desconhecido';
}

// ---------- situação atual ----------
export function situacao() {
  const v = versaoDe() || { versao: '0.0.0', historico: [] };
  let mudancasLocais = 0;
  try { mudancasLocais = git('status', '--porcelain').split('\n').filter(Boolean).length; } catch {}
  return {
    papel: papel(),
    rascunho: papel() === 'mestre' ? rascunho() : null,
    versao: v.versao, data: v.data, novidades: v.novidades || [], historico: (v.historico || []).slice(0, 15),
    mudancasLocais, // no mestre: quantos arquivos mudaram desde o último envio
    voltarPara: papel() === 'mestre' ? null : alvoVoltar()?.versao || null,
    ultima: lerJSON(ULTIMA), pendente: lerJSON(PENDENTE), desfeita: lerJSON(DESFEITA),
  };
}

// ---------- CLIENTE: procurar / aplicar / voltar ----------
export function procurar() {
  try { git('fetch', '-q', 'origin', 'main', '--tags', '--force'); } catch (e) { return { ok: false, erro: ptGit(e) }; }
  const local = versaoDe(), remota = versaoDe('origin/main');
  if (!remota) return { ok: false, erro: 'não achei a versão no GitHub' };
  const temNova = maior(remota.versao, local?.versao);
  // novidades de todas as versões entre a minha e a nova
  const lista = [remota, ...(remota.historico || [])].filter((h) => h?.versao && maior(h.versao, local?.versao));
  return { ok: true, atual: local?.versao, nova: remota.versao, temNova, novidades: lista.map((h) => ({ versao: h.versao, data: h.data, novidades: h.novidades || [] })) };
}

function instalarDependencias(de, para) {
  let mudou = [];
  try { mudou = git('diff', '--name-only', de, para).split('\n').filter((f) => /(^|\/)package(-lock)?\.json$/.test(f)); } catch {}
  const pastas = [...new Set(mudou.map((f) => path.dirname(f)))];
  const feitos = [];
  for (const d of pastas) {
    const cwd = path.join(APP, d);
    if (!fs.existsSync(path.join(cwd, 'package.json'))) continue;
    execFileSync(process.platform === 'win32' ? 'npm.cmd' : 'npm', ['install', '--no-audit', '--no-fund'], { cwd, stdio: 'ignore', timeout: 10 * 60e3, shell: process.platform === 'win32', windowsHide: true });
    feitos.push(d === '.' ? 'principal' : d);
  }
  return feitos;
}

// 🧩 skills que vêm na atualização (pasta skills/ do pacote) → <pasta de trabalho>/.claude/skills, onde o Claude Code
// procura. Só troca as skills que vieram no pacote; skills que a pessoa criou por conta própria ficam como estão.
export function instalarSkills() {
  if (papel() === 'mestre') return [];
  const origem = path.join(APP, 'skills');
  if (!fs.existsSync(origem)) return [];
  const r = resolverPasta();
  if (!r.pronta || !r.workdir) return [];
  const destino = path.join(r.workdir, '.claude', 'skills');
  const feitas = [];
  for (const n of fs.readdirSync(origem, { withFileTypes: true })) {
    if (!n.isDirectory()) continue;
    try {
      fs.mkdirSync(destino, { recursive: true });
      fs.cpSync(path.join(origem, n.name), path.join(destino, n.name), { recursive: true, force: true });
      feitas.push(n.name);
    } catch (e) { console.log(`skill ${n.name} não instalou: ${e.message}`); }
  }
  return feitas;
}

// troca o código para `alvo` (commit) guardando de onde saiu; quem reinicia é quem chamou
function trocarPara(alvo, { motivo }) {
  const de = git('rev-parse', 'HEAD'), deVersao = versaoDe()?.versao;
  // se alguém mexeu nos arquivos deste computador, guarda a mexida (git stash) em vez de perder
  let guardou = false;
  if (git('status', '--porcelain', '--untracked-files=no')) { git('stash', 'push', '-q', '-m', `mexidas locais antes de ${motivo} (${hoje()})`); guardou = true; }
  git('reset', '-q', '--hard', alvo);
  const deps = instalarDependencias(de, alvo);
  const skills = instalarSkills();
  const registro = { de, deVersao, para: git('rev-parse', 'HEAD'), paraVersao: versaoDe()?.versao, quando: hoje(), motivo, guardouMexidas: guardou, dependencias: deps, skills };
  return registro;
}

export function aplicar() {
  if (papel() === 'mestre') return { ok: false, erro: 'este é o computador MESTRE — aqui a gente envia atualização, não recebe' };
  const p = procurar();
  if (!p.ok) return p;
  if (!p.temNova) return { ok: true, nada: true, versao: p.atual };
  try {
    const r = trocarPara('origin/main', { motivo: `atualização ${p.atual} → ${p.nova}` });
    gravarJSON(ULTIMA, r); gravarJSON(PENDENTE, r);
    try { fs.unlinkSync(DESFEITA); } catch {}
    return { ok: true, de: p.atual, para: p.nova, reiniciar: true };
  } catch (e) { return { ok: false, erro: ptGit(e) }; }
}

// para onde o "Voltar" leva: sempre uma versão MAIS VELHA que a atual
function alvoVoltar() {
  const atual = versaoDe()?.versao;
  const u = lerJSON(ULTIMA);
  if (u?.de && maior(atual, u.deVersao)) return { alvo: u.de, versao: u.deVersao };
  let tags = [];
  try { tags = git('tag', '--list', 'v*').split('\n').filter(Boolean).map((t) => t.slice(1)).filter((t) => maior(atual, t)).sort((a, b) => (maior(a, b) ? -1 : 1)); } catch {}
  return tags.length ? { alvo: 'v' + tags[0], versao: tags[0] } : null;
}

export function voltar() {
  if (papel() === 'mestre') return { ok: false, erro: 'no MESTRE não tem "voltar" por aqui (é onde o código é feito) — use as cópias de segurança' };
  const a = alvoVoltar();
  if (!a) return { ok: false, erro: 'não há versão anterior guardada' };
  const { alvo, versao: alvoVersao } = a;
  try {
    const r = trocarPara(alvo, { motivo: `voltar para a versão ${alvoVersao}` });
    gravarJSON(ULTIMA, r);
    try { fs.unlinkSync(PENDENTE); } catch {}
    return { ok: true, para: r.paraVersao, reiniciar: true };
  } catch (e) { return { ok: false, erro: ptGit(e) }; }
}

// chamado pelo servidor depois de ficar de pé por um tempo: a versão nova "provou que liga"
export function confirmarQueLigou() {
  const p = lerJSON(PENDENTE);
  if (!p) return;
  try { fs.unlinkSync(PENDENTE); } catch {}
  console.log(`🔄 Atualização confirmada: versão ${p.paraVersao} ligou certinho.`);
}

// usado pelo vigia.mjs quando o servidor cai logo depois de uma atualização
export function desfazerSozinho(motivoQueda) {
  const p = lerJSON(PENDENTE);
  if (!p?.de) return null;
  try { fs.unlinkSync(PENDENTE); } catch {}
  try {
    const r = trocarPara(p.de, { motivo: `a versão ${p.paraVersao} não ligou` });
    gravarJSON(ULTIMA, r);
    const d = { versaoRuim: p.paraVersao, voltouPara: r.paraVersao, quando: hoje(), motivo: motivoQueda };
    gravarJSON(DESFEITA, d);
    return d;
  } catch (e) { return { erro: ptGit(e) }; }
}

// ---------- MESTRE: rascunho do próximo envio ----------
// O Claude anota cada mudança assim que termina:  node atualizar.mjs anotar pequena|media|grande "novidade" ["outra"…]
// As anotações se somam até o próximo envio e o tamanho fica sendo o MAIOR delas. O painel já abre preenchido.
const TAMANHOS = ['pequena', 'media', 'grande'];
const limparLinhas = (t) => String(t || '').split('\n').map((l) => l.replace(/^[\s•\-*]+/, '').trim()).filter(Boolean);
export function rascunho() {
  const r = lerJSON(RASCUNHO);
  return { tipo: TAMANHOS.includes(r?.tipo) ? r.tipo : 'pequena', novidades: Array.isArray(r?.novidades) ? r.novidades : [] };
}
export function anotar(tipo, ...textos) {
  if (papel() !== 'mestre') return { ok: false, erro: 'só o computador MESTRE anota novidades' };
  tipo = String(tipo || '').replace('é', 'e');
  if (!TAMANHOS.includes(tipo)) return { ok: false, erro: 'o tamanho precisa ser pequena, media ou grande' };
  const novas = textos.flatMap(limparLinhas);
  if (!novas.length) return { ok: false, erro: 'escreva o que mudou' };
  const r = rascunho();
  const maiorTipo = TAMANHOS[Math.max(TAMANHOS.indexOf(tipo), TAMANHOS.indexOf(r.tipo))];
  const novo = { tipo: maiorTipo, novidades: [...new Set([...r.novidades, ...novas])] };
  gravarJSON(RASCUNHO, novo);
  return { ok: true, ...novo };
}

// ---------- MESTRE: enviar ----------
function arquivosDeCodigo(dir = APP, base = '') {
  const out = [];
  for (const n of fs.readdirSync(dir, { withFileTypes: true })) {
    if (['node_modules', 'data', '.git'].includes(n.name)) continue;
    const rel = path.join(base, n.name);
    if (n.isDirectory()) out.push(...arquivosDeCodigo(path.join(dir, n.name), rel));
    else if (/\.(mjs|js)$/.test(n.name)) out.push(rel);
  }
  return out;
}

export function conferirCodigo() {
  const erros = [];
  for (const f of arquivosDeCodigo()) {
    try { execFileSync(process.execPath, ['--check', f], { cwd: APP, stdio: 'pipe' }); }
    catch (e) { erros.push(`${f}: ${String(e.stderr).split('\n').find((l) => /Error/.test(l)) || 'erro'}`); }
  }
  return erros;
}

export async function enviar({ tipo = 'pequena', novidades = '' } = {}) {
  if (papel() !== 'mestre') return { ok: false, erro: 'só o computador MESTRE envia atualização' };
  const linhas = limparLinhas(novidades).slice(0, 30);
  if (!linhas.length) return { ok: false, erro: 'escreva pelo menos uma novidade (o que mudou)' };
  const erros = conferirCodigo();
  if (erros.length) return { ok: false, erro: 'NÃO enviei: tem arquivo com erro de código', detalhes: erros.slice(0, 8) };
  const problemas = await conferirCanais();
  if (problemas.length) return { ok: false, erro: 'NÃO enviei: achei algo que não pode sair deste Mac', detalhes: problemas.slice(0, 8) };

  const atual = versaoDe() || { versao: '1.0.0', historico: [] };
  const repetir = lerJSON(ENVIO)?.versao === atual.versao; // o envio anterior falhou: manda a MESMA versão, sem pular número
  const nova = repetir ? atual.versao : subir(atual.versao, tipo);
  const anterior = !repetir && atual.novidades ? [{ versao: atual.versao, data: atual.data, novidades: atual.novidades }] : [];
  const v = { versao: nova, data: hoje(), novidades: linhas, historico: [...anterior, ...(atual.historico || [])].slice(0, 50) };
  gravarJSON(ARQ_VERSAO, v);
  try {
    const { historico } = await import('./copia-seguranca.mjs'); // mesma trava de chaves da cópia de segurança
    historico(`versão ${nova} — ${linhas[0]}`.slice(0, 120));
  } catch (e) { gravarJSON(ARQ_VERSAO, atual); return { ok: false, erro: String(e.message).split('\n')[0] }; }
  try { git('tag', '-f', `v${nova}`); } catch {}
  // 📦 manda para os DOIS canais: pessoal (GitHub privado) e público (versão de todo mundo)
  const { CANAIS, enviarCanal } = await import('./canais.mjs');
  gravarJSON(ENVIO, { versao: nova });
  const canais = [];
  for (const c of CANAIS) {
    try { canais.push(enviarCanal(c, nova, `versão ${nova} — ${linhas[0]}`.slice(0, 120))); }
    catch (e) { canais.push({ canal: c.nome, ok: false, erro: ptGit(e) }); }
  }
  const falhou = canais.filter((c) => !c.ok);
  if (falhou.length) return { ok: false, versao: nova, canais, erro: `versão ${nova} salva aqui, mas ` + falhou.map((c) => `${NOME_CANAL[c.canal]}: ${c.erro}`).join(' · ') + ' — clique em Enviar de novo (vai a mesma versão)' };
  try { fs.unlinkSync(ENVIO); } catch {}
  try { fs.unlinkSync(RASCUNHO); } catch {} // já foi: o próximo rascunho começa vazio
  return { ok: true, versao: nova, de: atual.versao, canais };
}
const NOME_CANAL = { pessoal: 'versão pessoal', publico: 'versão de todo mundo' };

// antes de subir a versão: monta os dois canais "de mentira" pra ver se algo pessoal ou chave iria junto
async function conferirCanais() {
  const { CANAIS, montarCanal } = await import('./canais.mjs');
  const problemas = [];
  for (const c of CANAIS) {
    try { problemas.push(...montarCanal(c).problemas.map((p) => `${NOME_CANAL[c.nome]} → ${p}`)); }
    catch (e) { problemas.push(`${NOME_CANAL[c.nome]} → ${ptGit(e)}`); }
  }
  return problemas;
}

// ---------- rotas /api/atualizar/* ----------
export async function rotaAtualizar(req, res, url, json, corpo, { ocupado, reiniciar }) {
  const p = url.pathname;
  if (p === '/api/atualizar' && req.method === 'GET') return json(res, 200, situacao());
  if (p === '/api/atualizar/procurar' && req.method === 'POST') return json(res, 200, procurar());
  if (p === '/api/atualizar/aplicar' && req.method === 'POST') {
    if (ocupado()) return json(res, 409, { erro: 'tem conversa rodando — espere ela terminar e clique de novo' });
    const r = aplicar(); json(res, r.ok ? 200 : 500, r);
    if (r.reiniciar) reiniciar();
    return;
  }
  if (p === '/api/atualizar/voltar' && req.method === 'POST') {
    if (ocupado()) return json(res, 409, { erro: 'tem conversa rodando — espere ela terminar e clique de novo' });
    const r = voltar(); json(res, r.ok ? 200 : 500, r);
    if (r.reiniciar) reiniciar();
    return;
  }
  if (p === '/api/atualizar/enviar' && req.method === 'POST') {
    const b = await corpo(req);
    const r = await enviar({ tipo: b.tipo, novidades: b.novidades });
    return json(res, r.ok ? 200 : 500, r);
  }
  if (p === '/api/atualizar/ok' && req.method === 'POST') { try { fs.unlinkSync(DESFEITA); } catch {} return json(res, 200, { ok: true }); }
  return json(res, 404, { erro: 'rota de atualização desconhecida' });
}

// uso na mão (Terminal), útil se a tela não abrir:  node atualizar.mjs [situacao|procurar|aplicar|voltar|anotar]
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  const cmd = process.argv[2] || 'situacao';
  const f = { situacao, procurar, aplicar, voltar, conferir: conferirCodigo, rascunho, anotar }[cmd];
  if (!f) console.log('use: node atualizar.mjs situacao | procurar | aplicar | voltar | conferir | rascunho | anotar <tamanho> "novidade"');
  else console.log(JSON.stringify(await f(...process.argv.slice(3)), null, 2));
}
