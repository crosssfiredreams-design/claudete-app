// Peças 3D feitas por código: nau, letreiro e a estrada que se divide no estreito.
import * as THREE from "three";
import { Cena, clamp, fundo, lerp, rnd, ss } from "./motor";

// nau: comprimento 1, proa em +x
export const navio = () => {
  const g = new THREE.Group(), pad = (c: string, r = 0.8) => new THREE.MeshStandardMaterial({ color: c, roughness: r, side: THREE.DoubleSide });
  const s = new THREE.Shape(); s.moveTo(-0.5, 0.3); s.lineTo(-0.46, 0.02); s.quadraticCurveTo(-0.3, -0.1, 0, -0.1); s.quadraticCurveTo(0.34, -0.1, 0.52, 0.22); s.lineTo(0.3, 0.2); s.lineTo(0.26, 0.11); s.lineTo(-0.16, 0.11); s.lineTo(-0.2, 0.3); s.closePath();
  const casco = new THREE.ExtrudeGeometry(s, { depth: 0.26, bevelEnabled: false, steps: 6 }), p = casco.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) - 0.13, y = p.getY(i); p.setZ(i, z * (1 - Math.pow(clamp((x + 0.1) / 0.64), 2) * 0.92) * lerp(0.45, 1, clamp((y + 0.1) / 0.2))); }
  casco.computeVertexNormals(); g.add(new THREE.Mesh(casco, pad("#7a4422")));
  const faixa = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.025, 0.268), pad("#d79a3a")); faixa.position.set(-0.13, 0.075, 0); g.add(faixa);
  const vela = (x: number, y: number, w: number, h: number, cruz: boolean) => {
    const cv = document.createElement("canvas"); cv.width = cv.height = 128; const c = cv.getContext("2d")!; c.fillStyle = "#f6ead0"; c.fillRect(0, 0, 128, 128);
    if (cruz) { c.fillStyle = "#c8281e"; c.fillRect(54, 18, 20, 92); c.fillRect(18, 54, 92, 20); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const geo = new THREE.PlaneGeometry(w, h, 10, 8), q = geo.attributes.position;
    for (let i = 0; i < q.count; i++) q.setZ(i, Math.cos((q.getX(i) / w) * Math.PI) * Math.cos((q.getY(i) / h) * Math.PI) * 0.11);
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, side: THREE.DoubleSide, roughness: 0.9, emissive: "#6b5a3c", emissiveIntensity: 0.35 })); m.rotation.y = Math.PI / 2; m.position.set(x + 0.02, y, 0); g.add(m);
  };
  for (const [x, h] of [[0.24, 0.62], [-0.04, 0.8], [-0.32, 0.56]]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.015, h, 6), pad("#4a2c18")); m.position.set(x, 0.08 + h / 2, 0); g.add(m); }
  vela(0.24, 0.42, 0.42, 0.3, false); vela(-0.04, 0.4, 0.54, 0.38, true); vela(-0.04, 0.72, 0.32, 0.18, false); vela(-0.32, 0.46, 0.32, 0.24, false);
  const b = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.07), pad("#d8281c")); b.position.set(-0.13, 0.9, 0); g.add(b);
  const gu = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.012, 0.3, 6), pad("#4a2c18")); gu.rotation.z = -1.1; gu.position.set(0.6, 0.28, 0); g.add(gu);
  g.traverse((o) => { o.castShadow = true; });
  return g;
};

const textoCanvas = (tx: string, cor: string, borda: number) => {
  const cv = document.createElement("canvas"), c = cv.getContext("2d")!, F = "150px Anton"; c.font = F;
  cv.width = Math.ceil(c.measureText(tx).width) + 80; cv.height = 220; c.font = F; c.textAlign = "center"; c.textBaseline = "middle";
  c.lineJoin = "round"; c.lineWidth = borda; c.strokeStyle = "#04101a"; if (borda) c.strokeText(tx, cv.width / 2, 116);
  c.fillStyle = cor; c.fillText(tx, cv.width / 2, 116); return cv;
};
export const placa = (tx: string, cor: string) => {
  const cv = tx === "✕" ? document.createElement("canvas") : textoCanvas(tx, cor, 26);
  if (tx === "✕") { cv.width = cv.height = 220; const c = cv.getContext("2d")!; c.lineCap = "round"; for (const [w, k] of [[62, "#04101a"], [38, cor]] as [number, string][]) { c.lineWidth = w; c.strokeStyle = k; c.beginPath(); c.moveTo(45, 45); c.lineTo(175, 175); c.moveTo(175, 45); c.lineTo(45, 175); c.stroke(); } }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false })); s.userData.r = cv.width / cv.height; s.renderOrder = 5; return s;
};

// estrada que se divide: esquerda VOLTAR, direita SEGUIR
export type Escolha = { e: string; d: string; lado?: number; em?: number };
export const bifurcacao = (t0: number, fim: boolean, es?: Escolha) => (): Cena => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 1920 / 1080, 0.1, 220), fu = fundo(scene);
  fu.base.value.set("#0b1c2c"); fu.halo.value.set("#ff9a4a"); fu.pos.value.set(0.66, 0.66); fu.forca.value = 0.85; scene.fog = new THREE.Fog("#1a2a3a", 28, 95);
  scene.add(new THREE.HemisphereLight("#a8cbea", "#2a2018", 1.3)); const sol = new THREE.DirectionalLight("#ffc890", 3.2); sol.position.set(14, 14, -16); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, far: 70 }); sol.shadow.bias = -0.0006; scene.add(sol);
  const curva = (ps: number[][]) => new THREE.CatmullRomCurve3(ps.map(([x, z]) => new THREE.Vector3(x, 0, z)));
  const tronco = curva([[0, 16], [0, 10], [0, 5], [0, 1]]), esq = curva([[0, 1], [-1.2, -3], [-5, -6.5], [-10, -6], [-13.5, -1.5], [-14.5, 6], [-14.5, 16]]), dir = curva([[0, 1], [1.2, -4], [4, -10], [5, -18], [2.5, -28], [6, -42], [12, -70]]);
  const eixo = [tronco, esq, dir].flatMap((c) => c.getPoints(60));
  const dist = (x: number, z: number) => { let d = 99; for (const p of eixo) d = Math.min(d, Math.hypot(p.x - x, p.z - z)); return d; };
  const n2 = (x: number, z: number) => Math.sin(x * 0.55 + 1.3) * Math.cos(z * 0.47) + 0.55 * Math.sin(x * 1.3 + z * 0.9) + 0.3 * Math.sin(x * 2.9 - z * 2.3);
  const alt = (x: number, z: number) => { const d = dist(x, z); return ss(2.2, 9, d) * (2.4 + 1.8 * n2(x, z) + 1.2 * clamp((Math.abs(x) - 12) / 12) * 2) - 0.35; };
  const geo = new THREE.PlaneGeometry(90, 110, 170, 200); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, -28); const pg = geo.attributes.position, co: number[] = [];
  for (let i = 0; i < pg.count; i++) { const x = pg.getX(i), z = pg.getZ(i), y = alt(x, z) + (rnd(i) - 0.5) * 0.18; pg.setY(i, y); const c = new THREE.Color(y > 3.1 ? "#e8f1f7" : y > 1 ? "#6d6257" : "#4c5a4a").multiplyScalar(0.85 + rnd(i + 9) * 0.3); co.push(c.r, c.g, c.b); }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(co, 3)); const plano = geo.toNonIndexed(); plano.computeVertexNormals();
  const chao = new THREE.Mesh(plano, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 })); chao.receiveShadow = chao.castShadow = true; scene.add(chao);
  const fita = (c: THREE.Curve<THREE.Vector3>, larg: number, y: number, m: THREE.Material, off = 0) => {
    const v: number[] = [], ix: number[] = [], n = 160;
    for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n), g = c.getTangentAt(i / n), nx = -g.z, nz = g.x; for (const k of [-0.5, 0.5]) v.push(p.x + nx * (off + k * larg), y, p.z + nz * (off + k * larg)); if (i < n) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); const q = new THREE.Mesh(g, m); q.receiveShadow = true; scene.add(q);
  };
  const agua = new THREE.MeshStandardMaterial({ color: "#1f6d92", roughness: 0.32, metalness: 0.1, side: THREE.DoubleSide });
  const mE = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), mD = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), mT = new THREE.MeshBasicMaterial({ color: "#ffb52e", side: THREE.DoubleSide });
  ([[tronco, mT, 0], [esq, mE, 0.012], [dir, mD, 0.006]] as [THREE.Curve<THREE.Vector3>, THREE.Material, number][]).forEach(([c, m, h]) => { fita(c, 3.1, 0.02 + h, agua); fita(c, 0.16, 0.06 + h, m); });

  const letreiro = (tx: string, cor: string, x: number, z: number, ry: number) => {
    const g = new THREE.Group(), cv = document.createElement("canvas"); cv.width = 768; cv.height = 300; const c = cv.getContext("2d")!;
    c.fillStyle = cor; c.fillRect(0, 0, 768, 300); c.strokeStyle = "#fff"; c.lineWidth = 14; c.strokeRect(18, 18, 732, 264); c.fillStyle = "#fff"; c.font = "190px Anton"; c.textAlign = "center"; c.textBaseline = "middle"; const lt = c.measureText(tx).width; if (lt > 660) c.font = `${Math.floor(190 * 660 / lt)}px Anton`; c.fillText(tx, 384, 158);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    const m = new THREE.Mesh(new THREE.BoxGeometry(4.6, 1.8, 0.14), [0, 1, 2, 3, 4, 5].map((i) => i === 4 ? new THREE.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: "#ffffff", emissiveIntensity: 0.4 }) : new THREE.MeshStandardMaterial({ color: "#39424a" }))); m.position.y = 3.5; g.add(m);
    for (const px of [-1.6, 1.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 3.6, 8), new THREE.MeshStandardMaterial({ color: "#59636b" })); p.position.set(px, 1.2, -0.1); g.add(p); }
    g.position.set(x, 0, z); g.rotation.y = ry; g.traverse((o) => { o.castShadow = true; }); scene.add(g);
  };
  letreiro(es?.e ?? "VOLTAR", "#1c8a58", -5.2, -1.4, 0.3); letreiro(es?.d ?? "SEGUIR", "#c4362a", 5.4, -2.2, -0.3);
  const nau = navio(); nau.scale.setScalar(2.5); scene.add(nau);
  return {
    scene, camera,
    update: ({ t: tl, dur }) => {
      const t = t0 + tl, k = clamp(tl / dur), chega = fim ? 0.93 : lerp(0.45, 0.93, ss(0, 2.2, tl)), p = tronco.getPointAt(chega);
      nau.position.set(p.x, 0.28 + Math.sin(t * 2) * 0.05, p.z); nau.rotation.set(Math.sin(t * 1.6) * 0.05, Math.PI / 2 + (fim ? Math.sin(t * 1.4) * 0.3 : 0), Math.sin(t * 1.9) * 0.03, "YXZ");
      const aE = fim ? 0.5 + 0.5 * Math.sin(t * 5) : ss(1.0, 1.6, tl), aD = fim ? 1 - aE : 0.25;
      if (es) { // decisão tomada: o caminho escolhido acende e a nau vai por ele
        const kk = es.lado === undefined || es.lado === 2 ? 0 : ss(es.em ?? 0, (es.em ?? 0) + 0.35, tl), pis = 0.5 + 0.5 * Math.sin(t * 5), ce = es.lado === 2 ? 1 : es.lado === 0 ? kk : 0, cd = es.lado === 2 ? 1 : es.lado === 1 ? kk : 0;
        mE.color.set("#38e08e").multiplyScalar(0.25 + 1.4 * lerp(pis, ce, es.lado === 2 ? 1 : kk)); mD.color.set("#ff5a3c").multiplyScalar(0.25 + 1.4 * lerp(1 - pis, cd, es.lado === 2 ? 1 : kk));
        if (kk > 0) { const c = es.lado === 0 ? esq : dir, a = clamp((tl - (es.em ?? 0)) * 0.085, 0, 0.6), q = c.getPointAt(a), g = c.getTangentAt(a), m = ss(0, 0.5, tl - (es.em ?? 0)); nau.position.set(lerp(p.x, q.x, m), nau.position.y, lerp(p.z, q.z, m)); nau.rotation.y = lerp(nau.rotation.y, Math.atan2(-g.z, g.x), m); }
      } else { mE.color.set("#38e08e").multiplyScalar(0.25 + 1.4 * aE); mD.color.set("#ff5a3c").multiplyScalar(0.25 + 1.4 * aD); }
      camera.position.set(lerp(-1.5, 1.5, k) * (fim ? 1 : -1), fim ? lerp(7, 11, k) : lerp(4.2, 6.4, k), fim ? lerp(15, 18, k) : lerp(17, 14.5, k)); camera.lookAt(0, 1.5, -3);
      return { brilho: 0.4, luz: 1.1, radial: 0.1 * (1 - ss(0, 0.35, tl)), cromia: 0.6 };
    },
  };
};
