// Ajudantes comuns do episódio "Imortal no Mar" (16:9).
import * as THREE from "three";
import { toon, GRADMAP } from "./chars";
import { NOINK } from "../pisa/ink";

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = clamp01(x); return u * u * u * (u * (6 * u - 15) + 10); };
export const eo = (x: number) => 1 - (1 - clamp01(x)) ** 3;
export const ei = (x: number) => clamp01(x) ** 2;
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const seg01 = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));
export type V3 = [number, number, number];

export const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
};
let seed = 11;
export const setSeed = (s: number) => { seed = s; };
export const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
export const toonMap = (map: THREE.Texture, color = "#ffffff") => new THREE.MeshToonMaterial({ map, gradientMap: GRADMAP, color });
export const basic = (c: string, opts: THREE.MeshBasicMaterialParameters = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...opts });
export const mesh = (g: THREE.BufferGeometry, m: THREE.Material, pos: THREE.Vector3, opts: { cast?: boolean; recv?: boolean; noink?: boolean } = {}) => {
  const x = new THREE.Mesh(g, m); x.position.copy(pos);
  x.castShadow = opts.cast ?? true; x.receiveShadow = opts.recv ?? true;
  if (opts.noink) x.layers.set(NOINK);
  return x;
};
export const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
export const cyl = (r1: number, r2: number, h: number, n = 24) => new THREE.CylinderGeometry(r1, r2, h, n);
export const sph = (r: number, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b);
export const blobTex = canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  gr.addColorStop(0, "rgba(20,12,16,.6)"); gr.addColorStop(0.55, "rgba(20,12,16,.28)"); gr.addColorStop(1, "rgba(20,12,16,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const glowCache = new Map<string, THREE.Texture>();
export const glowTex = (c: string) => {
  let t = glowCache.get(c);
  if (!t) {
    t = canvasTex(128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 2, 64, 64, 62); gr.addColorStop(0, c); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
    glowCache.set(c, t);
  }
  return t;
};
/** brilho aditivo virado pra câmera (o chamador gira com lookAt/quaternion) */
export const sprite = (c: string, s: number, opacity = 1) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s), new THREE.MeshBasicMaterial({ map: glowTex(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity, toneMapped: false, fog: false }));
  m.layers.set(NOINK); m.userData.billboard = true; return m;
};
/** texto pintado (placas, papéis, telas) */
export const textTex = (lines: string[], w: number, h: number, bg: string, fg: string, size: number, font = "800 {s}px Helvetica, Arial, sans-serif", rot = 0) => canvasTex(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.font = font.replace("{s}", String(size));
  g.translate(w / 2, h / 2); g.rotate(rot);
  lines.forEach((l, i) => g.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.25));
});
export const HAND = "700 {s}px 'Marker Felt', 'Comic Sans MS', 'Segoe Script', cursive";
export const wood = (base: string, dark = "rgba(60,30,15,.35)", rep: [number, number] = [1, 1]) => toonMap(canvasTex(256, 256, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) { g.fillStyle = dark; g.fillRect(0, y, 256, 3); }
  for (let i = 0; i < 60; i++) { g.strokeStyle = "rgba(40,20,10,.18)"; g.lineWidth = 1.5; const y = rnd() * 256; g.beginPath(); g.moveTo(rnd() * 256, y); g.lineTo(rnd() * 256, y + (rnd() - 0.5) * 6); g.stroke(); }
}, rep));
export { toon, GRADMAP, NOINK };
