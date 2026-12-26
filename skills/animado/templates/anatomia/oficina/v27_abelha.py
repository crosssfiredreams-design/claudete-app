"""#27 Ferrão de abelha: a bolsa fica presa e continua bombeando veneno. Virada: NÃO DEMORE! Certo: tirar logo, gelo; alergia = emergência."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Ferrão de Abelha', 'FERROADA', 'DIAS DEPOIS'
rng = np.random.default_rng(270)
BX, BY = 122, 288


def _jardim():
    im = fundo(['#8ad4f8', '#a8e0fa', '#d0f0fc'], 260); nuvem(im, 60, 60, 18); nuvem(im, 246, 84, 14); morro(im, 262, 10, 30, '#7ac86a', '#a8e48a', 320, .6); im[300:] = cor('#5ab04e'); salpico(im, 302, FH, ['#3f8f3c', '#8adc6c', '#2f7a34'], 900, rng)
    for x, y, r, c, c2 in ((226, 224, 26, '#ffffff', '#e0e8f8'), (276, 256, 20, '#ff8ab0', '#ffb8d0'), (190, 262, 15, '#ffd84a', '#fff0a0')):
        tubo(im, [(x, y), (x + 4, 330)], 7, '#1c5a24', '#3f9a40', '#8adc6c')
        for k in range(8): g = k * pi / 4 + .2; p = (int(x + r * .75 * cos(g)), int(y + r * .75 * sen(g))); cv2.circle(im, p, int(r * .46) + 1, cor('#5a5a7a').tolist(), -1); cv2.circle(im, p, int(r * .46), cor(c if k % 2 else c2).tolist(), -1)
        cv2.circle(im, (x, y), int(r * .45), cor('#8a4a0a').tolist(), -1); cv2.circle(im, (x, y), int(r * .45) - 2, cor('#f0a01a').tolist(), -1)
    return im
JAR = _jardim(); BRACO, TOPO = punho('morena', None, 350)


def abelha(asa):
    """abelha com o ferrão para baixo em (70, 140)."""
    im, al = vazio(150, 146); a = 34 if asa else -4
    for s, x in ((-1, 58), (1, 86)): t = np.zeros_like(im); cv2.ellipse(t, (x + s * 24, 40 - (a if s < 0 else a) // 3), (30, 15), s * (-a), 0, 360, cor('#d8f4ff').tolist(), -1); cv2.ellipse(t, (x + s * 24, 40 - a // 3), (30, 15), s * (-a), 0, 360, cor('#5a90b0').tolist(), 2); m = t.any(2); im[m] = t[m]; al |= m
    tubo(im, [(70, 118), (70, 140)], 5, '#1c1006', '#4a3214', None); al |= im.any(2); am = ['#a85a08', '#e8920f', '#ffc02e', '#ffe27a', '#fff6c8']
    carne(im, al, [(74, 70, 27, 70, 104, 15)], k=5, tons=am, borda='#2a1406')
    for y in (68, 84, 100): m = (np.abs(np.arange(146)[:, None] - y - 3 * np.sin((np.arange(150)[None] - 72) / 18.)) < 4) & al & (np.abs(np.arange(150)[None] - 72) < 27); im[m] = cor('#2a1406')
    carne(im, al, [(76, 40, 20, 76, 48, 20)], k=4, tons=['#6a3a0c', '#a8641c', '#d89a44', '#f4cc84'], borda='#2a1406'); carne(im, al, [(76, 16, 14, 76, 20, 15)], k=3, tons=am[:4], borda='#2a1406')
    for x in (69, 84): cv2.ellipse(im, (x, 18), (5, 7), 0, 0, 360, cor('#1c1020').tolist(), -1); cv2.circle(im, (x - 1, 15), 2, (255, 255, 255), -1)
    cv2.line(im, (62, 7), (73, 11), cor('#2a1406').tolist(), 3); cv2.line(im, (91, 7), (80, 11), cor('#2a1406').tolist(), 3); [tubo(im, [(76 + s * 5, 4), (76 + s * 14, -6)], 3, '#2a1406', '#2a1406', None) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (58, 72): tubo(im, [(74 + s * 20, y), (74 + s * 36, y + 8), (74 + s * 34, y + 22)], 4, '#2a1406', '#5a3410', None)
    al |= im.any(2); return im, al
AB = [abelha(0), abelha(1)]
def ap(te):
    if te < 0: return chaves(te, [(-4, (320, 20)), (-2.4, (320, 20)), (-1.4, (180, 90)), (-.7, (128, 70)), (0, (BX - 70, TOPO[BX] - 172))])
    return chaves(te, [(0, (BX - 70, TOPO[BX] - 172)), (.3, (BX - 70, TOPO[BX] - 134)), (.8, (BX - 70, TOPO[BX] - 136)), (1.5, (300, -60))])


def cena(te):
    im = JAR.copy(); d = treme(te, 3); by = TOPO[BX] + 10; m = ferir(BRACO, te, BX, by, r=4, desce=0, halo=46, n=0)
    if te > .3:                                                              # vergão inchando
        v = rampa(te, .6, 2.2); q = np.hypot((FX_ - BX) / 30., (FY_ - by - 8) / 20.); pintura(m[0], m[1] & (q < v), '#ffd0b8', .75); cv2.circle(m[0], (BX, by), 4, cor('#8a1028').tolist(), -1)
    por(im, m, d, 0)
    if .8 < te < 15: tubo(im, [(BX + d, by - 1), (BX + d, by - 9)], 4, '#1c1006', '#5a3a14', None); cv2.ellipse(im, (int(BX + d), by - 14), (6, 7 + int(1.5 * sen(te * 12))), 0, 0, 360, cor('#4a3a08').tolist(), -1); cv2.ellipse(im, (int(BX + d), by - 14), (4, 5), 0, 0, 360, cor('#f0e078').tolist(), -1)
    x, y = ap(te)
    if x < 312: por(im, AB[int(te * 15) % 2], x, y + (3 * sen(te * 9) if te < -.2 else 0))
    impacto(im, te, .28, BX, by, 48, 12); return im


CAM_FORA = [(-4, (BX + 8, 312, 2.0)), (-2.8, (BX + 8, 312, 1.8)), (-1.6, (150, 252, 1.0)), (.9, (150, 252, 1.0)), (1.6, (BX, 306, 1.8)), (2.4, (BX, 306, 2.5))]
ALVO = (BX, TOPO[BX] + 14); BATE = (.3, 5); GRITO = (.34, 1.05, 'ZZZT!', 176, 150, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(271, casca=13, epi=54, derme=120, gord=80, fundo='osso', suor=(20, 312), vaso=134, nervo=168); XC = 165; FIM = 344
def _ferrao(k):
    """bolsa de veneno + ferrão serrilhado; ponta em (60, 300)."""
    im, al = vazio(120, 304); r = 1 + .13 * k; carne(im, al, [(60, 74, 44 * r, 60, 104, 34)], k=8, tons=['#8a6a10', '#c8a828', '#ecd85a', '#fff6a8', '#ffffff'], borda='#3a2a06')
    for a in (-1, 1): carne(im, al, [(60 + a * 38, 40, 13, 60 + a * 30, 96, 10)], k=4, tons=['#7a1a2a', '#b83a44', '#e87a78', '#ffc0b0'], borda='#3a0a14')
    cv2.fillPoly(im, [np.array([(49, 128), (71, 128), (62, 302), (58, 302)], np.int32)], cor('#8a5a20').tolist()); cv2.fillPoly(im, [np.array([(49, 128), (57, 128), (60, 302), (58, 302)], np.int32)], cor('#d8a050').tolist())
    for y in range(186, 296, 16): w = int(11 - (y - 128) * .05); [cv2.fillPoly(im, [np.array([(60 + s * (w - 3), y - 10), (60 + s * (w + 7), y - 7), (60 + s * (w - 4), y + 5)], np.int32)], cor('#6a3c10').tolist()) for s in (-1, 1)]
    tubo(im, [(60, 118), (60, 290)], 4, '#6a5a08', '#f4f06a', None); al |= im.any(2); return im, al
FER = [_ferrao(k) for k in (0, .5, 1, .5)]; VEN = [(rng.uniform(4.4, 9.4), rng.uniform(-1, 1), rng.uniform(-.6, 1), rng.uniform(0, 6)) for _ in range(150)]; HIS = [(k % 4, rng.uniform(5.6, 8.6), rng.uniform(0, 6.28), rng.uniform(20, 60)) for k in range(70)]; MX = ((74, 306), (112, 350), (222, 344), (262, 300))
def _cartao():
    im, al = vazio(250, 130); forma(im, al, [(4, 4), (246, 4), (246, 126), (4, 126)], ['#1a4a8a', '#2a70c8', '#4a98f0', '#a0d0ff'], '#0a1c3a', 12, 1, True); ret(im, 20, 60, 34, 24, '#ffd84a', '#fff0a0', '#a87a10'); ret(im, 20, 98, 120, 6, '#cfe6ff'); return im, al
CAR = _cartao()


def frente(im, t, e):
    if t < 9.75:                                                             # ferrão vivo, bolsa pulsando
        x, a = 0., 0.
        if t > 9.3: x = 240 * rampa(t, 9.35, 9.7); a = 60 * rampa(t, 9.3, 9.6)
        s = FER[int(t * 7) % 4 if t > 4.4 else 0]; por(im, girar(s, a, 60, 240) if a else s, XC - 60 + x, e['tip'] - 302 - x * .5)
    if 8.8 < t < 10.1: x = float(chaves(t, [(8.8, -280), (9.25, -150), (9.7, 90), (10.1, 340)])); por(im, CAR, x, e['topo'][XC] - 134)


def depois(im, t, e):
    for t0, a, h, g in VEN:
        u = rampa(t, t0, t0 + 2.4); fim = 13.5 + (g % 2)
        if t0 < t < fim: x, y = XC + a * 110 * u + 3 * sen(t * 3 + g), 336 + 62 * h * u + 3 * cos(t * 3 + g); cv2.circle(im, (int(x), int(y)), 4, cor('#6a5a08').tolist(), -1); cv2.circle(im, (int(x), int(y)), 3, cor('#f4f06a').tolist(), -1)
    for k, (x, y) in enumerate(MX): ator(im, t, MASTO, [(2.9, (x, y)), (26, (x, y))], 3, k)
    for k, t0, g, r in HIS:                                                  # histamina
        u = linear(t, t0, t0 + 1.6)
        if 0 < u and t < 12.6: x, y = MX[k]; cv2.circle(im, (int(x + cos(g) * r * u), int(y + sen(g) * r * u)), 3, cor('#ff4ad0').tolist(), -1)
    gelo(im, e['topo'], t, 10.3, 13.4, XC); esfria(im, e['topo'], rampa(t, 10.9, 12) * (1 - rampa(t, 13.2, 14.4)), t, XC)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.9, 264), (4.05, 300), (4.5, FIM - 6), (9.7, FIM - 6)], FIM, larg=8, boca=1.5, bico=50, obj=None, estica=26, nivel=[(9.4, FIM), (10.4, 250), (11, 246)], incha=30, frente=frente, depois=depois, dor_=(4.1, 11.5), neu=6, mac=4); mundo = F.mundo
CAM = [(a, (x, 236., 1.0)) if 4.7 < a < 6.3 else (a, (x, y, z)) for a, (x, y, z) in camera_ferida(FIM, 1.2)]
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (8.6, '>>', 'SEGUNDOS'), (10.1, '>', 'TIRE LOGO'), (13.5, '>', '10 MINUTOS'), (16.4, '>>', 'HORAS'), (18.6, '>>', 'DIA 1'), (21.2, '>>', 'DIA 3'), (99, '>>', 'DIA 7')]
ETIQ = [(2.96, 3.9, 'FERRÃO', 'SERRILHADO: NÃO VOLTA', 20, 404, lambda e, t: (165, e['tip'] - 30)), (4.6, 6.0, 'BOLSA', 'BOMBEIA SOZINHA', 20, 404, lambda e, t: (150, e['tip'] - 215)), (6.1, 7.4, 'MASTÓCITOS', 'SOLTAM HISTAMINA', 20, 404, (112, 350)), (10.6, 11.9, 'GELO', 'SEGURA O INCHAÇO', 20, 404, em(130, 14)), (12.0, 13.4, 'FALTA DE AR?', 'CORRA: É ALERGIA', 20, 404, (222, 344))] + cura_etiq(FIM, ('PELE LISINHA', 'PASSOU O INCHAÇO'), nomes=[('PLAQUETAS', 'TAMPAM O FURINHO'), ('FIBRINA', 'COSTURA O CANAL'), ('MACRÓFAGOS', 'LIMPAM O VENENO'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')])
AVISO = (7.5, 9.1, 'NÃO DEMORE!'); CLARAO = [4.0]; TREME = [(4.0, 4.6, 2), (7.6, 8.6, 2)]
MUSICA = dict(seed=127, tom=3, bpm=128)
SONS = [(0, 'zum', .8, .3), (.3, 'crava', .9), (.5, 'ai', 1), (2.0, 'zum', .5, .4), (3.0, 'zum', .7, .7), (3.5, 'estica', .8, .4), (4.05, 'crava', 1), (4.6, 'bolhas', .8, 1.6), (5.2, 'impacto', .25), (6.0, 'impacto', .25), (6.8, 'impacto', .3), (7.6, 'erro', 1), (8.4, 'impacto', .35), (9.3, 'raspa', 1, .4), (9.6, 'swish', 1), (10.6, 'toc', .7), (10.9, 'gelo', 1), (12.0, 'gelo', .8)] + CURA_SOM + [(28.0, 'zum', .5, 1.2)]
