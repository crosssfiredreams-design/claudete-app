// Globo 3D com a rota da viagem. Tudo depende só do tempo do vídeo.
import * as THREE from "three";
import { geoEquirectangular, geoPath, geoGraticule10 } from "d3-geo";
import { feature } from "topojson-client";
import L50 from "world-atlas/land-50m.json";
import L10 from "world-atlas/land-10m.json";
import { Cena, NOISE, clamp, fundo, lerp, ss } from "./motor";
import { navio, placa } from "./pecas";

const terra = (j: unknown) => { const a = j as any; return feature(a, a.objects.land) as any; };

// desenha um pedaço do mapa-múndi (graus) numa textura
const pedaco = (lo0: number, lo1: number, la0: number, la1: number, w: number, dados: any) => {
  const g = Math.PI / 180, s = w / ((lo1 - lo0) * g), h = Math.round((la1 - la0) * g * s), cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const c = cv.getContext("2d")!, px = w / (lo1 - lo0), pr = geoEquirectangular().scale(s).translate([-lo0 * g * s, la1 * g * s]).precision(0.1);
  const p = geoPath(pr, c);
  c.fillStyle = "#0d3a5c"; c.fillRect(0, 0, w, h);
  c.beginPath(); p(geoGraticule10()); c.strokeStyle = "rgba(150,205,235,.22)"; c.lineWidth = Math.max(1, px * 0.05); c.stroke();
  c.beginPath();
  if (lo1 - lo0 > 359) p(dados);
  else for (const f of dados.features ?? [dados]) for (const pol of f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates) for (const anel of pol) {
    let fora = true; for (const [x, y] of anel) if (x > lo0 - 3 && x < lo1 + 3 && y > la0 - 3 && y < la1 + 3) { fora = false; break; }
    if (fora) continue;
    anel.forEach(([x, y]: number[], i: number) => { const X = (x - lo0) * px, Y = (la1 - y) * px; if (i) c.lineTo(X, Y); else c.moveTo(X, Y); }); c.closePath();
  }
  c.lineJoin = "round";
  for (const [l, a] of [[2.4, 0.12], [1.4, 0.16], [0.7, 0.25]]) { c.strokeStyle = `rgba(80,190,205,${a})`; c.lineWidth = px * l; c.stroke(); }
  c.fillStyle = "#c79a58"; c.fill("evenodd");
  c.strokeStyle = "#ffe9b8"; c.lineWidth = Math.max(1.5, px * 0.05); c.stroke();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
};

export const ponto = (lon: number, lat: number, r = 1) => {
  const a = lon * Math.PI / 180, b = lat * Math.PI / 180;
  return new THREE.Vector3(Math.cos(b) * Math.sin(a) * r, Math.sin(b) * r, Math.cos(b) * Math.cos(a) * r);
};

// pontos da rota: longitude, latitude
const ROTA: [number, number][] = [
  [-6.6, 36.7], [-16.8, 28], [-19.5, 14], [-21, 3], [-33.5, -9], [-42, -24], [-49, -32], [-55.5, -36.8], [-62, -43.5], [-67, -49.4],
  [-67.8, -50.4], [-67.8, -52.4], [-70.8, -53.7], [-75.2, -52.6], [-77, -44], [-82, -34], [-100, -24], [-125, -16], [-150, -6], [-178, 6],
  [163, 13], [144.8, 13.2], [127, 10.6], [124.1, 10.2], [122, 8], [119, 6.5], [123, 4], [127.1, 0.7], [126.5, -6], [123, -10.8],
  [105, -20], [75, -33], [40, -37.5], [18, -36.8], [4, -20], [-14, 0], [-24.5, 15], [-30, 30], [-18, 37.5], [-6.6, 36.7],
];
const N = 4000, C = new THREE.CatmullRomCurve3(ROTA.map(([a, b]) => ponto(a, b)), false, "centripetal");
const PTS = Array.from({ length: N + 1 }, (_, i) => C.getPoint(i / N).normalize());
const ARC = [0]; for (let i = 1; i <= N; i++) ARC.push(ARC[i - 1] + PTS[i].distanceTo(PTS[i - 1]));
const TOT = ARC[N];
const arcDe = (idx: number) => { const f = clamp(idx / (ROTA.length - 1)) * N, i = Math.min(N - 1, Math.floor(f)); return lerp(ARC[i], ARC[i + 1], f - i); };
const emArc = (s: number) => {
  const v = clamp(s, 0, TOT); let a = 0, b = N; while (b - a > 1) { const m = (a + b) >> 1; if (ARC[m] <= v) a = m; else b = m; }
  return PTS[a].clone().lerp(PTS[b], (v - ARC[a]) / Math.max(1e-9, ARC[b] - ARC[a])).normalize();
};
class Linha extends THREE.Curve<THREE.Vector3> {
  constructor(private r: number) { super(); }
  getPoint(u: number, o = new THREE.Vector3()) { return o.copy(emArc(u * TOT)).multiplyScalar(this.r); }
  getPointAt(u: number, o?: THREE.Vector3) { return this.getPoint(u, o); }
  getTangentAt(u: number) { return this.getTangent(u); }
}

type K = number[];
const chave = (ks: K[], t: number) => {
  let i = 0; while (i < ks.length - 2 && t > ks[i + 1][0]) i++;
  const a = ks[i], b = ks[i + 1], k = ss(a[0], b[0], t); return a.slice(1).map((v, j) => lerp(v, b[j + 1], k));
};
const reta = (ks: K[], t: number) => { let i = 0; while (i < ks.length - 2 && t > ks[i + 1][0]) i++; const a = ks[i], b = ks[i + 1]; return lerp(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]))); };

// câmera de cada trecho: tempo, longitude, latitude, distância, inclinação
const CAM: Record<string, K[]> = {
  abre: [[3.2, -45, 0, 3.9, 8], [5.4, -205, 5, 3.4, 8], [7.0, -236, 9, 2.3, 14]],
  saida: [[7.0, -9, 35, 1.62, 26], [10.2, -11, 33, 1.7, 26], [14.6, -21, 14, 2.3, 22]],
  patagonia: [[18.6, -57, -38, 1.75, 16], [21.2, -65, -49.5, 1.4, 11], [25.6, -66.5, -50.8, 1.31, 9]],
  foge: [[27.6, -70, -53.2, 1.28, 8], [31.7, -67.5, -51.8, 1.36, 10]],
  pacifico: [[38.2, -82, -36, 1.9, 16], [42.0, -160, -6, 2.5, 14]],
  filipinas: [[44.3, -222, 12, 1.75, 20], [47.6, -235.4, 10.2, 1.3, 11], [49.5, -235.9, 9.9, 1.24, 10]],
  volta: [[58.2, -238, -8, 2.9, 10], [60.6, -368, 30, 2.8, 10]],
};
// avanço da linha na rota (número do ponto)
const AV: Record<string, K[]> = {
  abre: [[3.3, 0], [5.5, 23]], saida: [[7.0, 0.12], [9.6, 0.4], [14.6, 3.2]], patagonia: [[18.6, 6.4], [21.0, 9], [30, 9]],
  foge: [[27.6, 11.5], [29.6, 12.1], [31.7, 12.6]], pacifico: [[38.2, 13], [42.0, 18.7]], filipinas: [[44.3, 21], [47.4, 23], [60, 23]], volta: [[58.2, 27], [60.4, 39]],
};
type R = [string, number, number, number, number, string, number?];
const ROT: Record<string, R[]> = {
  abre: [["ESPANHA", 2, 45, 3.3, 5.0, "#ffffff"], ["✕", 124.1, 10.2, 5.4, 9, "#ff4530", 2.4]],
  saida: [["ESPANHA", -4, 40.3, 7.2, 13, "#ffffff"], ["ÁFRICA", 4, 20, 10.5, 15, "#ffe2a0"]],
  patagonia: [["PATAGÔNIA", -71.5, -46.5, 19.0, 26, "#ffe2a0"], ["MOTIM", -61.5, -50.8, 20.2, 22.3, "#ff6a4a"], ["✕", -67.8, -50.4, 24.2, 26, "#ff4530", 1.5]],
  foge: [["A PASSAGEM", -72.5, -57.0, 27.6, 32, "#ffe2a0"], ["SAN ANTONIO FOGE", -60.0, -49.0, 29.2, 32, "#ff6a4a"]],
  pacifico: [["OCEANO PACÍFICO", -140, -26, 39.6, 43, "#9fe0ff", 1.3]],
  filipinas: [["GUAM", 145, 16.5, 44.4, 47.2, "#ffffff"], ["FILIPINAS", 121.5, 14.2, 45.0, 50, "#ffe2a0"], ["✕", 124.1, 10.2, 48.0, 50, "#ff4530", 1.6], ["MACTAN", 124.3, 8.4, 47.9, 50, "#ff6a4a"]],
  volta: [["ÁFRICA", 22, -4, 58.4, 61, "#ffe2a0"], ["ESPANHA", 0, 43, 59.6, 61, "#ffffff"]],
};

export const globo = (nome: string, t0: number) => (): Cena => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, 1920 / 1080, 0.02, 40), fu = fundo(scene);
  fu.base.value.set("#02060c"); fu.halo.value.set("#1c5a86"); fu.pos.value.set(0.5, 0.55); fu.forca.value = 0.7;
  const est = new THREE.BufferGeometry(), ev: number[] = [];
  for (let i = 0; i < 1400; i++) { const a = Math.sin(i * 12.9898) * 43758.5453, b = Math.sin(i * 78.233) * 24634.6345, u = (a - Math.floor(a)) * 2 - 1, v = (b - Math.floor(b)) * Math.PI * 2, r = Math.sqrt(1 - u * u) * 20; ev.push(r * Math.cos(v), u * 20, r * Math.sin(v)); }
  est.setAttribute("position", new THREE.Float32BufferAttribute(ev, 3));
  scene.add(new THREE.Points(est, new THREE.PointsMaterial({ color: "#9cc4e6", size: 0.035 })));

  const perto = nome === "patagonia" || nome === "foge" ? [-90, -45, -60, -30] : nome === "filipinas" ? [105, 150, -8, 26] : [-30, 15, 5, 48];
  const mat = new THREE.ShaderMaterial({
    uniforms: { m: { value: pedaco(-180, 180, -90, 90, 4096, terra(L50)) }, d: { value: pedaco(perto[0], perto[1], perto[2], perto[3], 4096, terra(L10)) }, r: { value: new THREE.Vector4(...perto) }, sol: { value: new THREE.Vector3(0, 0, 1) }, raio: { value: 0 }, t: { value: 0 } },
    vertexShader: `varying vec3 n; varying vec3 v; void main(){ n=normalize(position); vec4 p=modelViewMatrix*vec4(position,1.); v=(vec4(cameraPosition,1.)).xyz-position; gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec3 n; varying vec3 v; uniform sampler2D m,d; uniform vec4 r; uniform vec3 sol; uniform float raio,t; ${NOISE}
      void main(){ vec3 N=normalize(n); float lo=degrees(atan(N.x,N.z)), la=degrees(asin(clamp(N.y,-1.,1.)));
        vec3 c=textureLod(m,vec2(lo/360.+.5,la/180.+.5),0.).rgb;
        vec2 q=vec2((lo-r.x)/(r.y-r.x),(la-r.z)/(r.w-r.z)); vec2 b=smoothstep(vec2(0.),vec2(.06),q)*smoothstep(vec2(0.),vec2(.06),1.-q);
        c=mix(c,textureLod(d,clamp(q,0.,1.),0.).rgb,b.x*b.y);
        float land=smoothstep(.0,.12,c.r-c.b); vec2 g=vec2(lo,la);
        float re=fbm(g*.9)-fbm(g*.9+vec2(.12,-.12)); c*=1.+land*(re*5.+(fbm(g*.35)-.5)*.9);
        c+=(1.-land)*vec3(.02,.07,.1)*smoothstep(.55,.8,fbm(g*2.2+vec2(t*.25,t*.1)));
        float l=max(dot(N,normalize(sol)),0.); vec3 V=normalize(v); float f=pow(1.-max(dot(N,V),0.),3.);
        c=c*(.22+1.15*l)+vec3(.1,.42,.75)*f*.9; c+=vec3(.5,.6,.8)*raio*(.3+land);
        gl_FragColor=vec4(c,1.); }`,
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1, 256, 160), mat));
  const ar = new THREE.Mesh(new THREE.SphereGeometry(1.09, 96, 64), new THREE.ShaderMaterial({
    side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 n; varying vec3 v; void main(){ n=normalize(position); v=cameraPosition-position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 n; varying vec3 v; void main(){ float f=max(-dot(normalize(n),normalize(v)),0.); gl_FragColor=vec4(vec3(.16,.5,.9)*pow(f,2.2)*2.2,1.); }`,
  }));
  scene.add(ar);

  scene.add(new THREE.HemisphereLight("#cfe6ff", "#5a4630", 1.5)); const sol = new THREE.DirectionalLight("#fff0d2", 2.6); scene.add(sol);
  const longe = nome === "abre" || nome === "volta" || nome === "pacifico", SEG = 1600, LADO = 8;
  const tubo = new THREE.TubeGeometry(new Linha(1.004), SEG, longe ? 0.0065 : nome === "saida" ? 0.0036 : 0.0019, LADO, false);
  const cor = nome === "volta" ? "#4fe0a0" : "#ffb52e";
  scene.add(new THREE.Mesh(tubo, new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(1.5) })));

  const qtd = nome === "volta" || nome === "abre" ? 1 : nome === "patagonia" || nome === "saida" ? 5 : nome === "foge" ? 4 : 3;
  const naus = Array.from({ length: qtd }, () => { const n = navio(); scene.add(n); return n; });
  const rot = (ROT[nome] ?? []).map(([tx, lo, la, a, b, c, k]) => { const s = placa(tx, c); scene.add(s); return { s, p: ponto(lo, la, 1.012), a, b, k: k ?? 1 }; });

  const por = (o: THREE.Object3D, s: number, lado: number, esc: number, t: number, i: number, re = false) => {
    const p = emArc(s), q = emArc(s + (s > TOT - 0.01 ? -0.004 : 0.004)), f = q.sub(p).multiplyScalar(s > TOT - 0.01 ? -1 : 1);
    if (re) f.negate();
    const up = p.clone(); f.addScaledVector(up, -f.dot(up)).normalize(); const z = new THREE.Vector3().crossVectors(f, up);
    o.position.copy(p).multiplyScalar(1.002).addScaledVector(z, lado); o.scale.setScalar(esc);
    o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, up, z)); o.rotateX(Math.sin(t * 2.2 + i * 1.7) * 0.09); o.rotateZ(Math.sin(t * 1.7 + i) * 0.05);
  };
  return {
    scene, camera,
    update: ({ t: tl }) => {
      const t = t0 + tl, [lo, la, di, inc] = chave(CAM[nome], t), alvo = ponto(lo, la);
      camera.position.copy(ponto(lo, la - inc, di)); camera.up.copy(ponto(lo, la + 1)).sub(alvo).normalize(); camera.lookAt(alvo.multiplyScalar(di > 2.4 ? 0.35 : 0.98));
      const dir = ponto(lo - 38, la + 28); mat.uniforms.sol.value.copy(dir); sol.position.copy(dir.multiplyScalar(5)); mat.uniforms.t.value = t;
      const av = arcDe(reta(AV[nome], t)), alt = di - 1, esc = alt * (longe ? 0.085 : 0.12), vao = alt * 0.13;
      tubo.setDrawRange(0, Math.floor((av / TOT) * SEG) * LADO * 6);
      naus.forEach((n, i) => {
        const lado = qtd === 1 ? 0 : (i % 2 ? 1 : -1) * alt * 0.045 * (i ? 1 : 0); n.visible = true;
        if (nome === "patagonia" && i === 0) { // o Santiago vai na frente e afunda na tempestade
          por(n, t < 21.2 ? av : lerp(arcDe(9), arcDe(10), ss(21.2, 23.2, t)), 0, esc, t, i);
          const k = ss(23.4, 24.7, t); n.rotateZ(-k * 1.1); n.rotateX(k * 0.7); n.position.multiplyScalar(1 - k * alt * 0.16); n.visible = k < 0.99;
        } else if (nome === "foge" && i === 3) { // o San Antonio dá meia-volta
          const k = ss(28.8, 32.4, t); por(n, lerp(av - vao * 2.4, arcDe(8.6), k), alt * 0.05, esc, t, i, k > 0.02);
        } else por(n, Math.max(0.002, av - i * vao * (nome === "saida" ? 0.75 : 0.9)), lado, esc, t, i);
      });
      const temp = nome === "patagonia" ? [22.9, 23.35, 24.0].reduce((s, x) => s + (t > x ? Math.exp(-(t - x) * 9) : 0), 0) : 0;
      mat.uniforms.raio.value = temp;
      const olho = camera.position.clone().normalize();
      for (const r of rot) {
        const k = ss(r.a, r.a + 0.25, t) * (1 - ss(r.b - 0.2, r.b, t)), frente = ss(1 / di + 0.02, 1 / di + 0.14, olho.dot(r.p.clone().normalize()));
        const u = r.s.userData as { r: number }, h = alt * 0.075 * r.k * (r.k > 1.35 ? 1 + 0.8 * Math.exp(-Math.max(0, t - r.a) * 9) : 1);
        r.s.position.copy(r.p); r.s.scale.set(h * u.r, h, 1); r.s.material.opacity = k * frente; r.s.visible = k * frente > 0.01;
      }
      const escuro = nome === "patagonia" ? 1 - 0.45 * ss(22.0, 23.0, t) : 1;
      return { brilho: 0.35, luz: 1.1 * escuro + temp * 0.2, radial: 0.12 * (1 - ss(0, 0.35, tl)), cromia: 0.6 };
    },
  };
};
