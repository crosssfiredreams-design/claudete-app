"""#8 Martelada no dedo: o sangue fica preso embaixo da unha. Virada: NÃO FURE! Certo: gelo; a unha nova empurra a mancha."""
from base import *

NOME, LESAO, DEPOIS = 'Martelada no Dedo', 'UNHA ROXA', '6 MESES DEPOIS'
rng = np.random.default_rng(88)
UX, UY = 146, 330


# ------------------------------------------------------------ fora: oficina
def _oficina():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#8fd0c0')
    for x in range(0, FW, 50): im[:, x:x + 2] = cor('#6fb4a4'); im[:, x + 2:x + 4] = cor('#a8e4d4')
    ret(im, 10, 40, 280, 190, '#e8b878', '#ffdca8', '#a87440')
    for y in range(52, 226, 16):
        for x in range(22, 284, 16): cv2.circle(im, (x, y), 2, cor('#b8844c').tolist(), -1)
    tubo(im, [(46, 70), (46, 140)], 7, '#4a1a10', '#e0503a', '#ff9a80'); tubo(im, [(46, 140), (46, 186)], 4, '#2b3346', '#c8d2e6', '#ffffff')      # chave de fenda
    cv2.ellipse(im, (98, 84), (17, 17), 0, 0, 360, cor('#2b3346').tolist(), 11); cv2.ellipse(im, (98, 84), (17, 17), 0, 0, 360, cor('#aeb9cf').tolist(), 7); ret(im, 90, 60, 17, 14, '#e8b878'); tubo(im, [(98, 102), (98, 188)], 9, '#2b3346', '#aeb9cf', '#f4f8ff')
    q = np.array([(136, 74), (262, 74), (262, 104), (136, 132)], np.int32); cv2.fillPoly(im, [q], cor('#c8d2e6').tolist()); cv2.polylines(im, [q], True, cor('#2b3346').tolist(), 2)
    for x in range(140, 260, 8): y = 131 - (x - 136) * 28 // 126; cv2.fillPoly(im, [np.array([(x, y), (x + 8, y - 2), (x + 4, y + 7)], np.int32)], cor('#8f9cb8').tolist())
    ret(im, 256, 66, 26, 48, '#4aa3c7', '#9fe0f4', '#27607f')
    for k, (x, c, c2, c3) in enumerate(((30, '#f2b33d', '#ffe08a', '#a86a1a'), (92, '#e8694a', '#ffa98a', '#98321f'), (232, '#7dbb5b', '#c0ec98', '#44762c'))): ret(im, x, 262, 46, 62, c, c2, c3); ret(im, x - 2, 256, 50, 9, '#f4f8ff', '#ffffff', '#8f9cb8'); ret(im, x + 6, 280, 34, 24, '#fff8ea')
    n = ruido(FW, 180, 42, 2, rng); t = cores('#c98a50', '#dda468', '#b0733c')[np.digitize(n, [.42, .6])]; t[np.abs((n * 9) % 1 - .5) < .06] = cor('#8a5426'); im[322:500] = t[:178]; ret(im, 0, 320, FW, 5, '#ffd9a0'); im[404:] = (im[404:] * .8).astype(np.uint8); ret(im, 0, 404, FW, 4, '#7a4a20'); return im
OFI = _oficina()


def _polegar():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1
    for y, x in ((410, 40), (392, 66)): carne(im, al, [(-40, y + 20, 34, x, y, 24), (x, y, 24, x + 42, y - 14, 20)], 'clara', 4)
    carne(im, al, [(-70, 420, 66, 20, 384, 44), (20, 384, 44, 96, 350, 36), (96, 350, 36, 168, 344, 31)], 'clara', 8, r); p = PELES['clara'][0]
    for a in (0, 7, 14): cv2.line(im, (62 + a, 330 - a // 3), (70 + a, 350 - a // 3), cor(p[2]).tolist(), 1)
    return im, al
POLE = _polegar(); UM = volume(FW, FH, [(122, 324, 15, 174, 326, 17)], 4); UNHA = UM[0] & POLE[1]


def _martelo():
    im, al = vazio(330, 330); carne(im, al, [(70, 146, 11, 340, 100, 13)], k=3, tons=['#7a4420', '#a8662c', '#d09048', '#f4c07c'], borda='#3a1c0a')
    ac = ['#4a5470', '#7f8aa8', '#aeb9cf', '#dfe8f6']                         # cabeça inteiriça: unha em cima, olho no meio, face larga embaixo
    forma(im, al, [(56, 92), (80, 92), (88, 122), (94, 126), (94, 164), (86, 170), (86, 180), (98, 186), (98, 206), (42, 206), (42, 186), (54, 180), (54, 170), (46, 164), (46, 126), (52, 122)], ac, '#1c2236', 20)
    cv2.line(im, (47, 127), (93, 127), cor('#4a5470').tolist(), 1); cv2.line(im, (47, 163), (93, 163), cor('#4a5470').tolist(), 1); cv2.line(im, (44, 200), (96, 200), cor('#4a5470').tolist(), 1); return im, al
MART = _martelo()


def altm(te):
    if te < 0: return float(chaves(te, [(-4, 330), (-2.0, 330), (-1.1, 196), (-.5, 206), (0, 96)]))
    if te < .3: return 96 * (1 - (te / .3) ** 1.8)
    return float(chaves(te, [(.3, 0), (.4, 14), (.55, 6), (1.0, 330)]))


def cena(te):
    im = OFI.copy(); a = altm(te); am = 1 if te < .3 else 1 + .0; treme = 4 * sen((te - .3) * 70) * math.exp(-(te - .3) * 4) if .3 < te < 1.6 else 0; ty = 6 * rampa(te, .28, .33) * (1 - rampa(te, .4, .7)) if te > 0 else 0
    d = POLE[0].copy(); v = rampa(te, .45, 1.9) if te > 0 else 0; l = UM[1]; un = cores('#c97a80', '#eaa8a8', '#f9cfc8', '#ffeae0')[np.digitize(l, [.4, .62, .85])]
    if v > 0:                                                                # mancha roxa cresce
        q = np.hypot((FX_ - 146) / 34, (FY_ - 326) / 20) + (NQ - .5) * .5; k = UNHA & (q < v * 1.25); un[k] = cores('#3a1048', '#5a1a68', '#7a2f88', '#a860b0')[np.digitize(l, [.4, .62, .85])][k]; q = np.hypot((FX_ - 146) / 58, (FY_ - 330) / 40); pintura(d, POLE[1] & (q < 1), '#e8303f', np.clip(1.15 - q, 0, 1) * .6 * v)
    d[UNHA] = un[UNHA]; b = UNHA & (cv2.erode(UNHA.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); d[b] = cor('#8a4a48'); m = UNHA & (FX_ > 176) & ~b; d[m] = cor('#fffaf0')
    s = ((FX_ - 90) / 120.) ** 2 + ((FY_ - 392) / 12.) ** 2 < 1; im[s] = (im[s] * .65).astype(np.uint8)
    ret(im, 214, 350 - 44, 6, 52, '#aeb9cf', '#ffffff', '#4a5470'); ret(im, 209, 302, 16, 5, '#dfe8f6', '#ffffff', '#4a5470')                       # o prego que ele queria acertar
    por(im, (d, POLE[1]), treme, ty)
    if a < 325: por(im, girar(MART, -a * .11, 300, 108), 76, 112 - a)
    if .5 < te < 2.3:
        for k in range(5): g = te * 5 + k * 1.2566; colar(im, ESTR[k % 2], 146 + 74 * cos(g), 268 + 13 * sen(g))
    if -.35 < te < .28:
        for k in range(6): x = 96 + k * 19; cv2.line(im, (x, int(210 - a)), (x, int(160 - a - k * 7 % 20)), (255, 255, 255), 2)
    impacto(im, te, .28, 146, 312, 56, 14); return im
NQ = ruido(FW, FH, 4, 4, rng)

CAM_FORA = [(-4, (140, 318, 2.1)), (-2.8, (140, 318, 1.8)), (-1.6, (152, 260, 1.0)), (.7, (152, 260, 1.0)), (1.5, (142, 312, 1.8)), (2.4, (146, 322, 2.6))]
ALVO = (150, 326); BATE = (.3, 8); GRITO = (.34, 1.0, 'POU!', 178, 190, '#ff4a3a'); MIRA = 60

# ------------------------------------------------------------ dentro: unha, leito, osso
T = Tecido(51, casca=4, epi=22, derme=118, gord=26, suor=(), vaso=86, nervo=112, papila=5); XC = 165; UN = 46                                   # espessura da unha
def _unha():
    im = np.empty((H, W, 3), np.uint8); im[:] = cor('#f4d8c4'); n = ruido(W, H, 30, 1.5, rng); im[n > .56] = cor('#fff0e0'); im[n < .42] = cor('#e2b8a4'); im[np.abs((n * 9) % 1 - .5) < .05] = cor('#c98f80'); return im
RU = ruido(W, H, 7, 3, rng); PLACA = _unha(); TOPO0 = T.sup - UN; BASEU = T.im.copy(); _m = (YY < T.sup) & (YY >= TOPO0); BASEU[_m] = PLACA[_m]; BASEU[_m & (YY < TOPO0 + 2)] = (255, 250, 242); BASEU[_m & (YY > T.sup - 2)] = cor('#a8606a')
CEL = monte(rng, 40, 292, 176, 262, 7.8, 6.2); FIO = fios(rng, 26, 80, 250, 40)
JATO = [(rng.uniform(4.3, 8.4), rng.choice([110, 165, 218]), rng.uniform(-34, 34), int(rng.integers(0, 6))) for _ in range(120)]
FERRO = np.empty((260, W, 3), np.uint8); FERRO[:] = cores('#7f8aa8', '#aeb9cf', '#c8d2e6')[np.digitize(ruido(W, 260, 30, 1.4, rng), [.42, .6])]; FERRO[248:] = cor('#dfe8f6'); FERRO[257:] = cor('#1c2236')


def mundo(t):
    bate = rampa(t, 3.45, 3.62) * (1 - rampa(t, 4.0, 4.6)); d = 34 * bate * np.exp(-np.abs((X - XC) / 112.) ** 3); alto = float(chaves(t, [(4.2, 0), (5.4, 13), (7.2, 28), (9.4, 36), (9.95, 36), (10.5, 20), (12.4, 17), (15.5, 15), (25, 13)]))
    if 5 < t < 9.9: alto += 1.4 * max(0, sen(t * 9))                          # lateja
    anda = float(chaves(t, [(15.6, 0), (19, 90), (23.2, 235), (24.4, 340)])) if t > 15.6 else 0.; g = alto * np.exp(-np.abs((X - XC - anda) / 92.) ** 3.2)
    topo = TOPO0 + d - g; bx = T.sup + d; M = Mapa(BASEU, [TOPO0, T.sup, T.sup, T.epi, T.gord, T.fun], [topo, bx - g, bx, T.epi + d * .85, T.gord + d * .3, T.fun]); im = M.im
    roto = 3.62 < t < 14; corrente(im, t, M, T.vy, vel=46 - 26 * GELO_F(t)); pintura(im, YY > bx, '#ff2f45', np.clip(1.1 - np.hypot((XX - XC) / 120., (YY - 300) / 90.), 0, 1) * .5 * rampa(t, 4.4, 7) * (1 - rampa(t, 14, 18)))
    if anda > 0:                                                             # unha nova, mais clara, vem da raiz (esquerda)
        m = (YY >= topo) & (YY < bx - g) & (XX < anda - 40); pintura(im, m, '#fff4ea', .45 * (1 - rampa(t, 24.5, 26))); k = np.abs(XX - anda + 40) < 2; im[(YY >= topo) & (YY < bx - g) & k] = cor('#ff9aa0')
        for k in range(4):
            u = (t * .9 + k / 4) % 1; x = 20 + k * 70 + int(40 * u); 0 <= x < W - 14 and t < 24 and cv2.polylines(im, [np.array([(x, int(topo[x]) + 14), (x + 9, int(topo[x]) + 22), (x, int(topo[x]) + 30)], np.int32)], False, cor('#e87a86').tolist(), 2)
    if roto:                                                                 # alças rompidas
        for x in (132, 174, 216):
            y = M.y(x, T.epi[x] + 9); r = 7
            for a in range(5): b = -pi + .5 + a * .53; cv2.line(im, (x, int(y)), (int(x + cos(b) * r), int(y + sen(b) * r)), cor('#ffb0b8').tolist(), 1)
            cv2.circle(im, (x, int(y)), 4, cor('#e2354a').tolist(), -1)
        for t0, x, dx, s in JATO:
            u = (t - t0) / .7
            if 0 < u < 1: x1 = x + dx * u; i = int(x1); colar(im, HEM[s], x1, mistura(M.y(x, T.epi[int(x)] + 6), bx[i] - g[i] * .5, u))
    if g.max() > .8 and M.vao:
        velho = 0 if t < 13.6 else 1; encher(im, t, M.vao[0], [(x + anda, y, a, f) for x, y, a, f in CEL] if anda else CEL, HEM if not velho else HEM_ROXA if t < 16 else HEM_SECA, linear(t, 4.2, 5.6), 1 - rampa(t, 12.5, 14), '#7a0c26' if not velho else '#3a1030', '#2a0412')
        m = (YY >= topo) & (YY < bx - g) & (g > 4)[None]; pintura(im, m, '#8a1a50' if t < 13 else '#4a1a58', np.clip(g[None] / 36 + (RU - .5) * .55, 0, 1) * .36)
    dor(im, t, 3.7, 9.8, M, T.ny, XC); fr = GELO_F(t)
    if 9.95 < t < 15.5:                                                      # furo na unha
        m = (np.abs(XX - XC) < 4) & (YY >= topo - 1) & (YY < bx - g + 1); im[m] = cor('#5c0d22')
        if t < 11.2:
            for k in range(80):
                u = (t - 9.95 - (k * 7 % 23) * .035) / .7
                if 0 < u < 1: a = -pi / 2 + (k % 11 - 5) * .12; cv2.circle(im, (int(XC + cos(a) * 170 * u), int(topo[XC] + sen(a) * 180 * u + 200 * u * u)), 1 + k % 3, cor(['#c41a38', '#e2354a', '#7a0c26'][k % 3]).tolist(), -1)
    if 9.2 < t < 11.0: y = float(chaves(t, [(9.25, -340), (9.75, -40), (9.95, 28), (10.25, 24), (10.95, -360)])); por(im, CLIPE, XC - 29, topo[XC] - 322 + y)
    for k in range(7): x = 118 + k * 16; a = 10.6 + k * .13; fim = 13.7 + k * .16; ator(im, t, BAC, [(a, (XC, 90)), (a + .5, (XC, topo[XC] + 14)), (a + 1.0, (x, bx[x] - 9)), (fim, (x, bx[x] - 7))], 8, k)
    for k in range(5): x = 104 + k * 30; ator(im, t, NEU, [(12.7 + k * .1, (x, T.vy(x))), (13.8 + k * .12, (x + 4, bx[x] + 14)), (15.2, (x, bx[x] + 10)), (16.3, (x, T.vy(x)))], 7, k)
    if 2.9 < t < 5.2:                                                        # cabeça do martelo
        y = float(chaves(t, [(2.95, -300), (3.45, -4), (3.6, 34), (4.0, 34), (4.25, 20), (4.9, -330)])); yb = TOPO0[XC] + y + 1; b = np.abs(XX - XC) < 128 - np.clip((YY - yb + 8), 0, 8); iy = (YY - yb + 259).astype(int); m = (YY < yb) & (iy >= 0) & b; im[m] = FERRO[np.clip(iy, 0, 259).astype(int), XX][m]; e = m & (np.abs(XX - XC) > 122); im[e] = cor('#1c2236')
    lascas(im, t, 3.6, 40, XC, T.sup[XC] - 40, ('#fff0e0', '#f4d8c4', '#ffe066'), 1.2, .8, larg=120); gelo(im, topo, t, 11.6, 13.9); esfria(im, topo, fr, t)
    for k in range(3): x = 110 + k * 55; ator(im, t, MAC, [(14.6 + k * .15, (x, T.vy(x))), (15.8, (x + 10, bx[x] + 13)), (18.6, (x + 60, bx[min(W - 1, x + 60)] + 12)), (20.0, (x + 60, T.vy(x + 60)))], 6, k)
    return im, dict(topo=topo, bx=bx, g=g, anda=anda)


def GELO_F(t): return rampa(t, 12.1, 12.8) * (1 - rampa(t, 13.9, 14.7))
def _cl():
    im, al = vazio(60, 330); cv2.fillPoly(im, [np.array([(24, 0), (34, 0), (34, 300), (29, 324), (24, 300)], np.int32)], cor('#b9c4d8').tolist()); al |= im.any(2); im[:, 26:28][al[:, 26:28]] = 255; im[250:][al[250:]] = cor('#ff9a3a'); im[290:][al[290:]] = cor('#ffe070'); b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#2b3346'); return im, al
CLIPE = _cl()

CAM = [(2.2, (165, 310, 1.2)), (3.0, (165, 310, 1.0)), (3.6, (165, 270, 1.15)), (4.6, (165, 270, 1.3)), (6.2, (165, 250, 1.55)), (8.4, (165, 260, 1.2)), (9.4, (165, 240, 1.05)), (10.8, (165, 240, 1.1)), (11.8, (165, 230, 1.0)), (14.0, (165, 230, 1.0)), (15.4, (165, 250, 1.35)), (18.0, (165, 260, 1.15)), (22.5, (165, 260, 1.15)), (24.6, (165, 280, 1.0)), (26.2, (165, 310, 1.0))]
RELOGIO = [(4.4, '>', 'CÂMERA LENTA'), (6.2, '>>', 'SEGUNDOS'), (9.2, '>>', 'MINUTOS'), (11.4, '>', 'CÂMERA LENTA'), (11.95, '>>', 'HORAS'), (14.1, '>', '15 MINUTOS'), (16.4, '>>', 'DIA 7'), (18.8, '>>', 'MÊS 1'), (21.3, '>>', 'MÊS 3'), (99, '>>', 'MÊS 6')]
ETIQ = [(2.96, 3.6, 'UNHA', 'PLACA DE QUERATINA', 20, 392, lambda e, t: (110, e['topo'][110] + 20)),
        (3.7, 4.9, 'MARTELO', 'ESMAGA OS VASOS', 20, 392, lambda e, t: (132, e['bx'][132] + 30)),
        (5.0, 6.7, 'SANGUE PRESO', 'NÃO TEM POR ONDE SAIR', 20, 404, lambda e, t: (150, e['bx'][150] - e['g'][150] / 2)),
        (6.9, 9.0, 'PRESSÃO', 'POR ISSO LATEJA', 20, 404, lambda e, t: (200, e['bx'][200] + 100)),
        (11.95, 14.0, 'GELO NO PANO', 'FECHA OS VASOS', 20, 404, lambda e, t: (120, T.vy(120))),
        (14.4, 16.2, 'FICA ROXA', 'SANGUE VELHO E SECO', 20, 84, lambda e, t: (165, e['bx'][165] - e['g'][165] / 2)),
        (16.6, 18.7, 'UNHA NOVA', 'NASCE NA RAIZ', 20, 404, lambda e, t: (max(66, min(270, e['anda'] - 60)), e['topo'][66] + 24)),
        (18.9, 21.0, 'ELA EMPURRA', '3 MM POR MÊS', 20, 84, lambda e, t: (max(66, min(270, e['anda'] - 60)), e['topo'][66] + 20)),
        (21.2, 23.2, 'A MANCHA', 'SAI PELA PONTA', 20, 404, lambda e, t: (min(276, 90 + e['anda']), e['bx'][276] - 3)),
        (24.0, 25.85, 'UNHA NOVINHA', 'TROCA COMPLETA', 20, 404, lambda e, t: (165, e['topo'][165] + 20))]
AVISO = (9.3, 11.1, 'NÃO FURE!'); CLARAO = [3.6, 9.95]; TREME = [(3.58, 4.4, 5), (9.95, 10.6, 3)]
MUSICA = dict(seed=58, tom=1, bpm=128)
SONS = [(0, 'cai', 1, .28), (.3, 'impacto', 1), (.3, 'metal', 1), (.45, 'ai', 1), (3.0, 'cai', 1, .45), (3.6, 'impacto', 1), (3.6, 'metal', 1), (4.4, 'bolhas', 1, 2.6), (7.0, 'impacto', .3), (7.7, 'impacto', .3), (8.4, 'impacto', .3), (9.3, 'swish', 1), (9.9, 'chia', .8, .5), (9.95, 'erro', 1), (10.8, 'bacteria', 1), (12.1, 'toc', .7), (12.4, 'gelo', 1), (13.2, 'gelo', .8), (14.0, 'nhac', 1), (14.6, 'nhac', .9), (15.8, 'cresce', 1, 7.2), (18.6, 'tique', .7, 1), (21.0, 'tique', .7, 1), (23.6, 'sobe', 1), (24.2, 'pronto', 1), (29.0, 'sobe', .8, .5)]
