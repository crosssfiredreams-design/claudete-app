// Motor do episódio: a cada quadro esconde tudo, roda o plano da vez (shots.ts), arruma mar, céu, luz, sombras e câmera.
import * as THREE from "three";
import { Char, Pose } from "./chars";
import { World, R } from "./world";
import { LOOKS, Look, LookCfg, skyMat, waveH, mixCfg } from "./sea";
import { V, V3, lerp, sm, NOINK } from "./util";
import { SHOTS, OVERLAY } from "./shots";

export const FPS = 30;
export const TOTAL = Math.round(639.0 * FPS);
export type CamOut = { pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll: number; focus: THREE.Vector3; blur: number };
export type Key = { t: number; p: V3; l: V3; f?: number; r?: number; cut?: boolean; blur?: number };
export type ShotOpts = { sea?: boolean; amp?: number; flow?: number; shadowR?: number; mix?: [Look, number] };
export type Shot = { a: number; look: Look; fn: (c: Ctx) => void; o?: ShotOpts };

export class Ctx {
  t = 0; k = 0; d = 1; f = 0; cam: CamOut | null = null; cfg!: LookCfg; amp = 0.2; flow = 0; shadowR = 12; sea = true;
  posed = new Set<Char>(); noShadow = new Set<Char>();
  constructor(public W: World) {}
  get C() { return this.W.C; }
  ch(c: Char | string) { return typeof c === "string" ? this.W.C[c] : c; }
  /** coloca um boneco (coords no pai; sem pai = mundo) */
  put(c0: Char | string, x: number, y: number, z: number, ry = 0, parent?: THREE.Object3D) {
    const c = this.ch(c0); (parent ?? this.W.root).add(c.root);
    c.root.visible = true; c.root.position.set(x, y, z); c.root.rotation.set(0, ry, 0); return c;
  }
  pose(c0: Char | string, p: Pose = {}) { const c = this.ch(c0); c.pose({ t: this.t + c.root.id * 0.37, blink: this.blink(c.root.id), ...p }); this.posed.add(c); return c; }
  blink(i: number) { const q = (Math.round(this.f) + i * 37) % 83; return q === 0 || q === 3 ? 0.5 : q === 1 || q === 2 ? 1 : 0; }
  talk(rate = 9) { return Math.max(0, Math.sin(this.t * rate) * 0.5 + Math.sin(this.t * rate * 1.7 + 1) * 0.4 + 0.15); }
  show<T extends THREE.Object3D>(o: T, x = 0, y = 0, z = 0, ry = 0, s = 1, parent?: THREE.Object3D) { if (parent) parent.add(o); o.visible = true; o.position.set(x, y, z); o.rotation.set(0, ry, 0); o.scale.setScalar(s); return o; }
  /** objeto boiando no mar (posição em x/z do mundo) */
  float<T extends THREE.Object3D>(o: T, x: number, z: number, ry = 0, dy = 0, tilt = 1) {
    o.visible = true; if (o.parent !== this.W.root) this.W.root.add(o);
    const h = (a: number, b: number) => waveH(a, b + this.flow, this.t, this.amp);
    const y = h(x, z), dz = 2.5, dx = 1.5;
    o.position.set(x, y + dy, z); o.scale.setScalar(1);
    const pitch = Math.atan2(h(x + Math.sin(ry) * dz, z + Math.cos(ry) * dz) - h(x - Math.sin(ry) * dz, z - Math.cos(ry) * dz), dz * 2);
    const roll = Math.atan2(h(x + Math.cos(ry) * dx, z - Math.sin(ry) * dx) - h(x - Math.cos(ry) * dx, z + Math.sin(ry) * dx), dx * 2);
    o.rotation.set(-pitch * tilt, ry, roll * tilt, "YXZ"); return o;
  }
  waterAt(x: number, z: number) { return waveH(x, z + this.flow, this.t, this.amp); }
  /** câmera por chaves (tempo local do plano), relativa a uma origem */
  keys(ks: Key[], o: V3 | THREE.Vector3 = [0, 0, 0]) {
    const O = Array.isArray(o) ? V(o[0], o[1], o[2]) : o;
    let i = 0; while (i < ks.length - 1 && this.k >= ks[i + 1].t) i++;
    const a = ks[i], b = ks[Math.min(i + 1, ks.length - 1)];
    let u = b.t > a.t ? (this.k - a.t) / (b.t - a.t) : 0; if (b.cut) u = 0; const w = sm(u);
    const L = (x: V3, y: V3) => V(lerp(x[0], y[0], w), lerp(x[1], y[1], w), lerp(x[2], y[2], w)).add(O);
    const look = L(a.l, b.l);
    this.cam = { pos: L(a.p, b.p), look, fov: lerp(a.f ?? 34, b.f ?? 34, w), roll: lerp(a.r ?? 0, b.r ?? 0, w), focus: look, blur: a.blur ?? 1 };
    return this.cam;
  }
  /** câmera fixa olhando um ponto (com leve deriva) */
  at(p: THREE.Vector3, l: THREE.Vector3, fov = 32, drift: V3 = [0, 0, 0]) {
    const u = sm(this.k / this.d);
    this.cam = { pos: p.clone().add(V(drift[0] * u, drift[1] * u, drift[2] * u)), look: l, fov, roll: 0, focus: l.clone(), blur: 1 };
    return this.cam;
  }
  head(c0: Char | string) { const c = this.ch(c0); c.root.updateMatrixWorld(true); return c.head.getWorldPosition(new THREE.Vector3()); }
  wp(o: THREE.Object3D, local: V3 = [0, 0, 0]) { o.updateMatrixWorld(true); return o.localToWorld(V(local[0], local[1], local[2])); }
  inst(m: THREE.InstancedMesh, n: number, fn: (i: number, p: THREE.Vector3, s: THREE.Vector3, q: THREE.Quaternion) => void) {
    const m4 = new THREE.Matrix4(), p = V(0, 0, 0), s = V(1, 1, 1), q = new THREE.Quaternion();
    m.count = n; for (let i = 0; i < n; i++) { p.set(0, 0, 0); s.set(1, 1, 1); q.identity(); fn(i, p, s, q); m4.compose(p, q, s); m.setMatrixAt(i, m4); }
    m.instanceMatrix.needsUpdate = true;
  }
  rope(m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, sag = 0.3, r = 0.03) {
    const mid = a.clone().add(b).multiplyScalar(0.5); mid.y -= sag;
    const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
    m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(curve, 24, r, 6, false); m.visible = true;
  }
}

export class MarWorld extends World {
  ctx = new Ctx(this);
  grade: "day" | "golden" = "day";
  exposure = 1;
  reset() {
    this.canoe.mast.rotation.set(0, 0, 0); this.canoe.mast.position.y = this.canoe.deckY;
    for (const s of [this.contract, this.letter, this.list]) for (const h of s.children) { h.position.set(0, 0, 0); h.rotation.set(0, 0, 0); }
    this.book.flip.visible = false; this.diary.flip.visible = false;
    for (const sh of [this.essex, this.endurance, this.pirate, ...this.car]) for (const m of sh.masts) m.rotation.set(0, 0, 0);
    for (const L of [...this.lamps]) L.distance = 10;
    this.quill.scale.setScalar(1);
    const pier = this.sets.BEACH.getObjectByName("pier");
    if (pier) pier.children.forEach((o) => { if (o.name === "win") ((o as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = 0; if (o.name === "banner" || o.name === "sale") o.visible = false; });
    for (const sp of this.smoke) (sp.material as THREE.MeshBasicMaterial).color.set("#ffffff");
    (this.puff.material as THREE.MeshBasicMaterial).color.set("#ffffff");
    for (const sl of this.car[2].sails) sl.scale.set(1, 1, 1);
  }
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene): CamOut {
    const t = f / FPS;
    let si = 0; while (si < SHOTS.length - 1 && t >= SHOTS[si + 1].a) si++;
    const sh = SHOTS[si], b = si < SHOTS.length - 1 ? SHOTS[si + 1].a : TOTAL / FPS;
    const c = this.ctx;
    c.t = t; c.f = f; c.k = t - sh.a; c.d = b - sh.a; c.cam = null; c.posed.clear(); c.noShadow.clear();
    const o = sh.o ?? {};
    const indoor = ["under", "underNight", "deep", "cabin", "boiler", "home", "ice", "polar"].includes(sh.look);
    c.sea = o.sea ?? !indoor; c.amp = o.amp ?? 0.25; c.flow = o.flow ?? 0; c.shadowR = o.shadowR ?? 12;
    c.cfg = o.mix ? mixCfg(LOOKS[sh.look], LOOKS[o.mix[0]], o.mix[1]) : LOOKS[sh.look];
    // tudo escondido; bonecos voltam pra raiz
    for (const p of this.props) p.visible = false;
    for (const p of this.props) if (p.parent !== this.root) this.root.add(p);
    for (const ch of Object.values(this.C)) { ch.root.visible = false; if (ch.root.parent !== this.root) this.root.add(ch.root); ch.root.scale.setScalar(ch.look.scale ?? 1); ch.armR.root.visible = true; }
    this.reset();
    for (const s of Object.values(this.sets)) s.visible = false;
    this.fish.count = 0; this.bubbles.count = 0; this.snow.count = 0; this.petals.count = 0; this.sparks.count = 0; this.drips.count = 0;
    for (const L of this.lamps) L.intensity = 0; for (const S of this.spots) S.intensity = 0;
    this.exposure = 1;
    sh.fn(c);
    const nightish = ["night", "moon", "sunset", "dawn"].includes(sh.look);
    for (const s of [this.essex, this.whaler2, this.endurance, this.pirate, ...this.car]) for (const l of s.lanterns) l.visible = nightish;
    (this.surf.material as THREE.MeshBasicMaterial).color.set(sh.look === "underNight" ? "#1c3466" : "#7fd8e8");
    for (const r of this.rays) (r.material as THREE.MeshBasicMaterial).opacity = sh.look === "underNight" ? 0.3 : 1;
    // bonecos visíveis sem pose: parados
    for (const ch of Object.values(this.C)) if (ch.root.visible && !c.posed.has(ch)) c.pose(ch);
    // conjunto da região da câmera
    const cm = c.cam!;
    const rx = cm.look.x;
    for (const [name, g] of Object.entries(this.sets)) { const x0 = (R as Record<string, number>)[name]; g.visible = Math.abs(rx - x0) < 1200 && (name !== "BEACH" || Math.abs(rx - x0) < 900); }
    // mar
    const L = c.cfg;
    this.ocean.visible = c.sea;
    const lightCol = new THREE.Color(L.hor);
    if (c.sea) this.ocean.update(cm.pos.x, cm.pos.z, t, c.amp, c.flow, L.sea[0], L.sea[1], lightCol);
    // sombras de contato
    this.root.updateMatrixWorld(true);
    for (const [ch, s] of this.shadows) {
      s.visible = ch.root.visible && !c.noShadow.has(ch);
      if (!s.visible) continue;
      const p = ch.root.getWorldPosition(new THREE.Vector3());
      s.position.set(p.x, p.y + 0.025, p.z + 0.02);
      const sc = (ch.look.belly ? 0.95 : 0.8) * (ch.look.scale ?? 1);
      s.scale.set(sc, 1, sc * 0.8);
    }
    // câmera
    cam.position.copy(cm.pos); cam.up.set(0, 1, 0); cam.lookAt(cm.look); cam.rotateZ(cm.roll);
    cam.fov = cm.fov; cam.near = 0.05; cam.far = 6000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    // sprites sempre de frente
    const q = cam.quaternion;
    this.root.traverseVisible((ob) => { if (ob.userData.billboard) { ob.quaternion.copy(q); if (ob.parent && ob.parent !== this.root) { const pq = ob.parent.getWorldQuaternion(new THREE.Quaternion()); ob.quaternion.premultiply(pq.invert()); } } });
    // céu e luz
    (skyMat.uniforms.top.value as THREE.Color).set(L.top); (skyMat.uniforms.hor.value as THREE.Color).set(L.hor);
    skyMat.uniforms.stars.value = L.stars; skyMat.uniforms.sunAmt.value = L.sunAmt; skyMat.uniforms.moon.value = L.moon;
    const sunDir = V(...L.sunDir).normalize();
    (skyMat.uniforms.sunDir.value as THREE.Vector3).copy(sunDir); (skyMat.uniforms.sunCol.value as THREE.Color).set(L.sun[0]);
    (skyMat.uniforms.moonDir.value as THREE.Vector3).copy(sunDir);
    this.sky.position.copy(cam.position);
    this.hemi.color.set(L.hemi[0]); this.hemi.groundColor.set(L.hemi[1]); this.hemi.intensity = L.hemi[2];
    this.sun.color.set(L.sun[0]); this.sun.intensity = L.sun[1];
    const focus = cm.focus.clone();
    this.sun.position.copy(focus).addScaledVector(sunDir, 120); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; const Rr = c.shadowR;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 260; sc.updateProjectionMatrix();
    const away = focus.clone().sub(cam.position); away.y = 0; if (away.lengthSq() < 1e-6) away.set(0, 0, -1); away.normalize();
    this.rim.color.set(L.rim[0]); this.rim.intensity = L.rim[1];
    this.rim.position.copy(focus).addScaledVector(away, 30).add(V(0, 16, 0)); this.rim.target.position.copy(focus);
    this.fog.color.set(L.fog[0]); this.fog.near = L.fog[1]; this.fog.far = L.fog[2];
    scene.fog = this.fog; scene.background = null;
    this.grade = L.grade;
    return cm;
  }
}
export { OVERLAY };
