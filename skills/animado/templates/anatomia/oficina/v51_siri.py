"""#51 Siri no dedo do pé: a pinça trava. Virada: NÃO PUXE! Certo: ficar parado, pôr na água que ele solta; lavar com água limpa e sabão."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Siri no Pé', 'PINÇADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(510)
CHAO = 424; BX, BY = 146, CHAO - 24; BG = praia(rng, 300); P = pe('morena', ('#c8a020', '#f0c838', '#ffe470', '#fff8c0'), '#4a3404', 66); P[1][:215] = False


def _siri(ab):
    """siri olhando para a esquerda; a pinça grande fecha em (30, 100)."""
    im, al = vazio(250, 190); b = '#3a0c08'; t = ['#7a1c10', '#b83418', '#e85a28', '#ff9050', '#ffc8a0']
    c2, a2 = vazio(250, 190); im0, al0 = im, al; im, al = c2, a2
    for s in (-1, 1): [tubo(im, [(160 + s * (18 + k * 8), 120), (160 + s * (44 + k * 14), 104 + k * 12), (160 + s * (50 + k * 16), 152 + k * 4)], 6, b, '#e85a28', '#ffb080') for k in range(3)]
    tubo(im, [(130, 112), (104, 92), (84, 98)], 12, b, '#e85a28', '#ffb080'); tubo(im, [(196, 104), (222, 78), (218, 54)], 10, b, '#e85a28', '#ffb080'); al |= im.any(2)
    forma(im, al, [(112, 108), (124, 84), (160, 74), (198, 84), (210, 108), (188, 134), (160, 140), (132, 134)], t, b, 30); [bol(im, x, y, 3, '#ffd8b0') for x, y in ((144, 100), (160, 94), (178, 102), (152, 118), (172, 120))]; [pol(im, [(114 + k * 9, 92 - k * 4), (120 + k * 9, 82 - k * 4), (124 + k * 9, 90 - k * 3)], '#ffc8a0', b, 1) for k in range(4)]
    for x in (142, 164): lin(im, (x, 80), (x - 4, 58), b, 5); bol(im, x - 4, 54, 9, b); bol(im, x - 4, 54, 7, '#ffffff'); bol(im, x - 7, 55, 3, '#000000')
    por(im0, (im, al | im.any(2)), -40, -30); im, al = im0, al0; al |= im.any(2)
    g = np.zeros_like(al); forma(im, g, [(92, 80), (98, 100), (88, 118), (64, 124), (52, 104), (66, 82)], t, b, 20)
    pol(im, [(74, 84), (54, 66 - ab), (24, 76 - ab), (26, 96 - ab), (34, 88 - ab), (46, 88 - ab * .6), (62, 100)], '#e85a28', b); pol(im, [(74, 122), (54, 134 + ab), (24, 122 + ab), (28, 103 + ab), (36, 110 + ab), (46, 112 + ab * .6), (62, 104)], '#ff9050', b); [pol(im, [(34 + k * 8, 88 - ab + k * 2), (40 + k * 8, 88 - ab + k * 2), (37 + k * 8, 95 - ab + k * 2)], '#fff0d8') for k in range(3)]
    forma(im, g, [(164, 30), (174, 6), (194, 2), (200, 18), (188, 32)], t, b, 14); al |= g; return pronto(im, al)
SI = {k: _siri(k) for k in (0, 14)}
def cena(te):
    im = BG.copy(); sombra(im, 80, CHAO + 4, 100, 8); pu = -14 * abs(sen((te - .6) * 7)) * rampa(te, .5, .7) * (1 - rampa(te, 1.3, 1.6)) if te > .5 else 0; p = P[0].copy()
    if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FXP - 262) / 40., (FYP - 396) / 34.); pintura(p, P[1] & (q < 1), '#e8303f', np.clip(1.25 - q, 0, 1) * .85 * v)
    elif -4.1 < te < -2.4: pintura(p, P[1] & (np.hypot(FXP - 258, FYP - 392) < 9), '#ffb8a0', .6 * (1 - rampa(te, -3.2, -2.4)))
    por(im, (p, P[1]), -122 + treme(te, 4), CHAO - 299 - 120 + pu); x, y = chaves(te, [(-4, (380, BY)), (-2.3, (380, BY)), (-1.1, (196, BY)), (0, (170, BY)), (.3, (BX + 2, BY)), (2.4, (BX + 2, BY))]); s = SI[14 if te < .27 else 0]; balanca = 4 * sen(te * 9) if -2.3 < te < .2 or .5 < te < 1.4 else 0; por(im, s, x - 30, y - 100 + pu + balanca)
    te > .8 and [bol(im, BX - 6 + k * 5, BY + 8 + (te * 34 + k * 11) % 22, 2, '#d8203a') for k in range(3)]; impacto(im, te, .28, BX, BY, 52, 13); return im
CAM_FORA = [(-4, (130, CHAO - 44, 2.0)), (-2.8, (130, CHAO - 50, 1.8)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (150, BY - 8, 1.7)), (2.4, (BX, BY, 2.4))]
ALVO = (BX, BY); BATE = (.3, 6); GRITO = (.34, 1.05, 'CLEC!', 176, 206, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(511, casca=17, epi=60, derme=106, gord=70, fundo='osso', suor=(22, 308), vaso=126, nervo=156); XS = (112, 218); XC = 165; FIM = 330
def _garra():
    """meia pinça com dentinhos; ponta em (70, 300)."""
    im, al = vazio(140, 304); forma(im, al, [(-20, -14), (84, -14), (104, 60), (104, 150), (88, 230), (71, 302), (58, 240), (52, 160), (20, 80)], ['#7a1c10', '#b83418', '#e85a28', '#ff9050', '#ffc8a0'], '#3a0c08', 30); [pol(im, [(102 - max(0, k - 5) * 4, 70 + k * 20), (116 - max(0, k - 5) * 5, 80 + k * 20), (100 - max(0, k - 5) * 5, 90 + k * 20)], '#fff0d8', '#3a0c08', 1) for k in range(9)]; pol(im, [(60, 236), (85, 236), (71, 302)], '#4a1a18', '#3a0c08'); lin(im, (66, 240), (70, 286), '#c88a7a', 2); return pronto(im, al)
GE = _garra(); GD = espelho(GE)


def frente(im, t, e):
    if t > 12.6: return
    ap = float(chaves(t, [(2.9, 44), (3.5, 0), (11.9, 0), (12.2, 46), (12.6, 60)])); up = 420 * rampa(t, 12.0, 12.6); pu = float(chaves(t, [(7.9, 0), (8.2, 26), (8.5, 6), (8.8, 32), (9.3, 0)])); y = e['tip'] - up - pu
    por(im, GE, XS[0] - 70 - ap, y - 301); por(im, GD, XS[1] - 69 + ap, y - 301)
    if 5 < t < 7.8: [pol(im, [(165 + s * (36 - 8 * sen(t * 8)), 268), (165 + s * (36 - 8 * sen(t * 8)), 292), (165 + s * (16 - 8 * sen(t * 8)), 280)], '#ffffff', '#5a0a18') for s in (-1, 1)]


def depois(im, t, e):
    [lascas(im, t, t0, 36, XC, 246, VERM, 1.1, .8, larg=70, seed=s) for t0, s in ((8.2, 3), (8.8, 4))]
    if 10.4 < t < 13.0: agua(im, t, 10.4, 13.0, e['topo'], 40, '#2aa8d8')
    espuma(im, t, 13.1, 15., e['topo'])
F = Ferida(T, [(2.95, 60), (3.5, 238), (3.95, 268), (4.1, 296), (4.6, FIM - 4), (12.6, FIM - 4)], FIM, xs=XS, larg=13, boca=1.7, bico=44, estica=34, cav=[(8, 1), (9, 1.6), (30, 1.6)], nivel=[(12, FIM), (13, 262), (14, 248)], incha=20, frente=frente, depois=depois, dor_=(4.1, 11.8), neu=8, mac=4); mundo = F.mundo
CAM = camera_ferida(350, 1.1)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.3, '>', 'CÂMERA LENTA'), (13.0, '>', 'PÉ DENTRO DA ÁGUA'), (15.0, '>', 'ÁGUA LIMPA E SABÃO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'PINÇA', 'QUEBRA CASCA DE CONCHA', 20, 404, lambda e, t: (112, e['tip'] - 60)), (4.7, 6.0, 'TRAVOU', 'ESPREME A PELE NO MEIO', 20, 404, (165, 290)), (6.1, 7.7, 'ELE TEM MEDO', 'SÓ SOLTA SE SENTIR CALMA', 10, 404, lambda e, t: (112, e['tip'] - 80)), (10.9, 12.8, 'NA ÁGUA', 'ELE SOLTA E FOGE', 20, 404, em(165, -10)), (13.6, 14.9, 'CORTOU FUNDO?', 'VÁ AO POSTO', 20, 404, (112, 296))] + cura_etiq(FIM, ('DEDO INTEIRO', 'OLHE A AREIA ANTES'), x=112)[1:]
AVISO = (8.0, 10.0, 'NÃO PUXE!'); CLARAO = [4.05]; TREME = [(4.05, 4.7, 4), (8.1, 9.2, 4)]
MUSICA = dict(seed=151, tom=5, bpm=120)
SONS = som_f('nhac', 'crava', (.32, 'toc', 1), (.7, 'estica', .8, .5), (4.6, 'crac', .8), (5.2, 'estica', .8, 1), (8.1, 'estica', 1, .4), (8.3, 'erro', 1), (8.6, 'rasga', 1, .4), (10.5, 'agua', 1, 2.2), (12.1, 'mola', 1), (13.3, 'bolhas', .8, 1.2), corta=1)
