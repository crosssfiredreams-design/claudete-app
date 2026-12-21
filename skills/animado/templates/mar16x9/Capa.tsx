// Capa 16:9 (1920x1080 -> 2560x1440): você no fundo do mar, peixes em volta, raios de luz; título Anton à esquerda e a
// caixinha com o resumo embaixo. Sem "#N" (série 16:9).
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import { BlendFunction, BloomEffect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../pisa/ink";
import { LensBlur } from "../pisa/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH } from "../pisa/grade";
import { MarWorld } from "./scene";
import { R, underH } from "./world";
import { skyMat } from "./sea";

const fwd = new THREE.Vector3();
const U = R.UNDER;
const CapaCena: React.FC = () => {
  const { camera, scene, gl, size } = useThree();
  const world = useMemo(() => new MarWorld(), []);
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
  // base: plano do fundo do mar (dia), depois sobrescreve pose, peixes e câmera
  world.update(Math.round(41.5 * 30), cam, scene);
  const W = world;
  for (const c of Object.values(W.C)) c.root.visible = false;
  for (const [, sh] of W.shadows) sh.visible = false;
  const Y = W.C.y0; Y.root.visible = true; Y.root.position.set(U + 1.2, underH(1.2, 0), 0); Y.root.rotation.set(0, -0.35, 0);
  Y.pose({ t: 1, face: "smirk", armL: 0.5, armR: 0.5, fwdR: 0.2, tilt: 0.08 });
  const sh = W.shadows.get(Y)!; sh.visible = true; sh.position.set(U + 1.2, underH(1.2, 0) + 0.03, 0.02); sh.scale.set(0.8, 1, 0.64);
  W.wreckBits.visible = true; W.wreckBits.position.set(U + 3.2, 0, 1.4); W.wreckBits.rotation.set(0, 0.9, 0);
  Y.root.updateMatrixWorld(true);
  world.ctx.rope(W.rope, Y.legR.tip.getWorldPosition(new THREE.Vector3()), new THREE.Vector3(U + 3.6, 0.3, 2.2), 0, 0.03);
  W.octo.visible = false;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3();
  W.fish.count = 30;
  for (let i = 0; i < 30; i++) { const a = i * 0.55; p.set(U + 1.2 + ((i * 1.37) % 5) - 2.5, 0.8 + ((i * 0.53) % 2.4), -1.2 - (i % 5) * 0.6); q.setFromEuler(new THREE.Euler(0, -a + Math.PI, 0)); s.setScalar(0.5 + (i % 3) * 0.1); m4.compose(p, q, s); W.fish.setMatrixAt(i, m4); }
  W.fish.instanceMatrix.needsUpdate = true;
  W.bubbles.count = 20;
  for (let i = 0; i < 20; i++) { p.set(U + 1.15 + Math.sin(i * 2.3) * 0.12, 1.9 + i * 0.22, 0.2 + Math.cos(i) * 0.1); m4.compose(p, q.identity(), s.setScalar(1 + (i % 3) * 0.4)); W.bubbles.setMatrixAt(i, m4); }
  W.bubbles.instanceMatrix.needsUpdate = true;
  for (const r of W.rays) r.visible = true;
  const look = new THREE.Vector3(U - 0.1, 1.3, 0);
  cam.position.set(U - 0.6, 1.25, 5.2); cam.up.set(0, 1, 0); cam.lookAt(look); cam.fov = 36; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  W.sky.position.copy(cam.position);
  (skyMat.uniforms.top.value as THREE.Color).set("#2aa0b8");
  W.sun.position.copy(look).add(new THREE.Vector3(10, 60, 30)); W.sun.target.position.copy(look); W.sun.intensity = 2.2;
  noInkFallback(world.root);
  cam.getWorldDirection(fwd);
  fx.lens.focus = Math.max(0.3, Y.head.getWorldPosition(new THREE.Vector3()).sub(cam.position).dot(fwd)); fx.lens.cInf = 1.5;
  return <primitive object={world.root} dispose={null} />;
};

const stroke = (px: number): React.CSSProperties => ({ WebkitTextStroke: `${px}px #000`, paintOrder: "stroke fill" as never });
export const MarCapa: React.FC = () => {
  const [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all([
      new FontFace("Anton", `url(${staticFile("fonts/anton.woff2")})`).load(),
      new FontFace("Oswald", `url(${staticFile("fonts/oswald700.woff2")})`, { weight: "700" }).load(),
    ]).then((fs) => { fs.forEach((f) => (document.fonts as unknown as { add: (x: FontFace) => void }).add(f)); continueRender(h); });
  }, [h]);
  return (
    <AbsoluteFill style={{ background: "#0a2a34" }}>
      <ThreeCanvas width={1920} height={1080} shadows gl={{ alpha: false, antialias: false, stencil: false }} camera={{ fov: 36, near: 0.05, far: 3000 }}>
        <CapaCena />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 62% 50%, rgba(0,0,0,0) 50%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,20,30,.55) 0%, rgba(0,20,30,0) 48%)" }} />
      <div style={{ position: "absolute", left: 70, top: 120, fontFamily: "Anton", fontSize: 190, lineHeight: 1.0, textShadow: "0 12px 0 rgba(0,0,0,.55)" }}>
        <div style={{ color: "#ffffff", ...stroke(16) }}>IMORTAL</div>
        <div style={{ color: "#ffd21f", ...stroke(16) }}>NO MAR?</div>
      </div>
      <div style={{ position: "absolute", left: 70, bottom: 80, background: "rgba(0,0,0,.72)", border: "6px solid #ffd21f", padding: "22px 34px", display: "flex", flexDirection: "column" }}>
        <div style={{ fontFamily: "Oswald", fontWeight: 700, fontSize: 38, color: "#ffd21f", letterSpacing: 2 }}>E SE VOCÊ FOSSE IMORTAL?</div>
        <div style={{ fontFamily: "Oswald", fontWeight: 700, fontSize: 52, color: "#fff", whiteSpace: "nowrap" }}>3.000 anos navegando o mundo</div>
      </div>
    </AbsoluteFill>
  );
};
