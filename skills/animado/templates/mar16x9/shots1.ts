// Planos 0:00–2:10 — a canoa, o afogamento, o fundo do mar, a praia e a velha navegadora.
import * as THREE from "three";
import type { Ctx, Shot } from "./scene";
import { Look, LOOKS, mixCfg } from "./sea";
import { R, sandH, underH } from "./world";
import { V, lerp, sm, eo, ei, seg01, clamp01 } from "./util";
import { Pose } from "./chars";

export const S = (a: number, look: Look, fn: (c: Ctx) => void, o?: Shot["o"]): Shot => ({ a, look, fn, o });
const B = R.BEACH, U = R.UNDER;
export const walkPh = (dist: number, stride = 1.25) => dist / stride;

/** tripulação da canoa grande (posições no convés) */
const crewCanoe = (c: Ctx, worried = 0, up = 0) => {
  const W = c.W, g = W.canoe.g, dy = W.canoe.deckY;
  const spots: [string, number, number, number, Pose][] = [
    ["p0", -0.75, -2.0, 0.2, { face: worried ? "worried" : "smile", fwdR: 0.5, elbowR: 0.9 }],
    ["p1", 0.7, -1.7, -0.3, { face: worried ? "shock" : "smile" }],
    ["p2", -0.65, -0.7, 0.1, { face: worried ? "worried" : "talk", mouth: c.talk() * 0.6 }],
    ["p3", 0.75, -0.3, 0.0, { face: worried ? "worried" : "smile" }],
    ["p4", -0.7, 1.2, 0.4, { face: worried ? "shock" : "grin" }],
  ];
  for (const [k, x, z, ry, p] of spots) { c.put(k, x, dy, z, ry, g); c.pose(k, { ...p, nod: -up * 0.5 }); }
};

export const SHOTS1: Shot[] = [
  // 1 — título: amanhecer, a canoa no meio do Pacífico
  S(0, "dawn", (c) => {
    const W = c.W; c.flow = c.t * 2.2;
    c.float(W.canoe.g, 0, 0, 0);
    crewCanoe(c); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: "smile" });
    c.keys([{ t: 0, p: [46, 26, 70], l: [0, 1, 0], f: 30 }, { t: c.d, p: [22, 8, 30], l: [0, 1.5, 0], f: 30 }]);
    c.cam!.blur = 0; c.shadowR = 16;
  }, { amp: 0.35 }),
  // 2 — ao lado da canoa com a tripulação
  S(3.53, "dawn", (c) => {
    const W = c.W; c.flow = c.t * 2.2;
    c.float(W.canoe.g, 0, 0, 0);
    crewCanoe(c); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: "smile" });
    c.keys([{ t: 0, p: [5.0, 1.5, 7.0], l: [0, 1.4, 0.0], f: 34 }, { t: c.d, p: [6.2, 1.7, 3.0], l: [0, 1.5, -0.5], f: 32 }]);
  }, { amp: 0.35 }),
  // 3 — você na proa olhando o horizonte; depois a canoa minúscula no oceano
  S(10.17, "dawn", (c) => {
    const W = c.W; c.flow = c.t * 2.2;
    c.float(W.canoe.g, 0, 0, 0);
    crewCanoe(c); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: c.t < 12.6 ? "neutral" : "proud", fwdR: 0.2 });
    if (c.t < 12.6) { const h = c.head("y0"); c.at(h.clone().add(V(1.6, 0.05, 2.4)), h.clone().add(V(0, -0.05, 0)), 30, [-0.2, 0, -0.2]); }
    else c.keys([{ t: 2.43, p: [-30, 28, -70], l: [0, 0, 20], f: 34, cut: true }, { t: c.d, p: [-34, 36, -80], l: [0, 0, 24], f: 34 }]);
    c.shadowR = c.t < 12.6 ? 8 : 20;
  }, { amp: 0.35 }),
  // 4 — o céu fica verde
  S(14.41, "day", (c) => {
    const W = c.W; c.flow = c.t * 2.2; const u = seg01(c.k, 0, 1.4);
    c.cfg = mixCfg(LOOKS.day, LOOKS.green, sm(u));
    c.float(W.canoe.g, 0, 0, 0);
    crewCanoe(c, u > 0.4 ? 1 : 0, u); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: u > 0.4 ? "shock" : "neutral", nod: -0.45 * u });
    c.keys([{ t: 0, p: [1.6, 0.95, 4.6], l: [0, 2.0, -1.0], f: 40 }, { t: c.d, p: [1.9, 0.9, 4.9], l: [0, 2.3, -1.0], f: 40 }]);
  }, { amp: 0.6 }),
  // 5 — a primeira onda derruba o mastro
  S(16.91, "green", (c) => {
    const W = c.W; c.flow = c.t * 2.2; c.amp = lerp(0.8, 1.8, seg01(c.k, 0, 1));
    c.float(W.canoe.g, 0, 0, 0, 0, 1.4);
    const m = eo(seg01(c.k, 0.6, 1.4)); W.canoe.mast.rotation.z = m * 1.45;
    crewCanoe(c, 1); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: "yell", mouth: 0.8, lean: -0.2, armL: 1.2, armR: 1.2 });
    for (const k of ["p0", "p1", "p2", "p3", "p4"]) c.pose(k, { face: "shock", armL: 1.0 + m, armR: 1.0 + m, lean: 0.15 * m });
    c.keys([{ t: 0, p: [9, 3.2, 4], l: [0, 2.2, 0.5], f: 36 }, { t: c.d, p: [8.2, 2.8, 3], l: [0, 2.0, 0.5], f: 38 }]);
  }, { amp: 1.2 }),
  // 6 — a segunda vira a canoa
  S(18.98, "green", (c) => {
    const W = c.W; c.flow = c.t * 2.2; c.amp = 2.0;
    const u = sm(seg01(c.k, 0.25, 1.35));
    c.float(W.canoe.g, 0, 0, 0, Math.sin(u * Math.PI) * 1.4, 1.4); W.canoe.g.rotation.z += u * Math.PI;
    W.canoe.mast.rotation.z = 1.45;
    if (u < 0.35) { crewCanoe(c, 1); c.put("y0", 0.6, W.canoe.deckY, 1.5, 0, W.canoe.g); c.pose("y0", { face: "shock", armL: 2, armR: 2 }); }
    const sp = W.splash; sp.visible = true; sp.position.set(0, 0, 0); sp.children.forEach((d, i) => { const a = i * 0.45, v = clamp01((c.k - 1.0) / 0.9); d.position.set(Math.cos(a) * (1 + v * 4), Math.sin(v * Math.PI) * (3 + (i % 5)), Math.sin(a) * (1 + v * 3)); d.scale.setScalar(1.6 - v); d.visible = v > 0 && v < 1; });
    c.keys([{ t: 0, p: [13, 4.5, 8], l: [0, 1.5, 0], f: 36 }, { t: c.d, p: [12, 3.5, 7], l: [0, 1.0, 0], f: 38 }]);
  }, { amp: 2.0 }),
  // 7 — afundando preso na corda (puxa, morde, chuta)
  S(20.91, "under", (c) => {
    const W = c.W, k = c.k, y = lerp(11, 4.2, ei(k / c.d * 0.9 + 0.1));
    const Y = c.put("y0", U, y, 0, 0.3); c.noShadow.add(Y);
    let p: Pose = { face: "shock", armL: 1.6 + Math.sin(k * 7) * 0.5, armR: 1.4 + Math.sin(k * 6 + 1) * 0.6, walk: k * 1.3, stride: 0.6 };
    if (c.t > 23.4 && c.t < 24.1) p = { face: "yell", mouth: 0.9, lean: -0.6, fwdL: 1.4, fwdR: 1.4, elbowL: 0.3, elbowR: 0.3, legs: [-1.2, 1.6, 0.2, 0.2] };
    else if (c.t >= 24.1 && c.t < 24.8) p = { face: "angry", lean: -1.0, nod: 0.5, fwdL: 1.8, fwdR: 1.8, elbowL: 1.2, elbowR: 1.2, legs: [-1.5, 1.8, 0.3, 0.2] };
    else if (c.t >= 24.8 && c.t < 25.6) p = { face: "yell", mouth: 0.7, armL: 2.2, armR: 2.2, walk: k * 4, stride: 1.4 };
    else if (c.t >= 25.6) p = { face: "worried", armL: 1.0, armR: 1.0, fwdL: 0.4, nod: 0.3 };
    c.pose(Y, p);
    // o pedaço do mastro afundando embaixo e a corda presa no tornozelo
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 0.8, y - 3.2, -0.6); W.wreckBits.rotation.set(0.3, k * 0.2, 0.2); W.wreckBits.scale.setScalar(0.7);
    Y.root.updateMatrixWorld(true);
    c.rope(W.rope, Y.legR.tip.getWorldPosition(V(0, 0, 0)), V(U + 1.4, y - 3.0, 0.2), 0.05, 0.03);
    c.inst(W.bubbles, 24, (i, P) => { const ph = (k * 0.9 + i * 0.13) % 1; P.set(U + Math.sin(i * 3.1) * 0.3, y + 2.0 + ph * 5, Math.cos(i * 2.3) * 0.3); });
    c.keys([{ t: 0, p: [2.8, 1.2, 3.6], l: [0, 0.9, 0], f: 34 }, { t: c.d, p: [2.4, 0.9, 3.2], l: [0, 0.8, 0], f: 32 }], [U, y, 0]);
  }),
  // 8 — os pulmões enchem de água… e tudo apaga
  S(27.09, "under", (c) => {
    const W = c.W, k = c.k, y = 4.2 - k * 0.3;
    const Y = c.put("y0", U, y, 0, 0.3); c.noShadow.add(Y);
    c.pose(Y, { face: c.t < 28.6 ? "worried" : "neutral", blink: c.t > 28.9 ? 1 : 0, armL: 0.9, armR: 0.8, nod: 0.2 + seg01(c.t, 28.6, 29.8) * 0.3, tilt: 0.2 });
    c.inst(W.bubbles, 30, (i, P) => { const ph = (k * 1.4 + i * 0.07) % 1; P.set(U + Math.sin(i * 3.1) * 0.15, y + 1.95 + ph * 3, 0.3 + Math.cos(i * 2.3) * 0.15); });
    const h = c.head(Y); c.at(h.clone().add(V(0.5, 0.05, 1.5)), h, 30, [0.1, 0, -0.3]);
  }),
  // 9 — abre os olhos no fundo do mar; a corda no tornozelo
  S(30.28, "under", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0) + 0.22, 0, 0); Y.root.rotation.set(-Math.PI / 2, 0, 0.15); c.noShadow.add(Y);
    c.pose(Y, { face: c.t < 31.0 ? "neutral" : "shock", blink: c.t < 30.6 ? 1 : 0, armL: 0.5, armR: 0.4 });
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 2.2, 0.0, 1.8); W.wreckBits.rotation.set(0, 0.6, 0); W.wreckBits.scale.setScalar(1);
    Y.root.updateMatrixWorld(true);
    c.rope(W.rope, Y.legR.tip.getWorldPosition(V(0, 0, 0)), V(U + 3.2, 0.3, 2.6), 0.0, 0.03);
    const h = c.head(Y);
    if (c.t < 31.79) c.at(h.clone().add(V(0.15, 1.3, 0.25)), h, 32);
    else if (c.t < 33.0) c.keys([{ t: 1.51, p: [-3.4, 2.8, -3.6], l: [0.6, 0.2, 0.0], f: 36, cut: true }, { t: 2.72, p: [-3.1, 2.5, -3.3], l: [0.6, 0.2, 0.0], f: 36 }], [U, 0, 0]);
    else { const an = Y.legR.tip.getWorldPosition(V(0, 0, 0)); c.at(an.clone().add(V(1.1, 0.9, -0.9)), an.clone().add(V(0.5, 0, 0.5)), 34, [0.1, -0.1, 0]); }
    c.inst(W.fish, 6, (i, P, Sc, Q) => { const a = c.t * 0.4 + i; P.set(U + Math.cos(a) * 5, 2 + i * 0.3, Math.sin(a) * 5); Q.setFromEuler(new THREE.Euler(0, -a, 0)); });
  }),
  // 10 — apaga, acorda, apaga, acorda
  S(35.76, "under", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0) + 0.22, 0, 0); Y.root.rotation.set(-Math.PI / 2, 0, 0.15); c.noShadow.add(Y);
    const awake = (c.t > 38.1 && c.t < 38.9) || c.t > 39.8;
    c.pose(Y, { face: c.t < 37 ? "yell" : awake ? "shock" : "neutral", mouth: 0.6, blink: awake || c.t < 37 ? 0 : 1, armL: 0.5 + (c.t < 37 ? Math.sin(c.t * 9) * 0.4 : 0), armR: 0.4 });
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 2.2, 0.0, 1.8); W.wreckBits.rotation.set(0, 0.6, 0);
    Y.root.updateMatrixWorld(true); c.rope(W.rope, Y.legR.tip.getWorldPosition(V(0, 0, 0)), V(U + 3.2, 0.3, 2.6), 0, 0.03);
    if (c.t < 37) c.inst(W.bubbles, 20, (i, P) => { const ph = (c.k * 1.5 + i * 0.05) % 1; P.set(U + Math.sin(i) * 0.1, 0.6 + ph * 3, -1.5 + Math.cos(i * 2) * 0.1); });
    c.keys([{ t: 0, p: [-1.2, 1.5, -0.4], l: [0, 0.25, -0.9], f: 34 }, { t: c.d, p: [-1.0, 1.35, -0.6], l: [0, 0.25, -0.9], f: 32 }], [U, 0, 0]);
  }),
  // 11 — os peixes vêm ver o que é
  S(40.77, "under", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0) + 0.22, 0, 0); Y.root.rotation.set(-Math.PI / 2, 0, 0.15); c.noShadow.add(Y);
    c.pose(Y, { face: "worried", armL: 0.5, armR: 0.4 });
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 2.2, 0.0, 1.8); W.wreckBits.rotation.set(0, 0.6, 0);
    Y.root.updateMatrixWorld(true); c.rope(W.rope, Y.legR.tip.getWorldPosition(V(0, 0, 0)), V(U + 3.2, 0.3, 2.6), 0, 0.03);
    c.inst(W.fish, 50, (i, P, Sc, Q) => { const r = 1.6 + (i % 7) * 0.25, a = c.t * (0.9 + (i % 3) * 0.2) + i * 0.8; P.set(U + Math.cos(a) * r, 0.8 + (i % 5) * 0.22 + Math.sin(a * 2) * 0.1, -0.7 + Math.sin(a) * r); Q.setFromEuler(new THREE.Euler(0, -a + Math.PI, 0)); Sc.setScalar(0.45 + (i % 3) * 0.1); });
    c.keys([{ t: 0, p: [-3.6, 1.6, 1.4], l: [0, 0.5, -0.7], f: 34 }, { t: c.d, p: [-3.3, 1.5, 0.8], l: [0, 0.45, -0.7], f: 32 }], [U, 0, 0]);
  }),
  // 12 — um polvo passa por cima do seu rosto
  S(42.47, "under", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0) + 0.22, 0, 0); Y.root.rotation.set(-Math.PI / 2, 0, 0.15); c.noShadow.add(Y);
    c.pose(Y, { face: c.t > 43.3 && c.t < 44.4 ? "shock" : "neutral", armL: 0.5, armR: 0.4 });
    const h = c.head(Y), u = seg01(c.k, 0.1, c.d - 0.1);
    const o = W.octo; o.visible = true; o.position.set(h.x - 0.9 + u * 1.8, h.y + 0.3 + Math.sin(u * Math.PI) * 0.05, h.z + Math.sin(u * 6) * 0.05); o.rotation.set(0, Math.PI / 2, 0); o.scale.setScalar(0.7); o.position.z -= 0.18;
    o.children.forEach((a, i) => { if (a.name !== "arm") return; let s: THREE.Object3D | undefined = a.children[0]; let j = 0; while (s) { s.rotation.x = 0.35 + Math.sin(c.t * 5 + i + j) * 0.25; s = s.children.find((x) => x.name === "seg"); j++; } });
    c.at(h.clone().add(V(0.3, 2.1, 0.7)), h.clone().add(V(0, 0.15, 0)), 34);
  }),
  // 13 — os dias viram semanas; o peito não arde mais; não respira e não morre
  S(44.96, "under", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0), 0, 0.4);
    c.pose(Y, { face: c.t < 50.2 ? "neutral" : "neutral", legs: [-1.45, 0.15, -1.4, 0.25], armL: 0.25, armR: 0.25, fwdL: 0.3, fwdR: 0.3, elbowL: 0.6, elbowR: 0.6, blink: c.t > 50.2 ? 0 : undefined });
    Y.root.position.y = underH(0, 0) - 0.55;
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 2.2, 0.0, 1.8); W.wreckBits.rotation.set(0, 0.6, 0);
    Y.root.updateMatrixWorld(true); c.rope(W.rope, Y.legR.tip.getWorldPosition(V(0, 0, 0)), V(U + 3.2, 0.3, 2.6), 0.1, 0.03);
    // dia e noite passando rápido
    if (c.t < 48.4) { const ph = (c.k * 1.6) % 1, day = 0.5 + 0.5 * Math.cos(ph * Math.PI * 2); c.cfg = { ...c.cfg, sun: [c.cfg.sun[0], 0.4 + 1.6 * day], hemi: [c.cfg.hemi[0], c.cfg.hemi[1], 0.3 + 0.7 * day], fog: [day > 0.5 ? "#1a6a80" : "#0c2a44", 2, 38] }; }
    c.inst(W.fish, 14, (i, P, Sc, Q) => { const a = c.t * 2.5 + i * 0.45; P.set(U + Math.cos(a) * 6, 1.5 + (i % 4) * 0.4, Math.sin(a) * 6); Q.setFromEuler(new THREE.Euler(0, -a + Math.PI, 0)); });
    const h = c.head(Y);
    if (c.t < 48.47) c.keys([{ t: 0, p: [4.5, 2.2, 4.5], l: [0.4, 0.8, 0.4], f: 34 }, { t: 3.5, p: [-4, 2.0, 4.8], l: [0.4, 0.8, 0.4], f: 34 }], [U, 0, 0]);
    else if (c.t < 50.21) c.at(h.clone().add(V(0.9, -0.35, 1.6)), h.clone().add(V(0, -0.45, 0)), 32, [-0.1, 0, -0.2]);
    else c.at(h.clone().add(V(0.35, 0.02, 1.25)), h, 30, [0, 0, -0.25]);
  }),
  // 14 — noite de lua cheia: a corda apodrece
  S(52.85, "underNight", (c) => {
    const W = c.W, Y = c.put("y0", U, underH(0, 0) - 0.55, 0, 0.4);
    const stand = seg01(c.t, 55.6, 56.3);
    c.pose(Y, { face: c.t > 55.3 ? "shock" : "neutral", legs: [-1.45 * (1 - stand), 0.15, -1.4 * (1 - stand), 0.25], armL: 0.25, armR: 0.25, fwdL: 0.3, fwdR: 0.3 });
    Y.root.position.y = underH(0, 0) - 0.55 * (1 - stand);
    W.wreckBits.visible = true; W.wreckBits.position.set(U + 2.2, 0.0, 1.8); W.wreckBits.rotation.set(0, 0.6, 0);
    Y.root.updateMatrixWorld(true);
    const a = Y.legR.tip.getWorldPosition(V(0, 0, 0)), b = V(U + 3.2, 0.3, 2.6);
    if (c.t < 55.25) c.rope(W.rope, a, b, 0.1, 0.03 * (1 - seg01(c.t, 54.0, 55.2) * 0.6));
    else { const m = a.clone().lerp(b, 0.45); c.rope(W.rope, a, m.clone().add(V(0, -0.25, 0)), 0.1, 0.014); c.rope(W.rope2, m.clone().add(V(0.1, -0.3, 0)), b, 0.05, 0.014); }
    W.moonGlow.visible = true; W.moonGlow.position.set(U - 4, 15.5, -10);
    for (const r of W.rays) { r.visible = true; (r.material as THREE.MeshBasicMaterial).opacity = 0.5; }
    if (c.t < 54.6) c.keys([{ t: 0, p: [0, 1.0, 6.5], l: [0, 6, -6], f: 40 }, { t: 1.7, p: [0, 0.9, 6.0], l: [0, 4, -6], f: 40 }], [U, 0, 0]);
    else c.at(V(U - 0.8, 1.4, 3.4), V(U + 0.6, 0.35, 0.9), 36, [0.1, 0, 0]);
  }),
  // 15 — anda pelo fundo, subindo a encosta do recife
  S(56.32, "underNight", (c) => {
    const W = c.W, z = 2 + c.k * 1.1, y = underH(0.0, z);
    const Y = c.put("y0", U, y, z, 0); c.pose(Y, { face: "neutral", walk: walkPh(c.k * 1.1, 1.0), stride: 0.8, lean: -0.1 });
    W.moonGlow.visible = true; W.moonGlow.position.set(U - 2, 15.5, z + 20);
    for (const r of W.rays) { r.visible = true; r.position.z = z - 2 + ((r.userData.ray as number) % 3) * 3; }
    c.inst(W.fish, 10, (i, P, Sc, Q) => { const a = c.t * 0.8 + i; P.set(U - 3 + Math.cos(a) * 2, 2.5 + (i % 3) * 0.4, z + Math.sin(a) * 3); Q.setFromEuler(new THREE.Euler(0, -a, 0)); });
    c.at(V(U + 2.6, y + 1.5, z + 3.2), V(U, y + 1.1, z), 34, [0.3, 0, 0.4]);
  }),
  // 16 — a cabeça sai da água numa praia que você nunca viu
  S(60.0, "moon", (c) => {
    const z = lerp(-15.5, -9.5, c.k / c.d), Y = c.put("y0", B, sandH(0, z), z, 0);
    c.pose(Y, { face: "shock", walk: walkPh(c.k * 2.0), stride: 0.7 }); c.noShadow.add(Y);
    c.keys([{ t: 0, p: [0.8, 0.6, -3], l: [0, 0.6, -14], f: 30 }, { t: c.d, p: [0.8, 0.7, -3.4], l: [0, 1.0, -10], f: 30 }], [B, 0, 0]);
    c.cfg = { ...c.cfg, sunDir: [0.05, 0.25, -1] };
  }, { amp: 0.12 }),
  // 17 — não morre, não adoece, não envelhece; toda ferida fecha
  S(62.89, "dawn", (c) => {
    const W = c.W, Y = c.put("y0", B + 0.5, sandH(0.5, 3) - 0.55, 3, Math.PI);
    const scr = c.t >= 69.68;
    c.pose(Y, { face: scr ? "shock" : c.t < 66 ? "worried" : "neutral", legs: [-1.45, 0.3, -1.45, 0.3], fwdL: 0.9, fwdR: 0.7, elbowL: 1.4, elbowR: 1.2, nod: 0.25, armL: 0.35 });
    if (scr) { const s = W.scratch; Y.armL.mid.add(s); s.visible = true; s.position.set(0, -0.12, 0.03); s.rotation.set(0, 0, 1.2); const u = 1 - seg01(c.t, 70.0, 70.9); s.scale.set(Math.max(0.01, u), 1, 1); }
    const h = c.head(Y);
    if (c.t < 66.06) c.keys([{ t: 0, p: [-5, 1.6, -4], l: [0.5, 1.2, 3], f: 32 }, { t: 3.17, p: [-4.2, 1.4, -3.2], l: [0.5, 1.1, 3], f: 30 }], [B, 0, 0]);
    else if (!scr) c.at(h.clone().add(V(-0.7, 0.05, -1.4)), h.clone().add(V(0, -0.05, 0)), 30, [0.15, 0, 0.15]);
    else { Y.root.updateMatrixWorld(true); const p = Y.armL.mid.getWorldPosition(V(0, 0, 0)); c.at(p.clone().add(V(-0.35, 0.35, -0.55)), p.clone().add(V(0, -0.08, 0)), 30); }
    c.cfg = { ...c.cfg, sunDir: [0.3, 0.15, -1] };
  }, { amp: 0.12 }),
  // 18 — a memória continua de gente: a onda apaga as pegadas
  S(71.19, "dawn", (c) => {
    const W = c.W, Y = c.put("y0", B + 1.0, sandH(1, 4), 4, Math.PI + 0.3);
    c.pose(Y, { face: "worried", tilt: 0.25, fwdR: 1.9, elbowR: 2.0, armR: 0.5 });
    const wash = seg01(c.t, 73.6, 75.4);
    W.footprints.forEach((f, i) => { const z = 0.3 + i * 0.32; if (z > 3.6) return; f.visible = true; f.position.set(B + 1.0 + (i % 2 ? 0.12 : -0.12) + z * 0.1, sandH(1, z) + 0.02, z); (f.material as THREE.MeshBasicMaterial).opacity = (1 - clamp01((wash * 4 - (3.6 - z)) * 1.5)) * 0.7; });
    if (c.t < 73.45) { const h = c.head(Y); c.at(h.clone().add(V(-0.9, -0.05, -1.8)), h.clone().add(V(0, -0.1, 0)), 30, [0.2, 0, 0]); }
    else c.keys([{ t: 2.26, p: [1.2, 0.9, 7.5], l: [1.0, 0.8, 1.0], f: 34, cut: true }, { t: c.d, p: [1.6, 1.1, 7.0], l: [1.0, 0.6, 1.0], f: 34 }], [B, 0, 0]);
    c.cfg = { ...c.cfg, sunDir: [0.3, 0.2, -1] };
  }, { amp: 0.14 }),
  // 19 — a vila: todo mundo corre, menos a velha
  S(76.32, "tropic", (c) => {
    const W = c.W, run = seg01(c.t, 78.0, 80.5);
    c.put("y0", B, sandH(0, 10), 10 + seg01(c.k, 0, 1.6) * 1.4, 0); c.pose("y0", { face: "smile", walk: c.k < 1.6 ? walkPh(c.k * 0.9) : undefined, armR: c.t > 78 ? 1.6 : 0.2, elbowR: 0.6 });
    const vs: [string, number, number][] = [["p0", -4, 17], ["p1", -1.6, 18.5], ["p2", 2.5, 17.5], ["p3", 4.5, 19], ["p4", -6, 19.5], ["p5", 6.5, 18]];
    vs.forEach(([k, x, z], i) => { const dir = Math.atan2(x * 0.6, 1); const d = run * (5 + i); c.put(k, B + x + Math.sin(dir) * d, sandH(x, z + d), z + Math.cos(dir) * d, run > 0 ? dir : Math.PI); c.pose(k, { face: run > 0 ? "shock" : "neutral", walk: run > 0 ? walkPh(d, 0.9) : undefined, stride: 1.3, armL: run > 0 ? 1.3 : 0.2, armR: run > 0 ? 1.3 : 0.2 }); });
    const V0 = c.put("velha", B + 0.3, sandH(0.3, 16), 16, Math.PI); c.pose(V0, { face: "neutral", fwdR: 0.3, elbowR: 0.5 }); V0.hold.add(W.paddle); W.paddle.visible = true; W.paddle.position.set(0, 0, 0); W.paddle.rotation.set(0.1, 0, 0);
    c.keys([{ t: 0, p: [1.5, 1.9, 5.5], l: [0, 1.5, 16], f: 34 }, { t: c.d, p: [1.2, 1.7, 7.5], l: [0, 1.4, 16], f: 32 }], [B, 0, 0]);
  }, { amp: 0.15, shadowR: 16 }),
  // 20 — ela não pergunta de onde você veio; pergunta pra onde quer ir
  S(82.89, "tropic", (c) => {
    const W = c.W, Y = c.put("y0", B + 0.3, sandH(0.3, 14.6), 14.6, 0); c.pose(Y, { face: c.t > 85 ? "smile" : "neutral" });
    const V0 = c.put("velha", B + 0.3, sandH(0.3, 15.7), 15.7, Math.PI);
    const point = c.t > 84.77; c.pose(V0, { face: point ? "smile" : "neutral", armR: point ? 1.1 : 0.2, fwdR: point ? 0.9 : 0.2, turn: point ? 0.35 : 0 });
    if (c.t < 84.77) { const h = c.head(V0); c.at(h.clone().add(V(-1.0, -0.1, -1.6)), h.clone().add(V(0, -0.1, 0)), 30); }
    else { const h = c.head(Y); c.at(h.clone().add(V(0.9, 0.0, 1.7)), h.clone().add(V(0, -0.15, 0)), 30); }
  }, { amp: 0.15 }),
  // 21 — a ler as estrelas que nascem sempre no mesmo ponto do horizonte
  S(87.11, "night", (c) => {
    const W = c.W;
    const Y = c.put("y0", B - 0.5, sandH(-0.5, 5) - 0.55, 5, Math.PI); c.pose(Y, { face: "shock", legs: [-1.45, 0.3, -1.45, 0.3], nod: -0.15 });
    const V0 = c.put("velha", B + 0.6, sandH(0.6, 5.2) - 0.52, 5.2, Math.PI - 0.15); c.pose(V0, { face: "smile", legs: [-1.45, 0.3, -1.45, 0.3], fwdR: c.t > 88.3 ? 2.4 : 0.3, elbowR: 0.1, nod: -0.15 });
    const u = seg01(c.t, 88.4, 92.6); W.starRise.visible = true; W.starRise.position.set(B + 2, lerp(1, 9, u) * 10, -120); W.starRise.scale.setScalar(2.2);
    W.fire.visible = true; W.fire.position.set(B + 2.8, sandH(2.8, 7.5), 7.5); W.fire.scale.setScalar(1); W.lamps[0].intensity = 6; W.lamps[0].color.set("#ffa050"); W.lamps[0].position.set(B + 2.8, sandH(2.8, 7.5) + 0.8, 7.5);
    c.keys([{ t: 0, p: [0.2, 1.0, 8.6], l: [0, 3.5, -30], f: 40 }, { t: c.d, p: [0.2, 0.85, 8.0], l: [0, 5, -30], f: 40 }], [B, 0, 0]);
    c.cfg = { ...c.cfg, sunDir: [0.5, 0.5, 0.4] };
  }, { amp: 0.15 }),
  // 22 — a sentir as ondas batendo no casco
  S(92.95, "day", (c) => {
    const W = c.W; c.float(W.canoeS.g, 0, 0, 0);
    const g = W.canoeS.g, dy = W.canoeS.deckY - 0.58;
    const Y = c.put("y0", 0.55, dy, 0.6, 0.5, g); c.pose(Y, { face: c.t > 95 ? "shock" : "neutral", legs: [-1.45, 0.4, -1.45, 0.4], armR: 1.0, fwdR: 0.5, elbowR: 0.4 });
    const V0 = c.put("velha", -0.1, dy, 0.0, 0.6, g); c.pose(V0, { face: "smile", legs: [-1.45, 0.4, -1.45, 0.4], fwdR: 1.0, armR: 0.6, elbowR: 0.6 });
    const sp = W.splash; c.show(sp, 0, 0, 0, 0, 1, g); sp.position.set(1.4, 0.2, 1.0); sp.children.forEach((d, i) => { const v = ((c.k * 0.8 + i * 0.07) % 1); d.position.set(0.2 + v * 0.5, Math.sin(v * Math.PI) * 0.5, (i - 7) * 0.12); d.scale.setScalar(0.5 * (1 - v)); });
    c.keys([{ t: 0, p: [3.2, 1.5, 3.4], l: [0.4, 0.75, 0.3], f: 32 }, { t: c.d, p: [2.9, 1.4, 2.9], l: [0.5, 0.7, 0.4], f: 30 }], [W.canoeS.g.position.x, 0, W.canoeS.g.position.z]);
  }, { amp: 0.4, flow: 0 }),
  // 23 — a seguir as aves que voltam pra terra no fim da tarde
  S(97.83, "sunset", (c) => {
    const W = c.W; c.flow = c.t * 1.5; c.float(W.canoeS.g, 0, 0, 0);
    const g = W.canoeS.g, dy = W.canoeS.deckY;
    c.put("y0", 0.45, dy, -0.6, 0, g); c.pose("y0", { face: "shock", nod: -0.15 });
    c.put("velha", -0.45, dy, -0.2, 0.1, g); c.pose("velha", { face: "smile", fwdR: 2.0, armR: 0.3, elbowR: 0.15, nod: -0.1 });
    const isl = W.islands[0]; c.show(isl, 30, 0, 160, 0, 1);
    W.birds.forEach((b, i) => { b.visible = true; const u = c.k * 0.08 + i * 0.012; b.position.set(-12 + i * 1.5 + u * 140 * 0.2, 9 + (i % 3) * 1.2, 6 + u * 120); b.rotation.set(0, 0.2, 0); const fl = Math.sin(c.t * 9 + i) * 0.5; b.getObjectByName("wl")!.rotation.z = fl; b.getObjectByName("wr")!.rotation.z = -fl; });
    c.keys([{ t: 0, p: [-0.6, 1.8, -5.5], l: [3, 4.5, 30], f: 36 }, { t: c.d, p: [-0.9, 1.7, -5.2], l: [4, 5, 30], f: 36 }]);
  }, { amp: 0.35 }),
  // 24 — a última aula: fecha seus olhos com a mão; o caminho não está no mar, está em você
  S(101.08, "sunset", (c) => {
    const Y = c.put("y0", B + 0.0, sandH(0, 3.0), 3.0, Math.PI / 2 - 0.55); c.pose(Y, { face: "neutral", blink: c.t > 102.2 && c.t < 106.5 ? 1 : 0 });
    const V0 = c.put("velha", B + 0.6, sandH(0.6, 3.0), 3.0, -Math.PI / 2 + 0.55);
    const cover = c.t > 101.9 && c.t < 106.5, chest = c.t >= 106.6;
    c.pose(V0, { face: chest ? "smile" : "proud", fwdR: cover ? 2.25 : chest ? 1.3 : 0.2, elbowR: cover ? 0.35 : chest ? 0.3 : 0.25, armR: cover ? 0.1 : 0.15, lean: cover ? -0.1 : 0 });
    const h = c.head(Y).add(V(0.3, -0.05, 0));
    if (c.t < 104.7) c.at(h.clone().add(V(0, -0.05, 2.6)), h.clone().add(V(0, -0.15, 0)), 30, [0, 0, -0.3]);
    else c.at(h.clone().add(V(0.0, -0.1, 1.9)), h.clone().add(V(0, -0.15, 0)), 30, [0, 0, -0.2]);
    c.cfg = { ...c.cfg, sunDir: [0.2, 0.1, -1] };
  }, { amp: 0.15 }),
  // 25 — a vila te dá um apelido: o que o mar devolveu
  S(107.81, "tropic", (c) => {
    c.put("y0", B, sandH(0, 8), 8, Math.PI); c.pose("y0", { face: "grin", armL: 0.4, armR: 2.0, elbowR: 0.4 });
    const vs: [string, number, number][] = [["p0", -1.8, 9.5], ["p1", -0.9, 10.3], ["p2", 0.9, 10.4], ["p3", 1.8, 9.6], ["p4", -2.6, 8.4], ["p5", 2.7, 8.6], ["kid", 0.3, 9.9]];
    vs.forEach(([k, x, z], i) => { const ry = Math.PI + Math.atan2(-x, 8 - z) * 0.3; c.put(k, B + x, sandH(x, z), z, ry); c.pose(k, { face: i % 2 ? "cheer" : "laugh", armL: 2.4 + Math.sin(c.t * 6 + i) * 0.2, armR: 2.4 + Math.cos(c.t * 6 + i) * 0.2, hop: Math.max(0, Math.sin(c.t * 7 + i)) * 0.12 }); });
    c.keys([{ t: 0, p: [1.0, 1.4, 4.2], l: [0, 1.4, 9], f: 36 }, { t: c.d, p: [-1.0, 1.5, 4.5], l: [0, 1.4, 9], f: 36 }], [B, 0, 0]);
  }, { amp: 0.15 }),
  // 26 — na frente nas viagens perigosas; se a canoa vira…
  S(111.74, "storm", (c) => {
    const W = c.W; c.flow = c.t * 2.5; c.amp = 1.4;
    const u = sm(seg01(c.t, 114.6, 115.6));
    c.float(W.canoeS.g, 0, 0, 0, Math.sin(u * Math.PI) * 1.2, 1.3); W.canoeS.g.rotation.z += u * Math.PI;
    if (u < 0.3) { const g = W.canoeS.g; c.put("y0", 1.15, 0.46, 1.8, 0, g); c.pose("y0", { face: "grin", armL: 0.9, armR: 0.9 }); c.put("p0", -0.5, W.canoeS.deckY, -1.4, 0, g); c.pose("p0", { face: "shock", armL: 1.2, armR: 1.2 }); }
    c.keys([{ t: 0, p: [7, 2.6, 7], l: [0, 1.2, 0], f: 36 }, { t: c.d, p: [8, 3, 5], l: [0, 1.0, 0], f: 36 }]);
  }, { amp: 1.4 }),
  // 27 — tudo bem: você volta andando
  S(116.3, "tropic", (c) => {
    const z = lerp(-7, -2.5, c.k / c.d), Y = c.put("y0", B, sandH(0, z), z, 0); c.noShadow.add(Y);
    c.pose(Y, { face: "grin", walk: walkPh(c.k * 3), armR: 2.3, elbowR: 0.4 });
    const vs: [string, number][] = [["p0", -3.6], ["p3", -2.6], ["kid", -1.7]];
    vs.forEach(([k, x], i) => { c.put(k, B + x, sandH(x, 3 + i * 0.3), 3 + i * 0.3, Math.PI); c.pose(k, { face: "laugh", armL: 0.6, armR: 0.6, lean: 0.1 * Math.sin(c.t * 8 + i) }); });
    c.keys([{ t: 0, p: [3, 1.4, 5.5], l: [0, 0.9, -4], f: 34 }, { t: c.d, p: [2.6, 1.3, 5.0], l: [0, 1.0, -2.5], f: 34 }], [B, 0, 0]);
  }, { amp: 0.2 }),
  // 28 — a velha morre; depois os filhos, depois os netos
  S(117.77, "night", (c) => {
    const W = c.W;
    W.stones.forEach((s, i) => { const at = [0, 118.91, 120.3][i]; if (c.t < at) return; const x = -1.0 + i * 1.0; c.show(s, B + x, sandH(x, 12), 12, 0, Math.min(1, (c.t - at) * 4) * (i ? 0.85 : 1)); });
    c.show(W.lei, B - 1.0, sandH(-1, 12) + 0.5, 12, 0, 1); W.lei.rotation.x = 0.3;
    const Y = c.put("y0", B - 0.4, sandH(-0.4, 10.6), 10.6, 0.1); c.pose(Y, { face: "sad", legs: [-1.6, 2.2, -0.2, 1.8], lean: -0.35, nod: 0.3 }); Y.root.position.y -= 0.32;
    W.fire.visible = true; W.fire.position.set(B + 1.6, sandH(1.6, 10.2), 10.2); W.lamps[0].intensity = 7; W.lamps[0].color.set("#ffa050"); W.lamps[0].position.set(B + 1.6, sandH(1.6, 10.2) + 0.8, 10.2);
    c.keys([{ t: 0, p: [-4.2, 1.4, 13.6], l: [-0.4, 0.75, 10.8], f: 34 }, { t: c.d, p: [-3.9, 1.3, 13.8], l: [-0.4, 0.75, 10.8], f: 32 }], [B, 0, 0]);
  }, { amp: 0.15 }),
  // 29 — cada geração olha mais torto pro rapaz que nunca fica velho
  S(121.47, "tropic", (c) => {
    const x = lerp(-4, 3, c.k / c.d); c.put("y0", B + x, sandH(x, 12), 12, Math.PI / 2); c.pose("y0", { face: "worried", walk: walkPh(c.k * 1.8) });
    const vs: [string, number, number][] = [["p1", -2.2, 15], ["p3", -1.3, 15.5], ["p4", 1.0, 15.3], ["p5", 2.0, 14.8]];
    vs.forEach(([k, x0, z], i) => { const ry = Math.atan2(x - x0, 12 - z); c.put(k, B + x0, sandH(x0, z), z, ry); c.pose(k, { face: i % 2 ? "smirk" : "angry", lean: 0.05, tilt: (i % 2 ? 1 : -1) * 0.2, fwdL: i === 1 ? 1.0 : 0, elbowL: 1.8 }); });
    c.keys([{ t: 0, p: [0.5, 1.5, 6.5], l: [0, 1.3, 14], f: 34 }, { t: c.d, p: [1.2, 1.5, 6.8], l: [0.5, 1.3, 14], f: 34 }], [B, 0, 0]);
  }, { amp: 0.15 }),
  // 30 — você pega uma canoa sozinho e vai ver onde o oceano acaba
  S(125.32, "sunset", (c) => {
    const W = c.W; const z = 10 + c.k * 2.2; c.float(W.canoeS.g, 0, z, 0);
    c.put("y0", 0.5, W.canoeS.deckY, 0.5, 0, W.canoeS.g); c.pose("y0", { face: "neutral" });
    c.keys([{ t: 0, p: [3, 2.2, z - 9], l: [0, 1.5, z], f: 34 }, { t: c.d, p: [0, 5, z - 22], l: [0, 3, z + 40], f: 38 }]);
    c.cfg = { ...c.cfg, sunDir: [0.0, 0.08, 1] };
  }, { amp: 0.3 }),
  // 31 — de ilha em ilha, o Pacífico vai ficando cheio de gente
  S(130.18, "day", (c) => {
    const W = c.W;
    W.islands.forEach((isl, i) => { const at = 131 + i * 0.9; const s = sm(seg01(c.t, at, at + 0.8)); if (s <= 0) return; c.show(isl, [-160, 40, 180, -60, 120][i], 0, [-80, -160, -40, 60, 90][i], 0, s); });
    c.float(W.canoe.g, -40, -60 + c.k * 3, 0.8); W.canoe.g.scale.setScalar(1.6);
    c.float(W.hoku.g, 90, -20 + c.k * 3, -0.6); W.hoku.g.scale.setScalar(1.4);
    c.keys([{ t: 0, p: [-40, 150, 220], l: [0, 0, -40], f: 40 }, { t: c.d, p: [10, 160, 230], l: [10, 0, -40], f: 40 }]); c.cam!.blur = 0; c.shadowR = 60;
  }, { amp: 0.4 }),
];
