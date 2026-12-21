// Capa padrão (1080x1920): cena 3D do vídeo + título Anton no topo + faixa com o número do episódio.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import { BlendFunction, BloomEffect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../pisa/ink";
import { LensBlur } from "../pisa/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH } from "../pisa/grade";
import { MarteWorld } from "./scene";

const fwd = new THREE.Vector3();
const CapaCena: React.FC = () => {
  const { camera, scene, gl, size } = useThree();
  const world = useMemo(() => new MarteWorld(), []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera), lens: new LensBlur({ maxCoC: 8, nearScale: 1.0 }),
    bloom: new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.3, luminanceThreshold: 1.05, mipmapBlur: true, levels: 5, radius: 0.5 }),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  useMemo(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; }, [gl]);
  const composer = useMemo(() => {
    const c = new EffectComposer(gl, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
    c.addPass(new RenderPass(scene, camera)); c.addPass(fx.ink);
    c.addPass(new EffectPass(camera, fx.lens.pre)); c.addPass(new EffectPass(camera, fx.lens.main));
    c.addPass(new EffectPass(camera, fx.bloom, fx.tone, fx.grade));
    return c;
  }, [gl, scene, camera, fx]);
  useEffect(() => { composer.setSize(size.width, size.height); }, [composer, size]);
  useFrame((_, dt) => composer.render(dt), 1);
  const cam = camera as THREE.PerspectiveCamera;
  const c = world.capa(cam, scene);
  noInkFallback(world.root);
  cam.getWorldDirection(fwd);
  fx.lens.focus = Math.max(0.3, c.focus.clone().sub(cam.position).dot(fwd)); fx.lens.cInf = 2;
  return <primitive object={world.root} dispose={null} />;
};

const stroke = (px: number): React.CSSProperties => ({ WebkitTextStroke: `${px}px #000`, paintOrder: "stroke fill" as never });
export const CapaTexto: React.FC<{ l1: string; l2: string; ep: number; label: string; title: string; badge?: string }> = ({ l1, l2, ep, label, title, badge }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)" }} />
    <div style={{ position: "absolute", top: 200, width: "100%", textAlign: "center", fontFamily: "Anton", fontSize: 168, lineHeight: 1.02, textShadow: "0 12px 0 rgba(0,0,0,.55)" }}>
      <div style={{ color: "#ffffff", ...stroke(14) }}>{l1}</div>
      <div style={{ color: "#ffd21f", ...stroke(14) }}>{l2}</div>
    </div>
    {badge && <div style={{ position: "absolute", right: 70, top: 640, width: 200, height: 200, borderRadius: 100, background: "linear-gradient(#ff5a5a,#c4161c)", border: "8px solid #3a0a0c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton", fontSize: 84, color: "#fff", ...stroke(8) }}>{badge}</div>}
    <div style={{ position: "absolute", top: 1300, left: 60, right: 60, display: "flex", alignItems: "stretch", gap: 24 }}>
      <div style={{ width: 200, minHeight: 200, background: "#e0262c", border: "8px solid #fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton", fontSize: 128, color: "#fff", ...stroke(6) }}>#{ep}</div>
      <div style={{ flex: 1, background: "rgba(0,0,0,.72)", border: "6px solid #ffd21f", padding: "26px 34px", display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <div style={{ fontFamily: "Oswald", fontWeight: 700, fontSize: 40, color: "#ffd21f", letterSpacing: 2 }}>{label}</div>
        <div style={{ fontFamily: "Oswald", fontWeight: 700, fontSize: 50, color: "#fff", whiteSpace: "nowrap" }}>{title}</div>
      </div>
    </div>
  </AbsoluteFill>
);

export const MarteCapa: React.FC = () => {
  const [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all([
      new FontFace("Anton", `url(${staticFile("fonts/anton.woff2")})`).load(),
      new FontFace("Oswald", `url(${staticFile("fonts/oswald700.woff2")})`, { weight: "700" }).load(),
    ]).then((fs) => { fs.forEach((f) => (document.fonts as unknown as { add: (x: FontFace) => void }).add(f)); continueRender(h); });
  }, [h]);
  return (
    <AbsoluteFill style={{ background: "#140c10" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ alpha: false, antialias: false, stencil: false }} camera={{ fov: 34, near: 0.1, far: 1500 }}>
        <CapaCena />
      </ThreeCanvas>
      <CapaTexto l1="IMORTAL" l2="EM MARTE?" ep={12} label="E SE VOCÊ FOSSE IMORTAL?" title="Imortal em Marte" />
    </AbsoluteFill>
  );
};
