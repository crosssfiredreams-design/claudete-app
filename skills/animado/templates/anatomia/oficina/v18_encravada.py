"""#18 Unha encravada: cortou o canto redondo, sobrou uma ponta que entra na carne. Virada: NÃO CORTE OS CANTOS! Certo: água morna, podólogo, corte reto."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Unha Encravada', 'ENCRAVADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(180)
BX, BY = 206, 330


def _banheiro():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#a8ecd8')
    for y in range(0, 380, 44):
        for x in range(0, FW, 44): ret(im, x, y, 42, 42, '#c4f6e6' if (x // 44 + y // 44) % 5 else '#ffd0dc', '#ffffff', '#7accb4')
    im[372:] = cor('#ffffff'); ret(im, 0, 368, FW, 8, '#ffffff', None, '#9ab8c8'); im[384:] = cor('#e4f0fa')
    for x, c in ((30, '#ff8ab0'), (70, '#ffd84a')): ret(im, x, 100, 32, 66, c, '#ffffff', '#8a5a7a'); ret(im, x + 9, 86, 14, 15, '#ffffff', None, '#8a9ab0'); ret(im, x + 6, 122, 20, 22, '#ffffff')
    ret(im, 16, 166, 104, 9, '#c98a50', '#ffd9a0', '#7a4a20'); [ret(im, 0, y, FW, 2, '#c8dcec') for y in (420, 462)]; return im
BAN = _banheiro()
def _dedao():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES['clara'][0]
    for x, y in ((96, 446), (60, 470)): carne(im, al, [(-60, y + 10, 34, x, y, 27), (x, y, 27, x + 34, y + 4, 24)], 'clara', 5)
    carne(im, al, [(-90, 380, 96, 30, 372, 76), (30, 372, 76, 130, 362, 64), (130, 362, 64, 186, 366, 56)], 'clara', 10, r); [cv2.line(im, (56 + a, 316 - a // 4), (64 + a, 344 - a // 4), cor(p[2]).tolist(), 2) for a in (0, 9, 18)]
    m, l, _ = volume(FW, FH, [(128, 326, 24, 204, 338, 30)], 6); m &= al & (FX_ < 226); u = cores('#c97a80', '#eaa8a8', '#f9cfc8', '#ffeae0')[np.digitize(l, [.4, .62, .85])]; im[m] = u[m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#8a4a48'); w = m & ~b & (FX_ > 212); im[w] = cor('#fffaf0'); return (im, al), m
DEDAO, UNHA = _dedao()
def _cortador(ab):
    """cortador de unha apontado para a esquerda; o corte fica em (8, 70)."""
    im, al = vazio(210, 140); ac = ['#5a6684', '#8f9cb8', '#c8d2e6', '#f4f8ff']; forma(im, al, [(6, 64 - ab), (22, 48 - ab), (60, 40 - ab * .5), (206, 56), (206, 66), (60, 62 - ab * .4), (18, 68 - ab)], ac, '#1c2236', 9, 1.5); forma(im, al, [(6, 74 + ab), (18, 72 + ab), (60, 78 + ab * .4), (206, 70), (206, 82), (60, 100 + ab * .5), (22, 92 + ab)], ac, '#1c2236', 9, 1.5)
    tubo(im, [(44, 40 - ab), (206, 10 - ab * .3)], 13, '#1c2236', '#e8404a', '#ffa09a'); tubo(im, [(48, 32 - ab), (48, 104 + ab * .5)], 7, '#1c2236', '#aeb9cf', None); al |= im.any(2); return im, al
CO = [_cortador(v) for v in (0, 8, 14)]; NM = ruido(FW, FH, 4, 4, rng)
def cx(te):
    if te < 0: return float(chaves(te, [(-4, 320), (-2.2, 320), (-1.0, 220), (-.5, 226), (0, 208)]))
    return float(chaves(te, [(0, 208), (.26, 196), (.5, 198), (1.3, 330)]))


def cena(te):
    im = BAN.copy(); s = ((FX_ - 120) / 160.) ** 2 + ((FY_ - 440) / 12.) ** 2 < 1; im[s] = (im[s] * .8).astype(np.uint8); d = DEDAO[0].copy(); v = rampa(te, .4, 2.0) if te > 0 else 0
    if te > .3 and te < 15: c = UNHA & (FX_ + (FY_ - 330) * -.7 > 214); d[c] = PELES['clara'][0][3] if not isinstance(PELES['clara'][0][3], str) else cor(PELES['clara'][0][3])
    if v > 0:
        q = np.hypot((FX_ - 212) / 46., (FY_ - 322) / 42.) + (NM - .5) * .3; pintura(d, DEDAO[1] & (q < 1.2), '#e8203a', np.clip(1.2 - q, 0, 1) * .95 * v); k = DEDAO[1] & (np.hypot((FX_ - 214) / 13., (FY_ - 318) / 11.) < v); d[k] = cor('#ffe9a0'); d[k & (np.hypot((FX_ - 214) / 9., (FY_ - 318) / 7.) < v)] = cor('#fffbe0')
        for k in range(2): L = 40 * rampa(te, 1.2 + k * .2, 2.3); L > 3 and tubo(d, [(222 - k * 9 + 1.5 * sen(z / 7.), 330 + z) for z in np.arange(0, L, 3)], 4, '#7a0f22', '#d8203a', '#ff8a92')
        d[~DEDAO[1]] = 0
    por(im, (d, DEDAO[1]), treme(te, 3), 0); x = cx(te)
    if x < 320: por(im, CO[0 if .24 < te < .6 else 1 if te > -.12 and te < .24 else 2], x, 262)
    if .28 < te < 1.2: u = (te - .28) / .9; q = cv2.boxPoints(((float(206 + 30 * u), float(306 - 150 * u + 210 * u * u)), (18, 8), 500 * u)).astype(np.int32); cv2.fillPoly(im, [q], cor('#fffaf0').tolist()); cv2.polylines(im, [q], True, cor('#8a4a48').tolist(), 2)
    impacto(im, te, .28, 210, 326, 48, 12); return im


CAM_FORA = [(-4, (170, 340, 1.8)), (-2.8, (170, 334, 1.6)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (196, 326, 1.8)), (2.4, (206, 324, 2.4))]
ALVO = (212, 324); BATE = (.3, 4); GRITO = (.34, 1.05, 'TLEC!', 176, 190, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro: placa da unha à esquerda, dobra de pele à direita
T = Tecido(181, casca=12, epi=54, derme=118, gord=56, fundo='osso', suor=(), vaso=124, nervo=158); XC = 206; FIM = 356; DOB = -34 * np.exp(-((X - 270) / 46.) ** 2); UN = 34
def _pl():
    im = np.empty((H, W, 3), np.uint8); im[:] = cor('#f4d8c4'); n = ruido(W, H, 30, 1.5, rng); im[n > .56] = cor('#fff0e0'); im[n < .42] = cor('#e2b8a4'); im[np.abs((n * 9) % 1 - .5) < .05] = cor('#c98f80'); return im
PL = _pl(); CORT = _cortador(12); CORT = tuple(np.kron(a, np.ones((2, 2) + ((1,) if a.ndim == 3 else ()), a.dtype)) for a in CORT); PINC = pinca()
def tip(t): return float(chaves(t, [(2.95, 214), (3.7, 240), (4.2, 268), (6.6, 312), (8.2, 316), (8.7, 346), (12.6, 346), (13.3, 220)]))


def frente(im, t, e):
    topo = e['topo'][60] + 2; fim_x = 186. if t < 14 else 186 + 40 * rampa(t, 18, 24); m = (YY < topo) & (YY >= topo - UN) & (XX < fim_x + 3 * np.sin(YY / 5.)); y = tip(t)
    if t < 13.35:                                                            # espícula curva que desce
        lev = -60 * rampa(t, 12.7, 13.3); L = max(8., y - topo + 24); q = [(170, topo - UN + 1), (188, topo - UN + 5), (204, topo - UN + 18), (212, topo - UN + 34 + L * .3), (209, y), (204, y), (194, topo + L * .34), (182, topo + 1), (170, topo - 1)]; k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.array(q, np.int32)], 1); m |= k > 0
    im[m] = PL[m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#8a4a48'); im[m & (YY < topo - UN + 4) & (YY > topo - UN + 1)] = (255, 252, 246)


def depois(im, t, e):
    top = e['topo'][60] + 2
    if 7.2 < t < 9.3:                                                        # cortador tirando mais canto
        x = float(chaves(t, [(7.2, 360), (7.8, 186), (8.2, 176), (8.6, 176), (9.3, 380)])); por(im, CORT, x, top - 196)
    if 4.6 < t < 13:                                                         # pus e bactérias
        f = rampa(t, 5.4, 8.6) * (1 - rampa(t, 11, 13)); q = np.hypot((XX - 212) / 40., (YY - 300) / 56.); pintura(im, (q < 1) & (YY > e['topo']), '#f4f0a0', np.clip(1 - q, 0, 1) * .85 * f)
    for k in range(16): a = 4.6 + (k * 7 % 16) * .16; ator(im, t, BAC, [(a, (214, 226)), (a + .8, (206 + (k % 5 - 2) * 9, 262 + (k * 13) % 60)), (10.6 + k * .06, (210 + (k % 5 - 2) * 11, 266 + (k * 17) % 64)), (11.5 + k * .06, (216, 150))], 8, k)
    for k in range(5): x = 176 + k * 18; ator(im, t, NEU, [(6.0 + k * .15, (x, T.vy(x))), (7.2 + k * .15, (190 + k * 11, 330 - (k % 2) * 40)), (11.4, (186 + k * 13, 322 - (k % 2) * 30)), (12.8, (x, T.vy(x)))], 7, k)
    agua(im, t, 9.6, 12.0, e['topo'] - 8, 130, '#7ad8e8')
    if 9.9 < t < 11.8: [cv2.polylines(im, [np.array([(x + 6 * sen(y / 9 + t * 5), y - 30 * ((t * 1.5) % 1)) for y in range(110, 180, 6)], np.int32)], False, cor('#e8f8ff').tolist(), 2) for x in range(50, 300, 46)]
    if 12.0 < t < 14.0: y = float(chaves(t, [(12.0, -330), (12.6, 0), (12.8, 0), (13.35, -90), (14.0, -400)])); por(im, PINC, XC - 58, top - 16 - 292 + y)
    if 13.3 < t < 14.0: u = (t - 13.3) / .7; cv2.fillPoly(im, [np.array([(200, top - 110 - 300 * u), (214, top - 106 - 300 * u), (208, top - 10 - 300 * u)], np.int32)], cor('#fff0e0').tolist())
    if t > 24: x = int(186 + 40 * rampa(t, 18, 24)); [cv2.line(im, (x + 6, int(y)), (x + 6, int(y) + 6), cor('#7df3ff').tolist(), 3) for y in range(int(top - 70), int(top + 4), 11)]
F = Ferida(T, [(2.95, 214), (3.7, 240), (4.2, 268), (6.6, 312), (8.2, 316), (8.7, 350), (13, 350)], FIM, xs=(XC,), larg=15, boca=1.5, bico=60, obj=None, entra=3.95, estica=16, nivel=[(4.4, 340), (6.6, 280), (8.6, 256), (10, 250)], incha=16, frente=frente, depois=depois, topo_extra=lambda t: DOB, dor_=(4.0, 11.8), neu=4, mac=4); mundo = F.mundo
CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 320, 1.0)), (4.2, (180, 270, 1.35)), (6.0, (180, 285, 1.3)), (7.2, (165, 260, 1.0)), (9.2, (165, 260, 1.0)), (12.0, (165, 250, 1.0)), (13.6, (165, 260, 1.1)), (15.0, (180, 290, 1.4)), (17.0, (180, 290, 1.4)), (20.0, (180, 290, 1.35)), (22.6, (175, 270, 1.25)), (24.4, (165, 270, 1.05)), (26.2, (165, 340, 1.0))]
RELOGIO = [(4.2, '>', 'CÂMERA LENTA'), (7.1, '>>', 'DIAS'), (9.4, '>', 'O ERRO'), (12.1, '>', '20 MINUTOS'), (14.0, '>', 'NO PODÓLOGO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'UNHA', 'DURA COMO UM CHIFRE', 20, 404, lambda e, t: (110, e['topo'][60] - 14)), (4.3, 5.7, 'PONTA', 'ENTRA NA CARNE', 20, 404, lambda e, t: (206, min(300, e['tip'] - 10))), (5.9, 7.1, 'PUS', 'BACTÉRIAS E DEFESA', 20, 404, (214, 306)), (10.0, 11.8, 'ÁGUA MORNA', 'AMOLECE A UNHA', 20, 404, lambda e, t: (110, e['topo'][60] - 14)), (12.2, 13.4, 'PODÓLOGO', 'TIRA A PONTA', 20, 404, lambda e, t: (204, 230))] + cura_etiq(FIM, ('CORTE SEMPRE RETO', 'E NUNCA CURTO DEMAIS'), x=XC, nomes=[('PLAQUETAS', 'GRUDAM NAS BORDAS'), ('FIBRINA', 'COSTURA O BURACO'), ('MACRÓFAGOS', 'LIMPAM O PUS'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('UNHA NOVA', 'CRESCE POR CIMA')])
AVISO = (7.4, 9.4, 'NÃO CORTE|OS CANTOS!'); CLARAO = [8.3]; TREME = [(4.0, 4.6, 2), (8.3, 9.0, 4)]
MUSICA = dict(seed=118, tom=5, bpm=120)
SONS = [(0, 'swish', .7, .28), (.28, 'crac', 1.1), (.3, 'metal', .7), (.6, 'ai', 1), (3.2, 'estica', .8, .7), (3.95, 'crava', 1), (4.6, 'bacteria', 1), (5.4, 'bolhas', .7, 1.4), (6.0, 'impacto', .3), (6.7, 'impacto', .3), (7.7, 'metal', .8), (8.25, 'crac', 1.1), (8.35, 'erro', 1), (8.6, 'crava', .9), (9.7, 'agua', 1, 2), (12.6, 'toc', .7), (12.9, 'estica', .8, .4), (13.3, 'mola', .8)] + CURA_SOM + [(28.2, 'swish', .6, .6)]
