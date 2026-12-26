// Motor das cenas 3D: desenha um quadro por vez (sempre igual para o mesmo tempo) com foco de lente, brilho e acabamento.
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";

export const W = 1920, H = 1080;
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const ss = (a: number, b: number, v: number) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); };
export const outExpo = (k: number) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(k)));
export const rnd = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

const VERT = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
export const NOISE = `
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*vn(p); p=p*2.03+17.1; a*=.5; } return s; }`;

const FOCO = {
  uniforms: {
    tDiffuse: { value: null }, tCor: { value: null }, tProf: { value: null }, foco: { value: 10 }, abertura: { value: 0 },
    perto: { value: 0.1 }, longe: { value: 200 }, res: { value: new THREE.Vector2(W, H) },
  },
  vertexShader: VERT,
  fragmentShader: `varying vec2 vUv; uniform sampler2D tCor,tProf; uniform float foco,abertura,perto,longe; uniform vec2 res;
  const float MAXR=20.;
  float dist(vec2 u){ float d=texture2D(tProf,u).x; return perto*longe/(longe-(longe-perto)*d); }
  float raio(float d){ return clamp(abs(1.-foco/d)*abertura,0.,1.)*MAXR; }
  void main(){
    float cd=dist(vUv), cs=raio(cd); vec3 c=min(texture2D(tCor,vUv).rgb,vec3(8.)); float tot=1., r=.7;
    if(abertura>0.) for(int i=0;i<150;i++){
      if(r>MAXR) break; float a=float(i)*2.39996323; vec2 u=vUv+vec2(cos(a),sin(a))/res*r;
      vec3 s=min(texture2D(tCor,u).rgb,vec3(8.)); float sd=dist(u), sz=raio(sd); if(sd>cd) sz=clamp(sz,0.,cs*2.);
      c+=mix(c/tot,s,smoothstep(r-.5,r+.5,sz)); tot+=1.; r+=1.4/r; }
    gl_FragColor=vec4(c/tot,1.); }`,
};

const ACABAMENTO = {
  uniforms: {
    tDiffuse: { value: null }, pixel: { value: 0 }, arrasto: { value: 0 }, luz: { value: 1 }, radial: { value: 0 }, semente: { value: 0 }, cromia: { value: 1 },
  },
  vertexShader: VERT,
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform float pixel,arrasto,luz,radial,semente,cromia; ${NOISE}
  vec3 pega(vec2 u){ vec2 d=(u-.5); float k=dot(d,d)*.022*cromia;
    return vec3(texture2D(tDiffuse,u-d*k).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u+d*k).b); }
  void main(){
    vec2 u=vUv;
    if(pixel>1.){ vec2 b=vec2(pixel/1920.,pixel/1080.); u=(floor(u/b)+.5)*b; }
    vec3 c=vec3(0.);
    if(arrasto>.001){ for(int i=0;i<28;i++){ float k=(float(i)+h21(vUv*900.))/28.-.5; c+=pega(u+vec2(k*arrasto,0.)); } c/=28.; }
    else if(radial>.001){ vec2 m=u-vec2(.5,.52); float w=smoothstep(.05,.5,length(m)); for(int i=0;i<24;i++){ float k=(float(i)+h21(vUv*900.))/24.; c+=pega(u-m*radial*k*w); } c/=24.; }
    else c=pega(u);
    c*=luz; vec2 d=vUv-.5; c*=1.-smoothstep(.25,.95,length(d*vec2(1.1,1.)))*.6;
    c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); c=pow(c,vec3(1./2.2));
    c+=(h21(vUv*vec2(1920.,1080.)+semente*7.3)-.5)*.04;
    gl_FragColor=vec4(c,1.); }`,
};

export type Quadro = { t: number; dur: number };
export type Ajuste = { foco?: number; abertura?: number; pixel?: number; arrasto?: number; radial?: number; luz?: number; brilho?: number; cromia?: number };
export type Cena = { scene: THREE.Scene; camera: THREE.PerspectiveCamera; update: (q: Quadro) => Ajuste };

export const fundo = (scene: THREE.Scene) => {
  const m = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false,
    uniforms: { base: { value: new THREE.Color("#020407") }, halo: { value: new THREE.Color("#2b5d86") }, pos: { value: new THREE.Vector2(0.8, 0.6) }, forca: { value: 0.5 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,1.,1.); }`,
    fragmentShader: `varying vec2 vUv; uniform vec3 base,halo; uniform vec2 pos; uniform float forca;
      void main(){ vec2 d=(vUv-pos)*vec2(1.5,1.); gl_FragColor=vec4(base+halo*forca*exp(-dot(d,d)*5.),1.); }`,
  });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m);
  q.frustumCulled = false; q.renderOrder = -10; scene.add(q);
  return m.uniforms;
};

export const montar = (canvas: HTMLCanvasElement, criar: () => Cena) => {
  const r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  r.setPixelRatio(1); r.setSize(W, H, false); r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
  const alvo = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  alvo.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
  const cena = criar();
  const comp = new EffectComposer(r);
  const pf = new ShaderPass(FOCO), pb = new UnrealBloomPass(new THREE.Vector2(W, H), 0.6, 0.6, 1.0), pa = new ShaderPass(ACABAMENTO);
  comp.addPass(pf); comp.addPass(pb); comp.addPass(pa);
  return {
    desenhar: (q: Quadro, frame: number) => {
      const a = cena.update(q), c = cena.camera;
      c.updateMatrixWorld();
      r.setRenderTarget(alvo); r.clear(); r.render(cena.scene, c); r.setRenderTarget(null);
      Object.assign(pf.uniforms.tCor, { value: alvo.texture }); Object.assign(pf.uniforms.tProf, { value: alvo.depthTexture });
      pf.uniforms.foco.value = a.foco ?? 10; pf.uniforms.abertura.value = a.abertura ?? 0;
      pf.uniforms.perto.value = c.near; pf.uniforms.longe.value = c.far;
      pb.strength = a.brilho ?? 0.6;
      pa.uniforms.pixel.value = a.pixel ?? 0; pa.uniforms.arrasto.value = a.arrasto ?? 0; pa.uniforms.luz.value = a.luz ?? 1; pa.uniforms.radial.value = a.radial ?? 0;
      pa.uniforms.cromia.value = a.cromia ?? 1; pa.uniforms.semente.value = frame % 61;
      comp.render();
    },
    fechar: () => { comp.dispose(); alvo.dispose(); r.dispose(); },
  };
};
