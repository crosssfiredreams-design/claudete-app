"""#13 Tiro na perna: bala perdida abre uma cavidade, o vaso rompe, o sangue enche. Virada: NÃO TIRE A BALA! Certo: apertar com pano e SAMU."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Tiro na Perna', 'FERIMENTO', 'MESES DEPOIS'
rng = np.random.default_rng(130)
BX, BY = 150, 186


def _rua():
    im = fundo(['#4aa8e0', '#6cbce8', '#98d2f0', '#c8e8f6'], 210); nuvem(im, 226, 50, 16); nuvem(im, 270, 96, 11)
    for x, y, w, h, c, c2 in ((150, 96, 46, 160, '#d98a5a', '#ffc090'), (200, 60, 50, 200, '#7a8ac0', '#aebcec'), (252, 118, 60, 140, '#e0b45a', '#ffe49a')): predio(im, x, y, w, h, c, c2)
    for x in (196, 262): arvore(im, x, 210, 19)
    ret(im, 0, 252, FW, 26, '#b8bccb', '#e2e6f0', '#7a8096'); im[278:] = cor('#4a4f60'); salpico(im, 280, FH, ['#5c6276', '#3a3e4c', '#6e748a'], 1100, rng); ret(im, 0, 290, FW, 5, '#f2f4fa')
    for x in range(-20, FW, 70): ret(im, x, 400, 44, 7, '#ffd84a')
    return im
RUA = _rua(); PERNA = coxa('morena', meia=True)


def bala(w, h):
    """bala de ponta para baixo."""
    im, al = vazio(w, h); c = w / 2; r = w / 2 - 3
    forma(im, al, [(c - r, 4), (c + r, 4), (c + r, h * .52), (c + r * .8, h * .76), (c + 3, h - 3), (c - 3, h - 3), (c - r * .8, h * .76), (c - r, h * .52)], ['#6a2c0c', '#a8561c', '#e08a34', '#ffc268', '#fff0b8'], '#2e1204', int(r), 1.5)
    for y in (h * .3, h * .36): cv2.line(im, (4, int(y)), (w - 5, int(y)), cor('#7a3a10').tolist(), 2)
    return im, al
B_FORA = tuple(np.rot90(a, 3).copy() for a in bala(26, 62)); B_DENTRO = bala(58, 138)
def bx(te): return float(chaves(te, [(-4, 420), (-1.3, 420), (0, 190)])) if te < 0 else 190 - 60 * te / .3


def cena(te):
    im = RUA.copy(); s = ((FX_ - 90) / 120.) ** 2 + ((FY_ - 486) / 9.) ** 2 < 1; im[s] = (im[s] * .6).astype(np.uint8); d = treme(te, 5); por(im, ferir(PERNA, te, BX, BY, r=9, desce=104, halo=42), d, 0)
    if te < .3 and bx(te) < 340:
        x = bx(te)
        for k, c in ((3, '#fff8d8'), (2, '#ffe07a'), (1, '#ffb04a')): cv2.line(im, (int(x + 58), BY - 4 + k * 2), (int(x + 100 + k * 30), BY - 4 + k * 2), cor(c).tolist(), 3)
        por(im, B_FORA, x, BY - 13); [cv2.ellipse(im, (int(x + 30 + j * 16), BY), (5, 18 + j * 4), 0, 0, 360, (235, 248, 255), 1) for j in range(3)]
    gotas(im, te, BX + 12, BY + 6, 470, .5, 6, 40); impacto(im, te, .28, BX + 10, BY, 60, 15); return im


CAM_FORA = camf(150, 196, 2.3, 250); ALVO = (BX, BY); BATE = (.3, 10); GRITO = (.34, 1.05, 'PÁ!', 200, 90, '#ffe066'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(130, casca=11, epi=50, derme=84, gord=50, fundo='musculo', suor=(20, 312), vaso=104, nervo=124); XC = 165


def depois(im, t, e):
    if 4.05 < t < 5.6:                                                       # onda de choque
        for k in range(3): u = (t - 4.05 - k * .16) / .5; 0 < u < 1 and cv2.ellipse(im, (XC, 340), (int(40 + 150 * u), int(60 + 170 * u)), 0, 0, 360, cor('#ffd0d8').tolist(), 2)
    for k in range(9): g = k * .7; ator(im, t, [GOTA], [(4.5 + k * .03, (XC, 330)), (4.9, (XC + 44 * cos(g), 360 + 60 * sen(g))), (13.0, (XC + 26 * cos(g), 372 + 80 * sen(g)))], 1, k)
    if 7.1 < t < 9.0: por(im, PINC, XC - 60, float(chaves(t, [(7.1, -330), (7.7, 60), (8.0, 74), (8.2, 60), (8.45, 74), (9.0, -340)])))
    if 12.5 < t < 14.3: por(im, PINC, XC - 60, min(76., float(chaves(t, [(12.5, -330), (12.95, 74), (13.25, 68), (14.2, -510)]))))
    gaze(im, e['topo'], t, 9.5, 12.6)
    if 9.95 < t < 12.4:                                                        # mãos apertando
        for l, s in ((-1, DE), (1, DD)): y = float(chaves(t, [(9.95, -330), (10.3, 0), (12.0, 0), (12.4, -330)])); por(im, s, XC + l * 46 - 100, e['topo'][XC] - 356 + y + 2 * sen(t * 5))


GOTA = np.zeros((11, 11, 4), np.uint8); cv2.circle(GOTA, (5, 5), 4, cor('#a8701c').tolist() + [255], -1); cv2.circle(GOTA, (5, 5), 3, cor('#ffd97a').tolist() + [255], -1)
PINC = pinca(); DD = dedo('negra'); DE = tuple(a[:, ::-1] for a in DD)
F = Ferida(T, [(2.95, -60), (3.6, 200), (4.0, 280), (4.12, 330), (4.45, 500), (7.7, 500), (8.0, 482), (8.2, 496), (8.45, 480), (9, 500), (13.0, 500), (13.25, 494), (14.2, -80)], 500, larg=33, boca=1.7, bico=46, obj=B_DENTRO, pega=(29, 137), some=14.3, estica=44,
           cav=[(4.05, .8), (4.35, 2.5), (4.75, 1.0), (5.0, 1.25), (5.3, 1.0)], nivel=[(4.5, 500), (6.2, 290), (7.4, 246), (9, 240)], jorro=[(5.2, 0), (6.8, 54), (7.8, 70), (8.4, 92), (9.4, 84), (9.95, 10), (12, 0)], antes=None, depois=depois, incha=8)
F.obj2 = sujar(B_DENTRO, 10, 138, .6)
mundo = F.mundo


CAM = camera_ferida(500, 1.15)
RELOGIO = [(4.9, '>', 'CÂMERA LENTA'), (7.0, '>>', 'SEGUNDOS'), (9.3, '>', 'CÂMERA LENTA'), (12.4, '>', 'APERTE E LIGUE 192'), (16.4, '>>', 'NO HOSPITAL'), (18.6, '>>', 'SEMANA 1'), (21.4, '>>', 'SEMANA 3'), (99, '>>', 'MÊS 2')]
ETIQ = [(2.96, 3.8, 'BALA PERDIDA', 'MAIS RÁPIDA QUE O SOM', 20, 404, lambda e, t: (165, e['tip'] - 40)), (4.3, 5.4, 'CAVIDADE', 'A ONDA EMPURRA TUDO', 20, 404, (120, 330)), (5.6, 7.0, 'VASO ROMPIDO', 'O SANGUE ENCHE', 20, 84, (200, 344)),
        (10.4, 12.1, 'PRESSÃO', 'SEGURA O SANGUE', 20, 404, em(165, 4)), (12.7, 13.55, 'CIRURGIÃO', 'TIRA COM SEGURANÇA', 20, 404, lambda e, t: (150, min(440, e['tip'] - 90)))] + cura_etiq(500, ('PERNA FECHADA', 'FICOU A CICATRIZ'))
AVISO = (7.2, 9.2, 'NÃO TIRE A BALA!'); CLARAO = [4.05]; TREME = [(4.05, 5.0, 7), (8.0, 8.8, 3)]
MUSICA = dict(seed=113, tom=-3, bpm=128)
SONS = [(0, 'swish', 1, .3), (.3, 'impacto', 1.1), (.3, 'crac', .7), (.5, 'ai', 1), (3.0, 'cai', .9, .9), (4.05, 'impacto', 1.2), (4.1, 'rasga', 1, .6), (4.8, 'bolhas', 1, 2.2), (7.2, 'swish', 1), (7.8, 'metal', .8), (8.2, 'erro', 1), (9.9, 'toc', .8), (10.4, 'alarme', .8), (11.4, 'alarme', .6)] + CURA_SOM + [(29.4, 'swish', .8, .6)]
