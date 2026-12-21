import math, numpy as np
from kit import ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Repouso', 0, 4, (255, 120, 140)), ('Caminhada', 4, 8, (255, 170, 90)), ('Corrida', 8, 13, (255, 70, 70)),
      ('Calmaria', 13, 17, (120, 200, 255)), ('Recomeçando', 17, 20, (255, 120, 140))]
CODE = [(0, '# coracao.py: um coração feito de letras'), (0, 'from letras import Tela, Coracao, ECG'), (0, 'c = Coracao(forma="(x²+y²-1)³ - x²y³")'),
        (1, 'c.bpm = 90  # andando'), (1, 'ECG(c).desenhar(rolar=True)'),
        (2, 'c.bpm = 150  # correndo!'), (2, 'c.sangue(fluxo=5.5)  # litros/min'),
        (3, 'c.bpm = 70  # respirando fundo')]
def bpm(t): return 62 + 28 * ramp(t, 4, 6) + 60 * ramp(t, 8, 10) - 60 * ramp(t, 13, 15) - 28 * ramp(t, 15.5, 18.5)
_T = np.linspace(0, D, 8001); _B = np.concatenate([[0], np.cumsum([bpm(x) / 60 for x in _T[1:]]) * (D / 8000)])
K = round(_B[-1]) / _B[-1]
def beats(t): return float(np.interp(t, _T, _B)) * K
BEATS = [float(np.interp(k, _B * K, _T)) for k in range(int(round(_B[-1] * K)))]
S = dict(name='coracao', file='coracao.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: escrevi um coração', 'que bate de verdade'), info='116×63 caracteres', accent=(255, 80, 100),
         mood=lambda t: 'wow' if 8 < t < 13 else 'happy',
         counters=lambda t: [('batimentos', f'{bpm(t):.0f}', 'bpm'), ('batidas', str(int(beats(t)) % 1000), '')],
         info_lines={'Repouso': ('bpm = 62', 'tranquilo, sentado'), 'Caminhada': ('bpm = 90', 'começou a andar'),
                     'Corrida': ('bpm = 150', 'correndo, cada batida mais forte'), 'Calmaria': ('bpm = 70', 'respira fundo...'),
                     'Recomeçando': ('loop', 'de volta ao repouso')},
         music=dict(root=56, mode='min', bpm=96, inst='rhodes', inten=[0, 1, 2, 1, 0], mel1=True, lp=5000),
         sfx=[('heart', b, 1, .9) for b in BEATS], duck=[])
rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X = (xx - 58) / 58 * 1.036 * 1.75; Y = -(yy - 25) / 27 * 1.62
STAR = np.random.default_rng(3).random((rows, cols))
def kick(t):
    b = beats(t); f = b % 1
    return math.exp(-f * 9) + .55 * math.exp(-max(0, f - .18) * 12) * (f > .18)
def ecg_val(ph):
    ph = ph % 1
    return (math.exp(-((ph - .3) / .028) ** 2) * 1.0 - math.exp(-((ph - .24) / .025) ** 2) * .25 - math.exp(-((ph - .36) / .028) ** 2) * .35
            + .18 * math.exp(-((ph - .55) / .05) ** 2) + .1 * math.exp(-((ph - .12) / .03) ** 2))
def draw(t, v):
    k = kick(t); intensity = bpm(t) / 150
    s = 1 + .09 * k * (.6 + .6 * intensity)
    x, y = X / s, Y / s - .05
    f = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    inside = f < 0
    depth = np.clip(-f * 6, 0, 1) ** .5
    lum = np.where(inside, .25 + .75 * depth * (.75 + .25 * k), 0)
    hl = np.exp(-(((x + .45) ** 2 + (y - .55) ** 2) / .05))
    lum = np.clip(lum + hl * .6 * inside, 0, 1)
    col = np.zeros((rows, cols, 3))
    col[..., 0] = 255; col[..., 1] = 40 + 120 * hl + 50 * k; col[..., 2] = 70 + 80 * hl
    # aura ao redor no pulso
    ring = np.exp(-((np.sqrt(np.maximum(0, f + .02)) - .06 * k) / .08) ** 2) * (~inside) * k * .5
    lum = np.maximum(lum, ring * .5)
    # estrelinhas no fundo
    bg = (STAR > .985) * (.25 + .2 * np.sin(TAU * t / 2.5 + STAR * 40))
    lum = np.maximum(lum, bg * (~inside))
    col[(~inside) & (ring < .05)] = (120, 130, 170)
    # ECG rolando nas últimas linhas
    b = beats(t); base = 57; prev = None
    for c_ in range(cols):
        ph = b - (cols - 1 - c_) / 30
        r = int(round(base - ecg_val(ph) * 11))
        a = 1 - (cols - 1 - c_) / cols * .7
        rr = [r] if prev is None else range(min(r, prev), max(r, prev) + 1)
        for q in rr:
            if 0 <= q < rows: lum[q, c_] = max(lum[q, c_], .95 * a); col[q, c_] = (90, 255, 140)
        prev = r
    return v.ascii(lum, col)
