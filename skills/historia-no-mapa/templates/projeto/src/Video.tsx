import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import "@fontsource/anton/400.css";
import "@fontsource/barlow-condensed/700.css";
import { Cena, H, W, clamp, lerp, montar, outExpo, ss } from "./motor";
import { globo } from "./globo";
import { bifurcacao } from "./pecas";
import T from "./tempo.json";
import LEG from "./legendas.json";

const FPS = 30, q = (s: number) => Math.round(s * FPS);

const Mapa: React.FC<{ nome: string; ini: number; dur: number }> = ({ nome, ini, dur }) => {
  const criar = useMemo<() => Cena>(() => (nome.startsWith("escolha") ? bifurcacao(ini, nome === "escolha2") : globo(nome, ini)), [nome, ini]);
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null), gl = useRef<ReturnType<typeof montar> | null>(null);
  useLayoutEffect(() => { gl.current = montar(ref.current!, criar); return () => { gl.current?.fechar(); gl.current = null; }; }, [criar]);
  useLayoutEffect(() => { gl.current?.desenhar({ t: f / FPS, dur }, f); }, [criar, f, dur]);
  return <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />;
};

// só libera a foto do quadro depois que a imagem estiver pronta de verdade
const Foto: React.FC<{ src: string; style: React.CSSProperties }> = ({ src, style }) => {
  const ref = useRef<HTMLImageElement>(null), [h] = useState(() => delayRender("foto " + src));
  useEffect(() => { ref.current!.decode().catch(() => undefined).then(() => requestAnimationFrame(() => requestAnimationFrame(() => continueRender(h)))); }, [h]);
  return <Img ref={ref} src={src} style={style} />;
};

// imagem antiga: a câmera passeia de um enquadramento (centro x, centro y, largura; 0 a 1) para outro
type Enq = [number, number, number];
const IMG: Record<string, { r: number; de: Enq; ate: Enq; filtro?: string }> = {
  mapa_pacifico: { r: 2771 / 4001, de: [0.72, 0.62, 0.52], ate: [0.3, 0.42, 0.52], filtro: "contrast(1.08) saturate(1.1)" },
  satelite: { r: 2600 / 2000, de: [0.62, 0.46, 0.8], ate: [0.5, 0.56, 1], filtro: "contrast(1.08) brightness(1.12)" },
  mapa_estreito: { r: 2936 / 3825, de: [0.56, 0.2, 0.5], ate: [0.56, 0.24, 0.4], filtro: "sepia(.5) contrast(1.1) brightness(.55)" },
  victoria: { r: 1538 / 2522, de: [0.5, 0.48, 0.86], ate: [0.5, 0.44, 0.6], filtro: "contrast(1.05) saturate(1.1) brightness(.72)" },
};
const ESTREITO = "M1590 895 C1500 860 1420 880 1340 900 S1200 975 1130 1010 S1050 1070 1040 1150 S1035 1330 985 1400 S850 1440 780 1400 S600 1270 540 1225 S330 1110 250 1060 S80 965 10 930";
const Imagem: React.FC<{ nome: string; dur: number }> = ({ nome, dur }) => {
  const t = useCurrentFrame() / FPS, i = IMG[nome], k = ss(-0.3, 1.1, t / dur), [cx, cy, l] = i.de.map((v, j) => lerp(v, i.ate[j], k)), w = W / l, h = w * i.r;
  return <AbsoluteFill style={{ background: "#0a0d10", overflow: "hidden" }}>
    <div style={{ position: "absolute", width: w, height: h, left: clamp(W / 2 - cx * w, W - w, 0), top: clamp(H / 2 - cy * h, H - h, 0), filter: i.filtro }}>
      <Foto src={staticFile(`img/${nome}.jpg`)} style={{ width: "100%", height: "100%", display: "block" }} />
      {nome === "satelite" && <svg viewBox="0 0 1680 2184" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
        {[["#1a0d00", 24], ["#ffb52e", 12]].map(([c, e]) => <path key={c} d={ESTREITO} pathLength={1} fill="none" stroke={c as string} strokeWidth={e as number} strokeLinecap="round" strokeDasharray="1 1" strokeDashoffset={1 - ss(0.05, 0.85, t / dur)} />)}
      </svg>}
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,.55))" }} />
  </AbsoluteFill>;
};

const Retrato: React.FC<{ nome: string; dur: number }> = ({ nome, dur }) => {
  const k = useCurrentFrame() / FPS / dur, src = staticFile(`img/${nome}.jpg`);
  return <AbsoluteFill style={{ background: "#0d1014", overflow: "hidden" }}>
    <Foto src={src} style={{ position: "absolute", width: "120%", left: "-10%", top: "-60%", filter: "blur(38px) brightness(.32) sepia(.5)" }} />
    <div style={{ position: "absolute", right: 0, top: 0, width: 1200, height: H, overflow: "hidden", WebkitMaskImage: "linear-gradient(90deg, transparent, #000 38%)" }}>
      <Foto src={src} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 22%", transform: `scale(${1.04 + k * 0.09})`, transformOrigin: "55% 35%", filter: nome === "magalhaes" ? "sepia(.45) contrast(1.15) brightness(.92)" : "contrast(1.08) brightness(1.35)" }} />
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 65% 45%, transparent 40%, rgba(0,0,0,.6))" }} />
  </AbsoluteFill>;
};

type Lin = [string, number, string, number?];
const Titulo: React.FC<{ a: number; b: number; ls: Lin[]; top: number; left?: number }> = ({ a, b, ls, top, left }) => {
  const t = useCurrentFrame() / FPS; if (t < a || t > b + 0.2) return null;
  return <div style={{ position: "absolute", top, left: left ?? 0, right: left === undefined ? 0 : undefined, textAlign: left === undefined ? "center" : "left", opacity: 1 - clamp((t - b) / 0.2), transform: `scale(${1 + (t - a) * 0.008})`, transformOrigin: left === undefined ? "50% 50%" : "0 50%" }}>
    {ls.map(([x, tam, cor, em], i) => { const s = em ?? a + i * 0.09, k = outExpo((t - s) / 0.4); return <div key={i} style={{ fontFamily: "Anton", fontSize: tam, lineHeight: 1.22, color: cor, whiteSpace: "nowrap", opacity: clamp((t - s) / 0.08), transform: `translateY(${(1 - k) * 40}px)`, textShadow: "0 6px 0 rgba(0,0,0,.55), 0 0 34px rgba(0,0,0,.8)" }}>{x}</div>; })}
  </div>;
};

// placar dos cinco navios
const Placar: React.FC = () => {
  const t = useCurrentFrame() / FPS; if (!T.placar.some(([a, b]) => t >= a && t < b)) return null;
  return <div style={{ position: "absolute", top: 56, right: 70, display: "flex", gap: 16 }}>
    {T.perdas.map((p, i) => { const s = clamp((t - p) / 0.25), pop = outExpo((t - 10.9 - i * 0.1) / 0.4); return <div key={i} style={{ position: "relative", width: 92, height: 92, transform: `scale(${pop})` }}>
      <svg viewBox="0 0 100 100" style={{ width: 92, height: 92, opacity: 1 - 0.65 * s, filter: "drop-shadow(0 4px 6px rgba(0,0,0,.7))" }}><path d="M8 66 H92 L80 88 H22 Z" fill="#b8692f" /><path d="M48 8 V64" stroke="#f3e3c2" strokeWidth="5" /><path d="M53 12 Q88 34 82 58 H53 Z M43 20 Q16 40 18 58 H43 Z" fill="#fff4dc" /></svg>
      <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: 0, transform: `scale(${2 - s})`, opacity: s }}><path d="M18 18 L82 82 M82 18 L18 82" stroke="#ff4530" strokeWidth="13" strokeLinecap="round" /></svg>
    </div>; })}
  </div>;
};
const Dias: React.FC = () => { // contador da travessia do Pacífico
  const t = useCurrentFrame() / FPS; if (t < 38.6 || t > 44.25) return null; const m = Math.min(3, 1 + Math.floor(ss(38.6, 40.4, t) * 2.999));
  return <div style={{ position: "absolute", left: 90, top: 70, fontFamily: "Anton", color: "#fff", textShadow: "0 6px 0 rgba(0,0,0,.55), 0 0 30px #000" }}><span style={{ fontSize: 190, color: "#ffb52e", lineHeight: 1 }}>{m === 3 ? "+3" : m}</span><span style={{ fontSize: 84, marginLeft: 22 }}>{m === 1 ? "MÊS" : "MESES"} NO MAR</span></div>;
};

const FORTES = new Set(["MORREU", "MOTIM", "TEMPESTADE", "CINCO", "240", "1519", "PASSAGEM", "FOGE", "VOLTADO?", "VIVESSE", "COURO", "PODRE", "GUERRA", "MACTAN", "ERRO", "CONFIANÇA", "ELCANO", "DEZOITO", "FRENTE?", "TRÊS"]);
const Legenda: React.FC = () => {
  const t = useCurrentFrame() / FPS, l = LEG.find((x) => t >= x.a && t < x.b); if (!l) return null;
  return <div style={{ position: "absolute", left: 0, right: 0, bottom: 74, textAlign: "center", fontFamily: "'Barlow Condensed'", fontWeight: 700, fontSize: 64, lineHeight: 1 }}>
    {l.x.map(([p, em], i) => <span key={i} style={{ display: "inline-block", margin: "0 8px", color: FORTES.has(p as string) ? "#ffc02e" : "#fff", opacity: t >= (em as number) - 0.05 ? 1 : 0, WebkitTextStroke: "9px #000", paintOrder: "stroke fill", textShadow: "0 4px 10px rgba(0,0,0,.6)" }}>{p}</span>)}
  </div>;
};

const O = "#ffc02e", B = "#ffffff", V = "#ff5a3c";
export const Video: React.FC = () => {
  const [ok, setOk] = useState(false), [h] = useState(() => delayRender("fontes")), t = useCurrentFrame() / FPS;
  useEffect(() => { Promise.all(["100px Anton", "700 60px 'Barlow Condensed'"].map((x) => document.fonts.load(x, "AÉÃÇ0"))).then(() => setOk(true)); }, []);
  useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  if (!ok) return <AbsoluteFill style={{ background: "#000" }} />;
  const pl = T.planos as [number, number, string, string][], clarao = Math.max(...T.impactos.map((x) => (t >= x ? Math.exp(-(t - x) * 11) : 0)));
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {pl.map(([a, b, tipo, nome], i) => (
        <Sequence key={i} name={nome} from={q(a)} durationInFrames={q(b) - q(a)}>
          {tipo === "m" ? <Mapa nome={nome} ini={a} dur={b - a} /> : tipo === "r" ? <Retrato nome={nome} dur={b - a} /> : <Imagem nome={nome} dur={b - a} />}
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: "#fff", opacity: clarao * 0.25 }} />
      <Titulo a={0.15} b={3.0} top={250} left={110} ls={[["O HOMEM", 120, B], ["MAIS FAMOSO", 170, O], ["DA VOLTA AO MUNDO", 104, B]]} />
      <Titulo a={6.75} b={8.6} top={110} left={110} ls={[["1519", 260, O]]} />
      <Titulo a={10.9} b={14.3} top={80} left={110} ls={[["5 NAVIOS", 130, B], ["≈ 240 HOMENS", 130, O, 12.5]]} />
      <Titulo a={15.2} b={18.3} top={90} left={110} ls={[["ILHAS DAS ESPECIARIAS", 110, B], ["PELO OESTE", 150, O, 17.1]]} />
      <Titulo a={31.8} b={35.25} top={70} ls={[["E SE ELE TIVESSE VOLTADO?", 120, O]]} />
      <Titulo a={36.1} b={38.0} top={680} ls={[["ESTREITO DE ???", 170, O]]} />
      <Titulo a={41.9} b={44.1} top={330} left={90} ls={[["COURO", 110, B, 42.3], ["BISCOITO PODRE", 110, O, 42.8]]} />
      <Titulo a={49.5} b={55.4} top={170} left={110} ls={[["NA MINHA OPINIÃO", 62, "#cfd8e0"], ["VENCEU", 120, B, 51.2], ["O OCEANO", 120, B, 51.8], ["PERDEU PRA", 120, V, 52.5], ["CONFIANÇA", 160, V, 54.0]]} />
      <Titulo a={55.9} b={58.0} top={330} left={110} ls={[["QUEM TERMINOU?", 84, B], ["ELCANO", 220, O, 57.1]]} />
      <Titulo a={58.3} b={60.6} top={70} left={110} ls={[["1 NAVIO", 130, B], ["18 HOMENS", 170, O, 59.25]]} />
      <Titulo a={60.9} b={66} top={60} ls={[["VOLTAVA OU SEGUIA?", 150, O]]} />
      <Dias /><Placar /><Legenda />
      <AbsoluteFill style={{ background: "#000", opacity: clamp((t - T.total + 0.55) / 0.5) }} />
      <Audio src={staticFile("mix.wav")} />
    </AbsoluteFill>
  );
};
