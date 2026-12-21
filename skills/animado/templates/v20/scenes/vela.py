import math, numpy as np
from kit import ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Fósforo', 0, 3.5, (255, 200, 120)), ('Chama', 3.5, 10, (255, 170, 60)), ('Vento', 10, 13, (170, 200, 255)),
      ('Fumaça', 13, 16.5, (190, 190, 200)), ('Recomeçando', 16.5, 20, (255, 200, 120))]
CODE = [(0, '# vela.py: uma vela feita de letras'), (0, 'from letras import Tela, Vela, Fosforo'), (0, 'Fosforo().riscar()'),
        (1, 'vela = Vela(altura=.9, cera="#f4ead8")'), (1, 'vela.acender(); vela.cera.derreter()'),
        (2, 'tela.vento(forca=.8)  # cuidado...'), (2, 'vela.apagar()'),
        (3, 'vela.fumaca(espiral=True)')]
def flame(t): return ramp(t, 2.6, 3.4) * (1 - ramp(t, 12.6, 13.0))
S = dict(name='vela', file='vela.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: acendi uma vela', 'feita só de letras'), info='116×63 caracteres', accent=(255, 170, 60),
         mood=lambda t: 'scared' if 10 < t < 13 else 'happy' if 3.5 < t < 10 else 'ok',
         counters=lambda t: [('chama', f'{int(1400 * flame(t))} °C', '')],
         info_lines={'Fósforo': ('riscar()', 'a primeira faísca'), 'Chama': ('chama = 1.400 °C', 'a cera começa a derreter'),
                     'Vento': ('vento = .8', 'a chama dança...'), 'Fumaça': ('apagou', 'sobe uma espiral de fumaça'),
                     'Recomeçando': ('loop', 'pronta de novo')},
         music=dict(root=58, mode='min', bpm=72, inst='piano', inten=[0, 1, 1, 0, 0], mel1=True, lp=5000),
         sfx=[('pop', 1.6, 1, 1.4), ('fire', 1.7, 1.5, .8), ('fire', 3.5, 9, .4), ('wind', 10, 3.5, 1.2), ('whoosh', 12.6, 1, .8)])
rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X = (xx - 58) / 58 * 1.036; Y = -(yy - 31) / 31
rng = np.random.default_rng(111)
NOISE = rng.random((rows, cols))
TOP = -.05
def draw(t, v):
    f = flame(t); wind = pulse(t, 10, 13, .6, .4)
    lum = np.zeros((rows, cols)); col = np.zeros((rows, cols, 3)); col[:] = (120, 100, 90)
    glow = f * np.exp(-((X ** 2 + (Y - TOP - .3) ** 2) / .5))
    lum += np.where(glow > .3, glow * .2, 0) * (NOISE > .35); col[..., 0] = 255; col[..., 1] = 150 + 60 * glow; col[..., 2] = 80
    # mesa
    tab = Y < -.72
    lum[tab] = .15 + .1 * glow[tab] * 3 + .05 * NOISE[tab]; col[tab] = (150, 95, 60)
    # vela
    melt = .1 * ramp(t, 4, 12)
    body = (np.abs(X) < .17) & (Y < TOP - melt * (1 - (X / .17) ** 2) * .3) & (Y > -.72)
    shade = .45 + .4 * (1 - np.abs(X + .05) / .17) + glow * .4
    lum[body] = shade[body]; col[body] = (245, 225, 195)
    for k, (dx, L) in enumerate([(-.15, .25), (.12, .18), (-.05, .1)]):   # gotas de cera escorrendo
        dl = L * ramp(t, 5 + k * 1.5, 9 + k)
        drip = (np.abs(X - dx) < .025) & (Y < TOP - melt * .3) & (Y > TOP - melt * .3 - dl)
        lum[drip] = .9; col[drip] = (255, 240, 210)
    wick = (np.abs(X) < .012) & (Y >= TOP - melt * .3) & (Y < TOP - melt * .3 + .09)
    lum[wick] = .5; col[wick] = (60, 40, 30)
    # chama (gota alongada com tremida e vento)
    if f > 0:
        by = TOP - melt * .3 + .08
        sway = .05 * math.sin(TAU * t * 1.5) * (1 + 4 * wind) + .12 * wind
        hgt = .58 * f * (1 + .08 * math.sin(TAU * t * 3)) * (1 - .3 * wind)
        u = (Y - by) / max(hgt, 1e-3)
        xc = sway * np.clip(u, 0, 1) ** 1.5
        w = .13 * f * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * (1 - .6 * np.clip(u, 0, 1))
        fl = (u > 0) & (u < 1) & (np.abs(X - xc) < w)
        core = fl & (np.abs(X - xc) < w * .45) & (u < .5)
        lum[fl] = 1.0; col[fl] = (255, 170, 50)
        col[core] = (255, 245, 210)
        blue = fl & (u < .12); col[blue] = (120, 160, 255)
    # fósforo
    m = pulse(t, .6, 3.6, .4, .5)
    if m > 0:
        mx = lerp(.9, .1, ramp(t, .6, 2.4)); my = lerp(-.2, .55, ramp(t, .6, 2.4))
        stick = (np.abs((Y - my) - (X - mx) * .5) < .02) & (X > mx) & (X < mx + .5)
        lum[stick] = .6 * m; col[stick] = (210, 170, 110)
        if t > 1.6:
            mf = (((X - mx) ** 2) / .003 + ((Y - my - .04) ** 2) / .012 < 1)
            lum[mf] = m; col[mf] = (255, 190, 80)
    # fumaça em espiral
    sm = pulse(t, 12.8, 17.5, .2, 2)
    for k in range(70):
        ph = (k / 70 + t * .35) % 1
        x = .02 + .12 * ph * math.sin(TAU * ph * 2.2 + t * 1.5); y = TOP + .1 + ph * .95
        c_, r_ = int(58 + x * 58 / 1.036), int(31 - y * 31)
        if 0 <= r_ < rows and 0 <= c_ < cols:
            lum[r_, c_] = max(lum[r_, c_], sm * .7 * (1 - ph)); col[r_, c_] = (190, 190, 200)
    return v.ascii(np.clip(lum, 0, 1), np.clip(col, 0, 255))
