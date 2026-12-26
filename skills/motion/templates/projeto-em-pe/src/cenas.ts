import * as THREE from "three";
import { geoContains } from "d3-geo";
import { feature } from "topojson-client";
import terra from "world-atlas/land-110m.json";
import { Cena, NOISE, clamp, fundo, lerp, outExpo, rnd, ss } from "./motor";
import T from "./tempo.json";

const cam = (fov: number) => new THREE.PerspectiveCamera(fov, 9 / 16, 0.1, 200);
const cor = (r: number, g: number, b: number) => new THREE.Color(r, g, b);

/* ---------- peças: oficial de casaco e quepe (1,8 de altura, pés no zero) e satélite ---------- */
const homem = (mat: THREE.Material) => {
  const g = new THREE.Group();
  const p = (geo: THREE.BufferGeometry, x: number, y: number, z = 0, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.z = rz; g.add(m); return m; };
  p(new THREE.CylinderGeometry(0.085, 0.07, 0.6, 14), -0.11, 0.3); p(new THREE.CylinderGeometry(0.085, 0.07, 0.6, 14), 0.11, 0.3);
  p(new THREE.BoxGeometry(0.13, 0.07, 0.28), -0.11, 0.035, 0.05); p(new THREE.BoxGeometry(0.13, 0.07, 0.28), 0.11, 0.035, 0.05);
  p(new THREE.CylinderGeometry(0.2, 0.27, 0.62, 20), 0, 0.72).scale.z = 0.72;
  p(new THREE.CylinderGeometry(0.235, 0.2, 0.42, 20), 0, 1.2).scale.z = 0.68;
  const o = p(new THREE.SphereGeometry(0.235, 20, 14), 0, 1.4); o.scale.set(1.08, 0.38, 0.66);
  p(new THREE.CapsuleGeometry(0.065, 0.5, 6, 12), -0.265, 1.08, 0, -0.07); p(new THREE.CapsuleGeometry(0.065, 0.5, 6, 12), 0.265, 1.08, 0, 0.07);
  p(new THREE.CylinderGeometry(0.06, 0.07, 0.12, 12), 0, 1.5);
  p(new THREE.SphereGeometry(0.115, 20, 16), 0, 1.63).scale.y = 1.2;
  const q = p(new THREE.CylinderGeometry(0.158, 0.124, 0.055, 28), 0, 1.755, -0.005); q.rotation.x = -0.1; p(new THREE.CylinderGeometry(0.124, 0.122, 0.055, 28), 0, 1.71); const ab = p(new THREE.CylinderGeometry(0.115, 0.115, 0.014, 28), 0, 1.68, 0.06); ab.rotation.x = 0.25;
  return g;
};

const satelite = () => {
  const g = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: "#c9b48a", roughness: 0.35, metalness: 0.7 });
  const painel = new THREE.MeshStandardMaterial({ color: "#1c4f94", roughness: 0.25, metalness: 0.5 });
  const m = (geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number, z: number) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); g.add(o); return o; };
  m(new THREE.CylinderGeometry(0.26, 0.3, 0.9, 20), metal, 0, 0, 0); m(new THREE.CylinderGeometry(0.17, 0.3, 0.3, 20, 1, true), metal, 0, -0.6, 0);
  for (const s of [-1, 1]) {
    m(new THREE.BoxGeometry(0.4, 0.05, 0.05), metal, s * 0.45, 0, 0);
    for (let k = 0; k < 3; k++) m(new THREE.BoxGeometry(0.42, 0.72, 0.03), painel, s * (0.86 + k * 0.46), 0, 0);
  }
  m(new THREE.CylinderGeometry(0.02, 0.02, 0.7, 8), metal, 0, 0.75, 0);
  return g;
};

/* ---------- 1. Túnel do comando: corredor de luzes que fica vermelho ---------- */
export const tunel = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(52); fundo(scene).forca.value = 0;
  scene.fog = new THREE.FogExp2("#020509", 0.035);
  const LX = 2.3, LY = 3.6, N = 26, PASSO = 2.6, FIM = -52;
  const parede = new THREE.MeshStandardMaterial({ color: "#3b4650", roughness: 0.55, metalness: 0.35, side: THREE.BackSide });
  const caixa = new THREE.Mesh(new THREE.BoxGeometry(LX * 2, LY * 2, 90), parede); caixa.position.z = -35; scene.add(caixa);
  const costela = new THREE.MeshStandardMaterial({ color: "#59656f", roughness: 0.5, metalness: 0.5 });
  const lamp: { m: THREE.MeshBasicMaterial; z: number; i: number }[] = [];
  for (let i = 0; i < N; i++) {
    const z = 2 - i * PASSO;
    for (const s of [-1, 1]) {
      const c = new THREE.Mesh(new THREE.BoxGeometry(0.28, LY * 2, 0.34), costela); c.position.set(s * (LX - 0.1), 0, z); scene.add(c);
      const m = new THREE.MeshBasicMaterial(), l = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 1.7), m); l.position.set(s * (LX - 0.35), LY - 0.35, z - PASSO / 2); scene.add(l);
      // reflexo no chão molhado
      const r = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.9), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.1, blending: THREE.AdditiveBlending, depthWrite: false }));
      r.rotation.x = -Math.PI / 2; r.position.set(s * (LX - 0.7), -LY + 0.02, z - PASSO / 2); scene.add(r);
      lamp.push({ m, z, i }); lamp.push({ m: r.material as THREE.MeshBasicMaterial, z, i });
    }
    const t = new THREE.Mesh(new THREE.BoxGeometry(LX * 2, 0.28, 0.34), costela); t.position.set(0, LY - 0.1, z); scene.add(t);
  }
  const porta = new THREE.MeshBasicMaterial({ fog: false }), pp = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 5.4), porta); pp.position.set(0, -LY + 2.7, FIM); scene.add(pp);
  const of = homem(new THREE.MeshBasicMaterial({ color: "#010203", fog: false })); of.scale.setScalar(1.75); of.position.set(0, -LY, FIM + 7); scene.add(of);
  const pl = [0, 1, 2].map(() => { const l = new THREE.PointLight("#ffffff", 26, 16, 1.5); scene.add(l); return l; });
  const frio = cor(0.75, 1.5, 2.3), quente = cor(2.6, 0.22, 0.16), c = new THREE.Color();
  const tv = T.impactos[0];
  return {
    scene, camera,
    update: ({ t }) => {
      const z = 4 - t * 5.2 - ss(tv - 0.5, tv + 0.6, t) * 6;
      camera.position.set(Math.sin(t * 1.1) * 0.22, -0.7 + Math.sin(t * 2.3) * 0.05, z); camera.lookAt(0, -0.95, z - 14); camera.rotateZ(Math.sin(t * 0.8) * 0.02);
      const v = ss(tv - 0.05, tv + 0.15, t), pisca = t > tv ? 0.65 + 0.35 * Math.sin((t - tv) * 26) : 1;
      lamp.forEach(({ m, z: lz, i }) => {
        const falha = rnd(i * 3 + Math.floor(t * 9)) > 0.93 ? 0.25 : 1, chega = clamp((t - tv) * 60 - Math.abs(lz - z) + 6, 0, 5) / 5;
        m.color.copy(frio).multiplyScalar(falha).lerp(c.copy(quente).multiplyScalar(pisca), chega);
      });
      pl.forEach((l, k) => { l.position.set(0, LY - 0.8, z - 3 - k * 8); l.color.set("#8fc8f2").lerp(new THREE.Color("#ff2a1c"), v); l.intensity = 26 * (v > 0.5 ? pisca * 1.3 : 1); });
      porta.color.setRGB(lerp(0.3, 1.0, v), lerp(0.5, 0.1, v), lerp(0.66, 0.07, v));
      const hit = t >= tv ? Math.exp(-(t - tv) * 6) : 0;
      return { foco: 16, abertura: 0.9, brilho: 0.38 + hit * 0.4, luz: ss(-0.1, 0.25, t) * (1 + hit * 0.5), cromia: 1.2 + hit * 3 };
    },
  };
};

/* ---------- 2. Globo de pontos com cinco mísseis ---------- */
export const globo = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(35), f = fundo(scene);
  f.pos.value.set(0.5, 0.26); f.forca.value = 0.3;
  scene.add(new THREE.HemisphereLight("#dcefff", "#0a1420", 1.1)); const dl = new THREE.DirectionalLight("#fff2d8", 3.2); dl.position.set(-4, 5, 6); scene.add(dl);
  const g = new THREE.Group(), CY = -2.75; g.position.set(0, CY, 0); scene.add(g);
  const R = 2.75, land = feature(terra as any, (terra as any).objects.land) as any, pos: THREE.Vector3[] = [];
  const ponto = (lat: number, lon: number, r = R) => { const a = (lat * Math.PI) / 180, b = (lon * Math.PI) / 180; return new THREE.Vector3(Math.cos(a) * Math.sin(b) * r, Math.sin(a) * r, Math.cos(a) * Math.cos(b) * r); };
  for (let lat = -56; lat <= 82; lat += 1.9) { const n = Math.floor((360 / 1.9) * Math.cos((lat * Math.PI) / 180)); for (let i = 0; i < n; i++) { const lon = (i / n) * 360 - 180; if (geoContains(land, [lon, lat])) pos.push(ponto(lat, lon)); } }
  const im = new THREE.InstancedMesh(new THREE.CircleGeometry(0.029, 8), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), pos.length); im.frustumCulled = false; g.add(im);
  const o = new THREE.Object3D(), c = new THREE.Color(), alvo = ponto(55.7, 37.6);
  pos.forEach((p, i) => { o.position.copy(p); o.lookAt(p.clone().multiplyScalar(2)); o.updateMatrix(); im.setMatrixAt(i, o.matrix); });
  g.add(new THREE.Mesh(new THREE.SphereGeometry(R * 0.985, 64, 48), new THREE.MeshBasicMaterial({ color: "#04101a" })));
  const uc = { value: cor(0.25, 0.75, 1.4) };
  const casca = (r: number, lado: THREE.Side, frag: string) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 64, 48), new THREE.ShaderMaterial({
    side: lado, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uc },
    vertexShader: `varying vec3 n,v; void main(){ n=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); v=normalize(-p.xyz); gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec3 n,v; uniform vec3 uc; void main(){ ${frag} }`,
  })); m.position.y = CY; scene.add(m); };
  casca(R, THREE.FrontSide, `float k=pow(1.-max(dot(n,v),0.),2.6); gl_FragColor=vec4(uc*k*(.7+.5*n.y),1.);`);
  casca(R * 1.16, THREE.BackSide, `float k=pow(max(-dot(n,v),0.),3.5); gl_FragColor=vec4(uc*k*1.7,1.);`);
  const bases = [[47.5, -111.2], [48.4, -101.3], [44.1, -103.1], [41.1, -104.8], [38.7, -93.5]], SEG = 90;
  const mis = bases.map(([la, lo], i) => {
    const A = ponto(la, lo), B = ponto(55.7 + (i - 2) * 2.6, 37.6 + (i % 2 ? 5 : -3)), pts: THREE.Vector3[] = [];
    for (let k = 0; k <= 36; k++) { const u = k / 36; pts.push(A.clone().lerp(B, u).normalize().multiplyScalar(R + Math.sin(u * Math.PI) * (0.75 + i * 0.16) + 0.02)); }
    const curva = new THREE.CatmullRomCurve3(pts);
    const m = new THREE.Mesh(new THREE.TubeGeometry(curva, SEG, 0.02, 6), new THREE.MeshBasicMaterial({ color: cor(2.6, 0.42, 0.25) })); g.add(m);
    const h = new THREE.Mesh(new THREE.SphereGeometry(0.065, 14, 10), new THREE.MeshBasicMaterial({ color: cor(4, 2.6, 1.9) })); g.add(h);
    return { m, h, curva, i };
  });
  const sat = satelite(); scene.add(sat);
  const ti = T.impactos[1] - T.cenas.globo[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const v = ss(ti - 0.05, ti + 0.4, t), hit = t >= ti ? Math.exp(-(t - ti) * 5) : 0;
      g.rotation.set(0.62, 0.62 + (1 - outExpo(t / 1.6)) * -1.8 + t * 0.03, 0);
      pos.forEach((p, i) => { const onda = clamp((t - ti) * 7 - p.distanceTo(alvo) + 1); c.setRGB(0.42, 0.72, 0.95).lerp(cor(1.25, 0.16, 0.13), onda).multiplyScalar(0.75 + rnd(i) * 0.4); im.setColorAt(i, c); });
      im.instanceColor!.needsUpdate = true;
      uc.value.setRGB(lerp(0.25, 1.3, v), lerp(0.75, 0.2, v), lerp(1.4, 0.16, v));
      f.halo.value.set("#1d5278").lerp(new THREE.Color("#8e1a18"), v);
      mis.forEach(({ m, h, curva, i }) => {
        const k = clamp((t - ti - i * 0.11) / 2.6), u = k <= 0 ? 0 : 0.06 + 0.7 * (1 - Math.pow(1 - k, 1.7));
        m.visible = h.visible = u > 0; m.geometry.setDrawRange(0, Math.floor(SEG * u) * 36); h.position.copy(curva.getPointAt(Math.floor(SEG * u) / SEG)); h.scale.setScalar(1 + 0.3 * Math.sin(t * 30 + i));
      });
      const sai = ss(ti - 0.35, ti + 0.1, t);
      sat.position.set(lerp(-1.9, 0.55, outExpo(t / 2.2)) + sai * 4, lerp(0.55, 1.0, ss(0, 2.6, t)) + sai * 1.5, 3.5); sat.rotation.set(0.5 + t * 0.12, -0.55 + t * 0.2, -0.35 + t * 0.05); sat.scale.setScalar(0.72);
      camera.position.set(hit * Math.sin(t * 90) * 0.05, 0, lerp(17.8, 16.6, ss(0, dur, t))); camera.lookAt(0, 0, 0);
      const s2 = clamp((t - (dur - 0.3)) / 0.3);
      return { brilho: 0.42 + hit * 0.35, luz: 1 + hit * 0.35, cromia: 1 + hit * 3, pixel: s2 > 0 ? 12 + Math.floor(s2 * 5) * 24 : 0 };
    },
  };
};

/* ---------- 3. Sala do radar: o oficial de costas para a tela ---------- */
export const radar = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(40), f = fundo(scene); f.pos.value.set(0.5, 0.45); f.forca.value = 0.25;
  const cv = document.createElement("canvas"); cv.width = cv.height = 1400; const q = cv.getContext("2d")!, C = 700, RR = 640;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16;
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 5.6), new THREE.MeshBasicMaterial({ map: tex, transparent: true })); tela.position.set(0, 0.55, 0); scene.add(tela);
  const luz = new THREE.PointLight("#59d8ff", 30, 14, 1.6); luz.position.set(0, 0.6, 1); scene.add(luz);
  // mesa de comando com luzinhas
  const mesa = new THREE.Mesh(new THREE.BoxGeometry(7, 0.9, 1.4), new THREE.MeshStandardMaterial({ color: "#1b242b", roughness: 0.5, metalness: 0.5 })); mesa.position.set(0, -3.3, 1.7); mesa.rotation.x = 0.25; scene.add(mesa);
  const bot = Array.from({ length: 66 }, (_, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.05, 0.11), new THREE.MeshBasicMaterial()); m.position.set(((i % 22) - 10.5) * 0.27, 0.47, (Math.floor(i / 22) - 1) * 0.36); mesa.add(m); return m; });
  const of = homem(new THREE.MeshBasicMaterial({ color: "#010304" })); of.scale.setScalar(2.1); of.rotation.y = Math.PI; of.position.set(0, -4.35, 3.4); scene.add(of);
  const alvos = Array.from({ length: 5 }, (_, i) => ({ a: -2.2 + i * 0.36 + (rnd(i) - 0.5) * 0.15, r: 0.94 - rnd(i + 8) * 0.12 }));
  const ti = T.impactos[2] - T.cenas.radar[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const v = ss(ti - 0.1, ti + 0.15, t), hit = t >= ti ? Math.exp(-(t - ti) * 5) : 0, base = v > 0.5 ? "255,80,64" : "110,222,255";
      q.clearRect(0, 0, 1400, 1400); q.fillStyle = v > 0.5 ? "#5a1410" : "#0c4458"; q.beginPath(); q.arc(C, C, RR + 30, 0, 7); q.fill();
      const ang = t * 2.6;
      for (let k = 0; k < 70; k++) { q.fillStyle = `rgba(${base},${0.34 * Math.pow(1 - k / 70, 2)})`; q.beginPath(); q.moveTo(C, C); q.arc(C, C, RR, ang - (k + 1) * 0.02, ang - k * 0.02 + 0.004); q.fill(); }
      q.strokeStyle = `rgba(${base},.55)`; q.lineWidth = 4; for (let k = 1; k <= 4; k++) { q.beginPath(); q.arc(C, C, (RR * k) / 4, 0, 7); q.stroke(); }
      q.lineWidth = 2; for (let k = 0; k < 6; k++) { const a = (k * Math.PI) / 6; q.beginPath(); q.moveTo(C - Math.cos(a) * RR, C - Math.sin(a) * RR); q.lineTo(C + Math.cos(a) * RR, C + Math.sin(a) * RR); q.stroke(); }
      for (let k = 0; k < 120; k++) { const a = (k / 120) * Math.PI * 2, r1 = RR + 4, r2 = RR + (k % 5 ? 14 : 26); q.lineWidth = 3; q.beginPath(); q.moveTo(C + Math.cos(a) * r1, C + Math.sin(a) * r1); q.lineTo(C + Math.cos(a) * r2, C + Math.sin(a) * r2); q.stroke(); }
      q.strokeStyle = `rgba(${base},1)`; q.lineWidth = 7; q.beginPath(); q.moveTo(C, C); q.lineTo(C + Math.cos(ang) * RR, C + Math.sin(ang) * RR); q.stroke();
      alvos.forEach(({ a, r }, i) => {
        const d = r * RR * lerp(1, 0.42, t / dur), x = C + Math.cos(a) * d, y = C + Math.sin(a) * d, p = 0.6 + 0.4 * Math.sin(t * 9 + i);
        q.strokeStyle = "rgba(255,90,70,.5)"; q.lineWidth = 5; q.beginPath(); q.moveTo(C + Math.cos(a) * r * RR, C + Math.sin(a) * r * RR); q.lineTo(x, y); q.stroke();
        q.fillStyle = `rgba(255,110,84,${p})`; q.beginPath(); q.arc(x, y, 17, 0, 7); q.fill(); q.strokeStyle = `rgba(255,110,84,${1 - ((t * 1.4 + i * 0.2) % 1)})`; q.lineWidth = 4; q.beginPath(); q.arc(x, y, 20 + ((t * 1.4 + i * 0.2) % 1) * 46, 0, 7); q.stroke();
      });
      tex.needsUpdate = true;
      luz.color.set("#59d8ff").lerp(new THREE.Color("#ff3a28"), v); luz.intensity = 30 + hit * 40; f.halo.value.set("#17506a").lerp(new THREE.Color("#7a1512"), v);
      bot.forEach((m, i) => { const a = rnd(i + Math.floor(t * 3 + rnd(i) * 3) * 17) > 0.55; const k = a ? 1.5 : 0.12; if (v > 0.5 || i % 7 === 0) m.material.color.setRGB(k * 1.4, k * 0.25, k * 0.15); else if (i % 3) m.material.color.setRGB(k * 0.3, k * 0.9, k * 1.1); else m.material.color.setRGB(k * 1.2, k * 0.8, k * 0.25); });
      const ap = ss(ti - 0.7, ti + 0.5, t), z = lerp(lerp(13.6, 12.2, ss(0, dur, t)), 10.8, ap);
      camera.position.set(Math.sin(t * 0.7) * 0.5 + hit * Math.sin(t * 80) * 0.05, lerp(-0.2, 0.2, ap), z); camera.lookAt(0, lerp(0.1, 0.25, ap), 0); camera.rotateZ(Math.sin(t * 0.9) * 0.015);
      const e = clamp(1 - t / 0.27), s2 = clamp((t - (dur - 0.22)) / 0.22);
      return { foco: z - 0.6, abertura: 1.0, brilho: 0.34 + hit * 0.35, cromia: 1.3 + hit * 3, pixel: e > 0 ? 12 + Math.floor(e * 5) * 24 : 0, arrasto: s2 * s2 * 0.7 };
    },
  };
};

/* ---------- 4. Parede de alarmes: tudo vermelho, até virar azul em onda ---------- */
export const alerta = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(40); fundo(scene).forca.value = 0;
  scene.add(new THREE.HemisphereLight("#ffffff", "#101820", 0.5)); const dl = new THREE.DirectionalLight("#ffffff", 0.9); dl.position.set(2, 5, 7); scene.add(dl);
  const NX = 15, NY = 25, N = NX * NY, im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.86, 0.5, 0.4), new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 0.2 }), N);
  const lz = new THREE.InstancedMesh(new THREE.BoxGeometry(0.6, 0.1, 0.42), new THREE.MeshBasicMaterial(), N); im.frustumCulled = lz.frustumCulled = false; scene.add(im, lz);
  const o = new THREE.Object3D(), c = new THREE.Color(), d = new THREE.Color(), ti = T.impactos[3] - T.cenas.alerta[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const hit = t >= ti ? Math.exp(-(t - ti) * 4.5) : 0;
      for (let i = 0; i < N; i++) {
        const x = ((i % NX) - (NX - 1) / 2) * 0.96, y = (Math.floor(i / NX) - (NY - 1) / 2) * 0.6, r = Math.hypot(x, y);
        const k = clamp((t - ti) * 13 - r + 0.6, 0, 3) / 3, g = k * k * (3 - 2 * k), pisca = 0.45 + 0.55 * Math.pow(Math.max(0, Math.sin(t * 9 + rnd(i) * 6.3)), 2);
        o.position.set(x, y, Math.sin(g * Math.PI) * 1.1 + Math.sin(r * 0.9 - t * 2.4) * 0.12); o.rotation.set(g * Math.PI, 0, 0); o.updateMatrix(); im.setMatrixAt(i, o.matrix); lz.setMatrixAt(i, o.matrix);
        c.setRGB(0.42 * pisca + 0.05, 0.025, 0.02).lerp(d.setRGB(0.035, 0.12, 0.2), g); im.setColorAt(i, c);
        c.setRGB(2.1 * pisca, 0.2 * pisca, 0.13 * pisca).lerp(d.setRGB(0.12, 0.42, 0.7).multiplyScalar(0.55 + rnd(i + 5) * 0.5), g); lz.setColorAt(i, c);
      }
      for (const m of [im, lz]) { m.instanceMatrix.needsUpdate = true; m.instanceColor!.needsUpdate = true; }
      const z = lerp(15.5, 13.2, ss(0, ti, t)) + ss(ti, ti + 1.4, t) * 2.2;
      camera.position.set(lerp(-2.4, 1.6, ss(0, dur, t)), lerp(-1.6, 0.6, ss(0, dur, t)), z); camera.lookAt(0, 0, 0); camera.rotateZ(lerp(-0.08, 0.03, ss(0, dur, t)));
      const e = clamp(1 - t / 0.25), s2 = clamp((t - (dur - 0.22)) / 0.22);
      return { foco: z, abertura: 1.2, brilho: 0.3 + hit * 0.4, luz: 0.85 + hit * 0.7 + s2 * 0.6, cromia: 1 + hit * 3, arrasto: Math.max(e * e, s2 * s2) * 0.7 };
    },
  };
};

/* ---------- 5. Sol refletido nas nuvens, com o satélite passando ---------- */
export const sol = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(40);
  const m = new THREE.ShaderMaterial({
    depthWrite: false, depthTest: false, uniforms: { t: { value: 0 }, k: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,1.,1.); }`,
    fragmentShader: `varying vec2 vUv; uniform float t,k; ${NOISE}
    void main(){ vec2 p=vec2(vUv.x-.5,(vUv.y-.5)*1.778); vec2 s=vec2(0.,-.03+.05*k); float d=length(p-s);
      vec3 c=mix(vec3(.16,.055,.035),vec3(.008,.02,.055),smoothstep(-.1,.75,p.y));
      c+=vec3(1.,.42,.12)*exp(-d*3.4)*(.35+.5*k); c+=vec3(1.,.8,.5)*smoothstep(.135,.12,d)*(.8+1.5*k); c+=vec3(1.,.7,.35)*exp(-d*11.)*(.4+.9*k);
      float an=atan(p.y-s.y,p.x-s.x); c+=vec3(1.,.55,.22)*pow(vn(vec2(an*7.,t*.5)),3.)*exp(-d*2.6)*.75*k;
      for(int i=0;i<4;i++){ float f=float(i), h=-.10-f*.15; vec2 q=vec2(p.x*(2.6-f*.42)+t*(.05+f*.045)+f*7.3,p.y*(4.4-f*.6)+f*3.1);
        float n=fbm(q+fbm(q*1.7+t*.05)*.7), topo=h+(n-.5)*.34; float a=smoothstep(topo+.02,topo-.05,p.y);
        float borda=smoothstep(topo-.11,topo,p.y)*a, perto=exp(-abs(p.x)*2.3-f*.42);
        vec3 nu=mix(vec3(.05,.026,.034),vec3(.16,.07,.06),n)*(1.-f*.16)+vec3(1.,.5,.2)*borda*perto*(.45+1.35*k);
        nu+=vec3(1.,.6,.28)*perto*pow(n,3.)*.7*k; c=mix(c,nu,a); }
      gl_FragColor=vec4(c,1.); }`,
  });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; q.renderOrder = -10; scene.add(q);
  scene.add(new THREE.HemisphereLight("#6f86b8", "#ff9a4a", 1.2)); const l = new THREE.DirectionalLight("#ffb066", 4); l.position.set(0, -3, -2); scene.add(l);
  const sat = satelite(); scene.add(sat);
  const ti = T.impactos[4] - T.cenas.sol[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const k = ss(ti - 0.3, ti + 0.35, t), hit = t >= ti ? Math.exp(-(t - ti) * 4) : 0;
      m.uniforms.t.value = t + 3; m.uniforms.k.value = 0.12 + 0.7 * k + hit * 0.35;
      sat.position.set(lerp(-1.3, 1.1, t / dur) + k * 2.6, lerp(0.55, 1.2, t / dur), 0); sat.rotation.set(0.35 + t * 0.1, 0.5 - t * 0.22, 0.4 - t * 0.06); sat.scale.setScalar(0.62);
      camera.position.set(0, 0, 9); camera.lookAt(0, 0, 0);
      const e = clamp(1 - t / 0.25);
      return { brilho: 0.28 + hit * 0.25, arrasto: e * e * 0.7, luz: 1 + e * 0.4, cromia: 1 + hit * 2 };
    },
  };
};

/* ---------- 6. Palco: o oficial sozinho debaixo da luz ---------- */
export const palco = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(40);
  const m = new THREE.ShaderMaterial({
    depthWrite: false, depthTest: false, uniforms: { t: { value: 0 }, k: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,1.,1.); }`,
    fragmentShader: `varying vec2 vUv; uniform float t,k; ${NOISE}
    void main(){ vec2 p=vec2(vUv.x-.5,(vUv.y-.97)*1.778); float y=-p.y;
      float larg=.03+y*.27, cone=smoothstep(larg,larg*.3,abs(p.x))*smoothstep(-.01,.05,y)*smoothstep(1.55,1.1,y);
      float f=fbm(vec2(p.x*4.+sin(t*.4+y*3.)*.3,y*2.6-t*.34)+fbm(p*4.+t*.2)*1.3);
      vec3 q=vec3(1.,.9,.76); vec3 c=q*cone*(.05+.62*pow(f,2.))*(1.05-y*.35);
      c+=q*exp(-dot(p,p)*900.)*2.2; c+=q*exp(-length(p)*11.)*.25;
      vec2 e=(vUv-vec2(.5,.165))*vec2(2.1,12.); float chao=exp(-dot(e,e)*1.6);
      c+=q*vec3(1.,.84,.66)*chao*.42*(.75+.25*vn(vec2((vUv.x-.5)*30.,vUv.y*160.)));
      gl_FragColor=vec4(c*k,1.); }`,
  });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; q.renderOrder = -10; scene.add(q);
  const pele = new THREE.MeshStandardMaterial({ color: "#1b1f24", roughness: 0.75 }), of = homem(pele); of.scale.setScalar(1.02); of.position.set(0, -2.2, 0); scene.add(of);
  const topo = new THREE.DirectionalLight("#ffe3b8", 5); topo.position.set(0, 8, -1.2); scene.add(topo); const lado = new THREE.DirectionalLight("#ffd9a8", 0.7); lado.position.set(4, 5, 3); scene.add(lado);
  const ti = T.impactos[5] - T.cenas.palco[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const hit = t >= ti ? Math.exp(-(t - ti) * 3) : 0, some = 1 - ss(dur - 0.8, dur - 0.1, t), k = (0.7 + 0.3 * ss(0, 1, t) + hit * 0.8) * some;
      m.uniforms.t.value = t + 4; m.uniforms.k.value = k; topo.intensity = 5 * k; lado.intensity = 0.7 * k;
      of.rotation.y = lerp(-0.25, 0.2, t / dur);
      camera.position.set(0, 0, 9); camera.lookAt(0, 0, 0);
      return { brilho: 0.3 + hit * 0.3, luz: some };
    },
  };
};
