// Planos 2:15–4:50 — América do Sul, Cabral, Magalhães e os piratas.
import * as THREE from "three";
import type { Ctx, Shot } from "./scene";
import { R, sandH } from "./world";
import { V, lerp, sm, eo, seg01, clamp01 } from "./util";
import { Pose } from "./chars";
import { S, walkPh } from "./shots1";
import * as P from "./props";

const B = R.BEACH, SA = R.SA, CA = R.CABIN;
/** boneco no convés de um navio (coords locais do navio) */
export const onDeck = (c: Ctx, ship: P.Ship, k: string, x: number, z: number, ry: number, p: Pose = {}, dy = 0) => { const ch = c.put(k, x, ship.deckY + dy, z, ry, ship.g); c.pose(ch, p); return ch; };
/** sentado no chão (pernas pra frente) */
export const FLOOR: Pose = { legs: [-1.45, 0.25, -1.4, 0.3] };
export const floorY = -0.58;
/** fumaça de canhão */
export const smokeAt = (c: Ctx, base: THREE.Vector3, n: number, k0: number, spread = 3) => {
  c.W.smoke.forEach((s, i) => { if (i >= n) return; const u = ((c.k - k0) * 0.25 + i * 0.13) % 1; if (c.k < k0) return; s.visible = true; s.position.set(base.x + Math.sin(i * 2.1) * spread * (0.4 + u), base.y + u * 3 + (i % 3) * 0.4, base.z + Math.cos(i * 1.3) * spread * (0.4 + u)); s.scale.setScalar(1.5 + u * 3); (s.material as THREE.MeshBasicMaterial).opacity = 0.8 * (1 - u); });
};
/** mesa da cabine: sentado no banquinho de trás (0,-0.9) virado pra +z */
export const sitStool = (c: Ctx, k: string, x: number, z: number, ry: number, p: Pose = {}) => { const ch = c.put(k, CA + x, -0.12, z, ry); c.pose(ch, { sit: 1, ...p }); return ch; };
export const cabinLight = (c: Ctx, x = 0.6, z = -0.1, win = "#bfe0f2") => {
  const W = c.W; c.show(W.candle, CA + x, 0.82, z); W.lamps[0].intensity = 5; W.lamps[0].color.set("#ffb870"); W.lamps[0].distance = 8; W.lamps[0].position.set(CA + x, 1.15, z);
  const w = W.sets.CABIN.getObjectByName("window") as THREE.Mesh; (w.material as THREE.MeshBasicMaterial).color.set(win);
};
export const flat = (o: THREE.Object3D, x: number, y: number, z: number, rz = 0) => { o.visible = true; o.position.set(x, y, z); o.rotation.set(-Math.PI / 2, 0, rz); o.scale.setScalar(1); return o; };

export const SHOTS2: Shot[] = [
  // 32 — tão longe pro leste que bate num continente inteiro
  S(135.76, "day", (c) => {
    const W = c.W; c.flow = c.t * 2.0; c.float(W.canoeS.g, 0, 0, 0);
    const g = W.canoeS.g, dy = W.canoeS.deckY;
    c.put("y0", 0.5, dy, -1.0, 0, g); c.pose("y0", { face: c.t > 141 ? "shock" : "neutral" });
    c.put("p0", -0.5, dy, -1.5, 0.1, g); c.pose("p0", { face: c.t > 141 ? "shock" : "smile" });
    c.put("p2", -0.3, dy, 1.0, 0, g); c.pose("p2", { face: c.t > 141 ? "cheer" : "smile", armR: c.t > 141.5 ? 2.2 : 0.2 });
    c.show(W.andes, 0, 0, lerp(1100, 650, sm(c.k / c.d)), 0, 1);
    c.keys([{ t: 0, p: [-1.8, 2.6, -7.5], l: [0, 2.2, 40], f: 34 }, { t: c.d, p: [-1.4, 2.4, -6.2], l: [0, 6, 120], f: 34 }]);
  }, { amp: 0.35 }),
  // 33 — volta com uma batata doce no fundo do barco
  S(143.99, "day", (c) => {
    const W = c.W, give = c.t > 145.6;
    const Y = c.put("y0", SA - 0.45, sandH(-0.45, 6), 6, Math.PI / 2 - 0.45); c.pose(Y, { face: give ? "grin" : "shock", fwdR: give ? 1.3 : 0.6, elbowR: 0.5 });
    const A = c.put("and0", SA + 0.5, sandH(0.5, 6), 6, -Math.PI / 2 + 0.45); c.pose(A, { face: "smile", fwdR: give ? 0.3 : 1.2, elbowR: 0.3 });
    c.put("and1", SA + 1.6, sandH(1.6, 7.2), 7.2, -Math.PI / 2 + 0.2); c.pose("and1", { face: "smile" });
    (give ? Y : A).hold.add(W.potato); W.potato.visible = true; W.potato.position.set(0, -0.02, 0.06); W.potato.rotation.set(0, 0, 0);
    c.keys([{ t: 0, p: [0.3, 1.45, 9.8], l: [0.1, 1.3, 6], f: 30 }, { t: c.d, p: [0.1, 1.4, 9.2], l: [0.1, 1.3, 6], f: 28 }], [SA, 0, 0]);
  }, { amp: 0.15 }),
  // 34 — a prova no DNA das pessoas da Polinésia
  S(147.31, "day", (c) => {
    const W = c.W, Y = c.put("y0", SA - 0.45, sandH(-0.45, 6), 6, 0.3); c.pose(Y, { face: "proud", fwdR: 1.75, elbowR: 0.5, armR: 0.2 });
    Y.hold.add(W.potato); W.potato.visible = true; W.potato.position.set(0, -0.02, 0.06);
    const p = c.wp(Y.armR.tip); c.show(W.helix, p.x, p.y + 0.95, p.z, c.t * 1.2, 0.42);
    W.lamps[1].intensity = 3; W.lamps[1].color.set("#a8d8ff"); W.lamps[1].position.copy(p).add(V(0, 1, 0.4));
    c.at(p.clone().add(V(0.9, 0.35, 3.0)), p.clone().add(V(-0.3, 0.45, 0)), 34, [0.2, 0.1, -0.3]);
  }, { amp: 0.15 }),
  // 35 — quase o mesmo nome dos dois lados do oceano
  S(152.44, "day", (c) => {
    const W = c.W;
    const Y = c.put("y0", SA - 1.0, sandH(-1, 6), 6, 0.35); c.pose(Y, { face: "grin", fwdR: 1.1, elbowR: 0.6 }); Y.hold.add(W.potato); W.potato.visible = true; W.potato.position.set(0, -0.02, 0.06);
    const A = c.put("and0", SA + 1.0, sandH(1, 6), 6, -0.35); c.pose(A, { face: "grin", fwdR: 1.1, elbowR: 0.6 }); A.hold.add(W.potato2); W.potato2.visible = true; W.potato2.position.set(0, -0.02, 0.06);
    c.show(W.signs[0], SA - 1.6, sandH(-1.6, 6.5), 6.5, 0.3); c.show(W.signs[1], SA + 1.6, sandH(1.6, 6.5), 6.5, -0.3);
    c.keys([{ t: 0, p: [0, 1.5, 12.2], l: [0, 1.15, 6], f: 30 }, { t: c.d, p: [0, 1.45, 11.6], l: [0, 1.15, 6], f: 30 }], [SA, 0, 0]);
  }, { amp: 0.15 }),
  // 36 — troca de nome, de ilha e de cabelo a cada geração
  S(157.27, "tropic", (c) => {
    const who = c.t < 158.7 ? "y0" : c.t < 160.1 ? "y0b" : "y0c";
    const Y = c.put(who, B + 1, sandH(1, 2), 2, Math.PI + 0.25); c.pose(Y, { face: who === "y0b" ? "grin" : who === "y0c" ? "smirk" : "smile" });
    const h = c.head(Y); c.at(h.clone().add(V(-0.5, 0.0, -1.7)), h.clone().add(V(0, -0.15, 0)), 30);
  }, { amp: 0.15 }),
  // 37 — navios enormes, com velas e cruzes vermelhas
  S(161.65, "day", (c) => {
    const W = c.W; c.flow = c.t * 3;
    c.float(W.car[0].g, 0, 0, 0); c.float(W.car[1].g, -28, -30, 0.05); c.float(W.car[2].g, 26, -45, -0.05);
    for (let i = 0; i < 3; i++) { const sh = W.car[i]; onDeck(c, sh, ["s0", "s2", "s3"][i], 0.8, 2, 0.3, {}); }
    c.keys([{ t: 0, p: [26, 3.5, 32], l: [0, 7, -12], f: 34 }, { t: c.d, p: [-12, 4.5, 38], l: [0, 7, -14], f: 34 }]); c.shadowR = 30;
  }, { amp: 0.4 }),
  // 38 — 22 de abril de 1500, frota de Cabral; alguém grita "terra!"
  S(171.07, "day", (c) => {
    const W = c.W, sh = W.car[0]; c.flow = c.t * 3; c.float(sh.g, 0, 0, 0, 0, 0.5);
    const land = c.t > 177.3;
    onDeck(c, sh, "y1", 0.9, 3.6, land ? 0 : -2.6, { face: land ? "shock" : "smile", fwdR: land ? 0 : 0.8, elbowR: 1.2 });
    onDeck(c, sh, "s0", -1.2, 2.6, 0.6, { face: land ? "shock" : "smile", fwdL: 0.9, fwdR: 0.9 });
    onDeck(c, sh, "s1", 1.2, -2.2, -0.4, { face: land ? "shock" : "talk", mouth: c.talk() * 0.5 });
    onDeck(c, sh, "s3", -1.0, -1.8, 0.8, { face: land ? "shock" : "smile" });
    onDeck(c, sh, "cabral", 0.3, -7.0, 0, { face: land ? "shock" : "proud", fwdR: land ? 1.6 : 0 }, 1.52);
    const look = onDeck(c, sh, "s4", 0.1, -0.25, Math.PI / 2, { face: land ? "yell" : "neutral", mouth: land ? 0.6 + c.talk() * 0.4 : 0, fwdR: land ? 1.7 : 0.3, armL: land ? 1.2 : 0.2 }, 10.27);
    if (c.t < 175.6) c.keys([{ t: 0, p: [-1.3, 4.0, 8.0], l: [0.2, 3.4, -4], f: 36 }, { t: 4.5, p: [-1.6, 4.2, 7.0], l: [0.2, 3.6, -4], f: 36 }], [sh.g.position.x, 0, sh.g.position.z]);
    else { const h = c.head(look); c.at(h.clone().add(V(2.4, -1.4, -2.8)), h.clone().add(V(0, -0.2, 0)), 32); }
    c.shadowR = 14;
  }, { amp: 0.35 }),
  // 39 — um monte redondo no meio do verde: Monte Pascoal
  S(178.35, "day", (c) => {
    const W = c.W, sh = W.car[0]; c.flow = c.t * 2; c.float(sh.g, 0, 0, 0, 0, 0.5);
    c.show(W.pascoal, 0, 0, 480, 0, 1);
    onDeck(c, sh, "y1", 0.6, 6.3, 0, { face: "shock", nod: -0.1 });
    onDeck(c, sh, "s0", -0.9, 6.1, 0.1, { face: "cheer", fwdR: 1.8, elbowR: 0.2 });
    onDeck(c, sh, "s1", 1.6, 5.8, -0.1, { face: "shock" });
    onDeck(c, sh, "cabral", -0.2, 4.8, 0, { face: "proud" });
    c.keys([{ t: 0, p: [0.9, 4.0, 1.0], l: [0, 6, 300], f: 34 }, { t: c.d, p: [0.6, 4.2, 2.0], l: [0, 8, 300], f: 32 }]);
  }, { amp: 0.3 }),
  // 40 — o escrivão escreve uma carta pro rei; você lê por cima do ombro dele
  S(183.22, "cabin", (c) => {
    const W = c.W; cabinLight(c);
    const E = sitStool(c, "caminha", 0, -0.9, 0, { face: "neutral", fwdR: 1.15, elbowR: 1.0, fwdL: 0.9, elbowL: 1.2, nod: 0.35 });
    E.hold.add(W.quill); W.quill.visible = true; W.quill.position.set(0, 0, 0.04); W.quill.rotation.set(0.5 + Math.sin(c.t * 9) * 0.1, 0, 0);
    flat(W.letter, CA + 0.0, 0.835, -0.25, 0.1); W.letter.scale.setScalar(1);
    const Y = c.put("y1", CA + 0.42, 0, -1.6, -0.15); c.pose(Y, { face: c.t > 190.4 ? "smirk" : "neutral", lean: -0.25, nod: 0.4, fwdL: 0.5, elbowL: 1.4 });
    if (c.t < 187.97) c.keys([{ t: 0, p: [1.6, 1.65, 1.9], l: [0.15, 1.05, -1.1], f: 34 }, { t: 4.7, p: [1.4, 1.6, 1.7], l: [0.15, 1.1, -1.1], f: 32 }], [CA, 0, 0]);
    else if (c.t < 190.46) c.keys([{ t: 4.75, p: [0.05, 1.4, -0.0], l: [0.0, 0.84, -0.26], f: 30, cut: true }, { t: 7.2, p: [0.05, 1.3, -0.05], l: [0.0, 0.84, -0.26], f: 30 }], [CA, 0, 0]);
    else { const h = c.head(Y); c.at(h.clone().add(V(0.6, -0.1, 1.5)), h.clone().add(V(0, -0.15, 0)), 30); }
  }),
  // 41 — você decide fazer o mesmo, e começa um diário
  S(192.88, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.6, -0.1, "#ff9a5a");
    const Y = sitStool(c, "y1", 0, -0.9, 0, { face: "smile", fwdR: 1.15, elbowR: 1.0, fwdL: 0.9, elbowL: 1.2, nod: 0.35 });
    Y.hold.add(W.quill); W.quill.visible = true; W.quill.position.set(0, 0, 0.04); W.quill.rotation.set(0.5 + Math.sin(c.t * 9) * 0.1, 0, 0);
    const D = W.diary; c.show(D.g, CA, 0.82, -0.28, 0, 1);
    const n = Math.floor(seg01(c.t, 193.5, 196.0) * 4);
    D.setPages(PAGES.diaryL, PAGES.diaryR[n]);
    c.keys([{ t: 0, p: [0.05, 1.3, 0.45], l: [0.0, 0.84, -0.28], f: 32 }, { t: c.d, p: [0.05, 1.22, 0.35], l: [0.0, 0.84, -0.28], f: 30 }], [CA, 0, 0]);
  }),
  // 42 — Fernão de Magalhães quer dar a volta no mundo; cinco navios, 270 homens
  S(196.2, "day", (c) => {
    const W = c.W, sh = W.car[1]; c.flow = c.t * 2.5;
    if (c.t < 203.07) {
      c.float(sh.g, 0, 0, 0, 0, 0.5);
      const M = onDeck(c, sh, "magalhaes", 0.2, -6.6, 0.35, { face: "proud", fwdR: 1.5, elbowR: 0.2 }, 1.52); M.hold.add(W.spy); W.spy.visible = true;
      onDeck(c, sh, "y1", -1.1, -3.6, 0.6, { face: "smile" }); onDeck(c, sh, "s2", 1.1, -3.4, -0.4, { face: "smile" });
      const h = c.head(M); c.at(h.clone().add(V(1.6, -0.4, 3.2)), h.clone().add(V(0, -0.2, 0)), 32, [-0.3, 0, -0.3]);
    } else {
      [[0, 0], [-30, -25], [28, -40], [-55, -70], [50, -90]].forEach(([x, z], i) => c.float(W.car[i].g, x, z, 0.03 * (i - 2)));
      c.keys([{ t: 6.87, p: [60, 26, 70], l: [0, 4, -30], f: 36 }, { t: c.d, p: [40, 30, 80], l: [0, 4, -34], f: 36 }]); c.cam!.blur = 0; c.shadowR = 50;
    }
  }, { amp: 0.4 }),
  // 43 — três meses sem ver terra; couro, biscoito virado pó, serragem
  S(206.61, "bright", (c) => {
    const W = c.W, sh = W.car[1]; c.float(sh.g, 0, 0, 0, 0, 0.3);
    const L = onDeck(c, sh, "s0", -1.1, 2.4, 0.5, { ...FLOOR, face: "sad", fwdR: 2.4, elbowR: 2.1, nod: 0.1 }, floorY); L.hold.add(W.leather); W.leather.visible = true; W.leather.position.set(0, 0.0, 0.05); W.leather.rotation.set(0, 0, 0.3 + Math.sin(c.t * 6) * 0.2);
    onDeck(c, sh, "s2", 0.2, 3.0, -0.2, { ...FLOOR, face: "sad", fwdR: 0.8, fwdL: 0.8, elbowL: 1.0, elbowR: 1.0, nod: 0.4 }, floorY);
    c.show(W.biscuit, 0, 0, 0, 0, 1, sh.g); W.biscuit.position.set(0.25, sh.deckY, 3.55);
    onDeck(c, sh, "s3", 1.3, 1.5, -0.7, { ...FLOOR, face: "worried", tilt: 0.3 }, floorY);
    onDeck(c, sh, "y1", 0.1, 0.9, 0, { ...FLOOR, face: "neutral" }, floorY);
    c.keys([{ t: 0, p: [-2.3, 3.4, 6.0], l: [-0.2, 2.4, 1.8], f: 36 }, { t: c.d, p: [1.9, 3.2, 6.2], l: [0.3, 2.4, 1.8], f: 36 }], [sh.g.position.x, sh.g.position.y, sh.g.position.z]);
  }, { amp: 0.2 }),
  // 44 — um rato vira mercadoria cara
  S(216.27, "bright", (c) => {
    const W = c.W, sh = W.car[1]; c.float(sh.g, 0, 0, 0, 0, 0.3);
    const A = onDeck(c, sh, "s1", -0.4, 2.0, 0.6, { face: "smirk", fwdR: 1.6, elbowR: 0.8 }); A.hold.add(W.ratM); W.ratM.visible = true; W.ratM.position.set(0, -0.1, 0.05); W.ratM.rotation.set(Math.PI / 2 + 0.3, 0, Math.sin(c.t * 5) * 0.3);
    const Bq = onDeck(c, sh, "s3", 0.45, 1.5, -1.0, { face: "worried", fwdR: 1.3, elbowR: 0.6 }); Bq.hold.add(W.bag); W.bag.visible = true; W.bag.position.set(0, -0.18, 0.05);
    const h = c.head(A); c.at(h.clone().add(V(1.2, -0.3, 2.4)), h.clone().add(V(0.4, -0.35, -0.2)), 32);
  }, { amp: 0.2 }),
  // 45 — o escorbuto: gengivas incham, dentes amolecem, as pessoas morrem
  S(218.91, "bright", (c) => {
    const W = c.W, sh = W.car[1]; c.float(sh.g, 0, 0, 0, 0, 0.3);
    [["s0", -1.2, 3.0, 0.2], ["s2", 0.3, 3.4, -0.3], ["s4", 1.4, 2.0, 0.1]].forEach(([k, x, z, r]) => { const ch = onDeck(c, sh, k as string, x as number, z as number, r as number, { face: "sad", blink: k === "s4" ? 1 : 0, armL: 0.5, armR: 0.4 }, 0.2); ch.root.rotation.set(-Math.PI / 2, 0, r as number, "ZXY"); c.noShadow.add(ch); });
    onDeck(c, sh, "medico", -0.2, 1.4, 0.3, { face: "worried", lean: -0.45, nod: 0.3 });
    c.keys([{ t: 0, p: [2.0, 6.2, 1.0], l: [-0.1, 2.2, 2.6], f: 38 }, { t: c.d, p: [1.8, 5.8, 1.4], l: [-0.1, 2.2, 2.6], f: 36 }], [sh.g.position.x, sh.g.position.y, sh.g.position.z]);
  }, { amp: 0.2 }),
  // 46 — menos você: o único com o sorriso completo; o médico desconfiado
  S(226.16, "bright", (c) => {
    const W = c.W, sh = W.car[1]; c.float(sh.g, 0, 0, 0, 0, 0.3);
    const Y = onDeck(c, sh, "y1", 0, 2.0, 0.25, { ...FLOOR, face: "grin", armL: 0.4, armR: 0.4 }, floorY);
    const sus = c.t > 230.3;
    const M = onDeck(c, sh, "medico", sus ? -0.6 : -1.0, sus ? 1.45 : 1.2, sus ? 1.2 : 0.9, { face: sus ? "angry" : "neutral", lean: sus ? -0.45 : 0, nod: sus ? 0.25 : 0, tilt: sus ? 0.2 : 0 });
    const h = c.head(Y); c.at(h.clone().add(V(-0.35, 0.15, 1.9)), h.clone().add(V(0.25, 0.15, 0)), 32, [0.1, 0, -0.2]);
    void M;
  }, { amp: 0.2 }),
  // 47 — três anos depois, só dezoito voltam; Magalhães não é um deles; você é
  S(234.31, "sunset", (c) => {
    const W = c.W, sh = W.car[2]; c.flow = c.t * 1.5; c.float(sh.g, 0, 0, 0, 0, 0.5);
    for (const sl of sh.sails) sl.scale.set(1, 0.85, 1);
    const wave = c.t > 240.5;
    onDeck(c, sh, "y1", 1.2, 4.0, 0.4, { face: wave ? "grin" : "sad", armR: wave ? 2.5 + Math.sin(c.t * 10) * 0.25 : 0.2, elbowR: 0.3 });
    onDeck(c, sh, "s0", -1.0, 3.0, 0.2, { face: "sad" }); onDeck(c, sh, "s2", -0.4, -2.5, 0, { face: "neutral" });
    if (!wave) c.keys([{ t: 0, p: [38, 6, 40], l: [0, 6, 0], f: 34 }, { t: 6.2, p: [30, 5, 34], l: [0, 6, 0], f: 34 }]);
    else { const h = c.head("y1"); c.at(h.clone().add(V(1.3, -0.2, 3.2)), h.clone().add(V(0, -0.2, 0)), 32); }
    c.cfg = { ...c.cfg, sunDir: [-0.6, 0.15, -1] };
  }, { amp: 0.3 }),
  // 48 — na lista oficial, ninguém lembra de você
  S(241.56, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.7, 0.2, "#ff9a5a");
    flat(W.list, CA, 0.835, -0.1, 0.05);
    const Y = c.put("y1", CA + 0.1, 0, -1.05, 0); c.pose(Y, { face: c.t > 242.6 ? "smirk" : "neutral", armL: c.t > 242.6 ? 0.9 : 0.2, armR: c.t > 242.6 ? 0.9 : 0.2, elbowL: c.t > 242.6 ? 1.6 : 0.2, elbowR: c.t > 242.6 ? 1.6 : 0.2, tilt: c.t > 242.6 ? 0.25 : 0 });
    if (c.t < 242.6) c.keys([{ t: 0, p: [0.05, 1.4, 0.3], l: [0, 0.84, -0.1], f: 30 }, { t: 1.0, p: [0.05, 1.35, 0.25], l: [0, 0.84, -0.1], f: 30 }], [CA, 0, 0]);
    else c.keys([{ t: 1.05, p: [0.2, 1.4, 1.6], l: [0.1, 1.05, -0.9], f: 32, cut: true }, { t: c.d, p: [0.15, 1.42, 1.4], l: [0.1, 1.1, -0.9], f: 32 }], [CA, 0, 0]);
  }),
  // 49 — o mar fica cheio de outro tipo de gente: piratas
  S(244.5, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.flow = c.t * 2.5; c.float(sh.g, 0, 0, 0, 0, 0.5);
    if (sh.flagM) { const p = sh.flagM.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, Math.sin(x * 3 + c.t * 8) * 0.12 * (x + 0.9)); } p.needsUpdate = true; }
    if (c.t < 247.5) c.keys([{ t: 0, p: [5.5, 15.0, 4.0], l: [0, 16.3, -0.75], f: 30 }, { t: 3, p: [5.0, 15.6, 3.2], l: [0, 16.3, -0.75], f: 30 }]);
    else c.keys([{ t: 3.0, p: [34, 5, 30], l: [0, 7, 0], f: 34, cut: true }, { t: c.d, p: [30, 4, 34], l: [0, 7, 0], f: 34 }]);
    c.shadowR = 22;
  }, { amp: 0.4 }),
  // 50 — 1670: você entra na tripulação do capitão Henry Morgan, no Caribe
  S(249.84, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const M = onDeck(c, sh, "morgan", 0.0, 1.2, Math.PI - 0.5, { face: "grin", fwdR: 1.0, elbowR: 0.4 });
    const Y = onDeck(c, sh, "y2", -0.55, 0.3, 0.5, { face: "smile", fwdR: 1.0, elbowR: 0.4 });
    onDeck(c, sh, "pir0", 1.1, -0.6, -0.6, { face: "smirk" }); onDeck(c, sh, "pir1", 1.3, 2.4, -1.8, { face: "laugh" });
    const a = c.head(M), b = c.head(Y), m = a.clone().add(b).multiplyScalar(0.5);
    c.at(m.clone().add(V(2.5, -0.1, 0.4)), m.clone().add(V(0, -0.2, 0)), 32, [0, 0, 0.3]);
  }, { amp: 0.35 }),
  // 51 — pirata tinha contrato: antes de zarpar, todo mundo assinava os artigos
  S(255.43, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.75, 0.25, "#9fd8f0");
    flat(W.contract, CA + 0.05, 0.835, -0.15, 0.0);
    const Y = sitStool(c, "y2", 0, -0.9, 0, { face: "smile", fwdR: 1.15, elbowR: 1.0, nod: 0.3 }); Y.hold.add(W.quill); W.quill.visible = true; W.quill.position.set(0, 0, 0.04); W.quill.rotation.set(0.5 + Math.sin(c.t * 9) * 0.1, 0, 0);
    c.put("morgan", CA + 1.05, 0, -0.3, -Math.PI / 2 - 0.3); c.pose("morgan", { face: "proud", fwdR: 0.7, elbowR: 0.4 });
    c.put("pir0", CA - 1.15, 0, 0.0, Math.PI / 2 + 0.2); c.pose("pir0", { face: "smile" });
    c.put("pir1", CA - 0.9, 0, -1.2, Math.PI / 4); c.pose("pir1", { face: "grin" });
    c.keys([{ t: 0, p: [0.2, 1.75, 2.6], l: [0, 0.95, -0.4], f: 34 }, { t: c.d, p: [-0.3, 1.65, 2.3], l: [0, 0.95, -0.4], f: 32 }], [CA, 0, 0]);
  }),
  // 52 — o seguro: braço direito = 600 moedas de prata
  S(262.67, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.75, 0.25, "#9fd8f0");
    flat(W.contract, CA + 0.05, 0.835, -0.15, 0.0);
    c.show(W.coinsPile, CA + 0.62, 0.83, 0.2, 0, 1);
    c.keys([{ t: 0, p: [0.05, 1.45, 0.25], l: [0.05, 0.84, -0.2], f: 30 }, { t: c.d, p: [0.05, 1.33, 0.15], l: [0.05, 0.84, -0.18], f: 30 }], [CA, 0, 0]);
  }),
  // 53 — na primeira batalha, uma bala de canhão leva o seu braço direito
  S(267.12, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const hit = c.t > 269.75;
    const Y = onDeck(c, sh, "y2", 0.4, 0.8, 0.3, { face: hit ? "shock" : "yell", mouth: 0.7, fwdR: hit ? 0 : 1.6, armL: hit ? 1.2 : 0.4, tilt: hit ? -0.2 : 0 });
    if (hit) Y.armR.root.visible = false;
    onDeck(c, sh, "pir0", -1.0, 1.8, 0.6, { face: "yell", mouth: 0.8, fwdR: 1.7 }); onDeck(c, sh, "pir2", 1.3, -1.5, -0.4, { face: "yell", mouth: 0.6, armR: 2.0 });
    smokeAt(c, c.wp(sh.g, [-2.8, sh.deckY + 0.6, 0]), 10, 0, 2.5);
    if (c.t > 269.75 && c.t < 270.5) { const p = c.wp(Y.armR.root.parent!, [0.2, 1.1, 0]); c.show(W.puff, p.x, p.y, p.z, 0, 0.7 + (c.t - 269.75) * 2); (W.puff.material as THREE.MeshBasicMaterial).opacity = 1 - (c.t - 269.75) / 0.75; }
    W.lamps[1].intensity = Math.max(0, Math.sin(c.t * 4) * 8); W.lamps[1].color.set("#ffb060"); W.lamps[1].position.copy(c.wp(sh.g, [-2.6, sh.deckY + 1.0, 0]));
    const h = c.head(Y); c.at(h.clone().add(V(0.6, -0.2, 3.0)), h.clone().add(V(0, -0.35, 0)), 32);
  }, { amp: 0.4 }),
  // 54 — você recebe as seiscentas moedas
  S(270.82, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const got = c.t > 271.8;
    const Y = onDeck(c, sh, "y2", 0.4, 0.8, Math.PI / 2 - 0.7, { face: got ? "grin" : "shock", fwdL: got ? 1.2 : 0.5, elbowL: 0.6 }); Y.armR.root.visible = false;
    const M = onDeck(c, sh, "morgan", 1.35, 1.0, -Math.PI / 2 + 0.7, { face: "smirk", fwdR: got ? 0.3 : 1.2, elbowR: 0.4 });
    (got ? Y.holdL : M.hold).add(W.bag); W.bag.visible = true; W.bag.position.set(0, -0.2, 0.05);
    const a = c.head(Y), b = c.head(M), m = a.clone().add(b).multiplyScalar(0.5);
    c.at(m.clone().add(V(0, -0.2, 2.6)), m.clone().add(V(0, -0.3, 0)), 32);
  }, { amp: 0.4 }),
  // 55 — no dia seguinte, o braço cresceu de novo
  S(273.16, "dawn", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const g = sm(seg01(c.t, 273.9, 275.2));
    const Y = onDeck(c, sh, "y2", 0.3, 0.6, 0.2, { face: g > 0.9 ? "grin" : "neutral", armRScale: g, armR: 0.4 + g * 1.6, armL: 2.2, elbowL: 0.3 });
    onDeck(c, sh, "pir0", -0.8, 1.9, 0.9, { face: g > 0.3 ? "shock" : "neutral" }); onDeck(c, sh, "pir1", 1.4, 1.8, -0.9, { face: g > 0.3 ? "shock" : "neutral", lean: g * 0.15 });
    const h = c.head(Y); c.at(h.clone().add(V(0.2, -0.25, 3.4)), h.clone().add(V(0, -0.4, 0)), 34);
    c.cfg = { ...c.cfg, sunDir: [0.6, 0.15, 0.8] };
  }, { amp: 0.3 }),
  // 56 — na batalha seguinte, perde de novo; e recebe de novo
  S(275.8, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const hit = c.t > 277.1, got = c.t > 278.44;
    const Y = onDeck(c, sh, "y2", 0.4, 0.8, 0.3, { face: got ? "grin" : hit ? "shock" : "yell", mouth: 0.6, fwdR: hit ? 0 : 1.6, fwdL: got ? 1.2 : 0.4, elbowL: 0.6 });
    if (hit) Y.armR.root.visible = false;
    smokeAt(c, c.wp(sh.g, [-2.8, sh.deckY + 0.6, 0]), 10, 0, 2.5);
    if (hit && c.t < 277.8) { const p = c.wp(Y.armR.root.parent!, [0.2, 1.1, 0]); c.show(W.puff, p.x, p.y, p.z, 0, 0.7 + (c.t - 277.1) * 2); (W.puff.material as THREE.MeshBasicMaterial).opacity = 1 - (c.t - 277.1) / 0.7; }
    if (got) { const M = onDeck(c, sh, "morgan", 1.35, 1.0, -Math.PI / 2 + 0.7, { face: "angry", fwdR: 0.3 }); void M; Y.holdL.add(W.bag); W.bag.visible = true; W.bag.position.set(0, -0.2, 0.05); }
    const h = c.head(Y); c.at(h.clone().add(V(1.2, -0.2, 2.9)), h.clone().add(V(0.3, -0.35, 0)), 32);
  }, { amp: 0.4 }),
  // 57 — na terceira vez, o capitão rasga o seu contrato
  S(279.88, "cabin", (c) => {
    const W = c.W; cabinLight(c, 0.75, 0.25, "#9fd8f0");
    const M = c.put("morgan", CA + 0.1, 0, -0.95, 0); const tear = seg01(c.t, 281.2, 282.0);
    c.pose(M, { face: "angry", fwdL: 1.45, fwdR: 1.45, elbowL: 0.5, elbowR: 0.5, armL: 0.35 + tear * 0.5, armR: 0.35 + tear * 0.5 });
    const k = W.contract; k.visible = true; const p = c.wp(M.root, [0, 1.25, 0.45]); k.position.copy(p); k.rotation.set(0, 0, 0); k.scale.setScalar(1);
    const [l, r] = k.children; l.position.set(-tear * 0.25, -tear * 0.05, 0); l.rotation.z = tear * 0.5; r.position.set(tear * 0.25, -tear * 0.05, 0); r.rotation.z = -tear * 0.5;
    const h = c.head(M); c.at(h.clone().add(V(0.3, -0.25, 2.3)), h.clone().add(V(0, -0.3, 0)), 32);
  }),
  // 58 — se você também ia receber o seguro três vezes, se inscreve no canal
  S(282.92, "tropic", (c) => {
    const W = c.W, sh = W.pirate; c.float(sh.g, 0, 0, 0, 0, 0.4);
    const Y = onDeck(c, sh, "y2", 0.3, 0.8, 0.15, { face: c.t > 286.9 ? "laugh" : "grin", fwdR: 0.7, elbowR: 0.2, armR: 0.3, tilt: 0.12 });
    Y.holdL.add(W.bag); W.bag.visible = true; W.bag.position.set(0, -0.2, 0.05);
    const h = c.head(Y); c.at(h.clone().add(V(0.0, 0.05, 2.7)), h.clone().add(V(0, -0.3, 0)), 32, [0, 0, -0.3]);
  }, { amp: 0.35 }),
];

// páginas do diário
const pg = (l: string[], o: Parameters<typeof P.pageTex>[1] = {}) => P.pageTex(l, o);
export const PAGES = {
  diaryL: pg(["", "", "Diário"], { size: 64 }),
  diaryR: [pg([""]), pg(["22 de abril", "de 1500."], {}), pg(["22 de abril", "de 1500.", "Hoje vi terra."], {}), pg(["22 de abril", "de 1500.", "Hoje vi terra.", "Monte redondo,", "muito verde."], {})],
};
