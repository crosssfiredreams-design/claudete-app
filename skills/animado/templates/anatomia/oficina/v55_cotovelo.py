"""#55 Choque no cotovelo: o nervo ulnar esmagado contra o osso. Virada: NÃO É O OSSO! Certo: esticar e mexer devagar; formigando por dias = médico."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Choque no Cotovelo', 'NERVO ULNAR', 'MINUTOS DEPOIS'
rng = np.random.default_rng(550)
BX, BY = 158, 352


def _coz():
    im = parede('#a8e0c8', '#98d4bc', 330, None, rng, 34); im[330:] = cor('#d4e0ea'); [lin(im, (0, y), (FW, y), '#a8b8cc', 2) for y in (364, 410, 466)]; [lin(im, (x, 330), (150 + (x - 150) * 1.6, FH), '#a8b8cc', 2) for x in range(-30, 340, 40)]; ret(im, 20, 40, 84, 96, '#c98a50', '#ffd098', '#4a2810'); ret(im, 28, 48, 68, 80, '#8ad0f0'); ret(im, 60, 48, 4, 80, '#c98a50'); ret(im, 28, 86, 68, 4, '#c98a50'); ret(im, 196, 70, 90, 9, '#a86c3c', '#e8b070', '#3a1c0a'); [ret(im, x, 44, 16, 26, c, '#ffffff', ESC) for x, c in ((204, '#e8506a'), (228, '#ffd84a'), (252, '#5a9ae0'))]; return im
BG = _coz()
def _braco():
    rng2 = np.random.default_rng(11); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng2) - .5) * .1; p = PELES['negra'][0]
    carne(im, al, [(262, -50, 60, 214, 150, 50), (214, 150, 50, 160, 312, 37)], 'negra', 8, r); carne(im, al, [(-60, 220, 40, 60, 268, 43), (60, 268, 43, 158, 316, 35)], 'negra', 8, r); cv2.ellipse(im, (160, 322), (16, 13), 0, 20, 160, cor(p[1]).tolist(), 2); cv2.ellipse(im, (150, 296), (26, 12), 60, 200, 330, cor(p[1]).tolist(), 2); roupa(im, al, [(266, -60, 76, 226, 120, 68)], 96, ['#c8601a', '#f08a2a', '#ffb860', '#ffe0b0'], '#4a1c04'); return im, al
BR_ = _braco()
def cena(te):
    im = BG.copy(); y = float(chaves(te, [(-4, -44), (-2.4, -44), (-1.0, -84), (-.4, -92), (0, -44), (.3, 0), (.45, -4), (1.0, -34), (2.4, -36)])); ret(im, 96, BY - 5, 220, 39, '#a86c3c', '#ffe0b0', '#3a1c0a'); ret(im, 106, BY + 34, 200, 20, '#8a5428', None, '#3a1c0a'); [ret(im, x, BY + 54, 22, 110, '#8a5428', None, None) for x in (120, 262)]; m = BR_[0].copy(); al = BR_[1]
    if te > .3:
        v = rampa(te, .3, .9) * (1 - .4 * rampa(te, 1.6, 2.4)); q = np.hypot((FX_ - 160) / 40., (FY_ - 320) / 34.); pintura(m, al & (q < 1), '#ffe04a', np.clip(1.2 - q, 0, 1) * .5 * v)
        n = m.copy(); j = int(te * 14); q = [(158 - k * 15, 318 - k * 6.8 + (9 if (k + j) % 2 else -9)) for k in range(12)]; int(te * 12) % 3 and te < 2.6 and tubo(n, q, 6, '#8a4a04', '#ffe04a', '#ffffff'); m[al] = n[al]
    por(im, (m, al), treme(te, 6), y); por(im, (BG[:0], np.zeros((0, FW), bool)), 0, 0)
    if .32 < te < 2.2: [dor_luz(im, 1 + int(te * 20) * .12, 0, 9, BX, BY - 30 + y, 40 + 8 * k, 8, c) for k, c in enumerate(('#ffe04a', '#ffffff'))]
    -.3 < te < .28 and [lin(im, (BX - 40 + k * 18, BY - 130 + y - (k * 17) % 24), (BX - 40 + k * 18, BY - 100 + y), '#ffffff', 2) for k in range(6)]; impacto(im, te, .28, BX, BY, 64, 14); return im
CAM_FORA = [(-4, (150, 300, 1.8)), (-2.8, (150, 290, 1.6)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (150, 292, 1.7)), (2.4, (BX, 292, 2.2))]
ALVO = (BX, 288); BATE = (.3, 8); GRITO = (.34, 1.05, 'BZZZT!', 22, 220, '#ffe04a'); MIRA = 64

# ------------------------------------------------------------ dentro: pele fina, quase sem gordura, nervo encostado no osso
T = Tecido(551, casca=15, epi=54, derme=66, gord=62, fundo='osso', suor=(18, 314), vaso=88, nervo=0); NY = lambda x: 392 + 5 * sen(x / 26.)
def _tabua():
    im, al = vazio(260, 280); q = [(0, -4), (260, -4), (260, 200), (170, 262), (130, 276), (90, 262), (0, 200)]; m = np.zeros((280, 260), np.uint8); cv2.fillPoly(m, [np.array(q, np.int32)], 1); m = m > 0; im[m] = madeira(260, 280, rng, ('#a86c3c', '#c08048', '#8a5428'), '#5a3214')[m]; cv2.polylines(im, [np.array(q, np.int32)], True, cor('#2a1206').tolist(), 4); cv2.polylines(im, [np.array([(4, 192), (92, 254), (130, 268), (168, 254), (256, 192)], np.int32)], False, cor('#ffd8a0').tolist(), 4); al |= m; return pronto(im, al)
FASC = [(-9, 0), (0, -5), (9, 1), (-4, 6), (5, 7)]
def nervo(im, t, e):
    """nervo grosso, cheio de fios, com o amassado da batida."""
    am = float(chaves(t, [(3.5, 0), (3.8, 1), (4.2, .9), (5, .25), (12, .15), (18, 0)])); M = e['M']; q = [(x, M.y(x, NY(x)) + 5 * am * math.exp(-((x - 165) / 40.) ** 2)) for x in range(-6, W + 7, 5)]; esp = 30; tubo(im, q, esp + 6, '#5a4208', '#c89a20', None)
    fogo = 3.8 < t < 7.8 or 10.4 < t < 13
    for d, c in ((-10, '#f0c93a'), (-4, '#ffe88a'), (2, '#f0c93a'), (8, '#ffe88a')): cv2.polylines(im, [np.array([(x, y + d * (1 - .7 * am * math.exp(-((x - 165) / 40.) ** 2))) for x, y in q], np.int32)], False, cor(c).tolist(), 5)
    if 3.8 < t < 15:
        n = 6 if t < 7.8 else 4 if t < 12 else 2
        for k in range(n):
            for l in (-1, 1):
                u = (t * (1.7 if t < 7.8 else .9) + k / n) % 1; x = 165 + l * 185 * u; y = float(np.interp(x, [a for a, _ in q], [b for _, b in q])); bol(im, x, y, 13, '#ff8a1a'); bol(im, x, y, 9, '#ffffff'); [lin(im, (x, y), (x + 20 * cos(g), y + 20 * sen(g)), '#fff6b0', 2) for g in np.arange(0, 6.2, 1.05) + t * 9]
    if fogo and t < 7.8 and int(t * 13) % 3: z = [(165 + l * k * 16, q[0][1] - 26 + (12 if (k + int(t * 13)) % 2 else -8)) for l in (1,) for k in range(-10, 11)]; tubo(im, z, 5, '#8a4a04', '#ffe04a', '#ffffff')
def frente(im, t, e):
    if 7.9 < t < 10.6:                                                       # mapa da mão: só dedinho e metade do anelar
        f = rampa(t, 7.9, 8.4) * (1 - rampa(t, 10.2, 10.6)); y0 = mistura(-190, 60, f); a = np.zeros((H, W), bool)
        for k, (x, L) in enumerate(((104, 62), (136, 84), (168, 92), (200, 82), (230, 58))): carne(im, a, [(x + (k - 2) * 4 - (24 if k == 0 else 0), y0 + 92 - L * (.6 if k == 0 else 1), 11, x, y0 + 100, 14)], 'negra', 4)
        m, l, d = carne(im, a, [(126, y0 + 118, 32, 208, y0 + 118, 32), (150, y0 + 150, 32, 186, y0 + 150, 32)], 'negra', 8); z = a & (XX > 200 + 0 * YY) & (YY > y0 - 20) & (YY < y0 + 190); pintura(im, z, '#ffe04a', .75 if int(t * 8) % 2 else .5)
F = Pancada(T, _tabua(), 78, 58, 2.2, False, 0, (), None, antes=nervo, frente=frente, seed=55, incha=9, volta=4.3, dor_=(99, 100), sai=5.0); mundo = F.mundo
CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 330, 1.0)), (3.9, (165, 350, 1.2)), (5.2, (165, 380, 1.35)), (7.4, (165, 380, 1.2)), (8.2, (165, 270, 1.0)), (10.2, (165, 270, 1.0)), (11.4, (165, 380, 1.2)), (16, (165, 390, 1.4)), (21.6, (165, 390, 1.4)), (24, (165, 340, 1.05)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.8, '>', 'O CHOQUE CORRE'), (10.6, '>', 'ONDE VOCÊ SENTE'), (13.4, '>>', 'SEGUNDOS'), (16.4, '>', 'ESTIQUE E MEXA'), (20.0, '>>', '1 MINUTO'), (99, '>>', '5 MINUTOS')]
def massagem(im, t, e):
    if 13.2 < t < 16.6: f = float(chaves(t, [(13.2, -300), (13.7, 0), (16.1, 0), (16.6, -320)])); por(im, DD, 165 + 50 * sen(t * 4) - 100, e['topo'][165] - 322 + f)
DD = dedo('negra'); F.depois = massagem
for _k in range(1): SCHW = [(40 + k * 50, k) for k in range(6)]
def reparo(im, t, e, _d=massagem):
    _d(im, t, e)
    for x, k in SCHW: ator(im, t, FIBR, [(16.6 + k * .1, (x, 440)), (17.8, (x + 10, 372)), (21.0, (x - 6, 372)), (22.4, (x, 446))], 3, k)
    if t > 21.6: [ator(im, t, ESTR, [(21.6 + k * .1, (30 + k * 54, 392)), (22.4, (30 + k * 54, 380)), (25.9, (34 + k * 54, 380))], 0, k) for k in range(6)]
F.depois = reparo
ETIQ = [(2.96, 3.7, 'NERVO ULNAR', 'PASSA SEM PROTEÇÃO AQUI', 10, 84, (165, 392)), (4.2, 5.8, 'ESMAGADO', 'ENTRE A MESA E O OSSO', 20, 84, lambda e, t: (165, e['M'].y(165, 392))), (6.0, 7.7, 'CURTO-CIRCUITO', 'TODOS OS FIOS DISPARAM', 10, 84, (220, 392)), (10.8, 12.9, 'DEDINHO DORMENTE', 'É ELE QUE ESSE NERVO LIGA', 10, 84, (165, 392)), (13.8, 16.0, 'MEXA DEVAGAR', 'O CHOQUE VAI APAGANDO', 20, 404, em(165, 6)), (17.0, 18.9, 'BAINHA', 'O FIO VOLTA À FORMA', 20, 84, (165, 380)), (19.2, 21.4, 'FORMIGA HÁ DIAS?', 'VÁ AO MÉDICO', 20, 84, (190, 392)), (23.0, 25.85, 'LIGADO DE NOVO', 'CUIDADO COM A MESA', 20, 84, (165, 392))]
AVISO = (8.4, 10.4, 'NÃO É O OSSO!'); CLARAO = [3.8, 4.3]; TREME = [(3.8, 5.6, 6)]
MUSICA = dict(seed=155, tom=2, bpm=128)
SONS = [(0, 'cai', 1, .28), (.3, 'toc', 1.2), (.32, 'choque', 1.1, 1), (.6, 'ai', 1), (3.0, 'cai', 1, .7), (3.8, 'impacto', 1.1), (3.85, 'choque', 1.1, 1.4), (5.4, 'choque', .9, 1.2), (6.8, 'choque', .7, .8), (8.2, 'swish', .7), (8.5, 'erro', .9), (9.2, 'choque', .6, .8), (11.0, 'zum', .7, 1.6), (13.8, 'raspa', .5, 1.6), (16.8, 'cresce', .9, 3), (21.7, 'plaq', .8, .8), (23.0, 'sobe', .9), (23.6, 'pronto', 1), (28.6, 'cai', .8, .6)]
