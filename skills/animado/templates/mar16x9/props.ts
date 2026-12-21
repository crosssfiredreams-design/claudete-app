// Modelos do episódio "Imortal no Mar": canoas, navios, botes, baleia, iceberg, Titanic, navio da Marinha, Trieste,
// ilhas, palmeiras, cabanas, fundo do mar e objetos pequenos. Proa sempre em +z.
import * as THREE from "three";
import { toon, GRADMAP } from "./chars";
import { V, mesh, box, cyl, sph, canvasTex, toonMap, basic, rnd, setSeed, wood, textTex, HAND, sprite, NOINK } from "./util";

const outline = (pts: [number, number][]) => { const s = new THREE.Shape(); pts.forEach(([x, z], i) => (i ? s.lineTo(x, -z) : s.moveTo(x, -z))); s.closePath(); return s; };
/** casco: contorno visto de cima (x,z), extrudado na vertical, fundo mais estreito */
const hullGeo = (pts: [number, number][], h: number, bottomScale = 0.62, y0 = 0) => {
  const g = new THREE.ExtrudeGeometry(outline(pts), { depth: h, bevelEnabled: false, curveSegments: 16 });
  g.rotateX(-Math.PI / 2); // extrusão vira +y
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); const u = y / h; const s = bottomScale + (1 - bottomScale) * Math.sqrt(Math.max(0, u)); p.setX(i, p.getX(i) * s); p.setZ(i, p.getZ(i) * (0.9 + 0.1 * u)); p.setY(i, y + y0); }
  g.computeVertexNormals();
  return g;
};
const ring = (pts: [number, number][], inset: number, h: number, y0: number) => {
  const s = outline(pts);
  const inner = new THREE.Path(); pts.slice().reverse().forEach(([x, z], i) => { const xx = x * (1 - inset / 2.6), zz = z * (1 - inset / 12); i ? inner.lineTo(xx, -zz) : inner.moveTo(xx, -zz); });
  s.holes.push(inner);
  const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 16 }); g.rotateX(-Math.PI / 2); g.translate(0, y0, 0);
  return g;
};
const flatShape = (pts: [number, number][], y: number, sc = 1) => { const g = new THREE.ShapeGeometry(outline(pts.map(([x, z]) => [x * sc, z * sc]))); g.rotateX(-Math.PI / 2); g.translate(0, y, 0); return g; };

// ------------------------------------------------------------------ canoa de casco duplo (polinésia)
export const crabSailTex = (col: string, stripe: string) => canvasTex(256, 256, (g) => {
  g.fillStyle = col; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = stripe; g.lineWidth = 10; for (let y = 30; y < 256; y += 44) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y + 20); g.stroke(); }
  g.strokeStyle = "rgba(60,30,10,.35)"; g.lineWidth = 3; for (let x = 0; x < 256; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
});
export type CanoeOpts = { len?: number; sailCol?: string; stripe?: string; hull?: string; sails?: number };
export class Canoe {
  g = new THREE.Group(); mast = new THREE.Group(); deckY = 0.52; len: number;
  constructor(o: CanoeOpts = {}) {
    const len = (this.len = o.len ?? 9), hullC = toon(o.hull ?? "#7a4a2a"), dark = toon("#4a2c18");
    for (const s of [-1, 1]) {
      const hull = mesh(new THREE.CapsuleGeometry(0.36, len - 0.8, 6, 16), hullC, V(s * 1.15, 0.12, 0)); hull.rotation.x = Math.PI / 2; hull.scale.set(1, 1, 0.85); this.g.add(hull);
      const gun = mesh(box(0.5, 0.08, len - 1.4), dark, V(s * 1.15, 0.42, 0)); this.g.add(gun);
      for (const e of [-1, 1]) { const tip = mesh(new THREE.ConeGeometry(0.2, 1.0, 10), hullC, V(s * 1.15, 0.6, e * (len / 2 - 0.2))); tip.rotation.x = e * 0.9; this.g.add(tip); }
    }
    this.g.add(mesh(box(2.4, 0.1, len * 0.5), wood("#b8874f", "rgba(70,40,20,.4)", [1, 2]), V(0, this.deckY - 0.05, -0.3)));
    for (const z of [-len * 0.32, -len * 0.08, len * 0.16, len * 0.34]) this.g.add(mesh(cyl(0.07, 0.07, 3.0, 8), dark, V(0, 0.47, z)).rotateZ(Math.PI / 2) as THREE.Mesh);
    // mastro com vela em garra de caranguejo (pode tombar: this.mast)
    const sails = o.sails ?? 1;
    for (let k = 0; k < sails; k++) {
      const m = k === 0 ? this.mast : new THREE.Group();
      m.position.set(0, this.deckY, sails === 1 ? 0.6 : (k === 0 ? 1.6 : -1.6));
      m.add(mesh(cyl(0.06, 0.08, 5.2, 8), dark, V(0, 2.6, 0)));
      const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(-2.4, 2.8, -2.0, 6.2); sh.quadraticCurveTo(-0.6, 4.2, 0.4, 6.6); sh.quadraticCurveTo(0.9, 3.0, 0, 0);
      const sg = new THREE.ShapeGeometry(sh, 16);
      const sail = mesh(sg, new THREE.MeshToonMaterial({ map: crabSailTex(o.sailCol ?? "#d8c39a", o.stripe ?? "#a8562e"), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 0.4, 0));
      sail.rotation.y = Math.PI / 2 - 0.35; sail.name = "sail"; m.add(sail);
      const spar = (a: [number, number], b: [number, number]) => { const dx = b[0] - a[0], dy = b[1] - a[1]; const c = mesh(cyl(0.04, 0.04, Math.hypot(dx, dy), 6), dark, V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)); c.rotation.z = -Math.atan2(dx, dy); sail.add(c); };
      spar([0, 0], [-2.0, 6.2]); spar([0, 0], [0.4, 6.6]);
      if (k > 0) this.g.add(m);
    }
    this.g.add(this.mast);
    const paddle = mesh(box(0.12, 0.08, 3.0), dark, V(0.9, 0.7, -len / 2 - 0.4)); paddle.rotation.x = 0.4; this.g.add(paddle);
    this.g.add(mesh(box(0.35, 0.04, 0.8), dark, V(0.9, 0.08, -len / 2 - 1.6)));
  }
}

// ------------------------------------------------------------------ navio a vela (caravela / pirata / baleeiro / Endurance)
const crossSail = (col: string, cross: boolean) => canvasTex(256, 256, (g) => {
  g.fillStyle = col; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = "rgba(90,70,50,.25)"; g.lineWidth = 3; for (let x = 0; x < 256; x += 36) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
  if (cross) {
    g.fillStyle = "#c22a26"; g.translate(128, 128);
    for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-14, 0); g.lineTo(-40, -92); g.lineTo(40, -92); g.lineTo(14, 0); g.closePath(); g.fill(); g.rotate(Math.PI / 2); }
    g.fillStyle = "#ffffff"; g.fillRect(-5, -70, 10, 140); g.fillRect(-70, -5, 140, 10);
  }
});
const flagTex = (kind: string) => canvasTex(240, 160, (g) => {
  if (kind === "pirate") {
    g.fillStyle = "#121014"; g.fillRect(0, 0, 240, 160); g.fillStyle = "#f2efe6";
    g.beginPath(); g.ellipse(120, 64, 30, 28, 0, 0, Math.PI * 2); g.fill(); g.fillRect(104, 80, 32, 22);
    g.fillStyle = "#121014"; g.beginPath(); g.arc(109, 62, 8, 0, 7); g.arc(131, 62, 8, 0, 7); g.fill();
    g.strokeStyle = "#f2efe6"; g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.moveTo(70, 112); g.lineTo(170, 146); g.moveTo(170, 112); g.lineTo(70, 146); g.stroke();
  } else if (kind === "pt") { g.fillStyle = "#f2efe6"; g.fillRect(0, 0, 240, 160); g.fillStyle = "#c22a26"; g.fillRect(100, 0, 40, 160); g.fillRect(0, 60, 240, 40); }
  else if (kind === "us") { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f4f4" : "#b8282c"; g.fillRect(0, i * 12.3, 240, 12.3); } g.fillStyle = "#2a3a7a"; g.fillRect(0, 0, 100, 86); }
  else if (kind === "uk") { g.fillStyle = "#c22a26"; g.fillRect(0, 0, 240, 160); g.fillStyle = "#2a3a7a"; g.fillRect(0, 0, 110, 76); g.fillStyle = "#f4f4f4"; g.fillRect(45, 0, 20, 76); g.fillRect(0, 28, 110, 20); }
  else { g.fillStyle = "#c22a26"; g.fillRect(0, 0, 240, 160); }
});
export type ShipOpts = { hull?: string; stripe?: string; sail?: string; cross?: boolean; flag?: string; masts?: number; name?: string; furled?: boolean; tryworks?: boolean; boats?: boolean; cannons?: boolean };
export class Ship {
  g = new THREE.Group(); deckY = 2.0; sails: THREE.Mesh[] = []; flagM: THREE.Mesh | null = null; masts: THREE.Group[] = []; lanterns: THREE.Mesh[] = [];
  static PTS: [number, number][] = [[0, 11.5], [1.6, 9.5], [2.5, 6], [2.7, 1], [2.6, -5], [2.3, -8.6], [1.9, -9.4], [-1.9, -9.4], [-2.3, -8.6], [-2.6, -5], [-2.7, 1], [-2.5, 6], [-1.6, 9.5]];
  constructor(o: ShipOpts = {}) {
    const hullC = toon(o.hull ?? "#6a4226"), stripe = toon(o.stripe ?? "#c9a24a");
    this.g.add(mesh(hullGeo(Ship.PTS, 3.2, 0.5, -1.2), hullC, V(0, 0, 0)));
    this.g.add(mesh(ring(Ship.PTS, 0.25, 0.7, 2.0), hullC, V(0, 0, 0)));
    const st = mesh(hullGeo(Ship.PTS, 0.22, 1, 1.3), stripe, V(0, 0, 0)); st.scale.set(1.012, 1, 1.004); this.g.add(st);
    this.g.add(mesh(flatShape(Ship.PTS, this.deckY + 0.02, 0.97), wood("#b08455", "rgba(70,40,20,.45)", [3, 6]), V(0, 0, 0)));
    // castelo de popa (convés alto atrás) e escadinha
    this.g.add(mesh(box(4.6, 1.5, 4.2), hullC, V(0, this.deckY + 0.75, -7.2)));
    this.g.add(mesh(box(4.4, 0.08, 4.0), wood("#b08455"), V(0, this.deckY + 1.52, -7.2)));
    for (let i = 0; i < 4; i++) this.g.add(mesh(box(1.0, 0.1, 0.3), wood("#8a6238"), V(1.6, this.deckY + 0.3 + i * 0.36, -4.9 - i * 0.3)));
    this.g.add(mesh(box(3.0, 0.9, 2.4), hullC, V(0, this.deckY + 0.45, 8.0)));
    // gurupés
    const bs = mesh(cyl(0.12, 0.16, 6, 8), toon("#4a2c18"), V(0, this.deckY + 1.6, 12.6)); bs.rotation.x = Math.PI / 2 - 0.35; this.g.add(bs);
    // mastros e velas
    const nm = o.masts ?? 3, mz = nm === 3 ? [5.0, 0.2, -5.0] : [3.5, -2.5];
    const sailTex = crossSail(o.sail ?? "#efe6d2", !!o.cross);
    mz.forEach((z, i) => {
      const m = new THREE.Group(); m.position.set(0, this.deckY, z); this.g.add(m); this.masts.push(m);
      const H = i === 1 || nm === 2 ? 14 : 11.5;
      m.add(mesh(cyl(0.16, 0.24, H, 10), toon("#5a3820"), V(0, H / 2, 0)));
      m.add(mesh(cyl(0.6, 0.55, 0.35, 12), toon("#5a3820"), V(0, H * 0.72, 0)));
      for (const [yy, w] of [[H * 0.42, 6.4], [H * 0.8, 4.6]] as [number, number][]) {
        m.add(mesh(cyl(0.08, 0.08, w + 0.6, 6), toon("#4a2c18"), V(0, yy + 2.0, 0)).rotateZ(Math.PI / 2) as THREE.Mesh);
        if (o.furled) { m.add(mesh(cyl(0.22, 0.22, w, 8), toon(o.sail ?? "#efe6d2"), V(0, yy + 1.85, 0)).rotateZ(Math.PI / 2) as THREE.Mesh); continue; }
        const sg = new THREE.PlaneGeometry(w, 3.8, 8, 6);
        const p = sg.attributes.position as THREE.BufferAttribute;
        for (let k = 0; k < p.count; k++) { const x = p.getX(k) / (w / 2), y = p.getY(k) / 1.9; p.setZ(k, (1 - x * x) * (1 - y * y * 0.5) * 0.9); }
        sg.computeVertexNormals();
        const s = mesh(sg, new THREE.MeshToonMaterial({ map: sailTex, gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, yy, 0.25)); m.add(s); this.sails.push(s);
      }
    });
    if (o.flag) {
      const top = this.masts[nm === 3 ? 1 : 0]; const H = 14;
      const f = mesh(new THREE.PlaneGeometry(1.8, 1.2, 8, 2), new THREE.MeshToonMaterial({ map: flagTex(o.flag), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, H + 0.2, -0.95));
      f.rotation.y = Math.PI / 2; top.add(f); this.flagM = f;
    }
    // cordas (estais)
    for (const m of this.masts) for (const s of [-1, 1]) {
      const a = V(s * 2.5, this.deckY + 0.5, m.position.z - 0.6), b = V(0, this.deckY + 10.5, m.position.z);
      const c = mesh(cyl(0.025, 0.025, a.distanceTo(b), 4), toon("#3a2a1c"), a.clone().add(b).multiplyScalar(0.5)); c.lookAt(b); c.rotateX(Math.PI / 2); this.g.add(c);
    }
    if (o.cannons) for (const s of [-1, 1]) for (const z of [-3, 0, 3]) { const c = mesh(cyl(0.16, 0.2, 1.4, 12), toon("#2a2a2e"), V(s * 2.65, this.deckY + 0.55, z)); c.rotation.z = s * Math.PI / 2; this.g.add(c); this.g.add(mesh(box(0.6, 0.35, 0.7), wood("#6a4226"), V(s * 1.9, this.deckY + 0.18, z))); }
    if (o.tryworks) { this.g.add(mesh(box(1.8, 1.1, 1.6), toon("#9a4a34"), V(0, this.deckY + 0.55, 6.2))); this.g.add(mesh(cyl(0.25, 0.25, 1.2, 10), toon("#2a2a2e"), V(0.4, this.deckY + 1.6, 6.2))); }
    if (o.boats) for (const s of [-1, 1]) { const b = new Boat({ col: "#e8e0cc", len: 5 }); b.g.scale.setScalar(0.8); b.g.position.set(s * 3.1, this.deckY + 1.2, -1.5); this.g.add(b.g); }
    if (o.name) {
      const t = mesh(new THREE.PlaneGeometry(3.4, 0.5), new THREE.MeshBasicMaterial({ map: textTex([o.name], 512, 76, o.hull ?? "#6a4226", "#e8d8a8", 52, "900 {s}px Georgia, serif"), toneMapped: true }), V(0, 2.5, -9.38), { cast: false, noink: true });
      t.rotation.y = Math.PI; this.g.add(t);
    }
    for (const z of [-9.6]) { const l = mesh(sph(0.2, 10, 8), basic("#ffcf7a"), V(0, this.deckY + 2.2, z), { noink: true, cast: false }); this.g.add(l); this.lanterns.push(l); }
  }
}

// ------------------------------------------------------------------ bote aberto (baleeiro, salva-vidas, James Caird)
export class Boat {
  g = new THREE.Group(); floorY = 0.18; len: number;
  constructor(o: { col?: string; len?: number; inner?: string } = {}) {
    const L = (this.len = o.len ?? 6), B = 0.85;
    const pts: [number, number][] = [];
    for (let i = 0; i <= 20; i++) { const a = (i / 20) * Math.PI; pts.push([Math.sin(a) * B, Math.cos(a) * L / 2]); }
    for (let i = 1; i < 20; i++) { const a = Math.PI + (i / 20) * Math.PI; pts.push([Math.sin(a) * B, Math.cos(a) * L / 2]); }
    const c = toon(o.col ?? "#d8cfb8");
    this.g.add(mesh(hullGeo(pts, 0.55, 0.45, -0.45), c, V(0, 0, 0)));
    this.g.add(mesh(ring(pts, 0.14, 0.45, 0.1), c, V(0, 0, 0)));
    this.g.add(mesh(flatShape(pts, this.floorY, 0.9), toon(o.inner ?? "#9a7a52"), V(0, 0, 0), { cast: false }));
    for (const z of [-L * 0.25, 0, L * 0.25]) this.g.add(mesh(box(B * 1.7, 0.06, 0.28), wood("#8a6238"), V(0, 0.36, z)));
    this.g.add(mesh(box(0.06, 0.12, L * 0.96), toon("#5a3820"), V(B * 0.98, 0.55, 0)));
    this.g.add(mesh(box(0.06, 0.12, L * 0.96), toon("#5a3820"), V(-B * 0.98, 0.55, 0)));
  }
}

// ------------------------------------------------------------------ cachalote
export const whale = () => {
  const g = new THREE.Group(), skin = toon("#4a5566"), belly = toon("#8a93a0");
  const head = mesh(new THREE.CapsuleGeometry(2.0, 5.5, 8, 16), skin, V(0, 0, 4.5)); head.rotation.x = Math.PI / 2; head.scale.set(1.0, 1.2, 1); g.add(head);
  const body = mesh(new THREE.CapsuleGeometry(1.9, 4, 8, 16), skin, V(0, -0.2, -1.5)); body.rotation.x = Math.PI / 2; g.add(body);
  const tail = mesh(new THREE.ConeGeometry(1.8, 7, 14), skin, V(0, -0.3, -7.5)); tail.rotation.x = -Math.PI / 2; g.add(tail);
  const fl = new THREE.Group(); fl.position.set(0, -0.3, -11); fl.name = "fluke"; g.add(fl);
  for (const s of [-1, 1]) { const f = mesh(new THREE.ConeGeometry(1.0, 3.2, 3), skin, V(s * 1.5, 0, -0.5)); f.rotation.set(Math.PI / 2, 0, s * 1.1); f.scale.set(1, 1, 0.25); fl.add(f); }
  const jaw = mesh(box(0.8, 0.5, 6), belly, V(0, -2.2, 4.5)); g.add(jaw);
  for (const s of [-1, 1]) { const e = mesh(sph(0.18, 10, 8), toon("#121014"), V(s * 1.55, 0.2, 2.6), { cast: false }); g.add(e); const fin = mesh(new THREE.ConeGeometry(0.6, 2, 3), skin, V(s * 2.0, -1.0, 1.5)); fin.rotation.set(0.4, 0, s * 1.9); fin.scale.z = 0.3; g.add(fin); }
  const hump = mesh(new THREE.ConeGeometry(0.6, 1.0, 8), skin, V(0, 1.9, -2.5)); g.add(hump);
  return g;
};

// ------------------------------------------------------------------ iceberg
export const iceberg = (sx = 20, sy = 14, sz = 16, sd = 5) => {
  setSeed(sd);
  const geo = new THREE.IcosahedronGeometry(1, 2), p = geo.attributes.position as THREE.BufferAttribute;
  const n = (x: number, y: number, z: number) => Math.sin(x * 3.1 + sd) * 0.12 + Math.cos(y * 4.3 + z * 2.2) * 0.1 + Math.sin(z * 5.1 + x * 1.7) * 0.06;
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.multiplyScalar(1 + n(v.x, v.y, v.z)); if (v.y > 0.55) v.y = 0.55 + (v.y - 0.55) * 1.8; p.setXYZ(i, v.x * sx, v.y * sy, v.z * sz); }
  const g2 = geo; g2.computeVertexNormals();
  return mesh(g2, toon("#e6f2fb"), V(0, 0, 0));
};

// ------------------------------------------------------------------ Titanic (estilizado)
export const titanic = () => {
  const g = new THREE.Group();
  const pts: [number, number][] = [[0, 40], [3.2, 34], [4.4, 24], [4.6, 0], [4.5, -28], [3.6, -36], [0, -38.5], [-3.6, -36], [-4.5, -28], [-4.6, 0], [-4.4, 24], [-3.2, 34]];
  g.add(mesh(hullGeo(pts, 9, 0.7, -3), toon("#17161a"), V(0, 0, 0)));
  const red = mesh(hullGeo(pts, 3, 0.68, -3), toon("#9a2a24"), V(0, 0, 0)); red.scale.set(1.01, 1, 1.004); g.add(red);
  const wb = mesh(hullGeo(pts, 0.4, 1, 5.4), toon("#f2efe6"), V(0, 0, 0)); wb.scale.set(1.008, 1, 1.003); g.add(wb);
  g.add(mesh(flatShape(pts, 6.02, 0.98), wood("#c9a878"), V(0, 0, 0)));
  const winTex = canvasTex(512, 64, (c) => { c.fillStyle = "#000"; c.fillRect(0, 0, 512, 64); for (let x = 6; x < 512; x += 14) for (const y of [14, 40]) { c.fillStyle = Math.sin(x * 7.1 + y) > -0.6 ? "#ffd98a" : "#2a2418"; c.fillRect(x, y, 6, 8); } });
  winTex.wrapS = THREE.RepeatWrapping; winTex.repeat.set(4, 1);
  for (const s of [-1, 1]) { const w = mesh(new THREE.PlaneGeometry(56, 2.6), new THREE.MeshBasicMaterial({ map: winTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), V(s * 4.62, 2.2, -2), { cast: false, noink: true }); w.rotation.y = s * Math.PI / 2; w.name = "windows"; g.add(w); }
  const sup = toon("#f2efe6");
  g.add(mesh(box(7.2, 2.6, 52), sup, V(0, 7.3, -4)));
  g.add(mesh(box(6.4, 2.2, 40), sup, V(0, 9.7, -4)));
  for (const s of [-1, 1]) { const w = mesh(new THREE.PlaneGeometry(50, 1.6), new THREE.MeshBasicMaterial({ map: winTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), V(s * 3.62, 7.4, -4), { cast: false, noink: true }); w.rotation.y = s * Math.PI / 2; w.name = "windows"; g.add(w); }
  for (let i = 0; i < 4; i++) {
    const z = 14 - i * 10.5;
    const f = mesh(cyl(1.5, 1.6, 8, 20), toon("#d9a441"), V(0, 14.5, z)); f.scale.z = 1.25; f.rotation.x = -0.12; g.add(f);
    const top = mesh(cyl(1.52, 1.52, 1.6, 20), toon("#17161a"), V(0, 18.0, z - 0.45)); top.scale.z = 1.25; top.rotation.x = -0.12; g.add(top);
  }
  for (const z of [30, -30]) g.add(mesh(cyl(0.18, 0.22, 22, 8), toon("#3a2a1c"), V(0, 17, z)));
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const b = new Boat({ col: "#f2efe6", len: 5 }); b.g.scale.setScalar(0.8); b.g.position.set(s * 3.3, 11.1, 10 - i * 4.4); g.add(b.g); }
  return g;
};

// ------------------------------------------------------------------ navio da Marinha (1960) e o Trieste
export const navyShip = () => {
  const g = new THREE.Group(), gray = toon("#7d8590"), dk = toon("#4f5660");
  const pts: [number, number][] = [[0, 22], [3.4, 15], [4.3, 6], [4.4, -12], [4.0, -18], [-4.0, -18], [-4.4, -12], [-4.3, 6], [-3.4, 15]];
  g.add(mesh(hullGeo(pts, 5, 0.6, -2), gray, V(0, 0, 0)));
  g.add(mesh(ring(pts, 0.3, 0.9, 3.0), gray, V(0, 0, 0)));
  g.add(mesh(flatShape(pts, 3.02, 0.97), toon("#6a6f78"), V(0, 0, 0)));
  g.add(mesh(box(6.0, 3.4, 8), gray, V(0, 4.7, 4)));
  g.add(mesh(box(5.2, 1.8, 5), gray, V(0, 7.2, 4.6)));
  for (let i = 0; i < 6; i++) g.add(mesh(box(0.7, 0.5, 0.06), basic("#2a3a4a"), V(-1.9 + i * 0.76, 7.4, 7.12), { noink: true, cast: false }));
  g.add(mesh(cyl(0.18, 0.18, 9, 8), dk, V(0, 11.5, 4.6)));
  g.add(mesh(box(2.4, 0.15, 0.4), dk, V(0, 14.5, 4.6)));
  g.add(mesh(cyl(0.9, 1.1, 2.4, 14), dk, V(0, 7.4, -1.5)));
  const boom = mesh(cyl(0.15, 0.2, 10, 8), dk, V(2.6, 7.5, -10)); boom.rotation.set(0.7, 0, -0.5); g.add(boom);
  const hn = mesh(new THREE.PlaneGeometry(2.6, 1.4), new THREE.MeshBasicMaterial({ map: textTex(["21"], 256, 140, "#7d8590", "#f4f4f4", 110, "900 {s}px Helvetica"), toneMapped: true }), V(3.9, 1.7, 14), { noink: true, cast: false });
  hn.rotation.y = Math.PI / 2 + 0.25; g.add(hn);
  const f = mesh(new THREE.PlaneGeometry(1.5, 1.0), new THREE.MeshToonMaterial({ map: flagTex("us"), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 3.2 + 2.6, -17.8)); f.rotation.y = Math.PI / 2; g.add(f);
  g.add(mesh(cyl(0.04, 0.04, 3, 6), dk, V(0, 3 + 1.5, -18)));
  return g;
};
export const trieste = () => {
  const g = new THREE.Group(), gray = toon("#9aa0a8"), dk = toon("#5a6068");
  const fl = mesh(new THREE.CapsuleGeometry(1.9, 11, 8, 20), gray, V(0, 0, 0)); fl.rotation.x = Math.PI / 2; g.add(fl);
  g.add(mesh(box(1.5, 2.0, 3.0), dk, V(0, 2.4, 0.8)));
  g.add(mesh(box(1.6, 0.12, 3.2), gray, V(0, 3.4, 0.8)));
  g.add(mesh(box(3.6, 0.1, 9), toon("#7a8088"), V(0, 1.95, 0)));
  const tx = mesh(new THREE.PlaneGeometry(3.6, 0.7), new THREE.MeshBasicMaterial({ map: textTex(["TRIESTE"], 512, 100, "#5a6068", "#f4f4f4", 72, "900 {s}px Helvetica"), toneMapped: true }), V(0.77, 2.6, 0.8), { noink: true, cast: false });
  tx.rotation.y = Math.PI / 2; tx.scale.set(0.8, 0.8, 1); g.add(tx);
  const tx2 = tx.clone(); tx2.position.x = -0.77; tx2.rotation.y = -Math.PI / 2; g.add(tx2);
  const gond = new THREE.Group(); gond.position.set(0, -2.9, 0.6); gond.name = "gondola"; g.add(gond);
  gond.add(mesh(sph(1.1, 28, 20), dk, V(0, 0, 0)));
  gond.add(mesh(cyl(0.55, 0.55, 1.3, 10), dk, V(0, 1.0, 0)));
  const win = mesh(cyl(0.16, 0.24, 0.3, 16), toon("#3a4048"), V(0, 0.1, 1.05)); win.rotation.x = Math.PI / 2; gond.add(win);
  const glass = mesh(new THREE.CircleGeometry(0.15, 16), basic("#ffe6a0"), V(0, 0.1, 1.21), { noink: true, cast: false }); glass.name = "glass"; gond.add(glass);
  for (const s of [-1, 1]) { const L = mesh(cyl(0.12, 0.2, 0.4, 10), dk, V(s * 0.9, -0.2, 0.7)); L.rotation.x = Math.PI / 2; gond.add(L); }
  return g;
};

// ------------------------------------------------------------------ terra: palmeira, cabana, ilha, morro
export const palm = (h = 6, lean = 0.25, sd = 1) => {
  const g = new THREE.Group(); setSeed(sd);
  const trunkM = toon("#8a6a4a"); let p = V(0, 0, 0); const n = 7;
  for (let i = 0; i < n; i++) {
    const u = (i + 1) / n, q = V(Math.sin(u * 1.3) * lean * h * 0.6, u * h, 0);
    const c = mesh(cyl(0.16 - i * 0.012, 0.2 - i * 0.012, p.distanceTo(q) + 0.05, 8), trunkM, p.clone().add(q).multiplyScalar(0.5));
    c.lookAt(q); c.rotateX(Math.PI / 2); g.add(c); p = q;
  }
  const crown = new THREE.Group(); crown.position.copy(p); crown.name = "crown"; g.add(crown);
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + rnd() * 0.3;
    const leaf = new THREE.Group(); leaf.rotation.y = a; crown.add(leaf);
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(1.2, 0.5, 2.8, -0.9); sh.quadraticCurveTo(1.2, 0.05, 0, -0.12);
    const l = mesh(new THREE.ShapeGeometry(sh, 8), new THREE.MeshToonMaterial({ color: i % 2 ? "#3f8f3a" : "#4fa046", gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 0, 0));
    l.rotation.x = -Math.PI / 2 + 0.25; l.rotation.z = 0; leaf.add(l);
    leaf.rotation.z = -0.15 - rnd() * 0.3;
  }
  for (let i = 0; i < 3; i++) crown.add(mesh(sph(0.16, 8, 6), toon("#6a4a2a"), V(Math.cos(i * 2) * 0.2, -0.2, Math.sin(i * 2) * 0.2)));
  return g;
};
export const hut = (w = 3.2, d = 4, sd = 3) => {
  const g = new THREE.Group(); setSeed(sd);
  const post = toon("#6a4a2a");
  for (const x of [-w / 2, w / 2]) for (const z of [-d / 2, 0, d / 2]) g.add(mesh(cyl(0.08, 0.1, 1.9, 6), post, V(x, 0.95, z)));
  g.add(mesh(box(w + 0.2, 0.14, d + 0.2), wood("#a8834f"), V(0, 0.25, 0)));
  const roofTex = canvasTex(256, 256, (c) => { c.fillStyle = "#c9a35a"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 400; i++) { c.strokeStyle = `rgba(${rnd() < 0.5 ? "120,85,40" : "230,200,130"},.5)`; c.lineWidth = 2; const x = rnd() * 256; c.beginPath(); c.moveTo(x, rnd() * 256); c.lineTo(x + (rnd() - 0.5) * 6, rnd() * 256); c.stroke(); } });
  const roof = mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.82, 2.4, 4, 1), toonMap(roofTex), V(0, 3.0, 0)); roof.rotation.y = Math.PI / 4; roof.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); g.add(roof);
  for (let i = 0; i < 2; i++) g.add(mesh(box(w * 0.9, 1.1, 0.06), toonMap(roofTex, "#d8c08a"), V(0, 1.2, -d / 2 + i * 0.01)));
  return g;
};
export const island = (r = 30, h = 14, sd = 7, col = "#4a9a4a") => {
  const g = new THREE.Group(); setSeed(sd);
  g.add(mesh(new THREE.ConeGeometry(r, h, 18, 3), toon(col), V(0, h / 2 - 1.5, 0), { cast: false }));
  g.add(mesh(cyl(r * 1.08, r * 1.18, 1.6, 22), toon("#ecd9a6"), V(0, -0.4, 0), { cast: false }));
  for (let i = 0; i < 8; i++) { const a = rnd() * 6.28; const p = palm(5 + rnd() * 2, 0.3, 30 + i); p.scale.setScalar(1.2); p.position.set(Math.cos(a) * r * 0.95, 0.4, Math.sin(a) * r * 0.95); p.rotation.y = -a + Math.PI / 2; g.add(p); }
  return g;
};
export const roundHill = (r = 60, h = 40, col = "#3f8a44") => {
  const g = new THREE.Group();
  const m = mesh(new THREE.SphereGeometry(r, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), toon(col), V(0, 0, 0), { cast: false }); m.scale.y = h / r; g.add(m);
  setSeed(77);
  for (let i = 0; i < 70; i++) { const a = rnd() * 6.28, d = rnd() * 0.92; const x = Math.cos(a) * d * r, z = Math.sin(a) * d * r; const y = Math.sqrt(Math.max(0, 1 - d * d)) * h; const t = mesh(sph(2.5 + rnd() * 2.5, 8, 6), toon(i % 3 ? "#2f7a3a" : "#4a9a4a"), V(x, y, z), { cast: false }); g.add(t); }
  return g;
};

// ------------------------------------------------------------------ fundo do mar
export const coral = (sd: number) => {
  const g = new THREE.Group(); setSeed(sd);
  const cols = ["#e86a6a", "#f0a04a", "#c96ad0", "#f2d24a", "#5ac0b0"];
  for (let i = 0; i < 6; i++) {
    const c = cols[(sd + i) % cols.length];
    if (i % 3 === 0) { const b = mesh(sph(0.35 + rnd() * 0.3, 10, 8), toon(c), V((rnd() - 0.5) * 1.6, 0.2, (rnd() - 0.5) * 1.6)); b.scale.y = 0.7; g.add(b); }
    else { const br = new THREE.Group(); br.position.set((rnd() - 0.5) * 1.6, 0, (rnd() - 0.5) * 1.6); for (let k = 0; k < 4; k++) { const st = mesh(cyl(0.05, 0.08, 0.6 + rnd() * 0.5, 6), toon(c), V(0, 0.35, 0)); st.rotation.set((rnd() - 0.5) * 0.9, 0, (rnd() - 0.5) * 0.9); br.add(st); } g.add(br); }
  }
  return g;
};
export const kelp = (h: number, sd: number) => { const g = new THREE.Group(); setSeed(sd); for (let i = 0; i < 6; i++) { const k = mesh(box(0.35, h / 6, 0.04), toon("#3f8a5a"), V(0, (i + 0.5) * h / 6, 0)); k.rotation.z = (rnd() - 0.5) * 0.3; k.name = "k" + i; g.add(k); } return g; };
export const fishGeo = (() => { const g = new THREE.ConeGeometry(0.12, 0.42, 6); g.rotateX(Math.PI / 2); return g; })();
export const octopus = () => {
  const g = new THREE.Group(), c = toon("#d0644a");
  const head = mesh(sph(0.22, 16, 12), c, V(0, 0.18, -0.05)); head.scale.set(1, 1.2, 1.1); g.add(head);
  for (const s of [-1, 1]) { const e = mesh(sph(0.045, 8, 6), toon("#fbfaf6"), V(s * 0.09, 0.16, 0.15), { cast: false }); g.add(e); const p = mesh(sph(0.025, 6, 4), toon("#121014"), V(s * 0.09, 0.16, 0.19), { cast: false }); g.add(p); }
  for (let i = 0; i < 8; i++) {
    const arm = new THREE.Group(); arm.rotation.y = (i / 8) * Math.PI * 2; arm.name = "arm"; g.add(arm);
    let parent: THREE.Object3D = arm;
    for (let k = 0; k < 4; k++) { const s = new THREE.Group(); s.position.z = k === 0 ? 0.12 : 0.13; s.name = "seg"; parent.add(s); s.add(mesh(sph(0.055 - k * 0.01, 8, 6), c, V(0, 0, 0.06))); parent = s; }
  }
  return g;
};

// ------------------------------------------------------------------ objetos pequenos
export const pageTex = (lines: string[], opts: { title?: string; sketch?: boolean; size?: number } = {}) => canvasTex(512, 640, (g) => {
  g.fillStyle = "#f3e9cf"; g.fillRect(0, 0, 512, 640);
  g.strokeStyle = "rgba(140,110,70,.35)"; g.lineWidth = 2; for (let y = 120; y < 620; y += 46) { g.beginPath(); g.moveTo(30, y); g.lineTo(482, y); g.stroke(); }
  g.fillStyle = "#2a2440"; g.textAlign = "left"; g.textBaseline = "alphabetic";
  if (opts.title) { g.font = HAND.replace("{s}", "56"); g.fillText(opts.title, 40, 90); }
  g.font = HAND.replace("{s}", String(opts.size ?? 38));
  lines.forEach((l, i) => g.fillText(l, 40, 160 + i * 46));
  if (opts.sketch) { g.strokeStyle = "#2a2440"; g.lineWidth = 4; g.beginPath(); g.ellipse(380, 470, 54, 64, 0, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.arc(362, 460, 5, 0, 7); g.arc(398, 460, 5, 0, 7); g.fill(); g.beginPath(); g.arc(380, 488, 18, 0.2, Math.PI - 0.2); g.stroke(); g.beginPath(); g.moveTo(326, 450); g.quadraticCurveTo(330, 380, 380, 398); g.quadraticCurveTo(436, 384, 436, 456); g.stroke(); }
});
/** livro aberto: duas páginas com textura própria (troca com setPages) */
export class Book {
  g = new THREE.Group(); L: THREE.Mesh; R: THREE.Mesh; flip: THREE.Mesh;
  constructor(cover = "#6a2a24") {
    this.g.add(mesh(box(0.66, 0.03, 0.44), toon(cover), V(0, 0.0, 0)));
    const mk = (x: number) => { const m = mesh(new THREE.PlaneGeometry(0.3, 0.4), new THREE.MeshToonMaterial({ gradientMap: GRADMAP, color: "#ffffff" }), V(x, 0.03, 0), { cast: false }); m.rotation.x = -Math.PI / 2; this.g.add(m); return m; };
    this.L = mk(-0.155); this.R = mk(0.155);
    this.flip = mesh(new THREE.PlaneGeometry(0.3, 0.4), new THREE.MeshToonMaterial({ gradientMap: GRADMAP, color: "#f3e9cf", side: THREE.DoubleSide }), V(0, 0.035, 0), { cast: false });
    this.flip.geometry.translate(0.15, 0, 0); this.flip.rotation.x = -Math.PI / 2; this.flip.visible = false; this.g.add(this.flip);
    for (const x of [-0.155, 0.155]) this.g.add(mesh(box(0.3, 0.025, 0.4), toon("#efe4c6"), V(x, 0.015, 0), { cast: false }));
  }
  setPages(l: THREE.Texture, r: THREE.Texture) { (this.L.material as THREE.MeshToonMaterial).map = l; (this.R.material as THREE.MeshToonMaterial).map = r; (this.L.material as THREE.Material).needsUpdate = true; (this.R.material as THREE.Material).needsUpdate = true; }
}
export const closedBook = (col: string, title?: string) => {
  const g = new THREE.Group();
  g.add(mesh(box(0.32, 0.07, 0.44), toon(col), V(0, 0.035, 0)));
  g.add(mesh(box(0.3, 0.06, 0.42), toon("#efe4c6"), V(0.012, 0.035, 0), { cast: false }));
  if (title) { const t = mesh(new THREE.PlaneGeometry(0.26, 0.36), new THREE.MeshBasicMaterial({ map: textTex(title.split("\n"), 256, 352, col, "#e8c860", 46, "900 {s}px Georgia, serif"), toneMapped: true }), V(0, 0.071, 0), { noink: true, cast: false }); t.rotation.x = -Math.PI / 2; g.add(t); }
  return g;
};
export const parchment = (tex: THREE.Texture, w = 0.5, h = 0.66) => {
  const g = new THREE.Group();
  const halves: THREE.Mesh[] = [];
  for (const s of [-1, 1]) {
    const geo = new THREE.PlaneGeometry(w / 2, h); geo.translate(s * w / 4, 0, 0);
    const uv = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 0.5 + (s > 0 ? 0.5 : 0));
    const m = mesh(geo, new THREE.MeshToonMaterial({ map: tex, gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 0, 0), { cast: false }); m.name = s < 0 ? "L" : "R"; g.add(m); halves.push(m);
  }
  return g;
};
export const coins = (n: number, sd = 4) => { const g = new THREE.Group(); setSeed(sd); const m = toon("#e8c04a"); for (let i = 0; i < n; i++) { const c = mesh(cyl(0.05, 0.05, 0.015, 12), m, V((rnd() - 0.5) * 0.3 * Math.sqrt(n / 10), 0.008 + Math.floor(i / 6) * 0.016, (rnd() - 0.5) * 0.3 * Math.sqrt(n / 10)), { cast: false }); c.rotation.set((rnd() - 0.5) * 0.3, 0, (rnd() - 0.5) * 0.3); g.add(c); } return g; };
export const coinBag = () => { const g = new THREE.Group(); const b = mesh(sph(0.16, 14, 10), toon("#9a7a4a"), V(0, 0.13, 0)); b.scale.y = 0.9; g.add(b); g.add(mesh(cyl(0.05, 0.08, 0.08, 10), toon("#7a5a34"), V(0, 0.28, 0))); g.add(mesh(new THREE.TorusGeometry(0.06, 0.015, 6, 12), toon("#5a3820"), V(0, 0.25, 0)).rotateX(Math.PI / 2) as THREE.Mesh); const s = mesh(new THREE.PlaneGeometry(0.14, 0.1), new THREE.MeshBasicMaterial({ map: textTex(["600"], 128, 90, "#9a7a4a", "#2a1a10", 60, "900 {s}px Georgia"), toneMapped: true }), V(0, 0.14, 0.155), { noink: true, cast: false }); g.add(s); return g; };
export const rat = () => { const g = new THREE.Group(), c = toon("#7a7480"); const b = mesh(sph(0.09, 12, 8), c, V(0, 0.07, 0)); b.scale.set(0.9, 0.8, 1.4); g.add(b); g.add(mesh(sph(0.06, 10, 8), c, V(0, 0.09, 0.13))); for (const s of [-1, 1]) { g.add(mesh(sph(0.03, 8, 6), toon("#e8a0a8"), V(s * 0.04, 0.15, 0.11))); g.add(mesh(sph(0.012, 6, 4), toon("#121014"), V(s * 0.03, 0.1, 0.18), { cast: false })); } const t = mesh(cyl(0.008, 0.012, 0.25, 5), toon("#e8a0a8"), V(0, 0.05, -0.22)); t.rotation.x = 1.3; g.add(t); return g; };
export const sweetPotato = () => { const m = mesh(sph(0.1, 14, 10), toon("#9a3a5a"), V(0, 0, 0)); m.scale.set(0.75, 0.75, 1.7); return m; };
export const dna = () => {
  const g = new THREE.Group();
  for (let i = 0; i < 28; i++) {
    const a = i * 0.45, y = i * 0.12 - 1.7;
    for (const s of [0, Math.PI]) g.add(mesh(sph(0.07, 10, 8), toon(s ? "#5ab0f0" : "#f06a8a"), V(Math.cos(a + s) * 0.4, y, Math.sin(a + s) * 0.4), { cast: false }));
    const r = mesh(cyl(0.02, 0.02, 0.8, 6), toon("#f2d24a"), V(0, y, 0), { cast: false }); r.rotation.z = Math.PI / 2; r.rotation.y = -a; g.add(r);
  }
  return g;
};
export const cannonball = () => { const g = new THREE.Group(); g.add(mesh(sph(0.22, 16, 12), toon("#2a2a2e"), V(0, 0.22, 0))); return g; };
export const chain = (n: number) => { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const l = mesh(new THREE.TorusGeometry(0.04, 0.014, 6, 10), toon("#5a5a62"), V(0, 0, i * 0.07), { cast: false }); l.rotation.y = i % 2 ? Math.PI / 2 : 0; g.add(l); } return g; };
export const laptop = (screen: THREE.Texture) => {
  const g = new THREE.Group();
  g.add(mesh(box(0.4, 0.02, 0.28), toon("#b8bcc4"), V(0, 0.01, 0)));
  const lid = new THREE.Group(); lid.position.set(0, 0.02, -0.14); lid.rotation.x = -0.25; g.add(lid);
  lid.add(mesh(box(0.4, 0.27, 0.012), toon("#b8bcc4"), V(0, 0.135, -0.006)));
  const sc = mesh(new THREE.PlaneGeometry(0.37, 0.23), new THREE.MeshBasicMaterial({ map: screen, toneMapped: false }), V(0, 0.135, 0.002), { noink: true, cast: false }); sc.name = "screen"; lid.add(sc);
  return g;
};
export const phone = (screen: THREE.Texture) => {
  const g = new THREE.Group();
  g.add(mesh(box(0.075, 0.15, 0.01), toon("#1d1a22"), V(0, 0, 0)));
  const sc = mesh(new THREE.PlaneGeometry(0.066, 0.138), new THREE.MeshBasicMaterial({ map: screen, toneMapped: false }), V(0, 0, 0.0055), { noink: true, cast: false }); sc.name = "screen"; g.add(sc);
  return g;
};
export const lantern = () => {
  const g = new THREE.Group();
  g.add(mesh(cyl(0.07, 0.09, 0.03, 10), toon("#3a2a1c"), V(0, 0, 0)));
  g.add(mesh(cyl(0.065, 0.065, 0.16, 10), new THREE.MeshBasicMaterial({ color: "#ffd890", transparent: true, opacity: 0.9, toneMapped: false }), V(0, 0.1, 0), { noink: true, cast: false }));
  g.add(mesh(new THREE.ConeGeometry(0.08, 0.06, 10), toon("#3a2a1c"), V(0, 0.21, 0)));
  g.add(mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 10), toon("#3a2a1c"), V(0, 0.26, 0)));
  const gl = sprite("rgba(255,200,110,.9)", 0.9); gl.position.y = 0.1; g.add(gl);
  return g;
};
export const tent = (col = "#d9c9a0") => { const g = new THREE.Group(); const t = mesh(new THREE.ConeGeometry(1.3, 1.6, 4), toon(col), V(0, 0.8, 0)); t.rotation.y = Math.PI / 4; t.scale.set(1, 1, 1.4); g.add(t); g.add(mesh(box(0.5, 0.8, 0.04), toon("#5a4a3a"), V(0, 0.4, 1.32), { cast: false })); return g; };
export const quill = () => { const g = new THREE.Group(); const f = mesh(new THREE.ConeGeometry(0.03, 0.3, 6), toon("#f4f2ea"), V(0, 0.15, 0)); f.scale.z = 0.3; g.add(f); g.add(mesh(cyl(0.004, 0.004, 0.1, 4), toon("#2a2a2e"), V(0, -0.02, 0))); return g; };
export const flask = () => { const g = new THREE.Group(); const b = mesh(box(0.09, 0.13, 0.03), toon("#b8bcc4"), V(0, 0, 0)); g.add(b); g.add(mesh(cyl(0.012, 0.012, 0.03, 8), toon("#7a7e86"), V(0, 0.08, 0))); return g; };
export const choco = () => { const g = new THREE.Group(); g.add(mesh(box(0.12, 0.02, 0.06), toon("#5a3424"), V(0, 0, 0))); g.add(mesh(box(0.08, 0.022, 0.062), toon("#c8b48a"), V(0.03, 0, 0))); return g; };
export const banner = (lines: string[], w: number, h: number, bg: string, fg: string) => {
  const g = new THREE.Group();
  g.add(mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ map: textTex(lines, 512, Math.round(512 * h / w), bg, fg, Math.round(512 * h / w / (lines.length + 0.6)), "900 {s}px Helvetica"), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 0, 0), { cast: false }));
  for (const s of [-1, 1]) g.add(mesh(cyl(0.05, 0.05, h + 2.2, 6), toon("#5a3820"), V(s * (w / 2 + 0.05), -1.1 + 0, 0)));
  return g;
};
export const bird = () => { const g = new THREE.Group(); for (const s of [-1, 1]) { const w = new THREE.Group(); w.name = s < 0 ? "wl" : "wr"; const m = mesh(box(0.7, 0.03, 0.18), toon("#2a2a30"), V(s * 0.35, 0, 0), { cast: false }); w.add(m); g.add(w); } g.add(mesh(sph(0.09, 8, 6), toon("#2a2a30"), V(0, 0, 0), { cast: false })); return g; };
export { NOINK };
