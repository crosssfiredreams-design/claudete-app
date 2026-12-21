import math, numpy as np
from kit import ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Nebulosa', 0, 4.5, (170, 140, 255)), ('Braços', 4.5, 9.5, (120, 180, 255)), ('Rotação', 9.5, 15, (255, 170, 230)),
      ('Buraco negro', 15, 19.5, (255, 200, 120)), ('Recomeçando', 19.5, 24, (170, 140, 255))]
CODE = [(0, '# galaxia.py: 200 bilhões de estrelas em letras'), (0, 'from letras import Tela, Galaxia'), (0, 'g = Galaxia(tipo="espiral")'),
        (1, 'g.bracos(n=2, abertura=.32)'), (1, 'g.estrelas(azuis=.6, amarelas=.4)'),
        (2, 'g.girar(periodo="230 milhões de anos")'), (2, 'g.poeira(cor="#ff8ad8")'),
        (3, 'g.centro = BuracoNegro(massa=4e6)  # sóis'), (3, 'g.centro.disco(brilho=2.0)')]
S = dict(name='galaxia', file='galaxia.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: escrevi uma galáxia', 'com 6 mil letras'), info='116×63 caracteres', accent=(190, 150, 255),
         mood=lambda t: 'wow' if 15 < t < 19.5 else 'happy',
         counters=lambda t: [('estrelas', f'{int(200 * ramp(t, .5, 9) * (1 - ramp(t, 19.5, 23.5)))} bi', ''), ('rotação', f'{int(180 * ss((t - 4.5) / 15))}°', '')],
         info_lines={'Nebulosa': ('gas = "hidrogenio"', 'uma nuvem girando'), 'Braços': ('bracos = 2', 'as estrelas se organizam'),
                     'Rotação': ('periodo = 230 mi anos', 'girando devagar...'), 'Buraco negro': ('massa = 4 milhões de sóis', 'o centro brilha'),
                     'Recomeçando': ('loop', 'de volta à nebulosa')},
         music=dict(root=50, mode='min', bpm=72, inst='rhodes', inten=[0, 1, 2, 2, 0], mel1=True, lp=5000),
         sfx=[('rise', 4, 1.5, .5), ('sparkle', 5, 3, .5), ('rumble', 15, 4, .6), ('sparkle', 16, 3, .7), ('whoosh', 19.5, 2, .5)])
rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X = (xx - 58) / 58 * 1.036 * 1.25; Y = -(yy - 31) / 31 * 1.25
rng = np.random.default_rng(81)
NOISE = rng.random((rows, cols)); STAR = rng.random((rows, cols))
def draw(t, v):
    tilt = lerp(.55, .8, .5 + .5 * math.sin(TAU * t / D))
    xg, yg = X, Y / tilt
    r = np.sqrt(xg ** 2 + yg ** 2) + 1e-6; th = np.arctan2(yg, xg)
    rot = math.pi * ss((t - 4.5) / 15)          # meia volta (2 braços -> volta igual)
    arms = ramp(t, 4.5, 8.5) * (1 - ramp(t, 19.5, 23))
    neb = 1 - arms
    spiral = np.cos(2 * (th - rot) - 2.6 * np.log(r + .05) * 2)
    armv = np.clip(spiral, 0, 1) ** 2 * np.exp(-r * 1.2) * 1.4
    nebv = np.exp(-r * 1.8) * (.6 + .4 * np.sin(th * 3 + NOISE * 6 + TAU * t / 8))
    core = np.exp(-(r / .18) ** 2)
    lum = (armv * arms + nebv * neb * .8 + core * .9) * (.8 + .4 * NOISE)
    bh = pulse(t, 15, 19.8, 1, 1.5)
    if bh > 0:
        ring = np.exp(-((r - .16) / .03) ** 2) * bh
        hole = (r < .11) * bh
        lum = lum * (1 - hole) + ring * 1.2
    st = (STAR > .982) * (.3 + .3 * np.sin(TAU * t / 2 + STAR * 60))
    lum = np.clip(np.maximum(lum, st), 0, 1)
    col = np.zeros((rows, cols, 3))
    blue = np.clip(r / .8, 0, 1)
    col[..., 0] = lerp(255, 140, blue) + 60 * (NOISE > .8); col[..., 1] = lerp(210, 160, blue); col[..., 2] = lerp(150, 255, blue)
    pink = np.clip(spiral, 0, 1) * (NOISE > .7) * arms
    col[..., 0] = np.maximum(col[..., 0], 255 * pink); col[..., 1] *= (1 - .4 * pink)
    if bh > 0:
        rr = np.exp(-((r - .16) / .03) ** 2) * bh
        col[..., 0] = lerp(col[..., 0], 255, rr); col[..., 1] = lerp(col[..., 1], 190, rr); col[..., 2] = lerp(col[..., 2], 110, rr)
    return v.ascii(lum, np.clip(col, 0, 255))
