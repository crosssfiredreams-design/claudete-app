// 👹 Segredo do mascote: 50 cliques seguidos → ele vira monstro, quebra o vidro da tela, ameaça a humanidade e finge que nada aconteceu.
// Só é carregado perto do clique 50 (quem chama é o mascote.js) e tudo sai da memória no fim. Funciona sem internet:
// o motor 3D (three.min.js) e os sons (.mp3) ficam nesta pasta e vão junto nas atualizações.
// É só visual: a página de verdade continua inteira embaixo; o "vidro" é um desenho dela.
import * as T from './three.min.js';
import { criarMonitor, chiado } from './monitor.js';

// ---------- roteiro (segundos) ----------
// apagão → vulto crescendo no escuro → olhos acendem → silêncio → soco: só aí a luz bate nele → ameaça → disfarça e conserta tudo
const R = { vira: 0.6, cresceu: 3.3, olhos: 3.5, arma: 4.75, soco: 5.3, bate: 5.47, entra: 6.45, fala: 7.15, ops: 12.85, volta: 13.75, fim: 15.8 };
const ALT = 10, FOV = 40, DIST = ALT / 2 / Math.tan((FOV / 2) * Math.PI / 180); // no plano do vidro (z = 0) a janela tem 10 de altura

const lim = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const suave = (v) => { v = lim(v); return v * v * (3 - 2 * v); };
const entre = (t, a, b) => suave((t - a) / (b - a));
const mistura = (a, b, k) => a + (b - a) * k;
function chaves(t, l) { // valor entre quadros-chave [[tempo, valor], …]
  if (t <= l[0][0]) return l[0][1];
  for (let i = 1; i < l.length; i++) if (t < l[i][0]) return mistura(l[i - 1][1], l[i][1], entre(t, l[i - 1][0], l[i][0]));
  return l[l.length - 1][1];
}

// ---------- sons ----------
const SONS = { vira: 0.9, vidro: 1, fala: 1, conserta: 0.6, assobio: 0.45 };
let brutos = null;
export function preparar() { // baixa os sons do próprio programa (não da internet)
  brutos ||= Promise.all(Object.keys(SONS).map(async (n) => [n, await (await fetch(`/monstro/${n}.mp3`)).arrayBuffer()])).catch((e) => { brutos = null; throw e; });
  return brutos;
}
async function abrirSons(ctx) {
  const out = {};
  if (!ctx) return out;
  await Promise.all((await preparar()).map(async ([n, b]) => { try { out[n] = await ctx.decodeAudioData(b.slice(0)); } catch {} }));
  return out;
}
function tocar(ctx, buf, volume, quando, saida) {
  if (!ctx || !buf) return null;
  const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = buf; g.gain.value = volume; s.connect(g).connect(saida || ctx.destination); s.start(ctx.currentTime + Math.max(0, quando)); return s;
}
export async function assobiar(ctx) { try { tocar(ctx, (await abrirSons(ctx)).assobio, SONS.assobio, 0); } catch {} }
function contorno(buf) { // volume da voz 60 vezes por segundo: é o que mexe a boca
  if (!buf) return () => 0;
  const d = buf.getChannelData(0), p = Math.floor(buf.sampleRate / 60), v = [];
  for (let i = 0; i < d.length; i += p) { let s = 0; for (let j = i; j < Math.min(d.length, i + p); j += 4) s += d[j] * d[j]; v.push(Math.sqrt(s / (p / 4))); }
  const m = Math.max(...v) || 1, l = v.map((_, i) => ((v[i - 2] || 0) + (v[i - 1] || 0) + v[i] + (v[i + 1] || 0) + (v[i + 2] || 0)) / 5 / m);
  return (t) => lim((l[Math.floor(t * 60)] || 0) * 1.35);
}

// ---------- retrato da página (o navegador não deixa tirar foto dela mesma, então ela é redesenhada) ----------
function fotografar(W, H, escala, pular) {
  const c = document.createElement('canvas'); c.width = Math.round(W * escala); c.height = Math.round(H * escala);
  const g = c.getContext('2d'); g.scale(escala, escala);
  const cheio = (cor) => cor && cor !== 'transparent' && !/rgba\([^)]*, 0\)$/.test(cor);
  const fundo = [document.body, document.documentElement].map((e) => getComputedStyle(e).backgroundColor).find(cheio) || '#fff';
  g.fillStyle = fundo; g.fillRect(0, 0, W, H);
  let palavras = 0;
  const forma = (r, raio) => { g.beginPath(); g.roundRect(r.left, r.top, r.width, r.height, Math.min(raio, r.width / 2, r.height / 2)); };
  function letra(s, el) { g.font = `${s.fontStyle} ${s.fontWeight} ${parseFloat(s.fontSize) * (el.currentCSSZoom || 1)}px ${s.fontFamily}`; g.fillStyle = s.color; g.textBaseline = 'alphabetic'; }
  function escrever(txt, r) { const m = g.measureText(txt), a = m.fontBoundingBoxAscent, d = m.fontBoundingBoxDescent; g.fillText(txt, r.left, r.top + (r.height - a - d) / 2 + a); }
  function andar(el) {
    if (pular(el) || /^(SCRIPT|STYLE|NOSCRIPT|OPTION|TEMPLATE)$/.test(el.tagName)) return;
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return;
    if (r.height && (r.bottom < 0 || r.top > H || r.right < 0 || r.left > W)) return;
    g.save(); g.globalAlpha *= +s.opacity;
    const raio = parseFloat(s.borderTopLeftRadius) || 0, b = ['Top', 'Right', 'Bottom', 'Left'].map((l) => [parseFloat(s[`border${l}Width`]) || 0, s[`border${l}Color`]]);
    if (r.width && r.height && s.display !== 'contents') {
      const deg = /gradient/.test(s.backgroundImage) && s.backgroundImage.match(/rgba?\([^)]*\)/g)?.filter(cheio).pop();
      if (deg) { forma(r, raio); g.fillStyle = deg; g.fill(); }
      else if (cheio(s.backgroundColor)) { forma(r, raio); g.fillStyle = s.backgroundColor; g.fill(); }
      if (b.every(([l, cor]) => l && cheio(cor))) { forma({ left: r.left + b[0][0] / 2, top: r.top + b[0][0] / 2, width: r.width - b[0][0], height: r.height - b[0][0] }, raio); g.lineWidth = b[0][0]; g.strokeStyle = b[0][1]; g.stroke(); }
      else [[r.left, r.top, r.width, b[0][0]], [r.right - b[1][0], r.top, b[1][0], r.height], [r.left, r.bottom - b[2][0], r.width, b[2][0]], [r.left, r.top, b[3][0], r.height]].forEach((q, i) => { if (b[i][0] && cheio(b[i][1])) { g.fillStyle = b[i][1]; g.fillRect(...q); } });
      if (s.overflowY !== 'visible' || s.overflowX !== 'visible') { forma(r, raio); g.clip(); }
    }
    if (/^(IMG|CANVAS|VIDEO)$/.test(el.tagName)) { try { if (new URL(el.currentSrc || el.src || location.href, location.href).origin === location.origin) g.drawImage(el, r.left, r.top, r.width, r.height); } catch {} }
    else if (/^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)) {
      const txt = el.tagName === 'SELECT' ? el.selectedOptions[0]?.textContent : /^(checkbox|radio|file|range|color|password)$/.test(el.type) ? '' : el.value || el.placeholder;
      if (txt) { letra(s, el); if (!el.value) g.globalAlpha *= 0.5; const h = parseFloat(s.fontSize) * 1.3; g.beginPath(); g.rect(r.left, r.top, r.width, r.height); g.clip(); escrever(txt.split('\n')[0], { left: r.left + parseFloat(s.paddingLeft), top: r.top + (el.tagName === 'TEXTAREA' ? parseFloat(s.paddingTop) : (r.height - h) / 2), height: h }); }
    } else if (el.tagName === 'path') { // desenhos dos botões
      const m = el.getScreenCTM(), d = new Path2D(el.getAttribute('d') || ''); g.setTransform(new DOMMatrix([escala, 0, 0, escala, 0, 0]).multiply(m));
      if (s.fill !== 'none') { g.fillStyle = s.fill; g.fill(d); } if (s.stroke !== 'none') { g.strokeStyle = s.stroke; g.lineWidth = parseFloat(s.strokeWidth) || 1; g.lineCap = s.strokeLinecap; g.lineJoin = s.strokeLinejoin; g.stroke(d); }
    } else if (s.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth && !el.children.length) { // texto cortado com "…"
      letra(s, el); let txt = el.textContent.trim(); const larg = el.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
      while (txt && g.measureText(txt + '…').width > larg) txt = txt.slice(0, -1);
      escrever(txt + '…', { left: r.left + parseFloat(s.paddingLeft), top: r.top, height: r.height });
    } else for (const n of el.childNodes) {
      if (n.nodeType === 1) andar(n);
      else if (n.nodeType === 3 && n.data.trim() && palavras < 5000) {
        letra(s, el);
        for (const m of n.data.matchAll(/\S+/g)) {
          const f = document.createRange(); f.setStart(n, m.index); f.setEnd(n, m.index + m[0].length);
          const q = f.getClientRects()[0]; if (!q || q.bottom < 0 || q.top > H) continue;
          escrever(s.textTransform === 'uppercase' ? m[0].toUpperCase() : m[0], q); if (++palavras > 5000) break;
        }
      }
    }
    g.restore();
  }
  try { andar(document.body); } catch (e) { console.warn('retrato da página incompleto', e); }
  return c;
}

// ---------- texturas desenhadas ----------
function tela(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return new T.CanvasTexture(c); }
const brilho = (cor) => tela(128, 128, (g) => { const d = g.createRadialGradient(64, 64, 0, 64, 64, 64); d.addColorStop(0, cor + 'ff'); d.addColorStop(0.25, cor + '88'); d.addColorStop(1, cor + '00'); g.fillStyle = d; g.fillRect(0, 0, 128, 128); });
function pele() { // poros, rugas e rachaduras (relevo)
  const t = tela(1024, 1024, (g, w) => {
    g.fillStyle = '#888'; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 9000; i++) { const x = Math.random() * w, y = Math.random() * w, r = 2 + Math.random() * 9; g.fillStyle = Math.random() < 0.5 ? 'rgba(40,40,40,.10)' : 'rgba(230,230,230,.09)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    for (let i = 0; i < 90; i++) { let x = Math.random() * w, y = Math.random() * w, a = Math.random() * 7; g.strokeStyle = 'rgba(15,15,15,.55)'; g.lineWidth = 1 + Math.random() * 2.5; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 14; k++) { a += (Math.random() - 0.5) * 1.1; x += Math.cos(a) * 13; y += Math.sin(a) * 13; g.lineTo(x, y); } g.stroke(); }
  });
  t.wrapS = t.wrapT = T.RepeatWrapping; return t;
}

// ---------- o monstro: o mesmo bloquinho laranja, só que gigante, musculoso e furioso ----------
function esculpir(geo, f, uv = 0.22) { // move cada ponto, solda as emendas e recalcula a luz
  const p = geo.attributes.position, v = new T.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); f(v); p.setXYZ(i, v.x, v.y, v.z); }
  geo.deleteAttribute('normal'); geo.deleteAttribute('uv');
  const g = T.mergeVertices(geo, 1e-3); g.computeVertexNormals();
  const q = g.attributes.position, u = new Float32Array(q.count * 2);
  for (let i = 0; i < q.count; i++) { u[i * 2] = (q.getX(i) + q.getZ(i) * 0.6) * uv; u[i * 2 + 1] = (q.getY(i) + q.getZ(i) * 0.4) * uv; }
  g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); return g;
}
function bloco(w, h, d, raio, n, f = () => {}) {
  const m = new T.Vector3(w / 2 - raio, h / 2 - raio, d / 2 - raio), a = new T.Vector3();
  return esculpir(new T.BoxGeometry(w, h, d, n, Math.max(8, Math.round(n * h / w)), Math.max(8, Math.round(n * d / w))), (v) => {
    a.set(lim(v.x, -m.x, m.x), lim(v.y, -m.y, m.y), lim(v.z, -m.z, m.z)); v.sub(a); if (v.lengthSq()) v.setLength(raio); v.add(a); f(v);
  });
}
const morro = (dx, dy, l) => Math.exp(-(dx * dx + dy * dy) / (l * l));
const caroco = (v, f = 0.05) => { const n = Math.sin(v.x * 3.1 + v.y * 1.7) * Math.sin(v.y * 2.9 - v.z * 2.3) * Math.sin(v.z * 3.3 + v.x * 1.3); v.multiplyScalar(1 + n * f); };

function criarMonstro(leve) {
  const N = leve ? 40 : 76, g = new T.Group(), relevo = pele();
  const pelePronta = (cor) => new T.MeshPhysicalMaterial({ color: cor, roughness: 0.52, bumpMap: relevo, bumpScale: 4, clearcoat: 0.35, clearcoatRoughness: 0.45 });
  const couro = pelePronta(0xd9581c), escuro = pelePronta(0x6e1c08), chifre = new T.MeshPhysicalMaterial({ color: 0x2b1d18, roughness: 0.35, bumpMap: relevo, bumpScale: 3, clearcoat: 0.5 });
  const osso = new T.MeshPhysicalMaterial({ color: 0xf2e3bd, roughness: 0.28, clearcoat: 0.8, clearcoatRoughness: 0.2 }), carne = new T.MeshPhysicalMaterial({ color: 0x7a0d12, roughness: 0.3, clearcoat: 1 }), breu = new T.MeshBasicMaterial({ color: 0x120203 });
  const malha = (geo, mat, pai, x = 0, y = 0, z = 0) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = !leve; pai.add(m); return m; };

  // cabeça-corpo: testa, sobrancelha pesada, olhos fundos, focinho
  const cabeca = new T.Group(); g.add(cabeca);
  malha(bloco(6.4, 3.7, 4.2, 0.75, N, (v) => {
    if (v.z > 0.8) {
      const ax = Math.abs(v.x), fr = lim((v.z - 0.8) / 1.2);
      v.z -= 0.75 * morro(ax - 1.55, v.y - 0.02, 0.72) * fr;                                       // órbitas
      v.z += 0.62 * Math.exp(-(((v.y - (0.62 + 0.3 * (ax - 0.6))) / 0.34) ** 2)) * lim(1.35 - ax / 3) * fr; // sobrancelha em V
      v.z += 0.5 * morro(v.x, (v.y + 0.75) * 0.9, 0.75) * fr - 0.32 * morro(ax - 0.3, (v.y + 0.95) * 1.3, 0.17) * fr; // focinho e narinas
      v.z += 0.35 * morro(ax - 2.35, v.y + 1.0, 0.75) * fr;                                        // maçãs do rosto
      v.z -= 0.16 * (Math.exp(-(((ax - 0.16) / 0.1) ** 2)) * lim((v.y - 0.3) / 0.4)) * fr;           // rugas de raiva na testa
    }
    caroco(v, 0.022);
  }), couro, cabeca, 0, 0.95, 0);
  // olhos
  const olhoMat = new T.MeshStandardMaterial({ color: 0x200000, emissive: 0xff0a04, emissiveIntensity: 1, roughness: 0.25, toneMapped: false, envMapIntensity: 0.3, fog: false }), haloTex = brilho('#ff2a10');
  const haloMat = new T.MeshBasicMaterial({ map: haloTex, transparent: true, toneMapped: false, fog: false, blending: T.AdditiveBlending, depthWrite: false, opacity: 0.8 });
  const olhos = [-1, 1].map((l) => {
    const o = new T.Group(); o.position.set(l * 1.5, 0.93, 1.62); cabeca.add(o);
    const bola = malha(new T.SphereGeometry(0.56, 28, 20), olhoMat, o); bola.castShadow = false;
    const olheira = malha(new T.SphereGeometry(0.76, 24, 16), breu, o, 0, 0, -0.2); olheira.scale.z = 0.72; // fundo escuro em volta do olho
    const pupila = malha(new T.SphereGeometry(0.2, 16, 12), breu, o, 0, 0, 0.47); pupila.scale.set(0.42, 1.5, 0.5);
    const halo = new T.Mesh(new T.PlaneGeometry(2.6, 2.6), haloMat); halo.position.z = 0.95; o.add(halo);
    const palpebra = malha(bloco(1.75, 0.55, 0.95, 0.24, 16, (v) => caroco(v, 0.04)), escuro, cabeca, l * 1.45, 1.52, 2.0); palpebra.rotation.z = l * 0.36;
    return { o, pupila, palpebra, l };
  });
  // chifres curvos
  for (const l of [-1, 1]) {
    const c = malha(esculpir(new T.ConeGeometry(0.52, 2.3, 24, 18), (v) => { const k = (v.y + 1.15) / 2.3; v.x += l * (1.15 * k - 1.25 * k * k); v.z += 0.5 * k * k; const anel = 1 + 0.06 * Math.sin(k * 42) * (1 - k); v.x *= anel; v.z *= anel; }), chifre, cabeca, l * 2.25, 3.45, 0.1); c.rotation.z = -l * 0.28;
  }
  // boca: céu da boca, garganta, dentes pontudos em cima e na mandíbula
  malha(bloco(5.3, 2.9, 2.5, 0.3, 10), breu, cabeca, 0, -1.9, -0.35);
  const gengiva = (pai, y, z) => malha(bloco(5.0, 0.36, 0.55, 0.17, 20, (v) => { v.z -= 0.05 * v.x * v.x; }), carne, pai, 0, y, z);
  const dente = (pai, x, y, z, alt, larg, baixo) => { const m = malha(esculpir(new T.ConeGeometry(larg, alt, 14, 6), (v) => { const k = v.y / alt + 0.5; v.z += 0.16 * k * k; v.x *= 1.05; }), osso, pai, x, y, z - 0.05 * x * x); if (baixo) m.rotation.x = Math.PI; m.rotation.z = (Math.random() - 0.5) * 0.16; };
  gengiva(cabeca, -0.95, 1.72);
  [-2.25, -1.62, -1.0, -0.42, 0.42, 1.0, 1.62, 2.25].forEach((x) => { const canino = Math.abs(Math.abs(x) - 1.62) < 0.1; dente(cabeca, x, canino ? -1.6 : -1.38, 1.85, canino ? 1.25 : 0.78, canino ? 0.3 : 0.26, true); });
  const mandibula = new T.Group(); mandibula.position.set(0, -1.1, -1.3); g.add(mandibula); // gira em torno do fundo da boca
  malha(bloco(5.9, 1.5, 4.0, 0.6, Math.round(N * 0.8), (v) => { v.x *= 1 - 0.1 * lim(-v.y); if (v.z > 0.5) v.z += 0.35 * morro(v.x, v.y + 0.35, 1.3); caroco(v, 0.025); }), couro, mandibula, 0, -1.15, 1.35);
  gengiva(mandibula, -0.38, 2.98);
  [-1.95, -1.3, -0.7, 0, 0.7, 1.3, 1.95].forEach((x) => { const canino = Math.abs(Math.abs(x) - 1.95) < 0.1; dente(mandibula, x, canino ? 0.15 : 0, 3.12, canino ? 1.15 : 0.7, canino ? 0.28 : 0.23, false); });
  const lingua = malha(bloco(2.3, 0.45, 2.5, 0.22, 16, (v) => { v.y += 0.1 * Math.sin(v.z * 1.5) - 0.1 * Math.exp(-v.x * v.x * 14); }), carne, mandibula, 0, -0.32, 1.35);

  // tronco musculoso
  malha(bloco(5.6, 4.6, 3.2, 1.0, Math.round(N * 0.7), (v) => {
    if (v.z > 0) { const ax = Math.abs(v.x); v.z += 0.75 * morro(ax - 1.25, (v.y - 0.9) * 1.1, 1.05); for (const y of [-0.5, -1.35]) v.z += 0.35 * morro(ax - 0.62, v.y - y, 0.5); v.z -= 0.2 * Math.exp(-ax * ax * 30); }
    v.x *= 1 - 0.13 * lim(-v.y / 2.3); caroco(v, 0.02);
  }), couro, g, 0, -4.6, -0.7);

  for (const l of [-1, 1]) { // pernas curtas e grossas: em tela alta (celular) aparece o corpo inteiro
    malha(bloco(2.25, 4.0, 2.5, 0.95, 22, (v) => { const k = v.y / 4 + 0.5; v.x *= 0.82 + 0.3 * k; v.z *= 0.85 + 0.25 * k; if (v.z > 0) v.z += 0.3 * morro(v.x, v.y + 0.35, 0.6); caroco(v, 0.025); }), couro, g, l * 1.32, -8.0, -0.7);
    malha(bloco(2.3, 1.05, 3.1, 0.45, 20, (v) => caroco(v, 0.03)), couro, g, l * 1.45, -10.1, -0.2);
    for (const x of [-0.7, 0, 0.7]) { const u = malha(new T.ConeGeometry(0.24, 0.75, 12), chifre, g, l * 1.45 + x, -10.25, 1.55); u.rotation.x = 1.75; }
  }

  // braços
  const geoBraco = (r0, r1, inch) => esculpir(new T.CylinderGeometry(1, 1, 1, leve ? 18 : 30, 18), (v) => { const k = v.y + 0.5, r = mistura(r0, r1, k) + inch * Math.sin(Math.PI * lim(k * 1.05)) ** 1.6; v.x *= r; v.z *= r * (1 + 0.12 * Math.sin(k * 9)); }, 0.5);
  const Y = new T.Vector3(0, 1, 0), aux = new T.Vector3();
  const bracos = [-1, 1].map((l) => {
    const cima = malha(geoBraco(0.72, 0.62, 0.42), couro, g), baixo = malha(geoBraco(0.62, 0.55, 0.36), couro, g);
    malha(bloco(2.3, 2.2, 2.2, 1.05, 22, (v) => caroco(v, 0.04)), couro, g, l * 3.05, -2.35, -0.7);
    const cotovelo = malha(new T.SphereGeometry(0.66, 20, 16), couro, g), punho = new T.Group(); g.add(punho);
    malha(bloco(1.75, 1.45, 1.35, 0.42, 20, (v) => caroco(v, 0.03)), couro, punho, 0, 0, 0.35);
    for (let i = 0; i < 4; i++) { // dedos fechados, nós e garras
      const x = -0.66 + i * 0.44; malha(bloco(0.43, 0.72, 0.66, 0.19, 12), couro, punho, x, 0.27, 1.08); malha(bloco(0.4, 0.62, 0.5, 0.17, 10), escuro, punho, x, -0.36, 1.0);
      const u = malha(new T.ConeGeometry(0.13, 0.46, 10), chifre, punho, x, -0.62, 0.72); u.rotation.x = -2.2;
    }
    const pol = malha(bloco(0.52, 0.5, 1.15, 0.23, 12), couro, punho, -l * 0.72, -0.22, 0.92); pol.rotation.y = l * 0.7;
    return { l, cima, baixo, cotovelo, punho, ombro: new T.Vector3(l * 3.15, -2.35, -0.7) };
  });
  function segmento(m, a, b) { aux.subVectors(b, a); const L = aux.length(); m.position.copy(a).addScaledVector(aux, 0.5); m.quaternion.setFromUnitVectors(Y, aux.divideScalar(L || 1)); m.scale.set(1, L, 1); }
  const E = new T.Vector3(), D = new T.Vector3(), H = new T.Vector3(), Z = new T.Vector3(0, 0, 1);
  function mover(b, F) { // ombro e punho decididos: acha o cotovelo
    D.subVectors(F, b.ombro); const L = D.length(), l = Math.max(2.5, L / 1.97); D.divideScalar(L);
    H.set(b.l * 0.9, -0.55, -0.35).addScaledVector(D, -(b.l * 0.9 * D.x - 0.55 * D.y - 0.35 * D.z)).normalize();
    E.copy(b.ombro).addScaledVector(D, L / 2).addScaledVector(H, Math.sqrt(Math.max(0, l * l - L * L / 4)));
    segmento(b.cima, b.ombro, E); segmento(b.baixo, E, F); b.cotovelo.position.copy(E);
    D.subVectors(F, E).normalize(); D.lerp(Z, 0.35).normalize(); b.punho.position.copy(F); b.punho.quaternion.setFromUnitVectors(Z, D);
  }
  return { g, cabeca, mandibula, lingua, olhos, olhoMat, haloMat, couro, bracos, mover, texturas: [relevo, haloTex] };
}

// ---------- o vidro: rachaduras em teia a partir do soco ----------
function cortar(pol, HW, HH) { // mantém só o que está dentro da janela
  for (const [e, s, m] of [[0, 1, HW], [0, -1, HW], [1, 1, HH], [1, -1, HH]]) {
    const out = [];
    for (let i = 0; i < pol.length; i++) {
      const a = pol[i], b = pol[(i + 1) % pol.length], da = m - s * a[e], db = m - s * b[e];
      if (da >= 0) out.push(a);
      if ((da >= 0) !== (db >= 0)) { const k = da / (da - db); out.push([mistura(a[0], b[0], k), mistura(a[1], b[1], k)]); }
    }
    pol = out; if (pol.length < 3) return null;
  }
  return pol;
}
function criarCacos(HW, HH, frente, frenteSolto, lado, pai) {
  const RAIOS = 17, ANEIS = [0, 0.1, 0.24, 0.44, 0.68, 0.88, 1.14, 1.95], az = (a, b) => a + Math.random() * (b - a), cacos = [];
  const ang = Array.from({ length: RAIOS }, (_, i) => (i + az(-0.32, 0.32)) / RAIOS * Math.PI * 2);
  const P = ang.map((a) => ANEIS.map((r, j) => { const q = r * (j && j < 7 ? az(0.86, 1.14) : 1), b = a + (j ? az(-0.05, 0.05) : 0); return [Math.cos(b) * q * HW, Math.sin(b) * q * HH]; }));
  const buraco = ang.map(() => (Math.random() < 0.45 ? 5 : 4)); // até qual anel o vidro cai, em cada direção: borda irregular
  const novo = (pol, cai, r) => {
    pol = cortar(pol, HW, HH); if (!pol) return;
    let cx = 0, cy = 0; for (const p of pol) { cx += p[0] / pol.length; cy += p[1] / pol.length; }
    const q = pol.map((p) => { const dx = p[0] - cx, dy = p[1] - cy, L = Math.hypot(dx, dy) || 1, k = Math.max(0.5, 1 - 0.022 / L); return [dx * k, dy * k]; }); // frestinha entre os cacos
    if (Math.abs(q.reduce((s, p, i) => s + p[0] * q[(i + 1) % q.length][1] - p[1] * q[(i + 1) % q.length][0], 0)) < 0.01) return;
    const geo = new T.ExtrudeGeometry(new T.Shape(q.map((p) => new T.Vector2(...p))), { depth: 0.08, bevelEnabled: false }); geo.translate(0, 0, -0.08);
    const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + cx) / HW / 2 + 0.5, (p.getY(i) + cy) / HH / 2 + 0.5);
    const m = new T.Mesh(geo, [cai ? frenteSolto : frente, lado]); m.position.set(cx, cy, 0); pai.add(m);
    const ponta = q.reduce((a, b) => (Math.hypot(b[0] + cx, b[1] + cy) > Math.hypot(a[0] + cx, a[1] + cy) ? b : a)); // canto mais longe do soco: é por onde ele fica pendurado
    cacos.push({ m, cx, cy, r, cai, atraso: r * 0.28 + az(0, 0.13), v: [cx * az(0.25, 0.8), az(-0.5, 2.6) + cy * 0.5, az(1.2, 5.2) * (1.15 - lim(r))], w: [az(-4, 4), az(-4, 4), az(-3, 3)], ponta, gira: az(-0.05, 0.05), dz: az(-0.07, 0.05), volta: az(0, 0.35) });
  };
  for (let i = 0; i < RAIOS; i++) for (let j = 0; j < ANEIS.length - 1; j++) {
    const k = (i + 1) % RAIOS, a = P[i][j], b = P[k][j], c = P[k][j + 1], d = P[i][j + 1], cai = j < buraco[i], r = (ANEIS[j] + ANEIS[j + 1]) / 2;
    if (!j) novo([a, c, d], true, r);
    else if (j === buraco[i] || Math.random() < 0.4) { const f = Math.random() < 0.5; novo(f ? [a, b, d] : [a, b, c], cai || (j === buraco[i] && Math.random() < 0.35), r); novo(f ? [b, c, d] : [a, c, d], cai, r); } // dentes de vidro na beirada
    else novo([a, b, c, d], cai, r);
  }
  // alguns ficam pendurados balançando, e uns desses despencam depois
  cacos.filter((c) => !c.cai && c.r < 1.2 && c.cy > -HH * 0.5).sort(() => Math.random() - 0.5).slice(0, 8).forEach((c, i) => { c.pendurado = az(0.35, 0.8) * (Math.random() < 0.5 ? -1 : 1); if (i < 4) { c.cai = true; c.atraso = [1.5, 3.4, 5.1, 6.6][i]; } });
  return cacos;
}
const G = 17;
function posarCaco(c, k, q) { // k = segundos desde o soco; q = 0 quebrado … 1 consertado
  const f = 1 - suave((q * 1.35 - c.volta)), solto = c.cai ? Math.min(1.7, Math.max(0, k - c.atraso)) : 0, s = solto * f, m = m2(c, k) * f;
  const cos = Math.cos(m), sin = Math.sin(m), [px, py] = c.ponta, abalo = lim(k / 0.12) * f;
  c.m.position.set(c.cx + (px - (px * cos - py * sin)) + c.v[0] * s, c.cy + (py - (px * sin + py * cos)) + c.v[1] * s - G * s * s / 2, c.dz * abalo + (c.pendurado ? 0.16 * abalo : 0) + c.v[2] * s);
  c.m.rotation.set(c.w[0] * s + c.gira * abalo, c.w[1] * s + c.gira * 0.8 * abalo, c.w[2] * s + m);
}
const m2 = (c, k) => (c.pendurado ? c.pendurado * (1 - Math.exp(-k * 2.4) * Math.cos(k * 6.5)) + 0.05 * Math.sin(k * 2.6 + c.cx) * lim(k) : 0);

// ---------- a cena ----------
// alvo = { x, y, larg } do mascote na tela; mostrarMascote(bool) esconde/mostra o de verdade; relogio só para os testes
export async function encenar({ ctx, alvo, mostrarMascote = () => {}, relogio = null }) {
  const W = innerWidth, H = innerHeight, asp = W / H, leve = matchMedia('(pointer: coarse)').matches || (navigator.hardwareConcurrency || 8) <= 4, calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = Math.min(devicePixelRatio || 1, leve ? 1.25 : 1.6), HH = ALT / 2, HW = HH * asp, cabe = Math.min(1, asp / 1.15);
  const sons = await abrirSons(ctx).catch(() => ({})), boca = contorno(sons.fala);
  const canvas = document.createElement('canvas'), caixa = document.createElement('div'), pularBt = document.createElement('button');
  const render = new T.WebGLRenderer({ canvas, antialias: !leve, powerPreference: 'high-performance' }); // sem 3D no computador: dá erro aqui e quem chamou segue a vida
  caixa.id = 'monstro'; caixa.append(canvas, pularBt); pularBt.textContent = 'Pular (Esc)'; pularBt.type = 'button';
  render.setPixelRatio(dpr); render.setSize(W, H); render.toneMapping = T.ACESFilmicToneMapping; render.toneMappingExposure = 1.1;
  if (!leve) { render.shadowMap.enabled = true;  }

  const cena = new T.Scene(); cena.background = new T.Color(0x050102); cena.fog = new T.Fog(0x080102, DIST + 5, DIST + 24);
  const cam = new T.PerspectiveCamera(FOV, asp, 0.1, 80);
  // reflexos: um estúdio escuro com uma luz quente em cima e vermelho atrás
  const est = new T.Scene(), placa = (cor, f, w, h, x, y, z) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(cor).multiplyScalar(f), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); est.add(m); };
  placa(0xffd9b0, 5, 8, 4, 0, 9, 5); placa(0xff2010, 5, 5, 9, -10, 1, -3); placa(0xff2010, 4, 5, 9, 10, 1, -3); placa(0x4060ff, 1.2, 8, 3, 0, -8, 6);
  const pm = new T.PMREMGenerator(render), amb = pm.fromScene(est, 0.04); cena.environment = amb.texture; cena.environmentIntensity = 0.38;
  const luz = new T.SpotLight(0xffe0c0, 620, 60, 0.6, 0.6, 1.8); luz.position.set(4, 9, 11); luz.target.position.set(0, -0.5, -3); cena.add(luz, luz.target);
  if (!leve) { luz.castShadow = true; luz.shadow.mapSize.set(1024, 1024); luz.shadow.bias = -0.0006; luz.shadow.normalBias = 0.05; luz.shadow.camera.near = 4; luz.shadow.camera.far = 40; }
  const ver1 = new T.PointLight(0xff2208, 420, 40, 1.8), ver2 = new T.PointLight(0xff2208, 420, 40, 1.8), baixo = new T.PointLight(0xff5a20, 60, 25, 1.8); ver1.position.set(-8, 4, -9); ver2.position.set(8, 4, -9); baixo.position.set(0, -9, 5); cena.add(ver1, ver2, baixo);
  const frio = new T.PointLight(0xe4ecff, 0, 40, 1.7); frio.position.set(0, 2.5, 8); cena.add(frio); // mostra a cor dos cabos e das placas
  const fumTex = brilho('#7a1206'), fumaca = new T.Mesh(new T.PlaneGeometry(46, 32), new T.MeshBasicMaterial({ map: fumTex, transparent: true, opacity: 0, depthWrite: false, fog: false })); fumaca.position.z = -14; cena.add(fumaca);

  const mon = criarMonstro(leve); cena.add(mon.g);
  // brasas subindo e poeira de vidro
  const pontos = (n, cor, tam, op) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(n * 3), 3)); const p = new T.Points(g, new T.PointsMaterial({ color: cor, size: tam, map: haloBranco, transparent: true, opacity: op, depthWrite: false, blending: T.AdditiveBlending })); p.frustumCulled = false; cena.add(p); return p; };
  const haloBranco = brilho('#ffffff'), brasas = pontos(leve ? 40 : 110, 0xff5a1a, 0.16, 0.9), po = pontos(leve ? 60 : 200, 0xdff6ff, 0.12, 0.9);
  const sb = Array.from({ length: brasas.geometry.attributes.position.count }, () => [Math.random() * 24 - 12, Math.random() * 14, -Math.random() * 9 - 1, 0.6 + Math.random() * 1.6]);
  const sp = Array.from({ length: po.geometry.attributes.position.count }, () => { const a = Math.random() * 6.3, v = 1 + Math.random() * 7; return [Math.cos(a) * v, Math.sin(a) * v + 1.5, 1 + Math.random() * 6]; });

  const foto = new T.CanvasTexture(fotografar(W, H, Math.min(2, dpr), (el) => el.id === 'mascote' || el === caixa || el.id === 'chocolate-voando')); foto.colorSpace = T.SRGBColorSpace; foto.anisotropy = 4;
  // vidro de verdade: transparente, esverdeado, com a página bem fraquinha nele
  const novoVidro = () => new T.MeshPhysicalMaterial({ color: 0, emissive: 0xffffff, emissiveMap: foto, roughness: 0.06, metalness: 0, transparent: true, side: T.DoubleSide, toneMapped: false, fog: false, envMapIntensity: 1.8 }), vidro = novoVidro(), vidroSolto = novoVidro(), branco = new T.Color(0xffffff), agua = new T.Color(0xcdf5ea);
  const borda = new T.MeshPhysicalMaterial({ color: 0xa8e6d8, emissive: 0x7fd8c8, emissiveIntensity: 0.45, roughness: 0.1, transparent: true, opacity: 0.95, fog: false });
  const liso = new T.MeshBasicMaterial({ map: foto, transparent: true, toneMapped: false, fog: false });
  const inteiro = new T.Mesh(new T.PlaneGeometry(HW * 2, HH * 2), liso), grupo = new T.Group(); cena.add(inteiro, grupo); grupo.visible = false;
  const cacos = criarCacos(HW, HH, vidro, vidroSolto, borda, grupo);
  const monitor = criarMonitor(HW, HH, leve, haloBranco); cena.add(monitor.g);
  const estouros = [[0.02, 0], [0.1, 1], [0.2, 2]]; for (let q = 1.3, i = 0; q < R.volta - R.bate - 0.4; q += 0.7 + Math.random() * 0.7) estouros.push([q, i++ % 3]);

  // onde o mascote está, no mundo 3D (a profundidade muda a escala, então compensa)
  const noMundo = (px, py, z) => { const k = (DIST - z) / DIST; return [(px - W / 2) / H * ALT * k, -(py - H / 2) / H * ALT * k, k]; };
  const zIni = -4, [ax, ay, ak] = noMundo(alvo.x, alvo.y, zIni), mini = alvo.larg / H * ALT * ak / 6.4;
  const furo = { x: Math.min(4.1, HW * 0.56), y: -HH * 0.5 };
  const F = new T.Vector3(), A = new T.Vector3(), B = new T.Vector3(), laranja = new T.Color(0xe47d3a), sangue = new T.Color(0xa52a0a);

  function desenhar(t) {
    const cresce = entre(t, 0.8, R.cresceu), volta = entre(t, R.volta, R.volta + 1.25), porte = cresce * (1 - volta), k = t - R.bate, conserta = lim((t - R.volta) / 1.7);
    // antes do soco a página fica 80% apagada e ele é só um vulto; depois, o vidro que sobrou é transparente e mostra o monitor por dentro
    const apagao = entre(t, 0, 0.7), luzNele = entre(t, R.bate, R.bate + 0.14), fecha = entre(t, R.volta + 0.7, R.volta + 1.8);
    liso.opacity = mistura(1, 0.4, apagao); liso.color.setScalar(mistura(1, 0.12, apagao)); if (conserta >= 1) { liso.opacity = 1; liso.color.setScalar(1); }
    vidro.opacity = mistura(0.36, 1, fecha); vidroSolto.opacity = mistura(0.3, 1, fecha); borda.opacity = 0.9 * (1 - fecha);
    for (const v of [vidro, vidroSolto]) { v.emissiveIntensity = mistura(0.11, 1, fecha); v.envMapIntensity = 1.0 * (1 - fecha); v.emissive.lerpColors(agua, branco, fecha); }
    luz.intensity = 520 * luzNele; frio.intensity = 210 * luzNele; ver1.intensity = ver2.intensity = mistura(14 * cresce, 75, luzNele); cena.environmentIntensity = 0.38 * luzNele;
    monitor.g.visible = k >= 0; if (k >= 0) monitor.mover(k, conserta, estouros);
    inteiro.visible = k < 0 || conserta >= 1; grupo.visible = !inteiro.visible;
    if (grupo.visible) for (const c of cacos) { posarCaco(c, k, conserta); c.m.visible = c.m.position.y > -HH * 3 || conserta > 0; }

    // corpo
    const entra = entre(t, R.entra, R.entra + 0.7) * (1 - entre(t, R.ops + 0.45, R.volta)), golpe = chaves(t, [[R.arma, 0], [R.soco - 0.05, -0.7], [R.bate, 1.6], [R.bate + 0.9, 0]]);
    const falando = t > R.fala && t < R.fala + 5.6 ? boca(t - R.fala) : 0, urro = entre(t, 1.3, 1.8) * (1 - entre(t, 2.7, 3.2)), ops = entre(t, R.ops, R.ops + 0.25);
    const tranco = calmo ? 0 : (cresce > 0 && cresce < 1 ? Math.sin(t * 47) * 0.07 : 0);
    const esc = mistura(mini, mistura(1, 0.76, entra) * cabe, porte) * (1 + 0.05 * Math.sin(t * 19) * cresce * (1 - cresce) * 4);
    const respira = Math.sin(t * 2.4) * 0.05 * porte;
    mon.g.position.set(mistura(ax, 0, porte) + tranco, mistura(ay, mistura(0.9, 0.15, entra) * cabe, porte) + respira, mistura(zIni, mistura(-6 + golpe * 1.1, -1.0, entra), porte) + falando * 0.45);
    mon.g.scale.setScalar(esc);
    const olhaLado = chaves(t, [[R.ops, 0], [R.ops + 0.25, -0.32], [R.ops + 0.5, -0.32], [R.ops + 0.75, 0.32], [R.volta, 0]]);
    mon.g.rotation.set(-0.12 * urro + 0.1 * entra + falando * 0.07, chaves(t, [[R.arma, 0], [R.soco - 0.05, -0.38], [R.bate, 0.34], [R.bate + 0.8, 0]]) + olhaLado + Math.sin((t - R.fala) * 2.1) * 0.09 * entra, Math.sin((t - R.fala) * 1.5) * 0.05 * entra);
    // rosto: boca, olhos e sobrancelhas
    const abre = Math.max(urro * 0.62 * (0.9 + 0.1 * Math.sin(t * 40)), falando * 0.58, chaves(t, [[R.soco, 0], [R.bate, 0.45], [R.bate + 0.6, 0.05]]), 0.05 + ops * 0.1);
    mon.mandibula.rotation.x = abre; mon.mandibula.position.y = -1.1 - abre * 0.12; mon.lingua.rotation.x = -abre * 0.35; mon.cabeca.rotation.x = -abre * 0.16;
    const acesos = entre(t, R.olhos, R.olhos + 0.5) * (1 - 0.75 * ops) * (1 - volta); mon.olhoMat.emissiveIntensity = 0.12 * luzNele + acesos * (1.5 + falando * 0.8); mon.haloMat.opacity = acesos * (0.42 + falando * 0.3);
    for (const o of mon.olhos) { o.palpebra.rotation.z = o.l * mistura(0.36 + falando * 0.06, -0.22, ops); o.palpebra.position.y = 1.52 + ops * 0.35; o.pupila.position.x = olhaLado * 0.55; o.pupila.scale.x = mistura(0.42, 1, ops); }
    mon.couro.color.lerpColors(laranja, sangue, porte);
    // braços: direito dá o soco no meio da tela, depois os dois se apoiam na beirada do buraco
    mon.g.updateMatrixWorld();
    for (const b of mon.bracos) {
      F.set(b.l * 3.7, -4.3 + Math.sin(t * 2.4) * 0.12, 1.7 - 1.6 * lim(golpe)); // solto ao lado do corpo
      if (b.l > 0) {
        const pux = entre(t, R.arma, R.soco - 0.05), dir = entre(t, R.soco - 0.05, R.bate), sai = entre(t, R.bate + 0.22, R.bate + 0.95);
        A.set(4.3, -1.6, -2.4); F.lerp(A, pux * (1 - sai)); B.set(0, 0, 1.5); mon.g.worldToLocal(B); F.lerp(B, Math.pow(dir, 1.5) * (1 - sai));
      }
      A.set(b.l * furo.x, furo.y - 0.2, 0.55); mon.g.worldToLocal(A); F.lerp(A, entra); F.y += falando * 0.25 * entra;
      mon.mover(b, F);
    }

    // clima, câmera e partículas
    fumaca.material.opacity = mistura(0.34 * entre(t, 0.4, 2.2), 0, luzNele); fumaca.scale.setScalar(1 + 0.05 * Math.sin(t * 1.3)); baixo.intensity = (130 + falando * 220) * luzNele;
    const tremor = calmo ? 0 : (k > 0 ? 0.42 * Math.exp(-k * 4.2) : 0) + urro * 0.045 + falando * 0.035;
    cam.position.set(Math.sin(t * 71) * tremor, Math.cos(t * 83) * tremor, DIST); cam.rotation.z = Math.sin(t * 59) * tremor * 0.035;
    const pb = brasas.geometry.attributes.position; sb.forEach((s, i) => pb.setXYZ(i, s[0] + Math.sin(t * s[3] + i) * 0.4, ((s[1] + t * s[3]) % 14) - 7, s[2])); pb.needsUpdate = true; brasas.material.opacity = 0.9 * porte * luzNele;
    po.visible = k > 0 && k < 1.6; if (po.visible) { const p = po.geometry.attributes.position; sp.forEach((s, i) => p.setXYZ(i, s[0] * k, s[1] * k - 6 * k * k, s[2] * k)); p.needsUpdate = true; po.material.opacity = 0.9 * (1 - k / 1.6); }
    render.render(cena, cam);
  }

  desenhar(0); render.compile(cena, cam); desenhar(R.bate + 0.3); desenhar(R.olhos + 1); desenhar(0); // aquece a placa de vídeo antes de começar, para não engasgar na hora do soco
  document.body.append(caixa); caixa.style.opacity = '1';
  const saida = ctx?.createGain(); saida?.connect(ctx.destination);
  const tocando = relogio ? [] : [['vira', R.vira], ['vidro', R.bate - 0.05], ['fala', R.fala], ['conserta', R.volta]].map(([n, q]) => tocar(ctx, sons[n], SONS[n], q, saida));
  if (ctx && !relogio) { const z = chiado(ctx); for (const [q] of estouros.slice(2)) tocando.push(tocar(ctx, z, 0.16, R.bate + q, saida)); }

  await new Promise((fim) => {
    const ini = performance.now(); let pulou = 0, escondido = null, acabou = false;
    const pular = () => { if (!pulou) { pulou = performance.now(); caixa.classList.add('saindo'); mostrar(true); if (saida) saida.gain.setTargetAtTime(0, ctx.currentTime, 0.06); } };
    const mostrar = (v) => { if (escondido === !v) return; escondido = !v; mostrarMascote(v); };
    const tecla = (e) => { e.preventDefault(); e.stopPropagation(); if (e.key === 'Escape') pular(); }; // durante a cena nada é digitado na página
    addEventListener('keydown', tecla, true); pularBt.onclick = pular;
    function encerrar() {
      if (acabou) return; acabou = true; removeEventListener('keydown', tecla, true); mostrar(true); caixa.remove(); tocando.forEach((s) => { try { s?.stop(); } catch {} });
      cena.traverse((o) => { o.geometry?.dispose(); for (const m of [o.material].flat()) m?.dispose?.(); }); est.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); });
      [foto, fumTex, haloBranco, ...mon.texturas, ...monitor.texturas].forEach((x) => x.dispose()); amb.dispose(); pm.dispose(); render.dispose(); render.forceContextLoss(); fim();
    }
    // trava de segurança: aconteça o que acontecer, a tela volta
    if (!relogio) setTimeout(encerrar, (R.fim + 6) * 1000);
    (function quadro() {
      if (acabou) return;
      const t = relogio ? relogio() : (performance.now() - ini) / 1000;
      if (pulou ? performance.now() - pulou > 350 : t >= R.fim + 0.4) return encerrar();
      try { desenhar(Math.min(t, R.fim)); } catch (e) { console.warn('cena do monstro interrompida', e); return encerrar(); }
      if (!pulou) { mostrar(t < 0.95 || t > R.volta + 1.2); caixa.classList.toggle('saindo', t > R.fim); }
      requestAnimationFrame(quadro);
    })();
  });
}
