// 🔒 Chaves que viajam trancadas dentro do instalador pessoal (AES-256-GCM; a senha sai de um código digitado uma vez só).
// O instalador deixa o arquivo na pasta de configuração; ao digitar o código, as chaves vão para o lugar de sempre
// (chaves.json), o token do Claude vai para o cofre do sistema e o arquivo trancado é apagado.
// Na versão de todo mundo esse arquivo não existe, então nada disto aparece.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { CONFIG_DIR, COFRE, guardarToken } from './sistema.mjs';
import { juntarChaves } from './chaves.mjs';

const ARQ = path.join(CONFIG_DIR, 'chaves-trancadas.json');
export const temTrancadas = () => fs.existsSync(ARQ);
const LETRAS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; // sem as que se confundem (0/O, 1/I/L)
export const novoCodigo = () => Array.from({ length: 12 }, (_, i) => (i && i % 4 === 0 ? '-' : '') + LETRAS[crypto.randomInt(LETRAS.length)]).join('');
const senha = (codigo, sal) => crypto.scryptSync(String(codigo).toUpperCase().replace(/[^A-Z0-9]/g, ''), sal, 32, { N: 2 ** 15, r: 8, p: 1, maxmem: 64 * 1024 * 1024 });

export function trancar(dados, codigo) {
  const sal = crypto.randomBytes(16), iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', senha(codigo, sal), iv);
  const d = Buffer.concat([c.update(JSON.stringify(dados), 'utf8'), c.final()]);
  return JSON.stringify({ v: 1, sal: sal.toString('base64'), iv: iv.toString('base64'), selo: c.getAuthTag().toString('base64'), dados: d.toString('base64') });
}
export function destrancar(texto, codigo) { // código errado → dá erro
  const o = JSON.parse(texto), b = (k) => Buffer.from(o[k], 'base64');
  const c = crypto.createDecipheriv('aes-256-gcm', senha(codigo, b('sal')), b('iv')); c.setAuthTag(b('selo'));
  return JSON.parse(Buffer.concat([c.update(b('dados')), c.final()]).toString('utf8'));
}

export async function rotaTrancadas(req, res, json, corpo) {
  if (req.method === 'GET') return json(res, 200, { tem: temTrancadas() });
  if (req.method !== 'POST') return json(res, 404, { erro: 'rota desconhecida' });
  if (!temTrancadas()) return json(res, 400, { erro: 'não há chaves esperando neste computador' });
  let d;
  try { d = destrancar(fs.readFileSync(ARQ, 'utf8'), (await corpo(req)).codigo); }
  catch { return json(res, 400, { erro: 'Código errado. Confira letra por letra e tente de novo.' }); }
  try { if (d.token) guardarToken(d.token); }
  catch (e) { return json(res, 500, { erro: `Não consegui guardar o login no ${COFRE}: ` + String(e.message).replaceAll(d.token, '…').slice(0, 200) }); }
  juntarChaves(d.chaves || {});
  if (d.github) fs.writeFileSync(path.join(CONFIG_DIR, 'github-leitura'), d.github, { mode: 0o600 }); // só lê as atualizações (atualizar.mjs)
  fs.rmSync(ARQ, { force: true });
  return json(res, 200, { ok: true, chaves: Object.keys(d.chaves || {}).length, token: !!d.token });
}
