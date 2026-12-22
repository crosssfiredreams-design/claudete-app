# Pixel Art /Python #5 - "Rosa de eu te amo" (25 s, loop infinito)
import sys, os, math, json, subprocess
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2)]
import computador
import numpy as np, cv2, moderngl
from PIL import Image, ImageDraw, ImageFont
from langs import LANGS, font_for

D = AQUI + '/'; OUT = D + 'out/'; os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 25.0
SCW, SCH, SC_Y = 1048, 1020, 104          # cena (janela)
BG = np.array([7, 6, 10], np.float32) / 255

def cl(x, a=0., b=1.): return np.clip(x, a, b)
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ramp(t, a, b): return float(ss((t - a) / (b - a)))
def lerp(a, b, u): return a + (b - a) * u

# ---------------- tempos (grade da música: 0.84 + 2.23k) ----------------
G = [0.84 + 2.23 * k for k in range(11)]   # 0.84 3.07 5.30 7.53 9.76 11.99 14.22 16.45 18.68 20.91 23.14
END0 = 23.2
def flowerA(t): return ramp(t, 0.9, 4.3) * (1 - ramp(t, END0, 24.5))
def stemA(t): return ramp(t, 1.5, 5.0) * (1 - ramp(t, END0, 24.5))
def bloom(t): return ramp(t, 5.3, 9.8) * (1 - ramp(t, END0 + .2, 24.8))

# ---------------- geometria ----------------
C = np.array([0., 3.0, 0.])
RINGS = [dict(n=5, L=.60, W=.40, o0=.26, o1=.12, b0=-.95, b1=-.45, tile=1.1),
         dict(n=6, L=.78, W=.50, o0=.32, o1=.30, b0=-.90, b1=-.30, tile=1.4),
         dict(n=7, L=.95, W=.60, o0=.38, o1=.50, b0=-.85, b1=-.15, tile=1.9),
         dict(n=8, L=1.08, W=.68, o0=.44, o1=.72, b0=-.80, b1=.0, tile=2.4),
         dict(n=9, L=1.18, W=.76, o0=.50, o1=.95, b0=-.78, b1=.12, tile=2.8),
         dict(n=10, L=1.26, W=.82, o0=.55, o1=1.18, b0=-.76, b1=.25, tile=3.1)]
rng = np.random.default_rng(11)
PETALS = []
ga = 0.0
for ri, R in enumerate(RINGS):
    for k in range(R['n']):
        phi = ga + k * 2 * math.pi / R['n'] + rng.uniform(-.12, .12)
        PETALS.append(dict(ring=ri, phi=phi, L=R['L'] * rng.uniform(.94, 1.06), Wd=R['W'] * 1.22 * rng.uniform(.92, 1.08),
                           uv0=rng.uniform(0, 1, 2), tile=R['tile'], ruf=rng.uniform(0, 6.28),
                           tint=np.array([1.0, rng.uniform(.36, .50), rng.uniform(.55, .68)]) * (0.85 + .05 * ri)))
    ga += 2.39996
NU, NV = 15, 22
uu = np.linspace(-1, 1, NU); vv = np.linspace(0, 1, NV)
UU, VV = np.meshgrid(uu, vv)                  # (NV, NU)
def grid_idx(nv, nu):
    I = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i; I += [a, a + 1, a + nu, a + 1, a + nu + 1, a + nu]
    return np.array(I, np.int32)
IDX_P = grid_idx(NV, NU)

def petal_pts(p, b, t, U=UU, V=VV):
    ri = p['ring']; R = RINGS[ri]
    br = float(ss(b * 1.45 - .09 * (5 - ri)))
    br = br + .015 * math.sin(2 * math.pi * t / 5 + p['phi']) * br      # respira
    th0 = lerp(R['o0'], R['o1'], br); bend = lerp(R['b0'], R['b1'], br)
    L, Wd = p['L'], p['Wd']
    Veff = V * (1 - .20 * U ** 2)
    n = 40; s = np.linspace(0, 1, n); th = th0 + bend * s ** 1.3
    ds = L / (n - 1)
    Rm = np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)]); Ym = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)])
    rb = .04 + .03 * ri; yb = -.05 * ri * br
    Rv = rb + np.interp(Veff, s, Rm); Yv = yb + np.interp(Veff, s, Ym); TH = np.interp(Veff, s, th)
    hw = Wd * (.14 + .86 * np.sin(np.pi * .56 * Veff + .06))
    xl = U * hw
    cup = lerp(.55, .30, br) * (U * hw) ** 2 / Wd + .055 * np.sin(U * 7 + p['ruf']) * Veff ** 2 * (0.4 + br)
    wrap = lerp(.95, .30, br)
    phi = p['phi']
    a2 = phi + xl / np.maximum(Rv, .10)
    Xs = lerp(Rv * np.cos(phi) - xl * np.sin(phi), Rv * np.cos(a2), wrap)
    Zs = lerp(Rv * np.sin(phi) + xl * np.cos(phi), Rv * np.sin(a2), wrap)
    ang = lerp(phi, a2, wrap)
    Nr = -np.cos(TH); Ny = np.sin(TH)
    X = Xs + cup * Nr * np.cos(ang); Z = Zs + cup * Nr * np.sin(ang); Y = Yv + cup * Ny
    return np.stack([X + C[0], Y + C[1], Z + C[2]], -1)

def stem_curve(s):
    return np.stack([.10 * np.sin(np.pi * s * .9) - .02, s * C[1] - .02, .05 * np.sin(np.pi * s * 1.3)], -1)
NS, NA = 60, 12
def stem_mesh():
    s = np.linspace(0, 1, NS); P = stem_curve(s)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([1., 0, 0]); Bn = np.cross(T, up); Bn /= np.linalg.norm(Bn, axis=1)[:, None]; Nn = np.cross(Bn, T)
    a = np.linspace(0, 2 * math.pi, NA)
    r = .052 * (1.15 - .25 * s)[:, None]
    pts = P[:, None, :] + r[..., None] * (np.cos(a)[None, :, None] * Nn[:, None, :] + np.sin(a)[None, :, None] * Bn[:, None, :])
    uv = np.stack(np.meshgrid(a / (2 * math.pi) * .35, s * 4.2), -1)
    sh = np.stack(np.meshgrid(np.zeros(NA), s), -1)
    return pts, uv, sh
STEM_P, STEM_UV, STEM_SH = stem_mesh()
IDX_S = grid_idx(NS, NA)
LEAVES = [dict(s=.36, az=.6, L=1.05, Wd=.24, up=.55), dict(s=.55, az=3.5, L=.9, Wd=.21, up=.7),
          dict(s=.22, az=2.2, L=.75, Wd=.18, up=.4)]
def leaf_pts(lf):
    base = stem_curve(np.array([lf['s']]))[0]
    d = np.array([math.cos(lf['az']), 0, math.sin(lf['az'])]); side = np.array([-d[2], 0, d[0]])
    V = VV; U = UU
    th = lf['up'] + .9 * V ** 1.4                          # sobe e cai na ponta
    L = lf['L']; ds = L / (NV - 1)
    r = np.cumsum(np.sin(th) * ds, axis=0) - np.sin(th[0]) * ds; y = np.cumsum(np.cos(th) * ds, axis=0) - np.cos(th[0]) * ds
    hw = lf['Wd'] * np.sin(np.pi * np.clip(V, 0, 1)) ** .75
    fold = .35 * np.abs(U) * hw
    P = base[None, None, :] + r[..., None] * d + (y + fold)[..., None] * np.array([0, 1., 0]) + (U * hw)[..., None] * side
    return P
SEPALS = [dict(phi=k * 2 * math.pi / 5 + .3) for k in range(5)]
def sepal_pts(sp, b):
    U, V = UU, VV; L = .42; Wd = .09
    th = lerp(2.2, 2.5, b) + .3 * V
    ds = L / (NV - 1)
    r = .06 + np.cumsum(np.sin(th) * ds, axis=0); y = np.cumsum(np.cos(th) * ds, axis=0)
    hw = Wd * np.sin(np.pi * np.clip(V * .95 + .03, 0, 1)) ** .6
    ph = sp['phi']; e = np.array([math.cos(ph), 0, math.sin(ph)]); tg = np.array([-math.sin(ph), 0, math.cos(ph)])
    return C[None, None, :] + np.array([0, -.02, 0]) + r[..., None] * e + y[..., None] * np.array([0, 1., 0]) + (U * hw)[..., None] * tg

# ---------------- destaque: pétala de perto ----------------
HERO_T = (10.75, 13.25)
def hA(t): return ramp(t, 10.25, 10.95) * (1 - ramp(t, 13.35, 13.95))
def hiA(t): return ramp(t, 11.05, 11.55) * (1 - ramp(t, 13.25, 13.8))
HP = min([p for p in PETALS if p['ring'] == 4], key=lambda p: abs(((p['phi'] - .6) + math.pi) % (2 * math.pi) - math.pi))
def _pt(u, v): return petal_pts(HP, 1.0, 11.5, U=np.array([[u]]), V=np.array([[v]]))[0, 0]
H0 = _pt(0, .58); dPu = _pt(.02, .58) - _pt(-.02, .58); dPv = _pt(0, .60) - _pt(0, .56)
HN = np.cross(dPu, dPv); HN /= np.linalg.norm(HN)
if HN @ (C + np.array([0, .6, 0]) - H0) < 0: HN = -HN
HTU = np.cross([0., 1., 0.], HN); HTU /= np.linalg.norm(HTU)
HTV = np.cross(HN, HTU)
def hero_patch(t):
    na, nb = 26, 20
    a = np.linspace(-.55, .55, na); b = np.linspace(-.4125, .4125, nb)
    A, B = np.meshgrid(a, b)
    P = H0[None, None] + A[..., None] * HTU + B[..., None] * HTV + (.05 + .22 * A ** 2)[..., None] * HN
    UV = np.stack([(A + .55) / 1.1, 1 - (B + .4125) / .825], -1)
    return P, UV, grid_idx(nb, na)
# ---------------- câmera (Catmull-Rom cíclico) ----------------
KEYS = [(0.0, (0, 2.35, 7.6), (0, 2.25, 0), 50), (3.07, (0.9, 2.6, 6.6), (0, 2.45, 0), 50),
        (5.30, (1.5, 3.3, 5.1), (0, 2.95, 0), 48), (7.53, (0.55, 5.1, 2.9), (0, 3.05, 0), 50),
        (9.76, (1.85, 3.6, 1.2), (.45, 3.25, .1), 56),
        (HERO_T[0], tuple(H0 + HN * .98 + HTU * .05), tuple(H0 + HN * .05 + HTV * .035), 50),
        (HERO_T[1], tuple(H0 + HN * .80 - HTU * .04), tuple(H0 + HN * .05 + HTV * .035), 50),
        (14.22, (.30, 1.85, .30), (0, 1.2, 0), 58),
        (15.30, (1.05, 1.25, 1.1), (0, 1.75, 0), 55), (16.45, (2.9, 2.0, 3.1), (0, 2.65, 0), 48),
        (18.68, (-1.7, 3.9, 3.9), (0, 2.75, 0), 46), (20.91, (-3.5, 3.3, 1.4), (0, 2.65, 0), 46),
        (22.10, (-.5, 2.8, 8.0), (0, 2.45, 0), 44), (23.14, (0, 2.75, 8.3), (0, 2.4, 0), 44)]
KT = np.array([k[0] for k in KEYS]); KP = np.array([k[1] for k in KEYS], float)
KL = np.array([k[2] for k in KEYS], float); KF = np.array([k[3] for k in KEYS], float)
def catmull(arr, t):
    n = len(KT); tt = t % DUR
    i = int(np.searchsorted(KT, tt, side='right') - 1)
    t0 = KT[i]; t1 = KT[i + 1] if i + 1 < n else DUR
    u = (tt - t0) / (t1 - t0); u = u * u * (3 - 2 * u) * .35 + u * .65
    p0, p1, p2, p3 = arr[(i - 1) % n], arr[i], arr[(i + 1) % n], arr[(i + 2) % n]
    return .5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
def camera(t):
    return catmull(KP, t), catmull(KL, t), float(catmull(KF, t))
def mats(t):
    pos, tg, fov = camera(t)
    f = tg - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ pos
    a = SCW / SCH; n, fa = .02, 60.; ft = 1 / math.tan(math.radians(fov) / 2)
    P = np.array([[ft / a, 0, 0, 0], [0, ft, 0, 0], [0, 0, (fa + n) / (n - fa), 2 * fa * n / (n - fa)], [0, 0, -1, 0]])
    return (P @ V).astype('f4'), r, u, pos

# ---------------- GL ----------------
ctx = computador.contexto_gl()
texB = ctx.texture((4096, 4096), 1, np.asarray(Image.open(D + 'texB.png')).tobytes())
texB.build_mipmaps(); texB.repeat_x = texB.repeat_y = True; texB.anisotropy = 16.0
texS = ctx.texture((4096, 4096), 1, np.asarray(Image.open(D + 'texS.png')).tobytes())
texS.build_mipmaps(); texS.anisotropy = 8.0
META = json.load(open(D + 'tex.json'))
def _tex(p):
    im = Image.open(D + p); tx = ctx.texture(im.size, 1, np.asarray(im).tobytes()); tx.build_mipmaps(); tx.anisotropy = 16.0
    return tx
texHB = _tex('heroB.png'); texHH = _tex('heroH.png')
SURF = ctx.program(vertex_shader='''
#version 330
uniform mat4 M;
in vec3 p; in vec2 uv; in vec2 sh; in vec4 tint;
out vec2 vuv; out vec2 vsh; out vec4 vt; out float dep;
void main(){ gl_Position = M * vec4(p,1.); vuv = uv; vsh = sh; vt = tint; dep = gl_Position.w; }''',
fragment_shader='''
#version 330
uniform sampler2D T; uniform float rimk; uniform float fillk;
in vec2 vuv; in vec2 vsh; in vec4 vt; in float dep;
out vec4 o;
void main(){
  float a = texture(T, vuv).r;
  float rim = smoothstep(.86, 1., abs(vsh.x)) * smoothstep(.0, .3, vsh.y) * .35 + smoothstep(.92, 1., vsh.y);
  float near = smoothstep(.03, .25, dep);
  float far = 1. - smoothstep(9., 16., dep) * .5;
  float base = mix(1., smoothstep(.0, .45, vsh.y), step(.5, rimk));
  vec3 c = vt.rgb * (a * 1.05 + fillk + rim * rimk) * vt.a * near * far * base;
  o = vec4(c, 1.);
}''')
SPR = ctx.program(vertex_shader='''
#version 330
uniform mat4 M; uniform vec3 R; uniform vec3 U;
in vec2 corner; in vec3 c; in vec2 wh; in vec4 rect; in vec4 tint;
out vec2 vuv; out vec4 vt;
void main(){ vec3 p = c + R * corner.x * wh.x + U * corner.y * wh.y; gl_Position = M * vec4(p,1.);
  vuv = rect.xy + vec2((corner.x + .5) * rect.z, (.5 - corner.y) * rect.w); vt = tint; }''',
fragment_shader='''
#version 330
uniform sampler2D T; in vec2 vuv; in vec4 vt; out vec4 o;
void main(){ float a = texture(T, vuv).r; o = vec4(vt.rgb * a * vt.a, 1.); }''')
DOT = ctx.program(vertex_shader='''
#version 330
uniform mat4 M; in vec3 p; in vec4 col; out vec4 vc;
void main(){ gl_Position = M * vec4(p,1.); gl_PointSize = col.a > 0. ? 3.0 : 0.; vc = col; }''',
fragment_shader='''
#version 330
in vec4 vc; out vec4 o;
void main(){ vec2 d = gl_PointCoord - .5; float k = smoothstep(.5, .1, length(d)); o = vec4(vc.rgb * vc.a * k, 1.); }''')
ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); ctx.blend_func = moderngl.ONE, moderngl.ONE
try:
    rb = ctx.renderbuffer((SCW, SCH), 4, samples=4, dtype='f2'); MS = True
except Exception:
    rb = ctx.renderbuffer((SCW, SCH), 4, dtype='f2'); MS = False
fbo = ctx.framebuffer(color_attachments=[rb])
rt = ctx.texture((SCW, SCH), 4, dtype='f2'); fbo2 = ctx.framebuffer(color_attachments=[rt])

def surf_draw(P, UV, SH, tint, idx, M, rimk=.55, fillk=.05):
    n = P.shape[0] * P.shape[1]
    data = np.concatenate([P.reshape(n, 3), UV.reshape(n, 2), SH.reshape(n, 2), np.tile(tint, (n, 1))], 1).astype('f4')
    vbo = ctx.buffer(data.tobytes()); ibo = ctx.buffer(idx.tobytes())
    vao = ctx.vertex_array(SURF, [(vbo, '3f 2f 2f 4f', 'p', 'uv', 'sh', 'tint')], ibo)
    SURF['rimk'].value = rimk; SURF['fillk'].value = fillk
    vao.render(); vao.release(); vbo.release(); ibo.release()

# ---------------- palavras voando ----------------
srng = np.random.default_rng(3)
NSPR = 1100
LANG_N = len(LANGS)
sp_lang = srng.integers(0, LANG_N, NSPR)
sp_green = srng.random(NSPR) < .30
sp_start = np.c_[srng.uniform(-3.4, 3.4, NSPR), srng.uniform(.2, 5.0, NSPR), srng.uniform(-2.5, 2.8, NSPR)]
sp_h = srng.uniform(.07, .17, NSPR)
sp_ph = srng.uniform(0, 6.28, NSPR)
sp_arr = np.where(sp_green, srng.uniform(1.4, 4.6, NSPR), srng.uniform(.7, 4.0, NSPR))
sp_dur = np.minimum(srng.uniform(1.2, 2.0, NSPR), sp_arr - .3)
sp_back = srng.uniform(END0, 23.85, NSPR)            # partem de volta no fim
def sample_targets():
    T = np.zeros((NSPR, 3))
    for i in range(NSPR):
        if sp_green[i]:
            if srng.random() < .7:
                T[i] = stem_curve(np.array([srng.uniform(.03, .97)]))[0] + srng.normal(0, .03, 3)
            else:
                lf = LEAVES[srng.integers(0, 3)]; P = leaf_pts(lf); T[i] = P[srng.integers(2, NV - 2), srng.integers(0, NU)]
        else:
            p = PETALS[srng.integers(0, len(PETALS))]; P = petal_pts(p, 0., 0.)
            T[i] = P[srng.integers(3, NV), srng.integers(0, NU)]
    return T
sp_tgt = sample_targets()
RECTS = np.array(META['rects'], 'f4')
def sprites(t):
    out = []
    for i in range(NSPR):
        a_go = float(ss((t - sp_arr[i] + sp_dur[i]) / sp_dur[i]))      # 0 parado -> 1 chegou
        a_bk = float(ss((t - sp_back[i]) / 1.0))                        # volta
        k = a_go * (1 - a_bk)
        drift = .05 * np.array([math.sin(2 * math.pi * t / DUR * 2 + sp_ph[i]), math.cos(2 * math.pi * t / DUR + sp_ph[i]), 0])
        s0 = sp_start[i] + drift
        rot = (1 - k) * 1.4 * (1 if i % 2 else -1) * k
        tg = sp_tgt[i]
        p = lerp(s0, tg, k)
        cr, sr_ = math.cos(rot), math.sin(rot)
        p = np.array([p[0] * cr - p[2] * sr_, p[1], p[0] * sr_ + p[2] * cr])
        h = lerp(sp_h[i], .035, k)
        arrived = float(cl((t - sp_arr[i]) / .45)) * (1 - float(cl((t - sp_back[i]) / .3)))
        al = 1 - arrived
        if al <= .01: continue
        rc = RECTS[sp_lang[i]]
        w = h * rc[2] / rc[3]
        col = (np.array([.35, 1.0, .62]) if sp_green[i] else np.array([1.0, .45, .7])) * (.85 + .3 * (1 - k))
        out.append([*p, w, h, *rc, *col, al])
    return np.array(out, 'f4') if out else None
quad = ctx.buffer(np.array([-.5, -.5, .5, -.5, -.5, .5, .5, .5], 'f4').tobytes())

drng = np.random.default_rng(8)
NDOT = 260
dot_p = np.c_[drng.uniform(-6, 6, NDOT), drng.uniform(-.5, 7, NDOT), drng.uniform(-6, 4, NDOT)]
dot_ph = drng.uniform(0, 6.28, NDOT); dot_c = np.where(drng.random(NDOT)[:, None] < .5, [1, .5, .75], [.5, 1, .7])

def render_scene(t):
    M, Rv, Uv, cpos = mats(t)
    fbo.use(); fbo.clear(*BG, 1.0)
    SURF['M'].write(M.T.copy().tobytes()); texB.use(0); SURF['T'].value = 0
    fa, sa, b = flowerA(t), stemA(t), bloom(t)
    ha = hA(t); fa = fa * (1 - .6 * ha - .2 * hiA(t)); sa = sa * (1 - .5 * ha)
    if sa > 0:
        g = np.array([.30, .95, .55, sa])
        reveal = ramp(t, 1.5, 4.6) if t < 12 else 1.0
        n_s = max(2, int(NS * max(reveal, .03)))
        surf_draw(STEM_P[:n_s], STEM_UV[:n_s], STEM_SH[:n_s] * 0, g * np.array([1, 1, 1, 1.15]), grid_idx(n_s, NA), M, rimk=0., fillk=.05)
        for k_, lf in enumerate(LEAVES):
            la = sa * ramp(t, 2.4 + .5 * k_, 4.8 + .3 * k_) if t < 12 else sa
            if la <= 0: continue
            P = leaf_pts(lf); UV = np.stack([(UU + 1) * .3 + k_ * .21, VV * 1.4 + .3 * k_], -1)
            SH = np.stack([UU, VV], -1)
            surf_draw(P, UV, SH, np.array([.30, .95, .55, la * .9]), IDX_P, M, rimk=.5, fillk=.05)
            mid = np.stack([np.zeros_like(UU) + .0, VV], -1)
        for sp in SEPALS:
            P = sepal_pts(sp, b); UV = np.stack([(UU + 1) * .1, VV * .4], -1)
            surf_draw(P, UV, np.stack([UU, VV], -1), np.array([.30, .95, .55, sa * .8]), IDX_P, M, rimk=.6, fillk=.06)
    if fa > 0:
        for p in PETALS:
            P = petal_pts(p, b, t)
            ratio = p['L'] / (2 * p['Wd'])
            UV = np.stack([p['uv0'][0] + (UU + 1) * .5 * p['tile'] * .5, p['uv0'][1] + VV * p['tile'] * .5 * ratio], -1)
            SH = np.stack([UU, VV], -1)
            ka = fa * [.36, .42, .5, .55, .55, .52][p['ring']] * lerp(.38, 1., b)
            surf_draw(P, UV, SH, np.append(p['tint'], ka), IDX_P, M, rimk=.5, fillk=.018)
    if ha > 0:
        P, UV, IX = hero_patch(t); SH = np.zeros(UV.shape)
        texHB.use(0); surf_draw(P, UV, SH, np.array([1.0, .50, .72, ha * .8]), IX, M, rimk=0., fillk=0.)
        hi = hiA(t); pulse = 1 + .08 * math.sin(2 * math.pi * (t - 11.05) / 1.115)
        texHH.use(0); surf_draw(P, UV, SH, np.array([1.0, .45, .70, ha * (1 - hi) * .9]), IX, M, rimk=0., fillk=0.)
        if hi > 0: surf_draw(P, UV, SH, np.array([1.0, .82, .92, hi * 2.0 * pulse]), IX, M, rimk=0., fillk=0.)
        texB.use(0)
    # pontinhos do fundo
    dp = dot_p + .15 * np.c_[np.sin(2 * math.pi * t / DUR + dot_ph), np.sin(4 * math.pi * t / DUR + dot_ph), np.zeros(NDOT)]
    dc = np.c_[dot_c, .35 + .35 * np.sin(2 * math.pi * t * 4 / DUR + dot_ph * 3)]
    vb = ctx.buffer(np.c_[dp, dc].astype('f4').tobytes()); va = ctx.vertex_array(DOT, [(vb, '3f 4f', 'p', 'col')])
    DOT['M'].write(M.T.copy().tobytes()); va.render(moderngl.POINTS); va.release(); vb.release()
    sd = sprites(t)
    if sd is not None:
        ib = ctx.buffer(sd.tobytes())
        va = ctx.vertex_array(SPR, [(quad, '2f', 'corner'), (ib, '3f 2f 4f 4f/i', 'c', 'wh', 'rect', 'tint')])
        SPR['M'].write(M.T.copy().tobytes()); SPR['R'].value = tuple(Rv); SPR['U'].value = tuple(Uv)
        texS.use(1); SPR['T'].value = 1
        va.render(moderngl.TRIANGLE_STRIP, instances=len(sd)); va.release(); ib.release()
    ctx.copy_framebuffer(fbo2, fbo)
    img = np.frombuffer(rt.read(), np.float16).reshape(SCH, SCW, 4)[::-1, :, :3].astype(np.float32)
    # brilho + tone map
    sm = cv2.resize(img, (SCW // 4, SCH // 4), interpolation=cv2.INTER_AREA)
    br = np.maximum(sm - .8, 0)
    gl = cv2.GaussianBlur(br, (0, 0), 3) * .8 + cv2.GaussianBlur(br, (0, 0), 12) * .9
    img = img + cv2.resize(gl, (SCW, SCH), interpolation=cv2.INTER_LINEAR)
    img = 1 - np.exp(-img * 1.25)
    img = np.maximum(img, BG)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

# ---------------- números ----------------
def phrase_count():
    per = META['counts']['big'] * 1.7          # frases inteiras + cortadas na borda
    tot = 0.
    for p in PETALS:
        ratio = p['L'] / (2 * p['Wd'])
        tot += per * (p['tile'] * .5) * (p['tile'] * .5 * ratio) * .78
    tot += per * (.35 * 4.2) * 1.0 + sum(per * .6 * 1.4 * .6 for _ in LEAVES)
    return int(tot)
NPHR = phrase_count()


# ---------------- interface ----------------
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTER_R = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SERIF_I = '/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf'
fI = lambda p, s: computador.abrir_fonte(p, s)
f_tab = fI(INTER_M, 22); f_lab = fI(INTER_M, 19); f_num = fI(INTER_B, 50); f_den = fI(INTER_R, 22)
f_cap = fI(INTER_B, 44); f_ph = fI(INTER_M, 20); f_ms = fI(MONO, 19); f_code = fI(MONO, 22); f_q = fI(SERIF_I, 38)
_sf = {}
def fscript(txt, size=22):
    k = (font_for(txt), size)
    if k not in _sf: _sf[k] = fI(k[0], size)
    return _sf[k]
def fmt(n): return f'{int(n):,}'.replace(',', '.')
NPH_R = int(round(NPHR, -2))
LINES = ['['] + ['  {"idioma": "%s", "texto": "%s"},' % (a, b) for a, b in LANGS]
LINES[-1] = LINES[-1].rstrip(',')
LINES += [']', '', '// %d idiomas · %s frases · uma rosa' % (LANG_N, fmt(NPH_R))]
T_LINE = .35 + np.arange(LANG_N) * (7.1 / LANG_N)
def typed_state(t):
    """(n linhas completas, fração da linha atual)"""
    if t >= END0:
        u = ramp(t, END0, 24.85); n = int(round((len(LINES)) * (1 - u)))
        return max(1, n), 0.
    if t < .35: return 1, 0.
    if t < 7.5:
        k = int(np.searchsorted(T_LINE, t)); frac = 1 - (T_LINE[k] - t) / (7.1 / LANG_N) if k < LANG_N else 0
        return 1 + k, float(cl(frac))
    if t < 21.0: return LANG_N + 2, 0.
    u = float(cl((t - 21.0) / 1.5))
    return len(LINES), (u if u < 1 else 0.)
C_P = (150, 158, 180); C_KEY = (130, 170, 255); C_LANG = (247, 160, 108); C_TXT = (255, 150, 195); C_COM = (100, 110, 135)
def tok_line(line):
    if line.startswith('//'): return [(line, C_COM)]
    out = []; i = 0; q = 0
    while i < len(line):
        if line[i] == '"':
            j = line.find('"', i + 1); j = len(line) if j < 0 else j + 1
            seg = line[i:j]; q += 1
            out.append((seg, C_KEY if q in (1, 3) else C_LANG if q == 2 else C_TXT)); i = j
        else:
            j = i
            while j < len(line) and line[j] != '"': j += 1
            out.append((line[i:j], C_P)); i = j
    return out
def draw_mixed(d, x, y, txt, col):
    if all(ord(c) < 0x0370 or 0x1E00 <= ord(c) <= 0x1EFF or ord(c) in (0x02BB,) for c in txt):
        d.text((x, y), txt, font=f_code, fill=col); return x + f_code.getlength(txt)
    q0, body, q1 = txt[:1], txt[1:-1] if txt.endswith('"') else txt[1:], '"' if txt.endswith('"') else ''
    d.text((x, y), q0, font=f_code, fill=col); x += f_code.getlength(q0)
    f = fscript(body); d.text((x, y - 3), body, font=f, fill=col); x += f.getlength(body)
    if q1: d.text((x, y), q1, font=f_code, fill=col); x += f_code.getlength(q1)
    return x
def win(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 18, fill=(12, 11, 16), outline=(34, 32, 44), width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 22 + i * 30, y0 + 18, x0 + 38 + i * 30, y0 + 34], fill=col)
ED_Y = 1286
BASE = Image.new('RGB', (W, H), (6, 5, 9)); bd = ImageDraw.Draw(BASE)
win(bd, (14, 44, W - 14, SC_Y + SCH + 22))
t_ = 'rosa.py  ·  Python  ·  OpenGL'
bd.text(((W - f_tab.getlength(t_)) / 2, 56), t_, font=f_tab, fill=(150, 150, 172))
bd.text((W - 40 - f_ms.getlength('prévia ao vivo'), 60), 'prévia ao vivo', font=f_ms, fill=(80, 80, 100))
cap1 = 'pov: escrevi “eu te amo” %s vezes…' % fmt(NPH_R); cap2 = 'em %d idiomas' % LANG_N
bd.text(((W - f_cap.getlength(cap1)) / 2, 1162), cap1, font=f_cap, fill=(242, 240, 246))
bd.text(((W - f_cap.getlength(cap2)) / 2, 1214), cap2, font=f_cap, fill=(242, 240, 246))
win(bd, (14, ED_Y, W - 14, 1900))
bd.rectangle([16, ED_Y + 48, W - 16, ED_Y + 94], fill=(15, 14, 20))
x = 16
for i, name in enumerate(['idiomas.json', 'rosa.py', 'petalas.py']):
    w = f_tab.getlength(name) + 48
    if i == 0:
        bd.rectangle([x, ED_Y + 48, x + w, ED_Y + 94], fill=(26, 24, 34)); bd.rectangle([x, ED_Y + 91, x + w, ED_Y + 94], fill=(255, 120, 180))
    bd.text((x + 24, ED_Y + 58), name, font=f_tab, fill=(232, 230, 240) if i == 0 else (110, 108, 128)); x += w
bd.line([16, 1858, W - 16, 1858], fill=(32, 30, 42), width=2)
BASE_A = np.asarray(BASE).copy()
STAGES = [('botão', 0, G[1], (255, 120, 180)), ('caule', G[1], G[2], (90, 230, 150)),
          ('flor', G[2], G[9], (255, 150, 200)), ('frase', G[9], END0, (240, 230, 245))]
CODE_Y0 = ED_Y + 112; LH = 36; ROWS_V = 12
def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    # contadores
    back = 1 - ramp(t, END0, 24.85)
    nphr = NPH_R * (1 - (1 - cl((t - .3) / 9.46)) ** 2.2) * back
    nl, _ = typed_state(t); nlang = min(LANG_N, max(0, nl - 1)) if t < END0 else LANG_N * back
    x0, y0 = 40, SC_Y + 24
    d.text((x0, y0), 'frases', font=f_lab, fill=(170, 166, 185), stroke_width=3, stroke_fill=(6, 5, 9))
    s1 = fmt(nphr); d.text((x0, y0 + 22), s1, font=f_num, fill=(250, 248, 252), stroke_width=4, stroke_fill=(6, 5, 9))
    d.text((x0 + f_num.getlength(s1) + 10, y0 + 46), '/ ' + fmt(NPH_R), font=f_den, fill=(150, 146, 165), stroke_width=3, stroke_fill=(6, 5, 9))
    d.text((x0, y0 + 92), 'idiomas', font=f_lab, fill=(170, 166, 185), stroke_width=3, stroke_fill=(6, 5, 9))
    s2 = str(int(round(nlang))); d.text((x0, y0 + 114), s2, font=f_num, fill=(250, 248, 252), stroke_width=4, stroke_fill=(6, 5, 9))
    d.text((x0 + f_num.getlength(s2) + 10, y0 + 138), '/ %d' % LANG_N, font=f_den, fill=(150, 146, 165), stroke_width=3, stroke_fill=(6, 5, 9))
    # frase final
    qa = ramp(t, 21.2, 21.9) * (1 - ramp(t, 22.95, 23.4))
    if qa > 0:
        A = int(255 * qa)
        for k, q in enumerate(['As palavras mudam de idioma.', 'O amor continua o mesmo.']):
            d.text(((W - f_q.getlength(q)) / 2, SC_Y + SCH - 190 + k * 52 + int(8 * (1 - qa))), q, font=f_q, fill=(245, 220, 232, A))
    # barra de etapas
    y = SC_Y + SCH - 48
    d.rectangle([16, y, W - 16, y + 48], fill=(9, 8, 13, 235))
    prog = cl(t / END0) if t < END0 else 1 - ramp(t, END0, 24.85)
    d.rectangle([16, y, 16 + (W - 32) * prog, y + 3], fill=(255, 120, 180))
    xx = 34
    for name, a, b, col in STAGES:
        on = (a <= t < b) or (name == 'frase' and t >= G[9] and t < END0)
        done = t >= a and prog > .01
        cc = col if (on or done) else (58, 56, 72)
        d.ellipse([xx, y + 18, xx + 12, y + 30], fill=cc)
        if on: d.ellipse([xx - 4, y + 14, xx + 16, y + 34], outline=(*col, 150), width=2)
        d.text((xx + 20, y + 12), name, font=f_ph, fill=(240, 238, 246) if on else (180, 176, 195) if done else (88, 86, 104))
        xx += 48 + f_ph.getlength(name)
    secs = t if t < END0 else END0 * (1 - ramp(t, END0, 24.85))
    lab = ('↺ ' if t >= END0 else '') + '00:%02d' % int(secs)
    d.text((W - 40 - f_ms.getlength(lab), y + 14), lab, font=f_ms, fill=(120, 116, 135))
    # editor
    nl, frac = typed_state(t)
    vis = LINES[:nl]
    if frac > 0 and nl < len(LINES) + 1 and nl <= len(LINES):
        cur_full = LINES[nl - 1] if t >= 21.0 else LINES[nl - 1]
    cur = nl - 1
    first = max(0, cur - (ROWS_V - 2))
    for k in range(ROWS_V):
        li = first + k
        if li >= nl: break
        line = LINES[li]
        if li == cur and frac > 0:
            line = line[:max(1, int(len(line) * frac))]
        yy = CODE_Y0 + k * LH
        if li == cur: d.rectangle([16, yy - 4, W - 16, yy + LH - 6], fill=(26, 24, 36))
        d.text((24, yy), f'{li + 1:>3}', font=f_code, fill=(232, 230, 240) if li == cur else (72, 70, 90))
        x = 82
        for tok, col in tok_line(line): x = draw_mixed(d, x, yy, tok, col)
        if li == cur and (t * 2.2) % 2 < 1.3: d.rectangle([x + 2, yy + 1, x + 4, yy + 27], fill=(255, 120, 180))
    d.ellipse([34, 1872, 46, 1884], fill=(98, 230, 150) if (t * 2) % 2 < 1.4 else (40, 90, 60))
    d.text((56, 1866), f'ao vivo    JSON    UTF-8    Ln {cur + 1}', font=f_lab, fill=(110, 108, 128))

def frame(t):
    arr = BASE_A.copy()
    arr[SC_Y:SC_Y + SCH, 16:16 + SCW] = render_scene(t)
    im = Image.fromarray(arr); overlay(im, t)
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'count': print(NPHR, NPH_R, LANG_N, 'MSAA', MS)
    elif sys.argv[1] == 'still':
        for ts in sys.argv[2:]: Image.fromarray(frame(float(ts))).save(OUT + f'still_{float(ts):05.2f}.png')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); tmp = OUT + f'part_{a}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print('ok', a, b)
