"""#50 Formiga de fogo: morde para segurar e ferroa girando. Virada: NÃO ESTOURE A BOLINHA! Certo: lavar, gelo no pano; falta de ar = emergência."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Formiga de Fogo', 'FERROADAS', 'DIAS DEPOIS'
rng = np.random.default_rng(500)
PX, CHAO = 178, 430
BG = campo(rng, 316); P = pe('clara', ('#8a1a4a', '#c0306a', '#f05a94', '#ffa0c4'), '#3a0a20', 80)
def formiga(im, x, y, s=1., vira=1, t=0.):
    b = '#2a0604'; k = lambda v: v * s; X_ = lambda v: x + vira * k(v)
    for j, a in enumerate((-8, 0, 8)): w = 3 * sen(t * 16 + j * 2); [tubo(im, [(X_(a * .5), y), (X_(a + d * 3), y - k(6)), (X_(a * 1.5 + w + d * 5), y + k(8))], max(1, int(k(1.6))), b, '#8a1c0c', None) for d in (-1, 1)]
    for a, r1, r2, c in ((15, 10, 7, '#5a1208'), (0, 6, 4, '#c83414'), (-12, 7, 6, '#e04a1c')): elp(im, X_(a), y - k(2), k(r1) + 1, k(r2) + 1, b); elp(im, X_(a), y - k(2), k(r1), k(r2), c); elp(im, X_(a) - k(2), y - k(4), max(1, k(r1 * .4)), max(1, k(r2 * .3)), '#ff9a6a')
    bol(im, X_(-14), y - k(4), max(1, k(1.6)), '#ffffff'); [tubo(im, [(X_(-17), y - k(5)), (X_(-22), y - k(12 + d)), (X_(-26), y - k(9 + d))], 1, b, '#8a1c0c', None) for d in (0, 3)]
def objeto(im, te):
    am = 52 - 30 * rampa(te, .2, .36); q = [(PX - 86, CHAO + 8), (PX - 50, CHAO - am * .6), (PX - 14, CHAO - am), (PX + 14, CHAO - am), (PX + 48, CHAO - am * .6), (PX + 84, CHAO + 8)]; a = np.zeros((FH, FW), bool); forma(im, a, q, ['#6a2c14', '#94441e', '#b85c2c', '#d88048', '#f0a870'], '#3a1408', 30); [bol(im, PX - 60 + (k * 37) % 120, CHAO - 4 - (k * 13) % 14, 1, '#6a2c14') for k in range(30)]
    for k in range(12):
        u = max(0, te - .3) * 60 * (.6 + (k % 4) * .2); s = -1 if k % 2 else 1; x = PX + s * (20 + (k * 23) % 60 + u); y = CHAO + 4 + (k * 7) % 16 - (max(0, 34 - abs(x - PX) * .5) if te < .3 else 0); -20 < x < 320 and formiga(im, x, y, .75, -s, te + k)
def cola(im, te, sola): pass
def extra(im, te):
    if .3 < te < 3:
        y = 299 + float(chaves(te, [(.3, CHAO - 44 - 299), (.45, CHAO - 49 - 299), (.95, CHAO - 104 - 299), (2.4, CHAO - 108 - 299)]))
        for k in range(6): u = rampa(te, .4 + k * .1, 1.2 + k * .1); formiga(im, PX - 66 + k * 26, y - 6 - (18 + (k * 23) % 46) * u, .8, 1 if k % 2 else -1, te * 1.0 + k)
        if te > 1: [(bol(im, PX - 40 + k * 22, y - 18 - (k * 11) % 20, 4, '#c01838'), bol(im, PX - 40 + k * 22, y - 18 - (k * 11) % 20, 2, '#fff4c8')) for k in range(5)]
cena = cena_pe(BG, P, PX, CHAO, 44, objeto, 3, (74, 40), False, extra, R=58)
CAM_FORA = cam_pe(PX, CHAO); ALVO = (PX, CHAO - 124); BATE = (.3, 4); GRITO = (.34, 1.05, 'AI AI AI!', 20, 196, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(501, casca=15, epi=58, derme=108, gord=78, fundo='musculo', suor=(18, 314), vaso=128, nervo=164); XC = 222; FIM = 330
def _corpo():
    """formiga gigante de lado: cabeça à esquerda, barriga dobrada; ferrão sai em (222, 176)."""
    im, al = vazio(300, 200); b = '#2a0604'; t = ['#7a1408', '#b02a10', '#e04a1c', '#ff8a4a', '#ffd0a0']
    for x, a in ((108, -40), (126, -4), (146, 40)): [tubo(im, [(x, 110), (x + a * .7 + d * 8, 78), (x + a + d * 12, 172)], 6, b, '#a83014', '#ff9a6a') for d in (-1, 1)]
    al |= im.any(2); carne(im, al, [(120, 104, 18, 146, 100, 16)], k=5, tons=t, borda=b); carne(im, al, [(166, 104, 8, 172, 104, 8)], k=3, tons=t, borda=b); carne(im, al, [(208, 98, 36, 224, 122, 30), (224, 122, 26, 224, 150, 14)], k=6, tons=['#2a0806', '#4a100a', '#7a2010', '#b8482a', '#ff9a7a'], borda=b); [cv2.ellipse(im, (208 + k * 4, 100 + k * 14), (34 - k * 3, 12), 20, 20, 160, cor('#2a0806').tolist(), 2) for k in range(3)]
    carne(im, al, [(66, 108, 32, 78, 112, 27)], k=5, tons=t, borda=b); bol(im, 58, 98, 9, '#ffffff'); bol(im, 56, 100, 5, '#000000'); lin(im, (44, 82), (70, 90), b, 5); [tubo(im, [(48, 82), (30, 50), (10, 58 + d)], 4, b, '#a83014', None) for d in (0, 14)]; tubo(im, [(46, 126), (36, 150), (50, 172)], 9, b, '#7a1408', '#ff9a6a'); tubo(im, [(70, 134), (74, 156), (58, 172)], 9, b, '#7a1408', '#ff9a6a'); return pronto(im, al)
CO = _corpo(); VEN = nuvem_de(rng, 60, (XC,), 318, 66, 54, 4.6, 2.4, (13., 16.)); AG_ = PINCA


def frente(im, t, e):
    if t < 7.6:                                                              # ferrão e corpo
        y = e['tip']; yb = min(y - 40, e['topo'][XC] - 6) if t > 3.5 else y - 56; sai = 300 * rampa(t, 7.0, 7.6); g = 4 * sen(t * 5) if 4.4 < t < 6.8 else 0; pol(im, [(XC - 7 + g, yb - 14 - sai), (XC + 7 + g, yb - 14 - sai), (XC + 3, y - 34 - sai), (XC, y - sai), (XC - 3, y - 34 - sai)], '#ffb84a', '#2a0604'); lin(im, (XC + g, yb - 10 - sai), (XC, y - 12 - sai), '#e8ff6a', 2); por(im, CO, XC - 224 + g, yb - 176 - sai)
    if 7.6 < t < 14.8:                                                       # bolinha branca
        f = rampa(t, 7.6, 8.1) * (1 - rampa(t, 13.6, 14.8)) * (1 - .55 * rampa(t, 9.2, 9.35) * (1 - rampa(t, 10.2, 11))); a = 27 * f
        if f > .1: q = np.hypot((XX - XC) / 42., (YY - e['topo'] - 3) / max(1, a)); m = (q < 1) & (YY < e['topo'] + 9); im[m] = cor('#fff4d0'); im[m & (q > .8)] = cor('#ffc8b0'); im[m & (q > .93)] = cor('#a84050'); [bol(im, XC - 18 + k * 9, e['topo'][XC] - a * .42 + 3 * sen(t * 3 + k), 3, '#e8d890') for k in range(5)]
    if 8.3 < t < 10.1: [por_dedo(im, d, XC + s * float(chaves(t, [(8.3, 260), (8.8, 62), (9.2, 34), (9.6, 38), (10.1, 280)])), e['topo'][XC] - 4) for s, d in ((1, DD), (-1, DE))]
DD = dedo_g('clara', -58); DE = dedo_g('clara', 58, True)


def depois(im, t, e):
    bolas(im, t, VEN, '#ffd83a', '#8a4a04', 4); lascas(im, t, 9.2, 44, XC, 232, ('#fff4d0', '#ffd890', RED), 1.2, .9, larg=26, seed=3)
    for k in range(14): f = (k * .37) % 1; ator(im, t, BAC, [(9.3 + f * .6, (XC + (k - 7) * 12, 190)), (10.2 + f * .4, (XC + (k - 7) * 6, 254 + (k * 17) % 30)), (11.2, (XC + (k - 7) * 6, 280 + 20 * f)), (12.2 + f * .4, (XC + 60 - k * 9, 130 + (k * 29) % 50))], 8, k)
    agua(im, t, 10.9, 12.6, e['topo'], 80, '#6ad0ff'); gelo(im, e['topo'], t, 12.7, 15.0, XC, 88); esfria(im, e['topo'], rampa(t, 13.2, 14) * (1 - rampa(t, 14.8, 15.8)), t, XC)
F = Ferida(T, [(2.95, 90), (3.5, 238), (3.95, 262), (4.1, 280), (4.5, FIM - 4), (7, FIM - 4)], FIM, xs=(XC,), larg=9, boca=1.4, bico=40, estica=20, nivel=[(7.2, FIM), (9, 262)], incha=18, frente=frente, depois=depois, dor_=(4.1, 12.4), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.2, 205); CAM[4] = (6.2, (165, 262, 1.0)); CAM[5] = (7.6, (190, 300, 1.0))
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.4, '>>', 'SEGUNDOS'), (10.6, '>>', 'DIA 1'), (12.6, '>', 'ÁGUA E SABÃO'), (15.0, '>', 'GELO COM PANO'), (18.6, '>>', 'DIA 2'), (21.2, '>>', 'DIA 5'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.9, 'FERRÃO', 'ELA MORDE E FERROA', 20, 404, lambda e, t: (222, e['tip'] - 16)), (4.6, 5.9, 'VENENO', 'ARDE FEITO BRASA', 20, 404, (222, 320)), (6.0, 7.2, 'E REPETE!', 'UMA FORMIGA, VÁRIAS VEZES', 10, 404, (222, 300)), (7.6, 8.2, 'BOLINHA', 'PROTEGE A FERIDA', 20, 404, em(222, -10)), (12.9, 14.9, 'FALTA DE AR?', 'LIGUE 192 NA HORA', 20, 404, em(200, 16))] + cura_etiq(350, ('SEM CICATRIZ', 'OLHE ONDE PISA'), x=222)[1:]
AVISO = (8.3, 10.5, 'NÃO ESTOURE|A BOLINHA!'); CLARAO = [4.05]; TREME = [(4.05, 4.6, 3), (9.2, 9.8, 3)]
MUSICA = dict(seed=150, tom=3, bpm=128)
SONS = som_f('nhac', 'crava', (.36, 'nhac', .8), (.7, 'nhac', .8), (4.6, 'chia', 1, 1.6), (5.4, 'crava', .7), (6.2, 'crava', .7), (7.7, 'cresce', .6, .5), (9.2, 'plaq', 1.1), (9.3, 'erro', 1), (9.6, 'bacteria', 1), (11.0, 'agua', 1, 1.5), (13.1, 'gelo', 1), (14.0, 'gelo', .8), corta=1)
