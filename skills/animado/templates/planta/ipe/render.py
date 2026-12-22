# Pixel Art /Python #4 v2 - "Ipê das 4 estações" (loop infinito, 36 s, câmera girando 360°)
import sys, os, math, subprocess
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2)]
import computador
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

OUT = AQUI + '/out2/'; os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 36.0
COLS, ROWS, CELL = 270, 250, 4
SW, SH = COLS * 2, ROWS * 2
SC_Y = 110
BGc = (7, 8, 12)

def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ss5(x): x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10)
def ramp(t, a, b): return ss((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u

# ---------------- linha do tempo ----------------
G_UP = (0.5, 5.0); G_DOWN = (33.0, 35.0)
WOOD_UP = (5.0, 7.3); WOOD_DOWN = (31.6, 33.3)
SPR, SUM, AUT, WIN, BACK = 7.5, 13.5, 19.5, 25.5, 31.5
HOLD = 35.3
ERASE = (31.8, 34.9)
STAGES = [('Crescendo', 0.5, SPR, (110, 255, 160)), ('Primavera', SPR, SUM, (255, 205, 60)),
          ('Verão', SUM, AUT, (110, 220, 100)), ('Outono', AUT, WIN, (240, 130, 50)),
          ('Inverno', WIN, BACK, (170, 210, 255)), ('Recomeçando', BACK, HOLD, (110, 255, 160))]
def growth(t): return ramp(t, *G_UP) * (1 - ramp(t, *G_DOWN))
def woodW(t): return ramp(t, *WOOD_UP) * (1 - ramp(t, *WOOD_DOWN))
def ringA(t): return 1 - ramp(t, 4.6, 6.2) + ramp(t, 34.0, 35.2)
def groundA(t): return ramp(t, 4.8, 6.4) * (1 - ramp(t, 33.0, 34.8))
def starsA(t): return .35 + .65 * ramp(t, 6, 9) * (1 - ramp(t, 31.5, 34))

# câmera: volta de 360° durante as estações + aproximação, grua e mergulho
def cam(t):
    u = ss5((t - 6.8) / (BACK + .6 - 6.8))                 # 0 -> 1
    yaw = 2 * math.pi * u + .18 * math.sin(2 * math.pi * t / DUR)
    w = math.sin(math.pi * cl((t - 6.8) / (BACK + .6 - 6.8)))  # 0 nas pontas
    # fases: verão perto, outono baixo, inverno alto
    k_sum = math.exp(-((t - 16.5) / 3.2) ** 2); k_aut = math.exp(-((t - 22.5) / 3.0) ** 2)
    k_win = math.exp(-((t - 28.2) / 2.8) ** 2); k_spr = math.exp(-((t - 10.5) / 3.0) ** 2)
    dist = 11.5 - .7 * k_sum - .9 * k_spr + .8 * k_win
    pitch = math.radians(9 + 10 * k_win - 9 * k_aut + 3 * k_spr)
    look_y = 3.7 + .3 * k_sum - .6 * k_aut + .2 * k_win
    roll = math.radians(2.5) * math.sin(2 * math.pi * t / 12) * w
    return yaw, dist, pitch, look_y, roll

# ---------------- árvore ----------------
rng = np.random.default_rng(42)
segs = []; tips = []
def perp(d):
    a = np.array([1., 0., 0.]) if abs(d[0]) < .9 else np.array([0., 0., 1.])
    u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u); return u, v
def branch(p, d, L, r, lev, d0, az0):
    e = p + d * L
    segs.append((p, e, r, lev, d0, L))
    if lev == 7:
        tips.append(e); return
    n = 3 if lev in (1, 2) and rng.random() < .55 else 2
    u, v = perp(d)
    for k in range(n):
        az = az0 + k * 2 * math.pi / n + rng.uniform(-.4, .4)
        spread = math.radians(rng.uniform(26, 40) + (8 if lev < 2 else 0))
        nd = d * math.cos(spread) + (u * math.cos(az) + v * math.sin(az)) * math.sin(spread)
        nd = nd + np.array([0, .10 if lev > 2 else 0, 0]); nd /= np.linalg.norm(nd)
        branch(e, nd, L * rng.uniform(.70, .80), r * .68, lev + 1, d0 + L, az + 2.4)
td = np.array([.08, 1., .03]); td /= np.linalg.norm(td)
branch(np.zeros(3), td, 2.0, .24, 0, 0., .3)
MAXD = max(s[4] + s[5] for s in segs); tips = np.array(tips)

CAM = None
def set_cam(t):
    global CAM
    yaw, dist, pitch, ly, roll = cam(t)
    CAM = (math.cos(yaw), math.sin(yaw), dist, math.cos(pitch), math.sin(pitch), ly, math.cos(roll), math.sin(roll))
FOC = 540.0
def project(P):
    c, s, dist, cp, sp, ly, cr, sr = CAM
    x = P[:, 0] * c - P[:, 2] * s; z = P[:, 0] * s + P[:, 2] * c
    y = P[:, 1] - ly
    y2 = y * cp + z * sp; z2 = -y * sp + z * cp
    dep = np.maximum(dist + z2, .5)
    X = FOC * x / dep; Y = FOC * y2 / dep
    return SW / 2 + X * cr - Y * sr, SH * .5 - (X * sr + Y * cr), dep

# copa: pontos em volta das pontas (flores -> folhas -> folhas secas)
FL = []
for tp in tips:
    for k in range(13):
        off = rng.normal(0, .31, 3); off[1] = abs(off[1]) * .7 + .05
        FL.append(tp + off)
FL = np.array(FL); NFL = len(FL)
rank = np.argsort(np.argsort(FL[:, 1] * .6 + rng.random(NFL) * 2.2)) / NFL
fl_in = SPR + .1 + 3.6 * rank                          # flores abrindo na primavera
tr1 = SUM - .6 + 2.2 * rng.random(NFL)                  # amarelo -> verde
tr2 = AUT - .4 + 2.6 * rng.random(NFL)                  # verde -> laranja
fl_out = AUT + 2.2 + (WIN - AUT - 1.6) * rng.random(NFL)  # folhas caindo no outono
fl_r = rng.uniform(1.5, 2.7, NFL)
YEL = np.array([[255, 214, 64], [255, 196, 40], [255, 232, 120], [255, 178, 30], [250, 222, 90]])
GRN = np.array([[70, 190, 80], [100, 215, 90], [45, 150, 70], [140, 225, 100], [60, 170, 110]])
AUTC = np.array([[235, 120, 40], [210, 70, 40], [245, 170, 50], [180, 90, 45], [230, 95, 30]])
cY = YEL[rng.integers(0, 5, NFL)]; cG = GRN[rng.integers(0, 5, NFL)]; cA = AUTC[rng.integers(0, 5, NFL)]

def crown_color(t):
    u1 = np.clip((t - tr1) / .8, 0, 1)[:, None]; u2 = np.clip((t - tr2) / .8, 0, 1)[:, None]
    col = cY * (1 - u1) + cG * u1
    return col * (1 - u2) + cA * u2

# partículas (posição analítica): 0 pétala, 1 folha seca, 2 neve, 3 vagalume
P_T, P_S, P_V, P_K, P_C = [], [], [], [], []
def addp(ts, src, vx, vy, ph, life, kind, col):
    P_T.append(ts); P_S.append(src); P_V.append((vx, vy, ph, life)); P_K.append(kind); P_C.append(col)
for k in range(260):                                     # pétalas da primavera
    i = rng.integers(0, NFL); ts = rng.uniform(SPR + 2.5, SUM + .5)
    addp(ts, FL[i], rng.uniform(.4, 1), rng.uniform(.8, 1.3), rng.uniform(0, 6.28), rng.uniform(1.4, 2.2), 0, cY[i])
for i in range(0, NFL, 3):                               # folhas caindo no outono
    addp(fl_out[i], FL[i], rng.uniform(.3, 1.2), rng.uniform(.9, 1.5), rng.uniform(0, 6.28), rng.uniform(1.8, 2.6), 1, cA[i])
for k in range(900):                                     # neve
    ts = rng.uniform(WIN - .8, BACK - 1.2); src = np.array([rng.uniform(-7, 7), 9.5, rng.uniform(-7, 7)])
    addp(ts, src, rng.uniform(-.2, .3), rng.uniform(1.6, 2.4), rng.uniform(0, 6.28), 4.2, 2, np.array([240, 246, 255]))
for k in range(70):                                      # vagalumes no verão
    i = rng.integers(0, NFL); ts = rng.uniform(SUM + .3, AUT - 2.5)
    addp(ts, FL[i] + rng.normal(0, .6, 3), rng.uniform(-.25, .25), -rng.uniform(.05, .2), rng.uniform(0, 6.28), 2.6, 3, np.array([210, 255, 120]))
P_T = np.array(P_T); P_S = np.array(P_S); P_V = np.array(P_V); P_K = np.array(P_K); P_C = np.array(P_C) / 255.

ROCKS = []
for k in range(9):
    a = rng.uniform(0, 6.28); rr = rng.uniform(.7, 1.7)
    ROCKS.append((np.array([math.cos(a) * rr, .02, math.sin(a) * rr]), rng.uniform(.10, .19), rng.uniform(.45, .75)))
NC = 700
ca_ = rng.uniform(0, 6.28, NC); cr_ = 2.6 * np.sqrt(rng.random(NC))
CARP = np.c_[np.cos(ca_) * cr_ + .2, np.full(NC, .01), np.sin(ca_) * cr_]
carp_ph = rng.random(NC)
def carpet(t):
    """cor e alfa do chão por estação (pétalas amarelas, grama, folhas, neve)"""
    keys = [(SPR + 2.5, YEL[1]), (SUM + 1.5, GRN[2] * .8), (AUT + 3.5, AUTC[0]), (WIN + 2.5, np.array([235, 242, 255]))]
    col = keys[0][1].astype(float)
    for (ta, ca), (tb, cb) in zip(keys, keys[1:]):
        if t > ta: col = lerp(ca.astype(float), cb.astype(float), ramp(t, ta, tb))
    cover = np.clip((t - (SPR + 1.5 + 2.5 * carp_ph)) / .5, 0, 1) * (1 - np.clip((t - (BACK + .2 + 1.4 * carp_ph)) / .4, 0, 1))
    return col / 255, cover
SEED = np.array([[math.cos(a) * rr, .06 + abs(rng.normal(0, .08)), math.sin(a) * rr] for a, rr in
                 zip(rng.uniform(0, 6.28, 60), rng.uniform(.1, 1.5, 60))])
STARS = np.c_[rng.uniform(0, SW, 110), rng.uniform(0, SH * .6, 110), rng.uniform(.3, 1, 110)]
SKY = {'Crescendo': (0, 0, 0), 'Primavera': (60, 30, 50), 'Verão': (50, 40, 10), 'Outono': (60, 25, 5), 'Inverno': (15, 35, 70)}
def sky_tint(t):
    seq = [(0, 'Crescendo'), (SPR, 'Primavera'), (SUM, 'Verão'), (AUT, 'Outono'), (WIN, 'Inverno'), (BACK, 'Crescendo')]
    col = np.array(SKY['Crescendo'], float)
    for (ta, a), (tb, b) in zip(seq, seq[1:]):
        if t >= ta: col = lerp(np.array(SKY[a], float), np.array(SKY[b], float), ramp(t, tb - 1.2, tb + .3))
    return col / 255

GREEN = (0.45, 1.0, 0.62)
def draw_scene(t):
    set_cam(t)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH); c = cairo.Context(surf)
    c.set_source_rgb(*[v / 255 for v in BGc]); c.paint()
    tint = sky_tint(t)
    g = cairo.LinearGradient(0, 0, 0, SH * .8)
    g.add_color_stop_rgba(0, *tint, .9); g.add_color_stop_rgba(1, *tint, 0); c.set_source(g); c.paint()
    sa = starsA(t)
    for x, y, b in STARS:
        tw = .6 + .4 * math.sin(2 * math.pi * t / 3 + x)
        c.set_source_rgba(1, .95, .85, sa * b * tw * .7); c.rectangle(x, y, 1.6, 1.6); c.fill()
    ga = groundA(t)
    O = project(np.array([[0, 0, 0.]]))
    if ga > 0:
        # disco do chão desenhado em 3D (acompanha o giro e o mergulho da câmera)
        ang = np.linspace(0, 2 * math.pi, 60)
        for R, al in ((3.6, .55), (3.0, .75), (2.3, 1.)):
            P = np.c_[np.cos(ang) * R, np.zeros(60), np.sin(ang) * R]
            X, Y, _ = project(P)
            c.move_to(X[0], Y[0])
            for x, y in zip(X[1:], Y[1:]): c.line_to(x, y)
            c.close_path(); c.set_source_rgba(.12, .09, .10, ga * al); c.fill()
        for p, r, sh in ROCKS:
            X, Y, D = project(p[None]); rad = r * FOC / D[0]
            c.save(); c.translate(X[0], Y[0]); c.scale(1, .55)
            c.set_source_rgba(.40 * sh, .36 * sh, .36 * sh, ga); c.arc(0, 0, rad, 0, 6.29); c.restore(); c.fill()
        col, cover = carpet(t)
        mk = cover > 0
        if mk.any():
            X, Y, D = project(CARP[mk])
            for x, y, A_, d in zip(X, Y, cover[mk], D):
                sc = 11.5 / d
                c.set_source_rgba(*col, A_ * ga * .85); c.save(); c.translate(x, y); c.scale(1.8 * sc, .9 * sc); c.arc(0, 0, 1, 0, 6.29); c.restore(); c.fill()
    ra = ringA(t)
    if ra > 0:
        ang = np.linspace(0, 2 * math.pi, 72)
        for R, al in ((2.3, 1.), (2.05, .35)):
            P = np.c_[np.cos(ang) * R, np.zeros_like(ang), np.sin(ang) * R]
            X, Y, _ = project(P)
            c.move_to(X[0], Y[0])
            for x, y in zip(X[1:], Y[1:]): c.line_to(x, y)
            c.close_path(); c.set_source_rgba(*GREEN, ra * al * .9); c.set_line_width(1.6); c.stroke()
        X, Y, D = project(SEED)
        pulse = .7 + .3 * math.sin(2 * math.pi * t / 2.0)
        for x, y in zip(X, Y):
            c.set_source_rgba(*GREEN, ra * .85 * pulse); c.arc(x, y, 1.5, 0, 6.29); c.fill()
    # galhos + copa ordenados por profundidade juntos
    gg = growth(t) * MAXD; ww = woodW(t)
    snow = ramp(t, WIN + .5, WIN + 3.5) * (1 - ramp(t, BACK - .3, BACK + 1.2))
    items = []
    for (p0, p1, r, lev, d0, L) in segs:
        if gg <= d0: continue
        f = cl((gg - d0) / L); e = p0 + (p1 - p0) * f
        dn = (d0 + L * .5) / MAXD
        items.append((p0, e, r, lev, cl((ww * 1.25 - dn) / .25)))
    draws = []
    if items:
        P0 = np.array([i[0] for i in items]); P1 = np.array([i[1] for i in items])
        X0, Y0, D0 = project(P0); X1, Y1, D1 = project(P1)
        for k in range(len(items)): draws.append(((D0[k] + D1[k]) / 2 + .05, 0, k))
    a_in = np.clip((t - fl_in) / .35, 0, 1)
    pop = np.where(a_in < 1, np.sin(a_in * math.pi * .5) * (1 + .35 * np.sin(a_in * math.pi)), 1.0)
    out = np.clip((t - fl_out) / .3, 0, 1)
    sum_k = ramp(t, SUM - .5, SUM + 1.5) * (1 - ramp(t, AUT, AUT + 2))
    s = pop * (1 - out) * (t >= fl_in) * (1 + .05 * sum_k)
    vis = np.where(s > .02)[0]
    if len(vis):
        FX, FY, FD = project(FL[vis]); FC = crown_color(t)[vis] / 255
        for j in range(len(vis)): draws.append((FD[j], 1, j))
    draws.sort(key=lambda d: -d[0])
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    dist = CAM[2]
    for dep, kind, k in draws:
        if kind == 1:
            sh = cl(1.25 - (dep - dist) * .25 + .15, .5, 1.05)
            c.set_source_rgb(*np.clip(FC[k] * sh, 0, 1)); c.arc(FX[k], FY[k], fl_r[vis[k]] * s[vis[k]] * 11.5 / dep, 0, 6.29); c.fill()
            continue
        p0, e, r, lev, w = items[k]
        rad = r * FOC / dep
        if w < 1:
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            c.set_source_rgba(*GREEN, (1 - w) * (.95 if lev < 4 else .75)); c.set_line_width(1.1)
            if rad > 2.2:
                d = e - p0; ln = np.linalg.norm(d)
                if ln > 1e-4:
                    u, v = perp(d / ln)
                    for o in (u * r, -u * r, v * r, -v * r):
                        A = project(np.array([p0 + o, e + o * .9]))
                        c.move_to(A[0][0], A[1][0]); c.line_to(A[0][1], A[1][1]); c.stroke()
                    nr = max(1, int(ln / .28)); ang = np.linspace(0, 2 * math.pi, 10)
                    for j in range(nr + 1):
                        q = p0 + d * (j / nr); rr = r * (1 - .1 * j / nr)
                        A = project(q + np.outer(np.cos(ang), u * rr) + np.outer(np.sin(ang), v * rr))
                        c.move_to(A[0][0], A[1][0])
                        for x, y in zip(A[0][1:], A[1][1:]): c.line_to(x, y)
                        c.stroke()
            else:
                c.move_to(X0[k], Y0[k]); c.line_to(X1[k], Y1[k]); c.stroke()
            c.set_line_cap(cairo.LINE_CAP_ROUND)
        if w > 0:
            lw = max(1.0, rad * 2)
            c.set_source_rgba(.10, .06, .05, w); c.set_line_width(lw + 1.6)
            c.move_to(X0[k], Y0[k]); c.line_to(X1[k], Y1[k]); c.stroke()
            c.set_source_rgba(.36, .23, .16, w); c.set_line_width(lw)
            c.move_to(X0[k], Y0[k]); c.line_to(X1[k], Y1[k]); c.stroke()
            if lw > 3:
                c.set_source_rgba(.55, .38, .26, w * .8); c.set_line_width(lw * .3)
                c.move_to(X0[k] - lw * .22, Y0[k]); c.line_to(X1[k] - lw * .22, Y1[k]); c.stroke()
            dvec = e - p0; flat = 1 - abs(dvec[1]) / (np.linalg.norm(dvec) + 1e-6)
            if snow > 0 and lev < 7 and flat > .15:          # neve em cima dos galhos mais deitados
                c.set_source_rgba(.88, .92, .98, snow * w * .95 * min(1, (flat - .15) * 3)); c.set_line_width(max(1.2, lw * .6))
                c.move_to(X0[k], Y0[k] - lw * .45); c.line_to(X1[k], Y1[k] - lw * .45); c.stroke()
    # partículas
    age = t - P_T; m = np.where((age > 0) & (age < P_V[:, 3]))[0]
    if len(m):
        a = age[m]; S = P_S[m]; V = P_V[m]; K = P_K[m]
        pos = S.copy()
        pos[:, 0] += V[:, 0] * a + np.where(K == 1, .5, .25) * np.sin(a * 2.4 + V[:, 2])
        pos[:, 1] -= V[:, 1] * a
        pos[:, 2] += .25 * np.cos(a * 2 + V[:, 2])
        al = np.clip((V[:, 3] - a) / .5, 0, 1) * np.clip(a / .2, 0, 1)
        al = al * np.where(K == 2, 1 - ramp(t, BACK, BACK + 2.2), 1.0)
        ok = (pos[:, 1] > .02) | (K == 3)
        if ok.any():
            X, Y, D = project(pos[ok])
            for x, y, A_, ph, kk, col, d in zip(X, Y, al[ok], V[ok, 2], K[ok], P_C[m][ok], D):
                sc = 11.5 / d
                if kk == 3:
                    A_ *= .5 + .5 * math.sin(2 * math.pi * t * 1.5 + ph * 3)
                    c.set_source_rgba(*col, A_); c.arc(x, y, 1.6 * sc, 0, 6.29); c.fill(); continue
                fl = .5 + .5 * abs(math.sin(2 * math.pi * t * (1.2 if kk != 2 else .4) + ph))
                rr = (2.3 if kk == 1 else 1.9 if kk == 0 else 1.5) * sc
                c.set_source_rgba(*col, A_); c.save(); c.translate(x, y); c.scale(rr, rr * (fl if kk != 2 else 1)); c.arc(0, 0, 1, 0, 6.29); c.restore(); c.fill()
    arr = np.frombuffer(surf.get_data(), np.uint8).reshape(SH, surf.get_stride() // 4, 4)[:, :SW, 2::-1]
    return np.ascontiguousarray(arr)

tile = np.zeros((CELL, CELL), np.float32); tile[0:3, 0:3] = 1.0
for (y, x) in [(0, 0), (0, 2), (2, 0), (2, 2)]: tile[y, x] = .6
TILE = (np.tile(tile, (ROWS, COLS))[..., None] * 256).astype(np.uint16)
EMPTY = np.array([16, 18, 24], np.uint16)
def scene_dots(t):
    small = cv2.resize(draw_scene(t), (COLS, ROWS), interpolation=cv2.INTER_AREA)
    up = np.repeat(np.repeat(np.maximum(small.astype(np.uint16), EMPTY), CELL, 0), CELL, 1)
    img = ((up * TILE + np.array(BGc, np.uint16) * (256 - TILE)) >> 8).astype(np.uint8)
    lum = small.max(2).astype(np.float32)
    bright = small.astype(np.float32) * np.clip((lum - 90) / 120, 0, 1)[..., None]
    gl = cv2.GaussianBlur(bright, (0, 0), 5) * 1.1 + cv2.GaussianBlur(bright, (0, 0), 14) * .7
    gl = cv2.resize(gl, (COLS * CELL, ROWS * CELL), interpolation=cv2.INTER_LINEAR)
    return cv2.add(img, np.clip(gl, 0, 255).astype(np.uint8))

# ---------------- código ----------------
CODE = '''# ipe.py: um ipê de código nas 4 estações
from pontos import Tela, Vec, vento, neve

tela = Tela(270, 250, fundo="#07080c")
copa = []

def galho(p, d, tam, nivel):
    fim = p + d * tam
    tela.linha(p, fim, cor="verde")
    if nivel == 7:
        return copa.append(fim)
    for _ in range(2):
        nova = d.girar(32, acaso=True)
        galho(fim, nova, tam * .76,
              nivel + 1)

galho(Vec(0, 0, 0), Vec.CIMA, 2.0, 0)
tela.casca(cor="#5b3a29")

tela.camera.orbitar(graus=360)
tela.florir(copa, "#ffc83d")  # primavera
tela.folhas(copa, "#4cb85a")  # verão
vento.derrubar("#e8783a")     # outono
neve.cair(flocos=900)         # inverno
tela.loop(estacoes=4)
'''
LINES = CODE.rstrip('\n').split('\n'); NCH = len(CODE.rstrip('\n'))
def line_start(i): return sum(len(l) + 1 for l in LINES[:i])
def fl_(p): return next(i for i, l in enumerate(LINES) if l.startswith(p))
blocks = [(0, fl_('def galho'), (0.25, 1.5)), (fl_('def galho'), fl_('galho(Vec'), (1.5, 4.3)),
          (fl_('galho(Vec'), fl_('tela.casca'), (4.3, 5.0)), (fl_('tela.casca'), fl_('tela.camera'), (5.0, 6.0)),
          (fl_('tela.camera'), fl_('tela.florir'), (6.0, 7.0)), (fl_('tela.florir'), fl_('tela.folhas'), (7.3, 8.5)),
          (fl_('tela.folhas'), fl_('vento'), (13.3, 14.5)), (fl_('vento'), fl_('neve'), (19.3, 20.5)),
          (fl_('neve'), fl_('tela.loop'), (25.3, 26.5)), (fl_('tela.loop'), len(LINES), (29.4, 30.4))]
crng = np.random.default_rng(7)
char_t = np.zeros(NCH)
for l0, l1, (s, e) in blocks:
    c0, c1 = line_start(l0), min(line_start(l1), NCH)
    wts = crng.uniform(.6, 1.4, c1 - c0); txt = CODE[c0:c1]
    for k, ch in enumerate(txt):
        if ch == '\n': wts[k] = 3.0
        elif ch == ' ' and k > 0 and txt[k - 1] == ' ': wts[k] = .15
    char_t[c0:c1] = s + (e - s - .08) * np.cumsum(wts) / wts.sum()
np.save(OUT + 'char_t.npy', char_t[[ch not in ' \n' for ch in CODE[:NCH]]])
np.save(OUT + 'fl_in.npy', fl_in); np.save(OUT + 'fl_out.npy', fl_out)
def typed(t):
    if t > ERASE[0]: return int(NCH * (1 - ramp(t, *ERASE)))
    return int(np.searchsorted(char_t, t, side='right'))

KW = {'import', 'from', 'def', 'return', 'for', 'in', 'if', 'True'}
C_TXT = (205, 214, 230); C_KW = (199, 146, 234); C_FN = (130, 170, 255)
C_STR = (195, 232, 141); C_NUM = (247, 140, 108); C_COM = (100, 110, 135); C_CLS = (255, 203, 107)
def tokenize(line):
    out = []; i = 0
    while i < len(line):
        ch = line[i]
        if ch == '#': out.append((line[i:], C_COM)); break
        if ch == '"':
            j = line.find('"', i + 1); j = len(line) if j < 0 else j + 1
            out.append((line[i:j], C_STR)); i = j
        elif ch.isdigit() or (ch == '.' and i + 1 < len(line) and line[i + 1].isdigit()):
            j = i + 1
            while j < len(line) and (line[j].isdigit() or line[j] == '.'): j += 1
            out.append((line[i:j], C_NUM)); i = j
        elif ch.isalpha() or ch == '_':
            j = i
            while j < len(line) and (line[j].isalnum() or line[j] == '_'): j += 1
            w = line[i:j]
            col = C_KW if w in KW else C_CLS if w in ('Tela', 'Vec', 'CIMA', 'range') else C_FN if j < len(line) and line[j] == '(' else C_TXT
            out.append((w, col)); i = j
        else:
            out.append((ch, (137, 221, 255) if ch in '=*+-' else C_TXT)); i += 1
    return out

MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
f_code = computador.abrir_fonte(MONO, 26); f_small = computador.abrir_fonte(INTER_M, 21)
f_tab = computador.abrir_fonte(INTER_M, 22); f_cap = computador.abrir_fonte(INTER_B, 46)
f_ph = computador.abrir_fonte(INTER_M, 20); f_mono_s = computador.abrir_fonte(MONO, 20)
f_big = computador.abrir_fonte(INTER_B, 66); f_info = computador.abrir_fonte(MONO, 19)
CH_W = f_code.getlength('M')
ED_Y = 1290; CODE_Y0 = ED_Y + 108; LH = 36; CODE_ROWS = 12; GUT = 88

ROBOT = ["......NNNNNN......", "....NNNNNNNNNN....", "...NNGGGGGGGGNN...", "..WWWWWWWWWWWWWW..",
         "..WTTTTTTTTTTTTW..", "..WTKKKKKKKKKKTW..", "..WTKCCKKKKCCKTW..", "..WTKCCKKKKCCKTW..",
         "..WTKKKKKKKKKKTW..", "..WTTTTPPTTTTTTW..", "..WWWWWWWWWWWWWW..", ".....WTTTTTTW.....",
         "...TTTTOOOOTTTT...", "..TT.TTTTTTTT.TT..", "..TT.TTGGGGTT.TT..", "..WW.TTTTTTTT.WW..",
         ".....TT....TT.....", "....NNN....NNN...."]
RCOL = {'N': (34, 52, 96), 'G': (255, 196, 70), 'W': (240, 244, 250), 'T': (62, 200, 182),
        'K': (18, 22, 34), 'C': (120, 240, 255), 'P': (255, 120, 150), 'O': (255, 150, 60)}
def draw_robot(d, x, y, t, px=7):
    blink = ((t + 1.0) % 4.0) < .13; happy = SPR + .5 < t < AUT
    cold = WIN + 1 < t < BACK
    for r, row in enumerate(ROBOT):
        for c_, ch in enumerate(row):
            if ch == '.': continue
            col = RCOL[ch]
            if ch == 'C':
                if blink: col = RCOL['K'] if r == 6 else (120, 240, 255)
                elif happy and r == 7: col = RCOL['K']
            if ch == 'G' and r == 14:
                k = .6 + .4 * math.sin(2 * math.pi * t / 1.25); col = tuple(int(v * k) for v in col)
            dx = int(round(1.5 * math.sin(2 * math.pi * t * 6))) if cold else 0   # tremendo de frio
            d.rectangle([x + dx + c_ * px, y + r * px, x + dx + c_ * px + px - 1, y + r * px + px - 1], fill=col)
    if cold:   # cachecol
        for c_ in range(3, 15):
            d.rectangle([x + c_ * px, y + 11 * px, x + c_ * px + px - 1, y + 12 * px - 1], fill=(220, 60, 70))

def flower_icon(d, cx, cy, r):
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        px, py = cx + math.cos(a) * r * .55, cy + math.sin(a) * r * .55
        d.ellipse([px - r * .5, py - r * .5, px + r * .5, py + r * .5], fill=(255, 205, 60))
    d.ellipse([cx - r * .28, cy - r * .28, cx + r * .28, cy + r * .28], fill=(230, 140, 30))
def win(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 18, fill=(12, 14, 20), outline=(32, 36, 50), width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 22 + i * 30, y0 + 16, x0 + 38 + i * 30, y0 + 32], fill=col)

BASE = Image.new('RGB', (W, H), BGc); bd = ImageDraw.Draw(BASE)
win(bd, (14, 50, W - 14, 1130))
tt_ = 'ipe.py  ·  prévia ao vivo'
bd.text(((W - f_tab.getlength(tt_)) / 2, 58), tt_, font=f_tab, fill=(150, 158, 180))
bd.text((W - 40 - f_mono_s.getlength('270×250 pontos'), 61), '270×250 pontos', font=f_mono_s, fill=(80, 88, 110))
cap1, cap2 = 'POV: um ipê nasce do código e', 'vive as 4 estações'
bd.text(((W - f_cap.getlength(cap1)) / 2, 1148), cap1, font=f_cap, fill=(240, 242, 248))
w2 = f_cap.getlength(cap2); bd.text(((W - w2) / 2 - 24, 1204), cap2, font=f_cap, fill=(240, 242, 248))
flower_icon(bd, (W + w2) / 2 + 14, 1232, 28)
win(bd, (14, ED_Y, W - 14, 1900))
bd.rectangle([16, ED_Y + 46, W - 16, ED_Y + 92], fill=(15, 17, 24))
bd.rectangle([16, ED_Y + 46, 210, ED_Y + 92], fill=(24, 27, 36)); bd.rectangle([16, ED_Y + 89, 210, ED_Y + 92], fill=(255, 200, 61))
bd.text((40, ED_Y + 56), 'ipe.py', font=f_tab, fill=(230, 234, 245))
bd.line([16, 1858, W - 16, 1858], fill=(30, 34, 46), width=2)
BASE_A = np.asarray(BASE).copy()

INFO = {'Crescendo': ('semente → árvore', 'galhos: %d'), 'Primavera': ('flores abrindo', '22 °C · dia %d'),
        'Verão': ('folhas verdes', '31 °C · dia %d'), 'Outono': ('folhas caindo', '17 °C · dia %d'),
        'Inverno': ('neve nos galhos', '-2 °C · dia %d'), 'Recomeçando': ('voltando à semente', 'loop: infinito')}
def stage_at(t):
    for name, a, b, col in STAGES:
        if a <= t < b: return name, a, b, col
    return None
def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    # título grande da estação (troca com fade)
    for name, a, b, col in STAGES:
        al = ramp(t, a - .1, a + .4) * (1 - ramp(t, b - .4, b + .1))
        if al <= 0: continue
        A = int(255 * al); y0 = SC_Y + 30 + int(14 * (1 - ramp(t, a - .1, a + .4)))
        i1, i2 = INFO[name]
        if name == 'Crescendo': v = int(len(segs) * growth(t))
        elif name == 'Recomeçando': v = 0
        else: v = int(1 + 364 * (t - SPR) / (BACK - SPR))
        d.text((40, y0), f'estacao = "{name.lower()}"', font=f_info, fill=(120, 130, 155, A))
        d.text((40, y0 + 24), (i2 % v) if '%' in i2 else i2, font=f_info, fill=(120, 130, 155, A))
        d.text((38, y0 + 52), name, font=f_big, fill=(*col, A), stroke_width=4, stroke_fill=(7, 8, 12, A))
        d.text((42, y0 + 128), i1, font=f_small, fill=(200, 206, 220, A), stroke_width=3, stroke_fill=(7, 8, 12, A))
    # barra de estações
    y = SC_Y + ROWS * CELL - 50
    d.rectangle([16, y, W - 16, y + 50], fill=(10, 11, 16, 235))
    x = 30; segs_x = []
    for name, a, b, col in STAGES[:5]:
        wseg = f_ph.getlength(name) + 34
        segs_x.append((x, x + wseg, a, b)); x += wseg + 22
    total_w = x - 30 - 22
    if t < BACK: prog = cl((t - .5) / (BACK - .5))
    else: prog = 1 - ramp(t, BACK, HOLD - .2)
    d.rectangle([30, y + 4, 30 + total_w, y + 7], fill=(30, 34, 46))
    d.rectangle([30, y + 4, 30 + total_w * prog, y + 7], fill=(255, 200, 61))
    st = stage_at(t)
    for (x0, x1, a, b), (name, _, _, col) in zip(segs_x, STAGES[:5]):
        done = prog * (BACK - .5) + .5 >= a and prog > .01
        cur = st is not None and st[0] == name
        cc = col if done else (60, 66, 84)
        r = 7 if cur else 6
        d.ellipse([x0, y + 26 - r, x0 + 2 * r, y + 26 + r], fill=cc)
        if cur: d.ellipse([x0 - 4, y + 22 - r, x0 + 2 * r + 4, y + 30 + r], outline=(*col, 150), width=2)
        d.text((x0 + 22, y + 15), name, font=f_ph, fill=(240, 242, 248) if cur else (200, 205, 220) if done else (90, 98, 120))
    secs = t if t < BACK else BACK * (1 - ramp(t, BACK, HOLD - .2))
    lab = ('↺ ' if BACK <= t < HOLD else '') + '00:%02d' % int(secs)
    d.text((W - 40 - f_mono_s.getlength(lab), y + 15), lab, font=f_mono_s, fill=(120, 128, 150))
    # editor
    n = typed(t); lines = CODE[:n].split('\n'); cur = len(lines) - 1
    first = max(0, cur - (CODE_ROWS - 2))
    for k in range(CODE_ROWS):
        li = first + k
        if li >= len(lines): break
        yy = CODE_Y0 + k * LH
        if li == cur: d.rectangle([16, yy - 4, W - 16, yy + LH - 6], fill=(24, 28, 40))
        d.text((24, yy), f'{li + 1:>3}', font=f_code, fill=(235, 238, 245) if li == cur else (70, 78, 98))
        xx = GUT
        for tok, col in tokenize(lines[li]):
            d.text((xx, yy), tok, font=f_code, fill=col); xx += CH_W * len(tok)
        if li == cur and (t * 2.2) % 2 < 1.3:
            d.rectangle([xx + 1, yy + 1, xx + 3, yy + 30], fill=(255, 200, 61))
    draw_robot(d, W - 18 * 7 - 42, CODE_Y0 + 150 + int(round(4 * math.sin(2 * math.pi * t / 2.5))), t)
    d.ellipse([34, 1872, 46, 1884], fill=(98, 230, 150) if (t * 2) % 2 < 1.4 else (40, 90, 60))
    d.text((56, 1866), f'ao vivo    Python    UTF-8    Ln {cur + 1}, Col {len(lines[-1]) + 1}', font=f_small, fill=(110, 120, 145))

def frame(t):
    arr = BASE_A.copy()
    arr[SC_Y:SC_Y + ROWS * CELL, 16:W - 16] = scene_dots(t)[:, 16:W - 16]
    im = Image.fromarray(arr); overlay(im, t)
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            Image.fromarray(frame(float(ts))).save(OUT + f'still_{float(ts):05.2f}.png')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3]); tmp = OUT + f'part_{a}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print('ok', a, b)
