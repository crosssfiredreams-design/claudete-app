"""#42 Espeto quente na mão: fura e queima ao mesmo tempo. Virada: NÃO PASSE MANTEIGA! Certo: água corrente fresca 20 min, gaze limpa, posto."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Espeto Quente', 'FURO QUENTE', 'SEMANAS DEPOIS'
rng = np.random.default_rng(420)
BRACO, TOPO = punho('negra', ['#8a1a1a', '#c02a2a', '#f05048', '#ff9a88', '#3a0808'], 352); BX = 128; BY = int(TOPO[BX])


def _churras():
    im = campo(rng, 318, ('#5ab8f0', '#8ad0f6', '#c0e8fc')); ret(im, 176, 214, 110, 20, '#3a3a4c', '#6a6a84', '#14141c'); ret(im, 182, 234, 98, 34, '#8a3a2a', '#c05a3c', '#3a140c')
    for x in range(184, 278, 11): bol(im, x, 212, 6, ('#ff7a1a', '#e03a14', '#ffc83a')[x % 3])
    for x in (190, 268): ret(im, x, 268, 7, 62, '#3a3a4c')
    for k, x in enumerate((196, 226, 256)): tubo(im, [(x, 200), (x, 160)], 3, ESC, '#dfe8f6', None); [ret(im, x - 9, 166 + j * 11, 18, 9, c, '#ffb088', '#3a140c') for j, c in enumerate(('#8a3a1c', '#c0502a', '#8a3a1c'))]
    im[410:] = madeira(FW, FH - 410, rng); ret(im, 0, 406, FW, 5, '#ffe0b0', None, '#5a3214'); return im
BG = _churras()
def _esp():
    """espeto em pé com carne, ponta em (24, 226)."""
    im, al = vazio(48, 230); pol(im, [(20, 0), (28, 0), (28, 200), (24, 228), (20, 200)], '#dfe8f6', ESC, 1); pol(im, [(20, 170), (28, 170), (28, 200), (24, 228), (20, 200)], '#ff7a2a', '#7a1a04', 1); al |= im.any(2)
    for j, c in enumerate(('#7a3018', '#3f9a40', '#a8482a', '#e8c23a', '#7a3018')): y = 24 + j * 27; forma(im, al, [(5, y + 4), (14, y), (36, y + 1), (43, y + 8), (42, y + 20), (32, y + 25), (10, y + 24), (4, y + 15)], [c, c, c, '#ffb48a' if j % 2 == 0 else '#e8ff9a'], '#240c04', 10, 1)
    return pronto(im, al)
ESPE = _esp(); FUM = lambda im, x, y, te, n=3: [cv2.polylines(im, [np.array([(x - 16 + k * 16 + 5 * sen(z / 7. + te * 7), y - z) for z in range(0, 40, 4)], np.int32)], False, cor('#f4f4f4').tolist(), 3) for k in range(n)]
def pinta(m, al, te):
    if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FX_ - BX) / 24., (FY_ - BY - 10) / 18.); pintura(m, al & (q < 1.25 * v), '#ffd0b0', .8); pintura(m, al & (q < .75 * v), '#3a1008', .7)
cena = cena_obj(BG, BRACO, (BX, BY + 10), ESPE, (24, 226), [(-4, (BX, -30)), (-2.2, (BX, -30)), (-1, (BX, BY - 74)), (-.5, (BX, BY - 80)), (0, (BX, BY - 42)), (.3, (BX, BY + 14)), (.55, (BX, BY + 12)), (1.2, (BX + 30, -30))], dict(r=5, desce=42, halo=44, n=3, marca='#8a4a3a'), pinta=pinta, chao=(120, 470, 150, 9), extra=lambda im, te: .4 < te < 2.4 and FUM(im, BX, BY, te))
CAM_FORA = cam_braco(BX, BY, 2.4); ALVO = (BX, BY + 12); BATE = (.3, 6); GRITO = (.34, 1.05, 'TSSS!', 182, 262, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(421, casca=14, epi=54, derme=106, gord=78, fundo='musculo', suor=(20, 312), vaso=122, nervo=160); XC = 165; FIM = 420; RN = ruido(W, H, 8, 8, rng)
def _den():
    im, al = vazio(80, 440); pol(im, [(18, -10), (62, -10), (60, 330), (42, 438), (38, 438), (20, 330)], '#e8501a', '#5a1004'); pol(im, [(24, -10), (40, -10), (40, 430), (26, 330)], '#ffb03a'); pol(im, [(29, -10), (35, -10), (38, 400), (31, 330)], '#fff4b0'); [bol(im, 26 + (y * 7) % 30, y, 2, '#ffe88a') for y in range(10, 400, 22)]; return pronto(im, al)
DEN = _den(); MANT = ['#c89018', '#ecc038', '#ffe470', '#fff8c0']


def antes(im, t, e):
    v = float(chaves(t, [(4.1, 0), (6.4, 1), (8.4, 1.05), (10, 1.4), (12, 1.4), (13.6, 1.0), (23.6, 0)])); q = np.hypot((XX - XC) / 74., (YY - 300) / 150.) + (RN - .5) * .5; m = YY > e['topo']
    if v > 0: pintura(im, m & (q < v), '#ffd8b8', .5); pintura(im, m & (q < v * .62), '#5a2418', .55)


def frente(im, t, e):
    if 7.6 < t < 12:                                                         # manteiga derretendo por cima
        u = rampa(t, 8.0, 8.8) * (1 - rampa(t, 10.7, 11.6)); g = 34 * u * np.exp(-np.abs((X - XC) / 92.) ** 3) * (1 + .12 * np.sin(X / 9. + t * 3)); m = (YY < e['topo'] + 2) & (YY > e['topo'] - g); im[m] = cor('#ffd84a'); im[m & (YY < e['topo'] - g + 4)] = cor('#fff8c0'); im[m & (YY > e['topo'] - 3)] = cor('#c89018')
        if t < 9.4: a = np.zeros((H, W), bool); y = float(chaves(t, [(7.6, -90), (8.1, 168), (8.9, 190)])); s = 1 - .75 * rampa(t, 8.2, 9.3); forma(im, a, [(165 - 46 * s, y), (165 + 46 * s, y), (165 + 46 * s, y + 46 * s), (165 - 46 * s, y + 46 * s)], MANT, '#7a5004', 14, 1, True)
        if 8.8 < t < 10.6: [pol(im, [(165 + s * 60 - 10, 300), (165 + s * 60 + 10, 300), (165 + s * 60, 300 + 26 + 8 * sen(t * 9))], '#ff7a2a', '#7a1a04') for s in (-1, 1)]; dor_luz(im, t, 8.8, 10.6, XC, 330, 70, 9, '#ff9a3a')


def depois(im, t, e):
    if 4.1 < t < 7.6: [cv2.polylines(im, [np.array([(x + 6 * sen(z / 8. + t * 7), e['topo'][x] - 4 - z) for z in range(0, 62, 4)], np.int32)], False, cor('#e8ecf4').tolist(), 4) for x in (112, 140, 192, 220)]
    agua(im, t, 10.6, 13.3, e['topo'], 130, '#6ad0ff'); gaze(im, e['topo'], t, 13.3, 16.4, XC, 96, .35)
F = Ferida(T, [(2.95, 50), (3.5, 236), (3.95, 276), (4.1, 330), (4.5, FIM - 6), (5.7, FIM - 6), (6.4, -60)], FIM, larg=19, boca=1.6, bico=80, obj=DEN, pega=(40, 438), some=6.5, estica=38, nivel=[(5.8, FIM), (7.4, 320), (11, 270), (13, 252)], incha=14, antes=antes, frente=frente, depois=depois, dor_=(4.1, 12), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.6, '>>', 'SEGUNDOS'), (10.6, '>', 'CÂMERA LENTA'), (13.3, '>', '20 MINUTOS'), (16.4, '>', 'GAZE LIMPA')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'ESPETO', 'MAIS DE 200 GRAUS', 20, 404, lambda e, t: (165, e['tip'] - 70)), (4.6, 5.9, 'FURA E COZINHA', 'TUDO AO MESMO TEMPO', 20, 84, (200, 330)), (6.1, 7.5, 'CALOR', 'CONTINUA DESCENDO', 20, 404, (120, 340)), (10.9, 13.1, 'ÁGUA CORRENTE', 'FRESCA, SEM GELO', 20, 404, em(140, -8)), ] + cura_etiq(FIM, ('PELE NOVA', 'PODE VIRAR A CARNE'))
AVISO = (8.3, 10.4, 'NÃO PASSE|MANTEIGA!'); CLARAO = [4.05]; TREME = [(4.05, 4.8, 4), (8.9, 10, 2)]
MUSICA = dict(seed=142, tom=3, bpm=120)
SONS = som_f('chia', 'crava', (.32, 'crava', .8), (4.1, 'chia', 1.2, 1.6), (6.0, 'swish', .8), (8.2, 'toc', .7), (8.6, 'chia', 1, 1.4), (8.9, 'erro', 1), (10.7, 'agua', 1.1, 2.4), (13.7, 'toc', .7), corta=1)
