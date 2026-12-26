import * as THREE from "three";
import { geoContains } from "d3-geo";
import { feature } from "topojson-client";
import terra from "world-atlas/land-110m.json";
import { Cena, NOISE, clamp, fundo, lerp, outExpo, rnd, ss } from "./motor";
import T from "./tempo.json";

const cam = (fov: number) => new THREE.PerspectiveCamera(fov, 16 / 9, 0.1, 200);

/* ---------- 1. Cidade de servidores: o sinal viaja por cima e se estilhaça ---------- */
const alt = (x: number, z: number) =>
  Math.sin(x * 0.23 + z * 0.35) * 2.0 + Math.sin(x * 0.61 + z * 1.3) * 0.7 + Math.sin(x * 0.09 - z * 0.2) * 1.6;
const rastroY = (x: number) => alt(x, 0) + 1.5;

export const mercado = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(38), f = fundo(scene);
  scene.fog = new THREE.FogExp2("#03070c", 0.022);
  scene.add(new THREE.HemisphereLight("#bfe2ff", "#04080f", 0.45));
  const sol = new THREE.DirectionalLight("#ffffff", 1.25); sol.position.set(-4, 8, 6); scene.add(sol);
  const ponto = new THREE.PointLight("#ffffff", 9, 12, 1.7); scene.add(ponto);
  const NX = 105, NZ = 19, N = NX * NZ;
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.45, metalness: 0.1 });
  // paredes com luzinhas acesas, como janelas ou servidores
  const jc = document.createElement("canvas"); jc.width = 64; jc.height = 512; const jg = jc.getContext("2d")!;
  jg.fillStyle = "#3a3a3a"; jg.fillRect(0, 0, 64, 512);
  for (let a = 0; a < 40; a++) for (let b = 0; b < 4; b++) { const r = rnd(a * 4 + b + 5); jg.fillStyle = r > 0.55 ? "#ffffff" : r > 0.3 ? "#6a6a6a" : "#1c1c1c"; jg.fillRect(6 + b * 14, 5 + a * 12.7, 9, 5); }
  const jt = new THREE.CanvasTexture(jc); jt.colorSpace = THREE.SRGBColorSpace; jt.anisotropy = 8;
  const parede = new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 0.1, map: jt });
  const corpo = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), [parede, parede, mat, mat, parede, parede], N);
  const pavio = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, N);
  corpo.frustumCulled = pavio.frustumCulled = false;
  scene.add(corpo, pavio);
  const o = new THREE.Object3D(), c = new THREE.Color();
  const azul = new THREE.Color("#3f9fd8"), verm = new THREE.Color("#d3202c"), claro = new THREE.Color("#c9efff");
  const luz = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.3, 2.5, 2.8), fog: false });
  const luzV = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 0.5, 0.35), fog: false, transparent: true });
  const rastro = new THREE.Mesh(new THREE.BufferGeometry(), luz); rastro.frustumCulled = false; scene.add(rastro);
  const fios = Array.from({ length: 20 }, () => { const m = new THREE.Mesh(new THREE.BufferGeometry(), luzV); m.frustumCulled = false; scene.add(m); return m; });
  const tubo = (m: THREE.Mesh, pts: THREE.Vector3[], r: number, seg: number) => {
    m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, 7);
  };
  const cabeca = (t: number) => 6 + t * 6.4;
  return {
    scene, camera,
    update: ({ t }) => {
      const hx = cabeca(t), tv = T.impactos[0], ta = T.impactos[1];
      const kv = ss(tv - 0.1, tv + 0.35, t), ka = ss(ta - 0.1, ta + 0.7, t);
      const vermelho = kv * (1 - ka);
      for (let j = 0, i = 0; j < NZ; j++) for (let k = 0; k < NX; k++, i++) {
        const z = (j - 9) * 2.1, x = k * 1.15 - 22 + (j % 2) * 0.4;
        const lg = 0.62 + rnd(i) * 0.3, y = alt(x, z) + (rnd(i + 900) - 0.5) * 0.8 - (j > 9 ? 1.6 + (j - 9) * 0.85 : (9 - j) * 0.1);
        const onda = Math.exp(-Math.pow((x - hx) / 2.2, 2) - (z * z) / 9);
        o.position.set(x, y + onda * 0.35 - 5, z);
        o.scale.set(lg, 10, lg); o.updateMatrix(); corpo.setMatrixAt(i, o.matrix);
        const an = rnd(i + 40) > 0.6 ? 0.5 + rnd(i + 41) * 0.9 : 0.001; o.position.y += 5 + an / 2; o.scale.set(0.05, an, 0.05); o.updateMatrix(); pavio.setMatrixAt(i, o.matrix);
        // a cor se espalha em onda a partir da cabeça do rastro
        const d = Math.hypot(x - hx, z);
        const v = clamp((t - tv) * 34 - d + 3, 0, 4) / 4, a = clamp((t - ta) * 24 - d + 3, 0, 4) / 4;
        c.copy(azul).lerp(verm, v * (1 - a)).multiplyScalar(0.7 + rnd(i + 7) * 0.9).lerp(claro, onda * 0.75);
        corpo.setColorAt(i, c); pavio.setColorAt(i, c);
      }
      corpo.instanceMatrix.needsUpdate = pavio.instanceMatrix.needsUpdate = true;
      corpo.instanceColor!.needsUpdate = pavio.instanceColor!.needsUpdate = true;
      const pts: THREE.Vector3[] = [];
      for (let k = 0; k <= 40; k++) { const x = hx - 26 + (26 * k) / 40; pts.push(new THREE.Vector3(x, rastroY(x), 0.9)); }
      tubo(rastro, pts, 0.075, 130);
      ponto.position.set(hx, rastroY(hx) + 0.4, 1.8); ponto.color.set("#dff3ff").lerp(new THREE.Color("#ff5a48"), vermelho);
      const vida = t - tv + 0.05, some = 1 - ss(1.1, 1.7, vida);
      fios.forEach((m, i) => {
        m.visible = vida > 0 && some > 0; if (!m.visible) return;
        const L = outExpo(vida / 1.1) * (5 + rnd(i) * 6), ang = (rnd(i + 20) - 0.5) * 1.5, p: THREE.Vector3[] = [];
        for (let k = 0; k <= 16; k++) {
          const u = k / 16, x = hx + u * L;
          p.push(new THREE.Vector3(x, rastroY(hx) + Math.sin(ang) * u * L * 0.6 + Math.sin(u * 7 + i * 2 + t * 4) * 0.45 * u, 0.9 + (rnd(i + 60) - 0.5) * 5 * u));
        }
        tubo(m, p, 0.03, 36);
      });
      luzV.opacity = some;
      // câmera: começa colada, abre, e sobe para ver o campo inteiro
      const a1 = ss(0, tv - 0.1, t), a2 = ss(ta - 1.0, ta + 0.6, t);
      camera.position.set(hx + lerp(lerp(-5.5, -1.5, a1), 0.5, a2), rastroY(hx) * 0.55 + lerp(lerp(1.1, 2.6, a1), 8.2, a2), lerp(lerp(5.2, 14, a1), 19, a2));
      camera.lookAt(hx + lerp(lerp(4.5, 2.6, a1), 2.4, a2), rastroY(hx) * 0.45 + lerp(lerp(0.8, 1.6, a1), 2.6, a2), 0);
      camera.rotateZ(lerp(-0.07, 0.015, a1) + Math.sin(t * 1.3) * 0.006);
      f.halo.value.set("#2b6a9a").lerp(new THREE.Color("#a01420"), vermelho); f.forca.value = 0.22 + 0.12 * kv;
      const dist = camera.position.distanceTo(new THREE.Vector3(hx, rastroY(hx), 0.9));
      const hit = Math.exp(-Math.max(0, t - tv) * 6) * (t >= tv ? 1 : 0) + Math.exp(-Math.max(0, t - ta) * 6) * (t >= ta ? 1 : 0);
      return { foco: dist, abertura: 1.7, brilho: 0.4 + hit * 0.45, luz: ss(0, 0.35, t) * (1 + hit * 0.5), cromia: 1 + hit * 2.5 };
    },
  };
};

/* ---------- 2. Jornais voando ---------- */
const jornal = (ano: number, i: number) => {
  const c = document.createElement("canvas"); c.width = 512; c.height = 680; const g = c.getContext("2d")!;
  g.fillStyle = "#d9cdb2"; g.fillRect(0, 0, 512, 680);
  for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(80,60,30,${rnd(k + i * 77) * 0.07})`; g.fillRect(rnd(k + i) * 512, rnd(k * 3 + i) * 680, 3, 3); }
  g.fillStyle = "#1d1a16"; g.textAlign = "center"; g.font = "150px 'Instrument Serif'"; g.fillText(String(ano), 256, 150);
  g.fillRect(36, 176, 440, 3); g.fillRect(36, 184, 440, 1);
  g.font = "italic 40px 'Instrument Serif'"; g.fillText(["A rede nasceu", "Uma só língua", "A web para todos", "O mundo entra", "Todos conectados", "Tudo no bolso", "O mundo em casa", "E agora?"][i % 8], 256, 232);
  const gr = g.createLinearGradient(0, 256, 0, 440); gr.addColorStop(0, "#5a5347"); gr.addColorStop(1, "#15130f");
  g.fillStyle = gr; g.fillRect(36, 256, 270, 190);
  g.strokeStyle = "#e6dcc4"; g.lineWidth = 2; g.fillStyle = "#e6dcc4";
  const nos = Array.from({ length: 4 + i * 3 }, (_, k) => [56 + rnd(k + i * 13) * 230, 274 + rnd(k * 3 + i * 7) * 154]);
  nos.forEach(([x, y], k) => { if (k) { const [a, b] = nos[Math.floor(rnd(k + i) * k)]; g.beginPath(); g.moveTo(x, y); g.lineTo(a, b); g.stroke(); } g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); });
  g.fillStyle = "rgba(30,26,20,.62)";
  for (let y = 262; y < 446; y += 13) g.fillRect(324, y, 120 + rnd(y + i) * 32, 5);
  for (let col = 0; col < 3; col++) for (let y = 470; y < 645; y += 13) g.fillRect(36 + col * 150, y, 108 + rnd(y * col + i) * 28, 5);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};

export const papeis = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(45), f = fundo(scene);
  f.halo.value.set("#17415e"); f.pos.value.set(0.5, 0.5); f.forca.value = 0.75;
  scene.fog = new THREE.FogExp2("#04101a", 0.028);
  scene.add(new THREE.HemisphereLight("#fff3dc", "#0a1a28", 1.6));
  const l = new THREE.DirectionalLight("#ffe9c4", 2); l.position.set(3, 5, 8); scene.add(l);
  const geo = new THREE.PlaneGeometry(1.8, 2.4, 10, 10), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 1.5) * 0.13 + Math.sin(p.getY(i) * 1.7) * 0.1);
  geo.computeVertexNormals();
  const mats = [1969, 1983, 1991, 1998, 2004, 2010, 2020, 2026].map((a, i) => new THREE.MeshStandardMaterial({ map: jornal(a, i), side: THREE.DoubleSide, roughness: 0.9 }));
  const folhas = Array.from({ length: 110 }, (_, i) => { const m = new THREE.Mesh(geo, mats[i % 8]); scene.add(m); return m; });
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const ent = outExpo(t / 1.3);
      folhas.forEach((m, i) => {
        const prof = ((rnd(i) * 44 + t * 5 + ent * 9) % 44) - 36;
        const a = rnd(i + 200) * Math.PI * 2 + t * (0.18 + rnd(i + 5) * 0.12) + ent * 0.8, r = 3.6 + rnd(i + 300) * 6.5;
        m.position.set(Math.cos(a) * r * 1.35, Math.sin(a) * r * 0.85, prof);
        m.rotation.set((rnd(i + 1) - 0.5) * 1.1 + Math.sin(t * 0.9 + i) * 0.25, (rnd(i + 2) - 0.5) * 1.3 + Math.cos(t * 0.7 + i) * 0.3, (rnd(i + 3) - 0.5) * 1.6 + t * (rnd(i + 4) - 0.5) * 0.6);
      });
      camera.position.set(Math.sin(t * 0.6) * 0.5, Math.cos(t * 0.5) * 0.3, 9.5); camera.lookAt(0, 0, -8); camera.rotateZ(Math.sin(t * 0.5) * 0.05);
      const sai = clamp((t - (dur - 0.3)) / 0.3);
      return { foco: 15, abertura: 1.5, brilho: 0.3, pixel: sai > 0 ? 12 + Math.floor(sai * 5) * 28 : 0 };
    },
  };
};

/* ---------- 3. Painel de aeroporto ---------- */
const LINHAS = ["NESTA HISTÓRIA", "01 O PRIMEIRO SINAL", "02 A GRANDE REDE", "03 O QUE VEM AGORA"];
const COL = 25, LIN = 11, CW = 100, CH = 150, TOPO = 3, ESQ = 3;
const ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";

export const painel = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(36); fundo(scene).forca.value = 0;
  const cv = document.createElement("canvas"); cv.width = COL * CW; cv.height = LIN * CH; const g = cv.getContext("2d")!;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16;
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(COL, LIN * 1.5), new THREE.MeshBasicMaterial({ map: tex })); scene.add(placa);
  const cc = document.createElement("canvas"); cc.width = 1000; cc.height = 640; const q = cc.getContext("2d")!;
  const tc = new THREE.CanvasTexture(cc); tc.colorSpace = THREE.SRGBColorSpace; tc.anisotropy = 16;
  const cartao = new THREE.Mesh(new THREE.PlaneGeometry(5, 3.2), new THREE.MeshBasicMaterial({ map: tc, side: THREE.DoubleSide })); scene.add(cartao);
  const abs = (t: number) => t + T.cenas.painel[0];
  const letra = (ch: string, x: number, y: number, cor: string, esc: number) => {
    g.save(); g.translate(x + CW / 2, y + CH / 2); g.scale(0.92, 1.08 * esc); g.fillStyle = cor; g.fillText(ch, 0, 6); g.restore();
  };
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const T0 = abs(t);
      g.fillStyle = "#040608"; g.fillRect(0, 0, cv.width, cv.height);
      g.font = "112px Anton"; g.textAlign = "center"; g.textBaseline = "middle";
      let ativa = 0; T.linhas.forEach((s, i) => { if (T0 >= s) ativa = i; });
      for (let l = 0; l < LIN; l++) for (let k = 0; k < COL; k++) {
        const x = k * CW, y = l * CH, gr = g.createLinearGradient(0, y, 0, y + CH), v = 0.85 + rnd(l * 40 + k) * 0.3;
        gr.addColorStop(0, `rgb(${24 * v},${30 * v},${35 * v})`); gr.addColorStop(0.49, `rgb(${17 * v},${21 * v},${25 * v})`);
        gr.addColorStop(0.51, `rgb(${27 * v},${33 * v},${38 * v})`); gr.addColorStop(1, `rgb(${14 * v},${17 * v},${20 * v})`);
        g.fillStyle = gr; g.beginPath(); g.roundRect(x + 4, y + 4, CW - 8, CH - 8, 9); g.fill();
        const li = l - TOPO, ch = LINHAS[li]?.[k - ESQ] ?? " ";
        if (li >= 0 && li < 4) {
          const d = T0 - T.linhas[li] - (k - ESQ) * 0.018, fim = 0.32 + rnd(k + li * 31) * 0.16;
          if (d > 0 && (ch !== " " || (d < fim * 0.6 && k - ESQ < 19 && k >= ESQ))) {
            const gira = d < fim, passo = Math.floor(d * 24), fase = (d * 24) % 1;
            const cor = gira ? "#7d8b94" : li === ativa ? "#d3dfe6" : "#75858e";
            letra(gira ? ABC[Math.floor(rnd(passo + k * 7 + li * 91) * ABC.length)] : ch, x, y, cor, gira ? 0.35 + 0.65 * Math.abs(Math.cos(fase * Math.PI)) : 1);
          }
        }
        g.fillStyle = "rgba(0,0,0,.8)"; g.fillRect(x + 4, y + CH / 2 - 2, CW - 8, 4);
      }
      tex.needsUpdate = true;
      // cartão com gráfico vivo, entra girando na linha 02
      const e = T0 - (T.linhas[2] + 0.12), sai = ss(T.linhas[3] - 0.12, T.linhas[3] + 0.25, T0);
      cartao.visible = e > 0 && sai < 1;
      if (cartao.visible) {
        q.fillStyle = "#07131c"; q.fillRect(0, 0, 1000, 640); q.strokeStyle = "#3b86ad"; q.lineWidth = 5; q.strokeRect(3, 3, 994, 634);
        q.fillStyle = "#fff"; q.font = "54px Anton"; q.fillText("A REDE CRESCENDO", 40, 82);
        const n = 46, px = (i: number) => 70 + rnd(i + 3) * 860, py = (i: number) => 150 + rnd(i * 5 + 9) * 440;
        for (let i = 0; i < n; i++) {
          const k = i < 2 ? 1 : outExpo((e - 0.12 - i * 0.013) / 0.35); if (k <= 0) continue;
          // cada ponto se liga aos dois vizinhos mais perto que já chegaram
          const viz = Array.from({ length: i }, (_, j) => j).sort((a, b) => Math.hypot(px(a) - px(i), py(a) - py(i)) - Math.hypot(px(b) - px(i), py(b) - py(i))).slice(0, 2);
          q.strokeStyle = "rgba(121,210,255,.6)"; q.lineWidth = 3;
          viz.forEach((j) => { q.beginPath(); q.moveTo(px(j), py(j)); q.lineTo(lerp(px(j), px(i), k), lerp(py(j), py(i), k)); q.stroke(); });
          q.fillStyle = i < 2 ? "#ffb27a" : "#c9efff"; q.beginPath(); q.arc(px(i), py(i), (i < 2 ? 17 : 10) * k, 0, 7); q.fill();
        }
        tc.needsUpdate = true;
        const k = outExpo(e / 0.65);
        cartao.position.set(lerp(12, 3.3, k), lerp(-7, -2.35, k) - sai * 8, lerp(5, 1.6, k)); cartao.rotation.set(lerp(-1.2, 0, k) + sai, lerp(1.6, -0.12, k), lerp(-0.7, 0.03, k) + sai * 0.5);
      }
      const y = lerp(1.9, -0.7, ss(0.3, 2.6, t));
      camera.position.set(lerp(-7.5, 0.7, ss(0, dur, t)), y - 0.6, lerp(12.5, 18.6, outExpo(t / 2.5))); camera.lookAt(lerp(-0.6, 0.5, ss(0.5, 2.5, t)), y, 0); camera.rotateZ(0.03 - t * 0.008);
      const ent = clamp(1 - t / 0.27), s2 = clamp((t - (dur - 0.22)) / 0.22);
      return { foco: camera.position.z, abertura: 1.6, brilho: 0.32, pixel: ent > 0 ? 12 + Math.floor(ent * 5) * 28 : 0, arrasto: s2 * s2 * 0.7, luz: 1.15 + s2 };
    },
  };
};

/* ---------- 4. Globo de pontos ---------- */
export const globo = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(35), f = fundo(scene);
  f.halo.value.set("#1d5278"); f.pos.value.set(0.72, 0.5); f.forca.value = 0.28;
  const g = new THREE.Group(); g.position.set(3.1, 0, 0); scene.add(g);
  const R = 3.3, land = feature(terra as any, (terra as any).objects.land) as any;
  const pos: THREE.Vector3[] = [];
  const ponto = (lat: number, lon: number, r = R) => { const a = (lat * Math.PI) / 180, b = (lon * Math.PI) / 180; return new THREE.Vector3(Math.cos(a) * Math.sin(b) * r, Math.sin(a) * r, Math.cos(a) * Math.cos(b) * r); };
  for (let lat = -56; lat <= 80; lat += 1.9) { const n = Math.floor((360 / 1.9) * Math.cos((lat * Math.PI) / 180)); for (let i = 0; i < n; i++) { const lon = (i / n) * 360 - 180; if (geoContains(land, [lon, lat])) pos.push(ponto(lat, lon)); } }
  const im = new THREE.InstancedMesh(new THREE.CircleGeometry(0.033, 8), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), pos.length); im.frustumCulled = false; g.add(im);
  const o = new THREE.Object3D(), c = new THREE.Color();
  pos.forEach((p, i) => { o.position.copy(p); o.lookAt(p.clone().multiplyScalar(2)); o.updateMatrix(); im.setMatrixAt(i, o.matrix); });
  g.add(new THREE.Mesh(new THREE.SphereGeometry(R * 0.985, 64, 48), new THREE.MeshBasicMaterial({ color: "#04101a" })));
  const casca = (r: number, lado: THREE.Side, frag: string) => scene.add(Object.assign(new THREE.Mesh(new THREE.SphereGeometry(r, 64, 48), new THREE.ShaderMaterial({
    side: lado, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 n,v; void main(){ n=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); v=normalize(-p.xyz); gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec3 n,v; void main(){ ${frag} }`,
  }))).translateX(3.1));
  casca(R * 1.0, THREE.FrontSide, `float k=pow(1.-max(dot(n,v),0.),2.6); gl_FragColor=vec4(vec3(.25,.75,1.4)*k*(.7+.6*n.x),1.);`);
  casca(R * 1.16, THREE.BackSide, `float k=pow(max(-dot(n,v),0.),3.5); gl_FragColor=vec4(vec3(.12,.5,1.)*k*2.2*(.75+.5*n.x*-1.),1.);`);
  const cid = [[-23.5, -46.6], [40.7, -74], [51.5, 0], [35.7, 139.7], [1.3, 103.8], [-33.9, 18.4], [25.2, 55.3], [19.4, -99.1], [6.5, 3.4], [34, -118.2]];
  const pares = [[9, 1], [9, 0], [0, 1], [1, 2], [0, 2], [2, 6], [0, 5], [6, 4], [4, 3], [1, 7], [8, 2], [0, 8]];
  const arcos = pares.map(([a, b], i) => {
    const A = ponto(cid[a][0], cid[a][1]), B = ponto(cid[b][0], cid[b][1]), pts: THREE.Vector3[] = [], d = A.distanceTo(B);
    for (let k = 0; k <= 30; k++) { const u = k / 30, p = A.clone().lerp(B, u).normalize(); pts.push(p.multiplyScalar(R + Math.sin(u * Math.PI) * d * 0.22 + 0.02)); }
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.014, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.0, 0.4) })); g.add(m); return { m, i };
  });
  return {
    scene, camera,
    update: ({ t }) => {
      g.rotation.set(0.22, 0.95 - t * 0.32 - (1 - outExpo(t / 1.1)) * 2.2, 0);
      pos.forEach((_, i) => { const p = Math.pow(Math.max(0, Math.sin(t * 3 + rnd(i) * 40)), 6); if (rnd(i + 11) > 0.93) c.setRGB(0.6 + p * 3, 0.3 + p * 1.1, 0.12 + p * 0.3); else c.setRGB(0.42, 0.72, 0.95); im.setColorAt(i, c); });
      im.instanceColor!.needsUpdate = true;
      arcos.forEach(({ m, i }) => { const n = m.geometry.index!.count, k = outExpo((t - 0.45 - i * 0.13) / 1.1); m.geometry.setDrawRange(0, Math.floor((n * clamp(k)) / 36) * 36); });
      camera.position.set(0, 0, lerp(15, 13.2, ss(0, 3.2, t))); camera.lookAt(0, 0, 0);
      const e = clamp(1 - t / 0.25);
      return { brilho: 0.45, arrasto: e * e * 0.7, luz: 1 + e };
    },
  };
};

/* ---------- 5. Palco com luz e fumaça ---------- */
export const palco = (): Cena => {
  const scene = new THREE.Scene(), camera = cam(40);
  const m = new THREE.ShaderMaterial({
    uniforms: { t: { value: 0 }, k: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,.5,1.); }`,
    fragmentShader: `varying vec2 vUv; uniform float t,k; ${NOISE}
    void main(){ vec2 p=(vUv-vec2(.5,.93))*vec2(1.778,1.); float y=-p.y;
      float larg=.03+y*.42, cone=smoothstep(larg,larg*.25,abs(p.x))*smoothstep(-.01,.03,y)*smoothstep(.86,.5,y);
      float f=fbm(vec2(p.x*3.2+sin(t*.4+y*3.)*.3,y*3.-t*.38)+fbm(p*4.+t*.22)*1.3);
      vec3 q=vec3(1.,.9,.76); vec3 c=q*cone*(.05+1.25*pow(f,2.3))*(1.15-y*.75);
      c+=q*exp(-dot(p*vec2(1.,1.4),p*vec2(1.,1.4))*1500.)*2.6; c+=q*exp(-length(p)*13.)*.3;
      vec2 e=(vUv-vec2(.5,.16))*vec2(1.778,5.2); float chao=exp(-dot(e,e)*3.6);
      float tab=.72+.28*vn(vec2((vUv.x-.5)/(.12+(.3-vUv.y))*9.,3.)); c+=q*vec3(1.,.82,.62)*chao*.2*tab*smoothstep(.30,.17,vUv.y);
      gl_FragColor=vec4(c*k,1.); }`,
  });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; scene.add(q);
  const impacto = T.impactos[4] - T.cenas.palco[0];
  return {
    scene, camera,
    update: ({ t, dur }) => {
      const hit = t >= impacto ? Math.exp(-(t - impacto) * 3) : 0;
      m.uniforms.t.value = t + 4; m.uniforms.k.value = (0.5 + hit * 1.2) * (1 - ss(dur - 0.8, dur - 0.1, t));
      return { brilho: 0.3 + hit * 0.35 };
    },
  };
};
