import { SHOTS1 } from "./shots1";
import { SHOTS2 } from "./shots2";
import { SHOTS3 } from "./shots3";
import { SHOTS4 } from "./shots4";
import type { Shot } from "./scene";
export const SHOTS: Shot[] = [...SHOTS1, ...SHOTS2, ...SHOTS3, ...SHOTS4].sort((a, b) => a.a - b.a);
const ramp = (t: number, a: number, b: number) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const BLACK: [number, number, number, number][] = [[-1, -1, 0, 0.4], [29.2, 30.0, 30.45, 31.0], [36.95, 37.2, 37.85, 38.1], [38.85, 39.05, 39.6, 39.8], [638.2, 638.9, 999, 999]];
const WHITE: [number, number][] = [];
const SUB: [number, number][] = [[283.0, 289.4], [633.0, 639.5]];
/** sobreposições 2D: preto (apagões), branco (flashes) e o botão de inscrição */
export const OVERLAY = (t: number) => {
  let black = 0; for (const [a, b, c, d] of BLACK) black = Math.max(black, Math.min(ramp(t, a, b), 1 - ramp(t, c, d)));
  let white = 0; for (const [a, d] of WHITE) if (t >= a && t < a + d) white = Math.max(white, 1 - (t - a) / d);
  let sub = -1; for (const [a, b] of SUB) if (t >= a && t < b) sub = t - a;
  return { black, white, sub };
};
