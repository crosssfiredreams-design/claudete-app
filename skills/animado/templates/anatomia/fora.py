"""Cena de fora: queda de skate, cotovelo ralado e a volta para o começo (loop)."""
import math
import cv2
import numpy as np
from kit import *

DUR = 30.0
W, H = 300, 500                       # um pouco maior que a tela, para a câmera poder tremer
OX, OY = 15, 10
CHAO, HOR = 362, 262                  # contato do cotovelo e linha do horizonte
FX, FY = 146, 338                     # centro do ralado
rng = np.random.default_rng(21)

# ------------------------------------------------------------ velocidade e chão que corre
_te = np.linspace(-4.2, 3, 7201)
_v = np.array([rampa(x, -2.4, -1.7) * (1 - rampa(x, .2, .95)) for x in _te])
_s = np.cumsum(_v); _s = _s / _s[-1] * 1536
def corrida(te): return float(np.interp(te, _te, _s))
def veloc(te): return float(np.interp(te, _te, _v))
def tempo(t): return t if t < 15 else t - DUR


def _asfalto():
    n, m = 512, 256
    p = np.stack([rng.uniform(0, n, 2600), rng.uniform(0, m, 2600)], 1)
    p = np.concatenate([p, p - [n, 0], p + [n, 0]])
    d1, d2, i, dx, dy = voronoi(n, m, p)
    im = cores('#4b4d5c', '#565867', '#424452', '#6a6b78', '#51505f')[rng.integers(0, 5, len(p))[i % 2600]].astype(int)
    im[(dy - dx * .5) < -1.5] += 20; im[(dy - dx * .5) > 2] -= 14
    im = np.clip(im, 0, 255).astype(np.uint8); im[d2 - d1 < 1] = cor('#30313e')
    return im


def _cidade():
    n = 540; im = np.zeros((HOR + 4, n, 3), np.uint8)
    faixas = ['#3f8fd2', '#559fdb', '#6db0e3', '#8cc3ea', '#aed6ef', '#d3e8ee']
    for y in range(im.shape[0]):
        f = y / im.shape[0] * 5; k = int(f); im[y] = cor(faixas[k])
        if (f - k) > .72: im[y, (y % 2)::2] = cor(faixas[min(5, k + 1)])
    for x, y, r in ((60, 70, 15), (82, 66, 20), (108, 72, 14), (330, 44, 14), (352, 40, 19), (376, 47, 12), (470, 104, 12), (488, 100, 15)):
        cv2.circle(im, (x, y), r, cor('#f6fbff').tolist(), -1)
        cv2.rectangle(im, (x - r - 6, y + 6), (x + r + 6, y + 24), cor('#8cc3ea' if y > 85 else '#6db0e3').tolist(), -1)
    xs = np.arange(n); a = xs / n * 2 * math.pi
    for base, amp, f, c, c2 in ((178, 26, 2, '#4f8f8c', '#5da09a'), (212, 20, 1, '#2f7a52', '#3b8c5d')):
        m = base - amp * np.sin(a * f + base) - 7 * np.sin(a * (f + 3))
        for x in range(n):
            im[int(m[x]):, x] = cor(c); im[int(m[x]):int(m[x]) + 3, x] = cor(c2)
    muros = ['#e8694a', '#f2b33d', '#4aa3c7', '#e9e2cf', '#d9548a', '#7dbb5b', '#c9804a']
    for y in range(206, HOR, 11):                       # casinhas subindo o morro
        for x in range(int(rng.integers(0, 8)), n - 22, 1):
            if rng.random() < .052:
                lw, lh = int(rng.integers(13, 21)), int(rng.integers(12, 18)); c = cor(muros[rng.integers(0, 7)])
                im[y - lh:y, x:x + lw] = c; im[y - lh:y, x + lw - 4:x + lw] = (c * .74).astype(np.uint8)
                im[y - lh - 2:y - lh, x - 1:x + lw + 1] = cor('#7b3b33')
                for wx in range(x + 2, x + lw - 6, 5): im[y - lh + 3:y - lh + 7, wx:wx + 3] = cor('#27405f'); im[y - lh + 3, wx] = cor('#bfe6f5')
    for x in (96, 268, 432):                            # coqueiros
        for k in range(74): im[HOR - k, x + int(5 * math.sin(k / 34)):x + int(5 * math.sin(k / 34)) + 4] = cor('#7a5230' if k % 6 else '#54361f')
        tx, ty = x + 6, HOR - 75
        for g in np.linspace(-.35, math.pi + .35, 8):
            q = [(tx + 26 * u * math.cos(g), ty - 17 * u * math.sin(g) + 17 * u * u) for u in np.linspace(0, 1, 8)]
            tubo(im, q, 3, '#123f2a', '#2c8a4a', '#63bd5a')
    im[HOR - 9:HOR + 4] = cor('#b9b4a8'); im[HOR - 9:HOR - 7] = cor('#e3dfd2'); im[HOR - 1:] = cor('#7f7b76')
    im[HOR - 7:HOR - 1, ::30] = cor('#8f8b82')
    return im


ASF, CID = _asfalto(), _cidade()
_y = np.arange(HOR + 4, H); _p = (_y - HOR + 16) / 116.0          # escala por linha (1 = perto do cotovelo)
_v_tex = (np.cumsum(1 / _p) % 256).astype(int)
_ux = (np.arange(W)[None] - W / 2) / _p[:, None]
_longe = np.clip((.62 - _p) / .45, 0, 1)[:, None, None]


def fundo(te):
    s, v = corrida(te), veloc(te)
    im = np.empty((H, W, 3), np.uint8)
    xs = (np.arange(W) + int(s / 1536 * 540)) % 540
    im[:HOR + 4] = CID[:, xs]
    ac = np.zeros((len(_y), W, 3), np.float32); n = 1 + int(v * 5)
    for k in range(n): ac += ASF[_v_tex[:, None], ((_ux + s + k * 3.4).astype(int)) % 512]
    ac = ac / n * (1 - _longe * .75) + cor('#565867') * _longe * .75
    im[HOR + 4:] = (ac // 7 * 7).astype(np.uint8)
    u = (_ux + s) % 128; fx = (np.abs(_y - 292) < 5)[:, None] & (u < 78)          # faixa amarela da rua
    r = im[HOR + 4:]; r[fx] = (r[fx] * .3 + cor('#f4bf3a') * .7).astype(np.uint8)
    return im


# ------------------------------------------------------------ braço
PELE = ['#5e2c22', '#84422e', '#a75c3c', '#c67b50', '#dd9a6a', '#f0b988']
CORT = [.17, .36, .56, .76, .925]


def _braco():
    im = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), bool)
    m, l, d = volume(W, H, [(40, 70, 46, 128, 312, 33), (134, 322, 33, 250, 168, 21), (140, 336, 23, 146, 338, 23)], 6)
    l = l + (ruido(W, H, 1.2, 1.2, rng) - .5) * .12
    pintar(im, m, l, PELE, CORT, '#3a1712'); al |= m
    for q in ([(164, 262), (158, 276), (161, 288)], [(171, 262), (167, 274)], [(118, 318), (126, 311), (138, 309)], [(121, 350), (132, 356), (146, 357)]):
        cv2.polylines(im, [np.array(q, np.int32).reshape(-1, 1, 2)], False, cor('#84422e').tolist(), 1)
    # mão fechada
    m, l, _ = volume(W, H, [(258, 156, 22, 270, 136, 21)], 5); pintar(im, m, l, PELE, CORT, '#3a1712'); al |= m
    for k in range(4):
        x, y = 279 - k * 3, 118 + k * 13
        m, l, _ = volume(W, H, [(x - 9, y, 8, x + 4, y + 2, 7)], 3); pintar(im, m, l, PELE, CORT, '#3a1712'); al |= m
    m, l, _ = volume(W, H, [(250, 128, 8, 266, 140, 7)], 3); pintar(im, m, l, PELE, CORT, '#3a1712'); al |= m
    # pulseira
    m, l, _ = volume(W, H, [(232, 176, 23, 242, 184 - 20, 23)], 3)
    faixa = m & (np.abs((np.mgrid[0:H, 0:W][1] - 237) * .6 - (np.mgrid[0:H, 0:W][0] - 184) * .8) < 7)
    pintar(im, faixa, l, ['#8a4a10', '#c9761a', '#f0a92b', '#ffd45c'], [.35, .6, .85], '#4d2607'); al |= faixa
    # manga
    m, l, _ = volume(W, H, [(22, 20, 74, 72, 158, 56)], 6)
    yy, xx = np.mgrid[0:H, 0:W]; barra = (xx - 72) * .34 + (yy - 158) * .94
    m &= barra < 26; l = l + .09 * np.sin(barra * .24 + xx * .13) + .05 * np.sin(xx * .3)
    pintar(im, m, l, ['#0b3a4a', '#125a68', '#1a7d86', '#27a3a3', '#58c9bd'], [.2, .42, .66, .88], '#06222d'); al |= m
    im[m & (barra > 15) & (barra < 17)] = cor('#0b3a4a')
    f = m & (barra > -26) & (barra < -14); im[f] = cores('#b8b09a', '#f4eeda')[(l[f] > .5).astype(int)]
    return im, al


BR, BA = _braco()
_yy, _xx = np.mgrid[0:H, 0:W]
_n1, _n2 = ruido(W, H, 3, 3, rng), ruido(W, H, 7, 1.0, rng)
_q = np.hypot((_xx - FX) / 31, (_yy - FY) / 20) + (_n1 - .5) * .55     # < 1 dentro do ralado
_gr = [(FX + rng.normal(0, 13), FY + rng.normal(0, 8), rng.integers(1, 3)) for _ in range(17)]


def braco(ral=0., sangue=0., casca=0., marca=0.):
    im = BR.copy(); clara = im.astype(int).sum(2)
    if marca > 0:
        m = (_q < 1.02) & BA; im[m] = (im[m] * (1 - .46 * marca) + cor('#f08a92') * .46 * marca).astype(np.uint8)
        b = (_q < 1.02) & (_q > .9) & BA; im[b] = (im[b] * (1 - .4 * marca) + cor('#b9545c') * .4 * marca).astype(np.uint8)
    if ral > 0:
        lim = ral
        v = (_q < lim * 1.22) & BA; im[v] = (im[v] * .55 + cor('#d8404a') * .45).astype(np.uint8)
        m = (_q < lim) & BA; im[m] = cor('#d9505c')
        im[m & (_n2 > .55)] = cor('#f08a86'); im[m & (_n2 < .42)] = cor('#a8203a'); im[m & (_n2 > .68)] = cor('#ffd0b8')
        im[m & (_n1 < .38)] = cor('#7c1029')
        im[m & (_q > lim - .1)] = cor('#f7c6a0')
        for x, y, r in _gr:
            if ral > .8: cv2.rectangle(im, (int(x), int(y)), (int(x) + int(r), int(y) + int(r) - 1), cor('#2c2c38').tolist(), -1)
    if sangue > 0:
        m = (_q < .95) & BA & (_n1 < .3 + sangue * .32); im[m] = cor('#b3142f'); im[m & (_n1 < .3)] = cor('#e2354a')
        for k, (x, y0) in enumerate(((132, 344), (147, 350), (160, 343))):
            L = int(sangue * (17 - k * 3));
            if L > 1: tubo(im, [(x, y0), (x - 1, y0 + L)], 2, '#8a0f26', '#cf2039', None)
    if casca > 0:
        m = (_q < .55 + .4 * casca) & BA; im[m] = cor('#6b2c1c'); im[m & (_n1 > .52)] = cor('#95482a'); im[m & (_n1 < .4)] = cor('#431710')
        im[m & (_n2 > .64)] = cor('#c47a48')
        im[m & (_q > .47 + .4 * casca)] = cor('#2c0d0a')
    return im


# ------------------------------------------------------------ skate
def skate(im, x, y, giro, ang=0.):
    """skate pequeno, visto de longe. x = centro, y = topo da tábua."""
    c, n = math.cos(ang), math.sin(ang)
    def P(a, b): return (x + a * c - b * n, y + a * n + b * c)
    for a in (-22, 22):
        tubo(im, [P(a - 3, 3), P(a + 3, 3)], 2, '#23242e', '#a9afbf', None)
        q = P(a, 8); q = (int(round(q[0])), int(round(q[1])))
        cv2.circle(im, q, 5, cor('#3f1c07').tolist(), -1); cv2.circle(im, q, 4, cor('#f08a24').tolist(), -1); cv2.circle(im, q, 1, cor('#fff3d8').tolist(), -1)
        g = (q[0] + int(round(3 * math.cos(giro))), q[1] + int(round(3 * math.sin(giro))))
        if 0 <= g[0] < W: im[g[1], g[0]] = cor('#7a3a08')
    tubo(im, [P(-40, -6), P(-32, 0), P(32, 0), P(40, -6)], 4, '#2a1208', '#ff5a6e', None)
    tubo(im, [P(-40, -8), P(-32, -2), P(32, -2), P(40, -8)], 1, '#1a1a22', '#ffd23f', None)


_po = [(rng.uniform(-1, 1), rng.uniform(.3, 1), rng.uniform(0, .75), rng.integers(1, 5)) for _ in range(70)]


def cena(t):
    """devolve o mundo de fora (H x W) e a posição do braço."""
    te = tempo(t); im = fundo(te); v = veloc(te)
    alto = float(chaves(te, [(-4, -16), (-2.7, -16), (-1.9, -112), (-.75, -118), (.25, 0), (.95, 0), (1.35, -13)]))
    lado = float(chaves(te, [(-.8, 0), (.2, 10), (.95, 0)]))
    if -2.2 < te < -.4:                                                      # balança cada vez mais: perdeu o equilíbrio
        f = linear(te, -2.2, -.9) * (1 - rampa(te, -.85, -.4)); alto += 9 * f * math.sin(te * 12); lado += 8 * f * math.sin(te * 8.5)
    r = int(58 + alto * .22); cv2.ellipse(im, (146 + int(lado), CHAO + 1), (max(8, r), max(3, r // 7)), 0, 0, 360, cor('#2a2b38').tolist(), -1)
    # depois da queda o skate passa vazio lá no fundo, perto da calçada (nessa distância o tamanho combina com o braço)
    if .28 < te < 1.75:
        x = float(np.interp(te, [.28, .62, 1.08, 1.75], [-32, 62, 232, 400])); pulo = abs(math.sin(te * 15)) * 2
        cv2.ellipse(im, (int(x), 283), (36, 2), 0, 0, 360, cor('#2a2b38').tolist(), -1); skate(im, x, 270 - pulo, x / 4, .05 * math.sin(te * 15))
    ral = rampa(te, .28, .85) if te > 0 else 0.
    sangue = rampa(te, 1.0, 2.2) if te > 0 else 0.
    marca = 1 - rampa(te, -3.0, -1.9) if te < 0 else 0.
    b = braco(ral, sangue, 0., marca); dy, dx = int(round(alto)), int(round(lado))
    h2 = H - max(0, dy); y0 = max(0, dy); x0 = max(0, dx)
    fonte = b[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; mk = BA[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    r = im[y0:y0 + fonte.shape[0], x0:x0 + fonte.shape[1]]; r[mk] = fonte[mk]
    # poeira, pedrinhas e linhas de velocidade
    if .22 < te < 1.7:
        for a, b2, t0, k in _po:
            u = (te - .25 - t0 * .85) / .75
            if 0 < u < 1:
                X, Y = 140 + a * 30 - (70 + 90 * b2) * u, CHAO + 2 - 95 * b2 * u + 90 * u * u
                if k == 1: cv2.rectangle(im, (int(X), int(Y)), (int(X) + 2, int(Y) + 1), cor('#23242f').tolist(), -1)
                else: cv2.circle(im, (int(X), int(Y * .4 + CHAO * .6)), int((2 + k * 1.7) * math.sin(u * 3.0) + 1), cores('#a7a5a8', '#c9c6c4', '#86858d')[k % 3].tolist(), -1)
    if v > .25:
        for k in range(int(v * 15)):
            y = (k * 71 + 33) % 440 + 20; x = int((k * 97 - te * 900 * (1 + k % 3 * .3)) % (W + 160)) - 100; L = 26 + k * 13 % 50
            im[y, max(0, x):max(0, x + L)] = cor('#eaf6ff')
    if .24 < te < .42:                                                       # clarão do impacto
        n = 12; R = 60 + 240 * (te - .24)
        for k in range(n):
            g = math.pi * (1 + (k + .5) / n); cv2.line(im, (int(146 + math.cos(g) * R * .7), int(CHAO + math.sin(g) * R * .5)), (int(146 + math.cos(g) * R * 1.15), int(CHAO + math.sin(g) * R * .8)), cor('#fff3b0').tolist(), 3)
    return im


def tela(t):
    te = tempo(t); im = cena(t)
    cx, cy, z = chaves(te, [(-4, (146, 322, 1.75)), (-2.9, (150, 300, 1.5)), (-2.1, (150, 250, 1.0)), (.85, (150, 250, 1.0)), (1.55, (147, 300, 1.55)), (2.4, (146, 322, 2.3))])
    f = math.exp(-max(0, te - .25) * 5) if te > .25 else 0
    if .25 < te < .9: f = max(f, .35)
    o = (round(math.sin(te * 91) * 6 * f), round(math.cos(te * 77) * 7 * f))
    x0, x1 = SW / 2 / z, W - SW / 2 / z; y0, y1 = SH / 2 / z, H - SH / 2 / z
    cam = (min(max(cx, x0), x1), min(max(cy, y0), y1), z)
    q = camera(im, *cam, *o)
    if 1.15 < te < 2.45:
        x, y = na_tela(FX, FY - 13, cam); u = rampa(te, 1.15, 1.45); mira(q, x, y, mistura(120, 50, u) + 3 * math.sin(te * 14), '#7df3ff')
        if te > 1.4: texto(q, x - largura('RALADO') / 2, y - 82, 'RALADO'[:int((te - 1.4) * 24)], '#7df3ff')
    if -4 <= te < -2.4: relogio(q, '>>', 'MESES DEPOIS')
    return q
