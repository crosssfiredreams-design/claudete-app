"""#34 Espinho de cacto na perna: cinco espinhos com farpinhas. Virada: NÃO ESPREMA! Certo: pinça, um por um, e lavar."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Espinho de Cacto', 'ESPINHOS', 'SEMANAS DEPOIS'
rng = np.random.default_rng(340)
BX, BY = 126, 330


def _deserto():
    im = fundo(['#f8905a', '#ffb070', '#ffd090', '#ffe8b8'], 290); bol(im, 226, 90, 30, '#fff0a8'); bol(im, 226, 90, 25, '#ffd84a'); morro(im, 262, 20, 40, '#c86a4a', '#e8906a', 330, .4); morro(im, 288, 10, 24, '#a84a3a', '#d0704a', 340, 2.)
    im[316:] = cor('#e8b870'); salpico(im, 318, FH, ['#c89050', '#ffdca0', '#b07838'], 900, rng); cacto(im, 268, 330, 86); cacto(im, 186, 322, 46); return im
BG = _deserto(); PERNA = coxa('morena', ('#1c4a7a', '#2a6ab0', '#4a90e0', '#8ac0ff'), '#0a1c38', 84)
def _cac():
    """cacto redondo no vaso; os espinhos da esquerda tocam em (4, 96)."""
    im, al = vazio(170, 210); esp = [(80 + 58 * cos(a), 92 + 62 * sen(a), a) for a in np.linspace(0, 2 * pi, 19)[:-1]]
    for x, y, a in esp: [tubo(im, [(x, y), (x + 20 * cos(a + d), y + 20 * sen(a + d))], 2, '#5a3a10', '#fff0b0', None) for d in (-.3, 0, .3)]
    al |= im.any(2); forma(im, al, [(24, 92), (40, 44), (80, 28), (120, 44), (138, 92), (122, 140), (80, 156), (38, 140)], ['#1c5a2a', '#2f8a3f', '#4ab858', '#80e080', '#c0ffb0'], '#0c2a14', 50)
    for k in (-34, -12, 12, 34): cv2.ellipse(im, (80, 92), (abs(k), 60), 0, 90 if k < 0 else -90, 270 if k < 0 else 90, cor('#1c5a2a').tolist(), 2)
    for x in (52, 80, 108):
        for y in (58, 84, 110): [lin(im, (x, y), (x + a, y + b), '#fff6c8', 1) for a, b in ((-7, -5), (7, -5), (0, 8))]
    pol(im, [(36, 146), (124, 146), (116, 204), (44, 204)], '#d0602a', '#4a1a08'); ret(im, 30, 140, 100, 14, '#f0884a', '#ffb888', '#8a3410')
    for x in (64, 96): elp(im, x, 88, 6, 8, '#14240c'); bol(im, x - 2, 85, 2, '#ffffff')
    cv2.ellipse(im, (80, 104), (9, 6), 0, 0, 180, cor('#14240c').tolist(), 3); [elp(im, x, 100, 6, 3, '#ff9ab0') for x in (52, 108)]; pol(im, [(70, 34), (80, 14), (90, 34)], '#ff6ab0', '#6a1440', 1); return pronto(im, al)
CAC = _cac(); FUR = ((-4, -24), (3, -10), (6, 6), (4, 22))
def pinta(m, al, te):
    if te > .3: [tubo(m, [(BX + a - 2, BY + b), (BX + a + 22, BY + b - 4 + k * 2)], 2, '#5a3a10', '#fff0b0', None) for k, (a, b) in enumerate(FUR)]
cena0 = cena_obj(BG, PERNA, (BX, BY), CAC, (4, 96), [(-4, (330, BY)), (-2.2, (330, BY)), (-1.1, (196, BY)), (-.4, (200, BY)), (0, (178, BY)), (.3, (134, BY)), (.5, (140, BY)), (1.2, (330, BY))], dict(r=3, desce=26, halo=46, n=1, furos=FUR, marca='#a05a3a'), linhas='h')
def cena(te):
    im = cena0(te)
    if .3 < te < 3: [tubo(im, [(BX + a + 4, BY + b), (BX + a + 26, BY + b - 5 + k * 3)], 2, '#5a3a10', '#fff0b0', None) for k, (a, b) in enumerate(FUR)]
    return im
CAM_FORA = camf(134, 322, 2.3, 262); ALVO = (BX, BY); BATE = (.3, 5); GRITO = (.34, 1.05, 'AIAIAI!', 160, 204, '#ffffff'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(341, casca=12, epi=52, derme=108, gord=80, fundo='musculo', suor=(), vaso=124, nervo=158); XS = (50, 108, 165, 222, 280); FIM = 366; PR = (-20, 4, -34, 6, -12)
def _esp(q=99):
    im, al = vazio(40, 330); pol(im, [(12, 0), (28, 0), (21, 328), (19, 328)], '#e8c878', '#5a3a10'); lin(im, (17, 0), (19, 320), '#fff6c8', 3)
    for y in range(200, 322, 17): w = 8 * (1 - (y / 340.)) + 3; [pol(im, [(20 + s * w, y + 8), (20 + s * (w + 8), y - 6), (20 + s * (w - 1), y - 2)], '#c89040', '#5a3a10', 1) for s in (-1, 1)]
    al |= im.any(2); return im, al
ESPI = _esp(); QUEB = tuple(a[:] for a in ESPI); DD = dedo('morena')


def frente(im, t, e):
    esm = float(chaves(t, [(8.2, 0), (8.6, 1), (9.4, 1), (9.7, 0)]))
    for k, x in enumerate(XS):
        a = 11.2 + k * .42; y = e['tip'] + PR[k] + 12 * rampa(t, 8.3, 8.7); topo = e['topo'][x]; som = ESPI[1].copy()
        if t > 8.6: som[:max(0, int(328 - (y - topo) + (6 if k % 2 else -26)))] = False                      # quebrou: sobra um toco
        elif t > 4.6: som[:max(0, int(328 - (y - topo) - 70))] = False
        dy = pinca_em(im, t, a - .5, a + .5, x, topo + 2)
        if t < a + .5: por(im, (ESPI[0], som), x - 20, y - 328 - dy)
    if 7.8 < t < 10.2:
        y = float(chaves(t, [(7.8, -330), (8.2, -20), (8.6, 14), (9.4, 14), (10.2, -340)])); ab = 104 - 26 * esm
        for s, d in ((1, DD), (-1, espelho(DD))): x = 165 + s * ab; por(im, d, x - 100 - (10 if s < 0 else 0), e['topo'][int(x)] - 322 + y)
    lascas(im, t, 8.6, 40, 165, 248, ('#e8c878', '#fff6c8', RED), 1, .8, larg=110, seed=6)


def depois(im, t, e): espuma(im, t, 13.4, 15.2, e['topo'])
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 270), (4.1, 316), (4.4, FIM - 8), (13.4, FIM - 8)], FIM, xs=XS, larg=7, boca=1.4, bico=60, estica=28, nivel=[(8.4, FIM), (9.2, 262), (12, 248)], incha=14, frente=frente, depois=depois, dor_=(4.1, 11), neu=10, mac=5); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.4, '>', 'CÂMERA LENTA'), (13.3, '>', 'UM POR UM'), (15.2, '>', 'ÁGUA E SABÃO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'ESPINHO', 'É UMA FOLHA AFIADA', 20, 404, lambda e, t: (165, e['tip'] - 60)), (4.5, 6.0, 'FARPINHAS', 'VIRADAS PRA TRÁS', 20, 84, (172, 312)), (6.1, 7.6, 'INFLAMA', 'O CORPO ESTRANHA', 20, 404, (136, 330)), (11.3, 13.1, 'PINÇA', 'NO SENTIDO DO ESPINHO', 20, 404, em(165, 20)), (13.7, 14.9, 'LAVE BEM', 'SAI A SUJEIRA', 20, 404, em(140, -10))] + cura_etiq(FIM, ('PELE LISINHA', 'NENHUM ESPINHO FICOU'))[1:]
AVISO = (8.0, 10.0, 'NÃO ESPREMA!'); CLARAO = [4.05]; TREME = [(4.05, 4.7, 3), (8.4, 9.4, 3)]
MUSICA = dict(seed=134, tom=-2, bpm=120)
SONS = som_f('crava', 'crava', (4.15, 'crava', .9), (4.25, 'crava', .8), (5.0, 'chia', .5, .9), (8.3, 'estica', 1, .4), (8.6, 'crac', 1), (8.7, 'erro', 1), *[(11.2 + k * .42, 'toc', .7 + k * .05) for k in range(5)], (13.5, 'agua', 1, 1.6), corta=1)
