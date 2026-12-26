"""Corte da pele: ralar, sangrar, lavar, estancar, casca, arrancar a casca e cicatrizar.
Tudo é um campo de alturas por coluna: chao(x) = topo da derme viva, epi(x) = pele nova, topo(x) = sangue/casca."""
import math
import cv2
import numpy as np
from kit import *

W, H = 330, 620
rng = np.random.default_rng(8)
X = np.arange(W); YY, XX = np.mgrid[0:H, 0:W]
SUP = 176 + 3 * np.sin(X / 31) + 1.6 * np.sin(X / 9 + 1)
BASE = SUP + 54 + 8 * np.sin(X / 6.6)                                   # fundo ondulado da epiderme
GORD = 372 + 7 * np.sin(X / 27 + 2); PERI = 446 + 3 * np.sin(X / 40); OSSO = PERI + 9; ESP = OSSO + 58 + 5 * np.sin(X / 23)
XC, MEIA = 165, 108
_b = np.clip(1 - np.abs(X - XC) / MEIA, 0, 1)
FUNDO = np.where(_b > 0, np.minimum(1, _b * 4.2) ** .8 * (74 + 5 * np.sin(X / 7.3) + 4 * np.sin(X / 3.1 + 2)), 0)  # profundidade do ralado


# ------------------------------------------------------------ imagem base
def _base():
    im = t_derme(W, H, rng)
    n = ruido(W, H, 5, 3, rng)
    pap = (YY > BASE) & (YY < BASE + 26); im[pap & (n > .5)] = cor('#e08ba2')
    for _ in range(70):                                                   # feixes de colágeno
        x, y, L = rng.uniform(-10, W), rng.uniform(268, 366), rng.uniform(20, 55); f = rng.uniform(0, 6)
        q = [(x + L * u, y + 4 * math.sin(f + u * 5)) for u in np.linspace(0, 1, 9)]
        tubo(im, q, 1, '#a34873', '#f3bcc8', None)
    g = t_gordura(W, H, rng); m = YY > GORD; im[m] = g[m]; im[(YY > GORD) & (YY < GORD + 2)] = cor('#8d3f63')
    m = YY > PERI; im[m] = cor('#e8b85a'); im[m & (YY < PERI + 2)] = cor('#8a4a24'); im[m & (np.abs(YY - PERI - 5) < 1) & (XX % 7 < 5)] = cor('#fff0a8')
    o = t_osso(W, H, rng); m = YY > OSSO; im[m] = o[m]; im[m & (YY < OSSO + 2)] = cor('#9c7a50')
    e = t_esponja(W, H, rng); m = YY > ESP; im[m] = e[m]; im[m & (YY < ESP + 2)] = cor('#a88a5c')
    # suor, nervo
    for x0 in (30, 304):
        q = [(x0 + 4 * math.sin(y / 5), y) for y in np.arange(SUP[x0], 322, 2)]; tubo(im, q, 4, '#2f5f8a', '#7fc0dc', '#d5f3fa')
        for r in (11, 6): cv2.ellipse(im, (x0, 330), (r, r - 2), 0, 0, 360, cor('#2f5f8a').tolist(), 6); cv2.ellipse(im, (x0, 330), (r, r - 2), 0, 0, 360, cor('#7fc0dc').tolist(), 3)
    q = [(x, 352 + 6 * math.sin(x / 26)) for x in range(-5, W + 6, 5)]; tubo(im, q, 6, '#7a5a10', '#f0c93a', '#fff2a0')
    for x0 in (80, 222): tubo(im, [(x0 + 5 * math.sin(y / 11), y) for y in range(250, 354, 4)], 2, '#7a5a10', '#f0c93a', None)
    return im


VASO = lambda x: 300 + 9 * math.sin(x / 34)
ALCAS = [48, 90, 132, 174, 216, 258, 300]


def _vasos(im):
    for x0 in ALCAS:                                                      # alças de capilar até as papilas
        yt = max(BASE[x0], SUP[x0] + FUNDO[x0]) + 9
        q = [(x0 - 7, VASO(x0 - 7))] + [(x0 - 7 + 2 * math.sin(y / 6), y) for y in np.arange(290, yt + 6, -3)] + [(x0 - 3, yt), (x0 + 3, yt)] + [(x0 + 7 + 2 * math.sin(y / 6 + 2), y) for y in np.arange(yt + 6, 291, 3)] + [(x0 + 7, VASO(x0 + 7))]
        tubo(im, q, 5, '#5c0d2a', '#c9304c', '#ff8d92')
    q = [(x, VASO(x)) for x in range(-6, W + 7, 4)]
    tubo(im, q, 25, '#4a0a22', '#e0697e', None); tubo(im, q, 19, '#7a1230', '#7d1230', None)
    return im


BRUTO = _vasos(_base())
_cel, _bas, _cas = t_celulas(W, H, rng), t_basais(W, H, rng), t_casca(W, H, rng)
ESPB, ESPC = 14, 12                                                      # basal e camada de queratina
EPI = _cel.copy()


def _epi_final():
    im = BRUTO.copy(); e = (YY >= SUP) & (YY < BASE)
    im[e] = _cel[e]; m = e & (YY > BASE - ESPB); im[m] = _bas[m]; im[e & (YY > BASE - 2)] = cor('#ffd9ea')
    m = e & (YY < SUP + ESPC); im[m] = _cas[m]; im[e & (YY < SUP + 1.5)] = cor('#fff0cf')
    im[e & (np.abs(YY - SUP - ESPC) < 1)] = cor('#a8683f')
    for x0 in (30, 304):
        q = [(x0 + 4 * math.sin(y / 5), y) for y in np.arange(SUP[x0], BASE[x0] + 4, 2)]; tubo(im, q, 4, '#2f5f8a', '#7fc0dc', '#d5f3fa')
    return im


SA = _epi_final()
_ar = ['#0d1830', '#122242', '#182c54', '#203864']
AR = np.empty((H, W, 3), np.uint8)
for _y in range(H):
    f = min(2.99, max(0, (_y - 10) / 62)); k = int(f); AR[_y] = cor(_ar[k])
    if f - k > .7: AR[_y, (_y % 2)::2] = cor(_ar[k + 1])
CROSTA = t_pedras(W, H, rng, 9, 6, ['#7a3420', '#8f4327', '#5f2618', '#a65a34'], '#32110b')
PEDRA = t_pedras(W + 330, 170, rng, 30, 24, ['#5b5d6d', '#6b6d7c', '#4c4e5d', '#7d7f8d'], '#22232e')
_dente = 7 * np.abs(np.sin(np.arange(W + 330) / 11.0)) + 9 * np.abs(np.sin(np.arange(W + 330) / 29.0 + 1)) + 3 * np.sin(np.arange(W + 330) / 3.7)

# ------------------------------------------------------------ elenco
HEM = [[hemacia(a, s) for a in np.linspace(0, math.pi, 7)[:-1]] for s in (0, .33, .66, 1)]
PLAQ = [estrela(r, 5, .55, '#8a5a1c', '#fff6c4', '#f5d98a', '#d9a94e', giro=g) for r in (4, 5) for g in (0, .5, 1.1)]
def _neutro(g):
    s = estrela(11, 7, .84, '#4a5a9a', '#f4f6ff', '#cfd8f8', '#a3b2e2', giro=g)
    for a, b in ((-3, -3), (3, -2), (0, 4)): cv2.circle(s, (12 + a, 12 + b), 3, cor('#6a2f9a').tolist() + [255], -1); s[12 + b - 1, 12 + a - 1, :3] = cor('#b07be0')
    return s
NEU = [_neutro(g) for g in np.linspace(0, .9, 6)]
MAC = [estrela(17, 5, .74, '#7a3a10', '#ffd9a0', '#f2a860', '#cc7a38', '#7a3f8f', g, .07) for g in np.linspace(0, 1.25, 6)]
FIBR = [estrela(9, 2, .3, '#1f5a5a', '#c8fff0', '#6fd6c0', '#3aa393', '#1f6f74', g, 0, .8) for g in (0, .3, -.3)]
def _bact(g):
    s = sprite_forma(17, 17, lambda x, y: ((np.abs(x * math.cos(g) + y * math.sin(g)) < 3.6) & (np.abs(-x * math.sin(g) + y * math.cos(g)) < 3.4) | (np.hypot(np.abs(x * math.cos(g) + y * math.sin(g)) - 3.6, -x * math.sin(g) + y * math.cos(g)) < 3.4), np.where((y < -1)[..., None], cor('#d8ff8a'), cor('#6fce3a'))), '#1d5a1c')
    s[8, 6:8, :3] = cor('#103a12'); s[8, 10:12, :3] = cor('#103a12'); return s
BAC = [_bact(g) for g in np.linspace(-.7, .7, 5)]
SUJ = [estrela(r, 5, .8, '#1c1d28', '#a8aab8', '#6e7080', '#474958', giro=g) for r, g in ((3, 0), (4, 1), (5, .4))]

# posições fixas
def _celulas():
    q = []
    for y in np.arange(162, 262, 6.2):
        for x in np.arange(58, 274, 8.2):
            x2, y2 = x + rng.uniform(-2.7, 2.7) + (4 if int(y * 10) % 2 else 0), y + rng.uniform(-2.2, 2.2); i = int(np.clip(x2, 0, W - 1))
            if FUNDO[i] > 6 and y2 < SUP[i] + FUNDO[i] - 2: q.append((x2, y2, rng.integers(0, 6), rng.uniform(0, 1), min(ALCAS[1:6], key=lambda a: abs(a - x2))))
    return sorted(q, key=lambda c: -c[1])
CELS = _celulas()
PL = [(rng.uniform(72, 258), rng.uniform(0, 1) ** 1.5, rng.integers(0, 6), rng.uniform(0, 1)) for _ in range(95)]
FIOS = []
for _ in range(44):
    a, b = rng.uniform(62, 268), rng.uniform(-75, 75); xb = min(270, max(60, a + b))
    FIOS.append((a, rng.uniform(0, 1), xb, rng.uniform(0, 1), rng.uniform(-9, 9), rng.uniform(0, 1)))
BICHO = [(rng.uniform(85, 245), rng.uniform(.25, .95), rng.integers(0, 5), rng.uniform(0, 6)) for _ in range(13)]
SUJO = [(rng.uniform(75, 255), rng.uniform(.5, 1), rng.integers(0, 3)) for _ in range(17)]
LASCA = [(rng.uniform(70, 260), rng.uniform(-70, 110), rng.uniform(60, 150), rng.uniform(0, 1.3), cores('#f08fb0', '#f2c98c', '#b93d7a', '#c41a38')[k % 4], rng.integers(2, 5)) for k in range(90)]
COLA = [(rng.uniform(70, 235), rng.uniform(2, 38), rng.uniform(22, 50), rng.uniform(0, 1)) for _ in range(34)]

T_ARR, T_REC = 16.9, 19.3                                                # arranca a casca / recomeça


def estado(t):
    """tudo o que muda por coluna, no instante t."""
    rala = np.clip(linear(t, 3.65, 4.95) * 1.35 - (X - 60) / 210 * .35, 0, 1)      # rasga da esquerda para a direita
    gran = rampa(t, 21.0, 24.2)
    fundo0 = SUP + FUNDO * rala
    chao = np.where(rala * FUNDO > .5, np.maximum(fundo0, 0), BASE)
    # derme sobe de novo até a base da epiderme
    viva = BASE + np.where(FUNDO * rala > .5, np.maximum(chao - BASE, 0), 0) * (1 - gran)
    fr = rampa(t, 21.2, 24.6)                                             # pele nova vem dos lados
    dist = MEIA - np.abs(X - XC); av = np.clip((fr * (MEIA + 26) - dist) / 26, 0, 1)
    esp = np.where(FUNDO > .5, np.maximum(av * (BASE - SUP), np.clip(viva - fundo0, 0, None) * (fundo0 < BASE)), 0)
    novo = viva - esp
    s = rampa(t, 4.5, 6.6) if t < T_ARR + .75 else rampa(t, T_ARR + .85, T_REC)
    s -= .28 * (rampa(t, 7.8, 8.6) - rampa(t, 9.3, 10.4))
    seco = rampa(t, 12.4, 14.4) if t < T_ARR + .75 else rampa(t, 19.7, 20.9)
    cheio = np.where(FUNDO > .5, np.clip(FUNDO / 40, 0, 1), 0)
    altura = (FUNDO + 8 * cheio) * s
    topo = np.where(FUNDO * rala > .5, fundo0 - altura, SUP)
    topo = np.minimum(topo, novo) if s > .97 else topo
    return dict(rala=rala, viva=viva, novo=novo, esp=esp, topo=topo, s=s, seco=seco, gran=gran, fr=fr, fundo0=fundo0)


def tecido(t, e):
    im = AR.copy();
    cr = (FUNDO * e['rala'] > .5)[None]
    m = ~cr & (YY >= SUP); im[m] = SA[m]
    m = cr & (YY >= e['viva']); im[m] = BRUTO[m]
    b = cr & (np.abs(YY - e['viva']) < 1.5) & (e['esp'] < 2); im[b] = cor('#ff9aa8')
    if e['gran'] > 0:                                                      # tecido novo, mais rosado
        m = cr & (YY >= e['viva']) & (YY < e['fundo0'] + 6); im[m] = (im[m] * .6 + cor('#ff9db0') * .4).astype(np.uint8)
        for x, d, L, f in COLA:
            u = rampa(t, 21.3 + f * 2, 22.2 + f * 2); n = int(L * u)
            if n > 2:
                q = [(x + k, e['viva'][min(W - 1, int(x + k))] + 7 + d + 2 * math.sin(k / 5 + f * 9)) for k in range(0, n, 3)]
                if len(q) > 1: tubo(im, q, 1, '#b0567e', '#fff0dc', None)
    esp = e['esp']
    if esp.max() > 1:
        q = e['viva'] - YY; m = cr & (q > 0) & (q <= esp); yf = np.clip(BASE - q, 0, H - 1).astype(int); r = SA[yf, XX]
        cl = rampa(t, 21, 22) * (1 - rampa(t, 24.6, 28)); r = (r * (1 - .22 * cl) + cor('#ffb3c4') * .22 * cl).astype(np.uint8)
        im[m] = r[m]; im[m & (q > esp - 1.6)] = cor('#ffe9f0' if t > 21 else '#ff9aa8')
    return im


def enchimento(t, e):
    """camada solta com sangue, plaquetas, fibrina e casca (pode ser arrancada inteira)."""
    im = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), bool)
    cr = (FUNDO * e['rala'] > .5); topo, baixo, s, seco = e['topo'], e['novo'], e['s'], e['seco']
    dentro = cr[None] & (YY >= topo) & (YY < baixo)
    if not dentro.any(): return im, al
    al |= dentro; im[dentro] = cor('#7d0f28') if seco < .5 else cor('#54160f');
    seg = t > T_ARR + .75; ini = T_ARR + .85 if seg else 4.5; dur = T_REC - T_ARR - .85 if seg else 2.1
    n = len(CELS); hs = HEM[min(3, int(seco * 3.99))]
    for k, (x, y, g, f, fonte) in enumerate(CELS):
        i = int(min(W - 1, max(0, x)))
        if y > baixo[i] + 1 or y < topo[i] + 1: continue
        chega = ini + dur * (k / n) * .62; u = rampa(t, chega, chega + .7)
        if u <= 0: continue
        fy = e['fundo0'][fonte]; X1, Y1 = mistura(fonte, x, u), mistura(fy, y, u ** .7)
        mexe = (1 - seco) * (1 - rampa(t, 10.5, 12.5) * .8)
        X1 += math.sin(t * 2.3 + f * 20) * 1.3 * mexe; Y1 += math.cos(t * 1.9 + f * 31) * 1.1 * mexe
        colar(im, hs[g], X1, Y1)
    # plaquetas
    p0 = 19.2 if seg else 9.3; ve = 2.6 if seg else 1.
    for x, h, g, f in PL:
        u = rampa(t, p0 + f * .9 / ve, p0 + (f * .9 + .7) / ve)
        if u <= 0 or seco > .85: continue
        i = int(x); yb = baixo[i] - 4 - h * max(0, baixo[i] - topo[i] - 10)
        if yb < topo[i]: continue
        colar(im, PLAQ[g], x + (1 - u) * (f - .5) * 80, yb + (1 - u) * (topo[i] - yb - 12))
    # fibrina
    q0 = 19.5 if seg else 10.9; ve = 2.2 if seg else 1.
    for x1, h1, x2, h2, c, f in FIOS:
        u = rampa(t, q0 + f * 1.3 / ve, q0 + (f * 1.3 + .6) / ve)
        if u <= 0: continue
        a, b = int(x1), int(x2); y1, y2 = mistura(topo[a] + 3, baixo[a] - 2, h1), mistura(topo[b] + 3, baixo[b] - 2, h2)
        if baixo[a] - topo[a] < 8 or baixo[b] - topo[b] < 8: continue
        q = [(mistura(x1, x2, w * u), mistura(y1, y2, w * u) + c * math.sin(w * u * math.pi)) for w in np.linspace(0, 1, 7)]
        tubo(im, q, 1, '#7c1c2c' if seco < .6 else '#3a1710', '#ffeeb8' if seco < .6 else '#c98d58', None)
    # casca
    if seco > .02:
        g = seco * 27; m = dentro & (YY < topo + g); im[m] = CROSTA[m]; im[m & (YY < topo + 2)] = cor('#d08a58'); im[m & (YY > topo + g - 2)] = cor('#2a0c08')
    im[dentro & (YY < topo + 1.2) & (seco < .3)] = cor('#ff7f8c')
    al &= True
    # nada de sprites fora do volume (deixa 3 px de folga em cima)
    lim = cr[None] & (YY >= topo - 3) & (YY < baixo); novo = im.any(2) & lim; im[~novo] = 0
    return im, novo


def sobre(im, cam_im, al):
    im[al] = cam_im[al]


def girar(c, al, ang, px, py, dx, dy):
    M = cv2.getRotationMatrix2D((px, py), ang, 1); M[:, 2] += (dx, dy)
    return cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_NEAREST), cv2.warpAffine(al.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0


def _dedo():
    w, h = 210, 330; im = np.zeros((h, w, 3), np.uint8)
    pele = ['#5e2c22', '#84422e', '#a75c3c', '#c67b50', '#dd9a6a', '#f0b988']
    m, l, _ = volume(w, h, [(52, 286, 23, 80, 232, 28), (80, 232, 28, 150, 60, 34), (150, 60, 34, 190, -60, 40)], 5); pintar(im, m, l, pele, [.17, .36, .56, .76, .925], '#3a1712'); al = m.copy()
    for a in ((66, 222, 82, 228), (68, 215, 85, 221), (72, 208, 88, 215)): cv2.line(im, a[:2], a[2:], cor('#84422e').tolist(), 1)
    u, l, _ = volume(w, h, [(20, 310, 7, 44, 266, 15)], 3)
    pintar(im, u, l, ['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], [.4, .62, .85], '#6b2a34'); al |= u
    yy, xx = np.mgrid[0:h, 0:w]; p = u & (yy - xx * .45 > 294); im[p] = cor('#fff8ea'); im[p & (yy > 313)] = cor('#a09080')
    return im, al
DED, DEDA = _dedo()


def por(im, s, al, x, y):
    h, w = al.shape; x, y = int(round(x)), int(round(y)); a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a < c and b < d: m = al[b - y:d - y, a - x:c - x]; im[b:d, a:c][m] = s[b - y:d - y, a - x:c - x][m]


def mundo(t):
    e = estado(t); im = tecido(t, e)
    # hemácias correndo no vaso
    for k in range(34):
        x = (k * 10.6 + t * 46 + 3 * math.sin(k * 7)) % (W + 20) - 10; colar(im, HEM[0][(k * 5) % 6], x, VASO(x) + 5.5 * math.sin(k * 2.4 + t * .8))
    c, al = enchimento(t, e)
    if T_ARR - .4 < t < T_ARR + .75:                                       # a unha arranca a casca
        u = rampa(t, T_ARR, T_ARR + .55); v = rampa(t, T_ARR + .42, T_ARR + .75)
        c, al = girar(c, al, 24 * u + 20 * v, 62, 186, 40 * v, -190 * v)
    if t > 25:
        u = linear(t, 25.05, 25.95); c, al = girar(c, al, -30 * u, 165, 176, 70 * u, -60 * math.sin(u * 2.6) + 10 * u - 90 * u * u)
        if t > 25.95: al[:] = False
    sobre(im, c, al)
    lav = linear(t, 7.7, 9.1)
    # sujeira e bactérias
    if t > 4.6:
        for k, (x, h, g) in enumerate(SUJO):
            i = int(x); y = e['fundo0'][i] - 3 - (1 - h) * FUNDO[i] * .6; u = rampa(lav, .1 + k * .035, .4 + k * .035) if k else rampa(lav, .5, .9)
            a = linear(t, 4.6 + k * .04, 4.9 + k * .04)
            if a > 0 and u < 1 and e['rala'][i] > .9: colar(im, SUJ[g], x + 190 * u * u, mistura(y, SUP[i] - 13, rampa(u, 0, .5)) - (1 - a) * 40)
        for k, (x, h, g, f) in enumerate(BICHO):
            i = int(x); n = 5.5 + k * .11
            if t < n or e['rala'][i] < .9: continue
            y = e['fundo0'][i] - 5 - (1 - h) * FUNDO[i]; x1 = x + 4 * math.sin(t * 2 + f); y += 3 * math.cos(t * 2.6 + f)
            if k == 0:                                                      # estas duas sobram para os glóbulos brancos
                if t > 14.6: continue
                x1, y = 118 + 3 * math.sin(t * 3), 262 + 2 * math.cos(t * 4)
            elif k == 1:
                if t > 15.5: continue
                x1, y = 214 + 3 * math.sin(t * 3 + 1), 266 + 2 * math.cos(t * 4)
            else:
                u = rampa(lav, k * .045, k * .045 + .35)
                if u >= 1: continue
                x1 += 210 * u * u; y = mistura(y, SUP[i] - 14 + 3 * math.sin(t * 9 + k), rampa(u, 0, .5))
            for s2 in (-1, 1):
                for j in range(5):
                    a, b = int(x1 + s2 * (8 + j)), int(y + 2 * math.sin(j * 1.4 + t * 16 + k));
                    if 0 <= a < W and 0 <= b < H: im[b, a] = cor('#a8e860')
            colar(im, BAC[(g + int(t * 6)) % 5], x1, y)
    # água e sabão
    if 7.6 < t < 9.5:
        a, b = -40 + 420 * linear(t, 7.6, 8.05), -40 + 420 * linear(t, 9.0, 9.5)
        sup = SUP - 30 + 6 * np.sin(X / 17 - t * 11) + 3 * np.sin(X / 6 - t * 17); fim = np.where(FUNDO > .5, e['topo'] + 3, SUP)
        m = (YY > sup) & (YY < fim) & (XX < a + 8 * np.sin(YY / 6)) & (XX > b + 8 * np.sin(YY / 5)); im[m] = (im[m] * .38 + cor('#49b6ee') * .62).astype(np.uint8)
        im[m & (YY < sup + 3)] = cor('#e9fbff'); im[m & ((YY - sup).astype(int) % 11 == 6) & (((XX - t * 260).astype(int) + YY * 3) % 46 < 20)] = cor('#b5e9ff')
        for k in range(46):
            x = (k * 37 + t * (120 + k % 5 * 30)) % 380 - 30; y = SUP[int(np.clip(x, 0, W - 1))] - 12 - (k * 13) % 36 + 4 * math.sin(t * 7 + k); r = 2 + k % 5
            if b < x < a: cv2.circle(im, (int(x), int(y)), r, cor('#ffffff').tolist(), 1); im[max(0, int(y) - r // 2), int(np.clip(x - r // 2, 0, W - 1))] = 255
    # glóbulos brancos e fibroblastos
    if 12.7 < t < 21.5:
        for k in range(8):
            x0 = 62 + k * 29; d = 12.8 + k * .16; u = rampa(t, d, d + 1.5); sai = rampa(t, 20.3, 21.4)
            x1, y1 = x0 + 5 * math.sin(k * 3) + 4 * math.sin(t * 1.3 + k), 268 + 8 * math.sin(k * 2.1)
            if k == 2: x1, y1 = mistura(x1, 118, rampa(t, 13.9, 14.6)), mistura(y1, 262, rampa(t, 13.9, 14.6))
            if u > 0 and sai < 1: colar(im, NEU[int(t * 7 + k) % 6], x0 * (1 - u) + x1 * u, mistura(VASO(x0), y1, u) + sai * 34)
        for k, (x0, x1, y1) in enumerate(((60, 88, 282), (270, 214, 270), (150, 160, 284))):
            u = rampa(t, 13.6 + k * .2, 15.5 + k * .2); sai = rampa(t, 20.3, 21.4)
            if u > 0 and sai < 1: colar(im, MAC[int(t * 5 + k * 2) % 6], mistura(x0, x1, u) + 2 * math.sin(t * 2 + k), mistura(VASO(x0), y1, u) + sai * 30)
    if 20.8 < t < 25.6:
        for k in range(7):
            u = rampa(t, 20.8 + k * .1, 21.8 + k * .1) * (1 - rampa(t, 24.8, 25.6))
            if u > 0: colar(im, FIBR[k % 3], 72 + k * 31 + 7 * math.sin(t * 1.1 + k * 2), 274 - 6 * math.sin(k * 1.7) + (1 - u) * 8)
    # asfalto raspando
    if 3.0 < t < 5.6:
        desce = rampa(t, 3.05, 3.65); cava = linear(t, 3.65, 4.95); sobe = rampa(t, 5.0, 5.5); desl = int(linear(t, 3.4, 5.1) * 300)
        fundo_p = 172 - 170 * (1 - desce) + 40 * cava - 215 * sobe; dt = _dente[X + 300 - desl]
        borda = fundo_p + dt; borda = np.minimum(borda, np.where(FUNDO * e['rala'] > .5, e['fundo0'] + 1, SUP + 3)) if cava > 0 else borda
        yt = (YY - fundo_p + 135).astype(int); m = (YY < borda) & (yt >= 0); im[m] = PEDRA[np.clip(yt, 0, 169), XX + 300 - desl][m]
        im[m & (YY > borda - 2)] = cor('#1a1b25')
        if 0 < cava < 1 or t < 5.8:
            for x, vx, vy, f, c2, r in LASCA:
                u = t - 3.7 - f
                if 0 < u < .75: a, b = int(x + (vx + 60) * u), int(SUP[int(x)] + 8 - vy * u + 230 * u * u); cv2.rectangle(im, (a, b), (a + int(r), b + int(r) - 1), c2.tolist(), -1)
    # dedo com a unha
    if 15.9 < t < 18.0:
        x, y = chaves(t, [(15.9, (300, -210)), (16.6, (246, 26)), (T_ARR, (241, 32)), (T_ARR + .55, (232, -56)), (T_ARR + .8, (275, -240))]); por(im, DED, DEDA, x, y - 160)
    # gotas quando arranca
    if T_ARR + .2 < t < T_ARR + 1.5:
        for x, vx, vy, f, c2, r in LASCA[:44]:
            u = t - T_ARR - .3 - f * .3
            if 0 < u < .8: a, b = int(x + vx * .7 * u), int(230 - vy * 1.3 * u + 260 * u * u); cv2.rectangle(im, (a, b), (a + int(r), b + int(r)), cor('#d81f3c').tolist(), -1)
    return im, e


CAM = [(2.2, (165, 262, 1.22)), (3.0, (165, 262, 1.0)), (3.6, (150, 236, 1.18)), (4.9, (180, 236, 1.3)), (5.6, (165, 262, 1.02)), (7.4, (165, 246, 1.22)), (8.2, (165, 240, 1.05)),
       (9.3, (165, 240, 1.25)), (10.9, (150, 236, 1.6)), (12.6, (175, 236, 1.6)), (13.6, (165, 262, 1.0)), (15.7, (165, 268, 1.14)), (16.5, (195, 236, 1.0)), (17.7, (195, 236, 1.0)), (18.3, (165, 240, 1.0)), (19.3, (165, 240, 1.3)),
       (20.8, (165, 240, 1.15)), (22.5, (165, 246, 1.28)), (24.6, (165, 250, 1.1)), (26.2, (165, 262, 1.0))]


def tela(t):
    volta = 2.2 <= t < 2.95; tw = mistura(6.4, 3.0, rampa(t, 2.35, 2.95)) if volta else t
    im, e = mundo(tw); cx, cy, z = chaves(t, CAM); o = (0, 0)
    if 3.65 < t < 5.0: o = (round(math.sin(t * 83) * 2), round(math.cos(t * 97) * 2))
    if T_ARR < t < T_ARR + .6: o = (round(math.sin(t * 90) * 3), round(math.cos(t * 70) * 3))
    cam = (min(max(cx, SW / 2 / z), W - SW / 2 / z), cy, z); q = camera(im, *cam, *o)
    if volta:                                                               # chiado de fita
        r = np.random.default_rng(int(t * 30));
        for _ in range(7): y = int(r.integers(0, 950)); hh = int(r.integers(4, 26)); q[y:y + hh] = np.roll(q[y:y + hh], int(r.integers(-60, 60)), 1)
        for _ in range(5): y = int(r.integers(0, 956)); q[y:y + 2, ::int(r.integers(2, 5))] = 235
        relogio(q, '<<', 'VOLTANDO')
    elif t < 5.2: relogio(q, '>', 'CÂMERA LENTA')
    elif t < 7.6: relogio(q, '>>', 'MINUTOS')
    elif t < 9.4: relogio(q, '>', 'LAVANDO')
    elif t < 10.9: relogio(q, '>>', 'MINUTOS')
    elif t < 13: relogio(q, '>>', 'HORAS')
    elif t < 15.9: relogio(q, '>>', 'DIAS')
    elif t < 19.2: relogio(q, '>', 'DIA 4')
    elif t < 21: relogio(q, '>>', 'COMEÇA TUDO DE NOVO')
    else: relogio(q, '>>', 'SEMANAS')
    E = lambda *a: etiqueta(q, cam, t, *a)
    f0 = e['fundo0']
    E(2.96, 3.95, 'EPIDERME', 'SUA BARREIRA', 20, 372, 110, 205)
    E(4.0, 5.15, 'ASFALTO', 'ARRANCA A PELE', 20, 372, 120, 190)
    E(5.55, 7.5, 'HEMÁCIAS', 'O SANGUE SOBE', 20, 86, 110, 200)
    E(6.1, 7.55, 'BACTÉRIAS', 'ENTRAM NA FERIDA', 128, 372, 214, 262)
    E(7.85, 9.35, 'ÁGUA E SABÃO', 'LEVAM A SUJEIRA', 20, 78, 150, 160)
    E(9.55, 10.95, 'PLAQUETAS', 'TAMPAM O BURACO', 20, 372, 140, f0[140] - 6)
    E(11.15, 12.95, 'FIBRINA', 'REDE QUE SEGURA', 20, 78, 170, 205)
    E(13.1, 14.5, 'CASCA', 'CURATIVO NATURAL', 20, 86, 130, 180)
    E(13.7, 15.0, 'NEUTRÓFILOS', 'COMEM BACTÉRIAS', 20, 372, 118, 266)
    E(14.7, 15.95, 'MACRÓFAGOS', 'FAZEM A FAXINA', 138, 86, 214, 270)
    E(18.05, 19.6, 'SANGRA DE NOVO', 'A CURA ATRASA', 20, 86, 165, 240)
    E(21.3, 22.8, 'PELE NOVA', 'FECHA PELOS LADOS', 20, 372, 82, 226)
    E(22.85, 24.5, 'COLÁGENO', 'REFORÇA POR BAIXO', 128, 372, 190, 262)
    E(24.7, 25.9, 'PELE FECHADA', 'A CASCA CAI SOZINHA', 20, 372, 165, 200)
    if 16.45 < t < 18.0 and (t > 16.8 or int(t * 14) % 2):
        s = 'NÃO ARRANQUE!'; w = largura(s, 16); a = q[644:728, 12:528]; a[:] = (a * .22 + np.array([40, 4, 10]) * .78).astype(np.uint8); texto(q, (SW - w) / 2, 330, s, '#ff4a4a', 16)
        for a, b, c2, d in ((-13, -13, 13, 13), (-13, 13, 13, -13)): risco(q, 135 + a, 298 + b, 135 + c2, 298 + d, '#ff4a4a', 5)
    if T_ARR + .04 < t < T_ARR + .11: q[:] = 255 - q // 3
    return q
