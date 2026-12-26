// 🔴 Lives: o que o painel (lives.mjs) e o motor (motor.mjs) usam juntos.
//   lives.json         o que a pessoa configurou (só o painel grava). Tem as chaves de transmissão: modo 600, fora do app e do GitHub.
//   lives-estado.json  o que está acontecendo agora (só o motor grava)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { CONFIG_DIR } from '../sistema.mjs';

const ARQ = path.join(CONFIG_DIR, 'lives.json'), ESTADO = path.join(CONFIG_DIR, 'lives-estado.json');
export const LOG = path.join(CONFIG_DIR, 'lives.log');
export const YOUTUBE = 'rtmps://a.rtmps.youtube.com:443/live2';
// vídeo em Mbps (o YouTube pede no mínimo 5 em 1080p30 e recomenda 14)
export const QUALIDADES = { leve: { nome: 'Leve', mbps: 6 }, boa: { nome: 'Boa', mbps: 10 }, maxima: { nome: 'Máxima', mbps: 14 } };
const RECEITA = 1; // mudou o jeito de preparar? some 1, e os vídeos são preparados de novo

const ler = (f, p) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return p; } };
function gravar(f, o) {
  fs.mkdirSync(CONFIG_DIR, { recursive: true });
  fs.writeFileSync(f + '.novo', JSON.stringify(o, null, 2), { mode: 0o600 }); fs.renameSync(f + '.novo', f);
}
export function lerLives() {
  if (!fs.existsSync(ARQ)) return [];
  return JSON.parse(fs.readFileSync(ARQ, 'utf8')).lives || []; // arquivo estragado: dá erro em vez de fingir que não há lives
}
export const gravarLives = (lives) => gravar(ARQ, { lives });
export const lerEstado = () => ler(ESTADO, { quando: 0, lives: {} });
export const gravarEstado = (e) => gravar(ESTADO, e);
export const motorVivo = (e = lerEstado()) => Date.now() - e.quando < 10000;

// onde fica a cópia pronta para transmitir: numa subpasta ao lado do vídeo. O nome muda se o vídeo ou a qualidade mudar.
export function copiaPronta(l) {
  const st = fs.statSync(l.video);
  const marca = crypto.createHash('sha256').update([path.basename(l.video), st.size, Math.round(st.mtimeMs), l.qualidade, RECEITA].join('|')).digest('hex').slice(0, 8);
  return path.join(path.dirname(l.video), 'pronto para live', `${path.parse(l.video).name} [${l.qualidade} ${marca}].mp4`);
}
