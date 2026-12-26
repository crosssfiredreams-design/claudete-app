"""#3 Bolha no pé: o tênis novo raspa no calcanhar, as camadas descolam, o soro enche. Virada: NÃO ESTOURE!"""
from base import *

NOME, LESAO, DEPOIS = 'Bolha no Pé', 'BOLHA', 'DIAS DEPOIS'
rng = np.random.default_rng(33)
BX, BY = 92, 292                                                            # bolha no calcanhar


# ------------------------------------------------------------ fora: parque e tênis novo
def _parque():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 250, ['#4aa8e0', '#6dbce8', '#94d0f0', '#c0e6f5', '#e4f5ee'])
    for x, y, r in ((40, 60, 14), (230, 90, 17), (262, 40, 11)): nuvem(im, x, y, r)
    for x in range(FW):
        a = int(196 - 16 * sen(x / 44) - 6 * sen(x / 13)); im[a:262, x] = cor('#4f9d6c'); im[a:a + 3, x] = cor('#7cc487')
    for x, y, r in ((22, 190, 30), (60, 206, 22), (246, 184, 34), (284, 200, 26)):
        ret(im, x - 4, y, 8, 74, '#7a5230', None, '#54361f')
        for a, b, q, c in ((0, 0, 1, '#1f6a3c'), (-4, -5, .82, '#2f8a4a'), (-8, -10, .5, '#57b45c')): cv2.circle(im, (int(x + a), int(y + b)), int(r * q), cor(c).tolist(), -1)
    ret(im, 0, 258, FW, 50, '#63b04e', '#9bdc6c')
    for _ in range(170): x, y = int(rng.integers(0, FW)), int(rng.integers(262, 304)); im[y:y + 3, x] = cor(['#3f8a3c', '#9bdc6c'][int(rng.integers(0, 2))])
    for _ in range(16): x, y = int(rng.integers(0, FW)), int(rng.integers(266, 300)); cv2.circle(im, (x, y), 2, cor(['#ffe066', '#ff8ab0', '#ffffff'][int(rng.integers(0, 3))]).tolist(), -1)
    pista = t_pedras(FW, FH - 308, rng, 11, 5, ['#c9583c', '#d46a48', '#bd4c34', '#dd7c58'], '#a33f2c'); im[308:] = pista; ret(im, 0, 304, FW, 6, '#f2efe2', '#ffffff', '#b8b4a2')
    for y in (344, 420): ret(im, 0, y, FW, 5 + y // 90, '#f7f3e6')
    return im
PARQUE = _parque()


def _pe():
    im, al = vazio(FW, FH + 130)
    carne(im, al, [(150, -60, 50, 138, 210, 38), (138, 210, 38, 132, 296, 39), (128, 292, 42, 130, 372, 45), (150, 330, 44, 330, 410, 38)], 'clara', 7, (ruido(FW, FH + 130, 1.2, 1.2, rng) - .5) * .1)
    p = PELES['clara'][0]
    for q in ([(150, 40), (146, 140), (139, 232), (137, 262)], [(118, 250), (113, 270), (112, 286)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[2]).tolist(), 1)
    tornozelo(im, al, 146, 290, 'clara', 11)
    roupa(im, al, [(152, -60, 60, 146, 190, 54)], 140, ['#1c2f6b', '#2b4796', '#3d63c0', '#5f8ae0'], '#101a40'); return im, al
PE = _pe()


def _tenis():
    im, al = vazio(FW, FH); T = ['#a3171f', '#cf2b2e', '#ee4b3f', '#ff7a5c', '#ffb090']; B = '#4a0a14'
    m, l = forma(im, al, [(66, 330), (72, 318), (86, 320), (92, 344), (112, 356), (170, 352), (215, 330), (240, 340), (345, 372), (345, 452), (60, 452), (56, 420), (62, 380)], T, B, 26)
    carne(im, al, [(74, 326, 12, 78, 392, 13)], k=4, tons=['#1a1c30', '#2c3050', '#444a78', '#6a72a8'], borda='#0c0d1c')                             # reforço duro atrás
    for k in range(6): cv2.line(im, (68, 336 + k * 9), (88, 338 + k * 9), cor('#6a72a8').tolist(), 1)
    q = np.array([(120, 446), (150, 388), (182, 372), (204, 392), (176, 446)], np.int32); cv2.fillPoly(im, [q], cor('#fff4e2').tolist()); cv2.polylines(im, [q], True, cor(B).tolist(), 1)
    for k in range(5): a, b = 212 + k * 21, 338 + k * 7; cv2.line(im, (a, b), (a - 9, b + 40), cor(B).tolist(), 7); cv2.line(im, (a, b), (a - 9, b + 40), cor('#fff4e2').tolist(), 4)
    sola = (FY_ > 440) & (FY_ < 474) & (FX_ > 50 + 5 * np.abs(np.sin(FY_ / 9))); im[sola] = cor('#f4ead8'); im[sola & (FY_ < 444)] = cor('#ffffff'); im[sola & (FY_ > 462)] = cor('#c9b89c'); im[sola & (FY_ > 455) & (FX_ % 13 < 3)] = cor('#8f7f68'); al |= sola; al[474:] = False
    b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0); im[b] = cor(B); return im, al
TENIS = _tenis()
FORRO = vazio(FW, FH); forma(FORRO[0], FORRO[1], [(74, 322), (96, 312), (150, 316), (216, 326), (212, 350), (150, 372), (92, 362)], ['#3a0a18', '#5a1424', '#7a2030'], '#2a0610', 20)


def altura(te):
    if te < 0: return float(chaves(te, [(-4, -58), (-2.5, -58), (-1.6, -190), (-.9, -196), (0, -92)]))
    if te < .3: return -92 + 92 * (te / .3) ** 1.6
    if te < 1.0: return -11 + 11 * cos((te - .3) * 27)
    return float(chaves(te, [(1.0, 0), (1.4, -58)]))


def cena(te):
    im = PARQUE.copy(); dy = altura(te); s = np.abs((FX_ - 200) / 160.) ** 2 + ((FY_ - 474) / 11.) ** 2 < 1; im[s] = (im[s] * .62).astype(np.uint8)
    amassa = 0 if te < .3 else 4 * math.exp(-(te - .3) * 5); por(im, FORRO, 0, amassa)
    pe = PE[0].copy(); v = rampa(te, .35, 1.0) if te > 0 else 1 - rampa(te, -3.2, -2.0); b = rampa(te, .85, 1.9) if te > 0 else 0
    if te < 15 and v > 0:
        q = np.hypot((np.mgrid[0:FH + 130, 0:FW][1] - BX - 6) / 30, (np.mgrid[0:FH + 130, 0:FW][0] - BY) / 34)
        pintura(pe, PE[1] & (q < 1), '#e8404a' if te > 0 else '#f0a0a0', np.clip(1.15 - q, 0, 1) * (.62 if te > 0 else .3) * v)
    al = PE[1]
    if b > 0:                                                               # a bolha cresce para fora da pele
        al = al.copy(); r = 5 + 13 * b; carne(pe, al, [(BX - 1, BY - r * .5, r, BX - 1, BY + r * .5, r)], k=3, tons=['#d08058', '#e8a070', '#f6c498', '#ffe0ba', '#fff4e0'], borda='#c0664a')
        cv2.ellipse(pe, (int(BX - r * .4), int(BY - r * .7)), (max(1, int(r * .22)), max(1, int(r * .38))), 20, 0, 360, (255, 255, 255), -1)
    por(im, (pe, al), 0, dy); por(im, TENIS, 0, amassa)
    if .3 < te < 1.0:                                                       # atrito: riscos e fumacinha
        for k in range(7):
            u = ((te - .3) * 3 + k / 7) % 1; x, y = 70 - 34 * u, 300 + 26 * sen(k * 9.); cv2.circle(im, (int(x), int(y - 26 * u)), int(3 + 6 * u), cor('#fff3e0' if k % 2 else '#f0d0b8').tolist(), -1)
        for k in range(4): y = 268 + k * 18 + int(5 * sen(te * 50 + k)); cv2.line(im, (52, y), (64, y - 6), cor('#ffe066').tolist(), 2)
    if -1.6 < te < -.05:
        for k in range(9): x, y = (k * 53 + 20) % FW, int((k * 131 + te * 500) % 560) - 60; im[max(0, y):max(0, y + 26), x] = 255
    impacto(im, te, .28, 90, 330, 46); return im


CAM_FORA = [(-4, (108, 262, 2.1)), (-2.8, (112, 262, 1.9)), (-1.7, (142, 262, 1.0)), (.95, (142, 262, 1.0)), (1.6, (104, 240, 1.8)), (2.4, (96, 236, 2.4))]
ALVO = lambda te: (BX - 4, BY + altura(te)); BATE = (.3, 5)
GRITO = (.36, 1.05, 'RALA, RALA!', 24, 96, '#ffe066')

# ------------------------------------------------------------ dentro
T = Tecido(3, casca=24, epi=66, derme=104, gord=70); XC = 165
C = T.epi - 20                                                              # onde as camadas descolam
P = np.clip((1 - np.abs(X - XC) / 100.) * 3.2, 0, 1); P = P * P * (3 - 2 * P); G = np.clip(1 - ((X - XC) / 100.) ** 2, 0, 1) ** .6
PANO = np.empty((240, W + 80, 3), np.uint8)
_y, _x = np.mgrid[0:240, 0:W + 80]; PANO[:] = cor('#cf2b2e'); PANO[((_x // 5 + _y // 5) % 2 == 0)] = cor('#ee4b3f'); PANO[(_x % 5 == 0) | (_y % 5 == 0)] = cor('#8a1420'); PANO[(_x % 10 == 2) & (_y % 10 == 2)] = cor('#ffb090'); PANO[_y > 226] = cor('#2c3050'); PANO[(_y > 226) & (_x % 6 < 3)] = cor('#444a78'); PANO[_y > 237] = cor('#0c0d1c')
SORO = [(rng.uniform(66, 264), rng.uniform(0, 1), rng.uniform(0, 6), int(rng.integers(1, 4))) for _ in range(54)]
BICHO = [(rng.uniform(95, 235), rng.uniform(.2, .9), rng.uniform(0, 6), k) for k in range(9)]


def agulha():
    im, al = vazio(60, 330); q = np.array([(22, 0), (34, 0), (33, 230), (29, 322), (24, 230)], np.int32); cv2.fillPoly(im, [q], cor('#b9c4d8').tolist()); im[:, 24:27][im[:, 24:27].any(2)] = cor('#ffffff'); al |= im.any(2)
    b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#2b3346'); return im, al
AG = agulha()


def mundo(t):
    raspa = rampa(t, 3.3, 3.6) * (1 - rampa(t, 5.0, 5.4)); des = 15 * raspa * sen((t - 3.3) * 14)
    seco, sai = rampa(t, 20.6, 23), linear(t, 23.4, 24.8)
    alto = float(chaves(t, [(4.2, 0), (5.2, 7), (7.2, 36), (9.6, 56), (10.5, 57), (11.4, 7), (12.4, 5), (19, 5), (21.4, 0)])); novo = rampa(t, 17.6, 23.0)
    if t < 10.5: alto += 1.6 * sen(t * 6) * rampa(t, 7, 8)
    g = np.maximum(alto * G, .0); Q = np.where(P > .02, P + (1 - P) * rampa(t, 23.4, 24.7), 0); n = novo * (C - T.sup) * Q; R = (C - T.sup) - novo * (C - T.sup - 46) * Q; esmaga = 13 * raspa * np.exp(-((X - XC) / 105.) ** 4); teto = R - esmaga * .8
    src = T.im
    if abs(des) > .3:                                                       # a casca escorrega e o fundo fica
        off = des * np.clip((T.epi - YY) / 58., 0, 1); src = T.im[YY, np.clip(XX - off, 0, W - 1).astype(int)]
    fundo = C + esmaga * .4; topo = fundo - n - g - teto
    if sai > 0: topo = np.where(P > .02, fundo - n, topo)
    if sai > 0: M = Mapa(src, [T.sup, (C, T.sup), C, T.epi, T.gord], [topo, np.where(P > .02, topo, fundo), fundo, T.epi, T.gord])
    else: M = Mapa(src, [T.sup, C, (C, T.sup), C, T.epi, T.gord], [topo, topo + teto, topo + teto + g, fundo, T.epi, T.gord])
    im = M.im; corrente(im, t, M, T.vy); surf = topo; tt = topo + teto
    if t > 17.6: pintura(im, (YY > fundo - n) & (YY < fundo) & (n > 2)[None], '#ffb3c4', .3 * (1 - rampa(t, 23, 25.5)))
    if g.max() > .5 and M.vao:                                              # soro
        m = M.vao[0]; im[m] = cor('#f2dc8e'); q = (YY - tt) / np.maximum(g, 1)[None]; im[m & (q < .3)] = cor('#fff0b8'); im[m & (q > .75)] = cor('#dcb860'); im[m & (YY - tt < 1.6)] = cor('#fffbe0'); c = im.copy()
        for x, h, f, r in SORO:
            i = int(x); y = tt[i] + g[i] * (.12 + .76 * ((h + t * .07) % 1)); cv2.circle(c, (int(x + 4 * sen(t + f)), int(y)), r, cor('#fff8d8').tolist(), 1)
            if r == 2: c[int(y), i] = cor('#c98a3a')
        for k in range(12): x = 78 + k * 15; u = (t * .8 + k * .37) % 1; cv2.circle(c, (x, int(tt[x] + g[x] * (1 - u))), 2, cor('#ffffff').tolist(), -1) if t < 10 else None
        im[m] = c[m]
        for k in range(9):                                                  # pontes que ainda seguram as camadas, até romper
            x = 75 + k * 22; u = rampa(t, 4.4 + k * .06, 5.6 + k * .1)
            if u < 1 and t > 4.2: cv2.line(im, (x, int(tt[x] - 1)), (x + int(des * .4), int(tt[x] + g[x] * (1 if u < .7 else .3))), cor('#ffd0dc').tolist(), 2)
    dor(im, t, 4.2, 7.4, M, T.ny, XC)
    if seco > 0 and sai <= 0: pintura(im, (YY < tt) & (YY >= topo) & (P > .15)[None], '#c98d58', seco * .62)
    if t >= 23.4 and sai < 1:                                               # a pele velha solta
        b = C - (C - T.sup) * P; a = Mapa(T.im, [T.sup, C, (C, T.sup), C, T.epi, T.gord], [T.sup - 46 * P, b, b, C, T.epi, T.gord]); m = (YY >= a.D[0]) & (YY < a.D[1]) & (P > .02)[None]; pintura(a.im, m, '#c98d58', .62)
        s = girar((a.im, m), -34 * sai, 66, 200); por(im, s, 96 * sai, -230 * sai * sai - 14 * sen(sai * 3))
    # tênis raspando
    if 2.9 < t < 5.8:
        d = 210 * (1 - rampa(t, 3.0, 3.4)) + 230 * rampa(t, 5.2, 5.7); yb = float(topo[XC]) + 2 - d + 3 * np.sin(X / 40); iy = (YY - yb + 239).astype(int); m = (YY < yb) & (iy >= 0); im[m] = PANO[np.clip(iy, 0, 239), np.clip(XX + 40 - int(des * 1.5), 0, W + 79)][m]
        for k in range(5): lascas(im, t, 3.5 + k * .32, 9, XC, 226, ('#f2c98c', '#ffd9a8', '#c47a48'), .6, .6, larg=90, seed=k)
    # agulha
    if 10.5 < t < 11.7:
        for k in range(92):
            u = (t - 10.5 - (k * 7 % 23) * .035) / .7
            if 0 < u < 1: a = -pi / 2 + (k % 11 - 5) * .13; x, y = XC + 6 + cos(a) * 190 * u, topo[XC] + sen(a) * 190 * u + 210 * u * u; cv2.circle(im, (int(x), int(y)), 1 + k % 3, cor(['#fff0b8', '#f2dc8e', '#ffffff'][k % 3]).tolist(), -1)
    if 10.5 < t < 19:                                                       # furo no teto
        m = (np.abs(XX - XC - 5) < 4) & (YY >= topo - 1) & (YY < tt + 1); im[m] = cor('#5a2a20')
    if 9.9 < t < 11.6:
        y = float(chaves(t, [(9.95, -330), (10.35, -150), (10.5, -92), (10.8, -96), (11.5, -420)])) ; por(im, AG, XC - 28 + 6, y)
    for x, h, f, k in BICHO:                                                # bactérias entrando pelo furo
        a = 11.2 + k * .13; fim = 13.6 + k * .17; y0 = fundo[int(x)] - 5 - n[int(x)]
        if a < t < fim: ator(im, t, BAC, [(a, (XC + 5, 130)), (a + .55, (XC + 5, topo[XC] + 20)), (a + 1.1, (x, y0)), (fim, (x, y0 + 14 * h))], 8, f)
    for k in range(6):                                                      # neutrófilos sobem do vaso
        x = 92 + k * 29; ator(im, t, NEU, [(12.6 + k * .1, (x - 20, T.vy(x))), (13.7 + k * .16, (x, T.epi[x] + 6)), (15.2, (x + 8, T.epi[x] - 6)), (16.3 + k * .06, (x, T.vy(x)))], 7, k)
    for k in range(6): x = 84 + k * 33; ator(im, t, FIBR, [(17.4 + k * .1, (x, T.epi[x] + 60)), (18.4, (x + 5, T.epi[x] + 16)), (22.4, (x - 4, T.epi[x] + 18)), (23.4, (x, T.epi[x] + 66))], 3, k)
    agua(im, t, 15.2, 17.0, topo); curativo(im, topo, t, 17.1, 20.4)
    if 5.4 < t < 5.41: pass
    return im, dict(topo=topo, tt=tt, g=g, fundo=fundo, n=n)


CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 330, 1.0)), (3.7, (165, 290, 1.25)), (5.0, (165, 290, 1.4)), (6.0, (165, 310, 1.1)), (7.6, (165, 270, 1.35)), (9.4, (165, 290, 1.05)), (10.4, (165, 260, 1.2)), (11.4, (165, 270, 1.05)), (12.6, (165, 290, 1.3)), (14.8, (165, 300, 1.35)), (15.6, (165, 290, 1.0)), (18.4, (165, 290, 1.05)), (20.4, (165, 280, 1.4)), (22.6, (165, 290, 1.3)), (24.4, (165, 300, 1.05)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.4, '>>', 'MINUTOS'), (9.8, '>>', 'HORAS'), (11.6, '>', 'CÂMERA LENTA'), (15.2, '>>', 'HORAS'), (17.1, '>', 'LAVANDO'), (20.4, '>>', 'DIA 2'), (23.2, '>>', 'DIA 5'), (99, '>>', 'DIA 8')]
ETIQ = [(2.96, 3.75, 'PELE GROSSA', 'DO CALCANHAR', 20, 392, (110, 262)),
        (3.8, 5.1, 'TÊNIS NOVO', 'RASPA SEM PARAR', 20, 392, lambda e, t: (130, e['topo'][130] - 8)),
        (5.3, 7.0, 'DESCOLOU', 'UM VÃO SE ABRE', 20, 392, lambda e, t: (120, e['tt'][120] + e['g'][120] / 2)),
        (7.1, 8.5, 'SORO', 'ALMOFADA NATURAL', 20, 392, lambda e, t: (190, e['tt'][190] + e['g'][190] / 2)),
        (8.55, 9.85, 'TETO DA BOLHA', 'CURATIVO DE GRAÇA', 20, 84, lambda e, t: (150, e['topo'][150] + 14)),
        (11.75, 13.1, 'PORTA ABERTA', 'BACTÉRIAS ENTRAM', 20, 84, lambda e, t: (170, e['topo'][170] + 4)),
        (13.3, 15.1, 'NEUTRÓFILOS', 'COMEM BACTÉRIAS', 20, 404, lambda e, t: (150, T.epi[150] + 2)),
        (15.4, 17.0, 'ÁGUA E SABÃO', 'LIMPAM O FURO', 20, 84, lambda e, t: (140, e['topo'][140] - 12)),
        (17.6, 19.6, 'CURATIVO', 'ACABOU O ATRITO', 20, 84, lambda e, t: (170, e['topo'][170] - 12)),
        (20.4, 22.2, 'PELE NOVA', 'CRESCE POR BAIXO', 20, 404, lambda e, t: (140, e['fundo'][140] - e['n'][140] / 2)),
        (22.3, 23.5, 'TETO SECO', 'NÃO PUXE!', 128, 84, lambda e, t: (210, e['topo'][210] + 12)),
        (24.0, 25.85, 'PELE FECHADA', 'NOVINHA EM FOLHA', 20, 404, lambda e, t: (165, e['topo'][165] + 16))]
AVISO = (9.95, 11.65, 'NÃO ESTOURE!'); CLARAO = [10.5]; TREME = [(3.4, 5.1, 2), (10.5, 11.0, 3)]
MUSICA = dict(seed=3, tom=2, bpm=128)
SONS = [(0, 'cai', 1, .28), (.3, 'impacto', .8), (.36, 'raspa', 1, .7), (.9, 'estica', 1, .7), (3.0, 'swish', 1), (3.5, 'raspa', 1, 1.6), (4.4, 'rasga', .7, .7), (5.4, 'bolhas', 1, 2.6), (8.0, 'mola', 1),
        (10.0, 'swish', 1), (10.5, 'toc', 1), (10.52, 'erro', 1), (10.6, 'agua', .7, .9), (11.7, 'bacteria', 1), (13.6, 'nhac', 1), (14.1, 'nhac', 1), (14.7, 'nhac', .9), (15.2, 'agua', 1, 1.8), (17.5, 'toc', .7), (18.2, 'cresce', 1, 4.4), (22.4, 'tique', .8, .9), (23.4, 'rasga', .7, .5), (23.9, 'sobe', 1), (24.7, 'pronto', 1), (28.3, 'sobe', .7, .5)]
