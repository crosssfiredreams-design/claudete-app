// Montagem do vídeo longo: tudo vem de plano.json e legendas.json
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import "@fontsource/anton/400.css";
import "@fontsource/barlow-condensed/700.css";
import { Cena, H, W, clamp, lerp, montar, outExpo, ss } from "../motor";
import { Escolha, bifurcacao } from "../pecas";
import { GloboS, globo } from "./globo";
import { MarS, mar } from "./mar";
import { objeto } from "./objetos";
import P from "./plano.json";
import LEG from "./legendas.json";
import IMGS from "./imgs.json";

const FPS = 30, q = (s: number) => Math.round(s * FPS);
export const arq = (n: string) => (IMGS as Record<string, { src: string; r: number }>)[n];
type Dados = any;

export const Tres: React.FC<{ tipo: string; d: Dados; ini: number; dur: number }> = ({ tipo, d, ini, dur }) => {
  const criar = useMemo<() => Cena>(() => (tipo === "g" ? globo(d as GloboS, ini) : tipo === "s" ? mar(d as MarS, ini) : tipo === "o" ? objeto(d.n, d.muda) : bifurcacao(ini, true, d as Escolha)), [tipo, d, ini]);
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null), gl = useRef<ReturnType<typeof montar> | null>(null);
  useLayoutEffect(() => { gl.current = montar(ref.current!, criar); return () => { gl.current?.fechar(); gl.current = null; }; }, [criar]);
  useLayoutEffect(() => { gl.current?.desenhar({ t: f / FPS, dur }, f); }, [criar, f, dur]);
  return <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />;
};
export const Foto: React.FC<{ src: string; style: React.CSSProperties }> = ({ src, style }) => { // só libera o quadro com a imagem pronta
  const ref = useRef<HTMLImageElement>(null), [h] = useState(() => delayRender("foto " + src));
  useEffect(() => { ref.current!.decode().catch(() => undefined).then(() => requestAnimationFrame(() => requestAnimationFrame(() => continueRender(h)))); }, [h]);
  return <Img ref={ref} src={src} style={style} />;
};
const ESTREITO = "M1590 895 C1500 860 1420 880 1340 900 S1200 975 1130 1010 S1050 1070 1040 1150 S1035 1330 985 1400 S850 1440 780 1400 S600 1270 540 1225 S330 1110 250 1060 S80 965 10 930";
const Imagem: React.FC<{ d: Dados; dur: number }> = ({ d, dur }) => {
  const t = useCurrentFrame() / FPS, a = arq(d.n), k = ss(-0.3, 1.1, t / dur), [cx, cy, l] = d.de.map((v: number, j: number) => lerp(v, d.ate[j], k)), w = W / l, h = w * a.r;
  return <AbsoluteFill style={{ background: "#0a0d10", overflow: "hidden" }}>
    <div style={{ position: "absolute", width: w, height: h, left: clamp(W / 2 - cx * w, W - w, 0), top: clamp(H / 2 - cy * h, H - h, 0), filter: d.f ?? "contrast(1.06) saturate(1.08) brightness(.9)" }}>
      <Foto src={staticFile(a.src)} style={{ width: "100%", height: "100%", display: "block" }} />
      {d.rota && <svg viewBox="0 0 1680 2184" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
        {[["#1a0d00", 24], ["#ffb52e", 12]].map(([c, e]) => <path key={c} d={ESTREITO} pathLength={1} fill="none" stroke={c as string} strokeWidth={e as number} strokeLinecap="round" strokeDasharray="1 1" strokeDashoffset={1 - ss(0.02, 0.8, t / dur)} />)}
      </svg>}
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.6)), linear-gradient(180deg, rgba(0,0,0,.45), transparent 40%)" }} />
  </AbsoluteFill>;
};
const LUZ: Record<string, string> = { magalhaes: "sepia(.45) contrast(1.15) brightness(.92)", elcano: "contrast(1.08) brightness(1.35)", elcano2: "contrast(1.05) brightness(1.1)", manuel: "contrast(1.05) brightness(1.02)", carlos: "contrast(1.05) brightness(1.15)" };
const Retrato: React.FC<{ d: Dados; dur: number }> = ({ d, dur }) => {
  const t = useCurrentFrame() / FPS, k = t / dur, src = staticFile(arq(d.n).src), z = d.z ? 1.22 : 1.04;
  return <AbsoluteFill style={{ background: "#0d1014", overflow: "hidden" }}>
    <Foto src={src} style={{ position: "absolute", width: "120%", left: "-10%", top: "-60%", filter: "blur(38px) brightness(.32) sepia(.5)" }} />
    <div style={{ position: "absolute", right: 0, top: 0, width: 1200, height: H, overflow: "hidden", WebkitMaskImage: "linear-gradient(90deg, transparent, #000 38%)", transform: `translateX(${(1 - outExpo(t / 0.5)) * 160}px)` }}>
      <Foto src={src} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 18%", transform: `scale(${z + k * 0.1})`, transformOrigin: "55% 35%", filter: LUZ[d.n] }} />
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 65% 45%, transparent 40%, rgba(0,0,0,.6))" }} />
  </AbsoluteFill>;
};

type Lin = [string, number, string, number?];
const Titulo: React.FC<{ x: any }> = ({ x: [a, b, pos, ls] }) => {
  const t = useCurrentFrame() / FPS; if (t < a || t > b + 0.12) return null; const esq = pos === "e";
  return <div style={{ position: "absolute", top: esq ? 230 : 64, left: esq ? 110 : 0, right: esq ? undefined : 0, textAlign: esq ? "left" : "center", opacity: 1 - clamp((t - b) / 0.12), transform: `scale(${1 + (t - a) * 0.008})`, transformOrigin: esq ? "0 50%" : "50% 0" }}>
    {(ls as Lin[]).map(([tx, tam, cor, em], i) => { const s = em ?? a + i * 0.09, k = outExpo((t - s) / 0.35); return <div key={i} style={{ fontFamily: "Anton", fontSize: tam, lineHeight: 1.2, color: cor, whiteSpace: "nowrap", opacity: clamp((t - s) / 0.06), transform: `scale(${1.35 - 0.35 * k})`, transformOrigin: esq ? "0 50%" : "50% 50%", WebkitTextStroke: "10px rgba(4,12,20,.92)", paintOrder: "stroke fill", textShadow: "0 7px 0 rgba(0,0,0,.5), 0 0 34px rgba(0,0,0,.6)" }}>{tx}</div>; })}
  </div>;
};
const Placar: React.FC = () => { // cinco navios, riscando os perdidos
  const t = useCurrentFrame() / FPS, j = P.placar.find(([a, b]) => t >= a && t < b); if (!j) return null;
  return <div style={{ position: "absolute", bottom: 190, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 34, padding: "16px 0 12px", background: "linear-gradient(90deg, transparent, rgba(4,12,20,.72) 28%, rgba(4,12,20,.72) 72%, transparent)" }}>
    {(P.perdas as [string, number][]).map(([n, p], i) => { const s = clamp((t - p - 0.25) / 0.2), pop = outExpo((t - j[0] - i * 0.05) / 0.3), foi = t - p > 6; return <div key={i} style={{ position: "relative", width: 150, textAlign: "center", transform: `scale(${pop})` }}>
      <svg viewBox="0 0 100 100" style={{ width: 118, height: 118, opacity: 1 - 0.6 * s, filter: "drop-shadow(0 4px 6px rgba(0,0,0,.8))" }}><path d="M8 66 H92 L80 88 H22 Z" fill="#b8692f" /><path d="M48 8 V64" stroke="#f3e3c2" strokeWidth="5" /><path d="M53 12 Q88 34 82 58 H53 Z M43 20 Q16 40 18 58 H43 Z" fill="#fff4dc" /></svg>
      <svg viewBox="0 0 100 100" style={{ position: "absolute", left: 16, top: 0, width: 118, height: 118, transform: `scale(${foi ? 1 : 2.2 - 1.2 * s})`, opacity: s }}><path d="M18 18 L82 82 M82 18 L18 82" stroke="#ff4530" strokeWidth="13" strokeLinecap="round" /></svg>
      <div style={{ fontFamily: "'Barlow Condensed'", fontWeight: 700, fontSize: 30, lineHeight: 1, color: s > 0.5 ? "#ff8a78" : "#fff", WebkitTextStroke: "6px #04101a", paintOrder: "stroke fill", whiteSpace: "nowrap" }}>{n}</div>
    </div>; })}
  </div>;
};
const FORTES = new Set("MORREU REBELADO GÊNIO TEIMOSO LOUCURA OESTE FORTUNA NÃO ESPANHA PROBLEMÃO 1519 PRISIONEIRO INIMIGO FRIO BOMBA MOTIM MORTO VIROU EXECUTADO ELCANO GIGANTES PATAGÔNIA TEMPESTADE DESTRÓI PASSAGEM LABIRINTO FOGO FOGE VOLTAR SEGUIR PACÍFICO ERRADO APODRECE SERRAGEM COURO RATO ESCORBUTO TERRA MACTAN LAPU-LAPU LUTADO MORRE ARMADILHA QUEIMAM CRAVO VICTORIA ACABOU QUARTA-FEIRA QUINTA DIA FOME VOLTAVA SEGUIA 1.500 49".split(" "));
const Legenda: React.FC = () => {
  const t = useCurrentFrame() / FPS, l = LEG.find((x) => t >= x.a && t < x.b); if (!l) return null;
  return <div style={{ position: "absolute", left: 0, right: 0, bottom: 70, textAlign: "center", fontFamily: "'Barlow Condensed'", fontWeight: 700, fontSize: 70, lineHeight: 1 }}>
    {l.x.map(([p, em], i) => <span key={i} style={{ display: "inline-block", margin: "0 9px", color: FORTES.has((p as string).replace(/[!?.,]/g, "")) ? "#ffc02e" : "#fff", opacity: t >= (em as number) - 0.05 ? 1 : 0, transform: `scale(${1 + 0.14 * Math.exp(-Math.max(0, t - (em as number)) * 14)})`, WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textShadow: "0 4px 10px rgba(0,0,0,.6)" }}>{p}</span>)}
  </div>;
};

export const Longo: React.FC = () => {
  const [ok, setOk] = useState(false), [h] = useState(() => delayRender("fontes")), t = useCurrentFrame() / FPS;
  useEffect(() => { Promise.all(["100px Anton", "700 60px 'Barlow Condensed'"].map((x) => document.fonts.load(x, "AÉÃÇ0"))).then(() => setOk(true)); }, []);
  useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  if (!ok) return <AbsoluteFill style={{ background: "#000" }} />;
  return <Montagem t={t} />;
};
const Montagem: React.FC<{ t: number }> = ({ t }) => {
  const f = useCurrentFrame();
  useLayoutEffect(() => { // espera o navegador montar a tela antes da foto (evita quadro preto ou repetido)
    const h = delayRender("tela " + f); let solto = false; const solta = () => { if (!solto) { solto = true; continueRender(h); } };
    requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(solta))); return solta;
  }, [f]);
  const clarao = Math.max(0, ...P.impactos.map((x) => (t >= x ? Math.exp(-(t - x) * 11) : 0)));
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {P.planos.map(({ a, b, t: tipo, d }, i) => (
        <Sequence key={i} name={`${i + 1} ${tipo}`} from={q(a)} durationInFrames={q(b) - q(a)}>
          {tipo === "r" ? <Retrato d={d} dur={b - a} /> : tipo === "i" ? <Imagem d={d} dur={b - a} /> : <Tres tipo={tipo} d={d} ini={a} dur={b - a} />}
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: "#fff", opacity: clarao * 0.22 }} />
      {P.titulos.map((x, i) => <Titulo key={i} x={x} />)}
      <Placar /><Legenda />
      <AbsoluteFill style={{ background: "#000", opacity: clamp((t - P.total + 0.5) / 0.45) }} />
      <Audio src={staticFile("longo/mix.wav")} />
    </AbsoluteFill>
  );
};
