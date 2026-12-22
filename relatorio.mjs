// 🩺 Relatório de problema: o que o Claude precisa saber para achar um defeito em outro computador.
// Nunca leva chaves, token, conversas, e-mail nem o nome do usuário do computador.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { WIN, CONFIG_DIR, executarClaude, credencialClaude } from './sistema.mjs';
import { lerTokenReserva } from './login.mjs';
import { resolver } from './pasta.mjs';
import { SERVICOS } from './chaves.mjs';
import * as offline from './offline.mjs';

const APP = path.dirname(fileURLToPath(import.meta.url));
const escapar = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
export function limpar(t) {
  t = String(t);
  for (const [k, v] of Object.entries(process.env)) if (v && v.length > 11 && /KEY|TOKEN|SECRET|SENHA|PASS/i.test(k)) t = t.replaceAll(v, '[chave]');
  t = t.replace(/sk-[\w-]{12,}|AIza[\w-]{20,}|gh[opsu]_\w{20,}|\b(xi|gsk|hf)[-_][\w-]{16,}/g, '[chave]').replace(/(Bearer|Apikey)\s+\S+/gi, '$1 [chave]').replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '[e-mail]');
  for (const casa of [os.homedir(), os.homedir().replaceAll('\\', '/'), os.homedir().replaceAll('\\', '\\\\')]) t = t.replace(new RegExp(escapar(casa), 'gi'), '~');
  const nome = os.userInfo().username; // "C:\Users\Fulano" escrito de outro jeito
  return t.replace(new RegExp(`((?:Users|home)[\\\\/]+)${escapar(nome)}`, 'gi'), '$1[usuário]');
}
const fim = (arq, n = 60) => { try { return fs.readFileSync(arq, 'utf8').replace(/^\uFEFF/, '').trimEnd().split(/\r?\n/).slice(-n).map((l) => l.slice(0, 400)).join('\n') || '(vazio)'; } catch { return '(não existe)'; } };
const versao = (prog, args, claude) => new Promise((ok) => {
  const f = (e, out, err) => ok(e ? 'não encontrado (' + (e.code || e.message).toString().slice(0, 60) + ')' : String(out || err).trim().split('\n')[0]);
  try { claude ? executarClaude(args, { timeout: 15000 }, f) : execFile(prog, args, { timeout: 8000, windowsHide: true }, f); } catch (e) { ok('erro: ' + e.message); }
});

export async function relatorio(navegador = '') {
  const [claude, git, python, ffmpeg, cred] = await Promise.all([versao('', ['--version'], true), versao('git', ['--version']), versao(WIN ? 'python' : 'python3', ['--version']), versao('ffmpeg', ['-version']), credencialClaude()]);
  const p = resolver(), o = (() => { try { return offline.situacao(); } catch (e) { return { erro: e.message }; } })();
  let v = {}; try { v = JSON.parse(fs.readFileSync(path.join(APP, 'versao.json'), 'utf8')); } catch {}
  let nav = false; try { await import('./ferramentas/pesquisa-navegador.mjs'); nav = true; } catch {}
  const t = [
    '🩺 RELATÓRIO DA CLAUDETE — ' + new Date().toLocaleString('pt-BR'),
    `Claudete ${v.versao || '?'} · ${os.type()} ${os.release()} ${process.arch} · ${Math.round(os.totalmem() / 1e9)} GB de memória · ${os.cpus()[0]?.model || ''}`,
    `Navegador: ${String(navegador).slice(0, 200)}`,
    `Node ${process.version} · Claude Code: ${claude} · ${git} · Python: ${python} · ffmpeg: ${ffmpeg.slice(0, 40)}`,
    `Login normal: ${cred?.accessToken ? 'sim' : 'não'} · token de 1 ano: ${lerTokenReserva() ? 'sim' : 'não'} · chaves: ${SERVICOS.filter((s) => process.env[s.env]).map((s) => s.nome).join(', ') || 'nenhuma'}`,
    `Pasta: ${p.workdir || 'não escolhida'} (${p.pronta ? 'pronta' : p.motivo}) · programa em ${APP}`,
    `Pesquisa com navegador: ${nav ? 'sim' : 'não'} · sem internet: ${o.pronto ? 'pronto' : `falta ${((o.falta || 0) / 1e9).toFixed(1)} GB`}${o.baixando ? ' (baixando: ' + o.texto + ')' : ''}${o.erro ? ' · erro: ' + o.erro : ''}${o.pasta ? ' · partes: ' + ['motor', 'python', 'voz', 'ouvir', 'modelo'].filter((x) => offline.tem(x)).join(', ') : ''}`,
    '', '--- registro ---', fim(path.join(APP, 'data', 'servidor.log')),
    '', '--- erros ---', fim(path.join(APP, 'data', 'servidor-erros.log'), 30),
    '', '--- instalação ---', fim(path.join(CONFIG_DIR, 'instalacao.log')),
    ...(WIN ? ['', '--- ícone na barra ---', fim(path.join(APP, 'data', 'icone-barra.log'), 5)] : []),
  ];
  return limpar(t.join('\n'));
}
