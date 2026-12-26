"""#58 Inseto no ouvido: entra e não consegue dar ré. Virada: NÃO ENFIE A PINÇA! Certo: calma, médico; ele usa óleo para parar o bicho e tira com aspirador."""
from ouvido import *

NOME, LESAO, DEPOIS = 'Inseto no Ouvido', 'INSETO', 'DIAS DEPOIS'
rng = np.random.default_rng(580)
def _bes(k, n=1.):
    """besouro visto de cima, cabeça para a esquerda em (4, 40)."""
    im, al = vazio(110, 80); b = '#1a0a04'
    for j, x in enumerate((36, 52, 68)): w = 5 * sen(k * 2 + j * 2); [tubo(im, [(x, 40), (x - 4 + w, 40 + s * 20), (x - 12 + w, 40 + s * 32)], 3, b, '#7a3a14', None) for s in (-1, 1)]
    for s in (-1, 1): tubo(im, [(16, 40 + s * 4), (4, 40 + s * 16)], 2, b, '#7a3a14', None); k and elp(im, 66, 40 + s * (20 + 6 * k), 30, 9, '#c8e8f8', s * (18 + 14 * k)); k and elp(im, 66, 40 + s * (20 + 6 * k), 30, 9, '#6a8aa8', s * (18 + 14 * k), 1)
    al |= im.any(2); carne(im, al, [(56, 40, 17, 78, 40, 17)], k=4, tons=['#4a1c08', '#7a3414', '#b05a20', '#e89040', '#ffd090'], borda=b); lin(im, (42, 40), (94, 40), b, 2); carne(im, al, [(30, 40, 11, 36, 40, 13)], k=3, tons=['#3a1406', '#5a2410', '#8a3c18', '#c86a30'], borda=b); carne(im, al, [(15, 40, 8, 18, 40, 9)], k=3, tons=['#3a1406', '#5a2410', '#8a3c18'], borda=b); [(bol(im, 12, 40 + s * 6, 4, '#ffffff'), bol(im, 11, 40 + s * 6, 2, '#000000')) for s in (-1, 1)]; return pronto(im, al)
BE = [_bes(0), _bes(1), _bes(.5)]
def pos(te): return chaves(te, [(-4, (330, 120)), (-2.2, (330, 120)), (-1.2, (250, 200)), (-.7, (262, 188)), (0, (208, 262)), (.3, (OX + 2, OY)), (.8, (OX - 30, OY + 4)), (2.4, (OX - 34, OY + 4))])
def cena(te):
    im = orelha(te, .45); x, y = pos(te); s = girar(BE[int(te * 22) % 2 + (0 if te < .3 else 0)], 30, 55, 40)
    if x < 320:
        s = s[0], s[1].copy()
        if te > .22: yy, xx = np.mgrid[0:80, 0:110]; a, b = xx + x - 8 - OX, yy + y - 56 - OY; s[1][:] &= ((a / 20.) ** 2 + (b / 24.) ** 2 <= 1) | ((a > 8) & (b < 4) & (te < .6))
        por(im, s, x - 8, y - 56)
    if -2.2 < te < .25: [bol(im, x + 60 + k * 11 + 4 * sen(te * 20 + k), y - 44 - k * 9 + 5 * cos(te * 17 + k), 2, '#ffffff') for k in range(4)]
    if .35 < te < 2.4: [cv2.ellipse(im, (OX, OY), (int(30 + 50 * u), int(36 + 56 * u)), 0, 0, 360, cor('#ffe04a').tolist(), 3) for u in ((te * 1.7) % 1, (te * 1.7 + .5) % 1)]
    impacto(im, te, .28, OX, OY, 52, 13); return im
CAM_FORA = CAM_ORE; ALVO = (OX, OY); BATE = (.3, 4); GRITO = (.34, 1.05, 'BZZZ!', 24, 330, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro
def _big(w):
    """besouro gigante de costas, cabeça para baixo em (110, 250)."""
    im, al = vazio(220, 260); b = '#1a0a04'
    if w: [(elp(im, 110 + s * (46 + 12 * w), 84, 62, 22, '#6a8aa8', s * (62 - 22 * w)), elp(im, 110 + s * (46 + 12 * w), 84, 59, 19, '#d8f0fc', s * (62 - 22 * w)), lin(im, (110 + s * 20, 110), (110 + s * (70 + 14 * w), 56), '#8ab0cc', 2)) for s in (-1, 1)]
    for j, y in enumerate((120, 152, 184)): k = 7 * sen(w * 4 + j * 2); [tubo(im, [(110, y), (110 + s * 48, y - 8 + k), (110 + s * 66, y + 22 + k), (110 + s * 72, y + 34 + k)], 7, b, '#7a3a14', '#d88a4a') for s in (-1, 1)]
    al |= im.any(2); carne(im, al, [(110, 60, 38, 110, 124, 44)], k=6, tons=['#4a1c08', '#7a3414', '#b05a20', '#e89040', '#ffd090'], borda=b); lin(im, (110, 24), (110, 160), b, 4); [bol(im, 110 + s * 20, y, 4, '#7a3414') for s in (-1, 1) for y in (56, 88, 120)]; carne(im, al, [(110, 178, 32, 110, 186, 30)], k=5, tons=['#3a1406', '#5a2410', '#8a3c18', '#c86a30'], borda=b); carne(im, al, [(110, 220, 24, 110, 224, 22)], k=4, tons=['#3a1406', '#5a2410', '#8a3c18', '#c86a30'], borda=b)
    for s in (-1, 1): tubo(im, [(110 + s * 8, 240), (110 + s * 24, 252)], 4, b, '#7a3a14', None); bol(im, 110 + s * 14, 222, 9, '#ffffff'); bol(im, 110 + s * 14, 225, 4, '#000000')
    return pronto(im, al)
BI = [_big(0), _big(.5), _big(1.)]; DORME = _big(0); [(bol(DORME[0], 110 + s * 14, 222, 9, '#8a3c18'), lin(DORME[0], (110 + s * 14 - 6, 222), (110 + s * 14 + 6, 222), '#1a0a04', 3)) for s in (-1, 1)]
ARR = [(l, y) for y in (250, 280, 312, 344) for l in (-1, 1)]
def by(t): return float(chaves(t, [(2.95, 60), (4.0, 210), (5.2, 330), (6.0, 372), (6.4, 384), (8.2, 384), (8.7, 400), (9.2, 404), (12.6, 392), (13.6, 392), (15.2, -20)]))


def mundo(t):
    y = by(t); vivo = t < 12.4; bate = vivo and t > 5.8; som = 4 * sen(t * 60) if bate and int(t * 3) % 3 else 3 * sen(t * 24) if t > 22.6 else 0; q = 13 * rampa(t, 8.6, 8.9) * (1 - rampa(t, 10, 11)); oleo = rampa(t, 11.0, 12.4) * (1 - rampa(t, 14.6, 15.6))
    def meio(im, ym):
        irrita(im, t, rampa(t, 5, 8) * (1 - rampa(t, 16, 21)), 220, 410)
        for k, (l, a) in enumerate(ARR): f = rampa(t, 4.6 + k * .4, 5 + k * .4) * (1 - rampa(t, 17 + k * .3, 19 + k * .3)); x = XC + l * (meia(a) + 1); f > .1 and [lin(im, (x, a + j * 7), (x + l * 12 * f, a + 6 + j * 7), '#c01838', 3) for j in range(3)]
        if y > 0 and t < 15.3:
            s = DORME if not vivo else BI[int(t * 26) % 3] if bate else BI[int(t * 10) % 2 * 0]; por(im, s, XC - 110 + (3 * sen(t * 40) if bate else 4 * sen(t * 9)) * vivo, min(y, float(ym[XC]) - 4) - 250)
        if oleo > .02:                                                       # óleo enche o canal
            to = 420 - 270 * oleo + 3 * np.sin(X / 12. + t * 4); m = (YY > to) & (YY < ym) & (np.abs(XX - XC) < meia(YY.astype(float)) - 1); pintura(im, m, '#ffc83a', .55); im[m & (YY < to + 3)] = cor('#fff2a8'); [bol(im, XC + (k * 29) % 110 - 55, 400 - ((t * 40 + k * 31) % 220), 3, '#fff2a8', 1) for k in range(8) if 400 - ((t * 40 + k * 31) % 220) > to[XC] + 6]
    im, ym = canal(t, q, som, lambda y1: 9 if y > y1 + 20 and t < 13 else -5, meio)
    if 6.0 < t < 12.2: zumbido(im, t)
    if 7.9 < t < 10.4: por(im, PINCA, XC - 60 + 5 * sen(t * 9), float(chaves(t, [(7.9, -330), (8.4, -110), (8.7, -70), (9.4, -84), (10.4, -340)]))); 8.6 < t < 10 and dor_luz(im, t, 8.6, 10, XC, 414, 40, 9)
    if 10.7 < t < 12.6:                                                      # conta-gotas
        yc = float(chaves(t, [(10.7, -200), (11.1, 0), (12.2, 0), (12.6, -200)])); a = np.zeros((H, W), bool); carne(im, a, [(XC, yc - 30, 24, XC, yc + 10, 22)], k=3, tons=['#a01424', '#e8404a', '#ff9a94'], borda='#3a0610'); tubo(im, [(XC, yc + 30), (XC, yc + 84)], 15, '#5a6684', '#ffe08a', '#ffffff'); tubo(im, [(XC, yc + 84), (XC, yc + 104)], 7, '#5a6684', '#ffe08a', None); [elp(im, XC, 112 + ((t * 260 + k * 70) % 210), 5, 8, '#ffc83a') for k in range(3)] if yc > -5 else None
    if 12.9 < t < 15.3: ya = float(chaves(t, [(12.9, -60), (13.5, 150), (13.7, 150), (15.2, -262)])) + 0; tubo(im, [(XC, ya - 420), (XC, ya)], 25, '#1c2236', '#aeb9cf', '#ffffff'); 13.4 < t < 14 and [lin(im, (XC + 34 * cos(g), ya + 6 + 30 * sen(g)), (XC + 18 * cos(g), ya + 4 + 16 * sen(g)), '#ffffff', 2) for g in (.4, 1.2, 1.9, 2.7)]
    for k in range(6): l = 1 if k % 2 else -1; a = 260 + k * 24; ator(im, t, FIBR if k > 1 else MAC, [(16.0 + k * .15, (XC + l * 150, a)), (17.4 + k * .1, (XC + l * (meia(a) + 14), a)), (20.6, (XC + l * (meia(a) + 12), a + 14)), (22, (XC + l * 150, a))], 3, k)
    if t > 22.4: ondas(im, t)
    lascas(im, t, 8.7, 30, XC, 410, ('#ffc8c4', RED, '#fff0e8'), 1, .8, larg=30); return im, dict(y=y, ym=ym)


CAM = [(2.2, (165, 300, 1.2)), (3.0, (165, 230, 1.0)), (4.4, (165, 240, 1.0)), (6.0, (165, 350, 1.15)), (7.6, (165, 380, 1.1)), (8.6, (165, 350, 1.0)), (10.6, (165, 290, 1.0)), (13.6, (165, 290, 1.0)), (15.2, (165, 260, 1.0)), (17, (165, 330, 1.3)), (20.6, (165, 330, 1.3)), (23, (165, 300, 1.0)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.6, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.6, '>', 'EM CASA'), (15.4, '>', 'NO MÉDICO'), (19.0, '>>', 'HORAS'), (22.4, '>>', 'DIA 2'), (99, '>>', 'DIA 5')]
ETIQ = [(3.0, 4.2, 'ENTROU', 'O TÚNEL É APERTADO', 20, 404, lambda e, t: (165, e['y'] - 40)), (4.4, 5.8, 'SEM RÉ', 'ELE SÓ ANDA PRA FRENTE', 20, 404, lambda e, t: (165, e['y'] - 40)), (6.1, 7.7, 'TÍMPANO', 'A ASA BATE: BARULHÃO', 20, 84, lambda e, t: (120, e['ym'][120] + 4)), (11.0, 12.8, 'ÓLEO', 'O MÉDICO PINGA E ELE PARA', 10, 404, (185, 330)), (13.2, 15.0, 'ASPIRADOR', 'SAI INTEIRO, SEM DOR', 20, 404, (165, 260)), (17.0, 19.6, 'ARRANHÕES', 'SARAM EM POUCOS DIAS', 20, 84, (92, 300)), (23.4, 25.85, 'OUVINDO BEM', 'NADA DE CAÇAR EM CASA', 20, 404, lambda e, t: (165, e['ym'][165] + 4))]
AVISO = (8.1, 10.4, 'NÃO ENFIE|A PINÇA!'); CLARAO = [8.7]; TREME = [(6.0, 7.6, 1), (8.7, 9.6, 4)]
MUSICA = dict(seed=158, tom=-3, bpm=120)
SONS = [(0, 'zum', 1, .3), (.3, 'toc', 1), (.36, 'zum', 1, .8), (.7, 'ai', .9), (3.0, 'raspa', .7, .8), (4.0, 'raspa', .8, 1.2), (5.8, 'zum', 1.1, 2), (8.3, 'metal', .7), (8.5, 'erro', 1), (8.7, 'crac', .8), (9.2, 'zum', 1, 1.6), (11.2, 'bolhas', .8, 1.2), (12.5, 'pronto', .5), (13.5, 'agua', .7, .9), (13.9, 'swish', 1, .8), (16.4, 'nhac', .8), (17.4, 'cresce', 1, 3), (22.5, 'sobe', .8), (23.4, 'pronto', 1), (28.2, 'zum', .8, 1.4)]
