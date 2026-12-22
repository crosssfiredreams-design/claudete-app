# Motor das "palavras em 3D": objeto feito de uma palavra em vários idiomas (OpenGL por software)
import math, json, os, sys
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, '..', 'planta', 'rosa')]
import computador
import numpy as np, cv2, moderngl
from PIL import Image, ImageDraw, ImageFont
from langs import font_for
from kit import SCW, SCH, ramp, lerp, ss, cl, TAU

_fc = {}
def F(text, size, serif=False):
    k = (font_for(text, serif), size)
    if k not in _fc: _fc[k] = computador.abrir_fonte(k[0], size)
    return _fc[k]
def text_sheet(phr, Wd, Ht, sizes, weights, serif, seed, bright=(160, 255)):
    import random
    rnd = random.Random(seed); im = Image.new('L', (Wd, Ht), 0); d = ImageDraw.Draw(im); n = 0; y = -8
    while y < Ht:
        s = rnd.choices(sizes, weights)[0]; x = rnd.uniform(-s * 3, 0)
        while x < Wd:
            p = rnd.choice(phr); f = F(p, s, serif); w = f.getlength(p)
            d.text((x, y), p, font=f, fill=rnd.randint(*bright)); n += 1; x += w + s * rnd.uniform(.6, 1.1)
        y += s * rnd.uniform(1.15, 1.35)
    return im, n
def hero_sheets(rows, W_=2400, H_=1800):
    base = Image.new('L', (W_, H_), 0); hi = Image.new('L', (W_, H_), 0)
    db, dh = ImageDraw.Draw(base), ImageDraw.Draw(hi)
    tot = sum(s * 1.38 for _, s in rows); y = (H_ - tot) / 2
    for items, s in rows:
        fs = [F(tx, s, True) for tx, _ in items]; ws = [f.getlength(tx) for f, (tx, _) in zip(fs, items)]; gap = s * .9
        x = (W_ - sum(ws) - gap * (len(ws) - 1)) / 2
        for f, (tx, h), w in zip(fs, items, ws):
            (dh if h else db).text((x, y), tx, font=f, fill=255); x += w + gap
        y += s * 1.38
    return base, hi

class Engine:
    def __init__(self, name, langs, hero_rows):
        self.dir = AQUI + f'/out/{name}/'; os.makedirs(self.dir, exist_ok=True)
        phr = [t for _, t in langs]; self.langs = langs
        if not os.path.exists(self.dir + 'texB.png'):
            B, n = text_sheet(phr, 4096, 4096, [56, 72, 96, 130, 170], [3, 3, 3, 2, 1], True, 4, (170, 255)); B.save(self.dir + 'texB.png')
            atl = Image.new('L', (2048, 2048), 0); d = ImageDraw.Draw(atl); rects = []
            for i, p in enumerate(phr):
                col, row = i // 53, i % 53; f = F(p, 27); x0, y0 = col * 1024 + 6, row * 38 + 3
                d.text((x0, y0), p, font=f, fill=255); w = min(1010, f.getlength(p) + 4); rects.append([x0 / 2048, y0 / 2048, w / 2048, 36 / 2048])
            atl.save(self.dir + 'texS.png'); hb, hh = hero_sheets(hero_rows); hb.save(self.dir + 'heroB.png'); hh.save(self.dir + 'heroH.png')
            json.dump({'rects': rects, 'n': n}, open(self.dir + 'meta.json', 'w'))
        self.meta = json.load(open(self.dir + 'meta.json'))
        self.ctx = ctx = computador.contexto_gl()
        def tex(p, rep=True):
            im = Image.open(self.dir + p); tx = ctx.texture(im.size, 1, np.asarray(im).tobytes()); tx.build_mipmaps(); tx.anisotropy = 16.0
            tx.repeat_x = tx.repeat_y = rep; return tx
        self.texB, self.texS, self.hB, self.hH = tex('texB.png'), tex('texS.png', False), tex('heroB.png', False), tex('heroH.png', False)
        self.SURF = ctx.program(vertex_shader='''
#version 330
uniform mat4 M; in vec3 p; in vec2 uv; in vec2 sh; in vec4 tint;
out vec2 vuv; out vec2 vsh; out vec4 vt; out float dep;
void main(){ gl_Position = M * vec4(p,1.); vuv = uv; vsh = sh; vt = tint; dep = gl_Position.w; }''', fragment_shader='''
#version 330
uniform sampler2D T; uniform float rimk; uniform float fillk; uniform float basek;
in vec2 vuv; in vec2 vsh; in vec4 vt; in float dep; out vec4 o;
void main(){
  float a = texture(T, vuv).r;
  float rim = smoothstep(.86, 1., abs(vsh.x)) * smoothstep(.0, .3, vsh.y) * .35 + smoothstep(.92, 1., vsh.y);
  float near = smoothstep(.03, .25, dep); float far = 1. - smoothstep(9., 18., dep) * .5;
  float base = mix(1., smoothstep(.0, .45, vsh.y), basek);
  o = vec4(vt.rgb * (a * 1.05 + fillk + rim * rimk) * vt.a * near * far * base, 1.);
}''')
        self.SPR = ctx.program(vertex_shader='''
#version 330
uniform mat4 M; uniform vec3 R; uniform vec3 U;
in vec2 corner; in vec3 c; in vec2 wh; in vec4 rect; in vec4 tint; out vec2 vuv; out vec4 vt;
void main(){ vec3 p = c + R * corner.x * wh.x + U * corner.y * wh.y; gl_Position = M * vec4(p,1.);
  vuv = rect.xy + vec2((corner.x + .5) * rect.z, (.5 - corner.y) * rect.w); vt = tint; }''', fragment_shader='''
#version 330
uniform sampler2D T; in vec2 vuv; in vec4 vt; out vec4 o;
void main(){ float a = texture(T, vuv).r; o = vec4(vt.rgb * a * vt.a, 1.); }''')
        self.DOT = ctx.program(vertex_shader='''
#version 330
uniform mat4 M; in vec3 p; in vec4 col; in float sz; out vec4 vc;
void main(){ gl_Position = M * vec4(p,1.); gl_PointSize = sz / max(gl_Position.w, .3); vc = col; }''', fragment_shader='''
#version 330
in vec4 vc; out vec4 o;
void main(){ vec2 d = gl_PointCoord - .5; float k = smoothstep(.5, .15, length(d)); o = vec4(vc.rgb * vc.a * k, 1.); }''')
        ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.rb = ctx.renderbuffer((SCW, SCH), 4, samples=4, dtype='f2'); self.fbo = ctx.framebuffer(color_attachments=[self.rb])
        self.rt = ctx.texture((SCW, SCH), 4, dtype='f2'); self.fbo2 = ctx.framebuffer(color_attachments=[self.rt])
        self.quad = ctx.buffer(np.array([-.5, -.5, .5, -.5, -.5, .5, .5, .5], 'f4').tobytes())
        self.RECTS = np.array(self.meta['rects'], 'f4')
    @staticmethod
    def grid_idx(nv, nu):
        I = []
        for j in range(nv - 1):
            for i in range(nu - 1):
                a = j * nu + i; I += [a, a + 1, a + nu, a + 1, a + nu + 1, a + nu]
        return np.array(I, np.int32)
    def mats(self, pos, tg, fov):
        pos, tg = np.array(pos, float), np.array(tg, float)
        f = tg - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ pos
        a = SCW / SCH; n, fa = .02, 60.; ft = 1 / math.tan(math.radians(fov) / 2)
        P = np.array([[ft / a, 0, 0, 0], [0, ft, 0, 0], [0, 0, (fa + n) / (n - fa), 2 * fa * n / (n - fa)], [0, 0, -1, 0]])
        return (P @ V).astype('f4'), r, u
    def surf(self, P, UV, SH, tint, idx, tex=None, rimk=.5, fillk=.02, basek=0.):
        n = P.shape[0] * P.shape[1]
        data = np.concatenate([P.reshape(n, 3), UV.reshape(n, 2), SH.reshape(n, 2), np.tile(tint, (n, 1))], 1).astype('f4')
        vbo = self.ctx.buffer(data.tobytes()); ibo = self.ctx.buffer(idx.tobytes())
        vao = self.ctx.vertex_array(self.SURF, [(vbo, '3f 2f 2f 4f', 'p', 'uv', 'sh', 'tint')], ibo)
        (tex or self.texB).use(0); self.SURF['T'].value = 0
        self.SURF['rimk'].value = rimk; self.SURF['fillk'].value = fillk; self.SURF['basek'].value = basek
        vao.render(); vao.release(); vbo.release(); ibo.release()
    def dots(self, P, col, size):
        d = np.c_[P, col, size].astype('f4'); vb = self.ctx.buffer(d.tobytes())
        va = self.ctx.vertex_array(self.DOT, [(vb, '3f 4f 1f', 'p', 'col', 'sz')]); va.render(moderngl.POINTS); va.release(); vb.release()
    def sprites(self, sd, R, U):
        ib = self.ctx.buffer(sd.astype('f4').tobytes())
        va = self.ctx.vertex_array(self.SPR, [(self.quad, '2f', 'corner'), (ib, '3f 2f 4f 4f/i', 'c', 'wh', 'rect', 'tint')])
        self.SPR['R'].value = tuple(R); self.SPR['U'].value = tuple(U); self.texS.use(1); self.SPR['T'].value = 1
        va.render(moderngl.TRIANGLE_STRIP, instances=len(sd)); va.release(); ib.release()
    def begin(self, M, bg):
        self.fbo.use(); self.fbo.clear(*bg, 1.0)
        for prog in (self.SURF, self.SPR, self.DOT): prog['M'].write(M.T.copy().tobytes())
    def finish(self, bg, thr=.8, expo=1.25):
        self.ctx.copy_framebuffer(self.fbo2, self.fbo)
        img = np.frombuffer(self.rt.read(), np.float16).reshape(SCH, SCW, 4)[::-1, :, :3].astype(np.float32)
        sm = cv2.resize(img, (SCW // 4, SCH // 4), interpolation=cv2.INTER_AREA); br = np.maximum(sm - thr, 0)
        gl = cv2.GaussianBlur(br, (0, 0), 3) * .8 + cv2.GaussianBlur(br, (0, 0), 12) * .9
        img = img + cv2.resize(gl, (SCW, SCH), interpolation=cv2.INTER_LINEAR)
        img = np.maximum(1 - np.exp(-img * expo), np.array(bg, np.float32))
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)

def catmull(KT, arr, t, D):
    n = len(KT); tt = t % D
    i = int(np.searchsorted(KT, tt, side='right') - 1)
    t0 = KT[i]; t1 = KT[i + 1] if i + 1 < n else D
    u = (tt - t0) / (t1 - t0); u = u * u * (3 - 2 * u) * .35 + u * .65
    p0, p1, p2, p3 = arr[(i - 1) % n], arr[i], arr[(i + 1) % n], arr[(i + 2) % n]
    return .5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)

def flying(t, n, start, tgt, arr, dur, back, h0, lang, green_mask, cols, RECTS):
    """sprites que voam do início até o alvo e voltam no fim (posição analítica)."""
    out = []
    for i in range(n):
        a_go = float(ss((t - arr[i] + dur[i]) / dur[i])); a_bk = float(ss((t - back[i]) / 1.0)); k = a_go * (1 - a_bk)
        drift = .05 * np.array([math.sin(TAU * t / 25 * 2 + i), math.cos(TAU * t / 25 + i), 0])
        p = lerp(start[i] + drift, tgt[i], k); rot = (1 - k) * 1.4 * (1 if i % 2 else -1) * k
        cr, sr = math.cos(rot), math.sin(rot); p = np.array([p[0] * cr - p[2] * sr, p[1], p[0] * sr + p[2] * cr])
        h = lerp(h0[i], .035, k)
        al = 1 - float(cl((t - arr[i]) / .45)) * (1 - float(cl((t - back[i]) / .3)))
        if al <= .01: continue
        rc = RECTS[lang[i]]; w = h * rc[2] / rc[3]
        out.append([*p, w, h, *rc, *(cols[1] if green_mask[i] else cols[0]), al])
    return np.array(out, 'f4') if out else None
