import sys, os, math, json, subprocess
import numpy as np, cv2
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1)]
import computador
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
from engine import Engine, R, E, TAU

W, H, FPS, DUR = 1080, 1920, 30, 35.0
NF = int(DUR * FPS)
OUT = AQUI + '/out/'
FONT = AQUI + '/fonts/fontsource-press-start-2p-5.3.1/files/press-start-2p-latin-400-normal.woff'
F = {k: computador.abrir_fonte(FONT, k) for k in (18, 20, 22, 24, 26, 30, 44, 50, 64, 76)}
CHANNEL = 'MOTOR PIXEL'
WHITE, ORANGE, BLUE, GREY = (245, 245, 240), (255, 154, 31), (110, 200, 255), (130, 135, 145)

# ---------------- linha do tempo ----------------
SLOW = 0.55                       # voltas/s do eixo em 1/32
def rate_keys():
    k = [(0, 32), (6.3, 32), (6.8, 1), (13.2, 1), (13.35, 2), (15.0, 2), (15.15, 4), (16.6, 4), (16.75, 8),
         (18.0, 8), (18.15, 16), (19.2, 16), (19.4, 32), (22.6, 32), (22.9, 2), (25.85, 2), (25.9, 4), (28.0, 4),
         (28.4, 32), (35.0, 32)]
    return k
KEYS = rate_keys()
def mult(t):               # multiplicador sobre SLOW (1=1/32 ... 32=1X), interpolado em log
    for (a, va), (b, vb) in zip(KEYS, KEYS[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a) if b > a else 1
            u = u * u * (3 - 2 * u)
            return 2 ** (math.log2(va) + (math.log2(vb) - math.log2(va)) * u)
    return 32
SUB = 8
_ts = np.arange(NF * SUB + SUB) / (FPS * SUB)
_rate = np.array([SLOW * mult(t) for t in _ts])
_phi = np.concatenate([[0], np.cumsum(_rate[:-1]) / (FPS * SUB)]) * TAU + 0.3
def phi_at(t):
    return float(np.interp(t, _ts, _phi))
def rate_at(t):
    return SLOW * mult(t)

# câmaras passando pelas velas (ângulo médio 270°)
def burn_count(phi, off=0.0):
    return sum(math.floor((math.degrees(phi / 3 + k * TAU / 3 + TAU / 6 + off) - 272) / 360) for k in range(3))

def scene_of(t):
    if t < 2.4: return 'car'
    if t < 4.8: return 'xray_in'
    if 25.9 <= t < 28.0: return 'twin'
    if t < 32.3: return 'engine'
    if t < 33.6: return 'xray_out'
    return 'car'

CAPS = [(4.9, 6.3, 'A 8.000 RPM:', '266 PUM POR SEGUNDO'),
        (6.5, 11.95, 'UM TRIÂNGULO FAZ TUDO:', 'GIRA E PRENDE O GÁS'),
        (12.0, 13.25, 'OS 3 LADOS TRABALHAM', 'AO MESMO TEMPO!'),
        (13.3, 18.9, 'E SE A GENTE ACELERAR?', 'O DOBRO... E O DOBRO'),
        (19.0, 22.8, 'NÃO DÁ MAIS PRA OUVIR', 'CADA PUM: VIRA RONCO'),
        (22.9, 25.8, '1 VOLTA DO ROTOR =', '3 VOLTAS DO EIXO'),
        (25.95, 27.95, 'POR DENTRO SÃO 2 ROTORES', '1 PUM A CADA MEIA VOLTA'),
        (28.1, 32.2, 'E AGORA...', 'PÉ NO FUNDO!'),
        (33.65, 34.25, 'MAZDA RX-7 (FD)', '13B BIRROTOR BITURBO')]
CPS = 36.0
LABELS = [  # (t0, t1, texto, caixa xy, alvo xy, cor) - alvo em relação ao motor
    (8.07, 13.2, 'ENTRA', (720, 470), (0.55, -0.55), BLUE),
    (9.15, 13.2, 'APERTA', (60, 470), (-0.55, -0.45), ORANGE),
    (10.4, 13.2, 'EXPLODE', (60, 1330), (-0.55, 0.45), ORANGE),
    (11.43, 13.2, 'SAI', (800, 1330), (0.5, 0.6), GREY)]
BADGES = [(8.07, 9.15, '1', 'ENTRA'), (9.15, 10.4, '2', 'APERTA'), (10.4, 11.43, '3', 'EXPLODE'), (11.43, 12.0, '4', 'SAI')]
X2 = [13.3, 15.05, 16.65, 18.05, 19.3]
GEARS = [(28.3, '1ª'), (29.7, '2ª'), (31.1, '3ª'), (33.75, '4ª')]
FLASHES = [25.9, 28.0]
WHOOSH = [2.5, 4.4, 32.3]

ENG_CX, ENG_CY, ENG_S = 505, 905, 0.78
HOOD = (560, 1185)

# ---------------- eventos para o som ----------------
def events():
    ev = []
    prev = None; prev2 = None
    for i in range(NF):
        t = i / FPS
        sc = scene_of(t)
        ph = phi_at(t)
        b = burn_count(ph); b2 = burn_count(ph + math.pi)
        if prev is not None and sc in ('engine', 'twin', 'xray_in') and rate_at(t) < 6:
            if b != prev: ev.append([round(t, 3), 'pum', round(rate_at(t), 2)])
            if sc == 'twin' and b2 != prev2: ev.append([round(t + 0.001, 3), 'pum', round(rate_at(t), 2)])
        prev, prev2 = b, b2
    for (a, z, l1, l2) in CAPS:
        n = len(l1) + len(l2)
        for k in range(n):
            ch = (l1 + l2)[k]
            if ch != ' ': ev.append([round(a + k / CPS, 3), 'key', 0])
    for x in X2: ev.append([x, 'x2', 0])
    for (g, _) in GEARS: ev.append([g - 0.12, 'shift', 0])
    for f in FLASHES + WHOOSH: ev.append([f, 'whoosh', 0])
    for (a, *_r) in LABELS: ev.append([a, 'blip', 0])
    ev.append([34.3, 'title', 0])
    ev.sort()
    curve = [[i / FPS, rate_at(i / FPS), rpm_at(i / FPS), scene_of(i / FPS)] for i in range(NF)]
    return ev, curve

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def rpm_at(t):
    if t < 2.4: return 1500 + 3000 * smooth(t / 2.4) + 120 * math.sin(t * 19)
    if t < 4.8: return 4500 + 2800 * smooth((t - 2.4) / 2.4)
    if t < 6.3: return 7800 + 150 * math.sin(t * 23)
    if 28.0 <= t < 32.3:          # trocas de marcha
        gi = max([i for i, (g, _) in enumerate(GEARS) if g <= t] + [-1])
        g0 = GEARS[gi][0] if gi >= 0 else 28.0
        return 3800 + 4200 * smooth((t - g0) / 1.3) + 60 * math.sin(t * 31)
    if t >= 32.3:
        if t < 33.5: return 7400 + 400 * smooth((t - 32.8) / 0.7)
        if t < 34.4: return 4200 + 3000 * smooth((t - 33.5) / 0.8)
        return 7200 - 5700 * smooth((t - 34.4) / 0.6)
    m = mult(t)
    return 1050 + (7800 - 1050) * (math.log2(m) / 5) + 25 * math.sin(t * 13)

# ---------------- camadas ----------------
car_raw = cv2.imread(AQUI + '/assets/car.jpg')
car_big = cv2.resize(car_raw, (W, H), interpolation=cv2.INTER_CUBIC)
car_big = cv2.cvtColor(car_big, cv2.COLOR_BGR2RGB)

yy, xx = np.mgrid[0:H, 0:W]
DOT = ((((xx % 6) - 2.5) ** 2 + ((yy % 6) - 2.5) ** 2) < 6.6).astype(np.float32)
DOT = cv2.GaussianBlur(DOT, (3, 3), 0.6)
DOTMASK = (165 + 90 * DOT).astype(np.uint8)
DOTMASK3 = cv2.merge([DOTMASK] * 3)
DOTONLY3 = cv2.merge([(DOT * 255).astype(np.uint8)] * 3)
vig = 1 - 0.55 * np.clip(np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.46) / (H * 0.55)), 0, 1) ** 2
BG = np.dstack([vig * 32, vig * 34, vig * 38]).astype(np.uint8)
# leve grade de piso / bancada embaixo do motor
cv2.rectangle(BG, (0, 1390), (W, H), (14, 15, 17), -1)
for k in range(0, W, 90): cv2.line(BG, (k, 1390), (int(W / 2 + (k - W / 2) * 2.2), H), (24, 25, 28), 2)
BG = cv2.GaussianBlur(BG, (5, 5), 0)

def pix_dots(img, block=3):
    s = cv2.resize(img, (W // block, H // block), interpolation=cv2.INTER_AREA)
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_NEAREST)
    return cv2.multiply(s, DOTMASK3, scale=1 / 255)

import glob
CLIPS = {}
def clip_frame(name, ct):
    fs = CLIPS.get(name)
    if fs is None:
        fs = sorted(glob.glob(AQUI + f'/assets/{name}/*.jpg')); CLIPS[name] = fs
    i = int(round(ct * 24))
    i = max(0, min(len(fs) - 1, i))
    im = cv2.cvtColor(cv2.imread(fs[i]), cv2.COLOR_BGR2RGB)
    if im.shape[:2] != (H, W): im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return im
CLIPLEN = 5.0
def car_layer(t):
    if t < 2.4: return clip_frame('shot1', t / 2.4 * CLIPLEN)
    return clip_frame('shot3', (t - 33.6) * 2.0)
ROTOR_PT = (535, 955)

eng = Engine()
def engine_rgba(t, cx, cy, s, sub=1, twin=False, dim=1.0, ports=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    acc = None
    r = rate_at(t)
    n = 1 if r * 360 / FPS < 20 else min(SUB, sub)
    for k in range(n):
        tk = t + (k / n - 0.5) / FPS * 0.9 if n > 1 else t
        ph = phi_at(tk)
        ctx = cairo.Context(surf)
        ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
        b = burn_count(ph); spark = 0.0
        # faísca: logo depois de uma câmara passar a vela
        for back in range(1, 8):
            if burn_count(phi_at(tk - back / FPS)) != b:
                spark = max(spark, 1 - back / 8); break
        if twin:
            draw_twin(ctx, tk, ph)
        else:
            if ports:
                ex = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(ph))
                eng.ports(ctx, cx, cy, s, tk, 1.0, ex * dim, dim)
            eng.draw(ctx, ph, cx, cy, s, dim=dim, t=tk)
            eng.plugs(ctx, cx, cy, s, spark if r < 6 else 0.5 + 0.5 * math.sin(tk * 80), dim)
        a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32)
        acc = a if acc is None else acc + a
    acc /= n
    return acc.astype(np.uint8)   # BGRA premultiplicado

def draw_twin(ctx, t, ph):
    s = 0.5
    bx, by = 640, 760
    fx, fy = 430, 1040
    eng.draw(ctx, ph + math.pi, bx, by, s, dim=0.62, t=t, slab=60)
    eng.plugs(ctx, bx, by, s, 0, 0.62)
    # eixo atravessando
    ctx.move_to(bx - 30, by + 30); ctx.line_to(fx, fy)
    ctx.set_source_rgb(.75, .76, .8); ctx.set_line_width(16); ctx.stroke()
    eng.draw(ctx, ph, fx, fy, s, dim=1.0, t=t, slab=60)
    b = burn_count(ph)
    sp = 0
    for back in range(1, 8):
        if burn_count(phi_at(t - back / FPS)) != b: sp = 1 - back / 8; break
    eng.plugs(ctx, fx, fy, s, sp, 1.0)

def over(dst, rgba, alpha=1.0):
    """dst RGB uint8; rgba = BGRA premultiplicado do cairo"""
    a = rgba[..., 3:4].astype(np.float32) / 255 * alpha
    src = rgba[..., [2, 1, 0]].astype(np.float32) * alpha
    return (dst.astype(np.float32) * (1 - a) + src).clip(0, 255).astype(np.uint8)

# ---------------- texto ----------------
ACC = {'Á': ('A', 'ac'), 'É': ('E', 'ac'), 'Í': ('I', 'ac'), 'Ó': ('O', 'ac'), 'Ú': ('U', 'ac'),
       'Â': ('A', 'ci'), 'Ê': ('E', 'ci'), 'Ô': ('O', 'ci'), 'Ã': ('A', 'ti'), 'Õ': ('O', 'ti'), 'Ç': ('C', 'ce'),
       'À': ('A', 'gr')}
SHAPE = {'ac': [(4, -3), (5, -3), (3, -2), (4, -2)], 'gr': [(2, -3), (3, -3), (3, -2), (4, -2)],
         'ci': [(3, -3), (2, -2), (4, -2)], 'ti': [(1, -2), (2, -3), (3, -3), (4, -2), (5, -2), (6, -3)],
         'ce': [(3, 7), (3, 8), (2, 8)]}
def txt(d, xy, s, size, fill, stroke=4, anchor='la'):
    """Press Start 2P com acentos desenhados à mão (os da fonte ficam espremidos)."""
    base = ''.join(ACC.get(c, (c,))[0] for c in s)
    x, y = xy
    if anchor == 'ma': x = x - F[size].getlength(base) / 2
    d.text((x, y), base, font=F[size], fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 12))
    u = size / 8
    for i, c in enumerate(s):
        if c in ACC:
            x0 = x + F[size].getlength(base[:i])
            for (cx, cy) in SHAPE[ACC[c][1]]:
                r = [x0 + cx * u, y + cy * u, x0 + (cx + 1) * u - 1, y + (cy + 1) * u - 1]
                if stroke:
                    d.rectangle([r[0] - stroke, r[1] - stroke, r[2] + stroke, r[3] + stroke], fill=(10, 10, 12))
            for (cx, cy) in SHAPE[ACC[c][1]]:
                d.rectangle([x0 + cx * u, y + cy * u, x0 + (cx + 1) * u - 1, y + (cy + 1) * u - 1], fill=fill)

def pop(t, t0, dur=0.9):
    u = t - t0
    if u < 0 or u > dur: return 0
    sc = 1 + 0.35 * math.exp(-u * 14) * math.cos(u * 30)
    a = 1 if u < dur - 0.2 else (dur - u) / 0.2
    return sc * a

def caption(d, t):
    for (a, z, l1, l2) in CAPS:
        if a <= t < z:
            n = int((t - a) * CPS)
            s1 = l1[:n]; s2 = l2[:max(0, n - len(l1))]
            x0, y0 = 150, 240
            d.rectangle([x0, y0, x0 + 790, y0 + 112], fill=(14, 15, 18, 215))
            d.rectangle([x0, y0, x0 + 6, y0 + 112], fill=ORANGE)
            txt(d, (x0 + 30, y0 + 24), s1, 26, WHITE, 0)
            txt(d, (x0 + 30, y0 + 66), s2, 26, ORANGE, 0)
            if (t * 2.5) % 1 < 0.6:
                cxp = x0 + 30 + (F[26].getlength(s1) if not s2 else F[26].getlength(s2)) + 4
                cyp = y0 + 24 if not s2 else y0 + 66
                d.rectangle([cxp, cyp, cxp + 18, cyp + 26], fill=WHITE if not s2 else ORANGE)

def label(d, t, t0, text, bxy, target, col):
    u = t - t0
    if u < 0: return
    bx, by = bxy
    n = min(len(text), int(u * 40) + 1)
    w = F[22].getlength(text) + 36
    tx = ENG_CX + target[0] * 330; ty = ENG_CY + target[1] * 430
    k = smooth(u / 0.25)
    sx = bx + (w if bx < W / 2 else 0); sy = by + 22
    ex, ey = sx + (tx - sx) * k, sy + (ty - sy) * k
    d.line([sx, sy, ex, ey], fill=(230, 230, 230), width=3)
    d.rectangle([ex - 7, ey - 7, ex + 7, ey + 7], outline=(230, 230, 230), width=3)
    d.rectangle([bx, by, bx + w, by + 44], fill=(14, 15, 18, 225))
    d.rectangle([bx, by, bx + 5, by + 44], fill=col)
    txt(d, (bx + 20, by + 11), text[:n], 22, WHITE, 0)

RULER = ['1/32', '1/16', '1/8', '1/4', '1/2', '1X']
def hud(d, t):
    y = 1505
    xs = [110 + i * 172 for i in range(6)]
    pos = math.log2(mult(t)) if scene_of(t) not in ('car',) else 5
    d.line([95, y + 34, 985, y + 34], fill=(150, 150, 150), width=2)
    for i, x in enumerate(xs):
        act = abs(pos - i) < 0.5
        txt(d, (x, y), RULER[i], 18, ORANGE if act else (150, 150, 150), 0, 'ma')
        d.line([x, y + 28, x, y + 40], fill=(150, 150, 150), width=2)
    mx = xs[0] + pos * 172
    d.rectangle([mx - 22, y + 30, mx + 22, y + 38], fill=ORANGE)
    # rpm
    rpm = max(0, rpm_at(t))
    y2 = 1568
    txt(d, (95, y2), f'{int(rpm/10)*10:>4d}', 22, (255, 90, 60) if rpm > 7000 else WHITE, 0)
    txt(d, (205, y2 + 4), 'RPM', 18, (170, 170, 170), 0)
    nseg = 26; lit = int(nseg * min(1, rpm / 8500))
    for i in range(nseg):
        x = 290 + i * 21
        c = (245, 245, 240) if i < 18 else ORANGE if i < 23 else (255, 70, 50)
        if i >= lit: c = (52, 54, 60)
        d.rectangle([x, y2 - 2, x + 13, y2 + 24], fill=c)
    gear = 'N'
    for (g, gs) in GEARS:
        if t >= g: gear = gs
    if t < 28.0 or t > 34.6: gear = 'N'
    d.rectangle([880, y2 - 8, 985, y2 + 32], fill=ORANGE)
    txt(d, (932, y2), gear, 22, (20, 15, 10), 0, 'ma')

def overlay(img, t):
    im = Image.fromarray(img).convert('RGBA')
    ui = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ui)
    sc = scene_of(t)
    txt(d, (40, 150), CHANNEL, 20, WHITE, 3)
    # título (início e fim -> loop)
    if t < 2.4 or t >= 34.3:
        k = 1 if t < 2.4 else smooth((t - 34.3) / 0.25)
        if t >= 34.3 and k < 1:
            pass
        txt(d, (W // 2, 205), '¿UM MOTOR' if False else 'UM MOTOR', 50, WHITE, 6, 'ma')
        txt(d, (W // 2, 275), 'SEM PISTÕES?', 50, ORANGE, 6, 'ma')
        tw = F[22].getlength('O CORAÇÃO DO RX-7') + 40
        d.rectangle([W / 2 - tw / 2, 362, W / 2 + tw / 2, 404], fill=(14, 15, 18, 220))
        d.line([W / 2 - tw / 2, 404, W / 2 + tw / 2, 404], fill=ORANGE, width=3)
        txt(d, (W // 2, 372), 'O CORAÇÃO DO RX-7', 22, WHITE, 0, 'ma')
    caption(d, t)
    for (a, z, text, bxy, tgt, col) in LABELS:
        if a <= t < z: label(d, t, a, text, bxy, tgt, col)
    for (a, z, n, s) in BADGES:
        if a <= t < z:
            d.rectangle([640, 1385, 690, 1435], fill=ORANGE)
            txt(d, (665, 1397), n, 26, (20, 15, 10), 0, 'ma')
            txt(d, (705, 1399), s, 22, WHITE, 3)
    # contador do eixo (1 volta do rotor = 3 do eixo)
    if 22.9 <= t < 25.8:
        turns = (phi_at(t) - phi_at(22.9)) / TAU
        sh = min(3, int(turns)); rt = min(1.0, turns / 3)
        d.rectangle([600, 1360, 1000, 1450], fill=(14, 15, 18, 220))
        txt(d, (620, 1373), f'EIXO:  {sh}', 22, ORANGE, 0)
        txt(d, (620, 1413), f'ROTOR: {"0" if rt < .33 else "1/3" if rt < .66 else "2/3" if rt < .99 else "1"}', 22, WHITE, 0)
    # palavras grandes
    for x in X2:
        k = pop(t, x, 0.8)
        if k: txt(d, (930, 350), 'X2', int(64), ORANGE, 6, 'ma')
    for (g, gs) in GEARS:
        k = pop(t, g, 1.0)
        if k and not (t >= 34.2): txt(d, (60, 440), gs, 76, ORANGE, 7)
    if sc in ('engine', 'twin', 'xray_in') and rate_at(t) < 6:
        ph = phi_at(t); b = burn_count(ph)
        for back in range(0, 18):
            if burn_count(phi_at(t - (back + 1) / FPS)) != burn_count(phi_at(t - back / FPS)):
                if back < 14:
                    pos = (70, 860) if sc != 'twin' else (40, 1000)
                    txt(d, pos, 'PUM!', 44, ORANGE, 6)
                break
    if (4.9 <= t < 6.2) or (19.4 <= t < 22.6) or (28.4 <= t < 32.2):
        if (t * 3) % 1 < 0.75:
            txt(d, (60, 1330), 'BRAAAP!', 44, ORANGE, 6)
    if 0.3 <= t < 2.3 and (t * 2) % 1 < 0.7:
        txt(d, (150, 1190), 'braap', 22, WHITE, 3, 'ma')
    hud(d, t)
    im.alpha_composite(ui)
    return np.asarray(im.convert('RGB'))

def shake_of(t):
    if scene_of(t) not in ('engine', 'twin') or rate_at(t) > 6: return (0, 0)
    for back in range(0, 8):
        if burn_count(phi_at(t - (back + 1) / FPS)) != burn_count(phi_at(t - back / FPS)):
            a = 9 * (1 - back / 8)
            return (a * (1 if back % 2 else -1), a * 0.5)
    return (0, 0)

def frame(t):
    sc = scene_of(t)
    if sc == 'car':
        img = pix_dots(car_layer(t))
    elif sc in ('engine', 'twin'):
        lay = engine_rgba(t, ENG_CX, ENG_CY, ENG_S, sub=6, twin=(sc == 'twin'))
        base = over(BG.copy(), lay)
        if rate_at(t) > 8:
            dx, dy = 2.5 * math.sin(t * 90), 2 * math.cos(t * 77)
        else:
            dx, dy = shake_of(t)
        if dx or dy:
            M = np.float32([[1, 0, dx], [0, 1, dy]]); base = cv2.warpAffine(base, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        img = pix_dots(base)
    else:   # zoom para dentro do capô (vídeo) e troca para o motor animado
        if sc == 'xray_in':
            if t < 4.4: v = clip_frame('shot2', (t - 2.4) / 2.0 * CLIPLEN); g = 0
            else: v = clip_frame('shot2', CLIPLEN); g = smooth((t - 4.4) / 0.4)
        else:
            if t < 32.6: v = clip_frame('shot2', CLIPLEN); g = 1 - smooth((t - 32.3) / 0.3)
            else: v = clip_frame('shot2', CLIPLEN - (t - 32.6) / 1.0 * CLIPLEN); g = 0
        if g > 0:
            s = 0.18 + (ENG_S - 0.18) * g
            cx = ROTOR_PT[0] + (ENG_CX - ROTOR_PT[0]) * g; cy = ROTOR_PT[1] + (ENG_CY - ROTOR_PT[1]) * g
            # o vídeo dá zoom junto, até sumir no fundo escuro
            z = 1 + 3.0 * g
            M = cv2.getRotationMatrix2D(ROTOR_PT, 0, z); M[0, 2] += (ENG_CX - ROTOR_PT[0]) * g; M[1, 2] += (ENG_CY - ROTOR_PT[1]) * g
            vz = cv2.warpAffine(v, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            base = cv2.addWeighted(vz, 1 - g, BG, g, 0)
            lay = engine_rgba(t, cx, cy, s, sub=6, ports=g > 0.4)
            img = pix_dots(over(base, lay, alpha=min(1, g * 1.6)))
        else:
            img = pix_dots(v)
    for f0 in FLASHES:
        if 0 <= t - f0 < 0.15:
            img = cv2.addWeighted(img, 1, np.full_like(img, 255), 0.55 * (1 - (t - f0) / 0.15), 0)
    return overlay(img, t)

# tempo de saída -> tempo da animação (abre espaço para a narração)
OUTK = [(0, 0), (4.9, 4.9), (8.6, 6.4), (9.1, 6.9), (14.2, 12.0), (16.6, 13.3), (26.2, 22.9), (30.2, 25.85),
        (36.65, 32.3), (38.4, 33.6), (42.3, 35.0)]
DUR_OUT = OUTK[-1][0]
def vmap(t):
    return float(np.interp(t, [a for a, b in OUTK], [b for a, b in OUTK]))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == 'still':
        ims = []
        for ts in sys.argv[2:]:
            ims.append(cv2.resize(frame(float(ts)), (360, 640), interpolation=cv2.INTER_AREA))
        rows = [np.hstack(ims[i:i + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        Image.fromarray(np.vstack(rows)).save(OUT + 'sheet.png')
    elif sys.argv[1] == 'full':
        Image.fromarray(frame(float(sys.argv[2]))).save(OUT + 'full.png')
    elif sys.argv[1] == 'events':
        ev, curve = events()
        json.dump({'events': ev, 'curve': curve}, open(OUT + 'events.json', 'w'))
        print(len(ev), sum(1 for e in ev if e[1] == 'pum'))
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3])
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                              '-pix_fmt', 'yuv420p', OUT + f'part_{a:04d}.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(min(DUR - 1e-3, vmap(i / FPS))).tobytes())
        p.stdin.close(); p.wait(); print('ok', a, b)
