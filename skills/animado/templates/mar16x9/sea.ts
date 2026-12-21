// Mar (ondas por vértice, recentrado na câmera), céu com sol, lua e estrelas, e a tabela de luzes de cada clima.
import * as THREE from "three";
import { GRADMAP, NOINK, lerp as _lerp } from "./util";

export type Look = "dawn" | "day" | "tropic" | "sunset" | "green" | "storm" | "night" | "moon" | "under" | "underNight" | "deep" | "ice" | "polar" | "cabin" | "boiler" | "home" | "gray" | "bright";
export type LookCfg = {
  top: string; hor: string; fog: [string, number, number]; sun: [string, number]; hemi: [string, string, number]; rim: [string, number];
  stars: number; sunAmt: number; moon: number; sea: [string, string]; grade: "day" | "golden"; sunDir: [number, number, number]; exposure?: number;
};
export const LOOKS: Record<Look, LookCfg> = {
  dawn: { top: "#3d5a96", hor: "#f7b98c", fog: ["#e8b89a", 80, 900], sun: ["#ffe2cc", 2.4], hemi: ["#b8c8f0", "#5a4038", 0.7], rim: ["#ffd0a0", 1.6], stars: 0.15, sunAmt: 1.4, moon: 0, sea: ["#2a5684", "#8ab0c8"], grade: "golden", sunDir: [0.2, 0.12, 1] },
  day: { top: "#3a86d6", hor: "#c4e2f4", fog: ["#bcdcef", 120, 1400], sun: ["#fff2dc", 3.0], hemi: ["#cfe6ff", "#6a5a48", 0.85], rim: ["#ffe2b8", 1.1], stars: 0, sunAmt: 1, moon: 0, sea: ["#1f6fa8", "#7fc6e6"], grade: "day", sunDir: [0.5, 0.75, 0.4] },
  tropic: { top: "#2f8ee0", hor: "#c8eef6", fog: ["#c4e8f2", 120, 1400], sun: ["#fff2dc", 3.1], hemi: ["#d2ecff", "#7a6a50", 0.85], rim: ["#ffe2b8", 1.1], stars: 0, sunAmt: 1, moon: 0, sea: ["#139ab0", "#8fe6e6"], grade: "day", sunDir: [0.45, 0.78, 0.45] },
  sunset: { top: "#33285c", hor: "#ff9a5c", fog: ["#e88a62", 80, 900], sun: ["#ffb070", 2.6], hemi: ["#a8a0d8", "#5a3028", 0.6], rim: ["#ff9a5a", 2.0], stars: 0.2, sunAmt: 1.8, moon: 0, sea: ["#2a3462", "#a88aa0"], grade: "golden", sunDir: [-0.3, 0.1, 1] },
  green: { top: "#1e2d22", hor: "#7a9a62", fog: ["#5a7a52", 30, 260], sun: ["#cfe8b0", 1.2], hemi: ["#a8c898", "#1a2018", 0.7], rim: ["#b8f0a0", 1.4], stars: 0, sunAmt: 0.3, moon: 0, sea: ["#1d3a34", "#8ab89a"], grade: "day", sunDir: [0.3, 0.6, 0.5] },
  storm: { top: "#2a3038", hor: "#7a8490", fog: ["#6a7480", 30, 260], sun: ["#dfe6f0", 1.3], hemi: ["#b0bccc", "#202428", 0.75], rim: ["#c8d8f0", 1.2], stars: 0, sunAmt: 0.2, moon: 0, sea: ["#22323e", "#a8b8c4"], grade: "day", sunDir: [0.3, 0.7, 0.4] },
  night: { top: "#04060f", hor: "#1a2444", fog: ["#141c34", 60, 700], sun: ["#9fb4ff", 1.0], hemi: ["#5a6aa8", "#141018", 0.5], rim: ["#8faaff", 1.6], stars: 1, sunAmt: 0, moon: 0, sea: ["#0c1a32", "#3a5a8a"], grade: "golden", sunDir: [-0.4, 0.55, 0.6] },
  moon: { top: "#06091a", hor: "#22305a", fog: ["#1a2448", 60, 700], sun: ["#c8d6ff", 1.5], hemi: ["#6a7ab8", "#141018", 0.55], rim: ["#a8c0ff", 1.8], stars: 0.8, sunAmt: 0, moon: 1, sea: ["#0e1f3e", "#5a7ab0"], grade: "golden", sunDir: [-0.35, 0.45, 0.8] },
  under: { top: "#2a9ab0", hor: "#14566e", fog: ["#1a6a80", 2, 38], sun: ["#d8fff8", 1.6], hemi: ["#a8f0ff", "#0e3040", 0.9], rim: ["#a8f0ff", 1.0], stars: 0, sunAmt: 0, moon: 0, sea: ["#1a6a80", "#8ee0f0"], grade: "day", sunDir: [0.2, 1, 0.2] },
  underNight: { top: "#0e2a48", hor: "#06142a", fog: ["#081a34", 2, 30], sun: ["#b8d0ff", 1.3], hemi: ["#6a8ac8", "#050a14", 0.6], rim: ["#a8c0ff", 1.0], stars: 0, sunAmt: 0, moon: 0, sea: ["#081a34", "#3a5a8a"], grade: "golden", sunDir: [-0.2, 1, 0.3] },
  deep: { top: "#03070f", hor: "#02040a", fog: ["#041020", 4, 40], sun: ["#6a8ab8", 0.6], hemi: ["#4a6a9a", "#0a0e18", 0.9], rim: ["#4a6aa0", 0.6], stars: 0, sunAmt: 0, moon: 0, sea: ["#02060e", "#02060e"], grade: "day", sunDir: [0, 1, 0.2] },
  ice: { top: "#7aa8d8", hor: "#e8f2fa", fog: ["#dce8f4", 60, 700], sun: ["#fff6ea", 2.6], hemi: ["#e0ecff", "#8a96a8", 0.9], rim: ["#cfe0ff", 1.2], stars: 0, sunAmt: 0.8, moon: 0, sea: ["#2a4a6a", "#cfe6f4"], grade: "day", sunDir: [0.6, 0.35, 0.5] },
  polar: { top: "#2a3e68", hor: "#c8d0e0", fog: ["#b0bad0", 40, 500], sun: ["#ffeede", 1.8], hemi: ["#c0d0f0", "#5a6070", 0.9], rim: ["#ffc8a0", 1.6], stars: 0.2, sunAmt: 1.2, moon: 0, sea: ["#1a2a3e", "#8aa0b8"], grade: "golden", sunDir: [-0.5, 0.12, 0.8] },
  cabin: { top: "#24180f", hor: "#24180f", fog: ["#1e140c", 8, 40], sun: ["#ffd8a0", 0.9], hemi: ["#ffd8b0", "#2a1a10", 0.45], rim: ["#ffb070", 0.8], stars: 0, sunAmt: 0, moon: 0, sea: ["#1f6fa8", "#7fc6e6"], grade: "golden", sunDir: [0.5, 0.6, 0.6] },
  boiler: { top: "#120a08", hor: "#120a08", fog: ["#1a0e08", 6, 30], sun: ["#ff9a4a", 0.6], hemi: ["#ffb080", "#100804", 0.35], rim: ["#ff7a3a", 1.0], stars: 0, sunAmt: 0, moon: 0, sea: ["#000000", "#000000"], grade: "golden", sunDir: [0.3, 0.5, 0.8] },
  home: { top: "#141826", hor: "#141826", fog: ["#121522", 8, 40], sun: ["#d8e4ff", 0.6], hemi: ["#c8d4ff", "#1a1820", 0.45], rim: ["#8fb0ff", 0.9], stars: 0, sunAmt: 0, moon: 0, sea: ["#000000", "#000000"], grade: "day", sunDir: [0.5, 0.6, 0.6] },
  gray: { top: "#6a7a8a", hor: "#c8d0d8", fog: ["#b8c2cc", 80, 900], sun: ["#f4f0ea", 2.2], hemi: ["#d8e0ea", "#5a5a5a", 0.85], rim: ["#e0e8f4", 1.0], stars: 0, sunAmt: 0.4, moon: 0, sea: ["#2a4a62", "#9ab4c8"], grade: "day", sunDir: [0.4, 0.7, 0.5] },
  bright: { top: "#3a86d6", hor: "#d8ecf6", fog: ["#d0e6f2", 120, 1400], sun: ["#fff6e6", 3.1], hemi: ["#dcecff", "#7a6a58", 0.9], rim: ["#ffe8c8", 1.0], stars: 0, sunAmt: 1, moon: 0, sea: ["#1f78b0", "#8fd0ea"], grade: "day", sunDir: [0.55, 0.8, 0.3] },
};

export const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, sunCol: { value: new THREE.Color() }, sunAmt: { value: 0 }, stars: { value: 0 }, moonDir: { value: new THREE.Vector3(0, 1, 0) }, moon: { value: 0 } },
  vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ",
  fragmentShader: `uniform vec3 top; uniform vec3 hor; uniform vec3 sunDir; uniform vec3 sunCol; uniform float sunAmt; uniform float stars; uniform vec3 moonDir; uniform float moon; varying vec3 vP;
    float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
    void main(){ vec3 n = normalize(vP); float u = clamp(n.y*1.6,0.0,1.0); vec3 c = mix(hor, top, pow(u,0.55));
      if (n.y < 0.0) c = hor;
      float d = max(dot(n, normalize(sunDir)), 0.0);
      c += sunCol * (pow(d, 14.0)*0.45 + pow(d, 700.0)*2.2) * sunAmt;
      vec3 q = floor(n*520.0); float s = step(0.9972, h(q)) * smoothstep(0.0, 0.15, n.y); c += vec3(s) * stars * (0.5 + 0.5*h(q+1.0));
      float m = max(dot(n, normalize(moonDir)), 0.0);
      c += vec3(0.85,0.9,1.0) * (smoothstep(0.99955, 0.99965, m) * 1.6 + pow(m, 60.0) * 0.25) * moon;
      gl_FragColor = vec4(c,1.0);} `,
});

/** ondas: soma de senoides direcionais (amp ~0.2 calmo, ~1.6 tempestade); flow empurra o mar pra trás (navegando) */
export const waveH = (x: number, z: number, t: number, amp: number) =>
  amp * (0.45 * Math.sin(x * 0.21 + z * 0.13 + t * 1.3) + 0.35 * Math.sin(-x * 0.12 + z * 0.33 + t * 1.7 + 1.3) + 0.25 * Math.sin(x * 0.55 - z * 0.41 + t * 2.4) + 0.15 * Math.sin(x * 0.93 + z * 0.77 + t * 3.1 + 2.0) + 0.08 * Math.sin(-x * 1.4 + z * 1.7 + t * 3.9));

export class Ocean {
  mesh: THREE.Mesh; far: THREE.Mesh; geo: THREE.PlaneGeometry; base: Float32Array; mat: THREE.MeshToonMaterial; farMat: THREE.MeshBasicMaterial;
  amp = 0.2; flow = 0; t = 0; deep = new THREE.Color(); crest = new THREE.Color();
  constructor(parent: THREE.Object3D) {
    const S = 420, N = 168;
    this.geo = new THREE.PlaneGeometry(S, S, N, N).rotateX(-Math.PI / 2);
    this.base = Float32Array.from(this.geo.attributes.position.array as Float32Array);
    this.geo.setAttribute("color", new THREE.BufferAttribute(new Float32Array(this.geo.attributes.position.count * 3), 3));
    this.mat = new THREE.MeshPhongMaterial({ vertexColors: true, side: THREE.DoubleSide, shininess: 70, specular: new THREE.Color("#4a4a4a") }) as unknown as THREE.MeshToonMaterial;
    this.mesh = new THREE.Mesh(this.geo, this.mat); this.mesh.receiveShadow = true; this.mesh.layers.set(NOINK); this.mesh.frustumCulled = false;
    this.farMat = new THREE.MeshBasicMaterial({ color: "#2a6aa0" });
    this.far = new THREE.Mesh(new THREE.RingGeometry(200, 6000, 64, 1).rotateX(-Math.PI / 2), this.farMat); this.far.layers.set(NOINK); this.far.position.y = -0.35;
    parent.add(this.mesh, this.far);
  }
  h(x: number, z: number) { return waveH(x, z + this.flow, this.t, this.amp); }
  update(cx: number, cz: number, t: number, amp: number, flow: number, deep: string, crest: string, light: THREE.Color) {
    this.t = t; this.amp = amp; this.flow = flow; this.deep.set(deep); this.crest.set(crest);
    const cell = 420 / 168, ox = Math.round(cx / cell) * cell, oz = Math.round(cz / cell) * cell;
    const p = this.geo.attributes.position as THREE.BufferAttribute, col = this.geo.attributes.color as THREE.BufferAttribute;
    const c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = this.base[i * 3] + ox, z = this.base[i * 3 + 2] + oz;
      const y = this.h(x, z);
      p.setXYZ(i, x, y, z);
      const u = Math.max(0, Math.min(1, (y / Math.max(amp, 0.05)) * 0.6 + 0.2));
      c.copy(this.deep).lerp(this.crest, u * u * u * 0.45); col.setXYZ(i, c.r, c.g, c.b);
    }
    p.needsUpdate = true; col.needsUpdate = true; this.geo.computeVertexNormals();
    this.far.position.set(ox, -0.35, oz);
    this.farMat.color.copy(this.deep).lerp(light, 0.08);
  }
  set visible(v: boolean) { this.mesh.visible = v; this.far.visible = v; }
}

export const mixCfg = (A: LookCfg, B: LookCfg, u: number): LookCfg => {
  const c = (x: string, y: string) => "#" + new THREE.Color(x).lerp(new THREE.Color(y), u).getHexString();
  const n = (x: number, y: number) => _lerp(x, y, u);
  return {
    top: c(A.top, B.top), hor: c(A.hor, B.hor), fog: [c(A.fog[0], B.fog[0]), n(A.fog[1], B.fog[1]), n(A.fog[2], B.fog[2])], sun: [c(A.sun[0], B.sun[0]), n(A.sun[1], B.sun[1])],
    hemi: [c(A.hemi[0], B.hemi[0]), c(A.hemi[1], B.hemi[1]), n(A.hemi[2], B.hemi[2])], rim: [c(A.rim[0], B.rim[0]), n(A.rim[1], B.rim[1])], stars: n(A.stars, B.stars), sunAmt: n(A.sunAmt, B.sunAmt), moon: n(A.moon, B.moon),
    sea: [c(A.sea[0], B.sea[0]), c(A.sea[1], B.sea[1])], grade: u < 0.5 ? A.grade : B.grade, sunDir: [n(A.sunDir[0], B.sunDir[0]), n(A.sunDir[1], B.sunDir[1]), n(A.sunDir[2], B.sunDir[2])],
  };
};
