// 🔌 O que aparece por dentro do "monitor" quando o vidro quebra: chapa de metal rasgada, placas com chips e luzinhas, cabos arrebentados e faíscas.
// Tudo desenhado por conta (sem arquivos nem internet). Usado só pelo monstro.js.
import * as T from './three.min.js';

const lim = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), az = (a, b) => a + Math.random() * (b - a), um = (l) => l[Math.floor(Math.random() * l.length)];
function tela(w, h, f, repete) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; if (repete) t.wrapS = t.wrapT = T.RepeatWrapping; return t; }

function desenhoPlaca() { // trilhas de cobre, furinhos e letrinhas de placa de circuito
  return tela(768, 512, (g, w, h) => {
    g.fillStyle = '#0c5a36'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 95; i++) {
      let x = Math.round(az(0, w) / 12) * 12, y = Math.round(az(0, h) / 12) * 12; g.strokeStyle = um(['#1f8a55', '#2aa066', '#17764a']); g.lineWidth = um([2, 2, 3, 5]); g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 4; k++) { const d = um([[1, 0], [0, 1], [-1, 0], [0, -1], [0.7, 0.7], [-0.7, 0.7]]), L = az(24, 130); x += d[0] * L; y += d[1] * L; g.lineTo(x, y); } g.stroke();
      g.fillStyle = '#d9b45a'; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); g.fillStyle = '#052a18'; g.beginPath(); g.arc(x, y, 2, 0, 7); g.fill();
    }
    g.fillStyle = 'rgba(235,245,235,.8)'; g.font = '13px monospace'; for (let i = 0; i < 26; i++) g.fillText(um(['R', 'C', 'U', 'L', 'Q']) + Math.floor(az(1, 99)), az(0, w - 30), az(14, h));
    for (let x = 20; x < w - 20; x += 17) { g.fillStyle = '#d9b45a'; g.fillRect(x, h - 26, 10, 26); } // contatos dourados
  });
}
function desenhoMetal() { // fundo do gabinete: chapas, parafusos e respiros
  return tela(1024, 768, (g, w, h) => {
    g.fillStyle = '#5a5d62'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${um(['255,255,255', '0,0,0'])},${az(0.01, 0.05)})`; g.fillRect(az(0, w), az(0, h), az(20, 160), 1); }
    g.strokeStyle = '#26282b'; g.lineWidth = 5; for (const x of [0.25, 0.75]) { g.beginPath(); g.moveTo(w * x, 0); g.lineTo(w * x, h); g.stroke(); } g.beginPath(); g.moveTo(0, h * 0.5); g.lineTo(w, h * 0.5); g.stroke();
    for (const [cx, cy] of [[0.125, 0.25], [0.875, 0.25], [0.125, 0.75], [0.875, 0.75]]) for (let i = -5; i <= 5; i++) { g.fillStyle = '#08090a'; g.beginPath(); g.roundRect(w * cx - 85, h * cy + i * 21 - 5, 170, 10, 5); g.fill(); }
    for (const x of [0.02, 0.23, 0.27, 0.73, 0.77, 0.98]) for (const y of [0.04, 0.46, 0.54, 0.96]) { g.fillStyle = '#9a9da2'; g.beginPath(); g.arc(w * x, h * y, 8, 0, 7); g.fill(); g.fillStyle = '#2b2d30'; g.fillRect(w * x - 6, h * y - 1.5, 12, 3); }
  });
}

// cabo mole: a cada quadro recalcula os pontos (são poucos) para balançar de verdade
const VOLTAS = 7, TRECHOS = 20;
function tubo(material) {
  const g = new T.BufferGeometry(), n = (TRECHOS + 1) * (VOLTAS + 1), idx = [];
  g.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new T.Float32BufferAttribute(new Float32Array(n * 3), 3));
  for (let i = 0; i < TRECHOS; i++) for (let j = 0; j < VOLTAS; j++) { const a = i * (VOLTAS + 1) + j, b = a + VOLTAS + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  g.setIndex(idx); const m = new T.Mesh(g, material); m.frustumCulled = false; return m;
}
function moldar(m, pts, raio) {
  const p = m.geometry.attributes.position, q = m.geometry.attributes.normal;
  for (let i = 0; i <= TRECHOS; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(TRECHOS, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2]; const L = Math.hypot(tx, ty, tz) || 1; tx /= L; ty /= L; tz /= L;
    let nx = ty, ny = -tx; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; // de lado, no plano da tela
    const bx = -ny * tz, by = nx * tz, bz = ny * tx - nx * ty; // e para a frente
    for (let j = 0; j <= VOLTAS; j++) { const an = j / VOLTAS * Math.PI * 2, c = Math.cos(an), s = Math.sin(an), k = i * (VOLTAS + 1) + j, ux = nx * c + bx * s, uy = ny * c + by * s, uz = bz * s; q.setXYZ(k, ux, uy, uz); p.setXYZ(k, pts[i][0] + ux * raio, pts[i][1] + uy * raio, pts[i][2] + uz * raio); }
  }
  p.needsUpdate = q.needsUpdate = true;
}

export function criarMonitor(HW, HH, leve, brilhoTex) {
  const g = new T.Group(), tam = lim(HW / 8, 0.42, 1), texPlaca = desenhoPlaca(), texMetal = desenhoMetal(), sombra = (m) => { m.castShadow = m.receiveShadow = !leve; return m; };
  const mat = (cor, r = 0.45, metal = 0, mais = {}) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: metal, ...mais });
  // fundo do gabinete
  const fundo = new T.Mesh(new T.PlaneGeometry(HW * 4.2, HH * 4.2), mat(0x9a9a9a, 0.6, 0.55, { map: texMetal })); fundo.position.z = -11.5; fundo.receiveShadow = !leve; g.add(fundo);
  // chapa atrás do vidro, rasgada pelo soco e com as pontas viradas para fora
  const forma = new T.Shape([[-1.25, -1.25], [1.25, -1.25], [1.25, 1.25], [-1.25, 1.25]].map(([x, y]) => new T.Vector2(x * HW, y * HH))), furo = new T.Path(), N = 44;
  furo.setFromPoints(Array.from({ length: N }, (_, i) => { const a = -i / N * Math.PI * 2, r = i % 2 ? az(0.84, 0.95) : az(1.0, 1.16); return new T.Vector2(lim(Math.cos(a) * r, -0.97, 0.97) * HW, lim(Math.sin(a) * r, -0.96, 0.96) * HH); }));
  forma.holes.push(furo);
  const gChapa = new T.ShapeGeometry(forma), pc = gChapa.attributes.position; for (let i = 0; i < pc.count; i++) { const r = Math.hypot(pc.getX(i) / HW, pc.getY(i) / HH); if (r < 0.98) pc.setZ(i, az(0.1, 0.65)); else if (r < 1.2) pc.setZ(i, az(-0.25, 0.1)); }
  const chapa = sombra(new T.Mesh(gChapa, mat(0x5c6066, 0.55, 0.75, { flatShading: true, side: T.DoubleSide }))); chapa.position.z = -1.0; g.add(chapa);

  // placas de circuito presas na beirada
  const verde = mat(0xffffff, 0.45, 0.1, { map: texPlaca }), preto = mat(0x15161a, 0.35), prata = mat(0xc9ccd0, 0.25, 0.9), lata = mat(0x27406e, 0.3, 0.4), cobre = mat(0xd9823a, 0.3, 0.9);
  const luzes = [0x35ff6a, 0xffb020, 0x3aa0ff].map((c) => new T.MeshBasicMaterial({ color: c, toneMapped: false, fog: false }));
  const leds = [];
  const placa = (nx, ny, z, w, h, giro) => {
    const p = new T.Group(); p.position.set(nx * HW, ny * HH, z); p.rotation.set(az(-0.25, 0.25), nx > 0 ? -0.4 : 0.4, giro); p.scale.setScalar(tam); g.add(p);
    p.add(sombra(new T.Mesh(new T.BoxGeometry(w, h, 0.09), verde)));
    for (let i = 0; i < 4; i++) { const cw = az(0.4, 0.95), c = sombra(new T.Mesh(new T.BoxGeometry(cw, cw * az(0.6, 1), 0.15), preto)); c.position.set(az(-0.4, 0.4) * w, az(-0.32, 0.36) * h, 0.12); p.add(c); for (const l of [-1, 1]) { const pino = new T.Mesh(new T.BoxGeometry(cw * 0.9, 0.05, 0.05), prata); pino.position.set(c.position.x, c.position.y + l * cw * 0.45, 0.08); p.add(pino); } }
    for (let i = 0; i < 6; i++) { const c = sombra(new T.Mesh(new T.CylinderGeometry(0.13, 0.13, 0.42, 14), um([lata, preto, prata]))); c.rotation.x = Math.PI / 2; c.position.set(az(-0.45, 0.45) * w, az(-0.4, 0.42) * h, 0.25); p.add(c); }
    for (let i = 0; i < 3; i++) { const l = new T.Mesh(new T.SphereGeometry(0.065, 10, 8), luzes[i]); l.position.set((i - 1) * 0.3 + az(-0.4, 0.4), h * 0.43, 0.1); p.add(l); leds.push({ l, f: az(0.5, 1.4), d: az(0, 6) }); }
  };
  [[-0.86, 0.66, -1.9, 4.2, 2.8, 0.25], [0.88, 0.7, -2.2, 4.0, 2.9, -0.3], [-0.9, -0.3, -2.4, 3.2, 3.6, -0.18], [0.92, -0.25, -2.0, 3.2, 3.4, 0.22], [0.42, 0.98, -2.8, 4.4, 2.0, 0.08], [-0.4, 1.0, -3.0, 4.0, 1.9, -0.1]].slice(0, leve ? 4 : 6).forEach((a) => placa(...a));

  // cabos arrebentados pendurados + alguns ainda ligados, cruzando os cantos
  const cores = [0xd62323, 0xf0c419, 0x2266dd, 0x16171a, 0xe9e9e4, 0x24a148, 0xf07a1c].map((c) => new T.MeshPhysicalMaterial({ color: c, emissive: c, emissiveIntensity: 0.28, roughness: 0.38, clearcoat: 0.6 }));
  const cabos = [], solto = (x, y, z, L, raio, incl, cor) => {
    const m = sombra(tubo(cores[cor % cores.length])), ponta = new T.Group(); g.add(m, ponta);
    for (let i = 0; i < 4; i++) { const f = new T.Mesh(new T.CylinderGeometry(raio * 0.17, raio * 0.17, raio * 4.5, 5), cobre); f.position.set(Math.cos(i * 1.6) * raio * 0.45, raio * 2, Math.sin(i * 1.6) * raio * 0.45); f.rotation.set(az(-0.3, 0.3), 0, az(-0.3, 0.3)); ponta.add(f); }
    cabos.push({ m, ponta, x: x * HW, y: y * HH, z, L: L * lim(tam * 1.25, 0, 1), raio: raio * lim(tam * 1.3, 0, 1), incl, w: az(2.0, 3.0), f: az(0, 6), fim: new T.Vector3() });
  };
  const qtd = leve ? 8 : 15;
  for (let i = 0; i < qtd; i++) { // saem de cima e dos lados; o meio fica livre para a cara dele
    const l = i % 2 ? 1 : -1, cima = i % 5 < 3;
    solto(l * (cima ? az(0.5, 0.88) : 0.97), cima ? az(0.92, 1.02) : az(-0.1, 0.5), az(-0.9, 0.25), az(1.7, cima ? 4.6 : 3.2), az(0.06, 0.125), l * (cima ? az(-0.35, 0.3) : -az(0.3, 0.9)), i);
  }
  for (const l of leve ? [1] : [-1, 1]) for (let i = 0; i < 6; i++) solto(l * 0.62 + i * 0.16 * tam / HW, 1.0, -0.35, 3.3 - (l > 0 ? i : 5 - i) * 0.08, 0.07, l * 0.12, i), Object.assign(cabos[cabos.length - 1], { w: 2.3, f: l }); // cabo chato (fita colorida)
  const presos = [[-1, 0.15, -0.25, 1.05], [1, 0.05, 0.3, 1.05], [-1, -0.55, -0.55, 1.05], [1, -0.6, 0.6, 1.05]].map(([ax, ay, bx, by], i) => { const m = tubo(cores[(i * 2 + 1) % cores.length]); g.add(m); return { m, a: [ax * HW, ay * HH], b: [bx * HW, by * HH], z: -3.2 - i * 0.35, raio: 0.13 * tam, f: i }; });

  // faíscas: pequenas, espaçadas, nunca clareiam a tela inteira
  const fontes = cabos.slice(0, 3), QF = leve ? 14 : 26, gf = new T.BufferGeometry(); gf.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(QF * 3 * 3), 3));
  const faiscas = new T.Points(gf, new T.PointsMaterial({ color: 0xffd48a, size: 0.17, map: brilhoTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false })); faiscas.frustumCulled = false; g.add(faiscas);
  const jatos = Array.from({ length: QF * 3 }, () => { const a = az(-0.4, Math.PI + 0.4), v = az(0.8, 4.6); return [Math.cos(a) * v, Math.sin(a) * v * 0.7, az(-1, 2.5)]; }), Y = new T.Vector3(0, 1, 0), dir = new T.Vector3();

  function mover(k, q, estouros) { // k = segundos desde o soco; q = 0 quebrado … 1 consertado; estouros = [[quando, fonte], …]
    const vivo = 1 - q, forte = 0.16 + 1.0 * Math.exp(-k * 0.75);
    for (const c of cabos) {
      const pts = [[c.x, c.y, c.z - q * 1.2]], passo = c.L * lim(vivo * 1.4) / TRECHOS; let x = c.x, y = c.y, z = c.z - q * 1.2; // no conserta, recolhe para trás do vidro
      for (let i = 1; i <= TRECHOS; i++) { const s = i / TRECHOS, a = c.incl * (1 - 0.75 * s) + forte * 0.55 * Math.sin(k * c.w + c.f - s * 1.5) * (0.25 + s); x += Math.sin(a) * passo; y -= Math.cos(a) * passo; z += Math.sin(k * c.w * 0.8 + c.f * 2 + s) * forte * 0.35 * passo; pts.push([x, y, z]); }
      c.m.visible = vivo > 0.02; c.ponta.visible = vivo > 0.1; c.ponta.scale.setScalar(Math.max(0.01, lim(vivo * 1.5))); moldar(c.m, pts, c.raio); c.fim.set(x, y, z);
      const u = pts[TRECHOS - 1]; dir.set(x - u[0], y - u[1], z - u[2]).normalize(); if (dir.lengthSq()) c.ponta.quaternion.setFromUnitVectors(Y, dir); c.ponta.position.copy(c.fim);
    }
    for (const c of presos) { const pts = []; for (let i = 0; i <= TRECHOS; i++) { const s = i / TRECHOS, b = 4 * s * (1 - s); pts.push([c.a[0] + (c.b[0] - c.a[0]) * s + Math.sin(k * 1.7 + c.f) * 0.12 * b, c.a[1] + (c.b[1] - c.a[1]) * s - (1.5 + forte * 0.3 * Math.sin(k * 3 + c.f)) * b * tam, c.z]); } moldar(c.m, pts, c.raio); }
    for (const l of leds) l.l.scale.setScalar(0.75 + 0.35 * Math.sin(k * l.f * 2 + l.d)); // respiram devagar, sem piscar
    const p = gf.attributes.position;
    for (let f = 0; f < 3; f++) {
      let u = 9; for (const [t, o] of estouros) if (o === f && k >= t) u = k - t; // último estouro desta ponta
      for (let i = 0; i < QF; i++) { const j = jatos[f * QF + i], n = f * QF + i, vida = 0.35 + (i % 5) * 0.09; if (u > vida || q > 0) p.setXYZ(n, 0, -999, 0); else p.setXYZ(n, fontes[f].fim.x + j[0] * u, fontes[f].fim.y + j[1] * u - 6 * u * u, fontes[f].fim.z + j[2] * u); }
    }
    p.needsUpdate = true;
  }
  return { g, mover, texturas: [texPlaca, texMetal] };
}

// chiadinho elétrico das faíscas, criado na hora (sem arquivo)
export function chiado(ctx) {
  const n = Math.floor(ctx.sampleRate * 0.32), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); let e = 0, ant = 0;
  for (let i = 0; i < n; i++) { if (Math.random() < 0.004) e = az(0.4, 1); e *= 0.994; const r = Math.random() * 2 - 1; d[i] = ((r - ant) * 0.5 * e + Math.sin(i / ctx.sampleRate * 2 * Math.PI * 120) * 0.12 * e) * (1 - i / n); ant = r; }
  return b;
}
