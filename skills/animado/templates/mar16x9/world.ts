// O mundo do "Imortal no Mar": cenários em regiões (x), elenco, partículas, luzes. Os planos (shots.ts) só
// posicionam e mostram o que precisam a cada quadro.
import * as THREE from "three";
import { Char, Look as CLook } from "./chars";
import { V, mesh, box, cyl, sph, canvasTex, toonMap, basic, rnd, setSeed, wood, textTex, sprite, blobTex, toon, GRADMAP, NOINK, HAND, glowTex } from "./util";
import { Ocean, skyMat } from "./sea";
import * as P from "./props";

export const R = { SEA: 0, UNDER: 3000, BEACH: 6000, SA: 7500, CABIN: 9000, BOILER: 9100, HOME: 9200, NANT: 12000, ICE: 15000, DEEP: 18000 };
export const sandH = (x: number, z: number) => (z < 0 ? z * 0.13 : Math.min(z * 0.07, 1.4) + 0.06 * Math.sin(x * 0.3) * Math.min(1, z / 10));
export const nantH = (x: number, z: number) => (z < 0 ? z * 0.2 : z < 8 ? 0.6 : 0.6 + Math.min((z - 8) * 0.3, 3.0)) + 0 * x;
export const underH = (x: number, z: number) => Math.max(0, (z - 6) * 0.22) + 0.25 * Math.sin(x * 0.4) * Math.cos(z * 0.3);

const Y_SKIN = "#b97a52", Y_HAIR = "#1f1410";
const bare = (cloth: string, skin = Y_SKIN): CLook => ({ shirt: skin, skin, armCol: skin, thighCol: skin, shinCol: skin, feet: skin, hands: skin, shorts: cloth, trim: undefined, sash: cloth });

export class World {
  root = new THREE.Group();
  sky: THREE.Mesh;
  hemi = new THREE.HemisphereLight("#ffffff", "#444444", 0.7);
  sun = new THREE.DirectionalLight("#ffffff", 2.5);
  rim = new THREE.DirectionalLight("#ffffff", 1.0);
  fog = new THREE.Fog("#000000", 10, 100);
  ocean: Ocean;
  lamps: THREE.PointLight[] = [];
  spots: THREE.SpotLight[] = [];
  C: Record<string, Char> = {};
  shadows = new Map<Char, THREE.Mesh>();
  props: THREE.Object3D[] = [];   // tudo que some no começo de cada quadro
  sets: Record<string, THREE.Group> = {};
  // objetos
  canoe: P.Canoe; canoeS: P.Canoe; hoku: P.Canoe; canoeBeach: P.Canoe[] = [];
  car: P.Ship[] = []; whaler2!: P.Ship; pirate: P.Ship; essex: P.Ship; endurance: P.Ship; whaleboats: P.Boat[] = []; lifeboats: P.Boat[] = []; caird: P.Boat;
  whale: THREE.Group; berg: THREE.Mesh; titanic: THREE.Group; navy: THREE.Group; trieste: THREE.Group; islands: THREE.Group[] = []; pascoal: THREE.Group; andes: THREE.Group;
  wreckBits: THREE.Group; rope: THREE.Mesh; rope2: THREE.Mesh; octo: THREE.Group; fish: THREE.InstancedMesh; bubbles: THREE.InstancedMesh; snow: THREE.InstancedMesh; petals: THREE.InstancedMesh; sparks: THREE.InstancedMesh; smoke: THREE.Mesh[] = []; drips: THREE.InstancedMesh;
  rays: THREE.Mesh[] = []; surf: THREE.Mesh; birds: THREE.Group[] = []; starRise: THREE.Mesh; moonGlow: THREE.Mesh; fire: THREE.Group; stones: THREE.Group[] = []; footprints: THREE.Mesh[] = [];
  book: P.Book; diary: P.Book; letter: THREE.Group; contract: THREE.Group; list: THREE.Group; mobyBook: THREE.Group; diaries: THREE.Group; quill: THREE.Group; candle: THREE.Group; coinsPile: THREE.Group; bag: THREE.Group; ratM: THREE.Group;
  potato: THREE.Mesh; potato2: THREE.Mesh; helix: THREE.Group; signs: THREE.Group[] = []; ball: THREE.Group; chainM: THREE.Group; ashBucket: THREE.Group; lap: THREE.Group; ph: THREE.Group; phoneScreens: Record<string, THREE.Texture> = {};
  rov: THREE.Group; crack: THREE.Mesh; chocos: THREE.Group[] = []; flaskM: THREE.Group; belt: THREE.Mesh; belt2: THREE.Mesh; puff: THREE.Mesh; splash: THREE.Group; wake: THREE.Mesh;
  leather: THREE.Mesh; biscuit: THREE.Group; cup: THREE.Group; spy: THREE.Group; shovel: THREE.Group; paddle: THREE.Group; lei: THREE.Group; tears: THREE.Mesh[] = []; sphereIn: THREE.Group; tents: THREE.Group;
  scratch: THREE.Mesh; hullHand: THREE.Mesh; breath: THREE.Mesh[] = []; ghost: THREE.Group; heads: THREE.Group;

  constructor() {
    const Rt = this.root;
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(2600, 32, 16), skyMat);
    this.sky.layers.set(NOINK); this.sky.frustumCulled = false;
    Rt.add(this.sky, this.hemi, this.sun, this.sun.target, this.rim, this.rim.target);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    this.sun.shadow.bias = -0.0003; this.sun.shadow.normalBias = 0.03; this.sun.shadow.radius = 3.5;
    for (let i = 0; i < 4; i++) { const L = new THREE.PointLight("#ffcf8a", 0, 10, 1.6); Rt.add(L); this.lamps.push(L); }
    for (let i = 0; i < 2; i++) { const S = new THREE.SpotLight("#e8f0ff", 0, 40, 0.45, 0.6, 1.2); S.castShadow = false; Rt.add(S, S.target); this.spots.push(S); }
    this.ocean = new Ocean(Rt);
    const grp = (name: string, x: number) => { const g = new THREE.Group(); g.position.x = x; g.name = name; Rt.add(g); this.sets[name] = g; return g; };
    const reg = <T extends THREE.Object3D>(o: T, parent: THREE.Object3D = Rt) => { parent.add(o); this.props.push(o); return o; };

    // ============ MAR (objetos que flutuam) ============
    this.canoe = new P.Canoe({ len: 9 }); reg(this.canoe.g);
    this.canoeS = new P.Canoe({ len: 6, sailCol: "#e2cfa4", stripe: "#3f6a8a" }); reg(this.canoeS.g);
    this.hoku = new P.Canoe({ len: 12, sails: 2, sailCol: "#b8322a", stripe: "#6a1a14", hull: "#5a3a24" }); reg(this.hoku.g);
    for (let i = 0; i < 5; i++) { const s = new P.Ship({ cross: true, flag: "pt", hull: i % 2 ? "#6a4226" : "#5a3a22", stripe: i % 2 ? "#c9a24a" : "#b8322a" }); reg(s.g); this.car.push(s); }
    this.pirate = new P.Ship({ hull: "#3a2a22", stripe: "#b8322a", sail: "#e6dcc4", flag: "pirate", cannons: true }); reg(this.pirate.g);
    this.whaler2 = new P.Ship({ hull: "#3a3030", stripe: "#e8e0cc", flag: "us", tryworks: true }); reg(this.whaler2.g);
    this.essex = new P.Ship({ hull: "#2e2a2a", stripe: "#e8e0cc", flag: "us", tryworks: true, boats: true }); reg(this.essex.g);
    this.endurance = new P.Ship({ hull: "#1c1a1e", stripe: "#e8e0cc", flag: "uk", furled: true, name: "ENDURANCE", masts: 3 }); reg(this.endurance.g);
    for (let i = 0; i < 3; i++) { const b = new P.Boat({ col: "#e0d6bc", len: 6 }); reg(b.g); this.whaleboats.push(b); }
    for (let i = 0; i < 2; i++) { const b = new P.Boat({ col: "#f2efe6", len: 7 }); reg(b.g); this.lifeboats.push(b); }
    this.caird = new P.Boat({ col: "#8a6a4a", len: 7 }); reg(this.caird.g);
    const cm = new THREE.Group(); cm.add(mesh(cyl(0.06, 0.06, 4, 6), toon("#4a2c18"), V(0, 2.2, 0.8))); const cs = mesh(new THREE.PlaneGeometry(1.6, 2.4), new THREE.MeshToonMaterial({ color: "#d8cfb8", gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 2.4, 0.4)); cs.rotation.y = Math.PI / 2; cm.add(cs); this.caird.g.add(cm);
    this.whale = reg(P.whale()); this.berg = reg(P.iceberg()); this.titanic = reg(P.titanic()); this.navy = reg(P.navyShip()); this.trieste = reg(P.trieste());
    for (let i = 0; i < 5; i++) this.islands.push(reg(P.island(18 + i * 4, 10 + i * 3, 50 + i, i % 2 ? "#4a9a4a" : "#3f8a44")));
    this.pascoal = new THREE.Group(); this.pascoal.add(P.roundHill(70, 48)); for (let i = 0; i < 8; i++) { const h = P.roundHill(40 + i * 6, 12 + (i % 3) * 5, i % 2 ? "#3f8a44" : "#4a9a4a"); h.position.set(-200 + i * 60, -2, 40 + (i % 2) * 30); this.pascoal.add(h); }
    const shore = mesh(box(700, 2, 40), toon("#ecd9a6"), V(0, -0.6, -60), { cast: false }); this.pascoal.add(shore); reg(this.pascoal);
    this.andes = new THREE.Group(); setSeed(91);
    for (let i = 0; i < 16; i++) { const h = 60 + rnd() * 90; const m = mesh(new THREE.ConeGeometry(40 + rnd() * 40, h, 7), toon(i % 2 ? "#7a6a5a" : "#6a5a4e"), V(-400 + i * 55, h / 2 - 5, (rnd() - 0.5) * 80), { cast: false }); this.andes.add(m); const sn = mesh(new THREE.ConeGeometry(14, h * 0.2, 7), toon("#f4f6fa"), V(m.position.x, h - 5 - h * 0.1 + 0.5, m.position.z), { cast: false }); sn.scale.set((40 + 40 * 0.5) / 40 * 0.5 + 0.6, 1, 1); this.andes.add(sn); }
    this.andes.add(mesh(box(900, 3, 60), toon("#5a8a4a"), V(0, -0.5, -70), { cast: false })); reg(this.andes);
    this.wake = reg(mesh(new THREE.PlaneGeometry(3.5, 26), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "rgba(255,255,255,.55)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; for (let i = 0; i < 40; i++) g.fillRect(rnd() * 64, rnd() * 256, 3 + rnd() * 8, 2 + rnd() * 6); }), transparent: true, depthWrite: false }), V(0, 0, 0), { noink: true, cast: false }));
    this.wake.rotation.x = -Math.PI / 2;
    for (let i = 0; i < 9; i++) { const b = P.bird(); reg(b); this.birds.push(b); }
    this.splash = new THREE.Group(); for (let i = 0; i < 14; i++) { const d = mesh(sph(0.12 + (i % 3) * 0.05, 8, 6), new THREE.MeshToonMaterial({ color: "#f4fbff", gradientMap: GRADMAP }), V(0, 0, 0), { cast: false }); this.splash.add(d); } reg(this.splash);
    this.belt = reg(mesh(new THREE.TorusGeometry(0.33, 0.09, 10, 20), toon("#f2efe6"), V(0, 0, 0))); this.belt.rotation.x = Math.PI / 2;
    this.belt2 = reg(mesh(new THREE.TorusGeometry(0.33, 0.09, 10, 20), toon("#f2efe6"), V(0, 0, 0))); this.belt2.rotation.x = Math.PI / 2;

    // ============ FUNDO DO MAR (raso) ============
    const UN = grp("UNDER", R.UNDER);
    { const g = new THREE.PlaneGeometry(160, 160, 80, 80).rotateX(-Math.PI / 2); const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setY(i, underH(p.getX(i), p.getZ(i))); g.computeVertexNormals();
      const sandT = toonMap(canvasTex(512, 512, (c) => { c.fillStyle = "#d8c89a"; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 600; i++) { c.fillStyle = `rgba(${rnd() < 0.5 ? "150,130,90" : "250,240,210"},${0.1 + rnd() * 0.2})`; c.beginPath(); c.ellipse(rnd() * 512, rnd() * 512, 3 + rnd() * 14, 2 + rnd() * 6, rnd() * 3, 0, 7); c.fill(); } }, [12, 12]));
      const m = new THREE.Mesh(g, sandT); m.receiveShadow = true; UN.add(m); }
    setSeed(33);
    for (let i = 0; i < 46; i++) { const x = (rnd() - 0.5) * 60, z = (rnd() - 0.5) * 60; if (Math.hypot(x, z) < 4) continue; const c = P.coral(i); c.position.set(x, underH(x, z), z); c.scale.setScalar(0.8 + rnd()); UN.add(c); }
    for (let i = 0; i < 20; i++) { const x = (rnd() - 0.5) * 50, z = (rnd() - 0.5) * 50; if (Math.hypot(x, z) < 5) continue; const k = P.kelp(3 + rnd() * 4, i); k.position.set(x, underH(x, z), z); k.name = "kelp"; UN.add(k); }
    for (let i = 0; i < 30; i++) { const x = (rnd() - 0.5) * 70, z = (rnd() - 0.5) * 70; const r = mesh(new THREE.DodecahedronGeometry(0.5 + rnd() * 1.4, 0), toon(i % 2 ? "#6a7a7a" : "#7a8a84"), V(x, underH(x, z), z)); r.scale.y = 0.6; r.rotation.set(rnd(), rnd(), rnd()); UN.add(r); }
    this.surf = mesh(new THREE.PlaneGeometry(400, 400, 40, 40).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#7fd8e8", transparent: true, opacity: 0.85, side: THREE.DoubleSide, fog: false, toneMapped: false }), V(0, 16, 0), { noink: true, cast: false, recv: false });
    UN.add(this.surf);
    const rayMat = new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "rgba(220,255,255,.5)"); gr.addColorStop(1, "rgba(220,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 256); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
    for (let i = 0; i < 9; i++) { const r = mesh(new THREE.PlaneGeometry(2.4, 22), rayMat, V(-14 + i * 3.6, 6, -4 + (i % 3) * 3), { noink: true, cast: false, recv: false }); r.rotation.z = 0.22; r.userData.ray = i; UN.add(r); this.rays.push(r); }
    // pedaço da canoa naufragada + mastro com a vela
    this.wreckBits = new THREE.Group(); { const h = mesh(new THREE.CapsuleGeometry(0.36, 3.2, 6, 12), toon("#6a4226"), V(0, 0.3, 0)); h.rotation.set(Math.PI / 2, 0, 0.3); this.wreckBits.add(h); const mst = mesh(cyl(0.06, 0.08, 4.4, 8), toon("#4a2c18"), V(1.2, 0.25, 1.0)); mst.rotation.set(0.2, 0.5, Math.PI / 2 - 0.15); this.wreckBits.add(mst); const sl = mesh(new THREE.PlaneGeometry(2.6, 1.8, 6, 4), new THREE.MeshToonMaterial({ map: P.crabSailTex("#cbb68e", "#a8562e"), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(1.8, 0.2, 1.6)); sl.rotation.set(-Math.PI / 2 + 0.15, 0, 0.6); this.wreckBits.add(sl); }
    reg(this.wreckBits);
    const ropeMat = toon("#c9a86a");
    this.rope = reg(new THREE.Mesh(new THREE.BufferGeometry(), ropeMat)); this.rope.castShadow = true;
    this.rope2 = reg(new THREE.Mesh(new THREE.BufferGeometry(), ropeMat)); this.rope2.castShadow = true;
    this.octo = reg(P.octopus());
    const inst = (geo: THREE.BufferGeometry, mat: THREE.Material, n: number, noink = true) => { const m = new THREE.InstancedMesh(geo, mat, n); if (noink) m.layers.set(NOINK); m.frustumCulled = false; m.count = 0; Rt.add(m); return m; };
    this.fish = inst(P.fishGeo, new THREE.MeshToonMaterial({ gradientMap: GRADMAP }), 80, false);
    { const c = new THREE.Color(); for (let i = 0; i < 80; i++) { c.set(["#f2c84a", "#4ab0e8", "#f2c84a", "#e8704a", "#f4f4f4"][i % 5]); this.fish.setColorAt(i, c); } }
    this.bubbles = inst(sph(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: "#e8fbff", transparent: true, opacity: 0.75, depthWrite: false }), 160);
    this.snow = inst(sph(0.035, 6, 4), new THREE.MeshBasicMaterial({ color: "#ffffff" }), 900);
    this.petals = inst(new THREE.PlaneGeometry(0.06, 0.04), new THREE.MeshBasicMaterial({ color: "#f4a8c0", side: THREE.DoubleSide }), 200);
    this.sparks = inst(sph(0.02, 6, 4), new THREE.MeshBasicMaterial({ color: "#ffd27a", toneMapped: false }), 120);
    this.drips = inst(sph(0.025, 6, 4), new THREE.MeshBasicMaterial({ color: "#cfeeff", transparent: true, opacity: 0.8 }), 80);
    for (let i = 0; i < 16; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowTex("rgba(200,200,205,.75)"), transparent: true, depthWrite: false })); s.layers.set(NOINK); s.userData.billboard = true; reg(s); this.smoke.push(s); }
    this.puff = reg(sprite("rgba(255,240,220,1)", 1.6));
    this.moonGlow = reg(sprite("rgba(190,210,255,.6)", 30));
    this.starRise = reg(sprite("rgba(255,250,230,1)", 6));

    // ============ PRAIA / VILA / CAIS (Polinésia, Havaí) ============
    const BE = grp("BEACH", R.BEACH);
    const sandTex = toonMap(canvasTex(512, 512, (c) => { c.fillStyle = "#ecd9a6"; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 700; i++) { c.fillStyle = `rgba(${rnd() < 0.5 ? "190,160,110" : "255,248,225"},${0.1 + rnd() * 0.25})`; c.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 3, 2 + rnd() * 3); } }, [30, 30]));
    const terrain = (w: number, d: number, cz: number, h: (x: number, z: number) => number, mat: THREE.Material, seg = 120) => { const g = new THREE.PlaneGeometry(w, d, seg, seg).rotateX(-Math.PI / 2); g.translate(0, 0, cz); const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setY(i, h(p.getX(i), p.getZ(i))); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m; };
    BE.add(terrain(400, 220, 50, sandH, sandTex, 160));
    // grama/mato atrás da vila
    BE.add(terrain(400, 120, 110, (x, z) => sandH(x, z) + 0.05, toon("#5a9a4a"), 40).translateZ(0));
    setSeed(61);
    for (let i = 0; i < 26; i++) { const x = -70 + i * 5.6 + (rnd() - 0.5) * 3, z = 9 + rnd() * 6; if (x > 42 && x < 58) continue; const p = P.palm(5 + rnd() * 3, 0.2 + rnd() * 0.3, 100 + i); p.position.set(x, sandH(x, z), z); p.rotation.y = rnd() * 6; BE.add(p); }
    for (let i = 0; i < 18; i++) { const x = -90 + i * 11, z = 48 + rnd() * 20; const p = P.palm(6 + rnd() * 3, 0.2, 200 + i); p.position.set(x, sandH(x, z) + 0.05, z); BE.add(p); }
    for (let i = 0; i < 9; i++) { const x = -30 + i * 7.5, z = 22 + (i % 2) * 5; if (x > -4 && x < 4) continue; const h = P.hut(3 + rnd(), 4, 300 + i); h.position.set(x, sandH(x, z), z); h.rotation.y = Math.PI + (rnd() - 0.5) * 0.4; h.name = "hut"; BE.add(h); }
    // morro verde atrás
    const bh = P.roundHill(90, 50, "#3f8a44"); bh.position.set(10, 0, 160); BE.add(bh);
    for (let i = 0; i < 2; i++) { const c = new P.Canoe({ len: 6 }); c.g.position.set(-12 + i * 4, sandH(-12 + i * 4, 4) + 0.25, 4); c.g.rotation.y = 0.3; BE.add(c.g); this.canoeBeach.push(c); }
    this.fire = new THREE.Group(); { for (let i = 0; i < 5; i++) { const l = mesh(cyl(0.06, 0.08, 0.9, 6), toon("#5a3820"), V(0, 0.12, 0)); l.rotation.set(Math.PI / 2 - 0.3, i * 1.2, 0); this.fire.add(l); } const fl = sprite("rgba(255,150,60,1)", 1.6); fl.position.y = 0.6; fl.name = "flame"; this.fire.add(fl); const fl2 = sprite("rgba(255,220,120,1)", 0.8); fl2.position.y = 0.45; this.fire.add(fl2); }
    reg(this.fire);
    for (let i = 0; i < 3; i++) { const s = new THREE.Group(); const st = mesh(new THREE.DodecahedronGeometry(0.35, 0), toon("#6a6a6e"), V(0, 0.25, 0)); st.scale.set(1, 1.3, 0.6); s.add(st); reg(s); this.stones.push(s); }
    this.lei = new THREE.Group(); { for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; this.lei.add(mesh(sph(0.045, 6, 5), toon(i % 2 ? "#f2c84a" : "#e8704a"), V(Math.cos(a) * 0.2, 0, Math.sin(a) * 0.2), { cast: false })); } } reg(this.lei);
    for (let i = 0; i < 12; i++) { const f = mesh(new THREE.CircleGeometry(0.08, 10), new THREE.MeshBasicMaterial({ color: "#b8a070", transparent: true, depthWrite: false }), V(0, 0, 0), { noink: true, cast: false }); f.rotation.x = -Math.PI / 2; f.scale.set(1, 1.6, 1); reg(f); this.footprints.push(f); }
    // cais do Havaí (x = +60)
    const pier = new THREE.Group(); pier.position.set(60, 0, 0); BE.add(pier);
    pier.add(mesh(box(4, 0.2, 40), wood("#9a7a52", "rgba(60,30,15,.4)", [1, 10]), V(0, 1.5, -12)));
    for (let z = -30; z <= 6; z += 4) for (const x of [-1.8, 1.8]) pier.add(mesh(cyl(0.15, 0.15, 4, 8), toon("#6a4a2a"), V(x, -0.4, z)));
    for (let z = -30; z <= 6; z += 4) for (const x of [-1.9, 1.9]) pier.add(mesh(cyl(0.05, 0.05, 0.9, 6), toon("#6a4a2a"), V(x, 2.05, z)));
    for (const x of [-1.9, 1.9]) pier.add(mesh(box(0.08, 0.08, 36), toon("#6a4a2a"), V(x, 2.45, -12)));
    for (let i = 0; i < 6; i++) { const b = mesh(box(8, 5 + (i % 3) * 3, 7), toon(["#e8dcc8", "#d8c8b0", "#f0e8da"][i % 3]), V(10 + i * 11, 2.5, 34 + (i % 2) * 6)); b.position.x += 0; pier.add(b);
      const wt = canvasTex(128, 128, (c) => { c.fillStyle = "#2a3a4a"; c.fillRect(0, 0, 128, 128); for (let x = 10; x < 128; x += 30) for (let y = 10; y < 128; y += 30) { c.fillStyle = Math.sin(x * 3 + y + i) > 0 ? "#ffd98a" : "#3a4a5a"; c.fillRect(x, y, 16, 16); } });
      const w = mesh(new THREE.PlaneGeometry(7, 4 + (i % 3) * 3), new THREE.MeshBasicMaterial({ map: wt, toneMapped: false, transparent: true, opacity: 0.0 }), V(b.position.x, 2.5, b.position.z - 3.52), { noink: true, cast: false }); w.rotation.y = Math.PI; w.name = "win"; pier.add(w); }
    const ban = P.banner(["HŌKŪLEʻA", "50 ANOS"], 6, 2, "#b8322a", "#ffffff"); ban.position.set(-3, 4.3, 8); ban.rotation.y = Math.PI; ban.name = "banner"; pier.add(ban);
    const sale = P.banner(["VENDE-SE"], 1.6, 0.6, "#f4f0e6", "#b8322a"); sale.scale.setScalar(0.6); sale.position.set(3.6, 1.0, -2); sale.rotation.y = Math.PI / 2; sale.name = "sale"; pier.add(sale);
    for (let i = 0; i < 12; i++) { const fl = mesh(new THREE.PlaneGeometry(0.5, 0.35), new THREE.MeshToonMaterial({ color: ["#b8322a", "#f2c84a", "#2a7ab8", "#f4f4f4"][i % 4], gradientMap: GRADMAP, side: THREE.DoubleSide }), V(-12 + i * 2, 5.2 - Math.abs(i - 6) * 0.12, 6), { cast: false }); fl.rotation.z = Math.PI; fl.name = "pennant"; pier.add(fl); }
    pier.name = "pier";

    // ============ AMÉRICA DO SUL (praia + montanhas) ============
    const SA = grp("SA", R.SA);
    SA.add(terrain(300, 200, 50, sandH, toonMap(canvasTex(256, 256, (c) => { c.fillStyle = "#d9c08a"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(150,120,80,${0.1 + rnd() * 0.2})`; c.fillRect(rnd() * 256, rnd() * 256, 3, 3); } }, [30, 30])), 100));
    for (let i = 0; i < 12; i++) { const h = 40 + rnd() * 60, x = -150 + i * 28, z = 120 + rnd() * 40; SA.add(mesh(new THREE.ConeGeometry(30 + rnd() * 20, h, 7), toon(i % 2 ? "#7a6a5a" : "#8a7a62"), V(x, h / 2 - 2, z), { cast: false })); SA.add(mesh(new THREE.ConeGeometry(9, h * 0.22, 7), toon("#f4f6fa"), V(x, h - 2 - h * 0.11 + 0.3, z), { cast: false })); }
    for (let i = 0; i < 10; i++) { const x = -20 + i * 4.5, z = 12 + rnd() * 6; const r = mesh(new THREE.DodecahedronGeometry(0.6 + rnd(), 0), toon("#8a7a6a"), V(x, sandH(x, z), z)); r.scale.y = 0.6; SA.add(r); }
    { const reed = new THREE.Group(); const b = mesh(new THREE.CapsuleGeometry(0.5, 4, 6, 12), toon("#c8a85a"), V(0, 0.35, 0)); b.rotation.x = Math.PI / 2; b.scale.set(1.2, 1, 0.6); reed.add(b); reed.position.set(-6, sandH(-6, 2) + 0.1, 2); reed.rotation.y = 0.5; SA.add(reed); }
    this.potato = reg(P.sweetPotato()); this.potato2 = reg(P.sweetPotato());
    this.helix = reg(P.dna());
    for (const [t, c] of [["KŪMARA", "#3f6a8a"], ["KUMAR", "#8a3a2a"]] as [string, string][]) { const g = new THREE.Group(); g.add(mesh(cyl(0.03, 0.03, 0.9, 6), toon("#6a4a2a"), V(0, 0.45, 0))); const s = mesh(new THREE.PlaneGeometry(0.8, 0.32), new THREE.MeshToonMaterial({ map: textTex([t], 512, 200, "#f2e6c8", c, 120, "900 {s}px Georgia, serif"), gradientMap: GRADMAP, side: THREE.DoubleSide }), V(0, 0.95, 0.03), { cast: false }); g.add(s); g.add(mesh(box(0.82, 0.34, 0.03), toon("#8a6a4a"), V(0, 0.95, 0))); reg(g); this.signs.push(g); }

    // ============ CABINE (interior de madeira) ============
    const CA = grp("CABIN", R.CABIN);
    const wallW = wood("#7a5232", "rgba(40,20,10,.5)", [4, 2]);
    CA.add(mesh(box(7, 0.1, 6), wood("#6a4428", "rgba(40,20,10,.5)", [4, 4]), V(0, -0.05, 0)));
    CA.add(mesh(box(7, 0.1, 6), wallW, V(0, 2.8, 0)));
    for (const [x, z, ry, w] of [[0, -3, 0, 7], [-3.5, 0, Math.PI / 2, 6], [3.5, 0, -Math.PI / 2, 6]] as [number, number, number, number][]) { const m = mesh(new THREE.PlaneGeometry(w, 2.8), wallW, V(x, 1.4, z)); m.rotation.y = ry; CA.add(m); }
    for (let x = -3; x <= 3; x += 1.5) CA.add(mesh(box(0.2, 0.18, 6), toon("#4a2c18"), V(x, 2.7, 0)));
    // janela (buraco com céu do lado de fora)
    const winP = mesh(new THREE.PlaneGeometry(1.0, 0.8), new THREE.MeshBasicMaterial({ color: "#2a3a5a", toneMapped: false }), V(-1.4, 1.7, -2.99), { noink: true, cast: false }); winP.name = "window"; CA.add(winP);
    for (const [x, y, w, h] of [[-1.4, 2.12, 1.2, 0.08], [-1.4, 1.28, 1.2, 0.08], [-1.98, 1.7, 0.08, 0.9], [-0.82, 1.7, 0.08, 0.9], [-1.4, 1.7, 0.05, 0.8]] as number[][]) CA.add(mesh(box(w, h, 0.1), toon("#4a2c18"), V(x, y, -2.96)));
    CA.add(mesh(box(2.0, 0.08, 1.1), wood("#8a5a34"), V(0, 0.78, 0)));
    for (const [x, z] of [[-0.9, -0.45], [0.9, -0.45], [-0.9, 0.45], [0.9, 0.45]]) CA.add(mesh(box(0.08, 0.78, 0.08), toon("#4a2c18"), V(x, 0.39, z)));
    for (const [x, z] of [[-0.45, 0.85], [0.45, 0.85], [0, -0.9]]) { CA.add(mesh(cyl(0.2, 0.2, 0.06, 12), wood("#8a5a34"), V(x, 0.45, z))); CA.add(mesh(cyl(0.04, 0.05, 0.43, 6), toon("#4a2c18"), V(x, 0.21, z))); }
    for (let i = 0; i < 3; i++) { CA.add(mesh(box(1.8, 0.05, 0.3), toon("#5a3820"), V(2.2, 1.2 + i * 0.5, -2.82))); for (let k = 0; k < 6; k++) CA.add(mesh(box(0.08, 0.3, 0.22), toon(["#7a2a24", "#2a4a6a", "#5a6a3a"][k % 3]), V(1.5 + k * 0.22, 1.38 + i * 0.5, -2.82))); }
    CA.add(mesh(box(0.9, 0.5, 0.6), wood("#6a4428"), V(-2.8, 0.25, 2.2)));
    CA.add(mesh(box(2.2, 0.3, 0.9), wood("#6a4428"), V(2.6, 0.5, 1.6)));
    this.book = new P.Book("#6a2a24"); reg(this.book.g); this.diary = new P.Book("#2a4a3a"); reg(this.diary.g);
    this.letter = reg(P.parchment(P.pageTex(["Senhor,", "posto que o capitão", "desta frota e assim", "os outros capitães", "escrevam a Vossa", "Alteza a nova do", "achamento desta", "Vossa terra nova..."], { size: 34 }), 0.32, 0.42));
    this.contract = reg(P.parchment(canvasTex(512, 640, (g) => { g.fillStyle = "#efe2bf"; g.fillRect(0, 0, 512, 640); g.fillStyle = "#2a1a10"; g.textAlign = "center"; g.font = "900 54px Georgia, serif"; g.fillText("ARTIGOS", 256, 80); g.font = HAND.replace("{s}", "34"); g.textAlign = "left"; const L = [["Braço direito", "600"], ["Braço esquerdo", "500"], ["Perna direita", "500"], ["Perna esquerda", "400"], ["Um olho", "100"], ["Um dedo", "100"]]; L.forEach(([a, b], i) => { g.fillText(a, 40, 170 + i * 56); g.fillText(b, 400, 170 + i * 56); g.fillRect(250, 162 + i * 56, 130, 2); }); g.font = HAND.replace("{s}", "40"); g.fillText("X   X   X   X", 60, 560); g.fillText("H. Morgan", 280, 610); }), 0.42, 0.54));
    this.list = reg(P.parchment(canvasTex(512, 640, (g) => { g.fillStyle = "#efe2bf"; g.fillRect(0, 0, 512, 640); g.fillStyle = "#2a1a10"; g.textAlign = "center"; g.font = "900 40px Georgia, serif"; g.fillText("VOLTARAM: 18", 256, 66); g.textAlign = "left"; g.font = HAND.replace("{s}", "30"); const N = ["J. S. Elcano", "F. Albo", "M. de Rodas", "J. de Acurio", "A. Pigafetta", "M. de Yuldibe", "N. de Grecia", "Juan de Santandrés", "Vasco Gómez", "Juan de Arratia", "Antonio Hernández", "Diego Gallego", "Nicolás el Griego", "Miguel Sánchez", "Antonio Rodríguez", "Juan Rodríguez", "Martín de Isaurraga", "Hans de Aquisgrán"]; N.forEach((n, i) => g.fillText(n, i < 9 ? 30 : 270, 120 + (i % 9) * 56)); }), 0.42, 0.54));
    this.mobyBook = reg(P.closedBook("#1f3a5a", "MOBY\nDICK"));
    this.diaries = new THREE.Group(); setSeed(5); for (let i = 0; i < 42; i++) { const b = P.closedBook(["#2a4a3a", "#6a2a24", "#3a3a5a", "#7a5a2a"][i % 4]); b.position.set((rnd() - 0.5) * 0.06, i * 0.075, (rnd() - 0.5) * 0.06); b.rotation.y = (rnd() - 0.5) * 0.5; this.diaries.add(b); } reg(this.diaries);
    this.quill = reg(P.quill()); this.candle = new THREE.Group(); { this.candle.add(mesh(cyl(0.035, 0.035, 0.16, 10), toon("#f2ead2"), V(0, 0.08, 0))); this.candle.add(mesh(cyl(0.07, 0.08, 0.02, 12), toon("#8a6a3a"), V(0, 0.01, 0))); const fl = sprite("rgba(255,190,90,1)", 0.5); fl.position.y = 0.2; this.candle.add(fl); } reg(this.candle);
    this.coinsPile = reg(P.coins(40)); this.bag = reg(P.coinBag()); this.ratM = reg(P.rat());
    this.leather = reg(mesh(box(0.05, 0.22, 0.02), toon("#7a4a2a"), V(0, 0, 0)));
    this.biscuit = new THREE.Group(); { this.biscuit.add(mesh(cyl(0.16, 0.13, 0.08, 14), toon("#8a8a8e"), V(0, 0.04, 0))); this.biscuit.add(mesh(cyl(0.14, 0.14, 0.02, 14), toon("#c8b080"), V(0, 0.08, 0), { cast: false })); } reg(this.biscuit);
    this.cup = new THREE.Group(); this.cup.add(mesh(cyl(0.05, 0.04, 0.1, 10), toon("#8a8a8e"), V(0, 0.0, 0))); reg(this.cup);
    this.spy = new THREE.Group(); { const s = mesh(cyl(0.03, 0.04, 0.42, 10), toon("#c8a04a"), V(0, -0.02, 0.18)); s.rotation.x = Math.PI / 2; this.spy.add(s); } reg(this.spy);
    this.shovel = new THREE.Group(); { this.shovel.add(mesh(cyl(0.02, 0.02, 1.1, 6), toon("#6a4a2a"), V(0, -0.2, 0.0))); const b = mesh(box(0.22, 0.03, 0.26), toon("#4a4a50"), V(0, -0.78, 0.04)); this.shovel.add(b); } reg(this.shovel);
    this.paddle = new THREE.Group(); { this.paddle.add(mesh(cyl(0.025, 0.025, 1.7, 6), toon("#6a4a2a"), V(0, 0.2, 0))); const b = mesh(box(0.2, 0.55, 0.03), toon("#8a5a34"), V(0, -0.85, 0)); this.paddle.add(b); } reg(this.paddle);
    this.ball = reg(P.cannonball()); this.chainM = reg(P.chain(18));
    this.ashBucket = new THREE.Group(); { this.ashBucket.add(mesh(cyl(0.17, 0.14, 0.3, 14), toon("#5a5a62"), V(0, 0.15, 0))); this.ashBucket.add(mesh(cyl(0.16, 0.16, 0.02, 14), toon("#9a9a9e"), V(0, 0.28, 0), { cast: false })); } reg(this.ashBucket);
    this.flaskM = reg(P.flask());
    for (let i = 0; i < 2; i++) this.chocos.push(reg(P.choco()));
    this.scratch = reg(mesh(new THREE.PlaneGeometry(0.12, 0.02), basic("#c8323a"), V(0, 0, 0), { noink: true, cast: false }));
    for (let i = 0; i < 2; i++) { const t = mesh(sph(0.025, 8, 6), new THREE.MeshBasicMaterial({ color: "#9fd8ff", toneMapped: false }), V(0, 0, 0), { noink: true, cast: false }); t.scale.y = 1.5; reg(t); this.tears.push(t); }
    for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ map: glowTex("rgba(235,240,255,.55)"), transparent: true, depthWrite: false })); b.layers.set(NOINK); b.userData.billboard = true; reg(b); this.breath.push(b); }
    this.hullHand = reg(mesh(sph(0.001), basic("#000"), V(0, 0, 0)));

    // ============ CASA DAS CALDEIRAS (Titanic) ============
    const BO = grp("BOILER", R.BOILER);
    BO.add(mesh(box(10, 0.1, 6), toon("#3a3230"), V(0, -0.05, 0)));
    const bw = mesh(new THREE.PlaneGeometry(10, 4), toon("#4a3a34"), V(0, 2, 2.6)); bw.rotation.y = Math.PI; BO.add(bw);
    for (let i = 0; i < 3; i++) {
      const x = -2.6 + i * 2.6;
      BO.add(mesh(box(2.2, 3.2, 1.8), toon("#5a4a44"), V(x, 1.6, 1.7)));
      for (const y of [0.7, 1.5]) { BO.add(mesh(box(0.6, 0.42, 0.1), toon("#2a2422"), V(x, y, 0.76))); const g = mesh(new THREE.PlaneGeometry(0.46, 0.3), basic("#ff8a2a"), V(x, y, 0.82), { noink: true, cast: false }); g.name = "fireglow"; BO.add(g); }
      BO.add(mesh(cyl(0.18, 0.18, 6, 10), toon("#6a5a54"), V(x + 0.6, 3.6, 1.6)).rotateZ(Math.PI / 2) as THREE.Mesh);
    }
    setSeed(71); for (let i = 0; i < 40; i++) { const c = mesh(new THREE.DodecahedronGeometry(0.12 + rnd() * 0.1, 0), toon("#1a1a1e"), V(3.6 + (rnd() - 0.5) * 1.4, rnd() * 0.4, -0.5 + (rnd() - 0.5) * 1.6)); BO.add(c); }

    // ============ QUARTO MODERNO ============
    const HO = grp("HOME", R.HOME);
    HO.add(mesh(box(6, 0.1, 5), toon("#6a5a4e"), V(0, -0.05, 0)));
    for (const [x, z, ry, w] of [[0, -2.5, 0, 6], [-3, 0, Math.PI / 2, 5]] as number[][]) { const m = mesh(new THREE.PlaneGeometry(w, 2.8), toon("#3a4258"), V(x, 1.4, z)); m.rotation.y = ry; HO.add(m); }
    const nightWin = mesh(new THREE.PlaneGeometry(1.4, 1.0), new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(256, 180, (c) => { c.fillStyle = "#0e1428"; c.fillRect(0, 0, 256, 180); for (let i = 0; i < 30; i++) { c.fillStyle = "#2a3248"; const w = 14 + rnd() * 20, h = 40 + rnd() * 100; const x = rnd() * 256; c.fillRect(x, 180 - h, w, h); for (let k = 0; k < 6; k++) { c.fillStyle = rnd() < 0.5 ? "#ffd98a" : "#2a3248"; c.fillRect(x + 3, 180 - h + 6 + k * 12, 4, 5); } } }) }), V(1.2, 1.6, -2.48), { noink: true, cast: false }); HO.add(nightWin);
    HO.add(mesh(box(1.6, 0.06, 0.8), wood("#8a6a4a"), V(0, 0.76, -1.6)));
    for (const [x, z] of [[-0.75, -1.25], [0.75, -1.25], [-0.75, -1.95], [0.75, -1.95]]) HO.add(mesh(box(0.05, 0.76, 0.05), toon("#2a2a2e"), V(x, 0.38, z)));
    HO.add(mesh(box(0.5, 0.06, 0.5), toon("#2a2a2e"), V(0, 0.48, -0.75))); HO.add(mesh(box(0.5, 0.6, 0.06), toon("#2a2a2e"), V(0, 0.8, -0.5))); HO.add(mesh(cyl(0.04, 0.04, 0.45, 6), toon("#5a5a62"), V(0, 0.24, -0.75)));
    const screenWreck = canvasTex(512, 320, (c) => { c.fillStyle = "#04121e"; c.fillRect(0, 0, 512, 320); const gr = c.createRadialGradient(256, 170, 10, 256, 170, 220); gr.addColorStop(0, "rgba(90,140,150,.9)"); gr.addColorStop(1, "rgba(4,18,30,0)"); c.fillStyle = gr; c.fillRect(0, 0, 512, 320); c.fillStyle = "#1a2a2e"; c.beginPath(); c.moveTo(60, 240); c.lineTo(460, 230); c.lineTo(420, 280); c.lineTo(100, 285); c.fill(); c.fillRect(150, 120, 10, 115); c.fillRect(260, 100, 10, 132); c.fillStyle = "#c8b890"; c.font = "900 34px Georgia"; c.fillText("ENDURANCE", 150, 262); c.fillStyle = "#e8e8e8"; c.font = "700 22px Helvetica"; c.fillText("● 3.008 m  —  2022", 20, 34); c.fillStyle = "#c82a2a"; c.beginPath(); c.arc(30, 300, 8, 0, 7); c.fill(); });
    this.lap = reg(P.laptop(screenWreck));
    this.phoneScreens.on = canvasTex(132, 276, (c) => { c.fillStyle = "#1a2a4a"; c.fillRect(0, 0, 132, 276); c.fillStyle = "#ffffff"; c.font = "700 16px Helvetica"; c.fillText("23:41", 46, 30); c.font = "900 18px Helvetica"; c.textAlign = "center"; c.fillText("SEM", 66, 130); c.fillText("SINAL", 66, 154); c.strokeStyle = "#ffffff"; c.lineWidth = 3; for (let i = 0; i < 4; i++) { c.strokeRect(38 + i * 15, 200 - i * 8, 9, 10 + i * 8); } c.beginPath(); c.moveTo(30, 228); c.lineTo(104, 182); c.strokeStyle = "#ff5a5a"; c.lineWidth = 5; c.stroke(); });
    this.phoneScreens.off = canvasTex(132, 276, (c) => { c.fillStyle = "#050507"; c.fillRect(0, 0, 132, 276); });
    this.phoneScreens.home = canvasTex(132, 276, (c) => { const gr = c.createLinearGradient(0, 0, 0, 276); gr.addColorStop(0, "#ff9a5a"); gr.addColorStop(1, "#3a5aa8"); c.fillStyle = gr; c.fillRect(0, 0, 132, 276); c.fillStyle = "#fff"; c.font = "700 30px Helvetica"; c.textAlign = "center"; c.fillText("19:02", 66, 70); });
    this.ph = reg(P.phone(this.phoneScreens.on));

    // ============ NANTUCKET ============
    const NA = grp("NANT", R.NANT);
    NA.add(terrain(300, 200, 40, nantH, toon("#7a9a5a"), 120));
    NA.add(mesh(box(60, 0.3, 10), toon("#8a8a7a"), V(0, 0.45, 3.5)));
    const dock = mesh(box(5, 0.3, 26), wood("#9a7a52", "rgba(60,30,15,.4)", [1, 8]), V(-14, 1.0, -12)); NA.add(dock);
    for (let z = -24; z <= 0; z += 4) for (const x of [-16.3, -11.7]) NA.add(mesh(cyl(0.18, 0.18, 4, 8), toon("#6a4a2a"), V(x, -0.8, z)));
    const shingle = canvasTex(256, 256, (c) => { c.fillStyle = "#8a8a88"; c.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 16) for (let x = (y / 16) % 2 ? 0 : 12; x < 256; x += 24) { c.fillStyle = `rgba(${60 + rnd() * 40},${60 + rnd() * 40},${60 + rnd() * 40},.5)`; c.fillRect(x, y, 22, 15); } });
    const houseMat = toonMap(shingle); houseMat.map!.wrapS = houseMat.map!.wrapT = THREE.RepeatWrapping; houseMat.map!.repeat.set(3, 2);
    const mkHouse = (x: number, z: number, walk: boolean, col = "#e8e2d6") => {
      const g = new THREE.Group(); const y = nantH(x, z); g.position.set(x, y, z);
      g.add(mesh(box(7, 5, 6), houseMat, V(0, 2.5, 0)));
      const roof = mesh(new THREE.CylinderGeometry(0.01, 4.4, 2.8, 4, 1), toon("#4a4448"), V(0, 6.4, 0)); roof.rotation.y = Math.PI / 4; roof.scale.set(1.15, 1, 0.98); g.add(roof);
      g.add(mesh(box(1.1, 2.0, 0.1), toon("#3a4a6a"), V(0, 1.0, 3.02)));
      for (const sx of [-2.2, 2.2]) for (const sy of [1.6, 3.6]) { g.add(mesh(box(1.0, 1.2, 0.1), toon(col), V(sx, sy, 3.02))); const gl = mesh(new THREE.PlaneGeometry(0.8, 1.0), basic("#2a3448"), V(sx, sy, 3.08), { noink: true, cast: false }); gl.name = "glass"; g.add(gl); }
      g.add(mesh(box(1.4, 0.25, 1.2), toon("#7a7a72"), V(0, 0.12, 3.6)));
      g.add(mesh(box(0.6, 2.4, 0.6), toon("#8a3a2a"), V(2.4, 6.6, -1.4)));
      if (walk) { // varandinha no telhado ("widow's walk")
        g.add(mesh(box(2.6, 0.14, 2.6), toon("#e8e2d6"), V(0, 7.8, 0)));
        for (const [a, b] of [[-1.25, -1.25], [1.25, -1.25], [-1.25, 1.25], [1.25, 1.25]]) g.add(mesh(box(0.08, 0.8, 0.08), toon("#f4f2ec"), V(a, 8.25, b)));
        for (const s of [-1, 1]) { g.add(mesh(box(2.6, 0.08, 0.08), toon("#f4f2ec"), V(0, 8.6, s * 1.25))); g.add(mesh(box(0.08, 0.08, 2.6), toon("#f4f2ec"), V(s * 1.25, 8.6, 0))); }
        for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { g.add(mesh(box(0.04, 0.6, 0.04), toon("#f4f2ec"), V(-1.05 + i * 0.35, 8.25, s * 1.25))); }
        g.add(mesh(box(2.4, 1.4, 2.4), houseMat, V(0, 7.1, 0)));
      }
      // banco da varanda
      g.add(mesh(box(1.6, 0.08, 0.45), wood("#8a6a4a"), V(-2.0, 0.48, 3.55))); for (const sx of [-2.7, -1.3]) g.add(mesh(box(0.08, 0.44, 0.4), toon("#5a3820"), V(sx, 0.24, 3.55))); g.add(mesh(box(1.6, 0.5, 0.06), wood("#8a6a4a"), V(-2.0, 0.78, 3.35)));
      g.rotation.y = Math.PI; NA.add(g); return g;
    };
    setSeed(81);
    const hs: THREE.Group[] = [];
    for (let i = 0; i < 6; i++) hs.push(mkHouse(-24 + i * 8.5, 22 + (i % 2) * 2.5, i % 3 === 1));
    for (let i = 0; i < 8; i++) mkHouse(-20 + i * 9, 34 + (i % 2) * 2, i % 2 === 0);
    // igreja branca
    { const ch = new THREE.Group(); const x = 30, z = 24, y = nantH(x, z); ch.position.set(x, y, z); ch.add(mesh(box(6, 5, 9), toon("#f4f2ec"), V(0, 2.5, 0))); const rf = mesh(new THREE.CylinderGeometry(0.01, 5.3, 2.6, 4, 1), toon("#5a5a60"), V(0, 6.3, 0)); rf.rotation.y = Math.PI / 4; rf.scale.set(0.8, 1, 1.2); ch.add(rf); ch.add(mesh(box(1.8, 4, 1.8), toon("#f4f2ec"), V(0, 6.5, -4))); ch.add(mesh(new THREE.ConeGeometry(1.3, 4, 4), toon("#f4f2ec"), V(0, 10.5, -4)).rotateY(Math.PI / 4) as THREE.Mesh); ch.add(mesh(box(1.6, 2.6, 0.1), toon("#6a3a2a"), V(0, 1.3, -4.52))); ch.rotation.y = 0; NA.add(ch); }
    this.ghost = new THREE.Group(); reg(this.ghost);

    // ============ GELO (Antártida) ============
    const IC = grp("ICE", R.ICE);
    const iceT = toonMap(canvasTex(512, 512, (c) => { c.fillStyle = "#eef4fa"; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 260; i++) { c.fillStyle = `rgba(${rnd() < 0.5 ? "160,185,215" : "255,255,255"},${0.15 + rnd() * 0.25})`; c.beginPath(); c.ellipse(rnd() * 512, rnd() * 512, 10 + rnd() * 50, 4 + rnd() * 16, rnd() * 3, 0, 7); c.fill(); } }, [14, 14]));
    IC.add(terrain(600, 600, 0, (x, z) => (Math.hypot(x, z) < 9 ? -0.02 : 0.05 * Math.sin(x * 0.2) * Math.cos(z * 0.17)), iceT, 160));
    setSeed(17);
    for (let i = 0; i < 70; i++) { const a = rnd() * 6.28, d = 14 + rnd() * 160; const m = mesh(new THREE.DodecahedronGeometry(0.6 + rnd() * 2.2, 0), toon(i % 2 ? "#e4eef8" : "#d2e2f2"), V(Math.cos(a) * d, 0, Math.sin(a) * d)); m.scale.y = 0.5; m.rotation.set(rnd(), rnd(), rnd()); IC.add(m); }
    for (let i = 0; i < 6; i++) { const b = P.iceberg(16 + i * 3, 10 + i, 14, 30 + i); b.position.set(Math.cos(i * 1.1) * 260, -2, Math.sin(i * 1.1) * 260); IC.add(b); }
    this.tents = new THREE.Group(); for (let i = 0; i < 5; i++) { const t = P.tent(i % 2 ? "#d9c9a0" : "#c8b890"); t.position.set(-6 + i * 3, 0, (i % 2) * 1.5); t.rotation.y = 0.2 * i; this.tents.add(t); } reg(this.tents);

    // ============ FUNDO (abismo) ============
    const DE = grp("DEEP", R.DEEP);
    DE.add(terrain(300, 300, 0, (x, z) => 0.4 * Math.sin(x * 0.15) * Math.cos(z * 0.12) + Math.max(0, Math.abs(x) - 40) * 0.6, toonMap(canvasTex(256, 256, (c) => { c.fillStyle = "#5a6070"; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(${rnd() < 0.5 ? "40,44,54" : "120,126,140"},.3)`; c.fillRect(rnd() * 256, rnd() * 256, 3, 3); } }, [20, 20])), 100));
    this.rov = new THREE.Group(); { this.rov.add(mesh(box(1.6, 0.9, 2.2), toon("#e8c040"), V(0, 0, 0))); this.rov.add(mesh(box(1.7, 0.3, 2.3), toon("#2a2a2e"), V(0, -0.55, 0))); for (const s of [-1, 1]) { const l = sprite("rgba(230,240,255,1)", 1.2); l.position.set(s * 0.5, -0.2, 1.15); this.rov.add(l); } } reg(this.rov);
    this.crack = reg(mesh(new THREE.PlaneGeometry(0.34, 0.34), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(256, 256, (c) => { c.strokeStyle = "rgba(255,255,255,.95)"; c.lineWidth = 3; for (let i = 0; i < 9; i++) { const a = i * 0.7 + 0.2; c.beginPath(); c.moveTo(128, 128); let x = 128, y = 128; for (let k = 0; k < 5; k++) { x += Math.cos(a + (k % 2 ? 0.3 : -0.3)) * 26; y += Math.sin(a + (k % 2 ? 0.3 : -0.3)) * 26; c.lineTo(x, y); } c.stroke(); } }) }), V(0, 0, 0), { noink: true, cast: false }));
    // interior da esfera (2 lugares)
    this.sphereIn = new THREE.Group(); { const s = new THREE.Mesh(new THREE.SphereGeometry(1.0, 32, 20), new THREE.MeshToonMaterial({ color: "#6a7078", gradientMap: GRADMAP, side: THREE.BackSide })); s.receiveShadow = true; this.sphereIn.add(s); for (let i = 0; i < 8; i++) { const r = mesh(new THREE.TorusGeometry(0.98, 0.02, 6, 40), toon("#4a5058"), V(0, 0, 0), { cast: false }); r.rotation.y = (i / 8) * Math.PI; this.sphereIn.add(r); } const win = mesh(new THREE.CircleGeometry(0.12, 16), basic("#0a1a2a"), V(0, 0.05, 0.97), { noink: true, cast: false }); win.rotation.y = Math.PI; win.name = "win"; this.sphereIn.add(win); for (let i = 0; i < 5; i++) this.sphereIn.add(mesh(cyl(0.05, 0.05, 0.03, 12), toon(["#e8c040", "#c8322a", "#f4f4f4"][i % 3]), V(-0.4 + i * 0.2, 0.55, -0.75), { cast: false }).rotateX(0.9) as THREE.Mesh); } reg(this.sphereIn);
    this.heads = new THREE.Group(); reg(this.heads);

    // ============ ELENCO ============
    const C = this.C;
    const add = (k: string, l: CLook) => (C[k] = new Char(l));
    // você (mesma cara, roupas de cada época)
    add("y0", { ...bare("#c46a3a"), hat: "hair", hair: Y_HAIR });
    add("y0b", { ...bare("#2f6a8a"), hat: "afro", hair: Y_HAIR });
    add("y0c", { ...bare("#8a3a6a"), hat: "long", hair: Y_HAIR });
    add("y1", { shirt: "#e9e2d0", skin: Y_SKIN, hat: "beanie", hatCol: "#b8322a", hair: Y_HAIR, armCol: "#e9e2d0", thighCol: "#6a4a30", shinCol: "#6a4a30", hands: Y_SKIN, sash: "#6a4a30" });
    add("y2", { shirt: "#e9e2d0", stripes: "#2a3a5a", skin: Y_SKIN, hat: "bandana", hatCol: "#c8322a", hair: Y_HAIR, armCol: Y_SKIN, thighCol: "#3a3a48", shinCol: Y_SKIN, feet: Y_SKIN, hands: Y_SKIN, sash: "#c8322a" });
    add("y3", { shirt: "#2c3a55", skin: Y_SKIN, hat: "hair", hair: Y_HAIR, armCol: "#2c3a55", thighCol: "#4a4038", shinCol: "#4a4038", hands: Y_SKIN, collar: true });
    add("y3g", { shirt: "#2c3a55", skin: Y_SKIN, hat: "hair", hair: "#a8a6a2", armCol: "#2c3a55", thighCol: "#4a4038", shinCol: "#4a4038", hands: Y_SKIN, collar: true });
    add("y4", { shirt: "#2a2a2e", skin: Y_SKIN, hat: "beanie", hatCol: "#3a3a40", hair: Y_HAIR, armCol: Y_SKIN, thighCol: "#3a3430", shinCol: "#3a3430", hands: Y_SKIN });
    add("y5", { shirt: "#8a6a4a", skin: Y_SKIN, hat: "beanie", hatCol: "#4a4a52", hair: Y_HAIR, armCol: "#8a6a4a", thighCol: "#4a4038", shinCol: "#4a4038", hands: "#5a4a3a", belly: 1.12 });
    add("y6", { shirt: "#8fb0d8", skin: Y_SKIN, hat: "sailor", hatCol: "#f4f4f4", hair: Y_HAIR, armCol: "#8fb0d8", thighCol: "#2a3450", shinCol: "#2a3450", hands: Y_SKIN });
    add("y7", { shirt: "#2f8fc4", floral: true, skin: Y_SKIN, hat: "hair", hair: Y_HAIR, armCol: Y_SKIN, thighCol: "#d8c8a8", shinCol: Y_SKIN, feet: "#5a4a3a", hands: Y_SKIN, shorts: "#d8c8a8" });
    add("y8", { shirt: "#e2453c", skin: Y_SKIN, hat: "hair", hair: Y_HAIR, armCol: Y_SKIN, thighCol: "#3a4a6a", shinCol: "#3a4a6a", hands: Y_SKIN });
    // Polinésia
    add("velha", { ...bare("#b0472c", "#8a5236"), shirt: "#b0472c", floral: true, skirt: true, hat: "bun", hair: "#ecebe6", scale: 0.93 });
    const pol: [string, string, CLook["hat"], boolean][] = [["#c8743a", "#9a5a3a", "hair", false], ["#a8502e", "#a86a46", "bun", true], ["#d89a4a", "#8a5236", "curly", false], ["#8a4a2a", "#b07a52", "long", true], ["#c46a3a", "#7a4a2e", "buzz", false], ["#9a5a3a", "#a8704a", "afro", false]];
    pol.forEach(([sh, sk, h, skirt], i) => add("p" + i, { ...bare(sh, sk), shirt: skirt ? sh : sk, hat: h, hair: "#1d1410", skirt, scale: skirt ? 0.95 : 1 }));
    add("kid", { ...bare("#e8a04a", "#a8704a"), hat: "curly", hair: "#1d1410", scale: 0.68 });
    add("and0", { shirt: "#c8322a", stripes: "#f2c14e", skin: "#a8704a", hat: "bowler", hatCol: "#2a2228", hair: "#1d1410", armCol: "#c8322a", thighCol: "#4a3a2a", shinCol: "#4a3a2a", hands: "#a8704a" });
    add("and1", { shirt: "#2a6a8a", stripes: "#e8e2d0", skin: "#9a6040", hat: "bowler", hatCol: "#5a3a2a", hair: "#1d1410", armCol: "#2a6a8a", skirt: true, hands: "#9a6040" });
    // marinheiros europeus
    const sails: [string, string, string, string][] = [["#e6dcc4", "#f1c7a0", "#5a3b2a", "#3a3a48"], ["#c8b89a", "#e9b98e", "#c9893a", "#6a2a2a"], ["#8a9ab0", "#f0c8a8", "#2a201a", "#2a4a3a"], ["#b86a4a", "#d8a078", "#4a2e1e", "#3a3a48"], ["#d8d0b8", "#f1c7a0", "#8a6a3a", "#2a3a5a"]];
    sails.forEach(([sh, sk, hr, hc], i) => add("s" + i, { shirt: sh, skin: sk, hat: "beanie", hatCol: hc, hair: hr, armCol: sh, thighCol: "#5a4a3a", shinCol: "#5a4a3a", hands: sk, beard: i % 2 ? hr : undefined, mustache: i === 3 }));
    add("cabral", { shirt: "#7a1f2a", vest: "#c9a24a", skin: "#f1c7a0", hat: "bowler", hatCol: "#1d1a20", hair: "#3a2418", beard: "#3a2418", mustache: true, armCol: "#7a1f2a", thighCol: "#2a2228", shinCol: "#2a2228" });
    add("caminha", { shirt: "#2a2430", skin: "#f0c8a8", hat: "beanie", hatCol: "#1d1a20", hair: "#8a8478", beard: "#8a8478", armCol: "#2a2430", thighCol: "#2a2228", shinCol: "#2a2228" });
    add("magalhaes", { shirt: "#3a3a4a", vest: "#7a2a2a", skin: "#e9b98e", hat: "beanie", hatCol: "#1d1a20", hair: "#2a1a14", beard: "#2a1a14", mustache: true, armCol: "#3a3a4a", thighCol: "#2a2228", shinCol: "#2a2228" });
    add("medico", { shirt: "#1a1a1e", skin: "#f1c7a0", hat: "beanie", hatCol: "#1a1a1e", hair: "#5a3b2a", mustache: true, armCol: "#1a1a1e", thighCol: "#1a1a1e", shinCol: "#1a1a1e" });
    add("morgan", { shirt: "#a8221e", vest: "#e8d8a8", skin: "#f0c8a8", hat: "tricorn", hatCol: "#1a1a1e", hair: "#2a1a14", mustache: true, armCol: "#a8221e", thighCol: "#2a2228", shinCol: "#e8e2d0", sash: "#1a1a1e" });
    add("barba", { shirt: "#1e1a20", skin: "#e0b088", hat: "tricorn", hatCol: "#121014", hair: "#121014", beard: "#121014", mustache: true, armCol: "#1e1a20", thighCol: "#2a2228", shinCol: "#2a2228", sash: "#8a1a1a", scale: 1.08 });
    for (let i = 0; i < 3; i++) add("pir" + i, { shirt: ["#e9e2d0", "#c8b89a", "#d8d0b8"][i], stripes: ["#8a1a1a", "#2a3a5a", "#1a1a1e"][i], skin: ["#d8a078", "#8a5a3c", "#f1c7a0"][i], hat: "bandana", hatCol: ["#2a3a5a", "#c8322a", "#e8c04a"][i], hair: "#2a1a14", armCol: ["#d8a078", "#8a5a3c", "#f1c7a0"][i], thighCol: "#3a3a48", shinCol: "#3a3a48", beard: i === 1 ? "#1d1410" : undefined, sash: "#c8322a" });
    add("abi", { shirt: "#4a6a9a", skin: "#f1c7a0", hat: "bun", hair: "#7a3a1e", skirt: true, armCol: "#4a6a9a", scale: 0.95 });
    add("abiOld", { shirt: "#6a5a7a", skin: "#e9b99a", hat: "bun", hair: "#e8e6e0", skirt: true, armCol: "#6a5a7a", scale: 0.92 });
    add("melville", { shirt: "#2a2a30", skin: "#f0c8a8", hat: "hair", hair: "#5a3a24", beard: "#5a3a24", mustache: true, armCol: "#2a2a30", thighCol: "#2a2228", shinCol: "#2a2228", collar: true });
    add("joughin", { shirt: "#e8e4da", skin: "#f2b8a0", hat: "buzz", hair: "#6a4a2a", mustache: true, armCol: "#e8e4da", belly: 1.15 });
    add("woman", { shirt: "#7a4a8a", skin: "#f1c7a0", hat: "bun", hair: "#c9893a", skirt: true, armCol: "#7a4a8a", scale: 0.95 });
    add("child", { shirt: "#e8c04a", skin: "#f1c7a0", hat: "curly", hair: "#8a5a2a", armCol: "#e8c04a", thighCol: "#3a4a6a", shinCol: "#3a4a6a", scale: 0.66 });
    add("shack", { shirt: "#5a5048", skin: "#f1c7a0", hat: "beanie", hatCol: "#3a3a40", hair: "#5a3b2a", armCol: "#5a5048", thighCol: "#3a3a40", shinCol: "#3a3a40", hands: "#3a3a40", belly: 1.1 });
    for (let i = 0; i < 4; i++) add("pol" + i, { shirt: ["#7a6a5a", "#3a4a5a", "#8a3a2a", "#5a6a4a"][i], skin: "#f0c8a8", hat: "beanie", hatCol: ["#c8b89a", "#2a2a30", "#4a5a6a", "#8a2a2a"][i], hair: "#5a3b2a", beard: i % 2 ? "#6a4a2a" : undefined, armCol: ["#7a6a5a", "#3a4a5a", "#8a3a2a", "#5a6a4a"][i], thighCol: "#3a3a40", shinCol: "#3a3a40", hands: "#3a3a40", belly: 1.1 });
    add("piccard", { shirt: "#c8c0a8", skin: "#f1c7a0", hat: "hair", hair: "#8a7a62", armCol: "#c8c0a8", thighCol: "#4a4a52", shinCol: "#4a4a52", scale: 1.1 });
    add("walsh", { shirt: "#c8b080", skin: "#e9b98e", hat: "cap", hatCol: "#c8b080", hair: "#3a2418", armCol: "#c8b080", thighCol: "#c8b080", shinCol: "#c8b080" });
    for (let i = 0; i < 2; i++) add("navy" + i, { shirt: "#5a78a8", skin: ["#f1c7a0", "#8a5a3c"][i], hat: "sailor", hatCol: "#f4f4f4", hair: "#2a1a14", armCol: "#5a78a8", thighCol: "#2a3450", shinCol: "#2a3450" });
    add("mau", { shirt: "#e8e2d0", skin: "#8a5236", hat: "buzz", hair: "#4a4448", armCol: "#e8e2d0", thighCol: "#3a3a48", shinCol: "#3a3a48", belly: 1.1 });
    for (let i = 0; i < 7; i++) add("crowd" + i, { shirt: ["#e8704a", "#2f8fc4", "#f2c84a", "#3f9a5a", "#e2453c", "#f4f4f4", "#8a4fc0"][i], floral: i % 2 === 0, skin: ["#a8704a", "#f1c7a0", "#8a5236", "#c99067", "#7a4a2e", "#e9b98e", "#b07a52"][i], hat: (["hair", "bun", "curly", "buzz", "long", "cap", "afro"] as CLook["hat"][])[i], hatCol: "#2a2a2e", hair: "#1d1410", skirt: i === 1 || i === 4, armCol: ["#a8704a", "#f1c7a0", "#8a5236", "#c99067", "#7a4a2e", "#e9b98e", "#b07a52"][i], thighCol: "#3a4a6a", shinCol: "#3a4a6a" });
    for (const c of Object.values(C)) {
      Rt.add(c.root);
      const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
      sh.layers.set(NOINK); sh.renderOrder = 1; this.shadows.set(c, sh); Rt.add(sh);
    }
  }
}
