// Cadastro dos canais do YouTube e trava do Opera. Os dados ficam FORA do app (pasta de configuração), nunca no GitHub.
//   youtube-canais.json  { padrao: '@arroba', canais: [{ nome, arroba, id, foto, pasta, playlist, tags: [] }] }
//   youtube-metricas.json { '@arroba': { quando, videos: { id: { views, ficaram, assistido, duracao…, quando } } } }
//   youtube-listas.json  { '@arroba': { quando, videos: [{ id, titulo, vis, data, tipo }] } }   ← o que está de verdade no canal
import fs from 'node:fs';
import path from 'node:path';
import { CONFIG_DIR } from '../sistema.mjs';

const ARQ = path.join(CONFIG_DIR, 'youtube-canais.json'), LISTAS = path.join(CONFIG_DIR, 'youtube-listas.json'), METRICAS = path.join(CONFIG_DIR, 'youtube-metricas.json'), TRAVA = path.join(CONFIG_DIR, 'youtube-em-uso.json');
const ler = (f, p) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return p; } };
const gravar = (f, o) => { fs.mkdirSync(CONFIG_DIR, { recursive: true }); fs.writeFileSync(f + '.novo', JSON.stringify(o, null, 2)); fs.renameSync(f + '.novo', f); };

export const lerCadastro = () => ({ padrao: '', canais: [], ...ler(ARQ, {}) });
export const gravarCadastro = (c) => gravar(ARQ, c);
export const lerListas = () => ler(LISTAS, {});
export const gravarLista = (arroba, videos) => gravar(LISTAS, { ...lerListas(), [arroba]: { quando: Date.now(), videos } });
// marca como publicados só estes vídeos, sem mexer no resto nem na hora da última conferência
export function marcarPublicados(arroba, ids) {
  const l = lerListas(); if (!l[arroba]) return;
  for (const v of l[arroba].videos) if (ids.includes(v.id)) { v.vis = 'Público'; v.data = v.data.replace(/Programado/i, 'Publicado'); }
  gravar(LISTAS, l);
}
export const lerMetricas = () => ler(METRICAS, {});
export const gravarMetricas = (arroba, novos) => { const m = lerMetricas(); gravar(METRICAS, { ...m, [arroba]: { quando: Date.now(), videos: { ...m[arroba]?.videos, ...novos } } }); };
// "24 de dez. de 2026 Programado" → 0h desse dia (em ms); null se não der para ler
export function dataDoVideo(t) {
  const m = /(\d{1,2}) de (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)[a-zç]*\.? de (\d{4})/i.exec(String(t || ''));
  return m ? new Date(+m[3], ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'].indexOf(m[2].toLowerCase()), +m[1]).getTime() : null;
}
export const canalPadrao = () => lerCadastro().padrao;

// 🔒 só um programa por vez no Opera: trocar de canal no meio de um envio derrubaria o envio
export function emUso() {
  const t = ler(TRAVA, null);
  if (!t || t.pid === process.pid) return null;
  try { process.kill(t.pid, 0); return t; } catch (e) { return e.code === 'EPERM' ? t : null; } // o programa já fechou: trava velha
}
export function travar(fazendo) {
  const t = emUso();
  if (t) throw new Error(`o Opera da Claudete está ocupado (${t.fazendo}); espere terminar`);
  gravar(TRAVA, { pid: process.pid, fazendo, desde: Date.now() });
  process.on('exit', () => { try { if (ler(TRAVA, {}).pid === process.pid) fs.unlinkSync(TRAVA); } catch {} });
}
