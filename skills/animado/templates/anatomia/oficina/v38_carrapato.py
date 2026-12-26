"""#38 Carrapato: crava a boca, cola na pele e incha de sangue. Virada: NÃO ESMAGUE! Certo: pinça rente à pele, puxar reto, lavar; febre = médico."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Carrapato', 'CARRAPATO', 'DIAS DEPOIS'
rng = np.random.default_rng(380)
BX, BY = 126, 330


def _trilha():
    im = campo(rng, 300, arv=((182, 232, 24), (258, 220, 30)))
    for x in range(134, FW, 9): h = 40 + (x * 13) % 44; [cv2.line(im, (x, 372), (x + a, 372 - h), cor(c).tolist(), 3) for a, c in ((-7, '#3a8038'), (4, '#7ac860'))]
    im[372:] = cor('#c89a60'); salpico(im, 374, FH, ['#a87840', '#e0bc80', '#8a6030'], 500, rng); return im
BG = _trilha(); PERNA = coxa('clara', ('#4a3a1a', '#7a6430', '#a89050', '#d8c488'), '#241a08', 84)
def _car(R, an=0):
    """carrapato visto de lado, cabeça à esquerda em (6, 44)."""
    im, al = vazio(150, 92); b = '#1c0a04'
    for k in range(4): x = 34 + k * 9; w = 4 * sen(k * 2 + an); [tubo(im, [(x, 46), (x - 10 + k * 4, 46 + s * 26 + w), (x - 20 + k * 7, 46 + s * 36 + w)], 4, b, '#8a4420', None) for s in (-1, 1)]
    al |= im.any(2); carne(im, al, [(44 + R, 45, R, 44 + R * 1.25, 45, R)], k=5, tons=['#4a1a0c', '#7a3018', '#a84c28', '#d87c4c', '#ffb890'], borda=b); carne(im, al, [(24, 45, 9, 34, 45, 13)], k=4, tons=['#2a0e06', '#4a1c0c', '#7a3018', '#a84c28'], borda=b); tubo(im, [(6, 45), (20, 45)], 5, b, '#5a2410', None); [bol(im, 26, 45 + s * 6, 3, '#ffffff') for s in (-1, 1)]; [bol(im, 25, 45 + s * 6, 1, '#000000') for s in (-1, 1)]; return pronto(im, al)
FINO = [_car(17, 0), _car(17, 1.6)]; GORDO = _car(30)
def bicho(te): return GORDO if 1.0 < te < 15 else FINO[int(te * 9) % 2]
cena = cena_obj(BG, PERNA, (BX, BY), bicho, (6, 45), [(-4, (330, BY)), (-2.2, (330, BY)), (-1.1, (190, BY - 8)), (0, (164, BY)), (.3, (BX + 6, BY)), (2.4, (BX + 6, BY))], dict(r=3, desce=0, halo=44, n=0), 2, linhas='', R=48)
CAM_FORA = camf(140, 326, 2.2, 262); ALVO = (BX + 8, BY); BATE = (.3, 3); GRITO = (.34, 1.05, 'NHAC!', 174, 226, '#e0202a'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(381, casca=12, epi=52, derme=114, gord=80, fundo='musculo', suor=(18, 314), vaso=112, nervo=164); XC = 165; FIM = 350
def _boca():
    """tromba cheia de dentes virados para trás; ponta em (30, 130)."""
    im, al = vazio(60, 134); pol(im, [(18, 0), (42, 0), (40, 90), (31, 132), (29, 132), (20, 90)], '#8a4420', '#1c0a04'); lin(im, (24, 0), (27, 110), '#d87c4c', 3)
    for y in range(20, 122, 13): w = 11 if y < 90 else 11 - (y - 90) * .22; [pol(im, [(30 + s * w, y + 7), (30 + s * (w + 9), y - 7), (30 + s * (w - 1), y - 2)], '#ffc890', '#1c0a04', 1) for s in (-1, 1)]
    return pronto(im, al)
BO_ = _boca(); GER = nuvem_de(rng, 26, (165,), 340, 90, 60, 7.9, .8, (13.6, 16.)); DD = dedo_g('clara', -62); DE = dedo_g('clara', 62, True)


def corpo(im, x, y, R, t, sangue):
    b = '#1c0a04'; [tubo(im, [(x + s * 14, y - 12), (x + s * (44 + k * 14), y - 34 - k * 10 + 3 * sen(t * 5 + k)), (x + s * (60 + k * 17), y + 4 - k * 3)], 7, b, '#8a4420', '#d87c4c') for s in (-1, 1) for k in range(4)]
    a = np.zeros((H, W), bool); carne(im, a, [(x, y - 26 - R, R, x, y - 26 - R * 1.3, R)], k=8, tons=['#4a1a0c', '#7a3018', '#a84c28', '#d87c4c', '#ffb890'], borda=b); q = np.hypot((XX - x) / (R * .8), (YY - y + 26 + R * 1.15) / (R * .95)) < 1; pintura(im, q, '#c01838', .75 * sangue)
    carne(im, a, [(x, y - 14, 19, x, y - 22, 22)], k=5, tons=['#2a0e06', '#4a1c0c', '#7a3018', '#a84c28'], borda=b); [(bol(im, x + s * 10, y - 22, 6, '#ffffff'), bol(im, x + s * 10, y - 20, 3, '#000000')) for s in (-1, 1)]


def frente(im, t, e):
    if t > 13.0: return
    up = 0
    if t > 10.4: up = float(chaves(t, [(11.5, 0), (12.2, 26), (13.0, 470)]))
    y = e['tip'] - up; R = float(chaves(t, [(4.4, 24), (7.4, 52), (8.2, 52), (8.5, 38), (9.6, 44), (11.4, 48)])); corpo(im, XC, y - 104 if t < 4.5 else e['topo'][XC] - 4 - up, R, t, rampa(t, 5, 7)); por(im, BO_, XC - 30, y - 131)
    if 5.0 < t < 7.8: [colar(im, HEM[k % 6], XC, mistura(346, 170, (t * 1.1 + k / 6) % 1)) for k in range(6)]
    if 7.8 < t < 9.8:
        f = float(chaves(t, [(7.8, 200), (8.2, 60), (8.5, 34), (9.2, 34), (9.8, 220)])); [por_dedo(im, d, XC + s * f, e['topo'][XC] - 26 - R) for s, d in ((1, DD), (-1, DE))]
    if 10.7 < t: por(im, PINCA, XC - 60, float(chaves(t, [(10.7, -360), (11.3, e['topo'][XC] - 306), (11.5, e['topo'][XC] - 304)])) - up)


def depois(im, t, e):
    bolas(im, t, GER, '#a0ff6a', '#1c5a1c', 5); lascas(im, t, 8.45, 30, XC, 240, VERM, 1, .7, larg=24, seed=3); espuma(im, t, 13.2, 15., e['topo'])
    if 4.6 < t < 12: q = np.hypot((XX - XC) / 40., (YY - e['topo'] - 6) / 14.); m = (q < 1) & (YY > e['topo'] - 5); pintura(im, m, '#f4ecc0', .8 * rampa(t, 4.6, 5.4) * (1 - rampa(t, 11.6, 12)))
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 262), (4.1, 300), (4.5, FIM - 4), (11.6, FIM - 4), (12.2, FIM - 4)], FIM, larg=11, boca=1.3, bico=50, estica=26, nivel=[(4.6, FIM), (6, 300), (12, 262), (13, 248)], incha=12, frente=frente, depois=depois, dor_=(7.9, 10), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15); CAM[5] = (6.2, (165, 262, 1.0))
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', 'HORAS CHUPANDO'), (10.2, '>', 'CÂMERA LENTA'), (13.1, '>', 'PUXE RETO'), (15.0, '>', 'ÁGUA E SABÃO'), (18.6, '>>', 'DIA 2'), (21.2, '>>', 'DIA 5'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.9, 'BOCA', 'CHEIA DE DENTINHOS', 20, 404, lambda e, t: (165, e['tip'] - 40)), (4.7, 6.0, 'COLA', 'ELE SE CIMENTA NA PELE', 20, 404, em(140, 6)), (6.1, 7.6, 'SANGUE', 'ELE INCHA ATÉ NÃO DAR', 20, 404, lambda e, t: (165, e['topo'][165] - 70)), (9.1, 10.3, 'GERMES', 'PODEM DAR FEBRE MACULOSA', 10, 404, (180, 345)), (11.3, 12.8, 'PINÇA', 'RENTE À PELE, SEM TORCER', 10, 404, em(158, -8)), (13.6, 14.9, 'FEBRE DEPOIS?', 'VÁ AO MÉDICO E CONTE', 20, 404, em(140, 20))] + cura_etiq(FIM, ('PELE LIMPA', 'OLHE O CORPO NA TRILHA'))[1:]
AVISO = (7.9, 9.8, 'NÃO ESMAGUE!'); CLARAO = [4.05]; TREME = [(4.05, 4.5, 2), (8.3, 9.2, 3)]
MUSICA = dict(seed=138, tom=1, bpm=120)
SONS = som_f('nhac', 'crava', (4.7, 'raspa', .6, .5), (5.2, 'bolhas', 1, 2.2), (8.3, 'estica', .9, .3), (8.45, 'bolhas', 1, .8), (8.6, 'erro', 1), (9.2, 'bacteria', .9), (11.4, 'toc', .7), (12.2, 'sobe', 1), (13.3, 'agua', 1, 1.6), corta=1)
