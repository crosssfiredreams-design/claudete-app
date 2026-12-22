// 🔳 Faz um QR code aqui mesmo, sem internet e sem serviço de fora (o endereço e o código nunca saem do computador).
// Só o necessário: texto em bytes, correção de erro M, versões 1 a 10 (até 213 letras).
const EC = [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26], BLOCOS = [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5];

const vezes = (x, y) => { let z = 0; for (let i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11d); z ^= ((y >>> i) & 1) * x; } return z; };
function gerador(grau) {
  const r = Array(grau).fill(0); r[grau - 1] = 1; let raiz = 1;
  for (let i = 0; i < grau; i++) { for (let j = 0; j < grau; j++) { r[j] = vezes(r[j], raiz); if (j + 1 < grau) r[j] ^= r[j + 1]; } raiz = vezes(raiz, 2); }
  return r;
}
function resto(dados, div) {
  const r = Array(div.length).fill(0);
  for (const b of dados) { const f = b ^ r.shift(); r.push(0); div.forEach((c, i) => { r[i] ^= vezes(c, f); }); }
  return r;
}
function modulosDeDados(v) {
  let n = (16 * v + 128) * v + 64;
  if (v >= 2) { const a = Math.floor(v / 7) + 2; n -= (25 * a - 10) * a - 55; if (v >= 7) n -= 36; }
  return n;
}
const MASCARAS = [(x, y) => (x + y) % 2, (x, y) => y % 2, (x) => x % 3, (x, y) => (x + y) % 3, (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2,
  (x, y) => ((x * y) % 2) + ((x * y) % 3), (x, y) => (((x * y) % 2) + ((x * y) % 3)) % 2, (x, y) => (((x + y) % 2) + ((x * y) % 3)) % 2];

// devolve a grade: linhas de true (preto) e false (branco)
export function qr(texto) {
  const bytes = [...Buffer.from(texto, 'utf8')];
  let v = 1, total, uteis;
  for (; ; v++) {
    if (v > 10) throw new Error('texto grande demais para o QR code');
    total = Math.floor(modulosDeDados(v) / 8); uteis = total - EC[v] * BLOCOS[v];
    if (4 + (v < 10 ? 8 : 16) + bytes.length * 8 <= uteis * 8) break;
  }
  const bits = [], por = (val, n) => { for (let i = n - 1; i >= 0; i--) bits.push((val >>> i) & 1); };
  por(4, 4); por(bytes.length, v < 10 ? 8 : 16); bytes.forEach((b) => por(b, 8));
  por(0, Math.min(4, uteis * 8 - bits.length)); por(0, (8 - (bits.length % 8)) % 8);
  for (let e = 0xec; bits.length < uteis * 8; e ^= 0xec ^ 0x11) por(e, 8);
  const dados = []; for (let i = 0; i < bits.length; i += 8) dados.push(parseInt(bits.slice(i, i + 8).join(''), 2));

  // blocos + correção de erro, intercalados
  const nb = BLOCOS[v], curtos = nb - (total % nb), tam = Math.floor(total / nb), div = gerador(EC[v]), blocos = []; let k = 0;
  for (let i = 0; i < nb; i++) { const d = dados.slice(k, (k += tam - EC[v] + (i < curtos ? 0 : 1))); blocos.push({ d, e: resto(d, div) }); }
  const final = [];
  for (let i = 0; i <= tam - EC[v]; i++) for (const b of blocos) if (i < b.d.length) final.push(b.d[i]);
  for (let i = 0; i < EC[v]; i++) for (const b of blocos) final.push(b.e[i]);

  // desenhos fixos
  const n = v * 4 + 17, g = Array.from({ length: n }, () => Array(n).fill(false)), fixo = Array.from({ length: n }, () => Array(n).fill(false));
  const p = (x, y, c) => { if (x >= 0 && y >= 0 && x < n && y < n) { g[y][x] = !!c; fixo[y][x] = true; } };
  for (let i = 0; i < n; i++) { p(6, i, i % 2 === 0); p(i, 6, i % 2 === 0); }
  for (const [cx, cy] of [[3, 3], [n - 4, 3], [3, n - 4]]) for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) { const d = Math.max(Math.abs(dx), Math.abs(dy)); p(cx + dx, cy + dy, d !== 2 && d !== 4); }
  if (v > 1) {
    const q = Math.floor(v / 7) + 2, passo = Math.floor((v * 8 + q * 3 + 5) / (q * 4 - 4)) * 2, pos = [6];
    for (let x = n - 7; pos.length < q; x -= passo) pos.splice(1, 0, x);
    pos.forEach((x, i) => pos.forEach((y, j) => {
      if ((i === 0 && j === 0) || (i === 0 && j === q - 1) || (i === q - 1 && j === 0)) return;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) p(x + dx, y + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
    }));
  }
  const formato = (m) => {
    let r = m; for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537);
    const b = ((m << 10) | r) ^ 0x5412, bit = (i) => (b >>> i) & 1; // correção M = 00
    for (let i = 0; i <= 5; i++) p(8, i, bit(i));
    p(8, 7, bit(6)); p(8, 8, bit(7)); p(7, 8, bit(8));
    for (let i = 9; i < 15; i++) p(14 - i, 8, bit(i));
    for (let i = 0; i < 8; i++) p(n - 1 - i, 8, bit(i));
    for (let i = 8; i < 15; i++) p(8, n - 15 + i, bit(i));
    p(8, n - 8, 1);
  };
  formato(0);
  if (v >= 7) {
    let r = v; for (let i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1f25);
    const b = (v << 12) | r;
    for (let i = 0; i < 18; i++) { const a = n - 11 + (i % 3), c = Math.floor(i / 3); p(a, c, (b >>> i) & 1); p(c, a, (b >>> i) & 1); }
  }
  // dados em zigue-zague
  let i = 0;
  for (let dir = n - 1; dir >= 1; dir -= 2) {
    if (dir === 6) dir = 5;
    for (let vert = 0; vert < n; vert++) for (let j = 0; j < 2; j++) {
      const x = dir - j, y = ((dir + 1) & 2) === 0 ? n - 1 - vert : vert;
      if (!fixo[y][x] && i < final.length * 8) { g[y][x] = !!((final[i >>> 3] >>> (7 - (i & 7))) & 1); i++; }
    }
  }
  // máscara: fica a que deixa o desenho mais fácil de ler
  const mascarar = (m) => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!fixo[y][x] && MASCARAS[m](x, y) === 0) g[y][x] = !g[y][x]; };
  let melhor = 0, menor = Infinity;
  for (let m = 0; m < 8; m++) { mascarar(m); formato(m); const t = pontos(g); if (t < menor) { menor = t; melhor = m; } mascarar(m); }
  mascarar(melhor); formato(melhor);
  return g;
}

function pontos(g) {
  const n = g.length; let t = 0, pretos = 0;
  for (const virar of [false, true]) for (let a = 0; a < n; a++) {
    let s = ''; for (let b = 0; b < n; b++) s += (virar ? g[b][a] : g[a][b]) ? '1' : '0';
    for (const m of s.matchAll(/0{5,}|1{5,}/g)) t += m[0].length - 2;
    for (const alvo of ['10111010000', '00001011101']) for (let k = s.indexOf(alvo); k >= 0; k = s.indexOf(alvo, k + 1)) t += 40;
  }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    if (g[y][x]) pretos++;
    if (x + 1 < n && y + 1 < n && g[y][x] === g[y][x + 1] && g[y][x] === g[y + 1][x] && g[y][x] === g[y + 1][x + 1]) t += 3;
  }
  return t + Math.floor(Math.abs((pretos / (n * n)) * 100 - 50) / 5) * 10;
}

// sempre preto no branco, com a margem que as câmeras precisam (vale também no tema escuro)
export function qrSvg(texto) {
  const g = qr(texto), n = g.length + 8;
  const d = g.flatMap((l, y) => l.map((c, x) => (c ? `M${x + 4} ${y + 4}h1v1h-1z` : ''))).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h${n}v${n}H0z"/><path fill="#000" d="${d}"/></svg>`;
}
