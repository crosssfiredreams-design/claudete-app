import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import "@fontsource/anton/400.css";
import "@fontsource/instrument-serif/400.css";
import "@fontsource/instrument-serif/400-italic.css";
import { Cena, H, NOISE, W, clamp, montar, outExpo, rnd } from "./motor";
import { alerta, globo, palco, radar, sol, tunel } from "./cenas";
import { BLOCOS, Bloco } from "./roteiro";
import T from "./tempo.json";

const FPS = 30;

const Tela: React.FC<{ criar: () => Cena; dur: number }> = ({ criar, dur }) => {
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null), gl = useRef<ReturnType<typeof montar> | null>(null);
  useLayoutEffect(() => { gl.current = montar(ref.current!, criar); return () => { gl.current?.fechar(); gl.current = null; }; }, [criar]);
  useLayoutEffect(() => { gl.current?.desenhar({ t: f / FPS, dur }, f); }, [f, dur]);
  return <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />;
};


const LARGURA = 900;
let caneta: CanvasRenderingContext2D | null = null;
const cabe = (b: Bloco) => {
  caneta ??= document.createElement("canvas").getContext("2d")!;
  caneta.font = b.tipo === "grande" ? "100px Anton" : "italic 100px 'Instrument Serif'";
  const vao = b.tipo === "grande" ? 16 : 22, l = b.palavras.reduce((s, p) => s + caneta!.measureText(p.x).width, 0) + vao * b.palavras.length;
  return Math.min(b.tam, (LARGURA / l) * 100);
};

const Texto: React.FC<{ b: Bloco }> = ({ b: b0 }) => {
  const [tam] = useState(() => cabe(b0)), b = { ...b0, tam };
  const t = useCurrentFrame() / FPS, ini = b.palavras[0].em;
  if (t < ini || t > b.ate + 0.35) return null;
  const s = clamp((t - b.ate) / 0.35), grande = b.tipo === "grande";
  const esc = (1 + (t - ini) * 0.018) * (b.voa ? 1 + s * s * 1.6 : 1);
  return (
    <div style={{
      position: "absolute", top: b.top, left: b.left ?? 0, right: b.left === undefined ? 0 : undefined, textAlign: b.left === undefined ? "center" : "left",
      transform: `scale(${esc})`, transformOrigin: b.left === undefined ? "50% 50%" : "0% 50%", opacity: 1 - s, filter: s > 0 ? `blur(${s * 22}px)` : undefined,
      whiteSpace: "nowrap", color: b.cor ?? "#fff",
    }}>
      {b.palavras.map((p, i) => {
        const k = outExpo((t - p.em) / (grande ? 0.5 : 0.65)), d = t - p.em, bate = d >= 0 ? Math.exp(-d * 7) : 0;
        return (
          <span key={i} style={{
            display: "inline-block", marginRight: grande ? b.tam * 0.16 : b.tam * 0.22, opacity: clamp(d / 0.12) * (0.25 + 0.75 * k),
            fontFamily: grande ? "Anton" : "Instrument Serif", fontStyle: b.tipo === "fina" ? "italic" : "normal", fontSize: b.tam, lineHeight: 1.1,
            letterSpacing: grande ? "-0.012em" : "-0.025em",
            transform: grande ? `translateY(${(1 - k) * 26}px) scale(${1 + (1 - k) * 0.35}, ${1.22 * (1 + (1 - k) * 0.35)})` : `translate(${(1 - k) * -26}px, ${(1 - k) * 8}px)`,
            filter: `blur(${(1 - k) * (grande ? 20 : 12)}px) brightness(${1 + bate})`,
            textShadow: grande
              ? `${-2 - bate * 9}px 0 0 rgba(255,60,60,.45), ${2 + bate * 9}px 0 0 rgba(60,190,255,.45), 0 0 ${28 + bate * 60}px rgba(255,255,255,${0.35 + bate * 0.5})`
              : "0 0 18px rgba(255,255,255,.4), 0 3px 14px rgba(0,0,0,.6)",
          }}>{p.x}</span>
        );
      })}
    </div>
  );
};


// Ano correndo para trás até parar em ANO_FIM (tire <Ano /> lá embaixo se o vídeo não usar)
const ANO_INI = 2026, ANO_FIM = 1983, ANO_SAI = 4.0;
const Ano: React.FC = () => {
  const t = useCurrentFrame() / FPS, k = clamp((t - 0.3) / 1.8), s = clamp((t - ANO_SAI) / 0.3);
  if (t < 0.1 || s >= 1) return null;
  const ano = Math.round(ANO_INI - (ANO_INI - ANO_FIM) * (1 - Math.pow(1 - k, 2.6))), bate = t > 2.1 ? Math.exp(-(t - 2.1) * 6) : 0;
  return (
    <div style={{ position: "absolute", top: 230, left: 0, width: W, display: "flex", justifyContent: "center", opacity: clamp((t - 0.1) / 0.25) * (1 - s),
      transform: `scale(${1 + t * 0.018 + s * 0.8})`, filter: `blur(${(1 - k) * 5 + s * 20}px)` }}>
      {String(ano).split("").map((d, i) => <span key={i} style={{
        fontFamily: "Anton", fontSize: 390, lineHeight: 1.1, width: 202, textAlign: "center", color: "#fff", transform: "scaleY(1.2)",
        textShadow: `${-2 - bate * 9}px 0 0 rgba(255,60,60,.45), ${2 + bate * 9}px 0 0 rgba(60,190,255,.45), 0 0 ${28 + bate * 60}px rgba(255,255,255,${0.35 + bate * 0.5})` }}>{d}</span>)}
    </div>
  );
};

// Filme queimando: labareda procedural por cima de tudo, inclusive do texto
const Queima: React.FC = () => {
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null), g = useRef<{ gl: WebGLRenderingContext; u: (n: string) => WebGLUniformLocation | null } | null>(null);
  useLayoutEffect(() => {
    const gl = ref.current!.getContext("webgl", { preserveDrawingBuffer: true, premultipliedAlpha: true })!;
    const pr = gl.createProgram()!;
    const sh = (tipo: number, src: string) => { const s = gl.createShader(tipo)!; gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) ?? "shader"); gl.attachShader(pr, s); };
    sh(gl.VERTEX_SHADER, `attribute vec2 p; varying vec2 v; void main(){ v=p*.5+.5; gl_Position=vec4(p,0.,1.); }`);
    sh(gl.FRAGMENT_SHADER, `precision highp float; varying vec2 v; uniform float k,s; ${NOISE}
      void main(){ vec2 p=v*vec2(1.,1.778); float n=fbm(p*1.5+vec2(s*3.1,s*1.7)), n2=fbm(p*vec2(.9,.5)-vec2(s*5.,0.));
        float a=k*1.75-abs(v.x-.12-s*.55)*.75+(n-.5)*1.1; float i=smoothstep(0.,.95,a);
        vec3 c=mix(vec3(.75,.05,.02),vec3(1.,.45,.08),smoothstep(.1,.45,i)); c=mix(c,vec3(1.,.86,.5),smoothstep(.4,.8,i)); c=mix(c,vec3(1.,.97,.86),smoothstep(.8,1.,i*(.75+.5*n2)));
        float al=smoothstep(0.,.5,i); gl_FragColor=vec4(c*al,al*.97); }`);
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "p"), 2, gl.FLOAT, false, 0, 0);
    g.current = { gl, u: (n) => gl.getUniformLocation(pr, n) };
  }, []);
  const t = f / FPS;
  let k = 0, s = 0;
  T.queima.forEach((c) => { const d = t - c; if (d > -0.35 && d < 0.6) { k = d < 0 ? Math.pow(1 + d / 0.35, 1.6) : Math.pow(1 - d / 0.6, 1.8); s = d + 0.35 + c * 0.1; } });
  useLayoutEffect(() => { const { gl, u } = g.current!; gl.uniform1f(u("k"), k); gl.uniform1f(u("s"), s); gl.drawArrays(gl.TRIANGLES, 0, 3); }, [k, s]);
  return <canvas ref={ref} width={540} height={960} style={{ position: "absolute", width: W, height: H, opacity: k > 0.01 ? 1 : 0 }} />;
};

// Poeira e riscos de película
const Pelicula: React.FC = () => {
  const n = Math.floor(useCurrentFrame() / 2);
  return (
    <svg width={W} height={H} style={{ position: "absolute", opacity: 0.5 }}>
      {Array.from({ length: 16 }, (_, i) => {
        const r = (k: number) => rnd(n * 31 + i * 7 + k), x = r(1) * W, y = r(2) * H;
        return i < 12 ? <circle key={i} cx={x} cy={y} r={0.8 + r(3) * 2.2} fill="#fff" opacity={0.15 + r(4) * 0.4} />
          : <path key={i} d={`M${x} ${y} q${r(5) * 50 - 25} ${r(6) * 40 - 20} ${r(7) * 70 - 35} ${r(8) * 50}`} stroke="#fff" strokeWidth={1.3} fill="none" opacity={0.3} />;
      })}
      {rnd(n) > 0.8 ? <rect x={rnd(n + 5) * W} y={0} width={1.5} height={H} fill="#fff" opacity={0.25} /> : null}
    </svg>
  );
};

const CENAS: [string, () => Cena, number[]][] = [
  ["1 Túnel do comando", tunel, T.cenas.tunel], ["2 Globo com mísseis", globo, T.cenas.globo], ["3 Radar", radar, T.cenas.radar],
  ["4 Parede de alarmes", alerta, T.cenas.alerta], ["5 Sol nas nuvens", sol, T.cenas.sol], ["6 Palco", palco, T.cenas.palco],
];

export const Video: React.FC = () => {
  const [ok, setOk] = useState(false), [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all(["100px Anton", "100px 'Instrument Serif'", "italic 100px 'Instrument Serif'"].map((x) => document.fonts.load(x, "AÉÃ0"))).then(() => { setOk(true); });
  }, []);
  useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  if (!ok) return <AbsoluteFill style={{ background: "#000" }} />;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {CENAS.map(([nome, criar, [a, b]]) => (
        <Sequence key={nome} name={nome} from={Math.round(a * FPS)} durationInFrames={Math.round(b * FPS) - Math.round(a * FPS)}>
          <Tela criar={criar} dur={b - a} />
        </Sequence>
      ))}
      {BLOCOS.map((b, i) => <Texto key={i} b={b} />)}
      <Ano />
      <Pelicula />
      <Queima />
      <Audio src={staticFile("mix.wav")} />
    </AbsoluteFill>
  );
};
