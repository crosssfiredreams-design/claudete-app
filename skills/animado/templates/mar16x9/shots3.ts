// Planos 4:50–7:25 — Barba Negra, Nantucket e Abigail, o Essex e o Titanic.
import * as THREE from "three";
import type { Ctx, Shot } from "./scene";
import { R, sandH, underH, nantH } from "./world";
import { V, lerp, sm, eo, seg01, clamp01 } from "./util";
import { S, walkPh } from "./shots1";
import { onDeck, FLOOR, floorY, smokeAt, sitStool, cabinLight, flat } from "./shots2";
import * as P from "./props";

const B = R.BEACH, U = R.UNDER, CA = R.CABIN, N = R.NANT;
const nh = (x: number, z: number) => nantH(x, z);
/** em pé numa rua de Nantucket (x,z do conjunto) */
const street = (c: Ctx, k: string, x: number, z: number, ry: number, p = {}) => { const ch = c.put(k, N + x, nh(x, z), z, ry); c.pose(ch, p); return ch; };
/** sentado num banco do bote */
const inBoat = (c: Ctx, b: P.Boat, k: string, x: number, z: number, ry: number, p = {}) => { const ch = c.put(k, x, -0.17, z, ry, b.g); c.pose(ch, { sit: 1, ...p }); c.noShadow.add(ch); return ch; };
/** boiando no mar (água no peito) */
const swim = (c: Ctx, k: string, x: number, z: number, ry: number, p = {}) => { const y = c.waterAt(x, z); const ch = c.put(k, x, y - 1.02, z, ry); c.pose(ch, { armL: 0.9, armR: 0.9, ...p }); c.noShadow.add(ch); return ch; };
const chain = (c: Ctx, a: THREE.Vector3, b: THREE.Vector3) => { const W = c.W; W.chainM.visible = true; W.chainM.position.copy(a); W.chainM.lookAt(b); W.chainM.scale.set(1, 1, a.distanceTo(b) / 1.26); };

export const SHOTS3: Shot[] = [
  // 59 — 1718: o navio do Barba Negra; pavios acesos na barba
  S(289.58, "sunset", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const Bb = onDeck(c, sh, "barba", 0.3, 1.2, 0.25, { face: c.t > 296 ? "angry" : "smirk", armL: 0.4, armR: 0.5, fwdR: 0.4 });
    const Y = onDeck(c, sh, "y2", -0.75, 0.4, 0.55, { face: "worried", tilt: -0.15 });
    const h = c.head(Bb), chin = h.clone().add(V(0, -0.32, 0.1));
    c.inst(W.sparks, 40, (i, p) => { const u = (c.t * 1.3 + i * 0.07) % 1; p.set(chin.x + Math.sin(i * 2.3) * 0.25, chin.y - 0.1 + u * 0.4 + Math.sin(i) * 0.08, chin.z + Math.cos(i * 1.7) * 0.18 + 0.1); });
    W.smoke.forEach((s, i) => { if (i > 7) return; const u = (c.t * 0.35 + i * 0.13) % 1; s.visible = true; s.position.set(chin.x + Math.sin(i * 1.9) * 0.3 + u * 0.4, chin.y + u * 1.6, chin.z + Math.cos(i) * 0.3); s.scale.setScalar(0.4 + u * 1.2); (s.material as THREE.MeshBasicMaterial).opacity = 0.7 * (1 - u); });
    W.lamps[1].intensity = 3 + Math.sin(c.t * 23) * 0.8; W.lamps[1].color.set("#ff9a40"); W.lamps[1].distance = 4; W.lamps[1].position.copy(chin).add(V(0, 0, 0.35));
    if (c.t < 294.5) c.at(h.clone().add(V(0.4, -0.75, 2.6)), h.clone().add(V(-0.35, -0.25, 0)), 32, [0.2, 0.1, -0.3]);
    else { const m = c.head(Y).add(h).multiplyScalar(0.5); c.at(m.clone().add(V(0.3, -0.4, 3.2)), m.clone().add(V(0, -0.25, 0)), 32); }
    c.cfg = { ...c.cfg, sunDir: [-0.5, 0.1, 1] };
  }, { amp: 0.35 }),
  // 60 — jogado no mar com uma bala de canhão amarrada no pé
  S(299.74, "sunset", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.3);
    const fall = seg01(c.t, 301.6, 302.6);
    const x = lerp(2.35, 5.0, fall), y = sh.deckY + 0.7 - fall * fall * 3.2;
    const Y = onDeck(c, sh, "y2", x, 0.3, Math.PI / 2, { face: "shock", armL: 1.6 + fall, armR: 1.6 + fall, walk: fall > 0 ? c.t * 3 : undefined }, y - sh.deckY);
    onDeck(c, sh, "pir0", 1.5, 0.0, Math.PI / 2, { face: "laugh", fwdL: fall > 0 ? 0.3 : 1.5, fwdR: fall > 0 ? 0.3 : 1.5 });
    onDeck(c, sh, "barba", 0.6, 1.4, Math.PI / 2 + 0.3, { face: "smirk" });
    Y.root.updateMatrixWorld(true); const ank = Y.legR.tip.getWorldPosition(V(0, 0, 0));
    const bp = ank.clone().add(V(0, -0.55, 0)); c.show(W.ball, bp.x, bp.y - 0.22, bp.z); chain(c, ank, bp);
    if (fall >= 1) { Y.root.visible = false; W.ball.visible = false; W.chainM.visible = false; }
    const sp = W.splash; if (c.t > 302.5) { c.show(sp, ...c.wp(sh.g, [5.0, 0, 0.3]).toArray() as [number, number, number]); sp.children.forEach((d, i) => { const v = clamp01((c.t - 302.5) / 1.2); const a = i * 0.45; d.position.set(Math.cos(a) * v * 1.2, Math.sin(v * Math.PI) * (1.2 + (i % 4) * 0.4), Math.sin(a) * v * 1.2); d.scale.setScalar(1.8 * (1 - v)); }); }
    c.keys([{ t: 0, p: [-1.8, 3.9, -2.2], l: [3.0, 2.6, 0.6], f: 36 }, { t: c.d, p: [-1.4, 4.4, -2.6], l: [4.0, 1.4, 0.6], f: 36 }], [sh.g.position.x, 0, sh.g.position.z]);
  }, { amp: 0.3 }),
  // 61 — você caminha pelo fundo do mar
  S(304.72, "under", (c) => {
    const W = c.W, z = -3 + c.k * 1.0;
    const Y = c.put("y2", U - 6, underH(-6, z), z, 0); c.pose(Y, { face: "neutral", walk: walkPh(c.k, 0.9), stride: 0.8, armL: 0.5, armR: 0.5 });
    Y.root.updateMatrixWorld(true); const ank = Y.legR.tip.getWorldPosition(V(0, 0, 0));
    const bp = V(U - 6 + 0.1, underH(-6, z - 1.1) + 0.22, z - 1.1); c.show(W.ball, bp.x, bp.y - 0.22, bp.z); chain(c, ank, bp);
    c.inst(W.fish, 16, (i, p, s, q) => { const a = c.t * 0.9 + i * 0.4; p.set(U - 6 + Math.cos(a) * 2.5, 1.6 + (i % 4) * 0.3, z + Math.sin(a) * 2.5); q.setFromEuler(new THREE.Euler(0, -a, 0)); });
    c.at(V(U - 4.0, 1.4, z + 3.0), V(U - 6, underH(-6, z) + 0.9, z), 34, [0, 0, 0.5]);
  }),
  // 62 — chega na praia: homem livre. E molhado.
  S(308.11, "tropic", (c) => {
    const W = c.W, z = lerp(-7, -1.6, seg01(c.k, 0, 2.1)), shake = c.t > 310.3 && c.t < 311.4;
    const Y = c.put("y2", B - 4, sandH(-4, z), z, 0); c.pose(Y, { face: shake ? "dizzy" : c.t > 309.6 ? "grin" : "neutral", walk: c.k < 2.1 ? walkPh(c.k * 2.6) : undefined, tilt: shake ? Math.sin(c.t * 40) * 0.25 : 0, armL: shake ? 0.6 : 0.3, armR: shake ? 0.6 : 0.3 });
    if (shake) Y.root.rotation.y = Math.sin(c.t * 38) * 0.3;
    if (z > -4) c.noShadow.delete(Y); else c.noShadow.add(Y);
    Y.root.updateMatrixWorld(true); const ank = Y.legR.tip.getWorldPosition(V(0, 0, 0));
    const bp = V(B - 4.1, sandH(-4.1, z - 1.0) + 0.22, z - 1.0); c.show(W.ball, bp.x, bp.y - 0.22, bp.z); chain(c, ank, bp);
    const hp = c.head(Y);
    c.inst(W.drips, shake ? 60 : 24, (i, p) => { const u = (c.t * (shake ? 2.2 : 1.1) + i * 0.037) % 1; const a = i * 2.39; const r = shake ? 0.2 + u * 1.2 : 0.22; p.set(hp.x + Math.cos(a) * r, hp.y - (shake ? -0.2 + u * 0.8 : 0.2 + u * 1.3), hp.z + Math.sin(a) * r); });
    c.keys([{ t: 0, p: [-2.6, 1.3, 2.8], l: [-4, 1.0, -3], f: 34 }, { t: c.d, p: [-2.9, 1.35, 2.2], l: [-4, 1.15, -1.6], f: 30 }], [B, 0, 0]);
  }, { amp: 0.18 }),
  // 63 — 1819: Nantucket, a capital mundial da caça às baleias
  S(311.81, "day", (c) => {
    const W = c.W; c.float(W.essex.g, N - 22, -14, Math.PI / 2, 0, 0.3); c.float(W.whaler2.g, N - 2, -18, Math.PI / 2 + 0.1, 0, 0.3);
    [["s0", -12, 2], ["s2", -4, 12], ["p3", 6, 15]].forEach(([k, x, z], i) => { const ch = street(c, k as string, x as number, z as number, i, { walk: c.t * 0.9 + i, face: "smile" }); ch.root.position.x += Math.sin(i) * c.k * 0.5; });
    c.keys([{ t: 0, p: [34, 22, -46], l: [-4, 4, 12], f: 36 }, { t: c.d, p: [18, 26, -52], l: [-6, 5, 14], f: 36 }], [N, 0, 0]); c.shadowR = 50;
  }, { amp: 0.2 }),
  // 64 — ali você conhece Abigail; ela ri do seu sotaque
  S(319.81, "day", (c) => {
    const talkY = c.t < 323.0;
    const Y = street(c, "y3", -0.35, 17.6, Math.PI / 2 + 0.5, { face: talkY ? "talk" : "smile", mouth: talkY ? c.talk() : 0, fwdR: talkY ? 0.6 + Math.sin(c.t * 4) * 0.2 : 0, elbowR: 1.0 });
    const A = street(c, "abi", 0.45, 17.7, -Math.PI / 2 - 0.5, { face: c.t > 322.2 ? "laugh" : "smile", fwdL: c.t > 322.2 ? 1.3 : 0, elbowL: 1.8, lean: c.t > 322.2 ? 0.1 * Math.sin(c.t * 9) : 0 });
    const m = c.head(Y).add(c.head(A)).multiplyScalar(0.5);
    c.at(m.clone().add(V(0.1, -0.1, -2.7)), m.clone().add(V(0, -0.2, 0)), 30, [0, 0, 0.3]);
  }, { amp: 0.2 }),
  // 65 — vocês casam
  S(326.49, "day", (c) => {
    const W = c.W;
    const Y = street(c, "y3", 29.65, 18.6, Math.PI, { face: "grin", armR: 0.25 });
    const A = street(c, "abi", 30.35, 18.6, Math.PI, { face: "laugh", armL: 0.25 });
    c.inst(W.petals, 120, (i, p, s, q) => { const u = (c.t * 0.25 + i * 0.0083) % 1; p.set(N + 30 + Math.sin(i * 3.7) * 1.6, nh(30, 18) + 3.2 - u * 3.2, 18.0 + Math.cos(i * 2.1) * 1.2); q.setFromEuler(new THREE.Euler(c.t * 3 + i, i, 0)); });
    void Y; void A;
    c.keys([{ t: 0, p: [30, 5.2, 14.8], l: [30, 4.6, 18.8], f: 34 }, { t: c.d, p: [30, 5.1, 15.3], l: [30, 4.6, 18.8], f: 34 }], [N, 0, 0]);
  }, { amp: 0.2 }),
  // 66 — o truque: cinza no cabelo antes de sair com ela
  S(327.7, "day", (c) => {
    const W = c.W, x0 = -7;
    const dip = c.t > 328.2 && c.t < 330.6, hair = c.t >= 330.6 && c.t < 331.9, gray = c.t >= 331.6, out = c.t > 333.0;
    const k = gray ? "y3g" : "y3";
    c.show(W.ashBucket, N + x0 + 0.35, nh(x0, 17.6), 17.6);
    const Y = street(c, k, x0 + 0.85, 17.9, Math.PI - 0.6, { face: hair ? "neutral" : gray ? "grin" : "smirk", lean: dip ? -0.7 : 0, fwdL: dip ? 1.0 : hair ? 2.7 : 0, fwdR: dip ? 1.0 : hair ? 2.7 : 0.2, elbowL: hair ? 2.3 : 0.3, elbowR: hair ? 2.3 : 0.3, blink: hair ? 1 : 0 });
    if (c.t > 331.5 && c.t < 332.3) { const h = c.head(Y); c.show(W.puff, h.x, h.y + 0.15, h.z, 0, 0.9); (W.puff.material as THREE.MeshBasicMaterial).color.set("#b8b8b8"); (W.puff.material as THREE.MeshBasicMaterial).opacity = 1 - (c.t - 331.5) / 0.8; }
    if (out) { const u = seg01(c.t, 333.0, 334.0); street(c, "abi", x0 - 0.15, lerp(18.6, 17.9, u), Math.PI - 0.3, { face: "smile", fwdR: 0.9, elbowR: 0.5, walk: u < 1 ? c.t * 1.6 : undefined }); }
    const h = c.head(Y);
    c.at(h.clone().add(V(0.0, -0.3, -2.6)), h.clone().add(V(-0.25, -0.45, 0)), 32, [0.2, 0, 0.2]);
  }, { amp: 0.2 }),
  // 67 — você embarca no baleeiro Essex
  S(335.06, "day", (c) => {
    const W = c.W, sh = W.essex; const u = sm(c.k / c.d);
    c.float(sh.g, N - 22 + u * 6, -16 - u * 10, Math.PI / 2 + u * 0.9, 0, 0.3);
    onDeck(c, sh, "y3g", 1.6, -1.0, -Math.PI / 2 - 0.4, { face: "grin", armR: 2.5 + Math.sin(c.t * 9) * 0.25 });
    onDeck(c, sh, "s1", 0.5, 2.0, -0.4, {}); onDeck(c, sh, "s3", -0.8, -2.5, 0.3, {});
    const A = c.put("abi", N - 14, 1.15, -4, Math.PI + 0.6); c.pose(A, { face: "sad", armR: 2.4 + Math.sin(c.t * 8) * 0.2 });
    c.keys([{ t: 0, p: [-13.2, 2.9, 1.5], l: [-20, 3, -16], f: 32 }, { t: c.d, p: [-13.5, 3.0, 1.0], l: [-17, 3, -24], f: 32 }], [N, 0, 0]);
  }, { amp: 0.2 }),
  // 68 — 20 de novembro de 1820, no meio do Pacífico
  S(337.6, "day", (c) => {
    const W = c.W, sh = W.essex; c.flow = c.t * 2; c.float(sh.g, 0, 0, 0, 0, 0.5);
    onDeck(c, sh, "y3g", 1.0, 2.5, 0.3, {}); onDeck(c, sh, "s1", -0.8, 0.4, 0, {}); onDeck(c, sh, "s3", 0.4, -3.0, 0, {});
    c.keys([{ t: 0, p: [-40, 8, 30], l: [0, 6, 0], f: 34 }, { t: c.d, p: [-34, 7, 38], l: [0, 6, 0], f: 34 }]); c.shadowR = 25;
  }, { amp: 0.35 }),
  // 69 — um cachalote enorme vem na direção do navio
  S(340.62, "day", (c) => {
    const W = c.W, sh = W.essex; c.float(sh.g, 0, 0, 0, 0, 0.5);
    const z = lerp(90, 26, c.k / c.d);
    c.show(W.whale, 1.0, -0.9 + Math.sin(c.t * 2) * 0.25, z, Math.PI, 1); const fl = W.whale.getObjectByName("fluke")!; fl.rotation.x = Math.sin(c.t * 4) * 0.4;
    onDeck(c, sh, "y3g", 0.4, 7.2, 0, { face: c.t > 342.5 ? "shock" : "neutral", fwdR: c.t > 342.5 ? 1.6 : 0 }, 0.9);
    const sp = W.splash; c.show(sp, 1.0, 0, z + 12); sp.children.forEach((d, i) => { const v = ((c.t * 0.8 + i * 0.07) % 1); d.position.set((i % 3 - 1) * 0.4, 2.2 + v * 3.5, (i % 2) * 0.4); d.scale.setScalar(0.6 * (1 - v)); });
    c.keys([{ t: 0, p: [14, 1.6, 52], l: [1, 0.5, z], f: 36 }, { t: c.d, p: [12, 2.0, 46], l: [1, 1.5, 20], f: 36 }]);
  }, { amp: 0.35 }),
  // 70 — bate uma vez; bate de novo
  S(344.7, "day", (c) => {
    const W = c.W, sh = W.essex; c.float(sh.g, 0, 0, 0, 0, 0.5);
    const hit = (t0: number) => Math.exp(-Math.max(0, c.t - t0) * 4) * (c.t > t0 ? 1 : 0);
    const j = hit(344.85) + hit(345.98);
    sh.g.rotation.z += Math.sin(c.t * 30) * 0.06 * j; sh.g.position.x += Math.sin(c.t * 25) * 0.15 * j;
    c.show(W.whale, 1.0, -1.6, lerp(18, 15, seg01(c.t, 344.5, 345.0)) + (c.t > 345.2 && c.t < 345.9 ? 3 : 0), Math.PI, 1);
    onDeck(c, sh, "y3g", 0.3, 4.0, 0, { face: "shock", armL: 1.0 + j, armR: 1.0 + j, lean: j * 0.3 });
    onDeck(c, sh, "s1", -0.9, 2.4, 0.4, { face: "yell", mouth: 0.8, armL: 1.4, armR: 1.4, lean: j * 0.4 });
    const sp = W.splash; c.show(sp, 0.5, 0.5, 11.8); sp.children.forEach((d, i) => { const v = clamp01((c.t - (c.t > 345.98 ? 345.98 : 344.85)) / 0.9); const a = i * 0.45; d.position.set(Math.cos(a) * v * 2, Math.sin(v * Math.PI) * (2 + (i % 4)), Math.sin(a) * v); d.scale.setScalar(1.6 * (1 - v)); });
    c.keys([{ t: 0, p: [-9, 3.5, 16], l: [0, 2.5, 6], f: 36 }, { t: c.d, p: [-9.5, 3.6, 15.5], l: [0, 2.5, 6], f: 36 }]);
    if (c.cam) c.cam.pos.add(V(Math.sin(c.t * 41) * 0.08 * j, Math.sin(c.t * 37) * 0.08 * j, 0));
  }, { amp: 0.35 }),
  // 71 — o Essex afunda em minutos
  S(347.26, "day", (c) => {
    const W = c.W, sh = W.essex, u = sm(c.k / c.d);
    c.float(sh.g, 0, 0, 0, -u * 5.5, 0.4); sh.g.rotation.x += u * 0.45;
    c.keys([{ t: 0, p: [-30, 5, 26], l: [0, 3, 0], f: 34 }, { t: c.d, p: [-28, 4.5, 24], l: [0, 1.5, 0], f: 34 }]); c.shadowR = 25;
  }, { amp: 0.35 }),
  // 72 — vinte homens em três botes; 90 dias à deriva
  S(349.75, "bright", (c) => {
    const W = c.W; const bs = W.whaleboats;
    const pos: [number, number, number][] = [[0, 0, 0.3], [-8, -6, -0.6], [7, -10, 1.2]];
    bs.forEach((b, i) => c.float(b.g, pos[i][0], pos[i][1], pos[i][2]));
    inBoat(c, bs[0], "y3g", 0.0, 1.5, Math.PI - 0.7, { face: "neutral" }); inBoat(c, bs[0], "s0", 0.0, 0.0, Math.PI - 0.7, { face: "sad", nod: 0.4 }); inBoat(c, bs[0], "s2", 0.0, -1.5, 0.7, { face: "sad", nod: 0.3 });
    inBoat(c, bs[1], "s1", 0, 0, 0, { face: "sad", nod: 0.4 }); inBoat(c, bs[1], "s3", 0, 1.5, Math.PI, { face: "sad" });
    inBoat(c, bs[2], "s4", 0, 0, 0, { face: "sad", nod: 0.4 }); inBoat(c, bs[2], "medico", 0, -1.5, 0, { face: "sad" });
    if (c.t < 354.96) c.keys([{ t: 0, p: [10, 36, 30], l: [0, 0, -4], f: 38 }, { t: 5.2, p: [6, 40, 24], l: [0, 0, -4], f: 38 }]);
    else c.keys([{ t: 5.21, p: [3.6, 1.6, 0.8], l: [0, 0.8, 0], f: 34, cut: true }, { t: c.d, p: [3.3, 1.5, 0.4], l: [0, 0.8, 0], f: 34 }]);
    c.cam!.blur = 0; c.shadowR = c.t < 354.96 ? 25 : 8;
  }, { amp: 0.3 }),
  // 73 — você dá a sua parte pros outros; todos os dias
  S(358.66, "bright", (c) => {
    const W = c.W, b = W.whaleboats[0]; c.float(b.g, 0, 0, 0.3);
    const give = ((c.k % 2.4) / 2.4);
    const Y = inBoat(c, b, "y3g", 0.0, 1.5, Math.PI, { face: "smile", fwdR: 0.6 + give * 0.7, elbowR: 0.4 }); Y.hold.add(W.cup); W.cup.visible = true; W.cup.position.set(0, -0.04, 0.03);
    inBoat(c, b, "s0", 0.0, 0.0, -0.6, { face: "sad", fwdR: 0.4 + give * 0.6, nod: 0.3 });
    inBoat(c, b, "s2", 0.0, -1.5, 0, { face: "sad", nod: 0.4, blink: 1 });
    if (c.k > 3.5) { const ph = (c.k - 3.5) * 1.8, day = 0.5 + 0.5 * Math.cos(ph * Math.PI * 2); c.cfg = { ...c.cfg, sun: [c.cfg.sun[0], 0.6 + 2.4 * day], hemi: [c.cfg.hemi[0], c.cfg.hemi[1], 0.35 + 0.55 * day], top: day > 0.4 ? c.cfg.top : "#14203a", hor: day > 0.4 ? c.cfg.hor : "#3a4a6a", stars: day > 0.4 ? 0 : 1 }; }
    c.keys([{ t: 0, p: [-1.9, 1.35, -0.6], l: [0, 0.95, 0.8], f: 34 }, { t: c.d, p: [-1.7, 1.3, -0.3], l: [0, 0.95, 0.8], f: 32 }], [b.g.position.x, b.g.position.y, b.g.position.z]);
  }, { amp: 0.25 }),
  // 74 — Herman Melville transforma essa história num livro: Moby Dick
  S(365.68, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.6, -0.1, "#1a2440");
    if (c.t < 370.81) {
      const M = sitStool(c, "melville", 0, -0.9, 0, { face: "neutral", fwdR: 1.15, elbowR: 1.0, fwdL: 0.9, elbowL: 1.2, nod: 0.35 }); M.hold.add(W.quill); W.quill.visible = true; W.quill.position.set(0, 0, 0.04); W.quill.rotation.set(0.5 + Math.sin(c.t * 9) * 0.1, 0, 0);
      c.show(W.book.g, CA, 0.82, -0.28, 0, 1); W.book.setPages(P.pageTex(["Chamai-me..."], { size: 40 }), P.pageTex(["", "a baleia branca"], { size: 36 }));
      const h = c.head(M); c.at(h.clone().add(V(0.9, -0.15, 1.9)), h.clone().add(V(0, -0.25, 0)), 32, [-0.2, 0, -0.2]);
    } else {
      c.show(W.mobyBook, CA, 0.82, -0.1, 0.2, 1);
      c.keys([{ t: 5.13, p: [0.05, 1.25, 0.25], l: [0, 0.86, -0.1], f: 30 }, { t: c.d, p: [0.05, 1.15, 0.15], l: [0, 0.86, -0.1], f: 30 }], [CA, 0, 0]);
    }
  }),
  // 75 — Abigail no telhado; as casas tinham uma varandinha pra olhar o mar
  S(371.89, "day", (c) => {
    const W = c.W, hx = -15.5, hz = 24.5, top = nh(hx, hz) + 7.87;
    const A = c.put("abi", N + hx + 0.3, top, hz - 0.4, Math.PI - 0.2); c.pose(A, { face: "neutral", fwdR: 2.45, elbowR: 1.75, armR: 0.2 });
    c.float(W.essex.g, N - 12, lerp(-70, -40, c.k / c.d), -0.2, 0, 0.3);
    if (c.t < 376.57) { const h = c.head(A); c.at(h.clone().add(V(0.9, 0.3, 2.4)), h.clone().add(V(-0.3, -0.6, -6)), 34, [0.2, 0, 0.2]); }
    else c.keys([{ t: 4.68, p: [-40, 18, -6], l: [-14, 9, 26], f: 36, cut: true }, { t: c.d, p: [-36, 22, -10], l: [-12, 9, 26], f: 36 }], [N, 0, 0]);
    c.shadowR = c.t < 376.57 ? 10 : 40;
  }, { amp: 0.2 }),
  // 76 — ela te vê de longe e desce a escada correndo
  S(382.38, "day", (c) => {
    const hx = -15.5, hz = 24.5;
    if (c.t < 383.9) {
      const A = c.put("abi", N + hx + 0.3, nh(hx, hz) + 7.87, hz - 0.4, Math.PI - 0.2); c.pose(A, { face: c.t > 382.9 ? "cheer" : "shock", armL: c.t > 382.9 ? 2.5 : 0.3, armR: c.t > 382.9 ? 2.5 : 0.3 });
      const h = c.head(A); c.at(h.clone().add(V(-0.3, -0.1, -2.0)), h.clone().add(V(0, -0.2, 0)), 32);
    } else {
      const u = seg01(c.t, 383.9, 385.1);
      street(c, "abi", hx + 0.3, lerp(20.6, 18.3, u), Math.PI, { face: "cheer", walk: u < 1 ? c.t * 2.5 : undefined, stride: 1.3, fwdL: u >= 1 ? 1.4 : 0.6, fwdR: u >= 1 ? 1.4 : 0.6 });
      street(c, "y3g", hx + 0.3, 17.6, 0, { face: "grin", fwdL: 1.2, fwdR: 1.2, elbowL: 0.3, elbowR: 0.3 });
      c.keys([{ t: 1.52, p: [-12.2, 5.0, 17.4], l: [-15.2, 4.6, 18.4], f: 34 }, { t: c.d, p: [-12.4, 5.0, 17.8], l: [-15.2, 4.6, 18.2], f: 32 }], [N, 0, 0]);
    }
  }, { amp: 0.2 }),
  // 77 — os anos passam; você sempre volta, e ela sempre está lá em cima
  S(385.55, "gray", (c) => {
    const W = c.W, hx = -15.5, hz = 24.5, top = nh(hx, hz) + 7.87, winter = c.t < 387.8;
    if (!winter) c.cfg = { ...c.cfg, top: "#3a86d6", hor: "#c4e2f4", sun: ["#fff2dc", 3.0], sunAmt: 1 };
    const A = c.put("abi", N + hx + 0.3, top, hz - 0.4, Math.PI - 0.2); c.pose(A, { face: winter ? "worried" : "cheer", fwdR: winter ? 2.45 : 0, armR: winter ? 0.2 : 2.5 + Math.sin(c.t * 9) * 0.2, elbowR: winter ? 1.75 : 0.3 });
    if (winter) c.inst(W.snow, 500, (i, p) => { const u = (c.t * 0.15 + i * 0.002) % 1; p.set(N + hx - 10 + ((i * 7.3) % 20), top + 6 - u * 9, hz - 12 + ((i * 3.1) % 18)); });
    else street(c, "y3g", hx + 1.2, 17.0 - (389.9 - c.t) * 1.2, Math.PI, { face: "grin", walk: c.t * 1.6, armR: 2.2 });
    c.keys([{ t: 0, p: [-11.5, 13.2, 17.5], l: [-15.2, 11.4, 24.1], f: 34 }, { t: c.d, p: [-12.0, 13.0, 17.0], l: [-15.2, 11.4, 24.1], f: 34 }], [N, 0, 0]);
  }, { amp: 0.2 }),
  // 78 — ela tem oitenta e dois anos, e você segura a mão dela com a cara de vinte e cinco
  S(390.04, "sunset", (c) => {
    const hx = 1.5, hz = 24.5, y = nh(hx, hz);
    const Y = c.put("y3g", N + 3.25, y + 0.5 - 0.6, 20.95, Math.PI); c.pose(Y, { sit: 1, face: c.t > 393 ? "sad" : "smile", fwdL: 0.55, armL: -0.05, elbowL: 0.2, tilt: -0.1 });
    const A = c.put("abiOld", N + 3.75, y + 0.5 - 0.6 * 0.92, 20.95, Math.PI); c.pose(A, { sit: 1, face: "smile", fwdR: 0.55, armR: -0.05, elbowR: 0.2, tilt: 0.15, nod: 0.1, lean: -0.08 });
    c.noShadow.add(Y); c.noShadow.add(A);
    c.keys([{ t: 0, p: [3.5, y + 1.4, 17.4], l: [3.5, y + 0.95, 21], f: 32 }, { t: c.d, p: [3.5, y + 1.25, 18.4], l: [3.5, y + 0.95, 21], f: 30 }], [N, 0, 0]);
    c.cfg = { ...c.cfg, sunDir: [-0.4, 0.15, -1] };
  }, { amp: 0.2 }),
  // 79 — Lisboa, Salvador, Yokohama: no diário, cada uma ganha uma página
  S(396.11, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.6, 0.1, "#ff9a5a");
    const i = c.t < 400.26 ? Math.min(2, Math.floor((c.t - 396.11) / 1.4)) : 2;
    const names = [["Lisboa", "Inês"], ["Salvador", "Joana"], ["Yokohama", "Aiko"]];
    const D = W.diary; c.show(D.g, CA, 0.82, -0.1, 0, 1.4);
    D.setPages(LOVE[i][0], LOVE[i][1]);
    const fl = ((c.t - 396.11) % 1.4) / 1.4; if (c.t < 399.6 && fl > 0.7) { D.flip.visible = true; D.flip.rotation.set(-Math.PI / 2, -(fl - 0.7) / 0.3 * Math.PI, 0); (D.flip.material as THREE.MeshToonMaterial).map = null; }
    void names;
    c.keys([{ t: 0, p: [0.0, 1.62, 0.25], l: [0, 0.84, -0.1], f: 30 }, { t: c.d, p: [0.0, 1.5, 0.2], l: [0, 0.84, -0.1], f: 30 }], [CA, 0, 0]);
  }),
  // 80 — você para de contar quando o diário passa de dez mil páginas
  S(403.43, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.6, 0.1, "#ff9a5a");
    const st = W.diaries; c.show(st, CA - 2.3, 0, -1.4, 0, 1); st.children.forEach((b, i) => (b.visible = i < 33));
    const Y = c.put("y3g", CA - 1.5, 0, -0.9, 0.1); c.pose(Y, { face: "shock", nod: -0.55, fwdR: 2.6, elbowR: 2.4, armR: 0.4 });
    c.keys([{ t: 0, p: [-0.6, 0.8, 1.8], l: [-1.9, 1.3, -1.2], f: 40 }, { t: c.d, p: [-0.7, 0.7, 1.7], l: [-2.0, 1.9, -1.3], f: 42 }], [CA, 0, 0]);
  }),
  // 81 — 1912: o navio mais famoso do mundo, o Titanic (e você é foguista)
  S(407.64, "night", (c) => {
    const W = c.W;
    if (c.t < 410.5) {
      c.flow = c.t * 4; c.float(W.titanic, 0, 0, 0, 0, 0.1);
      c.keys([{ t: 0, p: [70, 8, 60], l: [0, 8, 0], f: 34 }, { t: 2.86, p: [62, 7, 70], l: [0, 8, 4], f: 34 }]); c.shadowR = 50;
    } else {
      const sw = Math.sin(c.t * 4.2);
      const Y = c.put("y4", R.BOILER - 0.4, 0, -0.2, -0.55); c.pose(Y, { face: "proud", fwdR: 1.0 + sw * 0.5, fwdL: 1.0 + sw * 0.5, elbowR: 0.6, elbowL: 0.6, lean: -0.15 - sw * 0.15 });
      Y.hold.add(W.shovel); W.shovel.visible = true; W.shovel.position.set(0, 0, 0); W.shovel.rotation.set(1.2, 0, 0);
      W.lamps[0].intensity = 9 + Math.sin(c.t * 17) * 1.5; W.lamps[0].color.set("#ff8a2a"); W.lamps[0].distance = 9; W.lamps[0].position.set(R.BOILER, 1.1, 0.4);
      W.lamps[1].intensity = 4; W.lamps[1].color.set("#ff9a3a"); W.lamps[1].position.set(R.BOILER - 2.6, 1.1, 0.4);
      const h = c.head(Y); c.at(h.clone().add(V(-1.8, -0.2, 1.6)), h.clone().add(V(0.2, -0.35, 0.2)), 34);
      c.sea = false; W.ocean.visible = false;
    }
  }, { amp: 0.3 }),
  // 82 — na noite de 14 de abril, o navio bate num iceberg
  S(413.6, "night", (c) => {
    const W = c.W; c.flow = c.t * 3; c.float(W.titanic, 0, 0, 0, 0, 0.1);
    const z = lerp(60, -20, c.k / c.d); c.show(W.berg, 16, -2, z, 0.6, 0.45);
    c.keys([{ t: 0, p: [-34, 16, 52], l: [8, 5, 18], f: 36 }, { t: c.d, p: [-30, 14, 46], l: [8, 5, 10], f: 36 }]); c.shadowR = 40;
  }, { amp: 0.25 }),
  // 83 — botes só pra metade; você dá o seu lugar
  S(417.15, "night", (c) => {
    const W = c.W, T = W.titanic; c.float(T, 0, 0, 0, 0, 0.05); const lb = W.lifeboats[0];
    c.show(lb.g, 5.6, 6.4, 26, 0, 1, T);
    const go = seg01(c.t, 420.8, 422.4);
    const Wm = c.put("woman", lerp(3.2, 5.6, go), lerp(6.0, 6.58, go), 26.6 - go * 0.6, Math.PI / 2 * go, T); c.pose(Wm, { face: go > 0.5 ? "smile" : "worried", walk: go > 0 && go < 1 ? c.t * 2 : undefined, sit: go >= 1 ? 1 : 0 }); if (go >= 1) Wm.root.position.y = 6.58 + 0.17 - 0.6 + 0.2;
    const Ch = c.put("child", lerp(3.4, 5.6, go), lerp(6.0, 6.58, go), 25.6 + go * 0.2, Math.PI / 2 * go, T); c.pose(Ch, { face: "worried", walk: go > 0 && go < 1 ? c.t * 2.5 : undefined });
    const Y = c.put("y4", 2.2, 6.0, 25.9, Math.PI / 2 + 0.3, T); c.pose(Y, { face: go > 0.2 ? "smile" : "neutral", armR: 1.2, fwdR: 0.6, elbowR: 0.2 });
    c.put("s3", 1.2, 6.0, 27.2, Math.PI / 2, T); c.pose("s3", { face: "worried" });
    W.lamps[0].intensity = 4; W.lamps[0].color.set("#ffd8a0"); W.lamps[0].position.copy(c.wp(T, [3, 8.5, 26]));
    const a = c.wp(T, [5.2, 7.7, 29.6]), l = c.wp(T, [2.6, 6.95, 26.0]);
    c.at(a, l, 36, [0, 0, -0.4]); c.shadowR = 8;
  }, { amp: 0.25 }),
  // 84 — a água está a dois graus abaixo de zero
  S(423.87, "night", (c) => {
    const W = c.W; const Y = swim(c, "y4", 0, 0, 0.3, { face: "neutral" });
    const p = c.wp(Y.root, [0, 1.02, 0]); c.show(W.belt, p.x, p.y, p.z); W.belt.rotation.set(Math.PI / 2, 0, 0);
    const h = c.head(Y);
    W.breath.forEach((b, i) => { const u = (c.t * 0.6 + i * 0.33) % 1; b.visible = true; b.position.set(h.x + 0.05, h.y - 0.05 + u * 0.3, h.z + 0.35 + u * 0.5); b.scale.setScalar(0.15 + u * 0.4); (b.material as THREE.MeshBasicMaterial).opacity = 0.6 * (1 - u); });
    c.inst(W.snow, 120, (i, q) => { q.set(Math.sin(i * 3.3) * 14, c.waterAt(Math.sin(i * 3.3) * 14, Math.cos(i * 1.7) * 14) + 0.05, Math.cos(i * 1.7) * 14); });
    c.at(h.clone().add(V(0.6, -0.15, 2.4)), h.clone().add(V(0, -0.25, 0)), 32, [0, 0.1, -0.4]);
  }, { amp: 0.3 }),
  // 85 — do seu lado, boiando, o padeiro chefe Charles Joughin (passou a noite bebendo uísque)
  S(429.09, "night", (c) => {
    const W = c.W;
    const Y = swim(c, "y4", -0.55, 0, 0.5, { face: c.t > 433.8 ? "shock" : "neutral" });
    const J = swim(c, "joughin", 0.55, 0.2, -0.4, { face: c.t > 433.8 ? "laugh" : "smile", fwdR: c.t > 433.8 ? 2.2 : 0.7, elbowR: c.t > 433.8 ? 1.9 : 0.5 }); J.hold.add(W.flaskM); W.flaskM.visible = true; W.flaskM.position.set(0, -0.06, 0.04);
    for (const [ch, b] of [[Y, W.belt], [J, W.belt2]] as const) { const p = c.wp(ch.root, [0, 1.02, 0]); c.show(b, p.x, p.y, p.z); b.rotation.set(Math.PI / 2, 0, 0); }
    const m = c.head(Y).add(c.head(J)).multiplyScalar(0.5);
    c.at(m.clone().add(V(0, -0.1, 2.9)), m.clone().add(V(0, -0.2, 0)), 32, [0, 0, -0.3]);
  }, { amp: 0.3 }),
  // 86 — sobrevive duas horas; olha pra você, certo de que você também bebeu
  S(435.89, "night", (c) => {
    const W = c.W, toast = c.t > 440.0;
    const Y = swim(c, "y4", -0.55, 0, 0.5, { face: toast ? "smirk" : "neutral", tilt: toast ? 0.2 : 0 });
    const J = swim(c, "joughin", 0.55, 0.2, -0.4 - (toast ? 0.35 : 0), { face: toast ? "smirk" : "smile", fwdR: toast ? 1.6 : 0.7, elbowR: toast ? 0.6 : 0.5, armR: toast ? 0.5 : 0.2, tilt: toast ? -0.2 : 0, blink: toast && c.t > 442 && c.t < 442.4 ? 1 : 0 }); J.hold.add(W.flaskM); W.flaskM.visible = true; W.flaskM.position.set(0, -0.06, 0.04);
    for (const [ch, b] of [[Y, W.belt], [J, W.belt2]] as const) { const p = c.wp(ch.root, [0, 1.02, 0]); c.show(b, p.x, p.y, p.z); b.rotation.set(Math.PI / 2, 0, 0); }
    if (!toast) { const h = c.head(J); c.at(h.clone().add(V(-0.4, -0.1, 2.0)), h.clone().add(V(0, -0.25, 0)), 30, [0, 0, -0.2]); }
    else { const m = c.head(Y).add(c.head(J)).multiplyScalar(0.5); c.at(m.clone().add(V(0.1, -0.1, 2.5)), m.clone().add(V(0, -0.2, 0)), 30); }
  }, { amp: 0.3 }),
];

const LOVE = [
  [P.pageTex(["Lisboa"], { title: "", sketch: true, size: 52 }), P.pageTex(["Inês.", "Ria do meu", "sotaque também."], { size: 40 })],
  [P.pageTex(["Salvador"], { sketch: true, size: 52 }), P.pageTex(["Joana.", "Cantava na", "janela."], { size: 40 })],
  [P.pageTex(["Yokohama"], { sketch: true, size: 52 }), P.pageTex(["Aiko.", "Me ensinou", "a esperar."], { size: 40 })],
];
