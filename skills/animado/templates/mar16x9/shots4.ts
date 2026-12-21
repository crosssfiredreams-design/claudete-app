// Planos 7:25–10:39 — Endurance, o Trieste na Fossa das Marianas, a Hōkūleʻa e a última viagem.
import * as THREE from "three";
import type { Ctx, Shot } from "./scene";
import { R, sandH } from "./world";
import { V, lerp, sm, eo, seg01, clamp01 } from "./util";
import { S, walkPh } from "./shots1";
import { onDeck, FLOOR, floorY, smokeAt, flat } from "./shots2";
import * as P from "./props";
import { LOOKS } from "./sea";

const B = R.BEACH, I = R.ICE, D = R.DEEP, H = R.HOME;
const PX = B + 60; // cais do Havaí
const NAVY_DECK = 3.0;
const ice = (c: Ctx, k: string, x: number, z: number, ry: number, p = {}) => { const ch = c.put(k, I + x, 0.02, z, ry); c.pose(ch, p); return ch; };
const navyPut = (c: Ctx, k: string, x: number, z: number, ry: number, p = {}, dy = 0) => { const ch = c.put(k, x, NAVY_DECK + dy, z, ry, c.W.navy); c.pose(ch, p); return ch; };
const sphereScene = (c: Ctx, p1 = {}, p2 = {}) => {
  const W = c.W, x = D + 60; c.show(W.sphereIn, x, 1.0, 0, 0, 1);
  const A = c.put("piccard", x - 0.33, -0.25, -0.2, 0.25); c.pose(A, { sit: 1, face: "neutral", nod: 0.15, ...p1 }); A.root.scale.setScalar(1.0);
  const Bw = c.put("walsh", x + 0.33, -0.2, -0.2, -0.25); c.pose(Bw, { sit: 1, face: "neutral", ...p2 });
  c.noShadow.add(A); c.noShadow.add(Bw);
  W.lamps[2].intensity = 2.5; W.lamps[2].color.set("#ffe2b0"); W.lamps[2].distance = 4; W.lamps[2].position.set(x, 1.7, 0.2);
  return [A, Bw] as const;
};
const tear = (c: Ctx, k: string, on: boolean) => { if (!on) return; const W = c.W, h = c.head(k); W.tears.forEach((t, i) => { const u = (c.t * 0.5 + i * 0.5) % 1; t.visible = true; t.position.set(h.x + (i ? 0.13 : -0.13), h.y - 0.02 - u * 0.18, h.z + 0.27); }); };

export const SHOTS4: Shot[] = [
  // 87 — 1915: existe uma coisa pior que se afogar: ficar parado
  S(444.67, "polar", (c) => {
    const W = c.W; c.show(W.endurance.g, I, -0.2, 0, 0.3, 1); W.endurance.g.rotation.z = 0.04;
    c.keys([{ t: 0, p: [60, 14, 70], l: [0, 6, 0], f: 34 }, { t: c.d, p: [36, 8, 44], l: [0, 6, 0], f: 34 }], [I, 0, 0]); c.shadowR = 30;
  }),
  // 88 — o Endurance de Shackleton; o mar congela em volta; ninguém se move
  S(451.99, "ice", (c) => {
    const W = c.W; c.show(W.endurance.g, I, -0.2, 0, 0.3, 1); W.endurance.g.rotation.z = 0.04;
    const still = c.t > 460.2;
    const crew: [string, number, number, number][] = [["shack", 9.0, 3.5, -1.2], ["y5", 10.2, 5.0, -1.4], ["pol0", 8.2, 6.2, -1.6], ["pol1", 11.4, 2.6, -1.0], ["pol2", 12.0, 6.6, -1.8], ["pol3", 7.6, 1.6, -0.9]];
    crew.forEach(([k, x, z, r], i) => ice(c, k, x, z, c.t > 457.5 ? r + 1.9 : r, { face: i === 1 ? "neutral" : "worried", t: still ? 0 : undefined, blink: still ? 0 : undefined, armL: 0.3, armR: 0.3 }));
    c.inst(W.snow, 700, (i, p) => { const u = ((still ? 460.2 : c.t) * 0.2 + i * 0.0014) % 1; p.set(I + ((i * 7.31) % 30) - 2, 8 - u * 8, ((i * 3.7) % 26) - 8 + u * 2); });
    if (c.t < 457.5) c.keys([{ t: 0, p: [26, 3.5, 22], l: [4, 4, 2], f: 36 }, { t: 5.5, p: [22, 3.0, 20], l: [5, 3.5, 3], f: 36 }], [I, 0, 0]);
    else c.keys([{ t: 5.5, p: [15.5, 1.7, 9.8], l: [9.8, 1.4, 3.8], f: 34, cut: true }, { t: c.d, p: [15.0, 1.6, 9.2], l: [9.8, 1.4, 3.8], f: 32 }], [I, 0, 0]);
    c.shadowR = 18;
  }),
  // 89 — dez meses presos no gelo; o gelo esmaga o casco e o Endurance afunda
  S(461.57, "ice", (c) => {
    const W = c.W, u = sm(seg01(c.t, 462.5, 466.8));
    c.show(W.endurance.g, I, -0.2 - u * 7, 0, 0.3, 1); W.endurance.g.rotation.set(-u * 0.2, 0.3, 0.04 + u * 0.5);
    W.endurance.masts.forEach((m, i) => (m.rotation.z = u * (i - 1) * 0.3));
    ice(c, "y5", 10.5, 6.0, -1.9, { face: "shock" }); ice(c, "shack", 9.4, 4.4, -1.6, { face: "sad" }); ice(c, "pol1", 11.6, 3.6, -1.6, { face: "shock" });
    c.inst(W.snow, 300, (i, p) => { p.set(I + ((i * 7.31) % 30) - 2, 8 - ((c.t * 0.2 + i * 0.003) % 1) * 8, ((i * 3.7) % 26) - 8); });
    const sp = W.splash; c.show(sp, I + 1.5, 0, 1); sp.children.forEach((d, i) => { const v = ((c.t * 0.6 + i * 0.07) % 1); d.position.set(Math.cos(i) * (2 + v), v * 1.5, Math.sin(i) * (6 + v)); d.scale.setScalar(u * 0.8 * (1 - v)); (d as THREE.Mesh).visible = u > 0.05; });
    c.keys([{ t: 0, p: [24, 3.0, 20], l: [0, 3.5, 0], f: 36 }, { t: c.d, p: [22, 2.6, 18], l: [0, 1.5, 0], f: 36 }], [I, 0, 0]); c.shadowR = 24;
  }),
  // 90 — os vinte e oito homens sobrevivem
  S(467.08, "ice", (c) => {
    const W = c.W; c.show(W.tents, I + 2, 0, -2, 0, 1);
    const crew: [string, number, number][] = [["shack", -0.5, 3.2], ["y5", 0.6, 3.6], ["pol0", -1.5, 3.9], ["pol1", 1.6, 3.0], ["pol2", -2.4, 2.9], ["pol3", 2.6, 3.7]];
    crew.forEach(([k, x, z], i) => ice(c, k, x, z, 0, { face: i % 2 ? "smile" : "proud", armL: 0.3, armR: 0.3 }));
    c.keys([{ t: 0, p: [0.3, 1.6, 9.5], l: [0, 1.2, 2.5], f: 36 }, { t: c.d, p: [0.1, 1.6, 8.7], l: [0, 1.2, 2.5], f: 36 }], [I, 0, 0]);
  }),
  // 91 — Shackleton atravessa 1.300 km de mar tempestuoso num bote
  S(469.12, "storm", (c) => {
    const W = c.W, b = W.caird; c.flow = c.t * 2; c.float(b.g, 0, 0, 0.3, 0, 1.4);
    for (const [k, x, z, r] of [["shack", 0, -1.6, 0], ["pol0", 0, 0.2, 0], ["pol1", 0, 1.7, Math.PI]] as [string, number, number, number][]) { const ch = c.put(k, x, -0.2, z, r, b.g); c.pose(ch, { sit: 1, face: k === "shack" ? "angry" : "worried", lean: Math.sin(c.t * 2 + x) * 0.1 }); c.noShadow.add(ch); }
    c.inst(W.drips, 60, (i, p) => { const u = (c.t * 1.2 + i * 0.017) % 1; p.set(b.g.position.x + Math.sin(i * 7) * 3, b.g.position.y + 0.5 + Math.sin(u * Math.PI) * 2, b.g.position.z + Math.cos(i * 3) * 3 + u * 2); });
    c.keys([{ t: 0, p: [5.5, 2.0, 6.5], l: [0, 0.8, 0], f: 36 }, { t: c.d, p: [6.5, 2.6, 4.5], l: [0, 0.8, 0], f: 36 }], [b.g.position.x, 0, b.g.position.z]);
  }, { amp: 1.6 }),
  // 92 — ele conta os homens: estão todos lá; conta você duas vezes; o único sem queimadura de frio
  S(474.86, "ice", (c) => {
    const row: [string, number][] = [["pol0", -2.4], ["pol2", -1.2], ["y5", 0], ["pol3", 1.2], ["pol1", 2.4]];
    const twice = c.t > 478.25 && c.t < 481.43, close = c.t >= 481.43;
    row.forEach(([k, x]) => ice(c, k, x, 0, 0, { face: k === "y5" ? (twice ? "smirk" : "smile") : "worried", armL: 0.25, armR: 0.25, tilt: k === "y5" ? 0 : Math.sin(c.t * 30 + x) * 0.03 }));
    const sx = twice ? Math.sin((c.t - 478.25) * 6) * 0.35 + 0.15 : lerp(-3.0, 3.0, seg01(c.t, 475.0, 477.9));
    ice(c, "shack", sx, 2.0, Math.PI - 0.5, { face: twice ? "shock" : "talk", mouth: twice ? 0 : c.talk(), fwdR: 1.45, elbowR: 0.15, walk: twice ? undefined : c.t * 1.3, stride: 0.6 });
    if (!close) c.keys([{ t: 0, p: [4.8, 1.9, 6.4], l: [0, 1.2, 0.8], f: 38 }, { t: 6.5, p: [4.4, 1.85, 6.0], l: [0, 1.2, 0.8], f: 38 }], [I, 0, 0]);
    else { const h = c.head("y5"); c.at(h.clone().add(V(0.2, -0.1, 1.6)), h.clone().add(V(0.25, -0.15, 0)), 32); }
  }),
  // 93 — 2022: encontram o Endurance a mais de três mil metros, quase intacto
  S(484.37, "deep", (c) => {
    const W = c.W; c.show(W.endurance.g, D, 0.6, 0, 0.3, 1); W.endurance.g.rotation.set(0.04, 0.3, 0.08);
    W.endurance.masts.forEach((m, i) => (m.rotation.z = i === 1 ? 0 : 0.25 * (i - 1)));
    const rz = lerp(-14, -4, c.k / c.d); c.show(W.rov, D + 6, 5.5, rz, 0.2, 1); W.rov.rotation.set(0.3, -0.9, 0);
    for (let i = 0; i < 2; i++) { const S0 = W.spots[i]; S0.intensity = 260; S0.distance = 50; S0.angle = 0.6; S0.position.set(D + 6 + i * 0.6 - 0.3, 5.2, rz); S0.target.position.set(D - 1, 2.0, rz - 4 + i * 5); S0.color.set("#dfefff"); }
    W.lamps[2].intensity = 30; W.lamps[2].distance = 30; W.lamps[2].color.set("#8fb8e8"); W.lamps[2].position.set(D - 6, 8, -14);
    c.inst(W.bubbles, 80, (i, p) => { p.set(D + ((i * 7.3) % 30) - 12, ((i * 3.1 + c.t * 0.2) % 10), ((i * 5.7) % 30) - 15); });
    c.keys([{ t: 0, p: [-9, 4.5, -22], l: [-2, 2.5, -7], f: 38 }, { t: c.d, p: [-7, 4, -19], l: [-2, 2.3, -7], f: 36 }], [D, 0, 0]);
  }, { sea: false }),
  // 94 — você vê o vídeo e reconhece o seu beliche
  S(490.93, "home", (c) => {
    const W = c.W; c.show(W.lap, H, 0.79, -1.65, 0, 1);
    const see = c.t > 492.3;
    const Y = c.put("y8", H, -0.09, -0.78, Math.PI); c.pose(Y, { sit: 1, face: see ? "laugh" : "shock", fwdR: see ? 1.45 : 0.8, elbowR: see ? 0.1 : 1.1, fwdL: 0.8, elbowL: 1.1, lean: -0.1 });
    W.lamps[0].intensity = 2.2; W.lamps[0].color.set("#8fb8ff"); W.lamps[0].distance = 3; W.lamps[0].position.set(H, 1.05, -1.4);
    W.lamps[1].intensity = 1.2; W.lamps[1].color.set("#ffcf8a"); W.lamps[1].position.set(H - 1.6, 2.0, 0.6);
    if (c.t < 492.3) { const h = c.head(Y); c.at(h.clone().add(V(0.85, 0.05, -1.15)), h.clone().add(V(0, -0.1, 0)), 34); }
    else c.keys([{ t: 1.37, p: [-0.6, 1.7, -0.55], l: [0, 0.92, -1.75], f: 30, cut: true }, { t: c.d, p: [-0.55, 1.65, -0.65], l: [0, 0.92, -1.75], f: 28 }], [H, 0, 0]);
  }),
  // 95 — 1960: o navio de apoio da Marinha perto de Guam
  S(494.18, "day", (c) => {
    const W = c.W; c.float(W.navy, 0, 0, 0, 0, 0.3); c.show(W.islands[4], 160, 0, 260, 0, 2.2); W.islands[4].scale.y = 0.7;
    navyPut(c, "y6", 1.6, -8, -0.4, { face: "smile" }); navyPut(c, "navy0", -1.2, -10, 0.5, {}); navyPut(c, "navy1", 0.5, -12, 0, {});
    c.keys([{ t: 0, p: [-40, 10, -34], l: [0, 4, 0], f: 34 }, { t: c.d, p: [-34, 8, -40], l: [0, 4, -2], f: 34 }]); c.shadowR = 30;
  }, { amp: 0.3 }),
  // 96 — Piccard e Walsh entram no Trieste, pra descer até a Fossa das Marianas
  S(500.22, "day", (c) => {
    const W = c.W; c.float(W.navy, 0, 0, 0, 0, 0.3); c.show(W.islands[4], 160, 0, 260, 0, 2.2); W.islands[4].scale.y = 0.7;
    const dive = sm(seg01(c.t, 510.0, 512.0));
    c.float(W.trieste, -14, -6, 0, -0.9 - dive * 4, 0.4);
    if (dive < 0.4) { for (const [k, z, r] of [["piccard", 1.2, -Math.PI / 2], ["walsh", -0.4, -Math.PI / 2]] as [string, number, number][]) { const ch = c.put(k, 0.2, 2.0, z, r, W.trieste); c.pose(ch, { face: "proud", armR: c.t > 505 ? 2.3 + Math.sin(c.t * 8) * 0.2 : 0.2 }); } }
    navyPut(c, "y6", -3.6, -6, -Math.PI / 2, { face: "smile", armR: c.t > 505 ? 2.2 : 0.2 }, 0);
    if (c.t < 505) c.keys([{ t: 0, p: [-30, 9, 18], l: [-8, 2, -6], f: 34 }, { t: 4.8, p: [-28, 8, 14], l: [-8, 2, -6], f: 34 }]);
    else c.keys([{ t: 4.8, p: [-22, 3.3, -1.5], l: [-14, 2.3, -5.6], f: 34, cut: true }, { t: c.d, p: [-23, 3.6, -3], l: [-14, 1.8, -6], f: 34 }]);
  }, { amp: 0.3 }),
  // 97 — lá embaixo, a pressão é mais de mil vezes maior; talvez consiga te matar
  S(511.99, "deep", (c) => {
    const W = c.W;
    if (c.t < 515.91) {
      const y = 40 - c.k * 2.5; c.show(W.trieste, D + 40, y, 0, 0.4, 1); W.lamps[2].intensity = 25; W.lamps[2].distance = 25; W.lamps[2].color.set("#9fc0e8"); W.lamps[2].position.set(D + 46, y + 3, 7);
      for (let i = 0; i < 2; i++) { const S0 = W.spots[i]; S0.intensity = 60; S0.distance = 30; S0.angle = 0.45; S0.position.set(D + 40 + (i ? 0.9 : -0.9), y - 3.1, 0.7); S0.target.position.set(D + 40 + (i ? 2 : -2), y - 15, 4); }
      c.inst(W.bubbles, 90, (i, p) => { p.set(D + 40 + ((i * 7.3) % 20) - 10, y - 10 + ((i * 3.1 + c.k * 3) % 22), ((i * 5.7) % 20) - 10); });
      c.keys([{ t: 0, p: [12, -5, 14], l: [0, -2, 0], f: 40 }, { t: 3.9, p: [10, -6, 12], l: [0, -3, 0], f: 40 }], [D + 40, y, 0]);
      c.sea = false;
    } else {
      c.cfg = LOOKS.day;
      c.float(W.navy, 0, 0, 0, 0, 0.3);
      const Y = navyPut(c, "y6", -3.6, -6, -Math.PI / 2, { face: "worried", nod: 0.25 });
      const h = c.head(Y); c.at(h.clone().add(V(-1.6, -0.1, 0.9)), h.clone().add(V(0, -0.2, 0)), 32, [0.2, 0, 0]);
      c.sea = true; c.amp = 0.3;
    }
  }, { sea: false }),
  // 98 — você pede pra ir junto; a cabine só cabe duas pessoas
  S(519.46, "day", (c) => {
    const W = c.W;
    if (c.t < 520.97) {
      c.float(W.navy, 0, 0, 0, 0, 0.3);
      const Y = navyPut(c, "y6", -1.0, -8, Math.PI / 2 - 0.4, { face: "talk", mouth: c.talk(), fwdR: 0.8, elbowR: 0.6 });
      const Wl = navyPut(c, "walsh", 0.0, -8, -Math.PI / 2 + 0.4, { face: "neutral" });
      const m = c.head(Y).add(c.head(Wl)).multiplyScalar(0.5); c.at(m.clone().add(V(0.2, -0.15, 2.4)), m.clone().add(V(0, -0.2, 0)), 32);
    } else {
      c.sea = false;
      sphereScene(c, { face: "smirk", armL: 0.1, armR: 0.1 }, { face: "smile", armL: 0.1, armR: 0.1, fwdL: 0.3 });
      c.at(V(D + 60, 1.0, 0.82), V(D + 60, 0.85, -0.2), 64, [0, 0, 0.05]);
    }
  }, { amp: 0.3 }),
  // 99 — você fica no convés, olhando a água; quase cinco horas de descida
  S(523.16, "day", (c) => {
    const W = c.W; c.float(W.navy, 0, 0, 0, 0, 0.3);
    const Y = navyPut(c, "y6", -2.7, -6, -Math.PI / 2, { ...FLOOR, face: "worried", nod: 0.35, fwdL: 0.3, fwdR: 0.3 }, floorY);
    const a = lerp(0.9, -0.9, c.k / c.d); c.cfg = { ...c.cfg, sunDir: [Math.sin(a), 0.3 + Math.cos(a) * 0.5, 0.4] };
    const h = c.head(Y); c.at(h.clone().add(V(1.5, 0.6, 2.2)), h.clone().add(V(-0.6, -0.4, 0)), 34, [0, 0.2, 0]);
  }, { amp: 0.3 }),
  // 100 — a mais de nove mil metros, uma das janelas racha com um estrondo
  S(527.99, "deep", (c) => {
    const W = c.W, bang = c.t > 531.0, j = bang ? Math.exp(-(c.t - 531) * 3) : 0;
    if (c.t < 531.6) {
      const y = 30 - c.k * 1.5; c.show(W.trieste, D + 40, y, 0, 0.4, 1); W.lamps[2].intensity = 20; W.lamps[2].distance = 20; W.lamps[2].color.set("#9fc0e8"); W.lamps[2].position.set(D + 44, y + 1, 6); W.trieste.position.x += Math.sin(c.t * 50) * 0.08 * j;
      for (let i = 0; i < 2; i++) { const S0 = W.spots[i]; S0.intensity = 60; S0.distance = 30; S0.position.set(D + 40 + (i ? 0.9 : -0.9), y - 3.1, 0.7); S0.target.position.set(D + 40 + (i ? 2 : -2), y - 15, 4); }
      c.keys([{ t: 0, p: [5, -2.6, 6], l: [0, -2.9, 0.6], f: 34 }, { t: c.d, p: [4.5, -2.7, 5.5], l: [0, -2.9, 0.6], f: 34 }], [D + 40, y, 0]);
      if (c.cam) c.cam.pos.add(V(Math.sin(c.t * 43) * 0.1 * j, Math.sin(c.t * 37) * 0.1 * j, 0));
    } else {
      const [A, Bw] = sphereScene(c, { face: "shock", armL: 1.3, armR: 1.3 }, { face: "shock", armL: 1.3, armR: 1.3, lean: 0.15 });
      c.show(W.crack, D + 60, 1.05, 0.955, Math.PI, 0.9); void A; void Bw;
      c.at(V(D + 60, 1.0, 0.82), V(D + 60, 0.85, -0.2), 64);
      if (c.cam) c.cam.pos.add(V(Math.sin(c.t * 43) * 0.04 * j, Math.sin(c.t * 37) * 0.04 * j, 0));
    }
  }, { sea: false }),
  // 101 — chegam ao fundo, a quase onze mil metros, e comem barra de chocolate no frio
  S(533.05, "deep", (c) => {
    const W = c.W;
    if (c.t < 536.5) {
      c.show(W.trieste, D + 40, 4.2, 0, 0.4, 1); W.lamps[2].intensity = 25; W.lamps[2].distance = 25; W.lamps[2].color.set("#9fc0e8"); W.lamps[2].position.set(D + 46, 8, 7);
      for (let i = 0; i < 2; i++) { const S0 = W.spots[i]; S0.intensity = 60; S0.distance = 30; S0.position.set(D + 40 + (i ? 0.9 : -0.9), 1.2, 0.7); S0.target.position.set(D + 40 + (i ? 2 : -2), 0, 5); }
      W.smoke.forEach((s, i) => { if (i > 11) return; const u = clamp01(c.k / 3) ; s.visible = true; s.position.set(D + 40 + Math.cos(i) * (1 + u * 4), 0.4 + u * 1.2 + (i % 3) * 0.3, Math.sin(i) * (1 + u * 4)); s.scale.setScalar(1.2 + u * 3); (s.material as THREE.MeshBasicMaterial).color.set("#8a8478"); (s.material as THREE.MeshBasicMaterial).opacity = 0.55 * (1 - u * 0.6); });
      c.keys([{ t: 0, p: [10, 3, 11], l: [0, 2.2, 0], f: 38 }, { t: 3.4, p: [9, 2.6, 10], l: [0, 2.0, 0], f: 38 }], [D + 40, 0, 0]);
    } else {
      const [A, Bw] = sphereScene(c, { face: "grin", fwdR: 2.3, elbowR: 2.1, armR: 0.2 }, { face: "laugh", fwdL: 2.3, elbowL: 2.1, armL: 0.2 });
      A.hold.add(W.chocos[0]); W.chocos[0].visible = true; W.chocos[0].position.set(0, -0.03, 0.04);
      Bw.holdL.add(W.chocos[1]); W.chocos[1].visible = true; W.chocos[1].position.set(0, -0.03, 0.04);
      c.show(W.crack, D + 60, 1.05, 0.955, Math.PI, 0.9);
      W.breath.forEach((b, i) => { const h = c.head(i % 2 ? Bw : A); const u = (c.t * 0.6 + i * 0.33) % 1; b.visible = true; b.position.set(h.x, h.y - 0.05 + u * 0.2, h.z + 0.32 + u * 0.3); b.scale.setScalar(0.1 + u * 0.25); (b.material as THREE.MeshBasicMaterial).opacity = 0.5 * (1 - u); });
      c.at(V(D + 60, 1.0, 0.82), V(D + 60, 0.85, -0.2), 64);
    }
  }, { sea: false }),
  // 102 — quando o Trieste volta, você abraça os dois como se fossem seus filhos
  S(540.29, "day", (c) => {
    const W = c.W; c.float(W.navy, 0, 0, 0, 0, 0.3);
    navyPut(c, "piccard", -1.9, -7.7, Math.PI - 0.5, { face: "laugh", fwdR: 0.9, armR: 0.5, lean: -0.1 });
    navyPut(c, "y6", -1.45, -8.0, Math.PI, { face: "laugh", fwdL: 1.1, fwdR: 1.1, armL: 0.7, armR: 0.7, elbowL: 0.6, elbowR: 0.6 });
    navyPut(c, "walsh", -1.0, -7.7, Math.PI + 0.5, { face: "grin", fwdL: 0.9, armL: 0.5, lean: -0.1 });
    c.float(W.trieste, -14, -6, 0, -0.9, 0.4);
    const p = c.wp(W.navy, [-1.45, NAVY_DECK + 1.3, -8.2]); c.at(p.clone().add(V(0.3, 0.1, -3.0)), p, 32, [0.3, 0, 0.2]);
  }, { amp: 0.3 }),
  // 103 — pela primeira vez em três mil anos, você teve medo: de ficar lá embaixo pra sempre, sozinho, acordado
  S(544.22, "night", (c) => {
    const W = c.W;
    if (c.t < 549.65) {
      c.float(W.navy, 0, 0, 0, 0, 0.2);
      const Y = navyPut(c, "y6", -2.9, -6, -Math.PI / 2, { face: c.t > 548.6 ? "shock" : "worried", nod: 0.3 });
      W.lamps[0].intensity = 2.5; W.lamps[0].color.set("#ffd8a0"); W.lamps[0].position.copy(c.wp(W.navy, [-1.5, NAVY_DECK + 2.5, -6]));
      const h = c.head(Y); c.at(h.clone().add(V(-1.4, -0.05, 0.4)), h.clone().add(V(0, -0.1, 0)), 30, [0.5, 0, 0]);
    } else {
      c.sea = false; c.cfg = { ...c.cfg, ...ABYSS };
      const Y = c.put("y6", D - 60, 0.1, 0, 0.3); c.pose(Y, { face: "worried", blink: 0, armL: 0.2, armR: 0.2 });
      W.spots[0].intensity = 25; W.spots[0].distance = 18; W.spots[0].angle = 0.18; W.spots[0].position.set(D - 60, 14, 0); W.spots[0].target.position.set(D - 60, 0, 0);
      c.keys([{ t: 5.43, p: [-58.6, 1.5, 3.0], l: [-60, 1.2, 0], f: 32 }, { t: c.d, p: [-52, 9, 16], l: [-60, 0.8, 0], f: 34 }], [D, 0, 0]);
    }
  }, { amp: 0.2 }),
  // 104 — 1976: um cais do Havaí; a Hōkūleʻa zarpa pro Taiti
  S(553.52, "tropic", (c) => {
    const W = c.W; const pier = W.sets.BEACH.getObjectByName("pier")!; (pier.getObjectByName("banner") as THREE.Object3D).visible = false; (pier.getObjectByName("sale") as THREE.Object3D).visible = false;
    c.float(W.hoku.g, PX + 6, lerp(-26, -46, c.k / c.d), Math.PI, 0, 0.6);
    [["mau", 0.6, -4.0], ["crowd1", -0.6, -3.0]].forEach(([k, x, z]) => { const ch = c.put(k as string, x as number, W.hoku.deckY, z as number, 0, W.hoku.g); c.pose(ch, { face: "proud", armR: 2.3 }); });
    c.put("y7", PX + 0.6, 1.6, -8, Math.PI + 0.3); c.pose("y7", { face: "smile", armR: 2.3 + Math.sin(c.t * 8) * 0.2 });
    ["crowd0", "crowd2", "crowd3", "crowd4", "crowd5"].forEach((k, i) => { c.put(k, PX - 1.2 + (i % 2) * 2.2, 1.6, -4 - i * 1.6, Math.PI + (i % 2 ? 0.4 : -0.3)); c.pose(k, { face: i % 2 ? "cheer" : "smile", armR: 2.2 + Math.sin(c.t * 7 + i) * 0.3, armL: i % 2 ? 2.2 : 0.3 }); });
    c.keys([{ t: 0, p: [PX + 3.5, 3.4, 4], l: [PX + 3, 2.0, -30], f: 36 }, { t: c.d, p: [PX + 3.2, 3.6, 3], l: [PX + 4, 2.4, -40], f: 36 }]);
  }, { amp: 0.25 }),
  // 105 — sem bússola, sem mapa, sem relógio: estrelas, ondas e aves
  S(560.25, "night", (c) => {
    const W = c.W; c.flow = c.t * 2; c.float(W.hoku.g, 0, 0, 0, 0, 0.6);
    const M = c.put("mau", 0.5, W.hoku.deckY, -2.4, 0.2, W.hoku.g); c.pose(M, { ...FLOOR, face: "neutral", fwdR: 2.35, elbowR: 0.1, armR: 0.2, nod: -0.25 }); M.root.position.y = W.hoku.deckY + floorY;
    c.put("crowd1", -0.6, W.hoku.deckY, -0.5, 0, W.hoku.g); c.pose("crowd1", { face: "smile" });
    if (c.t > 564.4) W.birds.forEach((b, i) => { if (i > 3) return; b.visible = true; b.position.set(-6 + i * 1.2 + c.k * 2, 8 + (i % 2), 18 + i); const fl = Math.sin(c.t * 9 + i) * 0.5; b.getObjectByName("wl")!.rotation.z = fl; b.getObjectByName("wr")!.rotation.z = -fl; });
    const h = c.head(M); c.at(h.clone().add(V(1.0, -0.2, 2.4)), h.clone().add(V(0, 0.2, 0)), 36, [0, 0, -0.3]);
    c.cfg = { ...c.cfg, sunDir: [0.4, 0.5, 0.6] };
  }, { amp: 0.4 }),
  // 106 — muita gente achou que os povos do Pacífico só chegaram nas ilhas por acidente
  S(566.82, "dawn", (c) => {
    const W = c.W; c.flow = c.t * 2.5; c.float(W.hoku.g, 0, 0, 0, 0, 0.6);
    c.put("mau", 0.5, W.hoku.deckY, -2.4, 0, W.hoku.g); c.put("crowd1", -0.6, W.hoku.deckY, -0.5, 0, W.hoku.g);
    c.keys([{ t: 0, p: [30, 10, 30], l: [0, 3, 0], f: 34 }, { t: c.d, p: [20, 6, 36], l: [0, 3, 4], f: 34 }]); c.shadowR = 20;
  }, { amp: 0.4 }),
  // 107 — chega no Taiti trinta e quatro dias depois
  S(572.18, "tropic", (c) => {
    const W = c.W; c.float(W.hoku.g, B + 2, lerp(-30, -16, c.k / c.d), 0, 0, 0.6);
    c.put("mau", 0.5, W.hoku.deckY, 1.6, 0, W.hoku.g); c.pose("mau", { face: "proud", armR: 2.3 });
    ["p0", "p1", "p2", "p3", "p4", "p5", "kid", "crowd0", "crowd3"].forEach((k, i) => { const x = -5 + i * 1.3, z = 2.5 + (i % 3) * 0.9; c.put(k, B + x, sandH(x, z), z, Math.PI + (x * 0.05)); c.pose(k, { face: i % 2 ? "cheer" : "laugh", armL: 2.3 + Math.sin(c.t * 7 + i) * 0.3, armR: 2.3 + Math.cos(c.t * 6 + i) * 0.3, hop: Math.max(0, Math.sin(c.t * 7 + i)) * 0.1 }); });
    c.keys([{ t: 0, p: [3, 1.8, 7.5], l: [2, 2.2, -18], f: 36 }, { t: c.d, p: [2, 2.0, 8.0], l: [2, 2.2, -14], f: 36 }], [B, 0, 0]);
  }, { amp: 0.25 }),
  // 108 — você chora no cais; não lembra o nome dela… mas lembra das estrelas
  S(580.03, "sunset", (c) => {
    const W = c.W; const pier = W.sets.BEACH.getObjectByName("pier")!; (pier.getObjectByName("banner") as THREE.Object3D).visible = false; (pier.getObjectByName("sale") as THREE.Object3D).visible = false;
    if (c.t < 584.25 || c.t >= 588.03) {
      const up = c.t >= 588.03;
      if (up) c.cfg = { ...c.cfg, ...NIGHT_SKY };
      const Y = c.put("y7", PX + 0.4, 1.6, -10, Math.PI + 0.2); c.pose(Y, { face: up ? "smile" : "sad", nod: up ? -0.45 : 0.15 });
      tear(c, "y7", true);
      const h = c.head(Y);
      if (!up) c.at(h.clone().add(V(-0.6, -0.05, -1.5)), h.clone().add(V(0, -0.1, 0)), 30, [0, 0, 0.2]);
      else c.at(h.clone().add(V(-0.5, -0.55, -1.3)), h.clone().add(V(0, 0.4, -1)), 34, [0, -0.1, 0.2]);
    } else {
      c.cfg = { ...c.cfg, ...NIGHT_SKY };
      const V0 = c.put("velha", B + 0.6, sandH(0.6, 5.2) - 0.52, 5.2, Math.PI - 0.15); c.pose(V0, { face: "smile", legs: [-1.45, 0.3, -1.45, 0.3], fwdR: 2.4, elbowR: 0.1, nod: -0.15 });
      const Y0 = c.put("y0", B - 0.5, sandH(-0.5, 5) - 0.55, 5, Math.PI); c.pose(Y0, { face: "shock", legs: [-1.45, 0.3, -1.45, 0.3], nod: -0.15 });
      W.starRise.visible = true; W.starRise.position.set(B + 2, 70, -120); W.starRise.scale.setScalar(2.2);
      c.keys([{ t: 4.22, p: [0.2, 1.0, 8.6], l: [0, 3.5, -30], f: 40 }, { t: 7.8, p: [0.2, 0.9, 8.1], l: [0, 4.5, -30], f: 40 }], [B, 0, 0]);
    }
  }, { amp: 0.2 }),
  // 109 — 2026: a Hōkūleʻa faz cinquenta anos; você compra uma canoa pequena
  S(590.2, "tropic", (c) => {
    const W = c.W; const pier = W.sets.BEACH.getObjectByName("pier")!; (pier.getObjectByName("banner") as THREE.Object3D).visible = true; (pier.getObjectByName("sale") as THREE.Object3D).visible = c.t > 595.9;
    if (c.t < 595.93) {
      c.float(W.hoku.g, PX + 7, -14, Math.PI / 2, 0, 0.4);
      ["crowd0", "crowd1", "crowd2", "crowd3", "crowd4", "crowd5", "crowd6"].forEach((k, i) => { c.put(k, PX - 1.4 + (i % 3) * 1.3, 1.6, 2 - Math.floor(i / 3) * 1.4, Math.PI + 0.3); c.pose(k, { face: "cheer", armL: 2.3 + Math.sin(c.t * 7 + i) * 0.3, armR: 2.3, hop: Math.max(0, Math.sin(c.t * 7 + i)) * 0.1 }); });
      c.put("y8", PX + 1.3, 1.6, 0.6, Math.PI - 0.2); c.pose("y8", { face: "smile", armR: 2.0 });
      c.keys([{ t: 0, p: [PX + 2.2, 3.6, -9.5], l: [PX - 2, 3.0, 4], f: 38 }, { t: 5.7, p: [PX + 1.5, 3.4, -8.5], l: [PX - 2, 3.0, 4], f: 38 }]);
    } else {
      c.float(W.canoeS.g, PX + 4.2, -3.5, 0, 0, 0.4);
      c.put("y8", PX + 1.2, 1.6, -2.6, Math.PI / 2 - 1.0); c.pose("y8", { face: "grin", fwdR: 0.9, elbowR: 0.3 });
      c.put("crowd5", PX + 2.2, 1.6, -2.4, -Math.PI / 2 + 1.0); c.pose("crowd5", { face: "smile", fwdR: 0.9, elbowR: 0.3 });
      c.keys([{ t: 5.73, p: [PX + 1.7, 2.9, 1.4], l: [PX + 1.7, 2.4, -2.6], f: 34, cut: true }, { t: c.d, p: [PX + 1.7, 2.9, 1.0], l: [PX + 1.7, 2.4, -2.6], f: 34 }]);
    }
  }, { amp: 0.25 }),
  // 110 — desliga o celular
  S(598.76, "sunset", (c) => {
    const W = c.W; const Y = c.put("y8", PX + 1.2, 1.6, -2.6, Math.PI); c.pose(Y, { face: "smirk", fwdR: 1.6, elbowR: 1.4, nod: 0.3 });
    const h = c.head(Y); W.ph.visible = true; W.ph.position.copy(h).add(V(0.0, -0.5, -0.6)); W.ph.rotation.set(-Math.PI / 2, 0, 0); W.ph.scale.setScalar(1);
    (W.ph.getObjectByName("screen") as THREE.Mesh).material = new THREE.MeshBasicMaterial({ map: c.t < 599.25 ? W.phoneScreens.home : W.phoneScreens.off, toneMapped: false });
    const p = W.ph.position.clone(); c.at(p.clone().add(V(0.06, 0.42, 0.16)), p, 34);
  }, { amp: 0.25 }),
  // 111 — e sai do Havaí sozinho, de noite, rumo ao Taiti
  S(599.86, "night", (c) => {
    const W = c.W; const pier = W.sets.BEACH.getObjectByName("pier")!; (pier.getObjectByName("banner") as THREE.Object3D).visible = true; (pier.getObjectByName("sale") as THREE.Object3D).visible = false;
    pier.children.forEach((o) => { if (o.name === "win") ((o as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = 1; });
    const z = lerp(-8, -30, c.k / c.d); c.float(W.canoeS.g, PX + 4.5, z, Math.PI, 0, 0.5);
    c.put("y8", 0.5, W.canoeS.deckY, -0.4, 0, W.canoeS.g); c.pose("y8", { face: "neutral" });
    W.lamps[3].intensity = 4; W.lamps[3].color.set("#ffcf8a"); W.lamps[3].distance = 20; W.lamps[3].position.set(PX, 4, 0);
    c.keys([{ t: 0, p: [PX - 0.5, 2.6, 2.5], l: [PX + 4.5, 1.5, -14], f: 34 }, { t: c.d, p: [PX - 0.3, 2.8, 2.0], l: [PX + 4.5, 1.5, -26], f: 34 }]);
  }, { amp: 0.2 }),
  // 112 — no meio do oceano, liga o celular: "sem sinal". Você ri.
  S(603.63, "moon", (c) => {
    const W = c.W; c.float(W.canoeS.g, 0, 0, 0, 0, 0.5);
    const laugh = c.t > 607.9;
    const Y = c.put("y8", 0.3, W.canoeS.deckY + floorY, -0.6, 0, W.canoeS.g); c.pose(Y, { ...FLOOR, face: laugh ? "laugh" : "neutral", fwdR: 1.6, elbowR: 1.4, nod: laugh ? -0.1 : 0.3 });
    const hh = c.head(Y), ph = hh.clone().add(c.wp(c.W.canoeS.g, [0, 0, 0.6]).sub(c.wp(c.W.canoeS.g, [0, 0, 0]))).add(V(0, -0.5, 0)); W.ph.visible = true; W.ph.position.copy(ph); W.ph.rotation.set(-Math.PI / 2, Math.PI, 0, "YXZ"); W.ph.rotation.set(-Math.PI / 2, 0, Math.PI);
    (W.ph.getObjectByName("screen") as THREE.Mesh).material = new THREE.MeshBasicMaterial({ map: W.phoneScreens.on, toneMapped: false });
    W.lamps[0].intensity = 1.4; W.lamps[0].color.set("#9fc0ff"); W.lamps[0].distance = 1.6; W.lamps[0].position.copy(W.ph.position).add(V(0, 0.15, 0));
    if (!laugh) { const p = W.ph.position.clone(); c.at(p.clone().add(V(0.06, 0.42, -0.16)), p, 34); }
    else { const h = c.head(Y); c.at(h.clone().add(V(0.4, -0.1, 1.5)), h.clone().add(V(0, -0.15, 0)), 30, [0, 0, -0.2]); }
  }, { amp: 0.35 }),
  // 113 — em três mil anos, foi a primeira vez que você não estava perdido
  S(608.84, "moon", (c) => {
    const W = c.W; c.flow = c.t * 1.2; c.float(W.canoeS.g, 0, 0, 0, 0, 0.5);
    c.put("y8", 0.3, W.canoeS.deckY + floorY, -0.6, 0, W.canoeS.g); c.pose("y8", { ...FLOOR, face: "smile", nod: -0.3 });
    c.keys([{ t: 0, p: [-14, 5, -18], l: [0, 6, 20], f: 42 }, { t: c.d, p: [-16, 7, -24], l: [0, 10, 30], f: 44 }]); c.cam!.blur = 0;
    c.cfg = { ...c.cfg, sunDir: [-0.2, 0.35, 1] };
  }, { amp: 0.35 }),
  // 114 — na trigésima noite: fecha os olhos e sente as ondas; tem uma ilha ali na frente
  S(612.99, "night", (c) => {
    const W = c.W; c.flow = c.t * 1.2; c.float(W.canoeS.g, 0, 0, 0, 0, 0.5);
    const dawn = c.t > 617.29; if (dawn) c.cfg = { ...c.cfg, ...DAWNISH };
    const Y = c.put("y8", 0.75, W.canoeS.deckY + floorY, 0.2, 0.4, W.canoeS.g); c.pose(Y, { ...FLOOR, face: c.t > 618.9 ? "smile" : "neutral", blink: c.t < 618.9 ? 1 : 0, armR: 0.9, fwdR: 0.2, elbowR: 0.2 });
    if (dawn) { c.show(W.islands[2], 20, 0, 420, 0, 1.6); W.birds.forEach((b, i) => { if (i > 4) return; b.visible = true; b.position.set(-4 + i * 1.6 + c.k, 10 + (i % 2), 40 + i * 2); const fl = Math.sin(c.t * 9 + i) * 0.5; b.getObjectByName("wl")!.rotation.z = fl; b.getObjectByName("wr")!.rotation.z = -fl; }); }
    const h = c.head(Y);
    if (!dawn) c.at(h.clone().add(V(0.9, 0.0, 1.9)), h.clone().add(V(0, -0.15, 0)), 32, [0, 0, -0.2]);
    else c.keys([{ t: 4.3, p: [-1.0, 2.0, -3.5], l: [3, 4, 60], f: 36, cut: true }, { t: c.d, p: [-0.8, 2.1, -3.0], l: [3, 4.5, 60], f: 36 }]);
  }, { amp: 0.35 }),
  // 115 — abre o diário e escreve: o caminho não está no mar
  S(620.61, "dawn", (c) => {
    const W = c.W; c.float(W.canoeS.g, 0, 0, 0, 0, 0.3);
    const Y = c.put("y8", 0.3, W.canoeS.deckY + floorY, -0.9, 0, W.canoeS.g); c.pose(Y, { ...FLOOR, face: "smile", fwdR: 1.05, elbowR: 0.9, fwdL: 0.8, elbowL: 1.0, nod: 0.45 });
    Y.hold.add(W.quill); W.quill.visible = true; W.quill.scale.setScalar(0);
    const Dg = W.diary; c.show(Dg.g, 0.3, W.canoeS.deckY + 0.02, 0.35, Math.PI, 1.0, W.canoeS.g); c.noShadow.add(Y);
    const n = Math.floor(seg01(c.t, 621.5, 627.0) * 6);
    Dg.setPages(PAGES_END.l, PAGES_END.r[n]);
    const p = c.wp(Dg.g); c.at(p.clone().add(V(-0.1, 0.62, -0.38)), p.clone().add(V(0, 0, 0.02)), 32, [0, -0.05, 0]);
  }, { amp: 0.25 }),
  // 116 — e você? aceitaria viver pra sempre no mar?
  S(627.63, "dawn", (c) => {
    const W = c.W; c.flow = c.t * 1.2; c.float(W.canoeS.g, 0, 0, 0, 0, 0.5);
    c.put("y8", 0.3, W.canoeS.deckY + floorY, -0.6, 0, W.canoeS.g); c.pose("y8", { ...FLOOR, face: "smile" });
    c.show(W.islands[2], 20, 0, 420, 0, 1.6);
    c.keys([{ t: 0, p: [3, 2.5, -6], l: [0, 1.2, 2], f: 34 }, { t: c.d, p: [-20, 40, -60], l: [10, 0, 80], f: 40 }]); c.shadowR = 14;
  }, { amp: 0.3 }),
];

const WORRY_DAY = {};
const ABYSS = { top: "#000000", hor: "#000000", fog: ["#000000", 4, 30] as [string, number, number], hemi: ["#2a3a5a", "#000000", 0.25] as [string, string, number], sun: ["#6a8ab8", 0.2] as [string, number] };
const NIGHT_SKY = { top: "#04060f", hor: "#1a2444", stars: 1, sunAmt: 0, fog: ["#141c34", 60, 700] as [string, number, number], sun: ["#9fb4ff", 1.0] as [string, number], hemi: ["#5a6aa8", "#141018", 0.5] as [string, string, number], sea: ["#0c1a32", "#3a5a8a"] as [string, string] };
const DAWNISH = { top: "#2d3f7a", hor: "#f0a07a", stars: 0.3, sunAmt: 1.2, sunDir: [0.1, 0.06, 1] as [number, number, number], sun: ["#ffc89a", 1.8] as [string, number], sea: ["#22406a", "#8aa0c0"] as [string, string] };
const full = "O caminho não está no mar.";
export const PAGES_END = {
  l: P.pageTex(["", "Dia 30."], { size: 44 }),
  r: [0, 1, 2, 3, 4, 5, 6].map((i) => { const s = full.slice(0, Math.round((i / 6) * full.length)); const words = s.split(" "); const lines: string[] = []; let L = ""; for (const w of words) { if ((L + " " + w).trim().length > 14) { lines.push(L.trim()); L = w; } else L += " " + w; } if (L.trim()) lines.push(L.trim()); return P.pageTex(["", ...lines], { size: 46 }); }),
};
