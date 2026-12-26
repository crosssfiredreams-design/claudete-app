"""#22 Pedal na canela: pinos furam a pele e batem no osso, que ali quase não tem proteção. Virada: NÃO PONHA ÁLCOOL! Certo: água e sabão, gelo."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Pedal na Canela', 'PANCADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(220)
BX, BY = 134, 338


def _parque():
    im = fundo(['#5ab8f0', '#7ccaf4', '#a8defa', '#d4f0fc'], 240); nuvem(im, 228, 44, 17); nuvem(im, 276, 110, 12); morro(im, 236, 12, 30, '#6ab85a', '#98dc7c', 300, 2.2)
    for x, y, r in ((200, 226, 22), (258, 218, 26)): arvore(im, x, y, r)
    im[286:] = cor('#e0a868'); salpico(im, 288, FH, ['#c88a4a', '#f4c890', '#a87038'], 1000, rng); return im
PAR = _parque(); PERNA = coxa('clara', ('#1a1a2a', '#34344c', '#50506e', '#8080a4'), '#08080f', 110, True)


def _pedal():
    """pedivela + pedal com pinos à esquerda; pinos em x = 4."""
    im, al = vazio(230, 200); tubo(im, [(76, 70), (170, 150)], 21, '#14161e', '#5c6276', '#b8bed0'); al |= im.any(2)
    for g in np.linspace(0, 2 * pi, 14, endpoint=False): cv2.circle(im, (int(176 + 44 * cos(g)), int(152 + 44 * sen(g))), 6, cor('#14161e').tolist(), -1)
    cv2.circle(im, (176, 152), 44, cor('#14161e').tolist(), -1); cv2.circle(im, (176, 152), 40, cor('#aeb9cf').tolist(), -1); cv2.circle(im, (176, 152), 27, cor('#5c6276').tolist(), -1); cv2.circle(im, (176, 152), 12, cor('#dfe8f6').tolist(), -1); al |= im.any(2)
    carne(im, al, [(30, 36, 18, 104, 36, 18), (30, 102, 18, 104, 102, 18), (30, 36, 18, 30, 102, 18), (104, 36, 18, 104, 102, 18)], k=4, tons=['#7a1a10', '#b8301c', '#ec5030', '#ff8a60', '#ffc8a8'], borda='#3a0a06'); carne(im, al, [(40, 69, 9, 96, 69, 9)], k=2, tons=['#4a5470', '#7f8aa8', '#c8d2e6'], borda='#14161e')
    for y in (30, 50, 69, 88, 108): tubo(im, [(3, y), (14, y)], 5, '#14161e', '#dfe8f6', '#ffffff')
    al |= im.any(2); return im, al
PED = _pedal()
def cx(te):
    if te < 0: return float(chaves(te, [(-4, 330), (-2.2, 330), (-1.1, 168), (0, 156)]))
    return float(chaves(te, [(0, 156), (.3, 132), (.42, 138), (.6, 134), (1.3, 330)]))


def cena(te):
    im = PAR.copy(); d = treme(te, 5); por(im, ferir(PERNA, te, BX, BY, r=5, desce=50, halo=44, n=2, furos=((-4, -20), (2, 0), (-6, 20)), marca='#e8907a'), d, 0); x = cx(te)
    if x < 325:
        if te < .3: [cv2.ellipse(im, (int(x + 176), BY + 84), (70 + k * 14, 70 + k * 14), 0, 200 + k * 9, 262, (255, 255, 255), 2) for k in range(3)]
        por(im, PED, x, BY - 68)
    impacto(im, te, .28, BX + 6, BY, 56, 14); return im


CAM_FORA = camf(134, 334, 2.3, 266); ALVO = (BX - 2, BY + 2); BATE = (.3, 8); GRITO = (.34, 1.05, 'TÓIN!', 180, 196, '#e0202a'); MIRA = 66

# ------------------------------------------------------------ dentro: pele fina em cima do osso
T = Tecido(221, casca=11, epi=48, derme=84, gord=36, fundo='osso', suor=(16, 316), vaso=92, nervo=126); XC = 165; XS = (75, 165, 255); FIM = 396
def _bloco():
    im, al = vazio(330, 330)
    for x in XS:
        q = np.array([(x - 11, 160), (x + 11, 160), (x + 7, 326), (x - 7, 326)], np.int32); cv2.fillPoly(im, [q], cor('#8f9cb8').tolist()); cv2.fillPoly(im, [np.array([(x - 11, 160), (x - 2, 160), (x - 2, 326), (x - 7, 326)], np.int32)], cor('#e8eef8').tolist()); cv2.polylines(im, [q], True, cor('#14161e').tolist(), 2)
        for y in range(172, 320, 12): cv2.line(im, (x - 9, y), (x + 9, y + 4), cor('#4a5470').tolist(), 2)
    ret(im, 0, 0, 330, 166, '#ec5030', '#ff8a60', '#7a1a10'); [ret(im, x - 22, 128, 44, 34, '#4a5470', '#aeb9cf', '#14161e') for x in XS]; [cv2.line(im, (0, y), (329, y), cor('#c83a20').tolist(), 3) for y in (30, 64, 98)]; al |= im.any(2); return im, al
BLO = _bloco(); RN = ruido(W, H, 8, 7, rng); HX = [(rng.uniform(26, 304), rng.uniform(300, 380), rng.uniform(0, 1), int(rng.integers(0, 6)), rng.uniform(0, 6)) for _ in range(120)]


def antes(im, t, e):
    f = rampa(t, 4.8, 9) * (1 - rampa(t, 17, 23)); m = (YY > e['topo'] + 34) & (YY < 402)
    if f > 0: pintura(im, m & (RN + .22 * f > .56), '#6a1a5a' if t < 16 else '#5a7a2a', .5 * f)
    for x, y, a, s, g in HX: 4.9 + a * 3 < t < 16 + a * 5 and colar(im, (HEM if t < 12 else HEM_ROXA if t < 17 else HEM_VERDE)[s], x + 3 * sen(t * 2 + g), y)
    if 4.4 < t < 6.6:                                                        # o osso vibra
        for x in XS:
            for k in range(3): u = ((t - 4.4) * 1.5 - k * .3) % 1.2; u < 1 and cv2.ellipse(im, (x, 408), (int(12 + 60 * u), int(8 + 44 * u)), 0, 0, 180, cor('#ff6a3a').tolist(), 2)


def depois(im, t, e):
    if 7.3 < t < 9.6:                                                        # álcool: queima célula boa
        agua(im, t, 7.4, 9.6, e['topo'], 120, '#e4ecff'); [cv2.polylines(im, [np.array([(x, 214), (x - 8, 196), (x + 6, 184), (x, 158 + 10 * sen(t * 13 + x))], np.int32)], False, cor('#ff9a2a').tolist(), 4) for x in range(40, 310, 34)]
        for k in range(34): x = 20 + (k * 61) % 292; y = 262 + (k * 23) % 90; u = rampa(t, 7.9 + k * .02, 8.5 + k * .02); u > 0 and (cv2.circle(im, (x, int(y - 8 * u)), 6, cor('#ffffff').tolist(), -1), cv2.line(im, (x - 2, int(y - 8 * u) - 2), (x + 2, int(y - 8 * u) + 2), cor('#5a5a7a').tolist(), 1), cv2.line(im, (x + 2, int(y - 8 * u) - 2), (x - 2, int(y - 8 * u) + 2), cor('#5a5a7a').tolist(), 1))
    agua(im, t, 9.9, 11.4, e['topo'], 80, '#7ad8ff'); gelo(im, e['topo'], t, 11.5, 13.5, XC); esfria(im, e['topo'], rampa(t, 11.9, 12.6) * (1 - rampa(t, 13.3, 14.4)), t, XC)
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.95, 272), (4.1, 330), (4.4, FIM - 2), (5.6, FIM - 2), (6.3, -40)], FIM, xs=XS, larg=11, boca=1.6, bico=20, obj=None, estica=36, nivel=[(5.6, FIM), (6.6, 290), (7.6, 250), (9, 244)], incha=20, antes=antes, depois=depois, dor_=(4.1, 11.8), neu=9, mac=6)
def mundo(t):
    im, e = F.mundo(t); return im, e
def _frente(im, t, e): t < 6.35 and por(im, BLO, 0, e['tip'] - 326)
F.frente = _frente
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(4.9, '>', 'CÂMERA LENTA'), (7.2, '>>', 'SEGUNDOS'), (9.8, '>', 'CÂMERA LENTA'), (11.5, '>', 'ÁGUA E SABÃO'), (13.6, '>', '15 MINUTOS')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'PINOS DO PEDAL', 'SEGURAM O TÊNIS', 20, 404, lambda e, t: (165, e['tip'] - 30)), (4.6, 5.6, 'OSSO DA CANELA', 'SEM MÚSCULO NA FRENTE', 20, 84, (165, 412)), (5.8, 7.1, 'SANGUE PRESO', 'FAZ O GALO ROXO', 20, 84, (120, 350)), (10.1, 11.3, 'ÁGUA E SABÃO', 'LIMPAM SEM QUEIMAR', 20, 404, em(120, 10)), (12.0, 13.3, 'GELO', 'SEGURA O INCHAÇO', 20, 404, em(130, 12))] + cura_etiq(FIM, ('CANELA NOVA', 'USE CANELEIRA!'))
AVISO = (7.6, 9.6, 'NÃO PONHA|ÁLCOOL!'); CLARAO = [4.35]; TREME = [(4.05, 4.4, 3), (4.4, 5.4, 6)]
MUSICA = dict(seed=122, tom=-1, bpm=128)
SONS = [(0, 'swish', 1, .3), (.3, 'impacto', 1.1), (.3, 'metal', 1), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (3.5, 'estica', .9, .4), (4.05, 'crava', 1), (4.4, 'impacto', 1.1), (4.4, 'metal', .7), (5.8, 'swish', .7), (6.2, 'bolhas', .9, 1), (7.5, 'agua', .7, .8), (7.8, 'chia', 1.1, 1.5), (7.9, 'erro', 1), (10.0, 'agua', 1, 1.3), (11.8, 'toc', .7), (12.1, 'gelo', 1), (12.8, 'gelo', .8)] + CURA_SOM + [(28.0, 'swish', .8, .8)]
