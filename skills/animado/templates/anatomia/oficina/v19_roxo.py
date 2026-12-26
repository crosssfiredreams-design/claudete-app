"""#19 Roxo no braço: bolada estoura vasinhos sem abrir a pele; a mancha muda de cor. Virada: NÃO MASSAGEIE! Certo: gelo com pano."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Roxo no Braço', 'ROXO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(190)
BX = 124


def _campo():
    im = fundo(['#4ab0f0', '#70c4f4', '#a0dcfa', '#d0f0fc'], 220); nuvem(im, 60, 66, 18); nuvem(im, 242, 60, 15)
    ret(im, 0, 176, FW, 76, '#5a6a9a', '#8a9acc')
    for y in range(182, 250, 11):
        for x in range(3, FW, 9): cv2.circle(im, (x + (y // 11 % 2) * 4, y), 3, cor(('#ffd84a', '#ff6a5a', '#ffffff', '#5ad8a0', '#ff9ad0')[(x * 7 + y * 3) % 5]).tolist(), -1)
    ret(im, 0, 250, FW, 16, '#ffffff', None, '#7a8ab0')
    for k, y in enumerate(range(266, FH, 34)): im[y:y + 34] = cor('#58b850' if k % 2 else '#6cd060')
    for x in (188, 286): tubo(im, [(x, 188), (x, 300)], 7, '#5a6684', '#ffffff', None)
    tubo(im, [(188, 190), (288, 190)], 7, '#5a6684', '#ffffff', None); [cv2.line(im, (x, 196), (x, 298), cor('#e8f0ff').tolist(), 1) for x in range(196, 286, 9)]; [cv2.line(im, (190, y), (285, y), cor('#e8f0ff').tolist(), 1) for y in range(204, 298, 9)]; return im
CAMPO = _campo(); MAO, TOPO = punho('clara', ['#7a5a00', '#c89a08', '#ffd02a', '#fff08a', '#3a2a00'], 366)


def _bola():
    R = 50; im, al = vazio(108, 108); yy, xx = np.mgrid[0:108, 0:108]; m = np.hypot(xx - 54, yy - 54) < R; l = np.clip(1 - np.hypot(xx - 38, yy - 34) / 84., 0, 1); im[m] = cores('#8a94b4', '#c4cce0', '#eef2fa', '#ffffff')[np.digitize(l, [.3, .5, .72])][m]
    for g, r in [(0, 0)] + [(k * 2 * pi / 5 - pi / 2, 42) for k in range(5)]:
        x, y = 54 + r * cos(g), 54 + r * sen(g); q = np.array([(x + (17 if r == 0 else 14) * cos(a + g), y + (17 if r == 0 else 14) * sen(a + g)) for a in np.linspace(0, 2 * pi, 6)[:-1]], np.int32); t = im.copy(); cv2.fillPoly(t, [q], cor('#24263c').tolist()); r and cv2.line(t, (54, 54), (int(x), int(y)), cor('#24263c').tolist(), 2); im[m] = t[m]
    b = m & (np.hypot(xx - 54, yy - 54) > R - 2); im[b] = cor('#14162a'); al |= m; return im, al
BOLA = _bola(); BOLAS = [girar(BOLA, a) for a in range(0, 360, 24)]; NM = ruido(FW, FH, 5, 5, rng)
def bp(te):
    if te < 0: return chaves(te, [(-4, (330, -120)), (-1.6, (330, -120)), (0, (BX + 24, TOPO[BX] - 96))])
    y0 = TOPO[BX]; return chaves(te, [(0, (BX + 24, y0 - 96)), (.3, (BX, y0 - 40)), (.42, (BX, y0 - 38)), (1.2, (330, -120))])


def cena(te):
    im = CAMPO.copy(); s = ((FX_ - 120) / 160.) ** 2 + ((FY_ - 474) / 10.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8); m = MAO[0].copy(); by = TOPO[BX] + 32
    if te > .3:
        v = rampa(te, .4, 2.0); q = np.hypot((FX_ - BX) / 48., (FY_ - by) / 34.) + (NM - .5) * .45; pintura(m, MAO[1] & (q < 1.35 * v), '#e8506a', .5); pintura(m, MAO[1] & (q < v), '#7a2a8a', .72); pintura(m, MAO[1] & (q < .6 * v), '#3a1a6a', .6)
    elif -4.1 < te < -2.4: q = np.hypot((FX_ - BX) / 48., (FY_ - by) / 34.) + (NM - .5) * .45; pintura(m, MAO[1] & (q < 1), '#d8c04a', .4 * (1 - rampa(te, -3.4, -2.4)))
    por(im, (m, MAO[1]), 0, treme(te, 5)); x, y = bp(te)
    if x < 326:
        if te < .3: g = math.atan2(-96 - 40, 180); [cv2.line(im, (int(x + 34 * cos(g + a)), int(y + 34 * sen(g + a) - 26)), (int(x + (90 + k * 9) * cos(g + a * .6)), int(y + (90 + k * 9) * sen(g + a * .6) - 26)), (255, 255, 255), 2) for k, a in enumerate((-.8, -.4, 0, .4, .8))]
        por(im, BOLAS[int(te * 20) % 15], x - 54, y - 54)
    impacto(im, te, .28, BX, TOPO[BX], 60, 14); return im


CAM_FORA = [(-4, (BX + 8, 344, 1.9)), (-2.8, (BX + 8, 340, 1.7)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (BX + 6, 344, 1.7)), (2.4, (BX, 344, 2.2))]
ALVO = (BX, TOPO[BX] + 32); BATE = (.3, 8); GRITO = (.34, 1.05, 'PAF!', 26, 170, '#ffffff'); MIRA = 74

# ------------------------------------------------------------ dentro
T = Tecido(191, casca=12, epi=50, derme=126, gord=84, fundo='musculo', suor=(16, 316), vaso=136, nervo=176); XC = 165; RN = ruido(W, H, 12, 9, rng)
VAZA = [(rng.choice([88, 126, 165, 205, 244]), rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(4.2, 8.6), int(rng.integers(0, 6)), rng.uniform(0, 6)) for _ in range(330)]
_bo = np.zeros((300, W, 3), np.uint8); _y, _x = np.mgrid[0:300, 0:W]; _r = np.hypot((_x - 165) / 1.0, _y + 130); _bo[:] = cores('#c4cce0', '#eef2fa', '#ffffff')[np.digitize(ruido(W, 300, 20, 9, rng), [.36, .5])]; _hx = np.hypot(_x - 165, (_y - 150) * 1.) < 84; _bo[_hx] = cor('#24263c'); _bo[_hx & ((_x + _y) % 7 == 0)] = cor('#34375a'); DM = dedo('morena')


def paleta(t): return HEM if t < 12.6 else HEM_ROXA if t < 16.6 else HEM_VERDE
def mundo(t):
    bate = rampa(t, 3.5, 3.8) * (1 - rampa(t, 4.2, 4.9)); d = 62 * bate * np.exp(-np.abs((X - XC) / 118.) ** 2.4); inch = 15 * rampa(t, 5, 8) * (1 - rampa(t, 11, 17)) * np.exp(-((X - XC) / 92.) ** 2); am = 0.
    if 8.0 < t < 10.4: am = 1.; f = rampa(t, 8.2, 8.5) * (1 - rampa(t, 10, 10.3)); xm = XC + 60 * sen((t - 8.2) * 6.5); d = d + 26 * f * np.exp(-((X - xm) / 34.) ** 2)
    topo = T.sup + d - inch; M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 600], [topo, T.epi + d * .9 - inch * .7, T.gord + d * .55 - inch * .15, T.fun + d * .25, 600]); im = M.im; corrente(im, t, M, T.vy, vel=46); dor(im, t, 3.8, 9.6, M, T.ny, XC)
    # mancha: vermelha, roxa, verde, amarela, some
    esp = float(chaves(t, [(4.2, 0), (6, .55), (8.2, .8), (10.2, 1.18), (12, 1.18), (18, 1.05), (24, .8)])); q = np.hypot((XX - XC) / 132., (YY - 326) / 66.) + (RN - .5) * .55
    if t > 4.2:
        c = [(4.2, '#e02a48'), (9, '#b01a58'), (13, '#6a2088'), (16, '#4a3a90'), (18, '#3f8a4a'), (20.4, '#8aa83a'), (22.4, '#e0c040'), (26, '#f0d880')]; k = next((i for i in range(len(c) - 1) if c[i][0] <= t < c[i + 1][0]), len(c) - 2); u = rampa(t, c[k][0], c[k + 1][0]); cc = (cor(c[k][1]) * (1 - u) + cor(c[k + 1][1]) * u).astype(np.uint8); a = .62 * (1 - rampa(t, 22, 24.6)); pintura(im, (YY > topo + 16) & (YY < T.fun) & (q < esp), '#%02x%02x%02x' % tuple(int(v) for v in cc), np.clip((esp - q) * 3, 0, 1) * a)
    if 3.75 < t < 18:                                                        # vasinhos rompidos
        for x in (88, 126, 165, 205, 244):
            y = M.y(x, T.vy(x) - 12); [cv2.line(im, (x, int(y)), (int(x + 10 * cos(a)), int(y + 10 * sen(a))), cor('#ffb0b8').tolist(), 2) for a in (-2.6, -2.0, -1.2, -.6)]; cv2.circle(im, (x, int(y)), 4, cor('#5a0a18').tolist(), -1)
    pal = paleta(t); mult = float(chaves(t, [(8.2, 1), (10.2, 1.5), (12, 1.5)]))
    for x, a, b, t0, s, g in VAZA:
        u = rampa(t, t0, t0 + 1.2); som = 17.2 + (g / 6) * 5
        if t0 < t < som: r = 46 * (b ** .5) * mult; x1, y1 = x + cos(g) * r * u + 2 * sen(t * 2 + g), T.vy(x) - 14 + sen(g) * r * .75 * u; y1 < T.gord[0] + 40 and colar(im, pal[s], x1, M.y(int(np.clip(x1, 0, W - 1)), y1))
    if 2.9 < t < 5.3:                                                        # bola chegando
        yb = float(chaves(t, [(2.95, -240), (3.5, 0), (3.8, 0), (4.2, 0), (4.9, -330)])); base_ = (T.sup + 62 * rampa(t, 3.5, 3.8) * (1 - rampa(t, 4.2, 4.9)) * np.exp(-np.abs((X - XC) / 118.) ** 2.4) if t > 3.5 else T.sup) + yb - (np.abs(X - XC) / 118.) ** 3 * 16; iy = (YY - base_[None] + 290).astype(int); m = (YY < base_[None]) & (iy >= 0) & (iy < 300); im[m] = _bo[np.clip(iy, 0, 299), XX][m]; e_ = m & (YY > base_[None] - 3); im[e_] = cor('#14162a')
    if am: y = -330 * (1 - rampa(t, 8.0, 8.3)) - 340 * rampa(t, 10, 10.4); por(im, DM, xm - 100, topo[int(xm)] - 324 + y)
    lascas(im, t, 3.82, 40, XC, 330, ('#ff8a92', '#e2354a', '#ffe066'), 1, .8, larg=100); gelo(im, topo, t, 10.5, 13.4, XC); esfria(im, topo, rampa(t, 11, 12) * (1 - rampa(t, 13.2, 14.4)), t, XC)
    for k in range(9):                                                       # macrófagos comem o sangue velho
        x = 40 + k * 31; a = 14.2 + (k % 4) * .3; ator(im, t, MAC, [(a, (x, T.vy(x))), (a + 1.3, (x + 10, 322 + (k * 37) % 50)), (a + 4.2, (x - 14, 316 + (k * 23) % 60)), (a + 6.6, (x + 14, 330 + (k * 31) % 40)), (a + 8.2, (x, T.vy(x)))], 5, k)
    for k in range(5): x = 92 + k * 38; ator(im, t, FIBR, [(16.4 + k * .1, (x + 30, 400)), (17.6, (x, T.vy(x) - 12)), (19.6, (x + 4, T.vy(x) - 10)), (20.6, (x + 40, 400))], 3, k)
    return im, dict(topo=topo, M=M)


CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 320, 1.0)), (3.9, (165, 290, 1.1)), (5.2, (165, 330, 1.35)), (7.2, (165, 320, 1.3)), (8.2, (165, 280, 1.0)), (10.4, (165, 280, 1.0)), (13.2, (165, 290, 1.05)), (14.8, (165, 330, 1.35)), (17.0, (165, 330, 1.35)), (20.0, (165, 320, 1.25)), (22.6, (165, 310, 1.1)), (24.2, (165, 310, 1.05)), (26.2, (165, 340, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.9, '>>', 'MINUTOS'), (10.4, '>', 'CÂMERA LENTA'), (13.5, '>', '15 MINUTOS'), (16.4, '>>', 'DIA 2'), (18.8, '>>', 'DIA 6'), (21.4, '>>', 'DIA 9'), (99, '>>', 'DIA 14')]
ETIQ = [(2.96, 3.7, 'PELE', 'NÃO VAI NEM RASGAR', 20, 404, lambda e, t: (165, e['topo'][165] + 8)), (4.0, 5.4, 'VASINHOS', 'ESTOURAM POR DENTRO', 20, 404, (165, 362)), (5.6, 7.6, 'SANGUE SOLTO', 'É ISSO QUE FICA ROXO', 20, 404, (130, 340)), (11.0, 13.2, 'GELO COM PANO', 'FECHA OS VASINHOS', 20, 404, em(130, 12)), (14.0, 15.4, 'FICA ROXO', 'SANGUE SEM OXIGÊNIO', 20, 84, (110, 330)), (15.6, 17.0, 'MACRÓFAGOS', 'COMEM O SANGUE VELHO', 20, 84, (174, 340)), (17.4, 19.2, 'FICA VERDE', 'SANGUE SENDO RECICLADO', 20, 84, (200, 330)), (20.6, 22.8, 'FICA AMARELO', 'JÁ ESTÁ ACABANDO', 20, 84, (200, 330)), (24.0, 25.85, 'SUMIU!', 'O CORPO RECICLOU TUDO', 20, 404, em(165, 10))]
AVISO = (8.3, 10.3, 'NÃO MASSAGEIE!'); CLARAO = [3.8]; TREME = [(3.8, 4.8, 7), (8.5, 10, 2)]
MUSICA = dict(seed=119, tom=0, bpm=128)
SONS = [(0, 'cai', 1, .28), (.3, 'impacto', 1.1), (.34, 'mola', 1), (.5, 'ai', 1), (3.0, 'cai', 1, .7), (3.8, 'impacto', 1.2), (4.0, 'rasga', .6, .4), (4.6, 'bolhas', 1, 2.4), (8.3, 'raspa', .8, .7), (8.5, 'erro', 1), (9.2, 'raspa', .8, .8), (10.7, 'toc', .7), (11.0, 'gelo', 1), (12.2, 'gelo', .8), (14.2, 'zum', .5, .8), (15.6, 'nhac', 1), (16.4, 'nhac', .9), (17.4, 'cresce', .9, 2), (18.4, 'nhac', .8), (20.6, 'cresce', .9, 2.2), (23.4, 'sobe', 1), (24.1, 'pronto', 1), (29.4, 'cai', .8, .6)]
