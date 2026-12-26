// Globo 3D com a rota da viagem. Tudo depende só do tempo do vídeo.
import * as THREE from "three";
import { geoEquirectangular, geoPath, geoGraticule10 } from "d3-geo";
import { feature } from "topojson-client";
import L50 from "world-atlas/land-50m.json";
import L10 from "world-atlas/land-10m.json";
import { Cena, NOISE, clamp, fundo, lerp, ss } from "../motor";
import { navio, placa } from "../pecas";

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
  for (const [l, a] of [[2.4, 0.12], [1.4, 0.16], [0.7, 0.25]]) { c.strokeStyle = `rgba(80,190,205,${a})`; c.lineWidth = px * l * Math.min(1, (lo1 - lo0) / 26); c.stroke(); }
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

export type GloboS = { cam: number[]; ate: number[]; av: number[]; n: number; rot: [string, number, number, string, number, number, number?][]; larga?: number; verde?: number; tracejo?: number; foge?: number[]; perto?: number[] };
const guarda = new Map<string, THREE.CanvasTexture>(); // os mapas são pesados: desenha uma vez só
const mapa = (k: string, f: () => THREE.CanvasTexture) => { if (!guarda.has(k)) { if (guarda.size > 4) { const v = [...guarda.keys()][1]; guarda.delete(v); } guarda.set(k, f()); } const t = guarda.get(k)!.clone(); t.needsUpdate = true; return t; };

const mira = (d: number, outra: number) => (d > 2.4 || (d === 2.4 && outra > 2.4) ? 0.35 : 0.98); // de longe olha para o centro do globo; de perto, para a superfície
export const globo = (g: GloboS, t0: number) => (): Cena => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, 1920 / 1080, 0.02, 40), fu = fundo(scene);
  fu.base.value.set("#02060c"); fu.halo.value.set("#1c5a86"); fu.pos.value.set(0.5, 0.55); fu.forca.value = 0.7;
  const est = new THREE.BufferGeometry(), ev: number[] = [];
  for (let i = 0; i < 1400; i++) { const a = Math.sin(i * 12.9898) * 43758.5453, b = Math.sin(i * 78.233) * 24634.6345, u = (a - Math.floor(a)) * 2 - 1, v = (b - Math.floor(b)) * Math.PI * 2, r = Math.sqrt(1 - u * u) * 20; ev.push(r * Math.cos(v), u * 20, r * Math.sin(v)); }
  est.setAttribute("position", new THREE.Float32BufferAttribute(ev, 3));
  scene.add(new THREE.Points(est, new THREE.PointsMaterial({ color: "#9cc4e6", size: 0.035 })));

  const lo180 = (v: number) => ((v + 180) % 360 + 360) % 360 - 180, lonF = lo180(g.ate[0]), latF = g.ate[1], ab = g.ate[2] < 1.5 ? 15 : 26;
  const perto = g.perto ?? [Math.max(-180, Math.round(lonF - ab)), Math.min(180, Math.round(lonF + ab)), Math.max(-88, Math.round(latF - ab * 0.7)), Math.min(88, Math.round(latF + ab * 0.7))];
  const mat = new THREE.ShaderMaterial({
    uniforms: { m: { value: mapa("mundo", () => pedaco(-180, 180, -90, 90, 4096, terra(L50))) }, d: { value: mapa(perto.join(), () => pedaco(perto[0], perto[1], perto[2], perto[3], 3072, terra(L10))) }, r: { value: new THREE.Vector4(...perto) }, sol: { value: new THREE.Vector3(0, 0, 1) }, raio: { value: 0 }, t: { value: 0 } },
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
  const longe = !!g.larga, dMin = Math.min(g.cam[2], g.ate[2]), SEG = 1600, LADO = 8;
  const tubo = new THREE.TubeGeometry(new Linha(1.004), SEG, longe ? 0.0065 : clamp((dMin - 1) * 0.0062, 0.0012, 0.005), LADO, false);
  const cor = g.verde ? "#4fe0a0" : "#ffb52e";
  scene.add(new THREE.Mesh(tubo, new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(1.5) })));

  const qtd = g.n;
  const naus = Array.from({ length: qtd }, () => { const n = navio(); scene.add(n); return n; });
  const rot = g.rot.map(([tx, lo, la, cor2, k, em, some]) => { const s = placa(tx, cor2); scene.add(s); return { s, p: ponto(lo, la, 1.012), a: em, b: some ?? 9999, k }; });

  const por = (o: THREE.Object3D, s: number, lado: number, esc: number, t: number, i: number, re = false) => {
    const p = emArc(s), q = emArc(s + (s > TOT - 0.01 ? -0.004 : 0.004)), f = q.sub(p).multiplyScalar(s > TOT - 0.01 ? -1 : 1);
    if (re) f.negate();
    const up = p.clone(); f.addScaledVector(up, -f.dot(up)).normalize(); const z = new THREE.Vector3().crossVectors(f, up);
    o.position.copy(p).multiplyScalar(1.002).addScaledVector(z, lado); o.scale.setScalar(esc);
    o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, up, z)); o.rotateX(Math.sin(t * 2.2 + i * 1.7) * 0.09); o.rotateZ(Math.sin(t * 1.7 + i) * 0.05);
  };
  return {
    scene, camera,
    update: ({ t: tl, dur }) => {
      const t = t0 + tl, u = clamp(tl / dur), kc = lerp(u, ss(0, 1, u), 0.6), [lo, la, di, inc] = g.cam.map((v, i) => lerp(v, g.ate[i], kc)), alvo = ponto(lo, la);
      camera.position.copy(ponto(lo, la - inc, di)); camera.up.copy(ponto(lo, la + 1)).sub(alvo).normalize(); camera.lookAt(alvo.multiplyScalar(lerp(mira(g.cam[2], g.ate[2]), mira(g.ate[2], g.cam[2]), kc))); // passa de uma mira à outra sem salto
      const dir = ponto(lo - 38, la + 28); mat.uniforms.sol.value.copy(dir); sol.position.copy(dir.multiplyScalar(5)); mat.uniforms.t.value = t;
      const volta = g.av[1] < g.av[0], ka = clamp(u * 1.08), av = lerp(arcDe(g.av[0]), arcDe(g.av[1]), ka), alt = di - 1, esc = alt * (longe ? 0.085 : 0.12), vao = alt * 0.13;
      const ini = volta ? Math.floor((av / TOT) * SEG) : 0, fim = Math.floor(((volta ? arcDe(g.av[0]) : av) / TOT) * SEG);
      tubo.setDrawRange(ini * LADO * 6, (fim - ini) * LADO * 6);
      naus.forEach((n, i) => {
        const lado = qtd === 1 ? 0 : (i % 2 ? 1 : -1) * alt * 0.045 * (i ? 1 : 0); n.visible = true;
        if (g.foge && i === qtd - 1) { const k = ss(g.foge[0], g.foge[1], tl); por(n, lerp(av - vao * 2.4, arcDe(8.6), k), alt * 0.05, esc, t, i, k > 0.02); }
        else por(n, Math.max(0.002, av - i * vao * 0.85), lado, esc, t, i, volta);
      });
      camera.updateMatrixWorld(); const olho = camera.position.clone().normalize(), dirX = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
      for (const r of rot) {
        const k = ss(r.a, r.a + 0.25, tl) * (1 - ss(r.b - 0.2, r.b, tl)), frente = ss(1 / di + 0.02, 1 / di + 0.14, olho.dot(r.p.clone().normalize()));
        const w = r.s.userData as { r: number }, h = alt * 0.075 * r.k * (r.k > 1.35 ? 1 + 0.8 * Math.exp(-Math.max(0, tl - r.a) * 9) : 1);
        // nome perto da borda desliza para dentro da tela; se o lugar saiu da tela, some
        const vv = r.p.clone().applyMatrix4(camera.matrixWorldInverse), meia = -vv.z * Math.tan(camera.fov * Math.PI / 360) * camera.aspect, lim = Math.max(0, meia * 0.96 - h * w.r / 2);
        const op = k * frente * (1 - ss(1, 1.12, Math.abs(vv.x) / meia)) * (1 - ss(0.94, 1, (Math.abs(vv.y) + h * 0.45) * camera.aspect / meia));
        r.s.position.copy(r.p).addScaledVector(dirX, clamp(vv.x, -lim, lim) - vv.x); r.s.scale.set(h * w.r, h, 1); r.s.material.opacity = op; r.s.visible = op > 0.01;
      }
      return { brilho: 0.35, luz: 1.1, radial: 0.12 * (1 - ss(0, 0.35, tl)), cromia: 0.6 };
    },
  };
};
