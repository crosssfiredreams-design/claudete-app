// "E se você fosse imortal… no mar?" (16:9, 3D). Cadeia: contorno -> lente -> [bloom contido, tone map NEUTRAL, cor].
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, getInputProps, useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import { BlendFunction, BloomEffect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../pisa/ink";
import { LensBlur } from "../pisa/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "../pisa/grade";
import { MarWorld, TOTAL, FPS, OVERLAY } from "./scene";

export const MAR_FRAMES = TOTAL;
const H = 1080;
const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.3, luminanceThreshold: 1.05, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 5, radius: 0.5 });
  const mip = b.mipmapBlurPass; const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((H * w) / Math.max(h, 1)), H);
  return b;
};
const fwd = new THREE.Vector3();
const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new MarWorld(), []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 10, nearScale: 1.0 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const gl = useThree((st) => st.gl);
  const size = useThree((st) => st.size);
  useMemo(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; }, [gl]);
  const nopost = (getInputProps() as { nopost?: boolean }).nopost;
  const composer = useMemo(() => {
    const c = new EffectComposer(gl, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
    c.addPass(new RenderPass(scene, camera)); c.addPass(fx.ink);
    c.addPass(new EffectPass(camera, fx.lens.pre)); c.addPass(new EffectPass(camera, fx.lens.main));
    c.addPass(new EffectPass(camera, fx.bloom, fx.tone, fx.grade));
    return c;
  }, [gl, scene, camera, fx]);
  useEffect(() => { composer.setSize(size.width, size.height); }, [composer, size]);
  useEffect(() => () => { composer.removeAllPasses(); }, [composer]);
  useFrame((_, dt) => { if (nopost) gl.render(scene, camera); else composer.render(dt); }, 1);
  const cam = camera as THREE.PerspectiveCamera;
  const c = world.update(f, cam, scene);
  noInkFallback(world.root);
  cam.getWorldDirection(fwd);
  fx.lens.focus = Math.max(0.3, c.focus.clone().sub(cam.position).dot(fwd));
  fx.lens.cInf = Math.min(c.blur, 2.5);
  gradeFor(fx.grade, world.grade);
  return <primitive object={world.root} dispose={null} />;
};

const SubButton: React.FC<{ s: number }> = ({ s }) => {
  const { fps } = useVideoConfig();
  const pop = spring({ frame: Math.round(s * fps), fps, config: { damping: 12 } });
  const clicked = s > 2.2;
  const out = interpolate(s, [5.6, 6.2], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 120, display: "flex", justifyContent: "center", opacity: out, transform: `scale(${0.6 + 0.4 * pop})` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 22, background: "rgba(16,16,20,.86)", borderRadius: 60, padding: "18px 26px 18px 18px", boxShadow: "0 10px 30px rgba(0,0,0,.4)" }}>
        <div style={{ width: 84, height: 84, borderRadius: 42, background: "linear-gradient(#2f8fc4,#1f5a8a)", border: "4px solid #fff", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: "Anton", fontSize: 40 }}>?</div>
        <div style={{ fontFamily: "Oswald", fontWeight: 700, fontSize: 40, color: "#fff", letterSpacing: 1 }}>E SE…?</div>
        <div style={{ background: clicked ? "#3a3a40" : "#e0262c", color: "#fff", fontFamily: "Oswald", fontWeight: 700, fontSize: 40, borderRadius: 40, padding: "12px 34px", transition: "none" }}>{clicked ? "INSCRITO ✓" : "INSCREVA-SE"}</div>
      </div>
    </div>
  );
};

export const MarVideo: React.FC = () => {
  const f = useCurrentFrame();
  const o = OVERLAY(f / FPS);
  return (
    <AbsoluteFill style={{ background: "#000000" }}>
      <ThreeCanvas width={1920} height={1080} shadows gl={{ alpha: false, antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }} camera={{ fov: 34, near: 0.05, far: 6000 }}>
        <Inner />
      </ThreeCanvas>
      {o.sub >= 0 && <SubButton s={o.sub} />}
      {o.white > 0 && <AbsoluteFill style={{ background: "#ffffff", opacity: o.white }} />}
      {o.black > 0 && <AbsoluteFill style={{ background: "#000000", opacity: o.black }} />}
    </AbsoluteFill>
  );
};
