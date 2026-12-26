"""#6 Queimadura: o ferro encosta, o calor desce e cozinha as células. Virada: NÃO PASSE PASTA! Cuidado certo: água corrente."""
from base import *

NOME, LESAO, DEPOIS = 'Queimadura', 'QUEIMADURA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(66)
QX, QY = 158, 306


# ------------------------------------------------------------ fora: lavanderia, ferro de passar
def _sala():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#ffe3a8')
    for x in range(0, FW, 34): im[:, x:x + 17] = cor('#ffd88e'); im[:, x:x + 1] = cor('#fff2cc')
    ret(im, 14, 40, 92, 120, '#fff8ea', '#ffffff', '#c9a468'); ret(im, 22, 48, 76, 104, '#7cc6ee')
    for y in range(110, 152): im[y, 22:98] = cor('#63b04e' if y > 128 else '#a6daf4')
    nuvem(im, 58, 80, 11); ret(im, 58, 48, 4, 104, '#fff8ea')
    cv2.line(im, (120, 66), (300, 78), cor('#8a5a34').tolist(), 2)
    for x, c, c2, c3 in ((132, '#e8694a', '#ffa98a', '#98321f'), (186, '#4aa3c7', '#9fe0f4', '#27607f'), (240, '#7dbb5b', '#c0ec98', '#44762c')):
        y = 70 + (x - 120) // 15; ret(im, x, y, 40, 56, c, c2, c3); ret(im, x - 9, y, 10, 24, c, c2, c3); ret(im, x + 39, y, 10, 24, c, c2, c3); cv2.ellipse(im, (x + 20, y), (8, 6), 0, 0, 180, cor(c3).tolist(), -1); ret(im, x + 6, y - 6, 4, 10, '#f2b33d'); ret(im, x + 30, y - 6, 4, 10, '#f2b33d')
    ret(im, 0, 350, FW, 26, '#dfe6f4', '#ffffff', '#8f9cc0')                 # tábua de passar com pano
    for y in range(352, 374):
        for x in range(0, FW):
            if ((x + y) // 9 + (x - y) // 9) % 2 == 0: im[y, x] = cor('#b8c8ee')
    ret(im, 0, 376, FW, 8, '#7f8aa0', '#b9c4d8', '#4a5470'); im[384:] = (im[384:] * .9).astype(np.uint8)
    for x in (80, 210): cv2.line(im, (x, 384), (x + (60 if x < 100 else -60), 520), cor('#4a5470').tolist(), 9); cv2.line(im, (x, 384), (x + (60 if x < 100 else -60), 520), cor('#aeb9cf').tolist(), 5)
    return im
SALA = _sala()


def _mao():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1
    carne(im, al, [(-60, 238, 60, 20, 262, 50)], 'negra', 7, r)
    for y, x in ((352, 60), (330, 74)): carne(im, al, [(10, y - 30, 24, x, y, 17), (x, y, 17, x - 14, y + 6, 15)], 'negra', 4)
    carne(im, al, [(0, 262, 40, 74, 290, 27), (74, 290, 27, 140, 312, 22)], 'negra', 6, r); carne(im, al, [(-10, 200, 28, 62, 218, 22), (62, 218, 22, 104, 246, 17)], 'negra', 5)
    p = PELES['negra'][0]
    for a in (0, 6, 12): cv2.line(im, (74 + a, 272 + a // 3), (70 + a, 288 + a // 3), cor(p[1]).tolist(), 1)
    carne(im, al, [(126, 296, 6, 148, 302, 7)], k=2, tons=['#8f4a5a', '#c08088', '#e8b0a8', '#ffdcd0'], borda='#4a1a24')
    carne(im, al, [(-60, 238, 72, -34, 246, 66)], k=5, tons=['#7a2a10', '#b04a1a', '#e0742a', '#ffa850'], borda='#3a1206'); return im, al
MAO = _mao()


def _ferro():
    im, al = vazio(230, 200)
    forma(im, al, [(14, 160), (30, 128), (74, 104), (130, 98), (210, 98), (222, 120), (224, 160)], ['#0f4a5a', '#1a7488', '#2aa0b0', '#5ccbd2', '#a8f0ee'], '#062630', 24, reta=False)
    al[162:] = False; ret(im, 6, 158, 222, 14, '#aeb9cf', '#f4f8ff', '#5a6684'); al[158:172, 6:228] = True
    for k in range(6): al[158 + k, 6:12 - k + 2] = k > 5
    ret(im, 6, 170, 222, 5, '#ff7a2a', '#ffd060'); al[170:175, 8:228] = True   # base em brasa
    carne(im, al, [(66, 58, 13, 190, 46, 14), (190, 46, 14, 202, 96, 13), (66, 58, 12, 70, 104, 12)], k=4, tons=['#2a2c44', '#444a70', '#6a72a0', '#98a2d0'], borda='#12132a')
    m = np.zeros(al.shape, np.uint8); cv2.fillPoly(m, [np.array([(84, 72), (176, 62), (184, 96), (84, 100)], np.int32)], 1); al[(m > 0)] = False
    cv2.circle(im, (150, 124), 13, cor('#062630').tolist(), -1); cv2.circle(im, (150, 124), 11, cor('#ffd060').tolist(), -1); cv2.circle(im, (146, 120), 5, cor('#fff4c0').tolist(), -1); cv2.line(im, (150, 124), (158, 117), cor('#c0301a').tolist(), 3)
    for k in range(4): cv2.circle(im, (46 + k * 18, 146 - k * 4), 2, cor('#ff4a3a' if k == 0 else '#a8f0ee').tolist(), -1)
    b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0); im[b] = cor('#12132a'); return im, al
FERRO = _ferro()


def fx(te): return float(chaves(te, [(-4, 330), (-1.5, 330), (0, 168), (.3, 140), (.5, 142), (1.0, 330)])) if te < .3 or te > .3 else 140
def mx(te): return float(chaves(te, [(-4, 0), (0, 0), (.3, 4), (.55, -46), (.8, -34), (1.3, -8)])) if te > 0 else 0.


def cena(te):
    im = SALA.copy(); d = mx(te); x = fx(te); v = rampa(te, .3, .9) if te > 0 else .55 * (1 - rampa(te, -3.3, -2.2))
    m = (FX_ > x) & (np.abs(FY_ - 353) < 3); im[m] = (im[m] * .6).astype(np.uint8); mao = MAO[0].copy()
    if v > 0:
        q = np.hypot((FX_ - QX + 10) / 28, (FY_ - QY - 2) / 24) + (ruidoq - .5) * .3; pintura(mao, MAO[1] & (q < 1), '#f0384a' if te > 0 else '#d8907a', np.clip(1.3 - q, 0, 1) * .85 * v)
        if te > .6: b = rampa(te, .7, 1.8); pintura(mao, MAO[1] & (q < .55 * b), '#ffd9a8', .8); pintura(mao, MAO[1] & (q < .3 * b), '#fff4e0', .85)
    por(im, (mao, MAO[1]), d, 0); por(im, FERRO, x, 178)
    for k in range(9):                                                       # vapor
        u = (te * .9 + k / 9) % 1; a, b = (x + 120 + k * 14, 268 - 90 * u) if te < .3 or te > 1.1 else (140 + 26 * sen(k * 3.), 290 - 150 * u)
        if te < 2.4: cv2.circle(im, (int(a + 8 * sen(u * 6 + k)), int(b)), int(3 + 9 * u), cor('#ffffff' if k % 2 else '#f0ece8').tolist(), -1) if u < .8 else None
    impacto(im, te, .28, 152, 312, 40, 13, .18, '#ffb03a'); return im
ruidoq = ruido(FW, FH, 3, 3, rng)


CAM_FORA = [(-4, (146, 300, 2.1)), (-2.8, (146, 300, 1.8)), (-1.6, (150, 250, 1.0)), (.8, (150, 250, 1.0)), (1.5, (144, 300, 1.8)), (2.4, (144, 304, 2.4))]
ALVO = lambda te: (QX - 10 + mx(te), QY + 1); BATE = (.3, 5); GRITO = (.36, 1.1, 'TSSSS!', 122, 150, '#ff5a2a'); MIRA = 56

# ------------------------------------------------------------ dentro
T = Tecido(31, casca=12, epi=56, derme=112, gord=72, suor=(26, 306)); XC = 165; RE = Renova(T, solta=23.3, seca='#a87848', corte=16, sobe=40)
MORTA = tinge(np.dstack([T.im, np.full((H, W), 255, np.uint8)]), '#ffe8c0', .78)[..., :3]
_y, _x = np.mgrid[0:260, 0:W]; ACO = cores('#8f9cb8', '#aeb9cf', '#c8d2e6')[np.digitize(ruido(W, 260, 30, 1.2, rng), [.42, .6])]; ACO[236:] = cor('#ff9a3a'); ACO[246:] = cor('#ffc850'); ACO[254:] = cor('#fff0b0')
for _k in range(4): cv2.ellipse(ACO, (45 + _k * 80, 200), (13, 8), 0, 0, 360, cor('#2b3346').tolist(), -1); cv2.ellipse(ACO, (45 + _k * 80, 202), (10, 5), 0, 0, 360, cor('#12132a').tolist(), -1)
PASTA = np.empty((60, W, 3), np.uint8)
for _k in range(60): PASTA[_k] = cor(['#ffffff', '#e8f4ff', '#5ad0e8', '#ffffff', '#ff6a6a', '#ffffff'][(_k // 6) % 6])


def _tubo():
    im, al = vazio(200, 240); carne(im, al, [(150, 20, 46, 78, 150, 34)], k=5, tons=['#a8202f', '#dc3a40', '#ff6a5c', '#ffb0a0'], borda='#5a0a18'); carne(im, al, [(66, 172, 15, 52, 198, 13)], k=3, tons=['#a8b4cc', '#d8e2f2', '#ffffff'], borda='#4a5470')
    for k, c in ((0, '#ffffff'), (12, '#ffe066')): cv2.line(im, (96 + k, 60 + k), (150 + k, 90 + k), cor(c).tolist(), 7)
    return im, al
TUBO = _tubo()


def mundo(t):
    enc = rampa(t, 3.0, 3.35) * (1 - rampa(t, 4.5, 4.8)); esm = 9 * rampa(t, 3.3, 3.5) * (1 - rampa(t, 4.5, 4.8)) * np.exp(-((X - XC) / 110.) ** 4)
    prof = float(chaves(t, [(3.35, 0), (4.6, 86), (6.6, 130), (9.2, 150), (10.9, 205), (11.6, 200), (13.9, 0)])) if t < 13.9 else 0.
    coz = rampa(t, 3.6, 6.2); alto = float(chaves(t, [(6.4, 0), (8.2, 17), (11.4, 20), (15, 20), (17.5, 9), (20, 4), (22, 0)])); novo = rampa(t, 17.2, 22.8)
    src = T.im
    if coz > 0:                                                              # células de cima cozidas, em blocos que avançam
        f = (YY - T.sup) / np.maximum(RE.C - T.sup, 1); m = (YY >= T.sup) & (YY < RE.C) & (np.abs(XX - XC) < 104 - 14 * f + 6 * np.sin(YY / 4)) & (f < coz * 1.25 + .12 * np.sin(XX / 7)); src = T.im.copy(); src[m] = MORTA[m]
    dil = 1 + .8 * rampa(t, 6, 8.5) * (1 - rampa(t, 17, 20)); M = RE.fazer(t, src if t < 17.2 or RE.solta > t else T.im, alto, novo, esm); im = M.im
    if novo > 0 and t < RE.solta:                                            # a pele nova não nasce cozida
        A = RE.fazer(t, T.im, alto, novo, esm); m = (YY >= RE.fundo - RE.n) & (YY < RE.fundo); im[m] = A.im[m]; RE.M = M; M.vao = A.vao
    topo = RE.topo; corrente(im, t, M, T.vy, vel=46 * dil, n=int(32 * dil))
    if prof > 1:                                                             # calor descendo em ondas
        q = (YY - topo) / prof + ((X - XC) / 175.) ** 2; for_ = np.clip(1.15 - q, 0, 1); m = YY >= topo; pintura(im, m, '#ff5a1a', for_ * .62); on = m & (np.abs(q - ((t * 1.1) % 1)) < .022) & (q < 1); im[on] = cor('#ffe070')
        on = m & (np.abs(q - ((t * 1.1 + .5) % 1)) < .016) & (q < 1); im[on] = cor('#ffa030')
    verm = rampa(t, 12, 14) * (1 - rampa(t, 17, 22)); pintura(im, YY >= topo, '#ff3a4a', np.clip(1.1 - np.hypot((XX - XC) / 125., (YY - 300) / 110.), 0, 1) * .34 * verm)
    RE.liquido(im, t); dor(im, t, 3.7, 12.6, M, T.ny, XC); RE.seco(rampa(t, 20, 22.6)); RE.casca_voa(im, t)
    if 2.9 < t < 5.4:                                                        # base do ferro
        yb = topo.min() + 13 * (t < 4.6) - 240 * (1 - rampa(t, 3.0, 3.35)) - 260 * rampa(t, 4.6, 5.2); yb = np.minimum(yb + 0 * X, 9999); iy = (YY - yb + 259).astype(int); m = (YY < yb) & (iy >= 0); im[m] = ACO[np.clip(iy, 0, 259), XX][m]
        for k in range(26):
            u = (t * 1.6 + k / 26 * 3) % 1; x = 20 + (k * 47) % 290
            if 3.4 < t < 5.3: cv2.circle(im, (x, int(topo[x] - 8 - 120 * u)), int(3 + 9 * u), cor('#ffffff' if k % 2 else '#e8e4e0').tolist(), -1) if u < .7 and t > 4.6 else im.__setitem__((slice(int(topo[x] - 6), int(topo[x])), slice(x, x + 2)), cor('#fff0b0'))
    pas = rampa(t, 9.5, 10.7)
    if pas > 0 and t < 12.4:                                                 # pasta de dente
        fr = 60 + 215 * pas; lav = -20 + 380 * linear(t, 11.35, 12.2); esp = 24 * np.clip((fr - X) / 26., 0, 1) ** .5 * np.clip((X - 56) / 18., 0, 1) ** .5 * (X > lav) * (1 + .14 * np.sin(X / 9)); esp = np.nan_to_num(esp); m = (YY < topo + 1) & (YY >= topo - esp); im[m] = PASTA[np.clip((topo - YY + 2 * np.sin(XX / 11)), 0, 59).astype(int), XX][m]; im[m & (YY < topo - esp + 1.6)] = cor('#4a78a8')
        if t < 11.3:
            for k in range(12): u = (t * .9 + k / 12) % 1; x = 72 + k * 16; (x < fr) and cv2.line(im, (x, int(topo[x] + 34 - 30 * u)), (x + 3, int(topo[x] + 28 - 30 * u)), cor('#ffe070').tolist(), 2)
    if 9.1 < t < 11.3: x = 60 + 215 * pas; por(im, TUBO, x - 46 + 260 * (1 - rampa(t, 9.1, 9.5)) + 300 * rampa(t, 10.8, 11.2), topo[int(min(W - 1, x))] - 236)
    agua(im, t, 11.2, 14.4, topo, 1); curativo(im, topo, t, 14.6, 17.4)
    for k in range(6): x = 76 + k * 36; ator(im, t, NEU, [(14.0 + k * .12, (x, T.vy(x))), (15.3 + k * .1, (x + 6, T.epi[x] + 10)), (17.0, (x - 6, T.epi[x] + 4)), (18.2, (x, T.vy(x)))], 7, k)
    for k in range(3): x = 96 + k * 70; ator(im, t, MAC, [(14.8 + k * .15, (x, T.vy(x))), (16.2, (x + 4, T.epi[x] - 2)), (18.2, (x + 16, T.epi[x] - 6)), (19.6, (x, T.vy(x)))], 6, k)
    for k in range(6): x = 84 + k * 33; ator(im, t, FIBR, [(17.8 + k * .1, (x, 350)), (18.9, (x + 5, T.epi[x] + 16)), (22.4, (x - 4, T.epi[x] + 18)), (23.4, (x, 350))], 3, k)
    return im, dict(topo=topo, prof=prof, fundo=RE.fundo, n=RE.n, tt=RE.tt, g=RE.g)


CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 330, 1.0)), (3.7, (165, 270, 1.3)), (4.8, (165, 290, 1.15)), (6.2, (165, 270, 1.5)), (8.0, (165, 280, 1.35)), (9.4, (165, 290, 1.0)), (11.0, (165, 300, 1.05)), (12.6, (165, 300, 1.0)), (14.6, (165, 300, 1.05)), (16.4, (165, 290, 1.35)), (18.4, (165, 290, 1.2)), (20.6, (165, 275, 1.4)), (22.8, (165, 285, 1.3)), (24.4, (165, 300, 1.05)), (26.2, (165, 330, 1.0))]
RELOGIO = [(4.9, '>', 'CÂMERA LENTA'), (6.5, '>>', 'SEGUNDOS'), (9.1, '>>', 'MINUTOS'), (11.2, '>', 'CÂMERA LENTA'), (14.5, '>>', '10 A 20 MINUTOS'), (17.4, '>>', 'DIA 2'), (20.2, '>>', 'DIA 5'), (23.2, '>>', 'DIA 10'), (99, '>>', 'DIA 14')]
ETIQ = [(2.96, 3.6, 'EPIDERME', 'SEU ESCUDO', 20, 392, (110, 268)),
        (3.65, 5.0, 'FERRO A 200 GRAUS', 'UM TOQUE BASTA', 20, 392, lambda e, t: (150, e['topo'][150] - 6)),
        (5.1, 6.6, 'CÉLULAS', 'COZINHAM NA HORA', 20, 84, lambda e, t: (130, e['topo'][130] + 26)),
        (6.8, 8.9, 'O CALOR', 'CONTINUA DESCENDO', 20, 404, lambda e, t: (175, e['topo'][175] + e['prof'] * .8)),
        (11.5, 14.3, 'ÁGUA CORRENTE', 'LEVA O CALOR EMBORA', 20, 84, lambda e, t: (150, e['topo'][150] - 12)),
        (14.9, 16.2, 'GAZE LIMPA', 'PROTEGE SEM GRUDAR', 20, 84, lambda e, t: (165, e['topo'][165] - 12)),
        (16.3, 18.0, 'MACRÓFAGOS', 'LEVAM O QUE MORREU', 20, 404, (182, 292)),
        (19.0, 21.0, 'PELE NOVA', 'NASCE POR BAIXO', 20, 404, lambda e, t: (140, e['fundo'][140] - e['n'][140] / 2)),
        (21.2, 23.0, 'PELE QUEIMADA', 'SECA E SOLTA', 20, 84, lambda e, t: (190, e['topo'][190] + 12)),
        (24.0, 25.85, 'PELE FECHADA', 'USE PROTETOR SOLAR', 20, 404, lambda e, t: (165, e['topo'][165] + 14))]
AVISO = (9.35, 11.2, 'NÃO PASSE|PASTA DE DENTE!'); CLARAO = [3.38]; TREME = [(3.35, 4.4, 2)]
MUSICA = dict(seed=36, tom=0, bpm=112)
SONS = [(0, 'swish', .8), (.3, 'chia', 1.2, .7), (.4, 'ai', 1), (3.0, 'cai', 1, .35), (3.36, 'metal', .8), (3.4, 'chia', 1.3, 1.4), (4.9, 'bolhas', .9, 1.4), (6.8, 'estica', 1, 1.0), (7.9, 'estica', .8, .8), (9.5, 'mola', 1), (9.8, 'bolhas', .8, .9), (10.7, 'erro', .9), (11.2, 'agua', 1.1, 3.1), (12.4, 'gelo', .8), (13.3, 'gelo', .8), (15.0, 'toc', .6), (16.2, 'nhac', 1), (16.9, 'nhac', 1), (17.6, 'nhac', .8), (18.4, 'cresce', 1, 4.0), (22.3, 'tique', .8, .8), (23.3, 'rasga', .7, .5), (23.8, 'sobe', 1), (24.6, 'pronto', 1), (28.8, 'swish', .8)]
