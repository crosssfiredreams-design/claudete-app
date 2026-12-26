"""#28 Cotonete no ouvido: empurra a cera, fura o tímpano. Virada: NÃO ENFIE NADA! Certo: médico; o tímpano fecha; a cera sai sozinha."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Cotonete no Ouvido', 'TÍMPANO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(280)
BX, BY = 168, 290


def _orelha():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#5ad0c0'); [cv2.fillPoly(im, [np.array([(168, 290), (168 + 700 * cos(k * .349), 290 + 700 * sen(k * .349)), (168 + 700 * cos(k * .349 + .17), 290 + 700 * sen(k * .349 + .17))], np.int32)], cor('#7ae4d4').tolist()) for k in range(18)]
    al = np.zeros((FH, FW), bool); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .06; p, b = PELES['morena']; carne(im, al, [(-60, 60, 236, -50, 420, 214)], 'morena', 14, r)      # lado do rosto
    cab = np.zeros((FH, FW), bool); forma(im, cab, [(-20, -40), (150, -40), (168, 60), (150, 130), (110, 150), (96, 210), (60, 250), (-20, 240)], ['#1c0e0a', '#341a10', '#4a2818', '#6a3c24'], '#0a0402', 40)
    for k in range(30): x = int(rng.integers(0, 150)); y = int(rng.integers(0, 150)); cv2.line(im, (x, y), (x - 6, y + 34), cor('#6a3c24').tolist(), 2)
    forma(im, al, [(92, 226), (96, 160), (136, 116), (196, 108), (246, 140), (262, 200), (250, 262), (226, 310), (212, 356), (176, 396), (132, 392), (112, 350), (104, 300)], p, b, 44, 3)
    o = np.zeros((FH, FW), bool); forma(im, o, [(126, 240), (128, 184), (158, 148), (200, 146), (228, 178), (230, 222), (212, 264), (196, 304), (170, 330), (146, 318), (134, 284)], [p[0], p[1], p[1], p[2], p[2], p[3]], b, 30, 3)
    forma(im, o, [(150, 214), (170, 180), (200, 180), (212, 204), (200, 236), (196, 268), (206, 210), (186, 200), (166, 214), (160, 236)], p, p[0], 14, 2)
    cv2.ellipse(im, (BX, BY), (23, 27), 0, 0, 360, cor(p[0]).tolist(), -1); cv2.ellipse(im, (BX + 2, BY + 2), (18, 22), 0, 0, 360, cor('#2a0c0a').tolist(), -1); cv2.ellipse(im, (BX + 4, BY + 5), (12, 15), 0, 0, 360, cor('#120404').tolist(), -1); forma(im, o, [(108, 250), (130, 256), (148, 272), (154, 290), (142, 306), (112, 316)], p, p[1], 26, 3); return im
ORE = _orelha()
def _cot():
    """cotonete na diagonal: ponta em (22, 178)."""
    im, al = vazio(240, 200); tubo(im, [(40, 164), (232, 10)], 9, '#2a5a9a', '#8ac0ff', '#e4f2ff'); al |= im.any(2); carne(im, al, [(28, 172, 17, 62, 146, 14)], k=5, tons=['#a8b4cc', '#d4dcea', '#f4f8ff', '#ffffff'], borda='#5a6684'); return im, al
COT = _cot()
def d_(te):
    if te < 0: return float(chaves(te, [(-4, 210), (-2.2, 210), (-1.1, 52), (-.5, 58), (0, 34)]))
    return float(chaves(te, [(0, 34), (.3, -14), (.6, -8), (.9, -12), (1.5, 210)]))


def cena(te):
    im = ORE.copy(); d = d_(te); v = rampa(te, .3, 1.6) if te > 0 else 0
    if v > 0:
        q = np.hypot((FX_ - BX) / 74., (FY_ - BY) / 74.); m = (np.hypot((FX_ - 180) / 88., (FY_ - 250) / 150.) < 1); pintura(im, m & (q < 1), '#ff2030', np.clip(1.1 - q, 0, 1) * .7 * v)
        for k in range(2): L = (64 - 22 * k) * rampa(te, .9 + k * .2, 2.2); L > 3 and tubo(im, [(BX - 5 + k * 9 + 2 * sen(z / 9.), BY + 12 + z) for z in np.arange(0, L, 3)], 5, '#7a0f22', '#d8203a', '#ff8a92')
    if d < 205:
        s = COT[0], COT[1].copy(); x, y = BX + d * .78 - 22, BY - d * .62 - 178
        if te > .22 and te < 1.2: yy, xx = np.mgrid[0:200, 0:240]; a, b = xx + x - BX, yy + y - BY; s[1][a * .78 - b * .62 < -9 + (a * .62 + b * .78) ** 2 / 22.] = False
        por(im, s, x, y)
    if .35 < te < 1.6: [cv2.ellipse(im, (BX, BY), (int(34 + 50 * u), int(40 + 56 * u)), 0, 0, 360, cor('#ffe04a').tolist(), 3) for u in ((te * 1.7) % 1, (te * 1.7 + .5) % 1)]
    if -.3 < te < .28: [cv2.line(im, (int(BX + 120 + k * 12), int(BY - 150 + k * 16)), (int(BX + 86 + k * 12), int(BY - 122 + k * 16)), (255, 255, 255), 2) for k in range(4)]
    impacto(im, te, .28, BX, BY, 52, 13); return im


CAM_FORA = [(-4, (176, 280, 1.8)), (-2.8, (176, 276, 1.6)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (172, 286, 1.7)), (2.4, (BX, BY, 2.4))]
ALVO = (BX, BY); BATE = (.3, 5); GRITO = (.34, 1.05, 'PLOC!', 24, 330, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro: canal, tímpano, ossinhos
XC = 165; TY = 404; RN = ruido(W, H, 8, 8, rng); DER = cores('#c85a80', '#dc7494', '#ec94ac')[np.digitize(ruido(W, H, 14, 8, rng), [.42, .6])]
def meia(y): return 74 + 9 * np.sin(y / 38.) - 8 * np.clip((y - 250) / 150., 0, 1)
YM0 = TY + 14 + 18 * np.cos(np.clip((X - XC) / 78., -1, 1) * pi / 2)
def _canal():
    im = DER.copy(); y = YY.astype(float); d = np.abs(XX - XC) - meia(y); e = d < 0; c = (d >= 0) & (d < 26); im[c] = cor('#f0a0b4'); lin = ((y + (d // 13 % 2) * 8) % 16 < 1.5) | (np.abs(d % 13) < 1.2); im[c & lin] = cor('#a84468'); im[c & (np.hypot((y + (d // 13 % 2) * 8) % 16 - 8, d % 13 - 6.5) < 3)] = cor('#7a2a6a'); k = (d >= 0) & (d < 5); im[k] = cor('#ffdca8'); im[(d >= 0) & (d < 1.5)] = cor('#7a3a2a'); im[(d >= 26) & (d < 28)] = cor('#8a3050')
    for y0 in range(30, 380, 44):                                            # glândulas que fazem cera
        for l in (-1, 1): x = int(XC + l * (meia(y0) + 48)); cv2.ellipse(im, (x, y0), (15, 12), 0, 0, 360, cor('#7a4a08').tolist(), -1); cv2.ellipse(im, (x, y0), (12, 9), 0, 0, 360, cor('#f0b02a').tolist(), -1); tubo(im, [(x - l * 12, y0), (int(XC + l * (meia(y0) + 2)), y0 - 8)], 5, '#7a4a08', '#ffd05a', None)
    m = (YY > YM0) & (np.abs(XX - XC) < 76 + 54 * np.clip((YY - TY - 14) / 60., 0, 1) ** .6 - 40 * np.clip((YY - 560) / 80., 0, 1) ** 2) & (YY < 640); im[m] = cor('#3a1030'); b = (cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & ~m & (YY > YM0 + 4); im[b] = cor('#ff9ab0'); ca = e & (YY <= YM0); im[ca] = 0; return im, ca, m
CAN, VAO, MEDIO = _canal(); PELOS = [(l, y, rng.uniform(14, 26)) for y in range(60, 250, 13) for l in (-1, 1)]; CERA = [(rng.uniform(-.9, .9), rng.uniform(0, 1), rng.uniform(9, 17), rng.uniform(0, 1)) for _ in range(30)]
SPL = [(rng.uniform(-50, 50), rng.uniform(0, 1), int(rng.integers(0, 6))) for _ in range(60)]
def _ct():
    im, al = vazio(130, 420); tubo(im, [(65, -10), (65, 330)], 27, '#2a5a9a', '#8ac0ff', '#e4f2ff'); al |= im.any(2); carne(im, al, [(65, 270, 38, 65, 372, 42)], k=8, tons=['#a8b4cc', '#d4dcea', '#f4f8ff', '#ffffff'], borda='#5a6684'); [cv2.polylines(im, [np.array([(30 + k * 14 + 5 * sen(v * 5 + k), 250 + v * 150) for v in np.linspace(0, 1, 10)], np.int32)], False, cor('#c4cee0').tolist(), 2) for k in range(6)]; im[~al] = 0; return im, al
CT = _ct()


def ponta(t): return float(chaves(t, [(2.95, 20), (4.0, 250), (4.4, 236), (5.0, 300), (5.4, 286), (6.0, 346), (7.8, 340), (8.3, 376), (8.6, 372), (8.9, 428), (9.3, 424), (10.0, -40)]))
def ceray(t): return float(chaves(t, [(3.0, 0), (4.0, 20), (5.0, 80), (6.0, 132), (8.3, 160), (8.9, 176)]))


def mundo(t):
    im = CAN.copy(); im[VAO] = np.clip(40 + 26 * (1 - np.minimum(YY[VAO, None], 420) / 420.) * np.array([.9, 1.4, 2.4]), 0, 255).astype(np.uint8); p = ponta(t); furo = float(chaves(t, [(8.75, 0), (8.95, 1), (17.0, 1), (22.4, 0)])) if t > 8.75 else 0.; tira = lambda f: rampa(t, 11.2 + f * 2, 12.0 + f * 2)
    for l, y, L in PELOS: x0 = XC + l * meia(y); emp = 8 if p > y + 20 and t < 10 else -5; tubo(im, [(x0, y), (x0 - l * L * .6, y + emp * .4), (x0 - l * L, y + emp)], 3, '#2a1408', '#5a3418', None)
    som = (3 * sen(t * 24) if (3.0 < t < 5.0 or t > 22.6) else 0) if furo < .5 else 0; q = 0 if t < 5.6 else 14 * rampa(t, 5.6, 6.2) * (1 - rampa(t, 8.95, 9.3))
    ym = YM0 + q * np.exp(-((X - XC) / 40.) ** 2) + som       # tímpano abaulado
    # ossinhos
    dx = som * .8; os = ['#b8a880', '#dccfa8', '#f4ecd0', '#ffffff']; al = np.zeros((H, W), bool); y0 = float(ym[XC]) + 6; carne(im, al, [(XC + 3, y0 + 4, 8, XC - 26, y0 + 58 + dx, 11), (XC - 26, y0 + 58 + dx, 17, XC - 32, y0 + 70 + dx, 17)], k=4, tons=os, borda='#5a4a28'); carne(im, al, [(XC - 6, y0 + 76 + dx, 15, XC + 12, y0 + 98 + dx, 9), (XC + 12, y0 + 98 + dx, 8, XC + 30, y0 + 106 + dx, 7)], k=4, tons=os, borda='#5a4a28')
    cv2.ellipse(im, (XC + 54, int(y0 + 108 + dx)), (19, 14), 0, 0, 360, cor('#5a4a28').tolist(), 11); cv2.ellipse(im, (XC + 54, int(y0 + 108 + dx)), (19, 14), 0, 0, 360, cor('#f4ecd0').tolist(), 7); tubo(im, [(XC + 76, y0 + 90 + dx), (XC + 76, y0 + 128 + dx)], 9, '#5a4a28', '#f4ecd0', '#ffffff')
    [(cv2.circle(im, (XC + l * 76, int(YM0[XC + l * 76]) + 5), 11, cor('#7a3048').tolist(), -1), cv2.circle(im, (XC + l * 76, int(YM0[XC + l * 76]) + 5), 9, cor('#ffb8c4').tolist(), -1)) for l in (-1, 1)]; g = np.abs(X - XC) < 72; fr = 34 * furo; b_ = np.abs(X - XC - 4) < fr * (1 + .2 * np.sin(X)); esp = 9; m = (YY > ym) & (YY < ym + esp) & (g & ~b_)[None]; im[m] = cor('#ffc8c4'); im[m & (YY < ym + 3)] = cor('#fff0e8'); im[m & (YY > ym + esp - 2)] = cor('#a84a5a'); im[m & (XX % 11 < 1)] = cor('#e88a94')
    if 9 < t < 24 and furo > .02:                                            # bordas do furo
        for l in (-1, 1): x = int(XC + 4 + l * fr); c = '#c41a38' if t < 15 else '#ff8ab0'; cv2.circle(im, (x, int(ym[np.clip(x, 0, W - 1)]) + 5), 7, cor('#5a0a1c').tolist(), -1); cv2.circle(im, (x, int(ym[np.clip(x, 0, W - 1)]) + 5), 5, cor(c).tolist(), -1)
    if t > 8.95:
        for x, f, s in SPL: a = 8.95 + f * 1.2; u = (t - a) / .9; 0 < u and t < 14.6 + f and colar(im, HEM[s], XC + x * min(1, .4 + u), (ym[XC] + 6 + min(1, u) ** 2 * (150 + 60 * f)) if f > .4 else ym[XC] - 6 - 14 * f - 4 * (s % 3))
    cy = ceray(t) if t < 11 else 176                                         # cera
    for x, f, r, k in CERA:
        s = tira(k); x1, y1 = XC + x * (56 if t < 9 else 60), 214 + cy + (f - .5) * (86 - 44 * min(1, cy / 170)); y1 = min(y1, float(ym[int(x1)]) - r - (0 if furo < .5 or abs(x1 - XC) > 30 else -12)); l = 1 if x > 0 else -1; x1 = mistura(XC + l * (meia(y1) - r * .6), x1, min(1, cy / 60.))
        if s > 0: x1, y1 = mistura(x1, XC + 6, s), mistura(y1, -40, s)
        if s < 1: cv2.circle(im, (int(x1), int(y1)), int(r) + 2, cor('#6a3a04').tolist(), -1); cv2.circle(im, (int(x1), int(y1)), int(r), cor('#d8901a').tolist(), -1); cv2.circle(im, (int(x1 - r * .25), int(y1 - r * .25)), int(r * .6), cor('#ffc04a').tolist(), -1); cv2.circle(im, (int(x1 - r * .4), int(y1 - r * .4)), max(1, int(r * .2)), cor('#fff2b8').tolist(), -1)
    if t < 10: por(im, CT, XC - 65 + 3 * sen(t * 7), p - 414)
    if 10.8 < t < 14.4:                                                      # aspirador do médico
        y = float(chaves(t, [(10.8, -60), (11.3, 330), (13.6, 372), (14.4, -80)])); tubo(im, [(XC + 6, y - 420), (XC + 6, y)], 21, '#1c2236', '#aeb9cf', '#ffffff'); cv2.ellipse(im, (XC + 6, int(y)), (9, 4), 0, 0, 360, cor('#14161e').tolist(), -1); [cv2.line(im, (int(XC + 6 + 26 * cos(g)), int(y + 10 + 26 * sen(g))), (int(XC + 6 + 14 * cos(g)), int(y + 6 + 14 * sen(g))), (255, 255, 255), 2) for g in (.4, 1.2, 1.9, 2.7)] if int(t * 10) % 2 and 11.3 < t < 13.6 else None
    lascas(im, t, 8.95, 50, XC, 420, ('#ffc8c4', '#e2354a', '#fff0e8', '#d8901a'), 1.2, .9, larg=40)
    if 9.0 < t < 11.0: [cv2.polylines(im, [np.array([(XC - 120 + k * 60 + 16 * sen(v * 9 + t * 20), 480 + 18 * k % 40 + v * 60) for v in np.linspace(0, 1, 12)], np.int32)], False, cor('#ffe04a').tolist(), 3) for k in range(5) if int(t * 9 + k) % 2]      # zumbido
    if t < 5 or t > 22.8:                                                    # ondas de som entrando
        for k in range(4): u = ((t * .9 + k / 4) % 1); y = 40 + u * 330; f = t > 22.8 or y > p + 30; f and cv2.ellipse(im, (XC, int(y - 20)), (54, 18), 0, 20, 160, cor('#8af0ff').tolist(), 4)
    for k in range(6): l = 1 if k % 2 else -1; x = XC + 4 + l * (30 - (k // 2) * 4); ator(im, t, FIBR, [(15.4 + k * .1, (XC + l * 150, 470)), (17.0, (x + l * 12, float(ym[XC]) + 22)), (19.4, (x - l * 6, float(ym[XC]) + 20)), (22.0, (XC + l * 10, float(ym[XC]) + 22)), (23.2, (XC + l * 150, 480))], 3, k)
    for k in range(4): l = 1 if k % 2 else -1; ator(im, t, MAC, [(14.6 + k * .1, (XC + l * 150, 520)), (15.8, (XC + l * 50, 470 + k * 9)), (17.6, (XC + l * 20, 500 - k * 9)), (19.0, (XC + l * 150, 540))], 5, k)
    if t > 19.6:                                                             # cera nova saindo sozinha
        for k in range(12): u = ((t - 19.6) * .11 + k / 12) % 1; l = 1 if k % 2 else -1; y = 350 - 330 * u; f = rampa(t, 19.6, 20.6); r = int((5 + k % 4) * f); x = int(XC + l * (meia(y) - 5)); r > 1 and (cv2.circle(im, (x, int(y)), r + 1, cor('#6a3a04').tolist(), -1), cv2.circle(im, (x, int(y)), r, cor('#ffc04a').tolist(), -1))
        for k in range(3): y = 300 - k * 90 - (t * 40) % 40; [cv2.polylines(im, [np.array([(XC + l * 40 - 9, int(y) + 10), (XC + l * 40, int(y)), (XC + l * 40 + 9, int(y) + 10)], np.int32)], False, (255, 255, 255), 3) for l in (-1, 1)] if t < 22.6 else None
    return im, dict(p=p, ym=ym, cy=cy)


CAM = [(2.2, (165, 300, 1.2)), (3.0, (165, 260, 1.0)), (4.4, (165, 270, 1.1)), (6.2, (165, 350, 1.25)), (7.8, (165, 380, 1.1)), (8.8, (165, 410, 1.15)), (10.0, (165, 410, 1.05)), (11.6, (165, 350, 1.05)), (14.4, (165, 400, 1.1)), (16.6, (165, 430, 1.4)), (19.2, (165, 430, 1.4)), (20.6, (165, 270, 1.05)), (22.6, (165, 280, 1.0)), (24.0, (165, 380, 1.05)), (26.2, (165, 330, 1.0))]
RELOGIO = [(6.4, '>', 'CÂMERA LENTA'), (10.6, '>', 'SÓ MAIS UM POUQUINHO'), (14.6, '>', 'NO MÉDICO'), (17.0, '>>', 'DIA 3'), (19.4, '>>', 'SEMANA 3'), (22.8, '>>', 'TODO DIA'), (99, '>>', 'SEMANA 8')]
ETIQ = [(2.96, 4.0, 'CERA', 'PROTEGE O OUVIDO', 20, 404, (106, 214)), (4.2, 5.8, 'COTONETE', 'EMPURRA EM VEZ DE TIRAR', 20, 404, lambda e, t: (165, e['p'] - 40)), (6.0, 7.7, 'TÍMPANO', 'FINO COMO PAPEL', 20, 84, lambda e, t: (125, e['ym'][125] + 4)), (11.6, 13.8, 'ASPIRAÇÃO', 'SÓ COM O MÉDICO', 20, 84, (171, 330)), (15.0, 16.6, 'MACRÓFAGOS', 'LIMPAM O SANGUE', 20, 84, (190, 480)), (17.2, 19.2, 'FIBROBLASTOS', 'FECHAM O TÍMPANO', 20, 84, lambda e, t: (150, e['ym'][150] + 14)), (20.2, 22.4, 'A CERA SAI', 'SOZINHA, SEM AJUDA', 20, 404, (98, 260)), (23.6, 25.85, 'OUVINDO BEM', 'LIMPE SÓ POR FORA', 20, 84, lambda e, t: (165, e['ym'][165] + 4))]
AVISO = (7.9, 10.0, 'NÃO ENFIE NADA!'); CLARAO = [8.92]; TREME = [(8.9, 10.2, 5)]
MUSICA = dict(seed=128, tom=-2, bpm=112)
SONS = [(0, 'swish', .8, .3), (.3, 'mola', 1.1), (.34, 'crac', .7), (.6, 'ai', 1), (3.0, 'zum', .5, .8), (3.8, 'raspa', .9, .6), (4.9, 'raspa', .9, .6), (5.8, 'raspa', 1, .5), (6.4, 'estica', .7, .8), (8.0, 'erro', .9), (8.3, 'estica', 1, .5), (8.92, 'rasga', 1.1, .4), (8.95, 'crac', 1), (9.2, 'zum', .9, 1.6), (11.3, 'zum', .8, 2.2), (12.0, 'bolhas', .8, 1), (15.2, 'nhac', .9), (16.2, 'nhac', .8), (17.4, 'cresce', 1, 3.6), (19.8, 'tique', .6, 2), (22.9, 'sobe', .9), (23.8, 'pronto', 1), (28.6, 'swish', .7, .6)]
