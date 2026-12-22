// Uso da assinatura Claude (os mesmos números do /usage do Claude Code e de claude.ai → Settings → Usage)
// + um resumo do que a Claudete gastou (valor equivalente em API, só para referência — a assinatura não cobra por mensagem).
// O token de login é lido do cofre do sistema só no servidor e NUNCA vai para o navegador.
import fs from 'node:fs';
import path from 'node:path';
import { credencialClaude, WIN } from './sistema.mjs';
import { lerTokenReserva } from './login.mjs';

const ROTULOS = {
  five_hour: ['Sessão atual (janela de 5 horas)', 'sessao'],
  seven_day: ['Semana — todos os modelos', 'semana'],
  seven_day_opus: ['Semana — só Opus', 'semana'],
  seven_day_sonnet: ['Semana — só Sonnet', 'semana'],
  seven_day_oauth_apps: ['Semana — apps conectados', 'semana'],
  seven_day_cowork: ['Semana — Cowork', 'semana'],
};
const PLANOS = { max: 'Max', pro: 'Pro', team: 'Team', enterprise: 'Enterprise', free: 'Grátis' };

let cache = { quando: 0, dados: null };

async function usoOficial() {
  if (Date.now() - cache.quando < 25000 && cache.dados) return cache.dados; // no máximo 1 consulta a cada 25 s
  const c = await credencialClaude();
  if (!c?.accessToken && lerTokenReserva()) return { erro: 'Este computador usa o token de 1 ano, que não mostra a porcentagem. Para ver o uso da assinatura, abra claude.ai → Settings → Usage.' };
  if (!c?.accessToken) return { erro: `Não achei o login do Claude Code neste ${WIN ? 'computador' : 'Mac'}. Abra 🔐 Login na barra da esquerda e entre na sua conta.` };
  const plano = `${PLANOS[c.subscriptionType] || c.subscriptionType || '?'}${/20x/.test(c.rateLimitTier || '') ? ' 20x' : /5x/.test(c.rateLimitTier || '') ? ' 5x' : ''}`;
  const r = await fetch('https://api.anthropic.com/api/oauth/usage', { headers: { Authorization: 'Bearer ' + c.accessToken, 'anthropic-beta': 'oauth-2025-04-20' }, signal: AbortSignal.timeout(15000) });
  if (r.status === 401) return { plano, erro: 'O login venceu agora há pouco. Ele se renova sozinho na próxima mensagem que você mandar na Claudete.' };
  if (!r.ok) return { plano, erro: `O site do Claude respondeu ${r.status}. Tento de novo em instantes.` };
  const j = await r.json();
  const limites = Object.entries(ROTULOS).filter(([k]) => j[k] && typeof j[k].utilization === 'number')
    .map(([k, [rotulo, tipo]]) => ({ id: k, rotulo, tipo, pct: j[k].utilization_precise ?? j[k].utilization, renova: j[k].resets_at }));
  if (j.extra_usage?.is_enabled) limites.push({ id: 'extra', rotulo: 'Uso extra (pago à parte)', tipo: 'extra', pct: j.extra_usage.utilization ?? 0,
    usado: j.extra_usage.used_credits, limite: j.extra_usage.monthly_limit });
  const dados = { plano, limites, semSessao: !j.five_hour, atualizado: new Date().toISOString() };
  cache = { quando: Date.now(), dados };
  return dados;
}

function usoClaudete(dirConversas) {
  const agora = Date.now(), dia = new Date(); dia.setHours(0, 0, 0, 0);
  const r = { hoje: { msgs: 0, custo: 0 }, semana: { msgs: 0, custo: 0 } };
  let arqs = []; try { arqs = fs.readdirSync(dirConversas).filter((f) => f.endsWith('.json')); } catch {}
  for (const f of arqs) {
    let c; try { c = JSON.parse(fs.readFileSync(path.join(dirConversas, f), 'utf8')); } catch { continue; }
    let anterior = 0; // o "custo" de cada resposta é o acumulado da conversa: vale a diferença para a anterior
    for (const m of c.mensagens || []) {
      if (m.papel === 'usuario' || !m.inicio) continue;
      let custo = 0;
      if (typeof m.custo === 'number') { custo = m.custo >= anterior ? m.custo - anterior : m.custo; anterior = m.custo; }
      if (agora - m.inicio < 7 * 864e5) { r.semana.msgs++; r.semana.custo += custo; }
      if (m.inicio >= dia.getTime()) { r.hoje.msgs++; r.hoje.custo += custo; }
    }
  }
  return r;
}

export async function rotaUso(req, res, json, dirConversas) {
  let oficial;
  try { oficial = await usoOficial(); } catch (e) { oficial = { erro: 'Sem conexão com o site do Claude agora (' + e.message + ').' }; }
  return json(res, 200, { ...oficial, claudete: usoClaudete(dirConversas) });
}
