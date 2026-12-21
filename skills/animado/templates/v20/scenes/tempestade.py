# #26 "Olho da Tempestade" — olho em ASCII que evolui em 4 formas próprias (anel → fenda → losango com raios)
# Desenho 100% nosso: nada de marcas/símbolos de personagem conhecido.
import math, numpy as np, cv2
from kit import ramp, cl, lerp, ss, TAU, pulse, SCW, SCH

D = 20.0
PH = [('Desperta', 0, 3.5, (150, 165, 200)), ('Anel', 3.5, 7.5, (170, 120, 255)), ('Fenda', 7.5, 11.5, (230, 90, 220)),
      ('Tempestade', 11.5, 16, (120, 230, 255)), ('Recomeçando', 16, 20, (150, 165, 200))]
CODE = [(0, '# olho.py: um olho que evolui em letras'), (0, 'from letras import Tela, Olho, Cursor'),
        (0, 'olho = Olho(cor="#8a5cff")'),
        (1, 'olho.seguir(Cursor(), atraso=.09)'), (1, 'olho.anel(pontos=12, giro=.8)'),
        (2, 'olho.pupila = "fenda"'), (2, 'olho.rachar(linhas=4)'),
        (3, 'olho.pupila = "losango"'), (3, 'olho.raios(volts=9000)  # perigo')]
LEVEL = lambda t: 0 if t < 3.5 else 1 if t < 7.5 else 2 if t < 11.5 else 3 if t < 16 else 0
S = dict(name='tempestade', file='olho.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: programei um olho', 'e ele evoluiu'), info='116×63 caracteres', accent=(170, 120, 255),
         mood=lambda t: 'scared' if 11.5 < t < 16.5 else 'wow' if t > 3.5 and t < 16.5 else 'ok',
         counters=lambda t: [('evolução', f'{LEVEL(t)}', '/ 3'), ('energia', f'{int(9000 * ramp(t, 11.5, 15) * (1 - ramp(t, 16, 16.6)) + 300 * ramp(t, 3.5, 7) * (1 - ramp(t, 16, 16.6)))} V', '')],
         info_lines={'Desperta': ('estado = "acordando"', 'ele segue o mouse'),
                     'Anel': ('evolução = 1', 'um anel de luz gira na íris'),
                     'Fenda': ('evolução = 2', 'a pupila vira fenda e a íris racha'),
                     'Tempestade': ('evolução = 3', 'losango e raios: 9.000 volts'),
                     'Recomeçando': ('loop', 'volta a dormir')},
         music=dict(root=45, mode='min', bpm=90, inst='pluck', inten=[0, 1, 1, 2, 0], lp=5000),
         sfx=[('rise', 2.2, 1.3, .6), ('rumble', 3.5, 2.5, .6), ('sparkle', 3.6, 1.5, .8),
              ('pop', 5.0, 1, .7), ('pop', 6.3, 1, .7), ('whoosh', 7.3, 1, .9), ('boom', 7.5, 1.2, .6),
              ('pop', 9.0, 1, .7), ('pop', 10.2, 1, .7), ('rise', 10.4, 1.1, .8),
              ('boom', 11.5, 1.6, 1.0), ('thunder', 11.55, 2.2, 1.0), ('thunder', 13.1, 2, .8), ('thunder', 14.5, 1.6, .9),
              ('whoosh', 15.9, .9, .9), ('pop', 16.7, 1, .9)],
         duck=[(12.2, 1.0, .35), (13.6, .8, .3)])

rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X0 = (xx - 58) / 58 * 1.036; Y0 = -(yy - 31) / 31
rng = np.random.default_rng(26)
NOISE = rng.random((rows, cols))

CLICKS = (5.0, 6.3, 9.0, 10.2)
KEYS = [(0, (.55, -.35)), (2.6, (.55, -.35)), (3.8, (.15, .1)), (5.0, (-.6, .35)), (6.3, (.6, .3)),
        (7.6, (0, .05)), (9.0, (-.45, -.4)), (10.2, (.5, -.3)), (11.4, (0, .05)), (16, (0, .05)),
        (17.5, (.55, -.35)), (20, (.55, -.35))]
def cursor(t):
    for (a, pa), (b, pb) in zip(KEYS, KEYS[1:]):
        if a <= t <= b:
            u = ss((t - a) / (b - a)); return lerp(pa[0], pb[0], u), lerp(pa[1], pb[1], u)
    return KEYS[0][1]
def to_px(cx, cy): return int(SCW / 2 + cx * SCW / 2 * .9), int(SCH / 2 - cy * SCH / 2 * .9)

def bolts(t, z, oy):
    """raios ao redor do olho: caminhos aleatórios que trocam ~12x por segundo"""
    m = np.zeros((rows, cols), np.uint8)
    r2 = np.random.default_rng(int(t * 12) + 999)
    for k in range(7):
        a = r2.uniform(0, TAU); rr = r2.uniform(.55, .7); x, y = rr * math.cos(a), rr * math.sin(a)
        da = a
        pts = []
        for s in range(r2.integers(8, 16)):
            pts.append((x, y))
            da += r2.uniform(-.9, .9); step = r2.uniform(.05, .11)
            x += step * math.cos(da); y += step * math.sin(da)
        pp = np.array([[58 + (px * z) / 1.036 * 58, 31 - (py * z + oy) * 31] for px, py in pts], np.int32)
        cv2.polylines(m, [pp], False, 255, 2)
        if k < 3:   # galhinho
            j = len(pts) // 2; bx, by = pts[j]; bb = [(bx, by)]
            for s in range(5):
                bx += r2.uniform(-.1, .1); by += r2.uniform(-.1, .1); bb.append((bx, by))
            cv2.polylines(m, [np.array([[58 + (px * z) / 1.036 * 58, 31 - (py * z + oy) * 31] for px, py in bb], np.int32)], False, 200, 1)
    return m

def draw(t, v):
    s1, s2, s3 = ramp(t, 3.3, 3.9), ramp(t, 7.3, 7.9), ramp(t, 11.3, 11.9)
    if t >= 16.7: s1 = s2 = s3 = 0.                  # depois do apagão volta ao estado do quadro 0 (loop)
    col_ = ramp(t, 16.0, 16.7) if t < 17.4 else 0.   # TV desligando (zera depois, para o loop emendar)
    back = ramp(t, 18.0, 19.6)                       # pele volta (igual ao quadro 0)
    storm = pulse(t, 11.5, 16.0, .4, .3)
    # zoom e tremida
    z = 1 + .4 * pulse(t, 11.8, 16.0, 1.4, .4) + .15 * pulse(t, 8.0, 11.5, 1.5, .5)
    kick = sum(pulse(t, a, a + .35, .02, .3) for a in (7.5, 11.5, 11.55, 13.1, 14.5))
    sx = .025 * kick * math.sin(t * 97); sy = .02 * kick * math.cos(t * 83)
    syq = max(.015, 1 - col_ * .985)                 # achata na vertical
    X = X0 / z + sx; Y = Y0 / z / syq + sy
    op = ramp(t, .6, 2.4) * (1 - ramp(t, 16.0, 16.7)) -.9 * pulse(t, 7.35, 7.65, .08, .12)
    op = max(0., op)
    cx, cy = cursor(math.fmod(t - .09 + D, D)); gx, gy = cx * .12, cy * .12
    click = max(pulse(t, c, c + .5, .02, .4) for c in CLICKS)

    lum = np.zeros((rows, cols)); col = np.zeros((rows, cols, 3)); col[:] = (90, 100, 130)
    hw = 1.3; ht = .62 * op
    lid = np.abs(Y) < ht * (1 - np.minimum(1, (X / hw) ** 2))
    # pele em volta (textura fina, escurece na tempestade)
    tex = (np.sin(X * 14 + np.sin(Y * 6) * 2) * np.sin(Y * 11 + X * 3) > .25)
    skin = ~lid
    sk = (.09 + .09 * tex) * (1 - .35 * storm)
    lum[skin] = sk[skin]
    col[skin] = np.stack([lerp(70, 90, s2) + 0 * X, 70 + 0 * X, lerp(110, 150, s1) + 0 * X], -1)[skin]
    if op < .05:   # pálpebra fechada: risquinho
        cr = (np.abs(Y) < .03) & (np.abs(X) < hw * .95)
        lum[cr] = .32; col[cr] = (150, 140, 190)

    xi, yi = X - gx, Y - gy
    r = np.sqrt(xi ** 2 + yi ** 2); th = np.arctan2(yi, xi); R = .5
    iris = (r < R) & lid
    sclera = lid & ~iris
    lum[sclera] = (.33 + .2 * (1 - np.abs(Y) / max(ht, .01)))[sclera]
    col[sclera] = (lerp(215, 190, s3), lerp(215, 200, s3), lerp(225, 255, s3))
    # veias (a partir da fenda)
    if s2 > 0:
        vein = (np.abs(np.sin(X * 9 + np.sin(Y * 7) * 2.2 + NOISE * .6)) < .09) & (r > R * 1.05) & (NOISE > .25 + .5 * (1 - s2)) & sclera
        lum[vein] = .55; col[vein] = (200, 70, 150)
    # íris: cor por evolução
    c0 = np.array([110, 135, 175]); c1 = np.array([150, 95, 255]); c2 = np.array([205, 70, 225]); c3 = np.array([120, 225, 255])
    ic = c0 * (1 - s1) + c1 * s1; ic = ic * (1 - s2) + c2 * s2; ic = ic * (1 - s3) + c3 * s3
    streak = .5 + .5 * np.sin(th * 30 + NOISE * 2 + t * (2 * s3)) * np.exp(-((r - R * .62) / (R * .42)) ** 2)
    li = (.42 + .55 * streak) * (1 - .45 * (r / R) ** 3) * (1 + .35 * storm * (.5 + .5 * math.sin(t * 31)))
    lum[iris] = li[iris]
    shade = (1 - .45 * (r / R))[..., None]
    rim = np.array([150, 95, 255]) * s3          # borda violeta na tempestade
    icol = ic * shade + rim * (r / R)[..., None] ** 3
    col[iris] = icol[iris]
    rimband = iris & (r > R * .9)
    lum[rimband] = np.maximum(lum[rimband], .7 + .3 * s3); col[rimband] = (lerp(60, 180, s1), lerp(60, 120, s1), lerp(90, 255, s1))
    # evolução 1: anel de 12 pontos de luz girando
    ring_on = s1 * (1 - s3 * .0)
    if ring_on > 0:
        spd = .8 + 2.4 * s3
        for k in range(12):
            a = k * TAU / 12 + t * spd
            px, py = R * .7 * math.cos(a), R * .7 * math.sin(a)
            dmask = (((xi - px) / 1.0) ** 2 + ((yi - py) / 1.6) ** 2 < (.03 + .012 * s3) ** 2 * 1.0 + .0004) & iris
            lum[dmask] = 1.0 * ring_on; col[dmask] = (235, 215, 255) if s3 < .5 else (210, 250, 255)
    # evolução 2: 4 rachaduras retas na íris
    if s2 > 0:
        for a in (.45, 1.95, 3.6, 5.1):
            d_ = np.abs(xi * math.sin(a) - yi * math.cos(a))
            along = xi * math.cos(a) + yi * math.sin(a)
            crk = (d_ < .016 + .006 * s3) & (along > R * .38) & (along < R * (.38 + .62 * s2)) & iris
            lum[crk] = 1.0; col[crk] = (255, 140, 235) if s3 < .5 else (245, 255, 255)
    # pupila: redonda → fenda → losango com contorno
    pr = R * .2 * (1 - .4 * click) * (1 + .2 * s1)
    if s2 < .5:
        pupil = (r < pr) & iris
    elif s3 < .5:
        w = R * .1 * (1 - .4 * click)
        pupil = (np.abs(xi) < w * np.sqrt(np.maximum(0, 1 - (yi / (R * .88)) ** 2))) & iris
    else:
        dm = np.abs(xi) + np.abs(yi) * .8
        pupil = (dm < R * .2) & iris
        outl = (np.abs(dm - R * .42) < .02) & iris
        lum[outl] = 1.0; col[outl] = (245, 255, 255)
    lum[pupil] = 0
    # brilho do olho
    hl = np.exp(-(((xi + .15) ** 2 + (yi - .18) ** 2) / .006)) * lid
    lum = np.maximum(lum, hl); col[hl > .3] = (255, 255, 255)
    # lágrima de luz violeta (fenda em diante)
    if s2 > 0 and op > .3:
        tx = .28; ybot = -ht * (1 - (tx / hw) ** 2)
        L = ramp(t, 8.4, 11.2) * .7
        tear = (np.abs(X - tx - .012 * np.sin(Y * 22)) < .022) & (Y < ybot) & (Y > ybot - L)
        drop = ((X - tx) ** 2 + ((Y - (ybot - L)) / 1.3) ** 2 < .035 ** 2) & (L > .05)
        tt = tear | drop
        lum[tt] = .95; col[tt] = (190, 130, 255) if s3 < .5 else (150, 230, 255)
    # evolução 3: raios
    if storm > 0 and op > .2:
        bm = bolts(t, z, -sy * z)
        on = bm > 0
        fl = storm * (.6 + .4 * math.sin(t * 47) ** 2)
        lum[on] = np.maximum(lum[on], fl); col[on] = np.where((bm[on] > 220)[:, None], (215, 250, 255), (160, 140, 255))
        halo = cv2.GaussianBlur(on.astype(np.float32), (0, 0), 1.2) * fl
        lum = np.maximum(lum, halo * .35)
    # TV desligando: depois de achatar, sobra uma linha que encolhe até um ponto
    if t >= 16.6 and t < 17.4:
        k = ramp(t, 16.6, 17.25)
        ln = (np.abs(Y0) < .02) & (np.abs(X0) < 1.25 * (1 - k) + .02)
        lum[:] = 0; lum[ln] = 1 - .3 * k; col[ln] = (220, 235, 255)
    elif 17.4 <= t < 20:
        lum *= back;
    if col_ > 0 and t < 16.6:
        lum *= 1 + .6 * col_
    img = v.ascii(np.clip(lum, 0, 1), np.clip(col, 0, 255))
    # flash nas evoluções
    fl = max(pulse(t, 3.45, 3.75, .03, .25), pulse(t, 7.45, 7.8, .03, .3), pulse(t, 11.45, 11.9, .03, .4)) + .5 * max(pulse(t, 13.1, 13.35, .02, .2), pulse(t, 14.5, 14.75, .02, .2))
    if fl > 0:
        img = cv2.addWeighted(img, 1 - .55 * fl, np.full_like(img, (230, 225, 255)), .55 * fl, 0)
    # glitch: faixas deslocadas + aberração cromática
    g = max(pulse(t, 3.5, 3.8, .02, .2), pulse(t, 7.5, 7.85, .02, .25), pulse(t, 11.5, 12.0, .02, .3), pulse(t, 15.9, 16.4, .05, .2))
    gk = int(t * 20)
    if storm > .3 and (gk % 9 == 0): g = max(g, .6)
    if g > 0:
        r3 = np.random.default_rng(gk + 7)
        for _ in range(int(6 + 10 * g)):
            y0 = int(r3.integers(0, SCH - 40)); h = int(r3.integers(6, 40)); dx = int(r3.integers(-60, 60) * g)
            img[y0:y0 + h] = np.roll(img[y0:y0 + h], dx, axis=1)
        sh = int(8 * g); img[..., 0] = np.roll(img[..., 0], sh, axis=1); img[..., 2] = np.roll(img[..., 2], -sh, axis=1)
    # cursor por cima (some no apagão)
    if t < 16.0 or t > 17.5:
        px, py = to_px(cx, cy) if False else to_px(*cursor(t))
        pts = np.array([[0, 0], [0, 34], [9, 26], [16, 40], [22, 37], [15, 24], [27, 24]]) + [px, py]
        cv2.fillPoly(img, [pts.astype(np.int32)], (245, 245, 250)); cv2.polylines(img, [pts.astype(np.int32)], True, (20, 20, 30), 2)
        for tc in CLICKS:
            a = pulse(t, tc, tc + .5, .02, .4)
            if a > 0:
                cv2.circle(img, to_px(*cursor(tc)), int(10 + 40 * (1 - a)), (int(200 * a), int(160 * a), int(255 * a)), 2)
    return img
