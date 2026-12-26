"""#5 Espinha: o poro entope, a bactéria faz festa, o pus sobe. Virada: NÃO ESPREMA!"""
from base import *

NOME, LESAO, DEPOIS = 'Espinha', 'ESPINHA', 'DIAS DEPOIS'
rng = np.random.default_rng(55)
EX, EY = 166, 342                                                            # espinha na bochecha


# ------------------------------------------------------------ fora: banheiro, rosto de perfil
def _banheiro():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#ffd9e4')
    for j, y in enumerate(range(0, FH, 30)):
        for x in range(-15 * (j % 2), FW, 30): ret(im, x + 1, y + 1, 28, 28, ['#ffc9da', '#ffd3e0', '#ffbfd3'][int(rng.integers(0, 3))], '#fff0f5', '#e89ab4')
    ret(im, 196, 60, 104, 190, '#f4f7ff', '#ffffff', '#a9b4d0'); ret(im, 204, 68, 96, 174, '#a5e0ec')
    for k in range(-60, 170, 34): cv2.line(im, (204 + k, 242), (204 + k + 174, 68), cor('#c8f2f8').tolist(), 7)
    im[60:250, :196] = im[60:250, :196]
    ret(im, 210, 300, 90, 8, '#ffffff', '#ffffff', '#b8c0d8')
    for x, w, h, c, c2, c3 in ((222, 20, 46, '#4aa3c7', '#9fe0f4', '#27607f'), (250, 14, 34, '#f2b33d', '#ffe08a', '#a86a1a'), (272, 22, 56, '#7dbb5b', '#c0ec98', '#44762c')): ret(im, x, 300 - h, w, h, c, c2, c3); ret(im, x + 3, 294 - h, w - 6, 7, '#ffffff', None, '#b8c0d8'); ret(im, x + 3, 300 - h // 2, w - 6, 8, '#ffffff')
    return im
BANHO = _banheiro()
PERF = [(150, 90), (186, 104), (204, 130), (212, 160), (211, 182), (214, 192), (227, 216), (238, 236), (234, 246), (220, 250), (221, 258), (229, 266), (227, 274), (219, 277), (226, 285), (223, 296), (212, 303), (214, 318), (206, 338), (184, 352), (156, 354), (140, 366), (138, 400), (148, 470), (20, 470), (30, 390), (24, 330), (6, 280), (0, 220), (8, 160), (40, 110), (90, 88)]


def _rosto(b, dor_):
    """perfil clareado, aproximado: sardas, cabelo preso ruivo. b = tamanho da espinha."""
    im, al = vazio(FW, FH + 60); pele = PELES['clara']; esc = [(150 + (x - 150) * 1.16, 262 + (y - 262) * 1.16) for x, y in PERF]; r = np.random.default_rng(2)
    m, l = forma(im, al, esc, *pele, 52, 2.2, extra=(ruido(FW, FH + 60, 1.2, 1.2, r) - .5) * .1 + .3 * np.clip((np.mgrid[0:FH + 60, 0:FW][1] - 140) / 80., 0, 1)); Y, Xx = np.mgrid[0:FH + 60, 0:FW]; p = pele[0]
    pintura(im, m & (np.hypot((Xx - 176) / 30, (Y - 292) / 22) < 1), '#f58a8a', np.clip(1 - np.hypot((Xx - 176) / 30, (Y - 292) / 22), 0, 1) * .5)
    c = np.zeros(m.shape, np.uint8); cv2.fillPoly(c, [np.round(curva([(176, 40), (184, 84), (166, 120), (146, 156), (134, 210), (118, 226), (104, 240), (92, 296), (60, 330), (10, 340), (-40, 300), (-40, 20)])).astype(np.int32)], 1); c = c > 0
    n = ruido(FW, FH + 60, 3.2, 1.2, r); q = np.clip(l + (n - .5) * .7, 0, 1); im[c] = cores('#5a1c10', '#8a3018', '#b84a20', '#e07030')[np.digitize(q, [.35, .6, .85])][c]; al |= c
    e = c & (cv2.erode(c.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[e] = cor('#3a100a'); carne(im, al, [(20, 60, 34, 6, 90, 30)], k=5, tons=['#5a1c10', '#8a3018', '#b84a20', '#e07030'], borda='#3a100a'); carne(im, al, [(40, 88, 9, 52, 104, 9)], k=3, tons=['#1a6a7a', '#27a3a3', '#58d9cd'], borda='#0b3a4a')
    carne(im, al, [(108, 254, 19, 102, 284, 12)], 'clara', 4); cv2.ellipse(im, (109, 256), (10, 13), -10, 150, 400, cor(p[1]).tolist(), 2); cv2.ellipse(im, (108, 264), (4, 9), 0, 0, 360, cor(p[0]).tolist(), -1); cv2.circle(im, (103, 298), 4, cor('#f2b33d').tolist(), -1); cv2.circle(im, (102, 297), 2, cor('#fff0b0').tolist(), -1)
    for k in range(17): x, y = int(r.uniform(168, 214)), int(r.uniform(246, 278)); m[y, x] and cv2.circle(im, (x, y), 1, cor(p[2]).tolist(), -1)
    s = 6 if dor_ else 0; cv2.polylines(im, [np.array([(178, 176 + s // 2), (190, 168 + s // 2), (206, 168 + s), (214, 174 + s)], np.int32)], False, cor('#8a3018').tolist(), 5)
    if dor_:
        for a, b2 in (((184, 192), (206, 200)), ((206, 200), (186, 208))): cv2.line(im, a, b2, cor('#3a100a').tolist(), 3)
        cv2.fillPoly(im, [np.array([(236, 280), (206, 280), (204, 290), (232, 294)], np.int32)], cor('#fff8ea').tolist()); cv2.polylines(im, [np.array([(236, 280), (206, 280), (204, 290), (232, 294)], np.int32)], True, cor('#7a2a2a').tolist(), 2); cv2.line(im, (206, 286), (232, 287), cor('#7a2a2a').tolist(), 1)
    else:
        cv2.fillPoly(im, [np.array([(182, 200), (192, 189), (209, 189), (211, 201), (198, 207)], np.int32)], (255, 250, 240)); cv2.ellipse(im, (204, 198), (5, 8), 0, 0, 360, cor('#2f8a4a').tolist(), -1); cv2.ellipse(im, (205, 198), (2, 4), 0, 0, 360, cor('#10281a').tolist(), -1); im[194:196, 202:204] = 255
        cv2.polylines(im, [np.array([(178, 199), (191, 187), (212, 187)], np.int32)], False, cor('#3a100a').tolist(), 3); cv2.line(im, (212, 187), (218, 182), cor('#3a100a').tolist(), 2); cv2.polylines(im, [np.array([(236, 280), (214, 280), (202, 274)], np.int32)], False, cor('#a8404a').tolist(), 2)
    cv2.ellipse(im, (236, 244), (5, 2), -20, 0, 360, cor(p[0]).tolist(), -1); cv2.ellipse(im, (226, 236), (10, 11), 0, 70, 200, cor(p[1]).tolist(), 1)
    carne(im, al, [(40, 520, 48, 190, 520, 44)], k=5, tons=['#2c2a5a', '#46438c', '#6a66b8', '#948fe0'], borda='#16143a')
    if b > 0:
        q = np.hypot(Xx - EX, Y - EY + 40); pintura(im, m & (q < 44), '#e8303f', np.clip(1.1 - q / 44, 0, 1) * .75 * b); r2 = 5 + 13 * b; carne(im, al, [(EX, EY - 40, r2, EX, EY - 41, r2)], k=2, tons=['#a8202f', '#cf3a44', '#ec6a66', '#ff9c8c'], borda='#8a1a28')
        if b > .45: u = (b - .45) / .55; carne(im, al, [(EX - 1, EY - 43, 2 + 6 * u, EX - 1, EY - 43, 2 + 6 * u)], k=1.5, tons=['#e0b860', '#f6dc90', '#fff4c8', '#ffffff'], borda='#c98a3a')
    return im, al
_m = {}
def rosto(b, d):
    k = (int(round(b * 8)), d)
    if k not in _m: _m[k] = _rosto(k[0] / 8, d)
    return _m[k]


def _mao():
    im, al = vazio(230, 200)                                                 # indicador sujo de gordura apontando para a esquerda
    for y, x in ((132, 96), (158, 104)): carne(im, al, [(260, y + 18, 24, x + 30, y, 20), (x + 30, y, 20, x + 46, y + 8, 18)], 'clara', 4)
    carne(im, al, [(260, 120, 34, 140, 100, 23), (140, 100, 23, 34, 72, 17)], 'clara', 5); carne(im, al, [(24, 62, 5, 48, 60, 8)], k=2, tons=['#7a1f5a', '#b03a86', '#e066b4', '#ffa8dc'], borda='#4a1038')
    for x, y in ((30, 82), (44, 88), (38, 76), (56, 86), (24, 74)): cv2.ellipse(im, (x, y), (4, 2), 20, 0, 360, cor('#8a7a3a').tolist(), -1); im[y - 1, x - 1] = cor('#e8dc90')
    return im, al
MAO = _mao()
def mao(te): return chaves(te, [(-4, (330, 330)), (-2.0, (330, 330)), (-.9, (196, 250)), (0, (176, 246)), (.28, (150, 240)), (.55, (150, 240)), (1.0, (330, 300))])


def cena(te):
    im = BANHO.copy(); b = rampa(te, .75, 1.9) if te > 0 else .5 * (1 - rampa(te, -3.4, -2.1)) if te < -2.1 else 0
    c = rosto(b, .28 < te < 1.6); cutuca = 5 * math.exp(-(te - .3) * 5) * cos((te - .3) * 30) if te > .3 else 0
    por(im, c, -cutuca, -40 + 40 - 0 + 0)
    x, y = mao(te); por(im, MAO, x, y)
    if x < 320:                                                              # germes verdes no dedo
        for k in range(5): colar(im, BAC[(k + int(te * 8)) % 5], x + 26 + 13 * k + 3 * sen(te * 9 + k), y + 74 + 9 * sen(k * 2.6 + te * 7))
    if te > .75 and te < 2.4:
        for k in range(4): g = te * 5 + k * 1.57; R = 34 + 10 * sen(te * 12); cv2.line(im, (int(EX + cos(g) * R), int(EY - 40 + sen(g) * R)), (int(EX + cos(g) * (R + 8)), int(EY - 40 + sen(g) * (R + 8))), cor('#ff4a5a').tolist(), 2) if b < .95 else None
    impacto(im, te, .28, EX + 8, EY - 40, 34, 11); return im


CAM_FORA = [(-4, (168, 296, 2.2)), (-2.8, (166, 296, 1.9)), (-1.7, (158, 256, 1.0)), (.7, (158, 256, 1.0)), (1.5, (166, 298, 1.8)), (2.4, (166, 302, 2.6))]
ALVO = (EX, EY - 41); BATE = (.3, 3); GRITO = (.36, 1.05, 'CUTUCOU!', 30, 92, '#ffe066'); MIRA = 50

# ------------------------------------------------------------ dentro
T = Tecido(21, casca=11, epi=50, derme=150, gord=60, fundo='musculo', suor=(18, 316), vaso=182, nervo=212); XC, YP = 165, 330     # poro
CEL = monte(rng, 90, 240, 210, 420, 9, 7); SEBO = [(rng.uniform(-1, 1), rng.uniform(0, 1), int(rng.integers(2, 5)), rng.uniform(0, 1)) for _ in range(46)]
BICHO = [(rng.uniform(-.8, .8), rng.uniform(-.8, .9), rng.uniform(0, 6)) for _ in range(20)]
ACNE = [bacteria(g, '#ffd0a0', '#f07a3a', '#7a2a10') for g in np.linspace(-.7, .7, 5)]; MORTO = [tinge(s, '#e8d890', .6) for s in NEU]
def _poro():
    im = T.im.copy()
    for lado in (-1, 1):                                                     # glândulas de sebo
        for k in range(9):
            a, b = [(26, 4), (40, -6), (40, 14), (56, 0), (54, 20), (30, 24), (68, 10), (44, 30), (62, -14)][k]; x, y = XC + lado * a, YP + b
            cv2.circle(im, (x, y), 13, cor('#8a5a1c').tolist(), -1); cv2.circle(im, (x, y), 11, cor('#f0c050').tolist(), -1); cv2.circle(im, (x - 3, y - 4), 6, cor('#ffe490').tolist(), -1); cv2.circle(im, (x + 2, y + 2), 3, cor('#a8702a').tolist(), -1)
    cv2.ellipse(im, (XC, 428), (17, 21), 0, 0, 360, cor('#7a2f52').tolist(), -1); cv2.ellipse(im, (XC, 428), (14, 18), 0, 0, 360, cor('#f0b0c0').tolist(), -1); cv2.ellipse(im, (XC, 432), (8, 10), 0, 0, 360, cor('#3a1f1c').tolist(), -1)
    return im
BASEP = _poro()


def meia(t):
    """meia largura do canal por linha: abre em bolsa quando inflama."""
    r = float(chaves(t, [(3, 0), (5.2, 0), (7.4, 14), (9.4, 34), (11.4, 46), (12.2, 28), (12.6, 40), (15, 46), (17.4, 30), (20.5, 10), (23, 0)])); yc = 300
    base_ = 9 + 7 * np.exp(-((YY[:, 0] - T.sup[XC]) / 11.) ** 2); y = YY[:, 0]; w = base_ + r * np.exp(-np.abs((y - yc) / (44 + r * .3)) ** 2.6); w[y > 424] = 0; return w, r


def mundo(t):
    w, r = meia(t); alto = float(chaves(t, [(5.0, 0), (7.4, 10), (9.4, 32), (11.4, 46), (12.05, 50), (12.4, 18), (13.4, 34), (15.4, 34), (18, 20), (21, 6), (23, 0)])); h = alto * np.exp(-np.abs((X - XC) / 66.) ** 2.6)
    ap = 30 * rampa(t, 11.75, 12.1) * (1 - rampa(t, 12.4, 12.8)); d = ap * (np.exp(-((X - XC - 74) / 26.) ** 2) + np.exp(-((X - XC + 74) / 26.) ** 2)); topo = T.sup - h + d
    M = Mapa(BASEP, [T.sup, T.epi, 380, T.gord], [topo, T.epi - h * .8 + d * .8, 380 + d * .2, T.gord]); im = M.im; corrente(im, t, M, T.vy, vel=46 + 26 * (8 < t < 17))
    verm = rampa(t, 7.4, 10.5) * (1 - rampa(t, 17.5, 23)); q = np.hypot((XX - XC) / 112., (YY - 300) / 130.); pintura(im, (YY >= topo), '#ff2f45', np.clip(1.1 - q, 0, 1) * .55 * verm)
    dor(im, t, 9.6, 13.4, M, T.ny, XC)
    yt = lambda y: M.y(XC, y); dentro = (np.abs(XX - XC + 1.5 * np.sin(YY / 8)) < w[:, None]) & (YY >= topo)
    b = cv2.dilate(dentro.astype(np.uint8), np.ones((3, 5), np.uint8)) > 0; im[b & (YY > topo)] = cor('#a83f73')
    limpo = rampa(t, 21.0, 23.6); im[dentro] = cor('#4a1636') if t < 5 or t > 22 else cor('#d8a040'); c = im.copy()
    if 3.0 < t < 23:                                                         # sebo subindo
        cheio = linear(t, 3.3, 5.8) * (1 - limpo); m = dentro & (YY > 424 - 230 * cheio); c[m] = cor('#e8b84a')
        for x, f, s, g in SEBO:
            u = (f + t * .16) % 1; y = 424 - (424 - topo[XC]) * u * min(1, cheio + .05); ww = w[int(min(H - 1, max(0, y)))]; cv2.circle(c, (int(XC + x * ww * .8), int(y)), s + 1, cor('#a8702a').tolist(), -1); cv2.circle(c, (int(XC + x * ww * .8), int(y)), s, cor('#ffe490').tolist(), -1)
        for lado in (-1, 1):
            for k in range(5):
                u = (t * .8 + k / 5) % 1
                if t < 11: cv2.circle(im, (int(XC + lado * (54 * (1 - u) + 8)), int(YP + 4 - 10 * u)), 3, cor('#fff4b8').tolist(), -1)
    pus = rampa(t, 9.0, 11.2) * (1 - rampa(t, 18.5, 21))
    if pus > 0:                                                              # pus: neutrófilos mortos
        m = dentro & (YY < 392) & (YY > topo + 6); f = c.copy(); encher(f, t, m & (YY < topo[XC] + 200 * pus), CEL, [s for s in MORTO], 1, .8, '#e6d488'); c[m] = f[m]
    im[dentro] = c[dentro]
    if t < 26:                                                               # pelo
        q = [(XC + 1.5 * sen(y / 24), yt(y) if y < 380 else y) for y in np.arange(T.sup[XC] - (26 if t < 6 or t > 20 else 26 - 14 * rampa(t, 6, 8)), 430, 5)]; tubo(im, q, 4, '#2a1008', '#8a4a20', '#d89050')
    tampa = rampa(t, 5.2, 6.6) * (1 - rampa(t, 20.4, 21.6))                   # tampão de pele morta
    if tampa > 0:
        e = 15 + (10 if t > 9.5 else 0); m = ((XX - XC) / ((e + 6) * tampa)) ** 2 + ((YY - topo - 5) / (12. * tampa)) ** 2 < 1; im[m] = T.im[np.clip(YY - topo + T.sup + 2, 0, H - 1).astype(int), XX][m]; pintura(im, m, '#6a4a2a' if t < 9.5 else '#fff2c0', .5 if t < 9.5 else .8); k = m.astype(np.uint8); im[m & (cv2.erode(k, np.ones((3, 3), np.uint8)) == 0)] = cor('#a8683f' if t < 9.5 else '#d8a848')
    for k, (x, y, f) in enumerate(BICHO):                                    # C. acnes se multiplicam
        a = 6.6 + k * .14; fim = (10.2 + k * .12) if k % 3 else 17.4 + k * .08; yy = 306 + y * 46; ww = w[int(yy)] - 6; ator(im, t, ACNE, [(a, (XC + x * 6, yy + 10)), (a + .5, (XC + x * max(4, ww), yy)), (fim, (XC + x * max(4, ww), yy))], 8, f)
    for k in range(9):                                                       # neutrófilos entram na bolsa
        x = 60 + k * 26; a = 8.6 + k * .13; ator(im, t, NEU, [(a, (x, T.vy(x))), (a + 1.2, (XC + (x - XC) * .55, 330 + 8 * sen(k * 2))), (a + 2.2, (XC + (x - XC) * .25, 300)), (a + 2.4, (XC + (x - XC) * .2, 290))], 7, k)
    if 12.0 < t < 17.6:                                                      # a parede rompe e o pus vaza para os lados
        for k in range(44):
            g = -.5 + (k % 11) * .1 if k % 2 else pi - .5 + (k % 11) * .1; u = rampa(t, 12.05 + (k % 7) * .04, 13.0 + (k % 5) * .1); r2 = (34 + (k * 17) % 56) * u; x, y = XC + cos(g) * (r2 + 26), 322 + sen(g) * r2 * .9 + (k % 9 - 4) * 6
            if u > 0 and (t < 15.6 or k % 4 > (t - 15.6) * 2): colar(im, (MORTO if k % 3 == 0 else ACNE)[(k + int(t * 6)) % (6 if k % 3 == 0 else 5)], x, y)
        m = b & ~dentro & (np.abs(YY - 322) < 24); im[m & (YY % 7 < 4)] = cor('#ffe490')
    if 12.05 < t < 13.2:
        for k in range(40):
            u = (t - 12.05 - (k * 7 % 20) * .02) / .7
            if 0 < u < 1: a = -pi / 2 + (k % 9 - 4) * .14; cv2.circle(im, (int(XC + cos(a) * 150 * u), int(topo[XC] + sen(a) * 170 * u + 190 * u * u)), 1 + k % 3, cor(['#fff2c0', '#e6d488', '#d8203a'][k % 3]).tolist(), -1)
    if 11.2 < t < 13.0:                                                      # os dois dedos
        y = float(chaves(t, [(11.2, -190), (11.7, 0), (12.7, 0), (13.0, -240)])); x = 16 * rampa(t, 11.75, 12.1)
        for lado, s in ((-1, DEDO_E), (1, DEDO_D)): xx = XC + lado * (74 - x); por(im, s, xx - 100 if lado > 0 else xx - 110, topo[int(XC + lado * 74)] - 326 + y + 3)
    agua(im, t, 15.6, 17.6, topo)
    for k in range(4): x = 60 + k * 70; ator(im, t, MAC, [(16.6 + k * .15, (x, T.vy(x))), (17.8 + k * .1, (XC + [-70, -34, 38, 72][k], [322, 348, 350, 318][k])), (19.4, (XC + [-40, -22, 24, 42][k], [310, 330, 336, 300][k])), (21.4, (XC + [-26, -20, 20, 26][k], [300, 320, 330, 290][k])), (22.6, (x, T.vy(x)))], 6, k)
    for k in range(6): x = 78 + k * 35; ator(im, t, FIBR, [(20.0 + k * .1, (x, 420)), (21.0, (x + 4, 350)), (23.4, (x - 3, 344)), (24.4, (x, 420))], 3, k)
    return im, dict(topo=topo, w=w)


DEDO_D = dedo('clara'); DEDO_E = tuple(a[:, ::-1] for a in DEDO_D)
CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 330, 1.0)), (4.4, (165, 350, 1.4)), (6.0, (165, 270, 1.6)), (7.6, (165, 300, 1.5)), (9.4, (165, 310, 1.2)), (11.0, (165, 290, 1.1)), (12.2, (165, 280, 1.0)), (13.6, (165, 310, 1.35)), (15.4, (165, 300, 1.05)), (17.4, (165, 300, 1.05)), (18.8, (165, 320, 1.4)), (21.4, (165, 310, 1.35)), (24, (165, 310, 1.1)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.4, '>>', 'HORAS'), (9.4, '>>', 'DIA 1'), (11.2, '>>', 'DIA 3'), (13.1, '>', 'CÂMERA LENTA'), (15.5, '>>', 'HORAS'), (17.6, '>', 'LAVANDO'), (20.2, '>>', 'DIA 5'), (23, '>>', 'DIA 7'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 4.0, 'PORO', 'SAÍDA DA PELE', 20, 84, lambda e, t: (165, e['topo'][165] + 10)),
        (4.05, 5.35, 'GLÂNDULA', 'FABRICA SEBO', 20, 404, (221, 334)),
        (5.5, 6.95, 'TAMPÃO', 'SEBO + PELE MORTA', 20, 84, lambda e, t: (165, e['topo'][165] + 6)),
        (7.1, 8.7, 'C. ACNES', 'BACTÉRIA FAZ FESTA', 20, 404, (165, 312)),
        (8.9, 10.3, 'NEUTRÓFILOS', 'CHEGAM PARA A BRIGA', 20, 84, (150, 330)),
        (10.4, 11.4, 'PUS', 'SOLDADOS MORTOS', 20, 404, (165, 280)),
        (13.2, 15.4, 'A PAREDE ROMPE', 'E ESPALHA POR DENTRO', 20, 84, (222, 322)),
        (15.8, 17.5, 'LAVE DE LEVE', '2 VEZES AO DIA', 20, 84, lambda e, t: (130, e['topo'][130] - 12)),
        (17.9, 19.9, 'MACRÓFAGOS', 'LIMPAM A BAGUNÇA', 20, 404, (199, 344)),
        (21.0, 22.8, 'COLÁGENO', 'EVITA A MARCA', 20, 404, (118, 348)),
        (23.9, 25.85, 'PORO LIVRE', 'PELE LISINHA', 20, 84, lambda e, t: (165, e['topo'][165] + 8))]
AVISO = (11.45, 13.1, 'NÃO ESPREMA!'); CLARAO = [12.05]; TREME = [(12.0, 12.8, 4)]
MUSICA = dict(seed=25, tom=3, bpm=128)
SONS = [(0, 'swish', .8), (.3, 'toc', 1), (.32, 'mola', 1), (.8, 'estica', 1, 1.0), (1.75, 'toc', .5), (3.3, 'bolhas', 1, 2.0), (5.3, 'tique', .8, .8), (6.4, 'toc', .8), (6.8, 'bacteria', 1), (7.8, 'bacteria', 1), (9.4, 'nhac', .8), (9.9, 'nhac', .8), (10.3, 'estica', 1, .9), (11.2, 'swish', 1), (11.75, 'estica', 1, .3), (12.05, 'toc', 1), (12.08, 'erro', 1), (12.3, 'bolhas', 1, 1.6),
        (15.7, 'agua', 1, 1.9), (18, 'nhac', 1), (18.6, 'nhac', 1), (19.3, 'nhac', .9), (20.4, 'cresce', 1, 3), (23.7, 'pronto', 1), (28.6, 'swish', .8)]
