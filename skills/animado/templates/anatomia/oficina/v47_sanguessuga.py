"""#47 Sanguessuga: três serrinhas, anestesia e anticoagulante. Virada: NÃO PONHA SAL! Certo: deslizar a unha por baixo da boca; lavar; demora a parar de sangrar."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Sanguessuga', 'SANGUESSUGA', 'DIAS DEPOIS'
rng = np.random.default_rng(470)
BX, BY = 128, 330


def _brejo():
    im = mata(rng, 300, ('#3a7a6a', '#2a5a50', '#5aa08a', '#4a8a78'))
    for k in range(60): x, y = int(rng.integers(0, FW)), int(rng.integers(306, FH)); lin(im, (x, y), (x + 8 + k % 14, y), ('#6ab8a0', '#24524a', '#8ad8bc')[k % 3])
    for x, y, r in ((210, 340, 26), (262, 400, 32), (186, 440, 22)): elp(im, x, y, r, r * .4, '#1c5a24'); elp(im, x, y - 2, r - 2, r * .4 - 2, '#5cc04a'); pol(im, [(x, y - 2), (x + r, y - 8), (x + r, y + 2)], '#3a7a6a')
    bol(im, 262, 390, 6, '#ff9ad0'); bol(im, 262, 387, 3, '#ffe0f0'); [tubo(im, [(x, 330), (x + 3, 230)], 4, '#1c4a24', '#5aa04a', None) or elp(im, x + 3, 236, 5, 16, '#6a3c1c') for x in (222, 240, 284)]; return im
BG = _brejo(); PERNA = coxa('morena', ('#4a4a1c', '#76763a', '#a4a45c', '#d8d890'), '#20200a', 84)
def _ss(R, k):
    """sanguessuga deitada, boca à esquerda em (8, 40)."""
    im, al = vazio(170, 100); b = '#120a06'; q = [(12, 40), (34, 38 - 8 * sen(k)), (70, 30 - 8 * sen(k)), (110, 44 + 14 * sen(k)), (150, 56 + 22 * sen(k))]; r = [7, 9 + R * .3, 10 + R, 9 + R * .8, 6]; carne(im, al, [(*q[j], r[j], *q[j + 1], r[j + 1]) for j in range(4)], k=4, tons=['#241408', '#3f2812', '#6a4a20', '#a07a3a', '#e0c070'], borda=b)
    for j in range(1, 4): x, y = q[j]; [bol(im, x + d, y - r[j] * .3, 2, '#ff8a3a') for d in (-12, 4)]; lin(im, (x + 14, y - r[j]), (x + 14, y + r[j]), '#241408', 1)
    elp(im, 10, 40, 6, 9, b); elp(im, 10, 40, 4, 7, '#c86a5a'); return pronto(im, al)
FI = [_ss(0, k) for k in (-1, 0, 1)]; GO = _ss(12, .3)
def bicho(te): return GO if 1.1 < te < 15 else FI[int(te * 6) % 3]
def extra(im, te): te > 1.0 and [bol(im, BX - 2 - k, BY + 14 + ((te * 30 + k * 16) % 60), 3, '#c41a38') for k in range(3)]
cena = cena_obj(BG, PERNA, (BX, BY), bicho, (8, 40), [(-4, (330, BY + 30)), (-2.2, (330, BY + 30)), (-1.1, (200, BY + 6)), (0, (162, BY - 4)), (.3, (BX + 6, BY)), (2.4, (BX + 6, BY))], dict(r=4, desce=0, halo=46, n=0, furos=()), 2, linhas='', R=48, extra=extra)
CAM_FORA = camf(142, 326, 2.1, 262); ALVO = (BX + 8, BY); BATE = (.3, 3); GRITO = (.34, 1.05, 'CHUP!', 180, 214, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(471, casca=13, epi=54, derme=112, gord=80, fundo='musculo', suor=(18, 314), vaso=104, nervo=166); XC = 165; FIM = 334
DD = dedo_g('morena', 52); ANT = nuvem_de(rng, 60, (165,), 306, 80, 60, 4.8, 2.4, (13.6, 16.)); SAL = [(rng.uniform(80, 250), rng.uniform(0, 1), int(rng.integers(4, 8))) for _ in range(46)]


def corpo(im, x, y, R, t, sangue, vira=0.):
    """ventosa larga embaixo e corpo cheio de anéis que sobe para a direita."""
    a = np.zeros((H, W), bool); b = '#120a06'; tr = ['#241408', '#3f2812', '#6a4a20', '#a07a3a', '#e0c070']; p = 1 + .08 * sen(t * 7)
    q = [(x, y - 24), (x + 6, y - 62), (x + 26, y - 110), (x + 70, y - 160), (x + 130, y - 196)]; r = [40, 26 + R * .3, 24 + R * p, 22 + R * .8, 16]; m, l, d = carne(im, a, [(*q[j], r[j], *q[j + 1], r[j + 1]) for j in range(4)], k=8, tons=tr, borda=b); pintura(im, m & (d > 7), '#c01838', .5 * sangue)
    for j in range(16): u = j / 15 * 3.99; i = min(3, int(u)); w = u - i; X1, Y1, R1 = (mistura(q[i][n], q[i + 1][n], w) for n in (0, 1)).__iter__().__next__(), mistura(q[i][1], q[i + 1][1], w), mistura(r[i], r[i + 1], w); g = math.atan2(q[i + 1][1] - q[i][1], q[i + 1][0] - q[i][0]) + pi / 2; lin(im, (X1 - R1 * .9 * cos(g), Y1 - R1 * .9 * sen(g)), (X1 + R1 * .9 * cos(g), Y1 + R1 * .9 * sen(g)), '#241408', 1); j % 2 and bol(im, X1 - 6, Y1 - 4, 3, '#ff8a3a')
    carne(im, a, [(x - 34, y - 8, 13, x + 34, y - 8, 13)], k=4, tons=['#5a2418', '#8a4030', '#c86a5a', '#f0a090'], borda=b); [(bol(im, x + s * 14, y - 40, 6, '#ffffff'), bol(im, x + s * 14, y - 38, 3, '#000000')) for s in (-1, 1)]


def serras(im, t, e):
    z = e['tip'] + 4 * sen(t * 20) * (3.9 < t < 6)
    for s in (-1, 0, 1): x = XC + s * 13; pol(im, [(x - 8, z - 34), (x + 8, z - 34), (x + 6, z - 10), (x, z), (x - 6, z - 10)], '#fff0d0', '#120a06'); [lin(im, (x - 6, z - 28 + k * 6), (x + 6, z - 28 + k * 6), '#b89060', 1) for k in range(4)]
def frente(im, t, e):
    if t > 12.6: return
    y = min(e['tip'], e['topo'][XC] + 3) if t < 4.1 else e['topo'][XC] + 3; dx = float(chaves(t, [(11.3, 0), (11.8, 44), (12.6, 330)])); dy = float(chaves(t, [(11.3, 0), (11.8, -10), (12.6, -130)])); t > 4.1 or serras(im, t, e); R = float(chaves(t, [(4.6, 2), (7.6, 26), (8.6, 26), (9.2, 14), (10.4, 16)])); corpo(im, XC + dx, y + dy, R, t, rampa(t, 5, 7))
    if 4.1 < t < 11.4:
        serras(im, t, e)
        if 5.0 < t < 8.2: [colar(im, HEM[k % 6], XC + 6 * sen(k), mistura(318, 150, (t * 1.0 + k / 8) % 1)) for k in range(8)]
    if 7.8 < t < 10.6:                                                       # sal: ela vomita na ferida
        for x, f, r in SAL:
            u = (t - 7.8 - f * .9) / .6
            if u > 0: y1 = min(e['topo'][int(x)] - 5 - (r % 3) * 4, 40 + 240 * u * u); f1 = 1 - rampa(t, 10.1, 10.5); f1 > .3 and (ret(im, x - r / 2, y1 - r / 2, r, r, '#ffffff', None, '#8ab0d8'))
        if t > 8.7: [bol(im, XC + (k * 17 % 30 - 15) * (1 + (t * .9 + k / 14) % 1), 236 + 90 * ((t * .9 + k / 14) % 1), 5, ('#8a9a2a', '#c41a38', '#5a6a14')[k % 3]) for k in range(14)]
    if 10.6 < t < 12.6: u = float(chaves(t, [(10.6, 300), (11.2, 0), (11.8, -40), (12.6, -330)])); por_dedo(im, DD, XC - 52 - u, e['topo'][XC] - 6)


def depois(im, t, e):
    bolas(im, t, ANT, '#6ad8ff', '#0e4a78', 4)
    if 8.8 < t < 14.4: [ator(im, t, BAC, [(8.8 + k * .06, (XC, 280)), (10.2, (XC + (k - 6) * 11, 296 + (k * 17) % 40)), (12.9, (XC + (k - 6) * 11, 298 + (k * 17) % 40)), (14.2, (XC + (k - 6) * 11, 120 + (k * 29) % 60))], 8, k) for k in range(12)]
    espuma(im, t, 12.8, 14.9, e['topo']); gaze(im, e['topo'], t, 14.9, 17.4, XC, 78, .8)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 254), (4.1, 276), (5.6, FIM - 4), (12, FIM - 4)], FIM, larg=22, boca=1.1, bico=40, estica=20, nivel=[(4.4, FIM), (6, 290), (12, 270), (12.8, 246)], jorro=[(11.8, 0), (12.6, 24), (13.4, 0)], incha=8, frente=frente, depois=depois, dor_=(8.6, 10.6), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.12); CAM[5] = (6.2, (165, 262, 1.0))
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', '20 MINUTOS CHUPANDO'), (10.4, '>', 'CÂMERA LENTA'), (12.8, '>', 'DESLIZE A UNHA'), (14.9, '>', 'ÁGUA E SABÃO'), (18.6, '>>', 'HORAS'), (21.2, '>>', 'DIA 2'), (99, '>>', 'DIA 7')]
ETIQ = [(2.96, 3.9, 'TRÊS SERRINHAS', 'CEM DENTES EM CADA', 20, 404, lambda e, t: (165, e['tip'] - 12)), (4.6, 5.9, 'ANESTESIA', 'VOCÊ NEM SENTE', 20, 404, (180, 310)), (6.0, 7.6, 'ANTICOAGULANTE', 'O SANGUE NÃO PARA', 20, 404, (165, 322)), (10.9, 12.3, 'SOLTE A VENTOSA', 'ELA SAI INTEIRA', 20, 404, em(140, -4)), (13.0, 14.8, 'SANGRA MUITO?', 'É NORMAL: APERTE', 20, 404, em(150, 14))] + cura_etiq(FIM, ('SÓ UM Y', 'A MARCA DAS TRÊS SERRAS'))[1:]
AVISO = (8.1, 10.2, 'NÃO PONHA SAL!'); CLARAO = [4.05]; TREME = [(4.05, 5.4, 2), (8.8, 9.8, 3)]
MUSICA = dict(seed=147, tom=-2, bpm=112)
SONS = som_f('plaq', 'raspa', (.32, 'estica', .8, .4), (4.3, 'raspa', .8, 1.2), (5.2, 'bolhas', 1, 2.2), (8.0, 'toc', .6), (8.3, 'tique', .7, 1), (8.5, 'erro', 1), (8.8, 'bolhas', 1, 1.2), (9.4, 'bacteria', .8), (11.4, 'estica', .8, .4), (11.8, 'mola', .9), (12.9, 'agua', 1, 1.8), corta=1)
