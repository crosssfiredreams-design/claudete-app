import math, numpy as np, cv2
from kit import ramp, cl, lerp, ss, TAU, pulse, SCW, SCH
D = 20.0
PH = [('Dormindo', 0, 3.5, (150, 160, 190)), ('Desperta', 3.5, 7.5, (120, 255, 140)), ('Seguindo', 7.5, 12, (255, 220, 90)),
      ('Fúria', 12, 16, (255, 90, 40)), ('Recomeçando', 16, 20, (150, 160, 190))]
CODE = [(0, '# dragao.py: um olho de dragão em letras'), (0, 'from letras import Tela, Olho, Cursor'), (0, 'olho = Olho(pupila="fenda")'),
        (1, 'olho.abrir(velocidade=.4)'), (1, 'olho.iris(cores=["#3dff8a", "#ffd23d"])'),
        (2, 'olho.seguir(Cursor(), atraso=.09)'), (2, 'Cursor().clicar(x=.7, y=.3)'),
        (3, 'olho.fogo(brilho=2.5)  # cuidado'), (3, 'olho.pupila.estreitar(.15)')]
S = dict(name='dragao', file='dragao.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: escrevi um olho de dragão', 'e ele acordou'), info='116×63 caracteres', accent=(110, 255, 140),
         mood=lambda t: 'scared' if 12 < t < 16 else 'wow' if t > 3.5 else 'ok',
         counters=lambda t: [('temperatura', f'{int(36 + 1164 * pulse(t, 12, 16.5, 1, 1.5))} °C', '')],
         info_lines={'Dormindo': ('estado = "zzz"', 'não faz barulho...'), 'Desperta': ('estado = "acordado"', 'a pálpebra abre devagar'),
                     'Seguindo': ('alvo = Cursor()', 'ele segue o mouse'), 'Fúria': ('fogo = 1.200 °C', 'a íris pega fogo'),
                     'Recomeçando': ('loop', 'volta a dormir')},
         music=dict(root=45, mode='min', bpm=84, inst='piano', inten=[0, 1, 2, 2, 0], lp=4000),
         sfx=[('rumble', 3.6, 3, .6), ('pop', 9.2, 1, .7), ('pop', 10.6, 1, .7), ('fire', 12, 4.5, 2.2), ('boom', 12.1, 1.5, .8), ('whoosh', 16, 2, .6)])
rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X = (xx - 58) / 58 * 1.036; Y = -(yy - 31) / 31
rng = np.random.default_rng(101)
NOISE = rng.random((rows, cols))
KEYS = [(0, (.55, -.35)), (3.5, (.55, -.35)), (7.5, (.2, .1)), (8.4, (-.55, .3)), (9.2, (.6, .35)), (10.6, (-.3, -.45)),
        (12, (0, .05)), (16, (0, .05)), (17.5, (.55, -.35)), (20, (.55, -.35))]
def cursor(t):
    for (a, pa), (b, pb) in zip(KEYS, KEYS[1:]):
        if a <= t <= b:
            u = ss((t - a) / (b - a)); return lerp(pa[0], pb[0], u), lerp(pa[1], pb[1], u)
    return KEYS[0][1]
def draw(t, v):
    op = ramp(t, 3.6, 5.5) * (1 - ramp(t, 16.2, 18)) - .15 * pulse(t, 9.2, 9.5, .05, .15)
    blink = pulse(t, 14.6, 14.85, .05, .1)
    op = max(0, op - blink)
    cx, cy = cursor(math.fmod(t - .09 + D, D))
    gx, gy = cx * .12, cy * .12
    fury = pulse(t, 12, 16.3, .6, 1.2)
    # forma do olho (amêndoa)
    hw = 1.3; ht = .62 * op
    lid = np.abs(Y) < ht * (1 - (X / hw) ** 2)
    xi, yi = X - gx, Y - gy
    r = np.sqrt(xi ** 2 + yi ** 2); th = np.arctan2(yi, xi)
    R = .5
    iris = (r < R) & lid
    slit_w = lerp(.12, .035, fury) * (1 - .3 * pulse(t, 9.2, 10.2, .1, .5))
    pupil = (np.abs(xi) < slit_w * np.sqrt(np.maximum(0, 1 - (yi / (R * .95)) ** 2))) & iris
    streak = .5 + .5 * np.sin(th * 26 + NOISE * 2) * np.exp(-((r - R * .6) / (R * .4)) ** 2)
    lum = np.zeros((rows, cols)); col = np.zeros((rows, cols, 3)); col[:] = (90, 100, 130)
    # pele escamosa em volta
    sc = (np.sin(X * 22 + np.sin(Y * 9) * 2) * np.sin(Y * 18 + X * 4) > .2)
    skin = ~lid
    lum[skin] = (.12 + .12 * sc)[skin] * (1 + .5 * fury)
    col[skin] = np.stack([60 + 120 * fury * np.ones_like(X), 90 - 40 * fury * np.ones_like(X), 70 * np.ones_like(X)], -1)[skin]
    sclera = lid & ~iris
    lum[sclera] = (.35 + .2 * (1 - np.abs(Y) / max(ht, .01)))[sclera]
    col[sclera] = (lerp(200, 255, fury), lerp(170, 120, fury), 90)
    li = (.45 + .55 * streak) * (1 - .5 * (r / R) ** 3)
    lum[iris] = li[iris]
    ic = np.stack([lerp(90, 255, fury) + 0 * r, lerp(255, 150, fury) * (1 - .4 * r / R), lerp(120, 30, fury) + 0 * r], -1)
    gold = (r < R * .35)
    ic[gold] = (255, 215, 80)
    col[iris] = ic[iris]
    lum[pupil] = 0
    hl = np.exp(-(((xi + .15) ** 2 + (yi - .18) ** 2) / .006)) * lid
    lum = np.maximum(lum, hl); col[hl > .3] = (255, 255, 255)
    if fury > 0:   # faíscas de fogo
        for k in range(80):
            ph = ((k * .137) + t * .7) % 1
            x = int(58 + ((k * 23) % 90 - 45) * (1 + ph * .3)); y = int(55 - ph * 55)
            if 0 <= x < cols and 0 <= y < rows:
                lum[y, x] = max(lum[y, x], fury * (1 - ph)); col[y, x] = (255, lerp(220, 60, ph), 30)
    img = v.ascii(np.clip(lum, 0, 1), np.clip(col, 0, 255))
    # cursor desenhado por cima
    px = int(SCW / 2 + cx * SCW / 2 * .9); py = int(SCH / 2 - cy * SCH / 2 * .9)
    pts = np.array([[0, 0], [0, 34], [9, 26], [16, 40], [22, 37], [15, 24], [27, 24]]) + [px, py]
    cv2.fillPoly(img, [pts.astype(np.int32)], (245, 245, 250)); cv2.polylines(img, [pts.astype(np.int32)], True, (20, 20, 30), 2)
    for tc in (9.2, 10.6):
        a = pulse(t, tc, tc + .5, .02, .4)
        if a > 0:
            cx2, cy2 = cursor(tc); p2 = (int(SCW / 2 + cx2 * SCW / 2 * .9), int(SCH / 2 - cy2 * SCH / 2 * .9))
            cv2.circle(img, p2, int(10 + 40 * (1 - a)), (int(255 * a), int(255 * a), int(120 * a)), 2)
    return img
