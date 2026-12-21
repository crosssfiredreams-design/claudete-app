import math, numpy as np
from kit import ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Entardecer', 0, 4, (255, 150, 120)), ('Chuva', 4, 8.5, (120, 170, 255)), ('Neon', 8.5, 13, (255, 80, 210)),
      ('Tempestade', 13, 17, (220, 230, 255)), ('Recomeçando', 17, 20, (255, 150, 120))]
CODE = [(0, '# cidade.py: noite de chuva em letras'), (0, 'from letras import Tela, Cidade, Chuva'), (0, 'c = Cidade(predios=18, janelas=True)'),
        (1, 'chuva = Chuva(gotas=900, vento=-.2)'), (1, 'tela.reflexo(chao="molhado")'),
        (2, 'c.neon("coracao", cor="#ff3fd2")'), (2, 'c.neon("xicara", cor="#3fe9ff")'),
        (3, 'tela.raio(vezes=2); tela.trovao()')]
S = dict(name='cidade', file='cidade.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: programei uma cidade', 'numa noite de chuva'), info='116×63 caracteres', accent=(255, 70, 200),
         mood=lambda t: 'scared' if 13 < t < 17 else 'happy',
         counters=lambda t: [('chuva', f'{int(42 * pulse(t, 4, 17.5, 2, 2))} mm/h', '')],
         info_lines={'Entardecer': ('hora = 18:40', 'as luzes acendem'), 'Chuva': ('gotas = 900', 'o chão fica molhado'),
                     'Neon': ('neon = "coracao"', 'o neon pisca no reflexo'), 'Tempestade': ('raios = 2', 'trovão!'),
                     'Recomeçando': ('loop', 'a chuva passa')},
         music=dict(root=49, mode='min', bpm=86, inst='rhodes', inten=[0, 1, 2, 2, 0], mel1=True, lp=4500),
         sfx=[('rain', 3.8, 14, 1.4), ('thunder', 13.4, 3.5, 1), ('thunder', 15.3, 3, .8), ('pop', 8.6, 1, .6), ('pop', 9.4, 1, .5)])
rows, cols = 63, 116
rng = np.random.default_rng(91)
B = []; x = 0
while x < cols:
    w = int(rng.integers(5, 11)); h = int(rng.integers(14, 40)); B.append((x, w, h)); x += w + int(rng.integers(0, 2))
WIN = rng.random((rows, cols)); DROP = np.c_[rng.uniform(0, cols, 260), rng.uniform(0, 1, 260), rng.integers(1, 3, 260)]
GROUND = 46
SIGN = 'ABERTO'; SIGN2 = 'CAFÉ'
def draw(t, v):
    lum = np.zeros((rows, cols)); col = np.zeros((rows, cols, 3))
    dusk = 1 - ramp(t, 0, 5) * (1 - ramp(t, 17.5, 20))
    yy = np.arange(rows)[:, None] * np.ones((1, cols))
    hor = np.clip((yy - 18) / (GROUND - 18), 0, 1) ** 2
    lum += (.05 + .2 * dusk) * hor * (yy < GROUND)
    col[:] = np.stack([np.full((rows, cols), lerp(80, 255, dusk)), np.full((rows, cols), lerp(70, 120, dusk)), np.full((rows, cols), lerp(160, 130, dusk))], -1)
    lights = ramp(t, 1, 4)
    for x0, w, h in B:
        top = GROUND - h; x1 = min(cols, x0 + w)
        lum[top:GROUND, x0:x1] = .2; col[top:GROUND, x0:x1] = (60, 70, 120)
        lum[top, x0:x1] = .38; lum[top:GROUND, x0] = .32; col[top, x0:x1] = (110, 120, 190)
        for r_ in range(top + 2, GROUND - 1, 3):
            for c_ in range(x0 + 2, x1 - 1, 2):
                wv = WIN[r_, c_]
                if wv < .55 * lights + .05 * (((wv * 9 + t * .25) % 1) < .04):
                    lum[r_, c_] = .8; col[r_, c_] = (255, 205, 110)
    neon = ramp(t, 8.5, 9.6) * (1 - ramp(t, 17.5, 19))
    fl = 1 if (math.sin(TAU * t * 3) > -.85) else .25
    a_ = neon * fl
    if a_ > .05:
        hy, hx = np.mgrid[-5:6, -7:8]
        hxn, hyn = hx / 6.0, -hy / 4.5
        heart = np.abs((hxn ** 2 + hyn ** 2 - 1) ** 3 - hxn ** 2 * hyn ** 3) < .12
        for (dy, dx) in zip(*np.nonzero(heart)):
            lum[26 + dy, 16 + dx] = a_; col[26 + dy, 16 + dx] = (255, 70, 210)
        for r_ in range(21, 30):
            for c_ in (84, 93):
                lum[r_, c_] = a_; col[r_, c_] = (70, 230, 255)
        for c_ in range(84, 94): lum[29, c_] = a_; col[29, c_] = (70, 230, 255)
        for r_ in range(23, 27): lum[r_, 96] = a_; col[r_, 96] = (70, 230, 255)
        lum[22, 94:97] = a_; lum[27, 94:97] = a_; col[22, 94:97] = (70, 230, 255); col[27, 94:97] = (70, 230, 255)
        for k in range(3): lum[17 - k, 87 + k * 2] = a_ * .7; col[17 - k, 87 + k * 2] = (170, 240, 255)
    # chão molhado com reflexo
    ref = lum[GROUND - (np.arange(GROUND, rows) - GROUND) - 1, :] * .45
    rc = col[GROUND - (np.arange(GROUND, rows) - GROUND) - 1, :]
    wet = ramp(t, 4.5, 7) * (1 - ramp(t, 17.5, 19.5))
    wob = (np.sin(np.arange(cols)[None, :] * .7 + TAU * t * 2 + np.arange(rows - GROUND)[:, None]) > -.3)
    lum[GROUND:] = .06 + ref * wet * wob; col[GROUND:] = rc * .9 + 20
    # chuva
    rain = pulse(t, 4, 17.5, 1.5, 1.5)
    if rain > 0:
        for x0, y0, m in DROP:
            y = ((y0 + t / D * m * 12) % 1) * rows
            x = (x0 - y * .25) % cols
            for k in range(2):
                r_, c_ = int(y) - k, int(x + k * .25)
                if 0 <= r_ < rows and 0 <= c_ < cols:
                    lum[r_, c_] = max(lum[r_, c_], .55 * rain * (1 - k * .4)); col[r_, c_] = (150, 180, 255)
    # relâmpago
    for tl in (13.5, 15.4):
        f = pulse(t, tl, tl + .3, .02, .2)
        if f > 0:
            sk = (yy < 20); lum = np.clip(lum + .1 * f * sk, 0, 1); col[sk] = col[sk] * (1 - f) + np.array([220, 230, 255]) * f
            x = 60 + int(tl * 7) % 30
            for r_ in range(0, 26):
                x += (r_ * 13 + int(tl)) % 3 - 1
                lum[r_, x % cols] = f; col[r_, x % cols] = (240, 245, 255)
    return v.ascii(np.clip(lum, 0, 1), np.clip(col, 0, 255))
