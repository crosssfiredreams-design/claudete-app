// ⏳ Fila do chat: mensagem mandada enquanto a Claudete ainda trabalhava NAQUELE chat. Sai sozinha, na ordem, assim que ele termina.
// 📡 E o trabalho que a queda da internet cortou no meio: continua de onde parou quando ela volta (`retomar`).
// É só isso: ideia "para depois" não passa por aqui, fica na memória (memoria-papo.mjs) e só anda quando a pessoa escolhe.
// Fica num arquivo junto das conversas porque o servidor pode religar entre uma mensagem e outra.
import fs from 'node:fs';
import path from 'node:path';

const A_CADA = 1500, VELHA = 10 * 60e3, MAX = 30;
let ARQ = null, c = null, relogio = null, andando = false, vistas = 0, olhei = 0;
const VEZES = 10, CALMA = Number(process.env.CLAUDETE_TESTE_REDE) || 8000; // a internet costuma voltar piscando: confere duas vezes antes de continuar
const ler = () => { try { return JSON.parse(fs.readFileSync(ARQ, 'utf8')); } catch (e) { if (e.code !== 'ENOENT') { try { fs.renameSync(ARQ, ARQ + '.estragada'); } catch {} } return []; } };
const gravar = (l) => { fs.writeFileSync(ARQ + '.novo', JSON.stringify(l, null, 1)); fs.renameSync(ARQ + '.novo', ARQ); };
export const temFila = () => !!ARQ && ler().some((t) => !t.parada && !t.retomar);
// caiu no meio: guarda para continuar. Devolve false se já tentou demais
export function retomarDepois({ conv, modo, modelo, vezes = 0 }) {
  const l = ler(); if (!ARQ || vezes >= VEZES) return false; if (l.some((t) => t.conv === conv && t.retomar)) return true;
  gravar([{ id: 'f' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), conv, modo, modelo, retomar: true, vezes: vezes + 1, depois: Date.now() + vezes * 3 * CALMA, texto: 'A internet voltou: continue de onde parou.' }, ...l]); vistas = 0; return true;
}

// ctx: { ler, rodando, mandar, online }
export function iniciarFila(ctx, dir) {
  c = ctx; ARQ = path.join(dir, 'fila.lista'); const l = ler();
  // a Claudete ficou fechada: a mensagem é de outra hora, então espera a pessoa decidir em vez de sair sozinha
  if (l.length && Date.now() - fs.statSync(ARQ).mtimeMs > VELHA) gravar(l.map((t) => ({ ...t, parada: true })));
  clearInterval(relogio); relogio = setInterval(() => { if (andando) return; andando = true; andar().catch((e) => console.log('[fila]', e.message)).finally(() => (andando = false)); }, A_CADA); relogio.unref();
}
async function andar() {
  if (!ler().some((t) => !t.parada)) return;
  if (ler().some((t) => t.retomar && !t.parada) && Date.now() - olhei >= CALMA / 2) { const tem = await c.online(); olhei = Date.now(); vistas = tem ? vistas + 1 : 0; }
  const l = ler(); // relê: a pessoa pode ter tirado algo enquanto a internet era conferida
  const vistos = new Set(), saem = l.filter((t) => { if (t.parada || vistos.has(t.conv) || (t.retomar && (vistas < 2 || t.depois > Date.now()))) return false; vistos.add(t.conv); return !c.rodando.has(t.conv); }); // uma por chat, a mais antiga
  if (!saem.length) { const agora = new Date(); return fs.utimesSync(ARQ, agora, agora); } // marca que o app continua aberto
  gravar(l.filter((t) => !saem.includes(t)));
  for (const t of saem) {
    const conv = c.ler(t.conv); if (!conv) continue; // o chat foi apagado
    const res = { writableEnded: false, write() {}, end() { this.writableEnded = true; }, on() {} }; // ninguém está com a conexão aberta: a tela acompanha pela conversa
    Promise.resolve(c.mandar(conv, t, res)).catch((e) => console.log('[fila]', e.message));
  }
}

// ---------- rotas: GET /api/fila · POST /api/fila · POST /api/fila/<id>/(tirar|agora) ----------
export async function rotaFila(req, res, p, json, corpo) {
  if (p === '/api/fila' && req.method === 'GET') return json(res, 200, { fila: ler().map(({ id, conv, texto, parada, retomar }) => ({ id, conv, retomar, parada: !!parada, titulo: texto.replace(/\s+/g, ' ').slice(0, 200) })) });
  if (req.method !== 'POST') return json(res, 404, { erro: 'rota da fila desconhecida' });
  if (p === '/api/fila') {
    const b = await corpo(req), texto = String(b.texto || '').trim(), conv = String(b.conv || ''), l = ler();
    if (!c?.ler(conv)) return json(res, 404, { erro: 'conversa não encontrada' });
    if (!texto) return json(res, 400, { erro: 'texto vazio' }); if (l.length >= MAX) return json(res, 400, { erro: 'a fila está cheia' });
    const t = { id: 'f' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), conv, texto, modo: b.modo, modelo: b.modelo }; gravar([...l, t]); return json(res, 200, { id: t.id });
  }
  const [, id, acao] = p.match(/^\/api\/fila\/(f[a-z0-9]+)\/(tirar|agora)$/) || [], l = ler(), t = l.find((x) => x.id === id); if (!t) return json(res, 200, { ok: false });
  if (acao === 'tirar') gravar(l.filter((x) => x !== t)); else { delete t.parada; gravar(l); }
  return json(res, 200, { ok: true });
}
