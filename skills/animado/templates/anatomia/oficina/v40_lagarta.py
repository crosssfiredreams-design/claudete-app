"""#40 Lagarta de fogo: cada cerda é uma ampola de veneno que quebra na pele. Virada: NÃO ESFREGUE! Certo: lavar sem esfregar, compressa fria, hospital com a foto."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Lagarta de Fogo', 'QUEIMADURA', 'DIAS DEPOIS'
rng = np.random.default_rng(400)
BRACO, TOPO = punho('morena', ['#8a2a5a', '#c04480', '#f070a8', '#ffb0d0', '#3a0c24'], 366); BX = 122; BY = int(TOPO[BX])


def _pomar():
    im = campo(rng, 316, arv=((250, 246, 20),)); tubo(im, [(-10, 92), (120, 70), (230, 84), (320, 60)], 19, '#3a1c0a', '#8a5a30', '#c89058')
    for x, y, g in ((26, 104, .6), (70, 60, -.6), (108, 92, .8), (176, 60, -.5), (214, 100, .7), (262, 58, -.4), (286, 90, .5)): elp(im, x, y, 21, 9, '#1c5a24', math.degrees(g)); elp(im, x, y, 19, 7, '#4ab04a', math.degrees(g)); lin(im, (x - 14 * cos(g), y - 14 * sen(g)), (x + 14 * cos(g), y + 14 * sen(g)), '#9cf08a', 1)
    for x, y in ((50, 122), (196, 118)): bol(im, x, y, 13, '#5a0a10'); bol(im, x, y, 11, '#e8402a'); bol(im, x - 4, y - 4, 3, '#ffb090')
    return im
BG = _pomar()
def _lag(k):
    """lagarta peluda; barriga em (75, 78)."""
    im, al = vazio(150, 84); n = 7; xs = [22 + j * 18 for j in range(n)]; ys = [58 + 4 * sen(j * 1.3 + k) for j in range(n)]
    for x, y in zip(xs, ys):
        for g in (-.9, -.45, 0, .45, .9): p = (x + 30 * sen(g), y - 34 * cos(g)); tubo(im, [(x, y), p], 3, '#1c3a0c', '#6ac83a', None); [lin(im, p, (p[0] + 9 * sen(g + d), p[1] - 9 * cos(g + d)), '#c8ff8a', 1) for d in (-.7, 0, .7)]; [lin(im, (x + 18 * sen(g), y - 20 * cos(g)), (x + 18 * sen(g) + 8 * sen(g + d), y - 20 * cos(g) - 8 * cos(g + d)), '#9ae05a', 1) for d in (-1, 1)]
    al |= im.any(2)
    for j, (x, y) in enumerate(zip(xs, ys)): carne(im, al, [(x, y, 13, x + 4, y + 1, 13)], k=3, tons=['#5a3410', '#8a5a1c', '#c08a34', '#f0c060', '#fff0a8'], borda='#241204'); bol(im, x + 2, y - 2, 3, '#ffffff'); [elp(im, x + d, y + 14, 3, 4, '#5a3410') for d in (-3, 5)]
    x, y = xs[0], ys[0]; carne(im, al, [(x - 8, y, 13, x - 7, y, 13)], k=3, tons=['#6a1c0c', '#a83418', '#e05a2c', '#ff9a6a'], borda='#241204'); [(bol(im, x - 12 + d, y - 3, 3, '#ffffff'), bol(im, x - 13 + d, y - 3, 1, '#000000')) for d in (0, 8)]; return pronto(im, al)
LAG = [_lag(0), _lag(1.6)]; NF = ruido(FW, FH, 5, 5, rng)
def pinta(m, al, te):
    q = np.hypot((FX_ - BX) / 56., (FY_ - BY - 22) / 26.) + (NF - .5) * .6
    if te > .3:
        v = rampa(te, .4, 1.8); pintura(m, al & (q < 1.2 * v), '#ff3040', .6)
        for k in range(16): x, y = BX - 44 + (k * 37) % 90, BY + 8 + (k * 23) % 32; r = int(5 * rampa(te, .7 + k * .03, 1.5)); r > 1 and (bol(m, x, y, r, '#c01838'), bol(m, x, y, r - 1, '#ffd8c0'))
    elif -4.1 < te < -2.4: pintura(m, al & (q < 1), '#e8806a', .4 * (1 - rampa(te, -3.4, -2.4)))
cena = cena_obj(BG, BRACO, (BX, BY + 2), lambda te: LAG[int(te * 7) % 2], (75, 80), [(-4, (BX, -30)), (-1.4, (BX, -30)), (-1.2, (BX, 70)), (-.7, (BX, 74)), (0, (BX, BY - 58)), (.3, (BX, BY + 6)), (.9, (BX - 4, BY + 6)), (1.5, (-160, BY - 40))], None, 3, (120, 476, 160, 9), pinta=pinta)
CAM_FORA = cam_braco(BX, BY + 6, 2.2); ALVO = (BX, BY + 24); BATE = (.3, 4); GRITO = (.34, 1.05, 'QUEIMA!', 146, 236, '#ffffff'); MIRA = 72

# ------------------------------------------------------------ dentro
T = Tecido(401, casca=12, epi=52, derme=112, gord=82, fundo='musculo', suor=(), vaso=126, nervo=164); XS = (55, 110, 165, 220, 275); XC = 165; FIM = 306
def _cer():
    """cerda oca com raminhos; ponta em (40, 300). Dentro, veneno verde."""
    im, al = vazio(80, 304)
    for y in range(30, 210, 34): [tubo(im, [(40, y + 16), (40 + s * 26, y - 8)], 5, '#1c3a0c', '#6ac83a', '#d0ff9a') for s in (-1, 1)]
    pol(im, [(27, 0), (53, 0), (49, 200), (41, 302), (39, 302), (31, 200)], '#6ac83a', '#1c3a0c'); pol(im, [(34, 0), (46, 0), (43, 210), (40, 288), (37, 210)], '#e8ff5a'); lin(im, (31, 0), (34, 196), '#d0ff9a', 2); return pronto(im, al)
CER = _cer(); PR = (-16, 2, -26, 4, -10); VEN = nuvem_de(rng, 70, XS, 296, 46, 60, 4.4, 2., (12.4, 15.)); VEN2 = nuvem_de(rng, 90, XS, 290, 60, 90, 8.3, 1.2, (12.6, 15.4)); DD = dedo('morena')


def frente(im, t, e):
    for k, x in enumerate(XS):
        y = e['tip'] + PR[k]; topo = e['topo'][x]
        if t < 6.0: por(im, CER, x - 40, y - 302 + (0 if t < 5.3 else 0))
        elif t < 11.0 + k * .1: s = CER[1].copy(); s[:max(0, int(302 - (y - topo) - (20 - k * 5 if t < 8.6 else -4)))] = False; por(im, (CER[0], s), x - 40, y - 302)
        if 6.0 <= t < 6.7: u = t - 6; por(im, girar((CER[0][:150], CER[1][:150]), 200 * u * (1 if k % 2 else -1)), x - 40 + (k - 2) * 60 * u, 60 - 260 * u + 420 * u * u)
    if 7.8 < t < 10.2: y = float(chaves(t, [(7.8, -330), (8.2, 0), (9.6, 0), (10.2, -340)])); xm = 165 + 86 * sen((t - 8.2) * 7) * rampa(t, 8.2, 8.4); por(im, DD, xm - 100, e['topo'][int(np.clip(xm, 0, W - 1))] - 320 + y)


def depois(im, t, e):
    bolas(im, t, VEN, '#c8ff3a', '#3a5a0c', 5); bolas(im, t, VEN2, '#c8ff3a', '#3a5a0c', 5); lascas(im, t, 6.0, 40, XC, 246, ('#6ac83a', '#e8ff5a', '#d0ff9a'), 1.1, .8, larg=120, seed=3); lascas(im, t, 8.4, 40, XC, 246, ('#6ac83a', '#e8ff5a', RED), 1., .8, larg=120, seed=8)
    if 4.6 < t < 13: [cv2.polylines(im, [np.array([(x + 5 * sen(z / 7. + t * 8), e['topo'][x] - 6 - z) for z in range(0, 34, 4)], np.int32)], False, cor('#ff6a3a').tolist(), 3) for x in range(28, 320, 55)] if t < 7.8 else None
    agua(im, t, 10.6, 12.6, e['topo'], 80, '#6ad0ff'); gelo(im, e['topo'], t, 12.7, 15., XC); esfria(im, e['topo'], rampa(t, 13.2, 14) * (1 - rampa(t, 14.8, 15.8)), t, XC)
F = Ferida(T, [(2.95, 70), (3.5, 236), (3.95, 262), (4.1, 286), (4.4, FIM - 6), (8.3, FIM - 6), (8.7, FIM), (12, FIM)], FIM, xs=XS, larg=9, boca=1.4, bico=40, estica=24, nivel=[(10.8, FIM), (12.4, 254)], incha=20, frente=frente, depois=depois, dor_=(4.1, 13), neu=10, mac=5); mundo = F.mundo
CAM = camera_ferida(340, 1.05)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.4, '>', 'CÂMERA LENTA'), (12.6, '>', 'ÁGUA SEM ESFREGAR'), (15.0, '>', 'COMPRESSA FRIA'), (18.6, '>', 'NO HOSPITAL'), (21.2, '>>', 'DIA 3'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.9, 'CERDAS', 'PARECEM UM PINHEIRINHO', 20, 404, lambda e, t: (165, e['tip'] - 80)), (4.5, 5.9, 'VENENO', 'CADA CERDA É UMA AMPOLA', 10, 404, (114, 300)), (6.1, 7.6, 'QUEBROU', 'E QUEIMA FEITO FOGO', 20, 404, (165, 280)), (10.9, 12.5, 'ÁGUA', 'LEVA AS CERDAS EMBORA', 20, 404, em(140, -8)), (13.2, 14.9, 'TIRE UMA FOTO', 'AJUDA O MÉDICO', 20, 404, em(140, 20)), (15.1, 16.6, 'SANGROU? CORRA', 'EXISTE SORO NO SUS', 20, 404, (165, 290))] + cura_etiq(340, ('PELE CALMA', 'OLHE ANTES DE ENCOSTAR'))[2:]
AVISO = (8.0, 10.0, 'NÃO ESFREGUE!'); CLARAO = [4.05]; TREME = [(4.05, 4.6, 3), (8.3, 9.6, 3)]
MUSICA = dict(seed=140, tom=2, bpm=128)
SONS = [(0, 'cai', .9, .3), (.3, 'chia', 1.2, .9), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (4.05, 'crava', 1), (4.4, 'chia', .9, 1.4), (6.0, 'crac', 1), (8.2, 'raspa', 1, 1.3), (8.5, 'erro', 1), (9.0, 'chia', .7, .8), (10.7, 'agua', 1, 1.8), (13.2, 'gelo', 1), (14.2, 'gelo', .8)] + CURA_SOM[2:] + [(28.6, 'cai', .8, .7)]
