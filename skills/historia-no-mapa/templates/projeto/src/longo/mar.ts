// Cenas no mar e na praia feitas por código: clima, naus, margens, pessoas, fogo e tempestade. Tudo depende só do tempo.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { Cena, NOISE, clamp, lerp, rnd, ss } from "../motor";
import { navio, placa } from "../pecas";

type V3 = [number, number, number];
export type NauS = { de: V3; ate?: V3; esc?: number; nome?: string; em?: number; marca?: string; vira?: [string, number]; some?: number; tomba?: number; fogo?: number };
export type MarS = {
  clima: string; cam: number[]; ate: number[]; naus?: NauS[]; terra?: string; bote?: { de: V3; ate: V3; g?: number }[];
  gente?: { x: number; z: number; n?: number; larg?: number; fundo?: number; h?: number; cor: string; lanca?: number; anda?: number; ry?: number }[];
  fogos?: V3[]; raios?: number[]; treme?: number; clarao?: number; palmeiras?: number; espada?: number[];
};
const CL: Record<string, { topo: string; hor: string; mar: string; raso: string; sol: V3; cs: string; amp: number; amb: number; dir: number; nev?: number; queda?: string }> = {
  dia: { topo: "#1f6fb8", hor: "#b9dcee", mar: "#06385e", raso: "#1d7fa6", sol: [0.5, 0.45, -0.7], cs: "#fff1d0", amp: 0.32, amb: 1.6, dir: 2.8 },
  calmo: { topo: "#3d7fae", hor: "#ffd08a", mar: "#0d4a68", raso: "#4c9aa8", sol: [0.25, 0.16, -0.95], cs: "#ffc070", amp: 0.06, amb: 1.4, dir: 2.8 },
  tempestade: { topo: "#10161d", hor: "#465561", mar: "#071820", raso: "#2a4a55", sol: [-0.4, 0.6, -0.6], cs: "#8fa6b8", amp: 1.35, amb: 1.0, dir: 1.0, queda: "chuva" },
  noite: { topo: "#02050f", hor: "#1b3d68", mar: "#030d1c", raso: "#123a5c", sol: [-0.35, 0.4, -0.85], cs: "#a9c8f0", amp: 0.2, amb: 0.85, dir: 1.5 },
  gelo: { topo: "#6f8ea3", hor: "#d5e0e6", mar: "#0c3547", raso: "#3b7d90", sol: [0.5, 0.4, -0.5], cs: "#fff4e4", amp: 0.24, amb: 1.6, dir: 1.8, queda: "neve" },
  tropical: { topo: "#0f74c4", hor: "#c2ecf8", mar: "#045f7c", raso: "#2cc4bd", sol: [0.5, 0.6, -0.4], cs: "#fff3d6", amp: 0.16, amb: 1.7, dir: 3.0 },
  tarde: { topo: "#2b2a58", hor: "#ff8540", mar: "#141d3a", raso: "#6a4a62", sol: [-0.2, 0.12, -1], cs: "#ffa050", amp: 0.22, amb: 1.2, dir: 2.6 },
};
const onda = (x: number, z: number, t: number) => Math.sin(x * 0.35 + t * 1.1) * 0.5 + Math.sin(z * 0.28 + x * 0.12 + t * 0.9) * 0.6 + Math.sin((x + z) * 0.7 + t * 1.7) * 0.2;
const n2 = (x: number, z: number) => Math.sin(x * 0.21 + 1.3) * Math.cos(z * 0.17) + 0.55 * Math.sin(x * 0.53 + z * 0.31) + 0.3 * Math.sin(x * 1.1 - z * 0.83) + 0.18 * Math.sin(x * 2.3 + z * 1.9);
// altura do terreno em cada tipo de margem
const ALT: Record<string, (x: number, z: number) => number> = {
  canal: (x, z) => { const m = 5 * Math.sin(z * 0.06), d = Math.abs(x - m); return ss(9, 34, d) * (13 + 6 * n2(x, z)) + ss(8, 12, d) * 1.2 - 1.2; },
  baia: (x, z) => { const d = Math.max(-(z + 26), Math.abs(x) - 34); return ss(0, 30, d) * (9 + 5 * n2(x, z)) + ss(-3, 3, d) * 1.6 - 1.4; },
  praia: (x, z) => { const d = -(z + 4) + 1.6 * Math.sin(x * 0.12); return clamp(d * 0.085, -1.2, 1.5) + ss(26, 60, d) * (6 + 4 * n2(x, z)); },
  rochas: (x, z) => { const d = Math.hypot(x - 9, z + 6); return Math.max(-1.5, 4.5 * Math.exp(-d * d / 40) * (1 + 0.6 * n2(x * 3, z * 3)) - 1) + ss(24, 50, -z) * (12 + 5 * n2(x, z)); },
};

const pessoa = (lanca: boolean) => {
  const p: THREE.BufferGeometry[] = [], add = (g: THREE.BufferGeometry, x: number, y: number, z: number, rz = 0) => { g.rotateZ(rz); g.translate(x, y, z); p.push(g.index ? g.toNonIndexed() : g); };
  add(new THREE.CylinderGeometry(0.14, 0.2, 0.62, 8), 0, 0.98, 0); add(new THREE.SphereGeometry(0.135, 10, 8), 0, 1.47, 0);
  add(new THREE.CylinderGeometry(0.07, 0.06, 0.7, 6), -0.09, 0.35, 0); add(new THREE.CylinderGeometry(0.07, 0.06, 0.7, 6), 0.09, 0.35, 0);
  add(new THREE.CylinderGeometry(0.045, 0.04, 0.6, 6), -0.24, 1.0, 0, -0.25); add(new THREE.CylinderGeometry(0.045, 0.04, 0.6, 6), 0.26, 1.05, 0, lanca ? 0.7 : 0.25);
  if (lanca) { add(new THREE.CylinderGeometry(0.018, 0.018, 2.1, 5), 0.42, 1.3, 0); add(new THREE.ConeGeometry(0.05, 0.22, 5), 0.42, 2.45, 0); }
  return mergeGeometries(p)!;
};
const chama = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { t: { value: 0 }, k: { value: 1 } },
  vertexShader: `varying vec2 u; void main(){ u=uv; vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.); vec3 e=vec3(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz),1.); c.xy+=position.xy*e.xy; gl_Position=projectionMatrix*c; }`,
  fragmentShader: `varying vec2 u; uniform float t,k; ${NOISE} void main(){ vec2 p=u; float n=fbm(vec2(p.x*4.,p.y*3.-t*2.6)); float w=(1.-p.y)*.42; float f=smoothstep(w,0.,abs(p.x-.5+(n-.5)*.35*p.y))*smoothstep(1.,.15,p.y+n*.5)*smoothstep(0.,.06,p.y); gl_FragColor=vec4(mix(vec3(1.6,.28,.03),vec3(2.4,1.5,.5),f)*f*k,1.); }`,
});

export const mar = (s: MarS, t0: number) => (): Cena => {
  const c = CL[s.clima], scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 1920 / 1080, 0.3, 700), sd = new THREE.Vector3(...c.sol).normalize();
  const hor = new THREE.Color(c.hor), nevoa = s.clima === "tempestade" ? 130 : 330; scene.fog = new THREE.Fog(hor, 25, nevoa);
  const ceu = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: { a: { value: new THREE.Color(c.topo) }, b: { value: hor }, s: { value: sd }, cs: { value: new THREE.Color(c.cs) }, t: { value: 0 }, n: { value: s.clima === "noite" ? 1 : 0 }, nu: { value: s.clima === "tempestade" ? 1 : 0.55 }, fl: { value: 0 } },
    vertexShader: `varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 d; uniform vec3 a,b,s,cs; uniform float t,n,nu,fl; ${NOISE}
      void main(){ vec3 D=normalize(d); float y=max(D.y,0.); vec3 c=mix(b,a,pow(clamp(y*1.9,0.,1.),.62)); float q=max(dot(D,s),0.);
        c+=cs*(pow(q,9.)*.28+pow(q,900.)*(n>.5?3.:9.));
        vec2 p=D.xz/(y+.13); float f=smoothstep(.48,.82,fbm(p*.9+vec2(t*.012,0.)))*smoothstep(.02,.2,y)*nu; c=mix(c,mix(b,cs,.35)*(nu>.9?.45:1.05)*(n>.5?.5:1.),f*.7);
        if(n>.5){ vec2 g=floor(D.xy*230./(abs(D.z)+.3)); c+=step(.9965,h21(g))*smoothstep(.05,.35,y)*.8; }
        gl_FragColor=vec4(c+fl*vec3(.5,.6,.8),1.); }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(600, 48, 32), ceu); dome.frustumCulled = false; scene.add(dome);
  scene.add(new THREE.HemisphereLight(c.hor, "#3a3026", c.amb)); const sol = new THREE.DirectionalLight(c.cs, c.dir); sol.position.copy(sd).multiplyScalar(60); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 140 }); sol.shadow.bias = -0.0008; sol.shadow.normalBias = 0.05; scene.add(sol);
  const frente = new THREE.DirectionalLight("#cfe0f0", c.dir * 0.32); frente.position.set(4, 8, 30); scene.add(frente);

  const U = { t: { value: 0 }, amp: { value: c.amp }, fundo: { value: new THREE.Color(c.mar) }, raso: { value: new THREE.Color(c.raso) }, ce: { value: new THREE.Color(c.topo) }, hor: { value: hor }, s: { value: sd }, cs: { value: new THREE.Color(c.cs) }, nv: { value: nevoa }, pr: { value: s.terra === "praia" ? 1 : 0 }, fl: { value: 0 } };
  const og = new THREE.PlaneGeometry(500, 500, 420, 420); og.rotateX(-Math.PI / 2); { const p = og.attributes.position; for (let i = 0; i < p.count; i++) for (const e of [0, 2]) { const v = p.getComponent(i, e) / 250; p.setComponent(i, e, Math.sign(v) * (Math.abs(v) * 0.24 + Math.pow(Math.abs(v), 3) * 0.76) * 420); } }
  const agua = new THREE.Mesh(og, new THREE.ShaderMaterial({
    transparent: s.terra === "praia", uniforms: U,
    vertexShader: `varying vec3 w; varying float h; uniform float t,amp; void main(){ vec3 p=position; h=sin(p.x*.35+t*1.1)*.5+sin(p.z*.28+p.x*.12+t*.9)*.6+sin((p.x+p.z)*.7+t*1.7)*.2; p.y+=h*amp; w=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec3 w; varying float h; uniform float t,amp,nv,pr,fl; uniform vec3 fundo,raso,ce,hor,s,cs; ${NOISE}
      float r(vec2 p){ return fbm(p*.55+vec2(t*.22,t*.13))+.5*fbm(p*1.7-vec2(t*.3,-t*.2)); }
      void main(){ float D=length(w-cameraPosition), k=.9*exp(-D*.012)+.05; vec2 p=w.xz; float a=r(p); vec2 g=vec2(r(p+vec2(.12,0.))-a,r(p+vec2(0.,.12))-a)/.12;
        vec2 o=amp*vec2(.175*cos(p.x*.35+t*1.1)+.072*cos(p.y*.28+p.x*.12+t*.9), .168*cos(p.y*.28+p.x*.12+t*.9)+.14*cos((p.x+p.y)*.7+t*1.7));
        vec3 N=normalize(vec3(-o.x-g.x*k*.45,1.,-o.y-g.y*k*.45)), V=normalize(cameraPosition-w); float F=.03+.97*pow(1.-max(dot(N,V),0.),5.);
        vec3 R=reflect(-V,N); vec3 sk=mix(hor,ce,pow(clamp(R.y*1.7,0.,1.),.6)); float lz=smoothstep(-18.,16.,-p.y+1.6*sin(p.x*.12)-4.)*pr;
        vec3 c=mix(fundo,raso,clamp(.22+h*.25*min(1.,amp*2.)+(a-.7)*.5+lz*.9,0.,1.)); c=mix(c,sk,F*.85);
        c+=cs*pow(max(dot(R,s),0.),180.)*2.2; c+=cs*pow(max(dot(R,s),0.),14.)*.12;
        float e=smoothstep(.75,1.15,h*min(1.,amp)+a*.55)*smoothstep(.5,1.2,amp);
        float bd=-(p.y+4.)+1.6*sin(p.x*.12), be=pr*smoothstep(1.6,.0,abs(bd-1.2-.9*sin(t*.8+p.x*.1)))*smoothstep(.55,.85,a); c=mix(c,vec3(.85,.93,.96),clamp(e+be,0.,1.)*.85);
        c+=fl*vec3(.12,.16,.22); c=mix(c,hor,smoothstep(25.,nv,D)); gl_FragColor=vec4(c,mix(1.,.72,lz)); }`,
  })); agua.frustumCulled = false; scene.add(agua);

  const alt = s.terra ? ALT[s.terra] : null;
  if (alt) {
    const g0 = new THREE.PlaneGeometry(190, 190, 210, 210); g0.rotateX(-Math.PI / 2); if (s.terra !== "canal") g0.translate(0, 0, -50); else g0.translate(0, 0, -30);
    const g = g0.toNonIndexed(), p = g.attributes.position, co: number[] = [], frio = s.clima === "gelo" || s.terra === "canal" || s.terra === "baia" || s.clima === "tempestade", pr = s.terra === "praia";
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, alt(x, z) + (pr && z > -34 ? 0 : (rnd(Math.round(x * 7) + Math.round(z * 13) * 3.1) - 0.5) * 0.9 * clamp(alt(x, z) / 3))); }
    for (let i = 0; i < p.count; i += 3) { const y = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3, q = new THREE.Color(pr ? (s.clima === "gelo" ? (y < 1.62 && p.getZ(i) > -36 ? "#a39a8a" : y > 5.5 ? "#edf3f7" : "#6d6a60") : y < 1.62 && p.getZ(i) > -36 ? "#dcbf86" : "#3f7a35") : frio ? (y > 6.2 ? "#edf3f7" : y > 2 ? "#6f6a64" : "#5a5a4c") : "#5f7a45").multiplyScalar(0.86 + rnd(i) * 0.24); for (let k = 0; k < 3; k++) co.push(q.r, q.g, q.b); }
    g.setAttribute("color", new THREE.Float32BufferAttribute(co, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 })); m.receiveShadow = true; m.castShadow = !pr; scene.add(m);
  }
  for (let i = 0; i < (s.palmeiras ?? 0); i++) { // coqueiros
    const x = (rnd(i * 3 + 1) - 0.5) * 70, z = -17 - rnd(i * 5 + 2) * 16, h = 4.5 + rnd(i) * 2.5, g = new THREE.Group(), tr = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.2, h, 7), new THREE.MeshStandardMaterial({ color: "#8a6a45", roughness: 1 })); tr.position.y = h / 2; g.add(tr);
    for (let k = 0; k < 9; k++) { const f = new THREE.PlaneGeometry(2.7, 1.15, 8, 1), p = f.attributes.position; f.translate(1.35, 0, 0); for (let j = 0; j < p.count; j++) { const u = p.getX(j) / 2.7; p.setZ(j, 0); p.setY(j, p.getY(j) * (1 - u * 0.8)); } f.rotateX(-Math.PI / 2); for (let j = 0; j < p.count; j++) { const u = p.getX(j) / 2.7; p.setY(j, 0.35 * Math.sin(u * 2.2) - u * u * 1.5); } f.computeVertexNormals(); const m = new THREE.Mesh(f, new THREE.MeshStandardMaterial({ color: k % 2 ? "#2f7d36" : "#3f9440", side: THREE.DoubleSide, roughness: 0.9 })); m.position.y = h; m.rotation.y = (k / 9) * Math.PI * 2 + i; m.castShadow = true; g.add(m); }
    g.position.set(x, alt ? alt(x, z) - 0.1 : 0, z); g.rotation.z = (rnd(i + 7) - 0.5) * 0.25; g.traverse((o) => { o.castShadow = true; }); scene.add(g);
  }

  const chamas: { m: THREE.Mesh; mt: THREE.ShaderMaterial; i: number; ini: number }[] = [], luzes: { l: THREE.PointLight; ini: number }[] = [];
  const fogo = (pai: THREE.Object3D, x: number, y: number, z: number, e: number, ini = -9) => { const mt = chama(), m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1.5), mt); m.position.set(x, y, z); m.scale.setScalar(e); m.frustumCulled = false; m.renderOrder = 4; pai.add(m); chamas.push({ m, mt, i: chamas.length, ini }); };
  (s.fogos ?? []).forEach((f, i) => { const y = (alt ? Math.max(0, alt(f[0], f[2])) : 0) + f[1]; fogo(scene, f[0], y + 1.1, f[2], 2.2); if (i < 4) { const l = new THREE.PointLight("#ff8a30", 60, 26, 1.6); l.position.set(f[0], y + 1.6, f[2]); scene.add(l); luzes.push({ l, ini: -9 }); } });

  const naus = (s.naus ?? []).map((n, i) => {
    const g = new THREE.Group(), nv = navio(), e = n.esc ?? 7; nv.scale.setScalar(e); g.add(nv); scene.add(g); let mk: THREE.Mesh | null = null, pl: THREE.Sprite | null = null;
    if (n.marca) { mk = new THREE.Mesh(new THREE.ConeGeometry(0.62, 1.25, 4), new THREE.MeshBasicMaterial({ color: n.marca, fog: false })); mk.rotation.x = Math.PI; mk.position.y = e * 1.02 + 1.2; g.add(mk); }
    if (n.nome) { pl = placa(n.nome, "#ffffff"); const k = 1.5; pl.scale.set(k * pl.userData.r, k, 1); pl.position.y = e * 1.02 + (n.marca ? 3 : 1.3); g.add(pl); }
    if (n.fogo !== undefined) { for (const [x, y, k] of [[-0.3, 0.45, 3], [0, 0.55, 4.2], [0.25, 0.42, 3.2], [0.1, 0.8, 2.6], [-0.15, 0.25, 3]]) fogo(g, x * e, y * e, 0.4, k, n.fogo); const l = new THREE.PointLight("#ff7a20", 260, 40, 1.5); l.position.set(0, e * 0.6, 3); g.add(l); luzes.push({ l, ini: n.fogo }); }
    return { n, g, nv, mk, pl, i };
  });
  const botes = (s.bote ?? []).map((b) => {
    const g = new THREE.Group(), f = new THREE.Shape(); f.moveTo(-1.5, 0.35); f.quadraticCurveTo(-1.4, -0.25, 0, -0.28); f.quadraticCurveTo(1.4, -0.25, 1.7, 0.45); f.lineTo(-1.5, 0.35);
    const x = new THREE.ExtrudeGeometry(f, { depth: 1, bevelEnabled: false, steps: 6, curveSegments: 14 }), p = x.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, (p.getZ(i) - 0.5) * (1 - Math.pow(Math.abs(p.getX(i) - 0.1) / 1.75, 2.4) * 0.9)); x.computeVertexNormals(); const casco = new THREE.Mesh(x, new THREE.MeshStandardMaterial({ color: "#7d4e2a", roughness: 0.9, side: THREE.DoubleSide })); casco.castShadow = true; g.add(casco);
    const pg = pessoa(false); for (let i = 0; i < (b.g ?? 4); i++) { const m = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ color: ["#8c3326", "#c9a45a", "#39516b", "#6b5a42"][i % 4], roughness: 0.9 })); m.position.set(-1 + i * (2 / Math.max(1, (b.g ?? 4) - 1)), -0.35, 0); m.scale.setScalar(0.85); m.castShadow = true; g.add(m); }
    scene.add(g); return { b, g };
  });
  const gente = (s.gente ?? []).map((q, gi) => {
    const n = q.n ?? 1, m = new THREE.InstancedMesh(pessoa(!!q.lanca), new THREE.MeshStandardMaterial({ roughness: 0.9 }), n); m.castShadow = true; m.frustumCulled = false; const b = new THREE.Color(q.cor);
    for (let i = 0; i < n; i++) m.setColorAt(i, b.clone().multiplyScalar(0.72 + rnd(i + gi * 50) * 0.56)); scene.add(m); return { q, m, n, gi };
  });
  if (s.espada && alt) { // espada fincada na areia
    const g = new THREE.Group(), pd = (geo: THREE.BufferGeometry, cor: string, y: number, mt = 0.8) => { const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: cor, metalness: mt, roughness: 0.35, emissive: cor, emissiveIntensity: 0.12 })); m.position.y = y; m.castShadow = true; g.add(m); };
    pd(new THREE.BoxGeometry(0.11, 1.5, 0.03), "#dfe6ea", 0.65); pd(new THREE.BoxGeometry(0.62, 0.07, 0.09), "#c79a34", 1.42); pd(new THREE.CylinderGeometry(0.045, 0.045, 0.34, 10), "#3a1f12", 1.62, 0); pd(new THREE.SphereGeometry(0.085, 12, 10), "#c79a34", 1.83);
    g.position.set(s.espada[0], alt(s.espada[0], s.espada[1]), s.espada[1]); g.rotation.set(0.06, 0.4, 0.16); scene.add(g);
  }
  let queda: THREE.Points | null = null; const NQ = 5200;
  if (c.queda) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(NQ * 3), 3)); queda = new THREE.Points(g, new THREE.PointsMaterial({ color: c.queda === "neve" ? "#ffffff" : "#a9c0cc", size: c.queda === "neve" ? 0.13 : 0.075, transparent: true, opacity: c.queda === "neve" ? 0.85 : 0.6, depthWrite: false })); queda.frustumCulled = false; scene.add(queda); }

  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  return {
    scene, camera,
    update: ({ t: tl, dur }) => {
      const t = t0 * 0.6 + tl, k = clamp(tl / dur), v = s.cam.map((a, i) => lerp(a, s.ate[i], k * 0.55 + ss(0, 1, k) * 0.45)), tr = (s.treme ?? (s.clima === "tempestade" ? 0.22 : 0.03));
      camera.position.set(v[0] + Math.sin(t * 2.3) * tr, v[1] + Math.sin(t * 1.9 + 1) * tr, v[2]); camera.lookAt(v[3], v[4], v[5]); camera.rotateZ(Math.sin(t * 1.1) * tr * 0.12);
      dome.position.copy(camera.position); sol.target.position.set(v[3], 0, v[5]); sol.position.copy(sd).multiplyScalar(60).add(sol.target.position); sol.target.updateMatrixWorld();
      const raio = (s.raios ?? []).reduce((a, x) => a + (tl > x ? Math.exp(-(tl - x) * 8) : 0), 0); U.t.value = ceu.uniforms.t.value = t; U.fl.value = ceu.uniforms.fl.value = raio;
      for (const { n, g, nv, mk, pl, i } of naus) {
        const a = n.ate ?? n.de, u = tl / dur, x = lerp(n.de[0], a[0], u), z = lerp(n.de[2], a[2], u), e = n.esc ?? 7, y0 = onda(x, z, t) * c.amp * 0.8, dx = 1.4;
        const s1 = n.some === undefined ? 0 : ss(n.some, n.some + 1.9, tl), tb = n.tomba === undefined ? 0 : ss(n.tomba, n.tomba + 2.6, tl);
        g.position.set(x, y0 + e * 0.02 - s1 * e * 1.15 - tb * e * 0.12, z); g.visible = s1 < 0.995; const inc = (onda(x + dx, z, t) - onda(x - dx, z, t)) * c.amp * 0.3;
        nv.rotation.set(Math.sin(t * 1.2 + i * 2) * (0.03 + c.amp * 0.13) + s1 * 0.8 + tb * 0.42, lerp(n.de[1], a[1], ss(0, 1, u)), inc + Math.sin(t * 0.9 + i) * 0.03 - s1 * 0.5 - tb * 0.1, "YXZ");
        if (mk) { mk.rotation.y = t * 1.6; mk.position.y = e * 1.02 + 1.2 + Math.sin(t * 3 + i) * 0.15; const vr = n.vira && tl > n.vira[1]; (mk.material as THREE.MeshBasicMaterial).color.set(vr ? n.vira![0] : n.marca!).multiplyScalar(1.25); mk.scale.setScalar(vr ? 1 + 1.3 * Math.exp(-(tl - n.vira![1]) * 5) : 1); mk.visible = s1 < 0.05; }
        if (pl) { const q = ss(n.em ?? 0, (n.em ?? 0) + 0.25, tl) * (1 - s1); pl.material.opacity = q; pl.visible = q > 0.01; }
      }
      for (const { b, g } of botes) { const u = tl / dur, x = lerp(b.de[0], b.ate[0], u), z = lerp(b.de[2], b.ate[2], u); g.position.set(x, onda(x, z, t) * c.amp + 0.12, z); g.rotation.set(Math.sin(t * 1.7) * 0.06, lerp(b.de[1], b.ate[1], u), Math.sin(t * 1.3) * 0.05, "YXZ"); }
      for (const { q, m, n, gi } of gente) {
        for (let i = 0; i < n; i++) {
          const x = q.x + (n > 1 ? (rnd(i * 2.3 + gi * 31) - 0.5) * (q.larg ?? 6) : 0), z = q.z + (n > 1 ? (rnd(i * 5.7 + gi * 17) - 0.5) * (q.fundo ?? 4) : 0) + (q.anda ?? 0) * tl, h = (q.h ?? 1) * (n > 1 ? 0.92 + rnd(i + 3) * 0.16 : 1), pulo = Math.abs(Math.sin(t * (q.anda ? 5 : 2.2) + rnd(i) * 6)) * (q.anda ? 0.09 : 0.035);
          Q.setFromEuler(E.set(0, (q.ry ?? 0) + (rnd(i + 11) - 0.5) * 0.6, Math.sin(t * 2.1 + i) * 0.035)); M.compose(new THREE.Vector3(x, (alt ? Math.max(alt(x, z), -0.75) : 0) + pulo * h, z), Q, new THREE.Vector3(h, h, h)); m.setMatrixAt(i, M);
        } m.instanceMatrix.needsUpdate = true;
      }
      for (const f of chamas) { f.mt.uniforms.t.value = t + f.i * 1.7; f.mt.uniforms.k.value = ss(f.ini, f.ini + 0.8, tl); }
      luzes.forEach(({ l, ini }, i) => { l.userData.b ??= l.intensity; l.intensity = l.userData.b * ss(ini, ini + 0.8, tl) * (0.8 + 0.2 * Math.sin(t * 13 + i * 2) + 0.12 * Math.sin(t * 29 + i)); });
      if (queda) { const p = queda.geometry.attributes.position, nv = c.queda === "neve"; for (let i = 0; i < NQ; i++) { const vy = nv ? 2.2 : 26, w = nv ? 1.5 : 9; const m2 = (a: number, b: number) => ((a % b) + b) % b; p.setXYZ(i, camera.position.x + m2(rnd(i) * 44 + t * w, 44) - 22, m2(rnd(i + 0.5) * 20 - t * vy * (0.8 + rnd(i + 0.2) * 0.4), 20) + camera.position.y - 8, camera.position.z - 1.5 - rnd(i + 0.7) * 38); } p.needsUpdate = true; }
      const cl = s.clarao !== undefined && tl > s.clarao ? Math.exp(-(tl - s.clarao) * 6) : 0;
      return { brilho: s.clima === "noite" ? 0.5 : 0.28, luz: 1.02 + raio * 0.35 + cl * 1.2, radial: 0.1 * (1 - ss(0, 0.3, tl)) + cl * 0.12, cromia: 0.5 };
    },
  };
};
