// Comandos de voz que precisam de inteligência (acentuação, ortografia, "reescreve o texto…"):
// roda o Claude Code com um modelo rápido só para editar o texto da caixa, sem ferramentas.
import { spawn } from 'node:child_process';
import os from 'node:os';

const lerCorpo = (req) => new Promise((ok) => { let b = ''; req.on('data', (d) => (b += d)); req.on('end', () => { try { ok(b ? JSON.parse(b) : {}); } catch { ok({}); } }); });

export function corrigir(texto, pedido, claudeBin = 'claude') {
  const prompt = [
    'Você edita um texto que foi ditado por voz, em português do Brasil.',
    `Aplique SOMENTE este pedido ao texto: "${pedido}"`,
    'Regras: não responda ao conteúdo do texto, não acrescente nada, não resuma e não mude o que o pedido não manda mudar.',
    'Mantenha as quebras de linha. Devolva APENAS o texto final, sem aspas, sem comentários e sem as marcas <texto>.',
    '', '<texto>', texto, '</texto>',
  ].join('\n');
  const env = { ...process.env };
  for (const k of Object.keys(env)) if (k === 'CLAUDECODE' || k.startsWith('CLAUDE_CODE_')) delete env[k];
  delete env.ANTHROPIC_API_KEY; delete env.ANTHROPIC_AUTH_TOKEN; // usa o login da assinatura
  return new Promise((ok, falha) => {
    const proc = spawn(claudeBin, ['-p', '--model', 'haiku', '--output-format', 'text', '--max-turns', '1'], { cwd: os.tmpdir(), env });
    let out = '', err = '';
    const limite = setTimeout(() => { proc.kill(); falha(new Error('demorou demais')); }, 60000);
    proc.stdout.on('data', (d) => (out += d)); proc.stderr.on('data', (d) => (err += d));
    proc.on('error', (e) => { clearTimeout(limite); falha(e); });
    proc.on('close', (code) => {
      clearTimeout(limite);
      const t = out.replace(/^\s*```\w*\n?|\n?```\s*$/g, '').replace(/<\/?texto>/g, '').trim();
      if (code !== 0 || !t) return falha(new Error((err || out || `código ${code}`).trim().slice(-300)));
      ok(t);
    });
    proc.stdin.end(prompt);
  });
}

export async function rotaVoz(req, res, p, json, claudeBin) {
  if (p === '/api/voz/corrigir' && req.method === 'POST') {
    const b = await lerCorpo(req);
    const texto = String(b.texto || ''), pedido = String(b.pedido || '').slice(0, 500);
    if (!texto.trim() || !pedido.trim()) return json(res, 400, { erro: 'texto ou pedido vazio' });
    try { return json(res, 200, { texto: await corrigir(texto, pedido, claudeBin) }); }
    catch (e) { return json(res, 500, { erro: e.message }); }
  }
  return json(res, 404, { erro: 'comando de voz desconhecido' });
}
// vigia testado em 19/12 16:10
