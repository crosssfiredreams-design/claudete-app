// Episódio #12 "E se você fosse imortal em Marte?" — 3D, 2 min 51 s, narração Will (ElevenLabs).
// Cada lugar vive numa região própria do mundo (deslocada em x) e cada cena posiciona bonecos, luz e câmera.
import * as THREE from "three";
import { Char, toon, GRADMAP, Look } from "./chars";
import { NOINK } from "../pisa/ink";

export const FPS = 30;
export const TOTAL = 5132; // 171,07 s (voz 169,85 s + respiro)
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const sm = (x: number) => { const u = clamp01(x); return u * u * u * (u * (6 * u - 15) + 10); };
const eo = (x: number) => 1 - (1 - clamp01(x)) ** 3;
const ei = (x: number) => clamp01(x) ** 2;
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
type V3 = [number, number, number];

// ------------------------------------------------------------------ regiões (x)
const R = { SPACE: -6000, SHIP: -1000, SITE: 0, KETTLE: 2000, VOLC: 3000, CANYON: 4000, POLE: 5000, VALLEY: 6000, LAB: 8000, PRESS: 9000, HOME: 10000 };

// ------------------------------------------------------------------ cenas (s)
export type Look3 = "space" | "inside" | "day" | "cold" | "sunset" | "night" | "earth" | "storm" | "lab" | "press" | "home";
export type Scene = { id: number; a: number; b: number; look: Look3 };
const S = (id: number, a: number, b: number, look: Look3): Scene => ({ id, a, b, look });
export const SCENES: Scene[] = [
  S(1, 0, 2.85, "space"), S(2, 2.85, 6.8, "space"), S(3, 6.8, 8.75, "day"), S(4, 8.75, 10.76, "inside"), S(5, 10.76, 15.22, "inside"),
  S(6, 15.22, 22.3, "cold"), S(7, 22.3, 26.43, "cold"), S(8, 26.43, 33.33, "day"), S(9, 33.33, 38.05, "day"), S(10, 38.05, 44.42, "earth"),
  S(11, 44.42, 48.08, "day"), S(12, 48.08, 55.83, "inside"), S(13, 55.83, 67.5, "day"), S(14, 67.5, 77.4, "day"), S(15, 77.4, 79.15, "sunset"),
  S(16, 79.15, 91.38, "night"), S(17, 91.38, 94.55, "day"), S(18, 94.55, 97.6, "day"), S(19, 97.6, 102.72, "cold"), S(20, 102.72, 122.48, "day"),
  S(21, 122.48, 131.8, "storm"), S(22, 131.8, 143.38, "day"), S(23, 143.38, 155.8, "day"), S(24, 155.8, 157.45, "space"), S(25, 157.45, 158.85, "lab"),
  S(26, 158.85, 162.72, "press"), S(27, 162.72, 999, "home"),
];
export const sceneAt = (t: number) => SCENES.find((s) => t >= s.a && t < s.b) ?? SCENES[SCENES.length - 1];
export const FLASHES = [F(6.8), F(38.05), F(44.42), F(155.8), F(162.72)];
function F(s: number) { return Math.round(s * FPS); }

// fala do narrador não tem boca na tela; os bonecos falam só nos diálogos
const TALK: [number, number][] = [[152.6, 153.6]]; // comandante: "Vocês dois tão bem?"

// ------------------------------------------------------------------ texturas
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
};
let seed = 11;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
const toonMap = (map: THREE.Texture, color = "#ffffff") => new THREE.MeshToonMaterial({ map, gradientMap: GRADMAP, color });
const basic = (c: string) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, pos: THREE.Vector3, opts: { cast?: boolean; recv?: boolean; noink?: boolean } = {}) => {
  const x = new THREE.Mesh(g, m); x.position.copy(pos);
  x.castShadow = opts.cast ?? true; x.receiveShadow = opts.recv ?? true;
  if (opts.noink) x.layers.set(NOINK);
  return x;
};
const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
const cyl = (r1: number, r2: number, h: number, n = 24) => new THREE.CylinderGeometry(r1, r2, h, n);
const sph = (r: number, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b);
const blobTex = canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  gr.addColorStop(0, "rgba(30,12,10,.6)"); gr.addColorStop(0.55, "rgba(30,12,10,.28)"); gr.addColorStop(1, "rgba(30,12,10,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const glowTex = (c: string) => canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 2, 64, 64, 62); gr.addColorStop(0, c); gr.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const sprite = (c: string, s: number, opacity = 1) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s), new THREE.MeshBasicMaterial({ map: glowTex(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity, toneMapped: false, fog: false }));
  m.layers.set(NOINK); return m;
};
const marsGround = toonMap(canvasTex(512, 512, (g) => {
  g.fillStyle = "#c2683f"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? "120,50,30" : "235,160,110"},${0.05 + rnd() * 0.12})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 512, 4 + rnd() * 40, 3 + rnd() * 20, rnd() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(70,30,20,${0.2 + rnd() * 0.3})`; g.fillRect(rnd() * 512, rnd() * 512, 2, 2); }
}, [14, 14]));
const iceGround = toonMap(canvasTex(512, 512, (g) => {
  g.fillStyle = "#eef3f7"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? "150,170,200" : "255,255,255"},${0.1 + rnd() * 0.2})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 512, 6 + rnd() * 40, 3 + rnd() * 14, rnd() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 120; i++) { g.fillStyle = "rgba(196,110,70,.25)"; g.fillRect(rnd() * 512, rnd() * 512, 3, 3); }
}, [10, 10]));
const panelTex = (base: string) => canvasTex(256, 256, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = 3;
  for (let i = 0; i <= 256; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
  g.fillStyle = "rgba(0,0,0,.35)"; for (let x = 8; x < 256; x += 64) for (let y = 8; y < 256; y += 64) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); }
});
const solarTex = canvasTex(256, 128, (g) => {
  g.fillStyle = "#24407e"; g.fillRect(0, 0, 256, 128);
  g.strokeStyle = "#8fb0e8"; g.lineWidth = 2;
  for (let x = 0; x <= 256; x += 21) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 128); g.stroke(); }
  for (let y = 0; y <= 128; y += 21) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
});
const textTex = (lines: string[], w: number, h: number, bg: string, fg: string, size: number, font = "800 {s}px 'Comic Sans MS', 'Marker Felt', Helvetica, sans-serif", rot = 0) => canvasTex(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.font = font.replace("{s}", String(size));
  g.translate(w / 2, h / 2); g.rotate(rot);
  lines.forEach((l, i) => g.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.25));
});

// terreno com relevo suave + pedras
const terrain = (size: number, seg: number, h: (x: number, z: number) => number, mat: THREE.Material) => {
  const g = new THREE.PlaneGeometry(size, size, seg, seg).rotateX(-Math.PI / 2);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) p.setY(i, h(p.getX(i), p.getZ(i)));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false;
  return m;
};
const hills = (x: number, z: number) => Math.sin(x * 0.045) * 1.6 + Math.cos(z * 0.038 + 1) * 1.4 + Math.sin((x + z) * 0.11) * 0.35 + Math.max(0, Math.hypot(x, z) - 45) * 0.12;
const flatNear = (r0: number) => (x: number, z: number) => hills(x, z) * clamp01((Math.hypot(x, z) - r0) / 14);
const rockCols = ["#8f4a2f", "#a65a38", "#7a3d27", "#b86a45"];
const rocks = (grp: THREE.Group, n: number, r0: number, r1: number, hf: (x: number, z: number) => number, s = 1) => {
  for (let i = 0; i < n; i++) {
    const a = rnd() * Math.PI * 2, d = r0 + rnd() * (r1 - r0), x = Math.cos(a) * d, z = Math.sin(a) * d, sc = (0.25 + rnd() ** 2 * 1.6) * s;
    const m = mesh(new THREE.DodecahedronGeometry(sc, 0), toon(rockCols[i % 4]), V(x, hf(x, z) + sc * 0.3, z));
    m.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); m.scale.y = 0.6; grp.add(m);
  }
};

// ------------------------------------------------------------------ peças
const flagBR = () => {
  const g = new THREE.Group();
  g.add(mesh(cyl(0.025, 0.025, 2.2, 8), toon("#d9d9d9"), V(0, 1.1, 0)));
  const tex = canvasTex(300, 210, (c) => {
    c.fillStyle = "#1f9a4a"; c.fillRect(0, 0, 300, 210);
    c.fillStyle = "#f6d22b"; c.beginPath(); c.moveTo(150, 18); c.lineTo(282, 105); c.lineTo(150, 192); c.lineTo(18, 105); c.closePath(); c.fill();
    c.fillStyle = "#1f3f8f"; c.beginPath(); c.arc(150, 105, 50, 0, Math.PI * 2); c.fill();
    c.strokeStyle = "#ffffff"; c.lineWidth = 8; c.beginPath(); c.arc(150, 160, 92, -2.2, -0.95); c.stroke();
  });
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.63, 8, 2), new THREE.MeshToonMaterial({ map: tex, gradientMap: GRADMAP, side: THREE.DoubleSide }));
  cloth.position.set(0.46, 1.86, 0); cloth.name = "cloth"; cloth.castShadow = true; g.add(cloth);
  return g;
};
/** módulo de pouso: base cilíndrica, cone, pernas, escotilha e janelas acesas */
const lander = (stripe = "#e0663b", scale = 1) => {
  const g = new THREE.Group(), white = toon("#eef0f2");
  g.add(mesh(cyl(1.9, 2.1, 2.4, 32), white, V(0, 2.4, 0)));
  g.add(mesh(cyl(0.6, 1.9, 2.2, 32), white, V(0, 4.7, 0)));
  g.add(mesh(cyl(2.12, 2.12, 0.3, 32), toon(stripe), V(0, 3.2, 0)));
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + Math.PI / 4, leg = new THREE.Group();
    const strut = mesh(cyl(0.08, 0.08, 2.4, 8), toon("#9aa0aa"), V(0, -1.0, 0)); strut.rotation.z = 0.5; leg.add(strut);
    leg.add(mesh(cyl(0.38, 0.45, 0.12, 16), toon("#7a808a"), V(0.55, -2.1, 0)));
    leg.position.set(Math.cos(a) * 1.8, 2.2, Math.sin(a) * 1.8); leg.rotation.y = -a; g.add(leg);
  }
  g.add(mesh(box(1.0, 1.7, 0.1), toon("#c9ccd2"), V(0, 2.35, 2.02)));
  for (const a of [-0.9, 0.9]) { const w = mesh(cyl(0.22, 0.22, 0.06, 20), basic("#ffd9a0"), V(Math.sin(a) * 1.98, 3.75, Math.cos(a) * 1.98), { noink: true }); w.rotation.x = Math.PI / 2; w.rotation.z = -a; g.add(w); }
  g.add(mesh(cyl(0.7, 1.0, 0.8, 20), toon("#3a3a40"), V(0, 0.9, 0)));
  g.scale.setScalar(scale);
  return g;
};
/** nave de viagem (espaço): cápsula + módulo de serviço + painéis solares */
const cruiser = () => {
  const g = new THREE.Group();
  const capsule = mesh(cyl(0.3, 1.1, 1.3, 28), toon("#eef0f2"), V(0, 0, 0.9)); capsule.rotation.x = Math.PI / 2; g.add(capsule);
  const sv = mesh(cyl(1.1, 1.1, 2.0, 28), toon("#d9dbe0"), V(0, 0, -0.75)); sv.rotation.x = Math.PI / 2; g.add(sv);
  const band = mesh(cyl(1.12, 1.12, 0.25, 28), toon("#e0663b"), V(0, 0, -0.2)); band.rotation.x = Math.PI / 2; g.add(band);
  const noz = mesh(cyl(0.35, 0.7, 0.8, 20), toon("#3a3a40"), V(0, 0, -2.1)); noz.rotation.x = Math.PI / 2; g.add(noz);
  for (const s of [-1, 1]) { const p = mesh(box(3.2, 0.05, 1.1), new THREE.MeshToonMaterial({ map: solarTex, gradientMap: GRADMAP }), V(s * 2.8, 0, -0.75)); g.add(p); g.add(mesh(box(0.8, 0.08, 0.08), toon("#9aa0aa"), V(s * 1.4, 0, -0.75))); }
  const fl = sprite("rgba(255,170,90,1)", 2.2); fl.position.set(0, 0, -2.8); fl.name = "flame"; g.add(fl);
  return g;
};
/** robô explorador original: seis rodas, asas de painel solar, mastro com "olhos" */
const rover = () => {
  const g = new THREE.Group();
  g.add(mesh(box(1.5, 0.55, 1.1), toon("#c9a24a"), V(0, 0.95, 0)));
  g.add(mesh(box(1.55, 0.06, 1.15), toon("#7d7f86"), V(0, 1.24, 0)));
  const dusty = new THREE.MeshToonMaterial({ map: solarTex, gradientMap: GRADMAP, color: "#b9805d" }); dusty.name = "solar";
  for (const s of [-1, 1]) { const p = mesh(box(1.4, 0.04, 1.0), dusty, V(s * 1.42, 1.22, 0)); p.rotation.z = s * 0.05; g.add(p); }
  g.add(mesh(box(1.3, 0.04, 0.6), dusty, V(0, 1.27, -0.82)));
  for (const x of [-0.6, 0, 0.6]) for (const s of [-1, 1]) {
    const w = mesh(cyl(0.26, 0.26, 0.2, 18), toon("#3a3a40"), V(x, 0.26, s * 0.75)); w.rotation.x = Math.PI / 2; g.add(w);
    const hub = mesh(cyl(0.1, 0.1, 0.22, 10), toon("#9aa0aa"), V(x, 0.26, s * 0.76)); hub.rotation.x = Math.PI / 2; g.add(hub);
  }
  for (const s of [-1, 1]) { const arm = mesh(box(1.4, 0.07, 0.07), toon("#9aa0aa"), V(0, 0.62, s * 0.64)); g.add(arm); }
  const mast = new THREE.Group(); mast.position.set(0.45, 1.27, 0.35); mast.name = "mast";
  mast.add(mesh(cyl(0.05, 0.05, 1.0, 10), toon("#c9ccd2"), V(0, 0.5, 0)));
  const head = new THREE.Group(); head.position.y = 1.05; head.name = "head";
  head.add(mesh(box(0.46, 0.2, 0.24), toon("#d9dbe0"), V(0, 0, 0)));
  for (const s of [-1, 1]) { const e = mesh(cyl(0.065, 0.065, 0.08, 16), toon("#1d1a22"), V(s * 0.12, 0, 0.14)); e.rotation.x = Math.PI / 2; head.add(e); const sh = mesh(sph(0.022, 8, 6), basic("#ffffff"), V(s * 0.12 + 0.02, 0.02, 0.185), { noink: true, cast: false }); head.add(sh); }
  mast.add(head); g.add(mast);
  g.add(mesh(cyl(0.015, 0.015, 0.8, 6), toon("#c9ccd2"), V(-0.55, 1.65, -0.3)));
  g.add(mesh(cyl(0.18, 0.02, 0.06, 16), toon("#eef0f2"), V(-0.55, 2.05, -0.3)));
  return g;
};
const helmet = (visor: string | null) => {
  const g = new THREE.Group();
  const glass = new THREE.Mesh(sph(0.43, 32, 24), new THREE.MeshBasicMaterial({ color: visor ?? "#cfe6ff", transparent: true, opacity: visor ? 0.92 : 0.16, depthWrite: false, toneMapped: false }));
  glass.layers.set(NOINK); glass.renderOrder = 3; g.add(glass);
  if (!visor) { const hl = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.2), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.5, depthWrite: false })); hl.position.set(-0.2, 0.15, 0.36); hl.rotation.set(-0.3, -0.5, 0.3); hl.layers.set(NOINK); g.add(hl); }
  const ring = mesh(new THREE.TorusGeometry(0.33, 0.06, 10, 28), toon("#d9dbe0"), V(0, -0.34, 0)); ring.rotation.x = Math.PI / 2; g.add(ring);
  return g;
};
const backpack = () => { const g = new THREE.Group(); g.add(mesh(box(0.46, 0.55, 0.24), toon("#e6e8ec"), V(0, 0.38, -0.28))); g.add(mesh(box(0.3, 0.1, 0.05), toon("#e0663b"), V(0, 0.5, -0.41))); return g; };
const envelopeMat = new THREE.MeshToonMaterial({ gradientMap: GRADMAP, side: THREE.DoubleSide, map: canvasTex(256, 160, (g) => {
  g.fillStyle = "#f6f2e8"; g.fillRect(0, 0, 256, 160);
  g.fillStyle = "#d8322f"; g.fillRect(0, 0, 256, 26);
  g.fillStyle = "#ffffff"; g.font = "900 22px Helvetica"; g.fillText("BOLETO", 12, 20);
  g.fillStyle = "#222"; for (let x = 20; x < 236; x += 4) { const w = 1 + ((x * 7) % 3); g.fillRect(x, 108, w, 38); }
  g.font = "700 18px Helvetica"; g.fillText("VENCIDO", 150, 70);
}) });

// ------------------------------------------------------------------ céu
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, sunCol: { value: new THREE.Color() }, sunAmt: { value: 0 }, stars: { value: 0 } },
  vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ",
  fragmentShader: `uniform vec3 top; uniform vec3 hor; uniform vec3 sunDir; uniform vec3 sunCol; uniform float sunAmt; uniform float stars; varying vec3 vP;
    float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
    void main(){ float u = clamp(vP.y*1.4,0.0,1.0); vec3 c = mix(hor, top, pow(u,0.6));
      float d = max(dot(normalize(vP), normalize(sunDir)), 0.0);
      c += sunCol * (pow(d, 18.0)*0.6 + pow(d, 900.0)*2.5) * sunAmt;
      vec3 q = floor(normalize(vP)*420.0); float s = step(0.9965, h(q)); c += vec3(s) * stars * (0.6 + 0.4*h(q+1.0));
      gl_FragColor = vec4(c,1.0);} `,
});

type LookCfg = { top: string; hor: string; fog: [string, number, number]; sun: [string, number]; hemi: [string, string, number]; rim: [string, number]; stars: number; sunAmt: number; grade: "day" | "golden" };
const LOOKS: Record<Look3, LookCfg> = {
  space: { top: "#04030a", hor: "#0b0a18", fog: ["#000000", 4000, 9000], sun: ["#fff4e6", 3.2], hemi: ["#3a4a7a", "#1a1010", 0.35], rim: ["#9ab8ff", 1.2], stars: 1, sunAmt: 0, grade: "day" },
  inside: { top: "#1a1d26", hor: "#1a1d26", fog: ["#151820", 30, 80], sun: ["#ffe7c8", 1.4], hemi: ["#cfe0ff", "#3a3236", 0.6], rim: ["#7fb0ff", 0.9], stars: 0, sunAmt: 0, grade: "day" },
  day: { top: "#b8774e", hor: "#ebc195", fog: ["#e2b088", 60, 320], sun: ["#ffe8cc", 3.0], hemi: ["#f3cfa8", "#7a3a24", 0.75], rim: ["#ffd2a0", 1.1], stars: 0, sunAmt: 1, grade: "day" },
  cold: { top: "#a86f4f", hor: "#dcb79a", fog: ["#d4ab90", 50, 260], sun: ["#e8eeff", 2.6], hemi: ["#d8dcef", "#6a3a2a", 0.7], rim: ["#a9c6ff", 1.3], stars: 0, sunAmt: 0.8, grade: "day" },
  sunset: { top: "#2a2236", hor: "#8a7a86", fog: ["#5e5462", 40, 220], sun: ["#bcd8ff", 2.2], hemi: ["#7a8ab0", "#3a2028", 0.45], rim: ["#8fb8ff", 1.8], stars: 0.3, sunAmt: 1.6, grade: "golden" },
  night: { top: "#05060f", hor: "#1a1a2e", fog: ["#12121e", 40, 240], sun: ["#9fb0ff", 0.9], hemi: ["#4a5a9a", "#1a1014", 0.45], rim: ["#7f9cff", 1.4], stars: 1, sunAmt: 0, grade: "golden" },
  earth: { top: "#3e7fd2", hor: "#c4d9ef", fog: ["#c9dcef", 60, 300], sun: ["#fff1dc", 3.0], hemi: ["#d2e6ff", "#b9a58a", 0.8], rim: ["#ffd8a8", 1.0], stars: 0, sunAmt: 1, grade: "day" },
  storm: { top: "#4a2414", hor: "#8a4a2a", fog: ["#7a3f22", 2, 26], sun: ["#ffb98a", 1.0], hemi: ["#d08a5a", "#3a1a10", 0.6], rim: ["#ff9a5a", 1.4], stars: 0, sunAmt: 0.2, grade: "golden" },
  lab: { top: "#e8eef5", hor: "#e8eef5", fog: ["#dfe6ee", 30, 80], sun: ["#ffffff", 1.6], hemi: ["#f4f8ff", "#9aa4b0", 0.9], rim: ["#cfe0ff", 0.8], stars: 0, sunAmt: 0, grade: "day" },
  press: { top: "#1a2238", hor: "#24304e", fog: ["#1c2440", 30, 90], sun: ["#fff0d8", 2.2], hemi: ["#a8b8e8", "#2a2430", 0.6], rim: ["#7fb0ff", 1.4], stars: 0, sunAmt: 0, grade: "day" },
  home: { top: "#3a2c24", hor: "#3a2c24", fog: ["#2e241e", 25, 70], sun: ["#ffd8a8", 1.8], hemi: ["#ffe0c0", "#3a2a20", 0.65], rim: ["#ffb070", 1.0], stars: 0, sunAmt: 0, grade: "golden" },
};

export type CamOut = { pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll: number; focus: THREE.Vector3; blur: number };
type Key = { t: number; p: V3; l: V3; f?: number; r?: number; cut?: boolean; blur?: number };

// ------------------------------------------------------------------ o mundo
export class MarteWorld {
  root = new THREE.Group();
  sky: THREE.Mesh;
  hemi = new THREE.HemisphereLight("#ffffff", "#444444", 0.7);
  sun = new THREE.DirectionalLight("#ffffff", 2.5);
  rim = new THREE.DirectionalLight("#ffffff", 1.0);
  fog = new THREE.Fog("#000000", 10, 100);
  // bonecos
  Y: Char; YS: Char; YD: Char; YE: Char; crew: Char[] = []; sci: Char[] = []; rep: Char[] = [];
  shadows = new Map<Char, THREE.Mesh>();
  hY: THREE.Group; packYS: THREE.Group;
  // objetos
  mars: THREE.Mesh; earth: THREE.Mesh; ship: THREE.Group; landerA: THREE.Group; landerB: THREE.Group; flag: THREE.Group; rov: THREE.Group;
  hatch: THREE.Group; alarm: THREE.SpotLight; alarmBulb: THREE.Mesh; radioSpark: THREE.Mesh; radioLight: THREE.PointLight;
  airP: THREE.InstancedMesh; dustP: THREE.InstancedMesh; snowP: THREE.InstancedMesh; mailP: THREE.InstancedMesh; bubbles: THREE.Mesh[] = []; steam: THREE.Mesh[] = [];
  phobos: THREE.Mesh; notebook: THREE.Group; watch: THREE.Group; cake: THREE.Group; thermo: THREE.Group; cube: THREE.Mesh; kettleLid: THREE.Mesh; tally: THREE.Mesh;
  flames: THREE.Mesh[] = []; flashes: THREE.Mesh[] = []; flashLights: THREE.PointLight[] = []; dustWall: THREE.Mesh; pileMesh: THREE.Group; mics: THREE.Group[] = [];
  food: THREE.Mesh; doorHome: THREE.Group; seat: THREE.Mesh;

  constructor() {
    const Rt = this.root;
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1400, 32, 16), skyMat);
    this.sky.layers.set(NOINK); this.sky.frustumCulled = false;
    Rt.add(this.sky, this.hemi, this.sun, this.sun.target, this.rim, this.rim.target);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    this.sun.shadow.bias = -0.0003; this.sun.shadow.normalBias = 0.03; this.sun.shadow.radius = 3.5;
    const grp = (x: number) => { const g = new THREE.Group(); g.position.x = x; Rt.add(g); return g; };

    // ============ ESPAÇO ============
    const SP = grp(R.SPACE);
    const marsTex = canvasTex(1024, 512, (g) => {
      g.fillStyle = "#c4663c"; g.fillRect(0, 0, 1024, 512);
      for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${rnd() < 0.55 ? "110,45,25" : "230,150,100"},${0.08 + rnd() * 0.2})`; g.beginPath(); g.ellipse(rnd() * 1024, 60 + rnd() * 392, 10 + rnd() * 90, 6 + rnd() * 30, 0, 0, Math.PI * 2); g.fill(); }
      g.fillStyle = "rgba(90,35,20,.45)"; g.fillRect(180, 250, 520, 14);
      g.fillStyle = "#f4f2ee"; g.fillRect(0, 0, 1024, 26); g.fillRect(0, 494, 1024, 18);
    });
    this.mars = mesh(sph(60, 64, 48), toonMap(marsTex), V(0, 0, -140), { cast: false });
    SP.add(this.mars);
    const earthTex = canvasTex(1024, 512, (g) => {
      g.fillStyle = "#2a6fc4"; g.fillRect(0, 0, 1024, 512);
      for (let i = 0; i < 40; i++) { g.fillStyle = i % 3 ? "#3f9a4a" : "#c9a86a"; g.beginPath(); g.ellipse(rnd() * 1024, 80 + rnd() * 350, 30 + rnd() * 110, 20 + rnd() * 70, rnd() * 3, 0, Math.PI * 2); g.fill(); }
      for (let i = 0; i < 80; i++) { g.fillStyle = "rgba(255,255,255,.7)"; g.beginPath(); g.ellipse(rnd() * 1024, rnd() * 512, 20 + rnd() * 80, 6 + rnd() * 14, 0, 0, Math.PI * 2); g.fill(); }
      g.fillStyle = "#ffffff"; g.fillRect(0, 0, 1024, 22); g.fillRect(0, 490, 1024, 22);
    });
    this.earth = mesh(sph(40, 64, 48), toonMap(earthTex), V(0, 0, 160), { cast: false });
    SP.add(this.earth);
    this.ship = cruiser(); SP.add(this.ship);

    // ============ INTERIOR DA NAVE ============
    const SH = grp(R.SHIP);
    const wall = toonMap(panelTex("#c9ced6"), "#ffffff");
    const room = new THREE.Mesh(cyl(3.2, 3.2, 3.4, 40, ), wall); (room.material as THREE.Material).side = THREE.BackSide;
    room.position.y = 1.7; room.receiveShadow = true; SH.add(room);
    SH.add(mesh(cyl(3.2, 3.2, 0.1, 40), toon("#6a6e78"), V(0, 0, 0)));
    SH.add(mesh(cyl(3.2, 3.2, 0.1, 40), toon("#9aa0aa"), V(0, 3.4, 0)));
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; const lt = mesh(box(0.9, 0.06, 0.25), basic("#f4f8ff"), V(Math.cos(a) * 2.2, 3.33, Math.sin(a) * 2.2), { noink: true, cast: false }); lt.rotation.y = -a; SH.add(lt); }
    const ceil = new THREE.PointLight("#eef4ff", 6, 9, 1.4); ceil.position.set(0, 3.1, 0); SH.add(ceil);
    // consoles com telas
    const screenTex = canvasTex(256, 160, (g) => { g.fillStyle = "#0e1a2a"; g.fillRect(0, 0, 256, 160); g.strokeStyle = "#45e0a0"; g.lineWidth = 3; g.beginPath(); for (let x = 0; x < 256; x += 4) g.lineTo(x, 80 + Math.sin(x * 0.08) * 30); g.stroke(); g.fillStyle = "#45e0a0"; g.fillRect(16, 16, 80, 10); g.fillRect(16, 34, 50, 10); });
    for (const a of [-2.3, -1.6, 2.0]) {
      const c = new THREE.Group(); c.add(mesh(box(1.2, 1.0, 0.5), toon("#5a5f6a"), V(0, 0.5, 0)));
      const sc = mesh(new THREE.PlaneGeometry(0.9, 0.55), new THREE.MeshBasicMaterial({ map: screenTex, toneMapped: false }), V(0, 1.35, 0.05), { noink: true, cast: false }); c.add(sc);
      c.add(mesh(box(1.0, 0.7, 0.08), toon("#3a3e48"), V(0, 1.35, 0)));
      c.position.set(Math.sin(a) * 2.7, 0, Math.cos(a) * 2.7); c.rotation.y = a + Math.PI; SH.add(c);
    }
    // rádio (console da direita) com faísca
    this.radioSpark = sprite("rgba(255,230,120,1)", 0.7); this.radioSpark.position.set(Math.sin(-1.6) * 2.4, 1.4, Math.cos(-1.6) * 2.4); SH.add(this.radioSpark);
    this.radioLight = new THREE.PointLight("#ffd27a", 0, 4, 2); this.radioLight.position.copy(this.radioSpark.position); SH.add(this.radioLight);
    // mesa e comida
    SH.add(mesh(cyl(0.6, 0.6, 0.06, 24), toon("#e6e8ec"), V(0.6, 0.85, -0.4)));
    SH.add(mesh(cyl(0.06, 0.06, 0.85, 10), toon("#9aa0aa"), V(0.6, 0.42, -0.4)));
    this.food = mesh(box(0.22, 0.3, 0.06), toon("#e0663b"), V(0.5, 0.98, -0.35)); SH.add(this.food);
    // prateleira de comida (um mês)
    for (let i = 0; i < 10; i++) SH.add(mesh(box(0.18, 0.26, 0.06), toon(i % 2 ? "#e0663b" : "#3f6fb5"), V(-1.6 + (i % 5) * 0.22, 1.9 + Math.floor(i / 5) * 0.34, -2.5)));
    SH.add(mesh(box(1.3, 0.04, 0.3), toon("#9aa0aa"), V(-1.15, 1.75, -2.55))); SH.add(mesh(box(1.3, 0.04, 0.3), toon("#9aa0aa"), V(-1.15, 2.09, -2.55)));
    // escotilha (parede da frente, +z)
    this.hatch = new THREE.Group(); this.hatch.position.set(-0.55, 1.3, 3.05);
    const door = mesh(cyl(0.6, 0.6, 0.12, 28), toon("#9aa0aa"), V(0.55, 0, 0)); door.rotation.x = Math.PI / 2; this.hatch.add(door);
    const wheel = mesh(new THREE.TorusGeometry(0.25, 0.04, 8, 20), toon("#e0663b"), V(0.55, 0, -0.08)); this.hatch.add(wheel);
    SH.add(this.hatch);
    const hole = mesh(new THREE.CircleGeometry(0.58, 28), basic("#e8a070"), V(0, 1.3, 3.16), { noink: true, cast: false }); hole.rotation.y = Math.PI; SH.add(hole);
    // alarme vermelho girando
    this.alarmBulb = mesh(sph(0.12, 12, 8), basic("#ff2a2a"), V(0, 3.2, 2.2), { noink: true, cast: false }); SH.add(this.alarmBulb);
    this.alarm = new THREE.SpotLight("#ff2a2a", 0, 10, 0.6, 0.5, 1.2); this.alarm.position.set(0, 3.2, 2.2); SH.add(this.alarm, this.alarm.target);

    // ============ LOCAL DO POUSO ============
    const ST = grp(R.SITE); const hS = flatNear(42);
    ST.add(terrain(420, 160, hS, marsGround));
    seed = 21; rocks(ST, 160, 8, 150, hS);
    this.landerA = lander(); this.landerA.position.set(0, 0, 0); ST.add(this.landerA);
    this.flag = flagBR(); this.flag.position.set(3.4, 0, 3.2); ST.add(this.flag);
    // mesa (penhasco) a leste
    const mesa = mesh(cyl(7, 9, 8, 14), toon("#a5553a"), V(30, 4, -6)); ST.add(mesa);
    ST.add(mesh(cyl(7.05, 7.05, 0.3, 14), toon("#b8683f"), V(30, 8.1, -6)));
    for (let i = 0; i < 10; i++) { const r = mesh(new THREE.DodecahedronGeometry(1 + rnd() * 1.5, 0), toon(rockCols[i % 4]), V(30 + Math.cos(i) * 9.5, 0.6, -6 + Math.sin(i) * 9.5)); r.scale.y = 0.6; ST.add(r); }
    // montanhas no horizonte
    for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; const m = mesh(new THREE.ConeGeometry(30 + rnd() * 40, 18 + rnd() * 30, 7), toon(i % 2 ? "#b06a48" : "#9a583a"), V(Math.cos(a) * 230, 6, Math.sin(a) * 230), { cast: false }); ST.add(m); }
    // bolo de aniversário, relógio, caderno, termômetro (props)
    this.seat = mesh(new THREE.DodecahedronGeometry(0.32, 0), toon("#8f4a2f"), V(0, 0, 0)); this.seat.scale.set(1.1, 0.7, 1.0); ST.add(this.seat);
    this.cake = new THREE.Group();
    this.cake.add(mesh(cyl(0.22, 0.22, 0.16, 24), toon("#f2a7c0"), V(0, 0.08, 0)));
    this.cake.add(mesh(cyl(0.23, 0.23, 0.04, 24), toon("#ffffff"), V(0, 0.17, 0)));
    this.cake.add(mesh(cyl(0.012, 0.012, 0.12, 8), toon("#5ab0f0"), V(0, 0.25, 0)));
    this.cake.add(mesh(cyl(0.004, 0.004, 0.02, 6), toon("#222"), V(0, 0.32, 0)));
    ST.add(this.cake);
    const watchTex = canvasTex(256, 256, (g) => { g.fillStyle = "#0e141d"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#7be08f"; g.font = "900 86px Helvetica"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("24:39", 128, 120); g.font = "700 30px Helvetica"; g.fillText("1 DIA", 128, 190); });
    this.watch = new THREE.Group();
    this.watch.add(mesh(box(0.12, 0.04, 0.12), toon("#2a2730"), V(0, 0, 0)));
    const wf = mesh(new THREE.PlaneGeometry(0.1, 0.1), new THREE.MeshBasicMaterial({ map: watchTex, toneMapped: false }), V(0, 0.022, 0), { noink: true, cast: false }); wf.rotation.x = -Math.PI / 2; this.watch.add(wf);
    this.notebook = new THREE.Group();
    this.notebook.add(mesh(box(0.42, 0.03, 0.3), toon("#3f6fb5"), V(0, 0, 0)));
    const page = mesh(new THREE.PlaneGeometry(0.38, 0.27), new THREE.MeshToonMaterial({ gradientMap: GRADMAP, map: textTex(["Ver a lua cair", "(daqui 50 milhões", "de anos)"], 512, 360, "#fbf8ef", "#1f2a6a", 52, "700 {s}px 'Marker Felt', 'Comic Sans MS', cursive", -0.04) }), V(0, 0.018, 0), { cast: false }); page.rotation.x = -Math.PI / 2; this.notebook.add(page);
    this.thermo = new THREE.Group();
    this.thermo.add(mesh(cyl(0.012, 0.012, 0.22, 8), toon("#f4f4f4"), V(0, 0, 0)));
    const th = mesh(new THREE.PlaneGeometry(0.1, 0.05), new THREE.MeshBasicMaterial({ toneMapped: false, map: textTex(["37°"], 128, 64, "#0e141d", "#ff6a5a", 46, "900 {s}px Helvetica") }), V(0, 0.08, 0.016), { noink: true, cast: false }); this.thermo.add(th);
    this.thermo.add(mesh(box(0.11, 0.06, 0.025), toon("#3a3e48"), V(0, 0.08, 0)));

    // ============ CHALEIRA NA MONTANHA (Terra) ============
    const KT = grp(R.KETTLE);
    KT.add(mesh(new THREE.ConeGeometry(18, 14, 9), toonMap(canvasTex(256, 256, (g) => { g.fillStyle = "#8a8f9a"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#ffffff"; g.beginPath(); g.moveTo(128, 0); g.lineTo(256, 120); g.lineTo(0, 120); g.fill(); })), V(0, -7.2, 0)));
    for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; KT.add(mesh(new THREE.ConeGeometry(14 + rnd() * 14, 18 + rnd() * 16, 7), toon(i % 2 ? "#f4f6fa" : "#c9d2de"), V(Math.cos(a) * 90, -10, Math.sin(a) * 90), { cast: false })); }
    KT.add(mesh(cyl(0.3, 0.34, 0.12, 16), toon("#3a3e48"), V(0, -0.15, 0)));
    const blue = sprite("rgba(90,150,255,1)", 0.5); blue.position.set(0, -0.05, 0); KT.add(blue);
    KT.add(mesh(sph(0.3, 24, 16), toon("#d8322f"), V(0, 0.18, 0)));
    const spout = mesh(cyl(0.04, 0.07, 0.35, 10), toon("#d8322f"), V(0.32, 0.25, 0)); spout.rotation.z = -1.0; KT.add(spout);
    const handle = mesh(new THREE.TorusGeometry(0.18, 0.025, 8, 16, Math.PI), toon("#2a2730"), V(0, 0.45, 0)); KT.add(handle);
    this.kettleLid = mesh(cyl(0.12, 0.14, 0.05, 16), toon("#b82a28"), V(0, 0.47, 0)); KT.add(this.kettleLid);
    for (let i = 0; i < 8; i++) { const s = new THREE.Mesh(sph(0.12, 10, 8), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.6, depthWrite: false })); s.layers.set(NOINK); KT.add(s); this.steam.push(s); }

    // ============ VULCÃO ============
    const VO = grp(R.VOLC);
    VO.add(mesh(new THREE.ConeGeometry(70, 26, 24, 1, true), toon("#9a5034"), V(0, -13, 0), { cast: false }));
    const crater = mesh(cyl(6, 4, 2, 24, ), toon("#5a2a1a"), V(4, -0.9, -6)); VO.add(crater);
    for (let i = 0; i < 40; i++) { const c = new THREE.Mesh(sph(6 + rnd() * 8, 16, 10), new THREE.MeshToonMaterial({ color: "#f3dcc8", gradientMap: GRADMAP })); c.scale.y = 0.35; c.position.set(Math.cos(i) * (40 + rnd() * 110), -18 - rnd() * 4, Math.sin(i * 1.7) * (40 + rnd() * 110)); VO.add(c); }
    seed = 41; rocks(VO, 30, 2, 16, () => 0, 0.6);

    // ============ CÂNION ============
    const CA = grp(R.CANYON);
    CA.add(terrain(60, 40, (x, z) => Math.sin(z * 0.2) * 0.3, marsGround));
    const cliffTex = toonMap(canvasTex(256, 512, (g) => { g.fillStyle = "#a8573a"; g.fillRect(0, 0, 256, 512); for (let y = 0; y < 512; y += 18 + rnd() * 30) { g.fillStyle = `rgba(${rnd() < 0.5 ? "90,35,20" : "220,140,95"},.35)`; g.fillRect(0, y, 256, 6 + rnd() * 12); } }, [6, 1]));
    for (const s of [-1, 1]) for (let k = -3; k <= 3; k++) { const w = mesh(box(8, 60 + rnd() * 20, 30), cliffTex, V(s * (10 + rnd() * 3), 30, k * 30 + rnd() * 5)); w.rotation.y = (rnd() - 0.5) * 0.2; CA.add(w); }
    seed = 51; rocks(CA, 50, 1, 25, () => 0, 0.8);

    // ============ POLO SUL ============
    const PO = grp(R.POLE);
    PO.add(terrain(300, 100, (x, z) => flatNear(8)(x, z) * 0.6, iceGround));
    for (let i = 0; i < 20; i++) { const a = rnd() * 6.28, d = 20 + rnd() * 80; const m = mesh(new THREE.DodecahedronGeometry(1 + rnd() * 3, 0), toon("#e4ecf4"), V(Math.cos(a) * d, 0, Math.sin(a) * d)); m.scale.y = 0.5; PO.add(m); }
    this.cube = mesh(box(0.05, 0.05, 0.05), toon("#ffffff"), V(0, -10, 0)); PO.add(this.cube);

    // ============ VALE DO ROBÔ ============
    const VA = grp(R.VALLEY); const hV = flatNear(14);
    VA.add(terrain(500, 160, hV, marsGround));
    seed = 61; rocks(VA, 140, 12, 160, hV);
    for (const s of [-1, 1]) for (let k = 0; k < 8; k++) { const m = mesh(new THREE.ConeGeometry(18 + rnd() * 10, 20 + rnd() * 16, 6), toon(k % 2 ? "#a65a3a" : "#8f4a2f"), V(s * (55 + rnd() * 20), 4, -120 + k * 34), { cast: false }); VA.add(m); }
    this.rov = rover(); this.rov.position.set(0, 0, 0); this.rov.rotation.y = 0.5; VA.add(this.rov);
    // pedra com risquinhos (contagem dos dias)
    this.tally = mesh(new THREE.DodecahedronGeometry(1.1, 1), new THREE.MeshToonMaterial({ gradientMap: GRADMAP, map: canvasTex(256, 256, (g) => { g.fillStyle = "#9a5034"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#f2d7b8"; g.lineWidth = 4; for (let i = 0; i < 70; i++) { const x = 18 + (i % 14) * 16, y = 30 + Math.floor(i / 14) * 44; g.beginPath(); if (i % 5 === 4) { g.moveTo(x - 64, y + 30); g.lineTo(x + 6, y); } else { g.moveTo(x, y); g.lineTo(x + 2, y + 32); } g.stroke(); } }) }), V(-3.2, 0.7, 1.4));
    this.tally.scale.set(1, 0.75, 0.8); VA.add(this.tally);
    // SOCORRO e TRAZ COXINHA com pedras (amostra de um texto pintado)
    const stoneText = (txt: string, cx: number, cz: number, w: number, h: number) => {
      const cv = document.createElement("canvas"); cv.width = 400; cv.height = 70; const g = cv.getContext("2d")!;
      g.fillStyle = "#000"; g.fillRect(0, 0, 400, 70); g.fillStyle = "#fff"; g.font = "900 60px Helvetica"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 200, 36);
      const d = g.getImageData(0, 0, 400, 70).data; const pts: [number, number][] = [];
      for (let y = 0; y < 70; y += 4) for (let x = 0; x < 400; x += 4) if (d[(y * 400 + x) * 4] > 128) pts.push([x, y]);
      const geo = new THREE.DodecahedronGeometry(0.55, 0);
      const im = new THREE.InstancedMesh(geo, toon("#e8d2b6"), pts.length);
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
      pts.forEach(([x, y], i) => { const px = cx + (x / 400 - 0.5) * w, pz = cz + (y / 70 - 0.5) * h; q.setFromEuler(new THREE.Euler(rnd() * 3, rnd() * 3, rnd() * 3)); m4.compose(V(px, hV(px, pz) + 0.15, pz), q, V(1, 0.55, 1).multiplyScalar(0.6 + rnd() * 0.35)); im.setMatrixAt(i, m4); });
      im.castShadow = true; im.receiveShadow = true; return im;
    };
    seed = 71;
    VA.add(stoneText("SOCORRO", 0, 34, 30, 6.5));
    VA.add(stoneText("TRAZ COXINHA", 0, 45, 28, 5));
    this.landerB = lander("#2f63b8", 1.4); this.landerB.position.set(-12, 0, -6); VA.add(this.landerB);
    for (let i = 0; i < 4; i++) { const fl = sprite("rgba(255,180,90,1)", 4.5); fl.position.set(-12 + Math.cos(i * 1.57) * 0.6, 0.5, -6 + Math.sin(i * 1.57) * 0.6); this.flames.push(fl); VA.add(fl); }
    this.dustWall = new THREE.Mesh(new THREE.PlaneGeometry(400, 60), new THREE.MeshBasicMaterial({ color: "#8a4a2a", transparent: true, opacity: 0.9, depthWrite: false, fog: false }));
    this.dustWall.layers.set(NOINK); VA.add(this.dustWall);

    // ============ LABORATÓRIO, COLETIVA, APARTAMENTO (Terra) ============
    const LB = grp(R.LAB);
    LB.add(mesh(box(14, 0.1, 14), toon("#e6ebf0"), V(0, 0, 0)));
    for (const [x, z, ry] of [[0, -5, 0], [-6, 0, Math.PI / 2], [6, 0, -Math.PI / 2]] as V3[]) { const w = mesh(box(14, 5, 0.2), toonMap(panelTex("#f2f5f8")), V(x, 2.5, z)); w.rotation.y = ry; LB.add(w); }
    for (let i = 0; i < 4; i++) { LB.add(mesh(box(2.4, 0.06, 0.4), basic("#f6fbff"), V(-3 + (i % 2) * 6, 4.6, -2 + Math.floor(i / 2) * 4), { noink: true, cast: false })); }
    const labL = new THREE.PointLight("#f4f8ff", 8, 14, 1.4); labL.position.set(0, 4.3, 0); LB.add(labL);
    LB.add(mesh(box(1.2, 0.6, 2.2), toon("#9aa4b0"), V(0, 0.3, -1.2)));
    LB.add(mesh(box(1.3, 0.12, 2.3), toon("#7fb0d8"), V(0, 0.66, -1.2)));
    const scr = mesh(new THREE.PlaneGeometry(2.4, 1.4), new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(256, 150, (g) => { g.fillStyle = "#0e1a2a"; g.fillRect(0, 0, 256, 150); g.strokeStyle = "#ff6a5a"; g.lineWidth = 4; g.beginPath(); for (let x = 0; x < 256; x += 2) g.lineTo(x, 75 + (x % 40 < 6 ? -50 : 0)); g.stroke(); }) }), V(-2.6, 2.4, -4.88), { noink: true, cast: false }); LB.add(scr);
    const PR = grp(R.PRESS);
    PR.add(mesh(box(16, 0.1, 16), toon("#2a2f3e"), V(0, 0, 0)));
    PR.add(mesh(box(10, 5, 0.2), toonMap(canvasTex(256, 128, (g) => { g.fillStyle = "#1f3f8f"; g.fillRect(0, 0, 256, 128); g.strokeStyle = "rgba(255,255,255,.25)"; g.lineWidth = 2; for (let i = 0; i < 16; i++) { g.beginPath(); g.arc(128, 64, 8 + i * 8, 0, 7); g.stroke(); } })), V(0, 2.5, -2.5)));
    PR.add(mesh(box(2.2, 1.0, 0.7), toon("#e6e8ec"), V(0, 0.5, -1.3)));
    const prKey = new THREE.SpotLight("#fff2dc", 30, 20, 0.5, 0.6, 1.2); prKey.position.set(3, 5, 5); prKey.target.position.set(0, 1.4, -1); prKey.castShadow = true; PR.add(prKey, prKey.target);
    for (let i = 0; i < 6; i++) { const f = sprite("rgba(255,255,255,1)", 1.2); f.position.set(-4 + i * 1.6, 1.8 + (i % 2) * 0.5, 3.5 + (i % 3) * 0.5); this.flashes.push(f); PR.add(f); const L = new THREE.PointLight("#ffffff", 0, 8, 2); L.position.copy(f.position); this.flashLights.push(L); PR.add(L); }
    const HO = grp(R.HOME);
    HO.add(mesh(box(10, 0.1, 10), toonMap(canvasTex(256, 256, (g) => { g.fillStyle = "#a8744a"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "rgba(60,30,15,.4)"; g.lineWidth = 3; for (let y = 0; y < 256; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); } }), "#ffffff"), V(0, 0, 0)));
    for (const [x, z, ry] of [[0, -4, 0], [-4.5, 0, Math.PI / 2], [4.5, 0, -Math.PI / 2]] as V3[]) { const w = mesh(box(10, 3.2, 0.2), toon("#e9d9b8"), V(x, 1.6, z)); w.rotation.y = ry; HO.add(w); }
    this.doorHome = new THREE.Group(); this.doorHome.position.set(-0.55, 0, -3.88);
    this.doorHome.add(mesh(box(1.1, 2.2, 0.08), toon("#7a4a32"), V(0.55, 1.1, 0)));
    this.doorHome.add(mesh(sph(0.05, 8, 6), toon("#d8b84a"), V(1.0, 1.05, 0.06)));
    HO.add(this.doorHome);
    HO.add(mesh(new THREE.PlaneGeometry(1.1, 2.2), basic("#f2e2c0"), V(0, 1.1, -3.9), { noink: true, cast: false }));
    const lamp = new THREE.PointLight("#ffcf8a", 6, 9, 1.6); lamp.position.set(2.2, 2.6, -1); HO.add(lamp);
    HO.add(mesh(new THREE.ConeGeometry(0.4, 0.35, 16, 1, true), toon("#e0663b"), V(2.2, 2.75, -1)));
    HO.add(mesh(sph(0.1, 10, 8), basic("#fff0c8"), V(2.2, 2.62, -1), { noink: true, cast: false }));
    this.pileMesh = new THREE.Group(); HO.add(this.pileMesh);
    for (let i = 0; i < 26; i++) { const e = mesh(new THREE.PlaneGeometry(0.5, 0.32), envelopeMat, V((rnd() - 0.5) * 3, 0.06 + i * 0.012, (rnd() - 0.5) * 2 - 1.5), { cast: false }); e.rotation.set(-Math.PI / 2, 0, rnd() * 3); this.pileMesh.add(e); }

    // ============ PARTÍCULAS ============
    const inst = (geo: THREE.BufferGeometry, mat: THREE.Material, n: number) => { const m = new THREE.InstancedMesh(geo, mat, n); m.layers.set(NOINK); m.frustumCulled = false; Rt.add(m); return m; };
    this.airP = inst(sph(0.03, 6, 4), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.7, depthWrite: false }), 220);
    this.dustP = inst(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ map: glowTex("rgba(200,120,70,.8)"), transparent: true, depthWrite: false, fog: false }), 500);
    this.snowP = inst(box(0.05, 0.05, 0.05), new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: GRADMAP }), 600);
    this.snowP.layers.set(0);
    this.mailP = inst(new THREE.PlaneGeometry(0.5, 0.32), envelopeMat, 260); this.mailP.layers.set(0); this.mailP.castShadow = true;
    for (let i = 0; i < 10; i++) { const b = new THREE.Mesh(sph(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: "#dff2ff", transparent: true, opacity: 0.8, depthWrite: false })); b.layers.set(NOINK); Rt.add(b); this.bubbles.push(b); }
    this.phobos = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 2), toon("#8a7a70"));
    { const p = this.phobos.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.multiplyScalar(1 + Math.sin(v.x * 3) * 0.08 + Math.cos(v.y * 4) * 0.06); p.setXYZ(i, v.x * 1.35, v.y * 0.95, v.z); } this.phobos.geometry.computeVertexNormals(); }
    this.phobos.material = new THREE.MeshBasicMaterial({ color: "#c9b9a8", fog: false }); this.phobos.layers.set(NOINK); Rt.add(this.phobos);

    // ============ BONECOS ============
    const skin = "#d9a27a", hair = "#4a2e1e", suitBlue = "#9fb8d8";
    const you: Look = { shirt: suitBlue, skin, hat: "hair", hair, armCol: suitBlue, thighCol: suitBlue, shinCol: suitBlue, feet: "#3a3a44" };
    this.Y = new Char(you);
    this.YS = new Char({ ...you, shirt: "#eef0f2", armCol: "#eef0f2", thighCol: "#eef0f2", shinCol: "#eef0f2", hands: "#e0663b", feet: "#e6e8ec", scale: 1.05 });
    this.YD = new Char({ ...you, shirt: "#b98a72", armCol: "#b98a72", thighCol: "#b98a72", shinCol: "#b98a72", skin: "#c98a66", hair: "#6a3a24", hat: "hair", feet: "#8a5a40" });
    this.YE = new Char({ ...you, shirt: "#e8e2d4", armCol: "#e8e2d4", hat: "hair" });
    this.hY = helmet(null); this.YS.head.add(this.hY); this.packYS = backpack(); this.YS.body.add(this.packYS);
    for (let i = 0; i < 3; i++) {
      const c = new Char({ shirt: "#eef0f2", skin: ["#8a5a3c", "#f1c7a0", "#c99067"][i], hat: "buzz", hair: "#1d1612", armCol: "#eef0f2", thighCol: "#eef0f2", shinCol: "#eef0f2", hands: "#2f63b8", feet: "#e6e8ec", scale: 1.05 });
      c.head.add(helmet(i === 0 ? null : "#d9a43a")); c.body.add(backpack()); this.crew.push(c);
    }
    const sciLooks: Look[] = [
      { shirt: "#f6f6f4", skin: "#f1c7a0", hat: "bun", hair: "#5a3b2a", armCol: "#f6f6f4", thighCol: "#3a4566", shinCol: "#3a4566", skirt: false },
      { shirt: "#f6f6f4", skin: "#8a5a3c", hat: "buzz", hair: "#1d1612", armCol: "#f6f6f4", thighCol: "#2d3140", shinCol: "#2d3140", mustache: true },
      { shirt: "#f6f6f4", skin: "#e9b98e", hat: "curly", hair: "#c9893a", armCol: "#f6f6f4", thighCol: "#3a4566", shinCol: "#3a4566" },
    ];
    for (const l of sciLooks) this.sci.push(new Char(l));
    const repLooks: Look[] = [
      { shirt: "#e2453c", skin: "#f1c7a0", hat: "bun", hair: "#2a201a", armCol: "#e2453c", thighCol: "#2d3140", shinCol: "#2d3140" },
      { shirt: "#2f9a5f", skin: "#8a5a3c", hat: "hair", hair: "#1d1612", armCol: "#2f9a5f", thighCol: "#2d3140", shinCol: "#2d3140" },
      { shirt: "#f2c14e", skin: "#e9b98e", hat: "curly", hair: "#5a3b2a", armCol: "#f2c14e", thighCol: "#3a4566", shinCol: "#3a4566" },
      { shirt: "#3f6fb5", skin: "#c99067", hat: "cap", hatCol: "#e2453c", armCol: "#3f6fb5", thighCol: "#2d3140", shinCol: "#2d3140" },
    ];
    for (const l of repLooks) { const c = new Char(l); const mic = new THREE.Group(); mic.add(mesh(cyl(0.02, 0.02, 0.22, 8), toon("#1d1a22"), V(0, -0.1, 0.06))); mic.add(mesh(sph(0.05, 10, 8), toon("#3a3a40"), V(0, 0.03, 0.06))); c.hold.add(mic); this.rep.push(c); }
    for (const c of this.all()) {
      Rt.add(c.root);
      const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
      sh.layers.set(NOINK); sh.renderOrder = 1; this.shadows.set(c, sh); Rt.add(sh);
    }
  }
  all() { return [this.Y, this.YS, this.YD, this.YE, ...this.crew, ...this.sci, ...this.rep]; }

  // ------------------------------------------------------------------ quadro a quadro
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene): CamOut {
    const t = f / FPS, s = sceneAt(t), k = t - s.a, d = s.b - s.a;
    const { Y, YS, YD, YE, crew, sci, rep } = this;
    const blink = (i: number) => { const q = (Math.round(f) + i * 37) % 71; return q === 0 || q === 3 ? 0.5 : q === 1 || q === 2 ? 1 : 0; };
    for (const c of this.all()) c.root.visible = false;
    const OX: Record<number, number> = { 3: R.SITE, 4: R.SHIP, 5: R.SHIP, 12: R.SHIP, 10: R.KETTLE, 17: R.VOLC, 18: R.CANYON, 19: R.POLE, 20: R.VALLEY, 21: R.VALLEY, 22: R.VALLEY, 23: R.VALLEY, 25: R.LAB, 26: R.PRESS, 27: R.HOME };
    const ox = OX[s.id] ?? R.SITE;
    const show = (c: Char, x: number, y: number, z: number, ry: number) => { c.root.visible = true; c.root.position.set(x + ox, y, z); c.root.rotation.set(0, ry, 0); };
    const faceTo = (c: Char, x: number, z: number) => Math.atan2(x + ox - c.root.position.x, z - c.root.position.z);
    // estados padrão dos objetos
    this.airP.count = 0; this.dustP.count = 0; this.snowP.count = 0; this.mailP.count = 0;
    for (const b of this.bubbles) b.visible = false;
    this.phobos.visible = false; this.cube.visible = false; this.dustWall.visible = false;
    for (const fl of this.flames) fl.visible = false;
    this.alarm.intensity = 0; (this.alarmBulb.material as THREE.MeshBasicMaterial).color.set("#5a1a1a");
    this.radioSpark.visible = false; this.radioLight.intensity = 0;
    this.notebook.visible = false; this.watch.visible = false; this.cake.visible = false; this.thermo.visible = false;
    for (const fl of this.flashes) fl.visible = false; for (const L of this.flashLights) L.intensity = 0;
    const inst = (m: THREE.InstancedMesh, n: number, fn: (i: number, m4: THREE.Matrix4) => void) => { const m4 = new THREE.Matrix4(); m.count = n; for (let i = 0; i < n; i++) { fn(i, m4); m.setMatrixAt(i, m4); } m.instanceMatrix.needsUpdate = true; };
    const q = new THREE.Quaternion(), e = new THREE.Euler(), one = V(1, 1, 1);
    let cam0: CamOut | null = null;
    const keys = (ks: Key[], ox: number): CamOut => {
      let i = 0; while (i < ks.length - 1 && k >= ks[i + 1].t) i++;
      const a = ks[i], b = ks[Math.min(i + 1, ks.length - 1)];
      let u = b.t > a.t ? (k - a.t) / (b.t - a.t) : 0; if (b.cut) u = 0; const w = sm(u);
      const L = (x: V3, y: V3) => V(lerp(x[0], y[0], w) + ox, lerp(x[1], y[1], w), lerp(x[2], y[2], w));
      const look = L(a.l, b.l);
      return { pos: L(a.p, b.p), look, fov: lerp(a.f ?? 36, b.f ?? 36, w), roll: lerp(a.r ?? 0, b.r ?? 0, w), focus: look, blur: a.blur ?? 2 };
    };
    const headOf = (c: Char) => c.root.position.clone().add(V(0, 1.46 * (c.look.scale ?? 1), 0));
    const X = R;

    this.earth.visible = s.id === 24; this.mars.visible = s.id <= 2; this.tally.visible = s.id === 22; this.seat.visible = false;
    if (s.id === 1) {
      // Marte inteiro girando; câmera chega perto
      this.mars.rotation.y = t * 0.06; this.ship.visible = false;
      cam0 = keys([{ t: 0, p: [0, 30, 300], l: [0, 0, -140], f: 40 }, { t: d, p: [0, 18, 190], l: [0, -5, -140], f: 38 }], X.SPACE);
      cam0.blur = 0;
    } else if (s.id === 2) {
      // a nave voando em direção a Marte
      this.mars.rotation.y = t * 0.06; this.ship.visible = true;
      const u = k / d; this.ship.position.set(lerp(-6, 2, u), lerp(-2, 1, u), lerp(30, -20, u)); this.ship.rotation.set(-0.05, Math.PI + 0.15, 0.1 + Math.sin(t) * 0.05);
      (this.ship.getObjectByName("flame") as THREE.Mesh).scale.setScalar(0.8 + Math.sin(t * 30) * 0.15);
      const sp = this.ship.position;
      cam0 = { pos: V(X.SPACE + sp.x + 7 - u * 2, sp.y + 2.4, sp.z + 11 - u * 2), look: V(X.SPACE + sp.x, sp.y, sp.z - 2), fov: 38, roll: -0.05, focus: V(X.SPACE + sp.x, sp.y, sp.z), blur: 0 };
    } else if (s.id === 3) {
      // de traje, fincando a bandeira ao lado do módulo
      show(YS, 4.2, 0, 2.2, -0.9); this.hY.visible = true; this.hY.position.set(0, 0, 0); this.hY.rotation.set(0, 0, 0);
      const plant = eo((k - 0.5) / 0.4);
      this.flag.position.set(3.4, lerp(0.6, 0, plant), 3.2);
      YS.pose({ t, face: k > 0.9 ? "proud" : "smile", blink: blink(1), fwdR: 1.2 - plant * 0.3, elbowR: 0.6, fwdL: 0.9, elbowL: 0.9, lean: 0.05 + plant * 0.08, hop: k > 1.1 && k < 1.45 ? Math.sin(((k - 1.1) / 0.35) * Math.PI) * 0.12 : 0 });
      cam0 = keys([{ t: 0, p: [6.2, 1.5, 9.6], l: [3.8, 1.3, 2.7], f: 36 }, { t: d, p: [5.6, 1.4, 8.6], l: [3.8, 1.35, 2.7], f: 34 }], X.SITE);
    } else if (s.id === 4) {
      // dentro da nave: tira o capacete e abre o pacote de comida
      show(YS, 0.6, 0, 0.4, Math.PI + 0.2);
      const off = eo((k - 0.4) / 0.5);
      this.hY.visible = true; this.hY.position.set(0, off * 0.5, off * 0.25); this.hY.rotation.x = -off * 0.4;
      if (off > 0.98) this.hY.visible = false;
      YS.pose({ t, face: k > 1.1 ? "grin" : "smile", blink: blink(1), fwdL: 1.6 - off * 0.6, elbowL: 1.4, fwdR: off > 0.98 ? 1.0 : 1.6 - off * 0.6, elbowR: off > 0.98 ? 1.6 : 1.4, sit: 0 });
      cam0 = keys([{ t: 0, p: [-0.6, 1.55, -1.9], l: [0.6, 1.4, 0.4], f: 36 }, { t: d, p: [-0.4, 1.5, -1.6], l: [0.6, 1.45, 0.4], f: 32 }], X.SHIP);
      cam0.focus = headOf(YS); cam0.blur = 3;
    } else if (s.id === 5) {
      // alarme, escotilha abre, o ar sai e puxa você junto
      this.hY.visible = false;
      const open = eo((k - 0.25) / 0.25), pull = ei((k - 3.45) / 0.9);
      this.hatch.rotation.y = -open * 1.9;
      this.alarm.intensity = 40; this.alarm.target.position.set(Math.cos(t * 6) * 3 + X.SHIP, 0, Math.sin(t * 6) * 3); (this.alarmBulb.material as THREE.MeshBasicMaterial).color.set(Math.sin(t * 12) > 0 ? "#ff2a2a" : "#7a1a1a");
      const hx = X.SHIP, hz = 3.05;
      inst(this.airP, k > 0.4 ? 200 : 0, (i, m4) => { const r = (i * 0.137 + k * 1.6) % 1; const a = i * 2.39; const px = hx + Math.cos(a) * (2.4 * (1 - r)) * 0.9; const pz = lerp(-2, hz + 0.6, r); const py = 1.3 + Math.sin(a) * 1.2 * (1 - r); m4.compose(V(px, py, pz), q, V(1, 1, 3 + r * 6)); });
      const x = lerp(0.6, 0, pull), z = lerp(0.4, 3.8, pull), y = Math.sin(pull * Math.PI) * 0.4;
      show(YS, x, y, z, Math.PI + 0.2 + pull * 2.5);
      YS.pose({ t, face: k < 0.3 ? "grin" : k < 3.3 ? "shock" : "shock", blink: 0, armL: 0.4 + Math.sin(t * 14) * 0.3 * clamp01(k - 0.3), armR: 0.5 + Math.cos(t * 13) * 0.3 * clamp01(k - 0.3), fwdL: 1.0 + pull * 1.2, fwdR: 1.0 + pull * 1.2, elbowL: 0.4, elbowR: 0.4, lean: pull * -0.8, hop: 0.02 * Math.sin(t * 30) * clamp01(k - 1) });
      YS.root.visible = pull < 0.97;
      cam0 = keys([{ t: 0, p: [-1.6, 2.0, -1.6], l: [0, 1.6, 2.6], f: 40 }, { t: 1.8, p: [0.2, 1.7, -1.8], l: [0.5, 1.4, 0.4], f: 36, cut: true }, { t: 3.4, p: [0.15, 1.65, -1.6], l: [0.5, 1.42, 0.4], f: 33 }, { t: 3.45, p: [-2.4, 1.6, 0.6], l: [0.2, 1.3, 2.4], f: 46, cut: true }, { t: d, p: [-2.3, 1.6, 1.0], l: [0.0, 1.3, 2.8], f: 44 }], X.SHIP);
      if (k >= 3.45) { const hh = headOf(YS); cam0.look = YS.root.visible ? hh.clone().add(V(0, -0.2, 0.3)) : V(R.SHIP, 1.3, 3.2); }
      cam0.focus = headOf(YS); cam0.blur = 2;
    } else if (s.id === 6 || s.id === 7) {
      // lá fora: cai no chão, frio, ar ralo... a saliva ferve e você apaga
      const land = eo((t - 15.22) / 0.6);
      const px = lerp(1.0, 2.2, land), pz = lerp(3.0, 7.0, land), py = Math.sin(land * Math.PI) * 1.2;
      show(Y, px, py, pz, -0.25);
      const shiver = Math.sin(t * 40) * 0.025;
      const faint = s.id === 7 ? ei((t - 25.5) / 0.6) : 0;
      Y.root.rotation.x = -faint * 1.45; Y.root.position.y = py + faint * 0.25;
      Y.pose({ t, face: s.id === 7 ? (t > 25.4 ? "dizzy" : "shock") : t < 17.7 ? "shock" : "worried", blink: s.id === 7 && t > 25.9 ? 1 : blink(1), fwdL: 1.0, fwdR: 1.0, elbowL: 2.2, elbowR: 2.2, armL: -0.25 + shiver, armR: -0.25 - shiver, tilt: shiver * 2, nod: s.id === 7 ? 0.1 : 0, squash: land < 1 ? 0 : (1 - clamp01((t - 15.82) / 0.25)) * 0.2 });
      // geada no ar (respiração) e bolhas na boca
      if (s.id === 7 && t > 23.2 && t < 26.2) { Y.root.updateMatrixWorld(true); this.bubbles.forEach((b, i) => { b.visible = true; const r = ((t * 2 + i * 0.13) % 1); const m = Y.head.localToWorld(V(Math.sin(i * 2.3) * 0.06, -0.2 + r * 0.12, 0.3 + r * 0.05)); b.position.copy(m); b.scale.setScalar(0.3 + r * 0.5); }); }
      if (s.id === 6) {
        if (t < 17.7) cam0 = keys([{ t: 0, p: [6.5, 2.6, 15.5], l: [2.0, 1.0, 6.5], f: 42 }, { t: 2.4, p: [5.6, 2.0, 13.5], l: [2.2, 1.2, 7.0], f: 38 }], X.SITE);
        else if (t < 20.3) cam0 = keys([{ t: 2.48, p: [-14, 6, 26], l: [2, 1, 6], f: 48, cut: true }, { t: 5.1, p: [-12, 4.5, 23], l: [2, 1.2, 6], f: 46 }], X.SITE);
        else cam0 = keys([{ t: 5.1, p: [3.8, 1.5, 9.8], l: [2.2, 1.5, 7.0], f: 32, cut: true }, { t: d, p: [3.4, 1.45, 9.4], l: [2.2, 1.45, 7.0], f: 28 }], X.SITE);
      } else cam0 = keys([{ t: 0, p: [3.0, 1.55, 9.4], l: [2.2, 1.3, 7.0], f: 30 }, { t: 3.1, p: [2.85, 1.52, 9.0], l: [2.2, 1.32, 7.0], f: 27 }, { t: 3.2, p: [4.4, 3.2, 10.2], l: [2.2, 0.6, 6.6], f: 38, cut: true }, { t: d, p: [4.1, 3.6, 9.8], l: [2.2, 0.5, 6.6], f: 36 }], X.SITE);
      cam0.focus = headOf(Y); cam0.blur = s.id === 7 ? 4 : 2;
    } else if (s.id === 8 || s.id === 9) {
      // acorda, apaga, acorda... os dias passam e você se levanta
      const flick = [30.13, 31.13, 31.86, 32.52];
      let awake = t > 27.26; for (let i = 0; i < flick.length; i++) if (t > flick[i]) awake = i % 2 === 1;
      const stand = s.id === 9 ? sm((t - 35.8) / 1.2) : 0;
      show(Y, 2.2, 0.25 * (1 - stand), 6.6, -0.25);
      Y.root.rotation.x = -1.45 * (1 - stand) + (awake && s.id === 8 ? 0.12 : 0);
      Y.pose({ t, face: s.id === 9 ? (t > 36.9 ? "proud" : "worried") : awake ? (t > 28.8 ? "worried" : "shock") : "neutral", blink: awake || s.id === 9 ? blink(1) : 1, armL: 0.3, armR: 0.3, fwdL: stand * 0.3, fwdR: stand > 0.9 ? 0.9 : 0.2, elbowR: stand > 0.9 ? 1.6 : 0.3, nod: stand > 0.9 ? -0.15 : 0 });
      if (s.id === 8) {
        if (t < 28.8) cam0 = keys([{ t: 0, p: [2.3, 2.5, 6.4], l: [2.2, 0.3, 5.2], f: 32, r: 0.0 }, { t: 2.3, p: [2.3, 2.3, 6.25], l: [2.2, 0.3, 5.2], f: 29 }], X.SITE);
        else if (t < 30.1) cam0 = keys([{ t: 2.37, p: [2.3, 2.6, 6.4], l: [2.2, 0.3, 5.4], f: 36, cut: true }, { t: 3.67, p: [5, 30, 20], l: [2.2, 0, 5.8], f: 44 }], X.SITE);
        else cam0 = keys([{ t: 3.7, p: [2.3, 2.4, 6.3], l: [2.2, 0.3, 5.2], f: 30, cut: true }, { t: d, p: [2.3, 2.3, 6.2], l: [2.2, 0.3, 5.2], f: 28 }], X.SITE);
        cam0.focus = V(2.2, 0.3, 5.3); cam0.blur = 2;
      } else {
        cam0 = keys([{ t: 0, p: [10, 5, 18], l: [2.2, 0.8, 6.6], f: 40 }, { t: 2.4, p: [7, 2.6, 13], l: [2.2, 0.6, 6.6], f: 38 }, { t: 3.4, p: [3.0, 0.55, 9.6], l: [2.2, 1.5, 6.6], f: 38, cut: true }, { t: d, p: [2.9, 0.5, 9.2], l: [2.2, 1.55, 6.6], f: 35 }], X.SITE);
        cam0.focus = headOf(Y); cam0.blur = 2;
      }
    } else if (s.id === 10) {
      // a chaleira fervendo no alto da montanha (Terra)
      this.kettleLid.position.y = 0.47 + Math.abs(Math.sin(t * 22)) * 0.04 * clamp01(k - 1);
      this.steam.forEach((m, i) => { const r = (t * 0.7 + i / 8) % 1; m.position.set(0.5 + r * 0.9 + Math.sin(i + t) * 0.1, 0.35 + r * 1.3, Math.cos(i * 2.1) * 0.15 * r); m.scale.setScalar(0.4 + r * 2.4); (m.material as THREE.MeshBasicMaterial).opacity = 0.55 * (1 - r); });
      cam0 = keys([{ t: 0, p: [-14, 6, 18], l: [0, 0.2, 0], f: 40 }, { t: 2.6, p: [-2.2, 0.8, 2.6], l: [0.15, 0.3, 0], f: 34 }, { t: d, p: [-1.4, 0.7, 1.8], l: [0.3, 0.45, 0], f: 30 }], X.KETTLE);
      cam0.blur = 2;
    } else if (s.id === 11) {
      // de volta: termômetro na boca marcando 37° e as bolhinhas
      show(Y, 2.2, 0, 6.6, -0.25);
      Y.pose({ t, face: "worried", blink: blink(1), fwdR: 1.3, elbowR: 2.0, armR: -0.1, nod: -0.05 });
      this.thermo.visible = true; const h = headOf(Y); this.thermo.position.set(h.x + 0.09, h.y - 0.17, h.z + 0.3); this.thermo.rotation.set(1.3, -0.25, 0.25); this.thermo.parent !== this.root && this.root.add(this.thermo);
      Y.root.updateMatrixWorld(true); this.bubbles.forEach((b, i) => { b.visible = t > 45.5; const r = ((t * 2 + i * 0.13) % 1); b.position.copy(Y.head.localToWorld(V(-0.05 + Math.sin(i * 2.3) * 0.05, -0.2 + r * 0.12, 0.3 + r * 0.05))); b.scale.setScalar(0.3 + r * 0.5); });
      cam0 = keys([{ t: 0, p: [1.9, 1.6, 9.2], l: [2.25, 1.25, 6.6], f: 32 }, { t: d, p: [1.85, 1.55, 8.8], l: [2.25, 1.28, 6.6], f: 30 }], X.SITE);
      cam0.focus = h; cam0.blur = 3;
    } else if (s.id === 12) {
      // nave destruída: rádio solta faísca, comida pra um mês, barriga roncando pra sempre
      const sp = t > 49.2 && t < 50.5;
      this.radioSpark.visible = sp && Math.sin(t * 50) > -0.2; this.radioLight.intensity = sp ? 6 + Math.sin(t * 60) * 4 : 0;
      this.hatch.rotation.y = -1.9;
      show(Y, 0.4, 0, 0.6, Math.PI * 0.9);
      const hungry = t > 51.6;
      Y.pose({ t, face: t > 55 ? "sad" : hungry ? "worried" : t > 49.2 && t < 50.4 ? "shock" : "neutral", blink: blink(1), fwdR: hungry ? 0.7 : 0.2, elbowR: hungry ? 1.9 : 0.3, armR: hungry ? -0.35 : 0.2, fwdL: hungry ? 0.7 : 0.2, elbowL: hungry ? 1.9 : 0.3, armL: hungry ? -0.35 : 0.2, squash: hungry ? Math.sin(t * 9) * 0.03 : 0, nod: hungry ? 0.12 : 0 });
      if (t < 50.1) cam0 = keys([{ t: 0, p: [1.9, 1.9, -0.4], l: [-1.8, 1.3, -0.9], f: 40 }, { t: 2.0, p: [1.5, 1.8, -0.6], l: [-2.0, 1.35, -1.0], f: 34 }], X.SHIP);
      else if (t < 51.65) cam0 = keys([{ t: 2.05, p: [-0.4, 1.9, -0.6], l: [-1.2, 2.0, -2.55], f: 34, cut: true }, { t: 3.55, p: [-0.6, 1.95, -0.9], l: [-1.2, 2.0, -2.55], f: 30 }], X.SHIP);
      else cam0 = keys([{ t: 3.57, p: [0.0, 1.5, -1.3], l: [0.4, 1.3, 0.6], f: 34, cut: true }, { t: d, p: [0.1, 1.45, -1.0], l: [0.4, 1.35, 0.6], f: 28 }], X.SHIP);
      cam0.focus = headOf(Y); cam0.blur = 3;
    } else if (s.id === 13) {
      // o teste: pula do penhasco, levanta, sacode a poeira e pula de novo bem mais alto
      const top = 8.25, edge = V(24.0, top, -4.0);
      let x = 0, y = 0, z = 0, ry = -1.2, pose: Parameters<Char["pose"]>[0] = { t };
      if (t < 58.27) { const u = sm((t - 55.83) / 2.3); x = lerp(29, edge.x + 0.6, u); z = lerp(-6, edge.z, u); y = top; pose = { t, walk: u < 0.95 ? t * 1.6 : undefined, face: "proud", blink: blink(1) }; }
      else if (t < 59.3) { const u = (t - 58.27) / 1.03; x = lerp(edge.x + 0.6, 19.5, u); z = lerp(edge.z, -2.5, u); y = top * (1 - u * u) + Math.sin(u * Math.PI) * 1.2; pose = { t, face: "shock", armL: 2.4, armR: 2.4, elbowL: 0.3, elbowR: 0.3, hop: 0 }; }
      else if (t < 61.0) { const u = clamp01((t - 59.3) / 0.25); x = 19.5; z = -2.5; y = 0; const shake = t > 59.9 ? Math.sin(t * 30) * 0.3 : 0; pose = { t, face: t > 60 ? "smirk" : "dizzy", squash: (1 - u) * 0.35, armL: 0.5 + shake, armR: 0.5 - shake, tilt: shake * 0.4, lean: t < 59.9 ? 0.4 : 0 }; }
      else { const u = clamp01((t - 61.0) / 6.0); x = lerp(19.5, 2, u); z = lerp(-2.5, 12, u); y = Math.sin(u * Math.PI) * 22; const air = u > 0.02 && u < 0.98; pose = { t, face: air ? "cheer" : "laugh", armL: air ? 2.5 : 0.4, armR: air ? 2.5 : 0.4, elbowL: 0.3, elbowR: 0.3, sit: air ? 0.35 : 0 }; ry = -2.4; }
      show(Y, x, y, z, ry); Y.pose({ blink: blink(1), ...pose });
      if (t > 59.3 && t < 59.9) inst(this.dustP, 30, (i, m4) => { const r = (t - 59.3) / 0.6; const a = i * 0.7; m4.compose(V(X.SITE + 19.5 + Math.cos(a) * r * 2, 0.3 + r * 0.6, -2.5 + Math.sin(a) * r * 2), q, one.clone().multiplyScalar(1 + r * 3)); });
      const h = headOf(Y);
      if (t < 58.27) cam0 = keys([{ t: 0, p: [20, 10.5, 2], l: [26, 9.3, -5], f: 40 }, { t: 2.4, p: [21, 10.0, 1.5], l: [24.5, 9.4, -4], f: 36 }], X.SITE);
      else if (t < 59.35) cam0 = { pos: V(X.SITE + 14, 2.0, 6), look: V(X.SITE + h.x, h.y - 0.5, h.z), fov: 42, roll: 0, focus: h, blur: 0 };
      else if (t < 61.0) cam0 = keys([{ t: 3.52, p: [16.5, 1.3, 1.4], l: [19.5, 1.0, -2.5], f: 34, cut: true }, { t: 5.17, p: [16.8, 1.25, 1.0], l: [19.5, 1.05, -2.5], f: 30 }], X.SITE);
      else { const u = clamp01((t - 61.0) / 6.0); cam0 = { pos: V(X.SITE + lerp(26, 6, u), lerp(3, 14, sm(u * 1.5)), lerp(10, 22, u)), look: V(X.SITE + h.x, h.y - 0.4, h.z), fov: lerp(36, 44, u), roll: Math.sin(u * 3) * 0.05, focus: h, blur: 0 }; }
      cam0.focus = h;
    } else if (s.id === 14 || s.id === 15) {
      // o planeta é só seu: braços abertos, o relógio de 24:39, o bolo que não acende, o pôr do sol azul
      
      if (s.id === 14 && t < 69.75) {
        show(Y, -18, hills(-18, 30) * 0 + 1.2, 30, Math.PI * 0.1);
        Y.pose({ t, face: "cheer", armL: 2.3, armR: 2.3, elbowL: 0.2, elbowR: 0.2, lean: 0.12, blink: blink(1) });
        cam0 = keys([{ t: 0, p: [-24, 4, 44], l: [-18, 2.4, 30], f: 40 }, { t: 2.25, p: [-30, 12, 52], l: [-18, 2.0, 30], f: 46 }], ox);
        const rk = mesh(new THREE.DodecahedronGeometry(1.4, 0), toon("#9a5034"), V(0, 0, 0)); void rk;
      } else if (s.id === 14 && t < 72.1) {
        show(Y, 2.2, 0, 6.6, Math.PI);
        Y.pose({ t, face: "neutral", fwdL: 1.3, elbowL: 1.4, blink: blink(1) });
        this.watch.visible = true; const wp = new THREE.Vector3(); Y.armL.tip.getWorldPosition(wp); Y.root.updateMatrixWorld(true); Y.armL.tip.getWorldPosition(wp);
        this.watch.position.copy(wp).add(V(0, 0.08, 0)); this.watch.rotation.set(0.5, Math.PI, 0); this.watch.parent !== this.root && this.root.add(this.watch);
        cam0 = { pos: wp.clone().add(V(0.1, 0.45, -0.35)), look: wp.clone().add(V(0, 0.05, 0)), fov: 32, roll: 0.1, focus: wp.clone(), blur: 4 };
      } else if (s.id === 14) {
        show(Y, 2.2, 0, 6.6, 0.64); this.seat.visible = true; this.seat.position.set(2.2 - 0.05, 0.22, 6.6 - 0.12);
        this.cake.visible = true; this.cake.position.set(X.SITE + 2.2 + 0.36, 0, 6.6 + 0.48); this.cake.parent !== this.root && this.root.add(this.cake);
        const strike = Math.floor((t - 72.2) / 1.1) % 2 === 0;
        Y.root.position.y = 0; Y.pose({ t, sit: 0.9, face: t > 76 ? "sad" : strike ? "smile" : "worried", fwdR: 1.0 + (strike ? Math.sin(t * 20) * 0.15 : 0), elbowR: 0.8, fwdL: 0.6, elbowL: 0.6, nod: 0.25, blink: blink(1) });
        Y.root.position.y = -0.05;
        cam0 = keys([{ t: 4.6, p: [3.5, 1.5, 9.6], l: [2.4, 0.95, 6.9], f: 38 }, { t: d, p: [3.3, 1.45, 9.2], l: [2.4, 0.98, 6.9], f: 35 }], X.SITE);
        cam0.focus = headOf(Y); cam0.blur = 3;
      } else {
        show(Y, -18, 1.2, 30, Math.PI * 0.85); Y.root.position.y = 0.6;
        Y.pose({ t, sit: 1, face: "smile", nod: -0.1, blink: blink(1), fwdL: 0.5, fwdR: 0.5, elbowL: 1.2, elbowR: 1.2 });
        cam0 = keys([{ t: 0, p: [-15, 1.4, 34.5], l: [-22, 3.0, 18], f: 42 }, { t: d, p: [-15.5, 1.5, 34], l: [-22, 3.4, 18], f: 40 }], ox);
        cam0.focus = headOf(Y); cam0.blur = 0;
      }
    } else if (s.id === 16) {
      // noite: Fobos atravessa o céu do oeste pro leste, duas vezes; depois, o caderno
      this.phobos.visible = t < 88.9;
      const pass = ((t - 79.15) / 2.6) % 1, crossing = t < 84.7;
      const az = lerp(-1.2, 1.2, pass);
      const big = t > 84.7 ? lerp(5, 16, sm((t - 84.7) / 3.5)) : 4;
      this.phobos.position.set(X.SITE + 14 + Math.sin(az) * 120, crossing ? 20 + Math.cos(az) * 40 : 55, 20 - Math.cos(az) * 120 * (crossing ? 1 : 0.6));
      this.phobos.scale.setScalar(big); this.phobos.rotation.set(t * 0.3, t * 0.5, 0);
      show(Y, 14, 0.25, 22, Math.PI);
      Y.root.rotation.x = -1.35;
      Y.pose({ t, face: t > 84.7 ? "shock" : "smile", fwdL: 0.0, fwdR: 0.0, armL: 1.0, armR: 1.0, elbowL: 2.4, elbowR: 2.4, blink: blink(1) });
      if (t < 88.95) { const lk = this.phobos.position.clone(); cam0 = { pos: V(X.SITE + 15.6, 0.9, 23.2), look: lk.lerp(V(X.SITE + 14, 0.3, 21.0), 0.42), fov: 60, roll: 0, focus: V(X.SITE + 14, 0.5, 21.0), blur: 0 }; }
      else {
        show(Y, 14, 0, 22, Math.PI); Y.root.rotation.x = 0; Y.root.position.y = -0.05; this.seat.visible = true; this.seat.position.set(14, 0.22, 22.12);
        Y.pose({ t, sit: 1, face: "smirk", fwdL: 1.0, fwdR: 1.0, elbowL: 0.9, elbowR: 0.9 + Math.sin(t * 16) * 0.12, nod: 0.3, blink: blink(1) });
        this.notebook.visible = true; this.notebook.position.set(X.SITE + 14, 0.78, 21.6); this.notebook.rotation.set(-0.25, Math.PI, 0); this.notebook.parent !== this.root && this.root.add(this.notebook);
        cam0 = keys([{ t: 9.8, p: [14, 1.75, 21.2], l: [14, 0.75, 21.65], f: 36 }, { t: d, p: [14, 1.6, 21.3], l: [14, 0.77, 21.65], f: 32 }], X.SITE);
        cam0.focus = V(X.SITE + 14, 0.78, 21.6); cam0.blur = 2;
      }
    } else if (s.id === 17) {
      show(Y, 0, 0, 0, Math.PI * 0.75);
      Y.pose({ t, face: "proud", armL: 0.4, fwdR: 2.6, elbowR: 0.2, blink: blink(1) });
      cam0 = keys([{ t: 0, p: [-6, 2.4, 7], l: [0, 1.6, 0], f: 36 }, { t: d, p: [-9, 5, 12], l: [0, 1.2, 0], f: 44 }], X.VOLC);
      cam0.focus = headOf(Y); cam0.blur = 0;
    } else if (s.id === 18) {
      const u = k / d; show(Y, 0, 0, lerp(12, 4, u), Math.PI);
      Y.pose({ t, walk: t * 1.6, face: "smile", blink: blink(1) });
      cam0 = keys([{ t: 0, p: [3, 26, 30], l: [0, 1, 6], f: 40 }, { t: d, p: [2, 14, 20], l: [0, 1, 3], f: 40 }], X.CANYON);
      cam0.focus = headOf(Y); cam0.blur = 0;
    } else if (s.id === 19) {
      // polo sul: neve de gelo seco caindo, e o floco é um cubinho
      show(Y, 0, 0, 0, 0.3);
      const catchIt = t > 100.2;
      Y.pose({ t, face: t > 101.6 ? "shock" : "smile", fwdR: catchIt ? 1.2 : 0.4, elbowR: catchIt ? 1.1 : 0.3, armL: 0.3, blink: blink(1), nod: catchIt ? 0.15 : -0.15 });
      inst(this.snowP, 500, (i, m4) => { const fx = ((i * 37.13) % 30) - 15, fz = ((i * 91.7) % 30) - 15, fy = 12 - ((t * 0.9 + i * 0.173) % 12); e.set(t + i, t * 1.3 + i, 0); q.setFromEuler(e); m4.compose(V(X.POLE + fx, fy, fz), q, one); });
      if (catchIt) { Y.root.updateMatrixWorld(true); const wp = new THREE.Vector3(); Y.armR.tip.getWorldPosition(wp); this.cube.visible = true; this.cube.position.set(wp.x - X.POLE, wp.y + 0.09 - Math.max(0, 1 - (t - 100.2) / 0.6) * -0.8, wp.z); this.cube.rotation.set(0.3, t, 0.2); }
      if (t < 101.6) cam0 = keys([{ t: 0, p: [5, 3, 9], l: [0, 1.4, 0], f: 40 }, { t: 2.6, p: [3.2, 1.8, 5], l: [0, 1.5, 0], f: 36 }, { t: d - 1.1, p: [2.2, 1.6, 3.4], l: [0.2, 1.4, 0.4], f: 32 }], X.POLE);
      else { const c = this.cube.position.clone().add(V(X.POLE, 0, 0)); cam0 = { pos: c.clone().add(V(0.35, 0.12, 0.45)), look: c, fov: 30, roll: 0, focus: c, blur: 4 }; }
      if (!cam0.focus || t < 101.6) cam0.focus = headOf(Y);
      cam0.blur = t < 101.6 ? 2 : 4;
    } else if (s.id === 20) {
      // o robô: encontro, a tempestade de 2018, limpar os painéis, piadas, melhor amigo
      const solar = this.rov.children.filter((c) => (c as THREE.Mesh).material && ((c as THREE.Mesh).material as THREE.Material).name === "solar");
      const clean = sm((t - 115.2) / 3.2);
      for (const p of solar) ((p as THREE.Mesh).material as THREE.MeshToonMaterial).color.set(new THREE.Color("#b9805d").lerp(new THREE.Color("#ffffff"), clean));
      const head = this.rov.getObjectByName("head")!;
      head.rotation.y = 0; head.rotation.x = 0;
      const flash = t > 108.77 && t < 115.1;
      if (t < 107.6) { const u = sm((t - 102.72) / 4.2); show(Y, lerp(-14, -2.2, u), 0, lerp(16, 2.4, u), Math.atan2(2.2, -14)); Y.pose({ t, walk: u < 0.97 ? t * 1.7 : undefined, face: u > 0.6 ? "shock" : "neutral", blink: blink(1) }); }
      else if (!flash) {
        show(Y, -1.9, 0, 1.9, 0); Y.root.rotation.y = faceTo(Y, 0, 0);
        const sitting = t > 120.6;
        if (sitting) { Y.root.position.set(X.VALLEY - 1.75, -0.35, 1.25); Y.root.rotation.y = faceTo(Y, -4, 6); }
        const joke = t > 117 && t < 120.6;
        Y.pose({ t, sit: sitting ? 1 : 0, face: sitting ? "smile" : joke ? (t > 118.8 ? "neutral" : "laugh") : t < 109 ? "cheer" : "smile", blink: blink(1),
          fwdR: t > 115.1 && t < 117 ? 1.4 + Math.sin(t * 9) * 0.25 : 0.3, elbowR: 0.4, armR: t > 115.1 && t < 117 ? 0.2 + Math.sin(t * 9) * 0.3 : 0.2, armL: sitting ? 1.0 : 0.2, fwdL: sitting ? 0.6 : 0.2,
          lean: joke && t < 118.8 ? 0.2 + Math.abs(Math.sin(t * 10)) * 0.05 : 0, hop: joke && t < 118.8 ? Math.abs(Math.sin(t * 10)) * 0.04 : 0, tilt: sitting ? 0.25 : 0 });
        if (!sitting) Y.root.position.x = X.VALLEY - 1.9;
      }
      if (flash) {
        const dark = sm((t - 110) / 3.5);
        inst(this.dustP, 400, (i, m4) => { const r = (t * 0.35 + i * 0.0137) % 1; m4.compose(V(X.VALLEY + ((i * 17.3) % 40) - 20 + r * 30, 0.3 + ((i * 7.1) % 8), ((i * 13.7) % 40) - 20), q, one.clone().multiplyScalar(4 + (i % 5))); });
        this._flashDark = dark;
      } else this._flashDark = 0;
      if (t < 107.6) cam0 = keys([{ t: 0, p: [-22, 5, 26], l: [-4, 1.0, 2], f: 40 }, { t: 4.9, p: [-8, 2.2, 10], l: [0, 1.0, 0], f: 38 }], X.VALLEY);
      else if (t < 108.77) cam0 = keys([{ t: 4.95, p: [1.6, 1.6, 2.6], l: [0.2, 1.9, 0.2], f: 32, cut: true }, { t: 6.05, p: [1.4, 1.55, 2.3], l: [0.25, 2.0, 0.25], f: 28 }], X.VALLEY);
      else if (flash) cam0 = keys([{ t: 6.05, p: [4.5, 1.2, 6.5], l: [0, 1.5, 0], f: 40, cut: true }, { t: 12.3, p: [3.5, 1.0, 5.2], l: [0, 2.2, 0], f: 44 }], X.VALLEY);
      else if (t < 117) cam0 = keys([{ t: 12.4, p: [1.4, 2.6, -1.6], l: [-1.7, 1.2, 1.7], f: 38, cut: true }, { t: 14.3, p: [1.0, 2.5, -1.9], l: [-1.7, 1.25, 1.7], f: 35 }], X.VALLEY);
      else if (t < 120.6) cam0 = keys([{ t: 14.3, p: [0.6, 1.9, -0.9], l: [-1.8, 1.35, 1.8], f: 32, cut: true }, { t: 16.1, p: [0.4, 1.85, -1.1], l: [-1.8, 1.35, 1.8], f: 30 }, { t: 16.15, p: [1.3, 2.0, 1.9], l: [0.46, 2.3, 0.4], f: 32, cut: true }, { t: 17.9, p: [1.2, 1.95, 1.8], l: [0.46, 2.3, 0.4], f: 30 }], X.VALLEY);
      else cam0 = keys([{ t: 17.95, p: [-3.5, 1.4, 5.5], l: [-0.8, 0.9, 0.6], f: 34, cut: true }, { t: d, p: [-3.2, 1.35, 5.0], l: [-0.8, 0.9, 0.6], f: 32 }], X.VALLEY);
      cam0.focus = Y.root.visible ? headOf(Y) : V(X.VALLEY, 1.5, 0); cam0.blur = 2;
    } else if (s.id === 21) {
      // a tempestade chega; você encosta no robô e espera
      const arrive = sm((t - 122.48) / 1.8);
      this.dustWall.visible = t < 124.4; this.dustWall.position.set(0, 25, lerp(-160, 10, arrive)); (this.dustWall.material as THREE.MeshBasicMaterial).opacity = 0.95;
      inst(this.dustP, t > 123.6 ? 500 : 0, (i, m4) => { const r = (t * 0.6 + i * 0.0137) % 1; m4.compose(V(X.VALLEY + ((i * 17.3) % 30) - 15 + r * 22 - 11, 0.2 + ((i * 7.1) % 6), ((i * 13.7) % 30) - 15), q, one.clone().multiplyScalar(3 + (i % 5))); });
      show(Y, -1.75, -0.35, 1.25, 0); Y.root.rotation.y = faceTo(Y, -4, 6);
      Y.pose({ t, sit: 1, face: t > 129.6 ? "neutral" : "worried", blink: t > 127 ? (Math.sin(t) > 0.6 ? 1 : blink(1)) : blink(1), tilt: t > 125.6 ? 0.45 : 0.1, armL: 1.0, fwdL: 0.6, elbowL: 0.4 });
      if (t < 124.3) cam0 = keys([{ t: 0, p: [-6, 2.0, 10], l: [-2, 3.0, -20], f: 46 }, { t: 1.8, p: [-5.5, 1.9, 9.5], l: [-1.5, 2.6, -8], f: 44 }], X.VALLEY);
      else cam0 = keys([{ t: 1.85, p: [-3.2, 1.3, 4.4], l: [-1.0, 0.9, 0.8], f: 34, cut: true }, { t: d, p: [-2.6, 1.15, 3.6], l: [-1.0, 0.95, 0.8], f: 30 }], X.VALLEY);
      cam0.focus = headOf(Y); cam0.blur = 2;
    } else if (s.id === 22) {
      // a espera: risquinhos na pedra; depois o SOCORRO de pedras visto lá de cima
      if (t < 136.27) {
        show(Y, -2.6, -0.3, 2.6, faceTo(Y, -3.2, 1.4)); Y.root.rotation.y = Math.atan2(-0.6, -1.2);
        Y.pose({ t, sit: 1, face: "neutral", fwdR: 1.2, elbowR: 0.5 + Math.abs(Math.sin(t * 6)) * 0.4, armR: 0.1, nod: 0.2, blink: blink(1) });
        cam0 = keys([{ t: 0, p: [-6.2, 1.8, 5.4], l: [-2.9, 0.8, 2.0], f: 38 }, { t: 4.4, p: [-5.8, 1.7, 5.0], l: [-2.9, 0.8, 2.0], f: 35 }], X.VALLEY);
        cam0.focus = V(X.VALLEY - 3.2, 0.8, 1.5); cam0.blur = 2;
      } else {
        show(Y, 19, 0, 38, 0); Y.root.position.y = flatNear(14)(19, 38);
        Y.pose({ t, face: "cheer", armL: 2.4 + Math.sin(t * 8) * 0.2, armR: 2.4 + Math.cos(t * 8) * 0.2, elbowL: 0.3, elbowR: 0.3, blink: blink(1) });
        if (t < 140.4) cam0 = keys([{ t: 4.47, p: [0, 86, 52], l: [0, 0, 34], f: 46, cut: true }, { t: 8.6, p: [0, 82, 50], l: [0, 0, 35], f: 46 }], X.VALLEY);
        else cam0 = keys([{ t: 8.6, p: [0, 82, 50], l: [0, 0, 35], f: 46 }, { t: 9.6, p: [0, 80, 60], l: [0, 0, 43], f: 46 }, { t: d, p: [0, 78, 61], l: [0, 0, 44], f: 45 }], X.VALLEY);
        cam0.blur = 0;
      }
    } else if (s.id === 23) {
      // o resgate pousa; você acena coberto de poeira; o comandante pergunta; o robô não responde
      const land = sm((t - 143.38) / 2.6);
      this.landerB.position.set(-12, lerp(26, 0, land), -6);
      for (const [i, fl] of this.flames.entries()) { fl.visible = land < 0.99; fl.position.set(-12 + Math.cos(i * 1.57) * 0.8, this.landerB.position.y + 0.3, -6 + Math.sin(i * 1.57) * 0.8); fl.scale.setScalar(1 + Math.sin(t * 40 + i) * 0.2); }
      inst(this.dustP, land > 0.6 && land < 1 ? 160 : t < 147.4 && land >= 1 ? 160 : 0, (i, m4) => { const r = ((t - 145) * 0.5 + i * 0.0137) % 1; const a = i * 2.39; m4.compose(V(X.VALLEY - 12 + Math.cos(a) * r * 9, 0.5 + r * 1.5, -6 + Math.sin(a) * r * 9), q, one.clone().multiplyScalar(3 + r * 6)); });
      show(YD, -2.2, 0, 2.6, 0); YD.root.rotation.y = faceTo(YD, -9, -2);
      const waving = t < 149.5 || t > 153.75;
      YD.pose({ t, face: t > 146 ? "laugh" : "cheer", armR: waving ? 2.4 + Math.sin(t * 9) * 0.35 : 0.3, elbowR: 0.4, armL: 0.3, blink: blink(1), hop: Math.abs(Math.sin(t * 6)) * 0.03 });
      const walk = sm((t - 146.2) / 2.6);
      const crewEnd: [number, number][] = [[-4.3, -0.2], [-5.8, -1.6], [-6.6, 0.4]];
      crew.forEach((c, i) => { show(c, lerp(-10, crewEnd[i][0], walk), 0, lerp(-3.5, crewEnd[i][1], walk), 0); c.root.rotation.y = faceTo(c, -2.2, 2.6); c.pose({ t: t + i, walk: walk > 0.02 && walk < 0.98 ? t * 1.5 + i * 0.3 : undefined, face: i === 0 ? (t > 152.6 && t < 153.6 ? "talk" : t > 149.5 ? "shock" : "neutral") : "neutral", mouth: t > 152.6 && t < 153.6 ? Math.abs(Math.sin(t * 16)) : 0, blink: blink(4 + i) }); });
      const cmd = crew[0];
      if (t > 150.5 && t < 152.5) cmd.root.rotation.y = faceTo(cmd, 0, 0);
      if (t < 146.2) cam0 = keys([{ t: 0, p: [6, 2.0, 12], l: [-10, 8, -6], f: 46 }, { t: 2.8, p: [5, 1.6, 10], l: [-8, 3, -4], f: 44 }], X.VALLEY);
      else if (t < 149.5) cam0 = keys([{ t: 2.85, p: [-5.4, 1.7, 1.3], l: [-2.2, 1.5, 2.6], f: 38, cut: true }, { t: 6.1, p: [-5.0, 1.65, 1.0], l: [-2.2, 1.5, 2.6], f: 34 }], X.VALLEY);
      else if (t < 153.75) { const hc = headOf(cmd), hy = headOf(YD); const dd = hy.clone().sub(hc).setY(0).normalize(); const pp = V(-dd.z, 0, dd.x); cam0 = { pos: hy.clone().addScaledVector(dd, 1.4).addScaledVector(pp, 0.75).add(V(0, 0.1, 0)), look: hc.clone().add(V(0, -0.3, 0)), fov: 32, roll: 0, focus: hc, blur: 3 }; }
      else cam0 = keys([{ t: 10.4, p: [1.6, 1.6, 2.4], l: [0.46, 2.2, 0.35], f: 30, cut: true }, { t: d, p: [1.5, 1.55, 2.2], l: [0.46, 2.2, 0.35], f: 27 }], X.VALLEY);
      if (!cam0.focus || t < 149.5) cam0.focus = headOf(YD);
      cam0.blur = 2;
    } else if (s.id === 24) {
      // a nave voltando pra Terra
      this.ship.visible = true; this.earth.rotation.y = t * 0.05;
      const u = k / d; this.ship.position.set(lerp(4, -1, u), lerp(1, 0, u), lerp(80, 120, u)); this.ship.rotation.set(0, 0.1, 0.05);
      const sp = this.ship.position;
      cam0 = { pos: V(X.SPACE + sp.x + 10, sp.y + 5, sp.z - 24), look: V(X.SPACE + sp.x, sp.y, sp.z + 25), fov: 46, roll: 0.04, focus: V(X.SPACE + sp.x, sp.y, sp.z), blur: 0 };
    } else if (s.id === 25) {
      show(YE, 0, 0.75, -1.4, 0); YE.pose({ t, sit: 1, face: "worried", blink: blink(1), fwdL: 0.4, fwdR: 0.4 }); YE.root.position.y = 0.42;
      sci.forEach((c, i) => { const a = Math.PI + (-0.9 + i * 0.9); show(c, Math.sin(a) * 1.5, 0, -1.4 + Math.cos(a) * 1.5, 0); c.root.rotation.y = faceTo(c, 0, -1.4); c.pose({ t: t + i, face: i === 1 ? "shock" : "smile", fwdR: 1.0, elbowR: 1.2 + Math.sin(t * 8 + i) * 0.2, blink: blink(7 + i), nod: 0.1 }); });
      cam0 = keys([{ t: 0, p: [0.6, 1.9, 3.6], l: [0, 1.3, -1.6], f: 40 }, { t: d, p: [0.3, 1.8, 3.1], l: [0, 1.32, -1.6], f: 37 }], X.LAB);
      cam0.focus = headOf(YE); cam0.blur = 2;
    } else if (s.id === 26) {
      show(YE, 0, 0, -1.0, 0); YE.pose({ t, face: "smile", armR: 0.6 + Math.sin(t * 5) * 0.1, blink: blink(1) });
      rep.forEach((c, i) => { const x = [-2.4, -1.3, 1.3, 2.4][i]; show(c, x, 0, 1.0 + (i % 2) * 0.35, 0); c.root.rotation.y = faceTo(c, 0, -1); c.pose({ t: t + i, face: "talk", mouth: Math.abs(Math.sin(t * 14 + i * 2)), fwdR: 1.45, elbowR: 0.5, lean: -0.1, blink: blink(9 + i) }); });
      this.flashes.forEach((fl, i) => { const on = Math.sin(t * 7 + i * 2.1) > 0.93; fl.visible = on; this.flashLights[i].intensity = on ? 20 : 0; });
      cam0 = keys([{ t: 0, p: [0.9, 2.6, 4.8], l: [0, 1.3, -1.0], f: 38 }, { t: d, p: [-0.7, 2.5, 4.4], l: [0, 1.32, -1.0], f: 35 }], X.PRESS);
      cam0.focus = headOf(YE); cam0.blur = 3;
    } else {
      // em casa: a porta abre e a avalanche de boletos
      const open = eo((t - 162.9) / 0.6);
      this.doorHome.rotation.y = open * 1.6;
      show(YE, 0, 0, lerp(-3.2, -2.2, sm((t - 162.8) / 1.0)), 0);
      const hit = t > 164.6;
      YE.pose({ t, face: hit ? (t > 166.6 ? "sad" : "shock") : "smile", armL: hit ? 2.2 : 0.3, armR: hit ? 2.2 : 0.3, elbowL: hit ? 0.8 : 0.3, elbowR: hit ? 0.8 : 0.3, lean: hit ? 0.2 : 0, blink: blink(1) });
      const fall = clamp01((t - 164.4) / 3.5);
      inst(this.mailP, Math.floor(260 * clamp01((t - 164.4) / 1.5)), (i, m4) => { const r = clamp01(((t - 164.4) - i * 0.006) / 1.4); const sx = ((i * 0.37) % 1 - 0.5) * 2.6, sz = ((i * 0.61) % 1) * 2.4 - 3.6; const y = lerp(2.6, 0.05 + (i % 40) * 0.02 * fall, ei(r)); e.set(r < 1 ? t * 3 + i : -Math.PI / 2, i, r < 1 ? t * 2 + i : i); q.setFromEuler(e); m4.compose(V(X.HOME + sx, y, sz + r * 1.2), q, one); });
      this.pileMesh.scale.set(1, 1 + fall * 2, 1);
      if (t < 164.7) cam0 = keys([{ t: 0, p: [1.6, 1.7, 1.2], l: [0, 1.4, -3.4], f: 40 }, { t: 1.9, p: [1.2, 1.6, 0.6], l: [0, 1.4, -3.2], f: 36 }], X.HOME);
      else if (t < 166.6) { const h = headOf(YE); cam0 = { pos: h.clone().add(V(0.6, 0.1, 1.7)), look: h.clone().add(V(0, -0.15, 0)), fov: 32, roll: 0.04, focus: h, blur: 3 }; }
      else cam0 = keys([{ t: 3.9, p: [1.2, 1.7, 1.2], l: [0, 1.1, -2.4], f: 38, cut: true }, { t: d, p: [2.8, 3.4, 3.2], l: [0, 0.8, -2.2], f: 46 }], X.HOME);
      if (t < 164.7) cam0.focus = headOf(YE);
      cam0.blur = 2;
    }

    // sombras de contato
    for (const [c, sh] of this.shadows) {
      sh.visible = c.root.visible && !["space", "inside"].includes(s.look) || (c.root.visible && s.look === "inside");
      if (!sh.visible) continue;
      const p = c.root.position; const gy = this.groundAt(p.x, p.z, s);
      const air = Math.max(0, p.y - gy);
      sh.position.set(p.x, gy + 0.02, p.z + 0.02);
      const scl = (c.look.belly ? 1.0 : 0.8) * (c.look.scale ?? 1) * (1 + air * 0.25);
      sh.scale.set(scl, 1, scl * 0.8); (sh.material as THREE.MeshBasicMaterial).opacity = Math.max(0.15, 1 - air * 0.35);
    }
    const cloth = this.flag.getObjectByName("cloth"); if (cloth) cloth.rotation.y = Math.sin(t * 2) * 0.15;

    // câmera
    const c = cam0!;
    cam.position.copy(c.pos); cam.up.set(0, 1, 0); cam.lookAt(c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);

    // luz e céu da cena
    let L = LOOKS[s.look];
    if (s.id === 20 && this._flashDark > 0) L = { ...LOOKS.storm, fog: [LOOKS.storm.fog[0], lerp(60, 4, this._flashDark), lerp(320, 30, this._flashDark)] as [string, number, number], sunAmt: 1 - this._flashDark };
    (skyMat.uniforms.top.value as THREE.Color).set(L.top); (skyMat.uniforms.hor.value as THREE.Color).set(L.hor);
    skyMat.uniforms.stars.value = L.stars; skyMat.uniforms.sunAmt.value = L.sunAmt;
    const sunDir = s.look === "sunset" ? V(-0.3, 0.06, -1).normalize() : s.look === "night" ? V(0.3, 0.6, 0.5).normalize() : s.look === "space" ? V(1, 0.3, 0.4).normalize() : V(0.55, 0.72, -0.42).normalize();
    (skyMat.uniforms.sunDir.value as THREE.Vector3).copy(sunDir); (skyMat.uniforms.sunCol.value as THREE.Color).set(s.look === "sunset" ? "#9fd0ff" : "#fff0d8");
    this.sky.position.copy(cam.position);
    this.hemi.color.set(L.hemi[0]); this.hemi.groundColor.set(L.hemi[1]); this.hemi.intensity = L.hemi[2];
    this.sun.color.set(L.sun[0]); this.sun.intensity = L.sun[1];
    const focus = c.focus.clone();
    this.sun.position.copy(focus).addScaledVector(sunDir, 80); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; const Rr = [13, 22].includes(s.id) ? 40 : 12;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 10; sc.far = 200; sc.updateProjectionMatrix();
    const away = focus.clone().sub(cam.position); away.y = 0; if (away.lengthSq() < 1e-6) away.set(0, 0, -1); away.normalize();
    this.rim.color.set(L.rim[0]); this.rim.intensity = L.rim[1];
    this.rim.position.copy(focus).addScaledVector(away, 30).add(V(0, 16, 0)); this.rim.target.position.copy(focus);
    this.fog.color.set(L.fog[0]); this.fog.near = L.fog[1]; this.fog.far = L.fog[2];
    scene.fog = this.fog; scene.background = null;
    this.grade = L.grade;
    void TALK;
    return c;
  }
  /** capa: você sem traje em Marte, braços abertos, ao lado do robô; céu escuro com Fobos e brilho quente atrás */
  capa(cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    this.update(F(121), cam, scene);
    for (const c of this.all()) c.root.visible = false;
    for (const [, sh] of this.shadows) sh.visible = false;
    const Y = this.Y, ox = R.VALLEY;
    Y.root.visible = true; Y.root.position.set(ox - 0.75, 0, 2.2); Y.root.rotation.set(0, 0.25, 0);
    Y.pose({ t: 1, face: "cheer", armL: 2.3, armR: 2.3, elbowL: 0.25, elbowR: 0.25, lean: 0.08, hop: 0.05 });
    const sh = this.shadows.get(Y)!; sh.visible = true; sh.position.set(ox - 0.75, 0.02, 2.22); sh.scale.set(0.9, 1, 0.7);
    this.rov.rotation.y = -0.5; const head = this.rov.getObjectByName("head")!; head.rotation.y = 0.6;
    for (const p of this.rov.children) { const m = (p as THREE.Mesh).material as THREE.MeshToonMaterial; if (m && m.name === "solar") m.color.set("#ffffff"); }
    this.phobos.visible = true; this.phobos.scale.setScalar(5); this.phobos.position.set(ox + 9, 33, -70);
    this.dustP.count = 0; this.dustWall.visible = false; this.tally.visible = false;
    const look = V(ox - 0.4, 1.4, 1.0);
    cam.position.set(ox + 0.1, 1.3, 8.8); cam.up.set(0, 1, 0); cam.lookAt(look); cam.fov = 40; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    (skyMat.uniforms.top.value as THREE.Color).set("#0a0814"); (skyMat.uniforms.hor.value as THREE.Color).set("#5a2a1e");
    skyMat.uniforms.stars.value = 1; skyMat.uniforms.sunAmt.value = 0; this.sky.position.copy(cam.position);
    this.fog.color.set("#3a1c14"); this.fog.near = 12; this.fog.far = 90; scene.fog = this.fog;
    const glow = sprite("rgba(255,150,80,.85)", 11); glow.position.set(ox - 0.6, 2.2, -3.5); this.root.add(glow);
    this.sun.color.set("#ffd2a8"); this.sun.intensity = 2.6; this.sun.position.copy(look).addScaledVector(V(-0.4, 0.6, 0.7).normalize(), 60); this.sun.target.position.copy(look);
    this.hemi.color.set("#c89a8a"); this.hemi.groundColor.set("#3a1a10"); this.hemi.intensity = 0.55;
    this.rim.color.set("#ff9a5a"); this.rim.intensity = 2.0; this.rim.position.copy(look).add(V(0, 12, -30)); this.rim.target.position.copy(look);
    this.grade = "golden";
    return { focus: this.Y.root.position.clone().add(V(0, 1.46, 0)) };
  }
  _flashDark = 0;
  grade: "day" | "golden" = "day";
  private groundAt(x: number, z: number, s: Scene) {
    if (x > R.SITE - 500 && x < R.SITE + 500) return flatNear(42)(x - R.SITE, z);
    if (x > R.VALLEY - 500 && x < R.VALLEY + 500) return flatNear(14)(x - R.VALLEY, z);
    if (x > R.POLE - 500 && x < R.POLE + 500) return flatNear(8)(x - R.POLE, z) * 0.6;
    void s; return 0;
  }
}
