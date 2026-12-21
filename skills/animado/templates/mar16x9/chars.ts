// Bonecos 3D no padrão dos bonecos da Torre de Pisa (23/11, v3 depois do "ficou robótico"):
// cabeça redonda COR DE PELE com cabelo, corpo de FEIJÃO inteiro na cor da roupa (sem pescoço), braços e pernas de
// palito com COTOVELO e JOELHO (dobram), mãozinha e sapato redondos. Rosto desenhado em canvas na frente da cabeça
// (camada NOINK). Sombreado em degraus + contorno preto do InkPass. Respiração, ginga na caminhada, chapéu que balança.
import * as THREE from "three";
import { NOINK } from "../pisa/ink";

const GRAD = (() => {
  const d = new Uint8Array([170, 225, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat);
  t.minFilter = THREE.NearestFilter; t.magFilter = THREE.NearestFilter; t.needsUpdate = true;
  return t;
})();
const mats = new Map<string, THREE.MeshToonMaterial>();
export const toon = (c: string) => {
  let m = mats.get(c);
  if (!m) { m = new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD }); mats.set(c, m); }
  return m;
};
export const GRADMAP = GRAD;

export type Face = "smile" | "grin" | "laugh" | "shock" | "proud" | "neutral" | "cheer" | "talk" | "angry" | "yell" | "smirk" | "worried" | "dizzy" | "sad";
const INKC = "#241726";
const faceCache = new Map<string, THREE.CanvasTexture>();
/** rosto no estilo dos bonecos da Pisa: olhos ovais pretos com brilho, sobrancelha grossa, boca expressiva */
export const faceTex = (expr: Face, mustache: boolean, blink: number, mouth = 0) => {
  const key = `${expr}|${mustache ? 1 : 0}|${blink}|${mouth}`;
  const hit = faceCache.get(key);
  if (hit) return hit;
  const cv = document.createElement("canvas");
  cv.width = cv.height = 512;
  const g = cv.getContext("2d")!;
  g.fillStyle = INKC; g.strokeStyle = INKC; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17;
  const shut = blink >= 1 || expr === "laugh" || expr === "cheer";
  if (expr === "dizzy") {
    g.lineWidth = 12;
    for (const cx of [190, 322]) { g.beginPath(); for (let a = 0; a < 14; a += 0.2) { const r = 3 + a * 2.4; const x = cx + Math.cos(a) * r, y = 232 + Math.sin(a) * r; a === 0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); }
    g.beginPath(); g.moveTo(206, 360); for (let i = 0; i <= 6; i++) g.lineTo(206 + i * 17, 360 + (i % 2 ? -12 : 12)); g.stroke();
    const t0 = new THREE.CanvasTexture(cv); t0.colorSpace = THREE.SRGBColorSpace; faceCache.set(key, t0); return t0;
  }
  const eye = (x: number, y: number, rx: number, ry: number) => {
    if (shut) { g.beginPath(); g.moveTo(x - rx - 4, y + 6); g.quadraticCurveTo(x, y - ry * 1.0, x + rx + 4, y + 6); g.stroke(); return; }
    const ryy = blink > 0 ? ry * 0.45 : ry;
    g.fillStyle = "#fbfaf6"; g.beginPath(); g.ellipse(x, y, rx * 1.55, ryy * 1.3, 0, 0, Math.PI * 2); g.fill();
    g.lineWidth = 7; g.beginPath(); g.ellipse(x, y, rx * 1.55, ryy * 1.3, 0, 0, Math.PI * 2); g.stroke(); g.lineWidth = 17;
    g.fillStyle = INKC; g.beginPath(); g.ellipse(x, y + ryy * 0.1, rx, ryy, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#ffffff"; g.beginPath(); g.arc(x + rx * 0.3, y - ryy * 0.35, rx * 0.34, 0, Math.PI * 2); g.fill(); g.fillStyle = INKC;
  };
  const big = expr === "shock";
  const mad = expr === "angry" || expr === "yell";
  const ey = 232;
  if (expr === "proud") {
    for (const x of [190, 322]) { g.beginPath(); g.ellipse(x, ey + 8, 24, 22, 0, 0, Math.PI); g.fill(); g.beginPath(); g.moveTo(x - 30, ey + 2); g.lineTo(x + 30, ey + 2); g.stroke(); }
  } else {
    eye(190, ey, big ? 32 : 24, big ? 46 : 34);
    eye(322, ey, big ? 32 : 24, big ? 46 : 34);
  }
  g.lineWidth = 20;
  const bro = (x1: number, y1: number, x2: number, y2: number) => { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); };
  if (big) { bro(152, 138, 222, 124); bro(290, 124, 360, 138); }
  else if (mad) { bro(150, 140, 228, 176); bro(284, 176, 362, 140); }
  else if (expr === "worried" || expr === "sad") { bro(156, 170, 222, 146); bro(290, 146, 356, 170); }
  else if (expr === "smirk") { bro(156, 172, 222, 166); bro(290, 150, 356, 158); }
  else if (expr === "proud") { bro(156, 182, 222, 174); bro(290, 164, 358, 152); }
  else if (expr === "laugh" || expr === "cheer") { bro(156, 162, 222, 150); bro(290, 150, 356, 162); }
  else { bro(156, 172, 222, 166); bro(290, 166, 356, 172); }
  g.lineWidth = 16;
  const my = 352;
  const open = expr === "talk" ? mouth : expr === "yell" ? 0.35 + 0.65 * mouth : 0;
  if (expr === "shock") { g.beginPath(); g.ellipse(256, my + 12, 30, 44, 0, 0, Math.PI * 2); g.fill(); }
  else if (expr === "laugh" || expr === "cheer") {
    g.beginPath(); g.moveTo(188, my - 16); g.quadraticCurveTo(256, my + 118, 324, my - 16); g.closePath(); g.fill();
    g.fillStyle = "#e05a62"; g.beginPath(); g.ellipse(256, my + 44, 32, 18, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INKC;
  } else if (open > 0) {
    g.beginPath(); g.ellipse(256, my + 6, 34, 10 + 30 * open, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#e05a62"; g.beginPath(); g.ellipse(256, my + 10 + 12 * open, 20, 6 + 10 * open, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INKC;
  } else if (expr === "proud") { g.beginPath(); g.moveTo(212, my + 2); g.quadraticCurveTo(270, my + 34, 316, my - 18); g.stroke(); }
  else if (expr === "angry") { g.beginPath(); g.moveTo(222, my + 14); g.quadraticCurveTo(256, my - 6, 290, my + 14); g.stroke(); }
  else if (expr === "worried") { g.beginPath(); g.moveTo(220, my + 12); g.quadraticCurveTo(256, my - 4, 292, my + 12); g.stroke(); }
  else if (expr === "sad") { g.beginPath(); g.moveTo(214, my + 22); g.quadraticCurveTo(256, my - 18, 298, my + 22); g.stroke(); g.fillStyle = "#7fc3f0"; g.beginPath(); g.ellipse(330, 300, 10, 16, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = INKC; }
  else if (expr === "smirk") { g.beginPath(); g.moveTo(214, my + 4); g.quadraticCurveTo(270, my + 30, 316, my - 20); g.stroke(); }
  else if (expr === "neutral") { g.beginPath(); g.moveTo(226, my + 6); g.lineTo(288, my + 6); g.stroke(); }
  else { g.beginPath(); g.moveTo(200, my - 10); g.quadraticCurveTo(256, expr === "grin" ? my + 64 : my + 44, 312, my - 10); g.stroke(); }
  if (mustache) {
    g.beginPath();
    g.moveTo(256, my - 42);
    g.bezierCurveTo(224, my - 66, 180, my - 50, 160, my - 16);
    g.bezierCurveTo(192, my - 26, 226, my - 22, 256, my - 30);
    g.bezierCurveTo(286, my - 22, 320, my - 26, 352, my - 16);
    g.bezierCurveTo(332, my - 50, 288, my - 66, 256, my - 42);
    g.fill();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  faceCache.set(key, t);
  return t;
};

export type Hat = "none" | "panama" | "cap" | "top" | "bowler" | "bun" | "hair" | "curly" | "afro" | "capback" | "buzz" | "beanie" | "tricorn" | "bandana" | "sailor" | "long";
export type Look = { shirt: string; skin?: string; hat?: Hat; hatCol?: string; hair?: string; mustache?: boolean; tie?: string; skirt?: boolean; scale?: number; pants?: string; collar?: boolean;
  armCol?: string; thighCol?: string; shinCol?: string; hands?: string; feet?: string; shorts?: string; belly?: number; label?: string; trim?: string; thumb?: boolean; floral?: boolean; beard?: string; vest?: string; sash?: string; stripes?: string };

const LIMB = "#241726";
const lerp1 = (a: number, b: number, u: number) => a + (b - a) * u;
// corpo de feijão: mais largo embaixo, ombro arredondado
const BEAN = (() => {
  const pts = [[0.0, 0.0], [0.13, 0.015], [0.2, 0.08], [0.225, 0.2], [0.22, 0.34], [0.2, 0.46], [0.165, 0.56], [0.1, 0.62], [0.0, 0.645]].map(([x, y]) => new THREE.Vector2(x, y));
  const g = new THREE.LatheGeometry(pts, 40);
  g.scale(1, 1, 0.82);
  return g;
})();
const DRESS = (() => {
  const pts = [[0.0, 0.0], [0.33, 0.01], [0.3, 0.2], [0.24, 0.4], [0.19, 0.56], [0.12, 0.64], [0.0, 0.66]].map(([x, y]) => new THREE.Vector2(x, y));
  return new THREE.LatheGeometry(pts, 40);
})();
const seg = (len: number, r: number) => { const g = new THREE.CapsuleGeometry(r, len, 4, 10); g.translate(0, -len / 2, 0); return g; };
const G = {
  head: new THREE.SphereGeometry(0.3, 48, 32),
  upperArm: seg(0.22, 0.026), lowerArm: seg(0.22, 0.026),
  thigh: seg(0.27, 0.03), shin: seg(0.27, 0.03),
  hand: new THREE.SphereGeometry(0.058, 16, 12),
  shoe: new THREE.SphereGeometry(0.085, 18, 12),
  face: new THREE.PlaneGeometry(0.52, 0.52),
};

const THICK = (() => { const g = new THREE.CapsuleGeometry(0.062, 0.2, 4, 12); g.translate(0, -0.11, 0); return g; })();
const labelTex = (txt: string) => {
  const cv = document.createElement("canvas"); cv.width = 512; cv.height = 256;
  const g = cv.getContext("2d")!;
  g.fillStyle = "#f4f4f4"; g.textAlign = "center"; g.textBaseline = "middle";
  const [a, b] = txt.split("\n");
  g.font = "900 108px Helvetica, Arial, sans-serif"; g.fillText(a, 256, b ? 72 : 128, 490);
  if (b) g.fillText(b, 256, 190, 490);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const floralMat = (base: string) => {
  const cv = document.createElement("canvas"); cv.width = cv.height = 256;
  const g = cv.getContext("2d")!;
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  const cols = ["#d9478a", "#8a4fc0", "#3f9a5a", "#e8903a", "#4a6fd0"];
  for (let i = 0; i < 26; i++) {
    const x = (i * 97) % 256, y = (i * 61 + (i % 3) * 40) % 256, c = cols[i % cols.length];
    g.fillStyle = c;
    for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; g.beginPath(); g.arc(x + Math.cos(a) * 9, y + Math.sin(a) * 9, 7, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = "#f6d34a"; g.beginPath(); g.arc(x, y, 5, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#3f8a4a"; g.beginPath(); g.ellipse(x + 16, y + 12, 9, 4, 0.6, 0, Math.PI * 2); g.fill();
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 2);
  return new THREE.MeshToonMaterial({ map: t, gradientMap: GRAD });
};
const stripeMat = (a: string, b: string) => {
  const cv = document.createElement("canvas"); cv.width = cv.height = 128;
  const g = cv.getContext("2d")!;
  g.fillStyle = a; g.fillRect(0, 0, 128, 128); g.fillStyle = b;
  for (let y = 0; y < 128; y += 32) g.fillRect(0, y, 128, 14);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 3);
  return new THREE.MeshToonMaterial({ map: t, gradientMap: GRAD });
};
/** braço ou perna de dois pedaços: pivô no ombro/quadril, joelho/cotovelo no meio */
class Limb {
  root = new THREE.Group(); mid = new THREE.Group(); tip = new THREE.Group();
  constructor(parent: THREE.Object3D, a: THREE.BufferGeometry, b: THREE.BufferGeometry, la: number, lb: number, mat: THREE.Material, mat2?: THREE.Material) {
    const m1 = new THREE.Mesh(a, mat), m2 = new THREE.Mesh(b, mat2 ?? mat);
    m1.castShadow = m2.castShadow = true;
    this.root.add(m1); this.mid.position.y = -la; this.root.add(this.mid); this.mid.add(m2);
    this.tip.position.y = -lb; this.mid.add(this.tip);
    parent.add(this.root);
  }
}

export type Pose = {
  t?: number;           // tempo (respiração, balanço)
  walk?: number;        // fase da caminhada (ciclos), undefined = parado
  stride?: number;
  armL?: number; armR?: number;   // abrir o braço pro lado (rad)
  fwdL?: number; fwdR?: number;   // levantar o braço pra frente (rad)
  elbowL?: number; elbowR?: number;
  lean?: number;        // + inclina pra trás
  sit?: number;         // 0..1 sentado (coxa pra frente, joelho dobrado)
  turn?: number;        // gira o tronco (rad)
  hop?: number; squash?: number;  // pulinho (m) e amassada (+ achata, - estica)
  tilt?: number; nod?: number;    // cabeça de lado / pra frente
  face?: Face; blink?: number; mouth?: number;
  legs?: [number, number, number, number]; // coxa E, joelho E, coxa D, joelho D (sobrepõe)
  armRScale?: number;
};

export class Char {
  root = new THREE.Group();
  hips = new THREE.Group();   // tudo que sobe e desce (corpo + cabeça + braços)
  body = new THREE.Group();
  head = new THREE.Group();
  hat = new THREE.Group();
  armL: Limb; armR: Limb; legL: Limb; legR: Limb;
  hold = new THREE.Group(); holdL = new THREE.Group();
  faceMat: THREE.MeshBasicMaterial;
  look: Look;
  constructor(look: Look) {
    this.look = look;
    const skin = look.skin ?? "#ffe0bf";
    const add = <T extends THREE.Mesh>(m: T, parent: THREE.Object3D) => { m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
    // corpo
    const shirtMat = look.floral ? floralMat(look.shirt) : look.stripes ? stripeMat(look.shirt, look.stripes) : toon(look.shirt);
    if (look.skirt) add(new THREE.Mesh(DRESS, shirtMat), this.body);
    else { const b = add(new THREE.Mesh(BEAN, shirtMat), this.body); if (look.belly) b.scale.set(look.belly, 1, look.belly * 1.12); }
    if (look.shorts) {
      const bl = look.belly ?? 1;
      const sh = add(new THREE.Mesh(new THREE.CylinderGeometry(0.228 * bl, 0.205 * bl, 0.24, 32), toon(look.shorts)), this.body);
      sh.position.y = 0.1; sh.scale.z = 0.84 * (look.belly ? 1.12 : 1);
    }
    if (look.vest) {
      const v = add(new THREE.Mesh(new THREE.LatheGeometry([[0.0, 0.0], [0.2, 0.06], [0.232, 0.2], [0.226, 0.34], [0.205, 0.46], [0.17, 0.56], [0.0, 0.58]].map(([x, y]) => new THREE.Vector2(x, y)), 40, -Math.PI * 0.62, Math.PI * 1.24), toon(look.vest)), this.body);
      v.rotation.y = Math.PI; v.scale.set(1.02, 1, 0.86);
    }
    if (look.sash) {
      const sh = add(new THREE.Mesh(new THREE.CylinderGeometry(0.235, 0.232, 0.07, 32), toon(look.sash)), this.body);
      sh.position.y = 0.24; sh.scale.z = 0.86;
    }
    if (look.trim) {
      for (const s of [-1, 1]) {
        const tr = add(new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.014, 6, 16), toon(look.trim)), this.body);
        tr.position.set(0.175 * s, 0.5, 0); tr.rotation.y = Math.PI / 2;
      }
    }
    if (look.label) {
      const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshBasicMaterial({ map: labelTex(look.label), transparent: true, depthWrite: false }));
      lab.position.set(0, 0.42, -0.188); lab.rotation.y = Math.PI; lab.layers.set(NOINK);
      this.body.add(lab);
    }
    if (look.collar) {
      for (const s of [-1, 1]) {
        const c = add(new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.12, 3), toon("#fbf8f0")), this.body);
        c.position.set(0.05 * s, 0.6, 0.12); c.rotation.set(Math.PI, 0, s * 0.5);
      }
    }
    if (look.tie) {
      const tie = add(new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.26, 4), toon(look.tie)), this.body);
      tie.position.set(0, 0.47, 0.17); tie.rotation.x = Math.PI + 0.12;
    }
    this.body.position.y = 0.6;
    this.hips.add(this.body);
    // cabeça (cor de pele) + rosto + cabelo
    const head = add(new THREE.Mesh(G.head, toon(skin)), this.head);
    head.scale.set(1, 0.95, 0.94);
    this.faceMat = new THREE.MeshBasicMaterial({ map: faceTex("smile", !!look.mustache, 0), transparent: true, depthWrite: false });
    const face = new THREE.Mesh(G.face, this.faceMat);
    face.position.set(0, -0.015, 0.286); face.layers.set(NOINK); face.renderOrder = 2;
    this.head.add(face);
    if (look.beard) {
      const bm = toon(look.beard);
      const jaw = add(new THREE.Mesh(new THREE.TorusGeometry(0.205, 0.07, 10, 28, Math.PI), bm), this.head);
      jaw.position.set(0, -0.21, 0.0); jaw.rotation.set(Math.PI / 2 + 0.25, 0, 0);
      const chin = add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), bm), this.head);
      chin.position.set(0, -0.3, 0.16); chin.scale.set(1.25, 1.1, 0.8);
    }
    const hair = look.hair ?? "#3a2418";
    const hc = look.hatCol ?? "#2a2730";
    const cap = (col: string, theta: number, tilt = -0.2) => { const m = add(new THREE.Mesh(new THREE.SphereGeometry(0.31, 40, 20, 0, Math.PI * 2, 0, theta), toon(col)), this.head); m.position.y = 0.04; m.rotation.x = tilt; return m; };
    if (look.hat && look.hat !== "none") {
      // quase todo mundo tem cabelo por baixo
      if (!["cap", "capback", "buzz", "afro", "beanie", "bandana", "tricorn", "sailor", "long"].includes(look.hat)) cap(hair, Math.PI * 0.42, -0.28);
    }
    switch (look.hat) {
      case "panama": {
        const crown = add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.235, 0.2, 32), toon(hc)), this.hat);
        crown.position.y = 0.09;
        const band = add(new THREE.Mesh(new THREE.CylinderGeometry(0.238, 0.24, 0.06, 32), toon("#2b2330")), this.hat);
        band.position.y = 0.03;
        const brim = add(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.44, 0.028, 40), toon(hc)), this.hat);
        brim.rotation.x = 0.1;
        this.hat.position.y = 0.24;
        break;
      }
      case "top": {
        const crown = add(new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.4, 32), toon(hc)), this.hat); crown.position.y = 0.21;
        add(new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.028, 32), toon(hc)), this.hat);
        this.hat.position.y = 0.23;
        break;
      }
      case "bowler": {
        const crown = add(new THREE.Mesh(new THREE.SphereGeometry(0.235, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), toon(hc)), this.hat);
        crown.position.y = 0.0;
        add(new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.028, 32), toon(hc)), this.hat);
        this.hat.position.y = 0.23;
        break;
      }
      case "cap": {
        cap(hc, Math.PI * 0.44, -0.1);
        const visor = add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 32, 1, false, -Math.PI / 2, Math.PI), toon("#1d1a22")), this.head);
        visor.position.set(0, 0.11, 0.2); visor.scale.set(1, 1, 0.9);
        break;
      }
      case "bun": {
        cap(hair, Math.PI * 0.47, -0.32);
        const bun = add(new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 14), toon(hair)), this.head);
        bun.position.set(0, 0.28, -0.17);
        break;
      }
      case "curly": {
        cap(hair, Math.PI * 0.45, -0.25);
        for (let i = 0; i < 9; i++) {
          const a = (i / 9) * Math.PI * 2;
          const b = add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), toon(hair)), this.head);
          b.position.set(Math.cos(a) * 0.2, 0.25 + (i % 2) * 0.03, Math.sin(a) * 0.2 - 0.03);
        }
        break;
      }
      case "afro": {
        cap(hair, Math.PI * 0.5, -0.3);
        const big = add(new THREE.Mesh(new THREE.SphereGeometry(0.34, 28, 20), toon(hair)), this.head);
        big.position.set(0, 0.24, -0.12); big.scale.set(1.05, 0.88, 1);
        for (let i = 0; i < 14; i++) {
          const a = (i / 14) * Math.PI * 2, ring = i % 2;
          const b = add(new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 10), toon(hair)), this.head);
          b.position.set(Math.cos(a) * (0.32 - ring * 0.08), 0.3 + ring * 0.2 + Math.sin(a * 3) * 0.03, -0.13 + Math.sin(a) * (0.33 - ring * 0.08));
          if (b.position.z > 0.12) b.position.z = 0.12;
        }
        break;
      }
      case "capback": {
        cap(hc, Math.PI * 0.44, -0.12);
        const visor = add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 32, 1, false, -Math.PI / 2, Math.PI), toon(hc)), this.head);
        visor.position.set(0, 0.13, -0.2); visor.rotation.y = Math.PI; visor.rotation.x = 0.15; visor.scale.set(1, 1, 0.9);
        for (const sx of [-1, 1]) { const c = add(new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), toon(hair)), this.head); c.position.set(0.27 * sx, 0.02, -0.05); }
        break;
      }
      case "beanie": {
        cap(hc, Math.PI * 0.42, -0.12);
        const rim = add(new THREE.Mesh(new THREE.TorusGeometry(0.29, 0.035, 8, 32), toon(hc)), this.head);
        rim.position.set(0, 0.13, -0.03); rim.rotation.x = Math.PI / 2 - 0.12;
        break;
      }
      case "sailor": {
        cap(hair, Math.PI * 0.4, -0.22);
        const c = add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.22, 0.12, 24), toon(hc)), this.hat); c.position.y = 0.05;
        const r = add(new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.25, 0.07, 24), toon(hc)), this.hat); r.position.y = 0.0;
        this.hat.position.y = 0.25; this.hat.rotation.x = -0.15;
        break;
      }
      case "bandana": {
        cap(hc, Math.PI * 0.43, -0.15);
        const k = add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), toon(hc)), this.head); k.position.set(0.0, 0.12, -0.3);
        for (const sx of [-1, 1]) { const tail = add(new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.18, 6), toon(hc)), this.head); tail.position.set(0.04 * sx, 0.02, -0.33); tail.rotation.set(0.4, 0, sx * 0.4); }
        for (const sx of [-1, 1]) { const c = add(new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), toon(hair)), this.head); c.position.set(0.27 * sx, 0.0, -0.06); }
        break;
      }
      case "tricorn": {
        cap(hair, Math.PI * 0.42, -0.25);
        const crown = add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.24, 0.16, 24), toon(hc)), this.hat); crown.position.y = 0.07;
        for (let i = 0; i < 3; i++) {
          const a = (i / 3) * Math.PI * 2 + Math.PI;
          const w = add(new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.16, 0.035), toon(hc)), this.hat);
          w.position.set(Math.sin(a) * 0.2, 0.08, Math.cos(a) * 0.2); w.rotation.set(-0.35, a, 0);
        }
        this.hat.position.y = 0.24;
        break;
      }
      case "long": {
        cap(hair, Math.PI * 0.45, -0.25);
        const back = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.32, 6, 16), toon(hair)), this.head);
        back.position.set(0, -0.12, -0.16); back.scale.set(1.15, 1, 0.6);
        break;
      }
      case "buzz": {
        cap(hair, Math.PI * 0.36, -0.3);
        break;
      }
      case "hair": default: {
        cap(hair, Math.PI * 0.4, -0.22);
        const fringe = add(new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10), toon(hair)), this.head);
        fringe.position.set(0.1, 0.22, 0.2); fringe.scale.set(1.6, 0.55, 0.8);
      }
    }
    this.head.add(this.hat);
    this.head.position.y = 0.6 + 0.62 + 0.24;
    this.hips.add(this.head);
    // braços (ombro, cotovelo, mão)
    const lm = toon(LIMB);
    const am = toon(look.armCol ?? LIMB);
    this.armL = new Limb(this.hips, G.upperArm, G.lowerArm, 0.22, 0.22, am);
    this.armR = new Limb(this.hips, G.upperArm, G.lowerArm, 0.22, 0.22, am);
    for (const [a, s] of [[this.armL, -1], [this.armR, 1]] as [Limb, number][]) {
      a.root.position.set(0.19 * s, 1.1, 0);
      const hand = add(new THREE.Mesh(G.hand, toon(look.hands ?? skin)), a.tip);
      hand.position.y = -0.02;
      if (look.thumb && s === 1) { const th = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.06, 4, 8), toon(look.hands ?? skin)), a.tip); th.position.set(0, -0.02, 0.07); th.rotation.x = Math.PI / 2; }
    }
    this.hold.position.y = -0.04;
    this.armR.tip.add(this.hold); this.holdL.position.y = -0.04; this.armL.tip.add(this.holdL);
    // pernas (quadril, joelho, sapato)
    const thm = toon(look.thighCol ?? look.pants ?? LIMB), shm = toon(look.shinCol ?? look.pants ?? LIMB);
    this.legL = new Limb(this.hips, look.thighCol ? THICK : G.thigh, G.shin, 0.27, 0.27, thm, shm);
    this.legR = new Limb(this.hips, look.thighCol ? THICK : G.thigh, G.shin, 0.27, 0.27, thm, shm);
    for (const [l, s] of [[this.legL, -1], [this.legR, 1]] as [Limb, number][]) {
      l.root.position.set(0.085 * s, 0.62, 0);
      const shoe = add(new THREE.Mesh(G.shoe, toon(look.feet ?? "#1d1820")), l.tip);
      shoe.position.set(0, -0.03, 0.05); shoe.scale.set(look.feet ? 0.8 : 1, 0.5, look.feet ? 1.35 : 1.55);
    }
    this.root.add(this.hips);
    this.root.scale.setScalar(look.scale ?? 1);
  }

  pose(p: Pose) {
    const t = p.t ?? 0, w = p.walk, st = p.stride ?? 1;
    const ph = w === undefined ? 0 : w * Math.PI * 2;
    const swing = w === undefined ? 0 : Math.sin(ph) * 0.5 * st;
    // pernas: coxa balança, joelho dobra quando a perna vai pra frente
    const knee = (s: number) => (w === undefined ? 0.04 : Math.max(0, Math.sin(ph * 1 + s * Math.PI / 2 + Math.PI / 2)) * 0.75 * st + 0.05);
    this.legL.root.rotation.x = -swing; this.legL.mid.rotation.x = knee(-1);
    this.legR.root.rotation.x = swing; this.legR.mid.rotation.x = knee(1);
    // ginga: sobe e desce 2x por ciclo, balança de lado
    const bob = w === undefined ? Math.sin(t * 2.4) * 0.006 : Math.abs(Math.cos(ph)) * 0.05 * st;
    const hop = p.hop ?? 0;
    this.hips.position.y = bob + hop;
    this.hips.rotation.z = w === undefined ? Math.sin(t * 1.3) * 0.015 : Math.sin(ph) * 0.06 * st;
    this.hips.rotation.y = (w === undefined ? 0 : Math.sin(ph) * 0.08 * st) + (p.turn ?? 0);
    const sit = p.sit ?? 0;
    if (sit > 0) { this.legL.root.rotation.x = lerp1(this.legL.root.rotation.x, -1.5, sit); this.legR.root.rotation.x = lerp1(this.legR.root.rotation.x, -1.4, sit); this.legL.mid.rotation.x = lerp1(this.legL.mid.rotation.x, 1.35, sit); this.legR.mid.rotation.x = lerp1(this.legR.mid.rotation.x, 1.5, sit); }
    if (p.legs) { this.legL.root.rotation.x = p.legs[0]; this.legL.mid.rotation.x = p.legs[1]; this.legR.root.rotation.x = p.legs[2]; this.legR.mid.rotation.x = p.legs[3]; }
    this.armR.root.scale.setScalar(Math.max(0.001, p.armRScale ?? 1));
    if (hop > 0.001) { this.legL.root.rotation.x -= 0.4; this.legR.root.rotation.x -= 0.4; this.legL.mid.rotation.x += 0.8; this.legR.mid.rotation.x += 0.8; }
    // respiração + amassada
    const sq = p.squash ?? 0, br = 1 + Math.sin(t * 2.4) * 0.012;
    this.body.scale.set(1 + sq * 0.5, br * (1 - sq), 1 + sq * 0.5);
    // corpo inclina
    this.hips.rotation.x = -(p.lean ?? 0);
    // braços: balanço da caminhada + gesto; cotovelo sempre um pouco dobrado (nada de braço de robô)
    const aw = swing * 0.9;
    this.armL.root.rotation.set(-(p.fwdL ?? 0) + aw, 0, -(p.armL ?? 0.18));
    this.armR.root.rotation.set(-(p.fwdR ?? 0) - aw, 0, p.armR ?? 0.18);
    this.armL.mid.rotation.x = -(p.elbowL ?? 0.25) - (w === undefined ? 0 : Math.max(0, -Math.sin(ph)) * 0.4);
    this.armR.mid.rotation.x = -(p.elbowR ?? 0.25) - (w === undefined ? 0 : Math.max(0, Math.sin(ph)) * 0.4);
    // cabeça: inclina, acena; chapéu atrasa um pouco o movimento
    this.head.rotation.z = (p.tilt ?? 0) + Math.sin(t * 1.7 + 1) * 0.02;
    this.head.rotation.x = (p.nod ?? 0) + (w === undefined ? 0 : Math.cos(ph * 2) * 0.03);
    this.hat.rotation.x = w === undefined ? 0 : Math.cos(ph * 2 - 0.9) * 0.05;
    this.hat.position.y = this.hat.position.y; // (o chapéu fica preso; só balança)
    this.faceMat.map = faceTex(p.face ?? "smile", !!this.look.mustache, p.blink ?? 0, Math.round((p.mouth ?? 0) * 3) / 3);
  }
}

/** mala velha de couro (pra mão) */
export const suitcase = (col = "#8a5a33") => {
  const g = new THREE.Group();
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.32, 0.15), toon(col));
  box.position.y = -0.2; box.castShadow = true;
  const strap = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.045, 0.16), toon("#4a3020"));
  strap.position.y = -0.14;
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.016, 8, 16, Math.PI), toon("#3a2418"));
  handle.position.y = -0.03;
  g.add(box, strap, handle);
  return g;
};
/** mala de rodinha (figurantes) */
export const roller = (col: string) => {
  const g = new THREE.Group();
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.6, 0.24), toon(col)); box.position.y = 0.36; box.castShadow = true;
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.5, 0.04), toon("#2a2730")); bar.position.set(0, 0.85, -0.08);
  for (const x of [-0.14, 0.14]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 12), toon("#1d1820")); w.rotation.z = Math.PI / 2; w.position.set(x, 0.05, -0.08); g.add(w); }
  g.add(box, bar);
  return g;
};
