"""#35 Ferrão de arraia: pisou, a cauda chicoteia; ferrão serrilhado com veneno. Virada: NÃO PONHA GELO! Certo: água quente que dê para aguentar e hospital."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Ferrão de Arraia', 'FERROADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(350)
PX, CHAO = 176, 424


def _rio():
    im = fundo_mar(rng, CHAO, ('#8ae0c0', '#5cc4a8', '#3aa890', '#2a8a7a'), ('#d8b878', '#b89050', '#f0d8a0', '#a07838')); morro(im, 366, 12, 26, '#2a7a6a', '#4aa08a', CHAO, .5)
    for x in (30, 262, 282): tubo(im, [(x + 7 * sen(y / 18. + x), y) for y in range(300, CHAO + 4, 6)], 7, '#1c5a34', '#3f9a50', '#8adc7c')
    peixe(im, 246, 130, 1, '#ff9a4a'); peixe(im, 214, 176, -1, '#ffd84a', 12); peixe(im, 262, 220, 1, '#ff7a8a', 13); return im
BG = _rio(); P = pe('clara', ('#1c6a4a', '#2f9a6a', '#5ac890', '#a0f0c0'), '#0a2c1c', 60)
def _arr():
    im, al = vazio(200, 70); forma(im, al, [(4, 52), (40, 26), (96, 12), (152, 26), (196, 52), (150, 62), (50, 62)], ['#5a3a20', '#8a6038', '#b88a54', '#dcb47c', '#f4dcac'], '#2a1808', 26)
    for x, y in ((60, 38), (84, 26), (110, 30), (134, 40), (96, 44)): elp(im, x, y, 6, 3, '#6a4424')
    for x in (32, 48): bol(im, x, 34 - (x - 32) // 4, 6, '#fff6d0'); bol(im, x - 1, 34 - (x - 32) // 4, 3, '#1c1008')
    return im, al
ARR = _arr()
def cauda(te):
    a = float(chaves(te, [(-4, 0), (-.5, 0), (0, .55), (.3, 1.), (.7, .95), (1.3, .2)] if te > -3 else [(-4, 0), (0, 0)])); f = lambda u: (PX + 84 + 40 * sen(u * 2.6) - 104 * a * u ** 2, CHAO - 14 - 18 * u - 84 * a * sen(u * 2.2)); return [f(u) for u in np.linspace(0, 1, 16)]
def objeto(im, te):
    por(im, ARR, PX - 92 + (2 * sen(te * 5) if te < .2 else 0), CHAO - 58); q = cauda(te); tubo(im, q, 9, '#2a1808', '#a87a48', '#dcb47c'); (x0, y0), (x1, y1) = q[-3], q[-1]; L = math.hypot(x1 - x0, y1 - y0) + .1; dx, dy = (x1 - x0) / L, (y1 - y0) / L; pol(im, [(x1 - dy * 5, y1 + dx * 5), (x1 + dy * 5, y1 - dx * 5), (x1 + dx * 30, y1 + dy * 30)], '#f4ecd8', '#4a3a20', 1)
cena = cena_pe(BG, P, PX, CHAO, 46, objeto, cola=lambda im, te, s: None, extra=lambda im, te: [bol(im, 30 + (k * 71) % 250, 400 - 400 * ((te * .4 + k / 7 + 10) % 1), 2 + k % 3, '#dcfff4', 1) for k in range(7)])
CAM_FORA = cam_pe(PX, CHAO); ALVO = (PX, CHAO - 116); BATE = (.3, 6); GRITO = (.34, 1.05, 'ZÁS!', 190, 200, '#ffffff'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(351, casca=22, epi=62, derme=104, gord=70, fundo='musculo', suor=(), vaso=124, nervo=160); XC = 165; FIM = 440
def _ferrao():
    """ferrão serrilhado, ponta em (50, 440)."""
    im, al = vazio(100, 444); pol(im, [(30, 0), (70, 0), (66, 300), (52, 442), (48, 442), (34, 300)], '#e4d4a8', '#4a3a1c'); pol(im, [(34, 0), (46, 0), (48, 300), (49, 430), (37, 300)], '#fff8e0'); tubo(im, [(50, 0), (50, 400)], 7, '#6a4a8a', '#c890f0', None)
    for y in range(20, 420, 22): w = 18 if y < 300 else 18 - (y - 300) * .13; [pol(im, [(50 + s * w, y + 12), (50 + s * (w + 13), y - 10), (50 + s * (w - 1), y - 4)], '#d0b878', '#4a3a1c', 1) for s in (-1, 1)]
    return pronto(im, al)
FE = _ferrao(); VEN = nuvem_de(rng, 90, (165,), 350, 130, 80, 4.4, 3.4, (12.2, 14.))


def depois(im, t, e):
    bolas(im, t, VEN, '#d890ff', '#4a1a6a', 5); gelo(im, e['topo'], t, 7.6, 9.6, XC); esfria(im, e['topo'], rampa(t, 8, 8.5) * (1 - rampa(t, 9.4, 10)), t, XC); dor_luz(im, t, 8.3, 9.9, XC, 330, 60, 9, '#ff5a5a')
    agua(im, t, 10.2, 13.4, e['topo'], 100, '#ffb07a')
    if 10.5 < t < 13.2: [cv2.polylines(im, [np.array([(x + 6 * sen(y / 9 + t * 5), y - 30 * ((t * 1.5) % 1)) for y in range(130, 206, 6)], np.int32)], False, cor('#ffe8d0').tolist(), 2) for x in range(40, 300, 44)]
    lascas(im, t, 6.6, 50, XC, 260, VERM, 1.3, .9, larg=30, seed=4)
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.95, 280), (4.1, 330), (4.5, FIM - 6), (6.2, FIM - 6), (6.9, -60)], FIM, larg=22, boca=1.6, bico=80, obj=FE, pega=(50, 440), some=7., estica=42, nivel=[(5, FIM), (6.6, 300), (7.4, 250), (9, 242)], jorro=[(6.5, 0), (7.2, 40), (7.7, 12), (10.2, 24), (10.8, 0)], incha=18, depois=depois, dor_=(4.1, 11.6), neu=6)
F.obj2 = sujar(FE, 180, 440, .55); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.4, '>>', 'SEGUNDOS'), (9.9, '>', 'CÂMERA LENTA'), (13.5, '>', '30 MINUTOS'), (16.4, '>', 'NO HOSPITAL')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'FERRÃO', 'SERRA DOS DOIS LADOS', 20, 404, lambda e, t: (165, e['tip'] - 60)), (4.6, 6.0, 'VENENO', 'UMA DOR TERRÍVEL', 20, 84, (190, 360)), (6.2, 7.3, 'SAIU RASGANDO', 'POR CAUSA DA SERRA', 20, 404, (165, 320)), (10.6, 13.2, 'ÁGUA QUENTE', 'QUE DÊ PRA AGUENTAR', 20, 404, em(130, -10))] + cura_etiq(FIM, ('PÉ FECHADO', 'ARRASTE O PÉ NA AREIA'))
AVISO = (7.6, 9.6, 'NÃO PONHA GELO!'); CLARAO = [4.05]; TREME = [(4.05, 4.8, 5), (6.5, 7.1, 3)]
MUSICA = dict(seed=135, tom=-4, bpm=120)
SONS = som_f('crava', 'crava', (4.1, 'rasga', .9, .5), (4.6, 'bolhas', 1, 1.6), (6.5, 'rasga', 1.1, .5), (7.9, 'gelo', 1), (8.3, 'erro', 1), (9.0, 'choque', .5, .6), (10.3, 'agua', 1, 2.6), (11.6, 'sobe', .6))
