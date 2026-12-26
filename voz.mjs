// Comandos de voz que precisam de inteligência (acentuação, ortografia, "reescreve o texto…"):
// roda o Claude Code com um modelo rápido só para editar o texto da caixa, sem ferramentas.
import { ambienteClaude, rodarClaude, encerrar } from './sistema.mjs';
import { tokenSemLogin } from './login.mjs';
import { perguntarReserva } from './reserva.mjs';
import os from 'node:os';

const lerCorpo = (req) => new Promise((ok) => { let b = ''; req.on('data', (d) => (b += d)); req.on('end', () => { try { ok(b ? JSON.parse(b) : {}); } catch { ok({}); } }); });

// Mensagem ditada, corrigida sozinha antes de enviar
const PEDIDO_ENVIO = 'corrija acentuação, ortografia, concordância e pontuação; ponha minúscula onde a maiúscula caiu no meio da frase; separe palavras grudadas; '
  + 'tire palavras repetidas sem querer pelo ditado ("falo falo falo" vira "falo"). NUNCA troque uma palavra por outra, mesmo que ela pareça errada ou sem sentido. Conserve as palavras, a ordem, o tom informal, os nomes próprios (Claudete, Claude, Remotion…), os links e os caminhos de arquivo';
const palavrasDe = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
function parecidas(a, b) { // até 40% das letras diferentes: "conversaçao" e "conversação", "quere" e "querem"
  if (a.slice(0, 3) === b.slice(0, 3)) return true;
  let v = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) { const n = [i]; for (let j = 1; j <= b.length; j++) n[j] = Math.min(v[j] + 1, n[j - 1] + 1, v[j - 1] + (a[i - 1] !== b[j - 1])); v = n; }
  return v[b.length] <= Math.max(a.length, b.length) * 0.4;
}
// trava: se o corretor respondeu ao texto, resumiu ou inventou, a correção é descartada
export function pareceMesmoTexto(antes, depois) {
  const a = palavrasDe(antes), d = palavrasDe(depois), tem = new Set(a), sobrou = new Set(d), unicas = [...tem];
  if (!a.length || !d.length || d.length > a.length * 1.3 + 3) return false;
  const colado = a.join('');
  const novas = d.filter((p) => !tem.has(p) && !(p.length > 2 && colado.includes(p))).length, sumiram = unicas.filter((p) => !sobrou.has(p)).length;
  // palavra nova sem nenhuma parecida no que foi dito = o corretor trocou o que a pessoa falou, e não só a escrita
  const trocadas = d.filter((p) => p.length > 3 && !tem.has(p) && !colado.includes(p) && !unicas.some((o) => parecidas(o, p))).length;
  if (trocadas > Math.floor(a.length / 60)) return false;
  return novas <= Math.max(2, d.length * 0.25) && sumiram <= Math.max(2, unicas.length * 0.3);
}

const limpar = (t) => t.replace(/^\s*```\w*\n?|\n?```\s*$/g, '').replace(/<\/?texto>/g, '').trim();
// Claude primeiro; se ele cair (login, limite, sem internet), o cérebro reserva grátis corrige no tempo que sobrar
export async function corrigir(texto, pedido, claudeBin = 'claude', prazo = 60000, reserva = perguntarReserva) {
  const prompt = [
    'Você edita um texto que foi ditado por voz, em português do Brasil.',
    `Aplique SOMENTE este pedido ao texto: "${pedido}"`,
    'Regras: não responda ao conteúdo do texto, não acrescente nada, não resuma e não mude o que o pedido não manda mudar.',
    'Mantenha as quebras de linha. Devolva APENAS o texto final, sem aspas, sem comentários e sem as marcas <texto>.',
    '', '<texto>', texto, '</texto>',
  ].join('\n');
  const t0 = Date.now(), env = ambienteClaude(await tokenSemLogin());
  const peloClaude = () => new Promise((ok, falha) => {
    const proc = rodarClaude(['-p', '--model', 'haiku', '--output-format', 'text', '--max-turns', '1'], { cwd: os.tmpdir(), env }, claudeBin);
    let out = '', err = '';
    const limite = setTimeout(() => { encerrar(proc); falha(new Error('demorou demais')); }, prazo);
    proc.stdout.on('data', (d) => (out += d)); proc.stderr.on('data', (d) => (err += d));
    proc.on('error', (e) => { clearTimeout(limite); falha(e); });
    proc.on('close', (code) => {
      clearTimeout(limite);
      const t = limpar(out);
      if (code !== 0 || !t) return falha(new Error((err || out || `código ${code}`).trim().slice(-300)));
      ok(t);
    });
    proc.stdin.on('error', () => {}); // o Claude pode fechar antes de ler
    proc.stdin.end(prompt);
  });
  try { return await peloClaude(); }
  catch (erro) {
    const resta = prazo - (Date.now() - t0);
    if (resta < 2000) throw erro;
    const t = limpar(await reserva(prompt, resta).catch(() => ''));
    if (!t) throw erro;
    return t;
  }
}

export async function rotaVoz(req, res, p, json, claudeBin) {
  if (p === '/api/voz/corrigir' && req.method === 'POST') {
    const b = await lerCorpo(req);
    const texto = String(b.texto || ''), pedido = b.envio ? PEDIDO_ENVIO : String(b.pedido || '').slice(0, 500);
    if (!texto.trim() || !pedido.trim()) return json(res, 400, { erro: 'texto ou pedido vazio' });
    try {
      const novo = await corrigir(texto, pedido, claudeBin, b.envio ? 15000 : undefined);
      if (b.envio && !pareceMesmoTexto(texto, novo)) return json(res, 422, { erro: 'a correção mudou demais o texto' });
      return json(res, 200, { texto: novo });
    }
    catch (e) { return json(res, 500, { erro: e.message }); }
  }
  return json(res, 404, { erro: 'comando de voz desconhecido' });
}
// vigia testado em 19/12 16:10
