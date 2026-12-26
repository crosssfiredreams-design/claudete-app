"""#46 Arranhão de gato: quatro ganchos sujos de bactéria. Virada: NÃO DEIXE SEM LAVAR! Certo: água e sabão; íngua ou febre = médico."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Arranhão de Gato', 'ARRANHÃO', 'DIAS DEPOIS'
rng = np.random.default_rng(460)
BRACO, TOPO = punho('clara', ['#1a5a5a', '#2a8a88', '#5ac4bc', '#a8f0e4', '#08282a'], 376); BX = 118; BY = int(TOPO[BX])


def _sala():
    im = parede('#ffe0a8', '#ffd48c', 330, None, rng, 34); quadro_p(im, 26, 34, 62, 50, '#a0d8f0', '#5aa860'); ret(im, 0, 236, FW, 130, '#c8506a', '#f08a9a', '#7a2034'); [ret(im, x, 240, 3, 90, '#a83a54') for x in (98, 198)]; ret(im, 0, 300, FW, 12, '#e86a80', '#ffb0b8', '#7a2034')
    im[404:] = cor('#5a9ac0'); [lin(im, (x, 404), (x - 30, FH), '#7ab8d8', 3) for x in range(0, FW + 40, 24)]; ret(im, 0, 400, FW, 5, '#c8ecff'); return im
BG = _sala()
def _gato(bravo):
    """cara do gato com a pata para baixo; garras em (60, 232)."""
    im, al = vazio(220, 240); b = '#2a1408'; t = ['#a8501a', '#d87828', '#f8a048', '#ffc880', '#ffecc4']
    [pol(im, [(150 + s * 52, 66), (150 + s * 46, 4), (150 + s * 14, 34)], '#f8a048', b) for s in (-1, 1)]; [pol(im, [(150 + s * 46, 52), (150 + s * 42, 18), (150 + s * 24, 36)], '#ff9ab0') for s in (-1, 1)]; al |= im.any(2)
    forma(im, al, [(90, 80), (108, 40), (150, 28), (192, 40), (210, 80), (194, 118), (150, 132), (106, 118)], t, b, 40); [lin(im, (150 + k * 12, 34), (150 + k * 9, 52), '#a8501a', 5) for k in (-1, 0, 1)]; [lin(im, (150 + s * 56, 74 + k * 12), (150 + s * 40, 76 + k * 8), '#a8501a', 4) for s in (-1, 1) for k in (0, 1)]
    for s in (-1, 1): elp(im, 150 + s * 25, 74, 14, 13 if bravo else 11, b); elp(im, 150 + s * 25, 74, 12, 11 if bravo else 9, '#c8f04a'); elp(im, 150 + s * 25, 75, 3, 9, '#000000'); bravo and pol(im, [(150 + s * 44, 52), (150 + s * 10, 68), (150 + s * 10, 58)], '#d87828')
    pol(im, [(144, 90), (156, 90), (150, 97)], '#ff7a94', b, 1); pol(im, [(132, 101), (168, 101), (160, 120), (140, 120)], '#5a0a1c', b); [pol(im, [(150 + s * 14, 101), (150 + s * 7, 101), (150 + s * 10, 112)], '#ffffff') for s in (-1, 1)]; [lin(im, (150 + s * 20, 96 + k * 6), (150 + s * 66, 90 + k * 12), '#ffffff', 1) for s in (-1, 1) for k in range(3)]
    c = np.zeros_like(al); carne(im, c, [(128, 128, 21, 78, 176, 19), (78, 176, 24, 60, 194, 27)], k=5, tons=t, borda=b); al |= c
    for k in range(4): x = 40 + k * 14; pol(im, [(x - 4, 210), (x + 5, 210), (x + 2, 226), (x - 3, 236)], '#fff4e0', b, 1); carne(im, c, [(x, 204, 7, x, 210, 7)], k=2, tons=t, borda=b)
    al |= c; return pronto(im, al)
GT = [_gato(0), _gato(1)]
def risco_(m, al, te, f, c, e):
    n = m.copy()
    for k in range(4): x = BX - 24 + k * 15; L = 60 * f * (1 - .12 * abs(k - 1.5)); q = [(x + z * .45, BY + 3 + z) for z in np.linspace(0, L, 14)]; len(q) > 1 and L > 2 and tubo(n, q, e, *c)
    m[al] = n[al]
def pinta(m, al, te):
    if te > .3:
        risco_(m, al, te, rampa(te, .3, .5), ('#8a1028', '#e2354a', '#ff9aa0'), 3)
        if te > .8: n = m.copy(); [bol(n, BX - 24 + k * 15 + z * .45, BY + 5 + z + 5 * rampa(te, .8, 2), 3, '#c41a38') for k in range(4) for z in (14 + 5 * k, 42)]; m[al] = n[al]
    elif -4.1 < te < -2.5: n = m.copy(); risco_(n, al, te, 1, ('#f4b8a0', '#ffd8c8', None), 1); v = 1 - rampa(te, -3.3, -2.5); m[:] = (m * (1 - v) + n * v).astype(np.uint8)
cena = cena_obj(BG, BRACO, (BX + 8, BY + 24), lambda te: GT[1 if te > -1.4 or te < -10 else 0], (60, 232), [(-4, (360, BY - 120)), (-2.4, (360, BY - 120)), (-1.2, (BX + 6, BY - 96)), (0, (BX - 4, BY - 46)), (.3, (BX, BY + 8)), (.5, (BX + 26, BY + 60)), (.8, (BX + 30, BY - 40)), (1.5, (370, BY - 100))], dict(r=1, desce=0, halo=54, n=0, furos=()), 3, linhas='', pinta=pinta)
CAM_FORA = cam_braco(BX + 8, BY + 18, 2.1); ALVO = (BX + 12, BY + 32); BATE = (.3, 6); GRITO = (.34, 1.05, 'FSSST!', 20, 226, '#ffffff'); MIRA = 70

# ------------------------------------------------------------ dentro
T = Tecido(461, casca=14, epi=56, derme=108, gord=78, fundo='musculo', suor=(), vaso=124, nervo=162); XS = (66, 132, 198, 264); XC = 165; FIM = 318
def _garra():
    """garra curva; ponta em (30, 250)."""
    im, al = vazio(96, 254); forma(im, al, [(26, -12), (84, -12), (82, 60), (66, 150), (42, 220), (28, 252), (30, 200), (34, 120), (28, 50)], ['#a88a70', '#d8c0a4', '#f8ecd4', '#ffffff'], '#2a1408', 24, 2); tubo(im, [(58, 0), (56, 60), (50, 116)], 9, '#e89aa0', '#ffb8bc', None); return pronto(im, al)
GA = _garra(); LIN = [(rng.uniform(0, 6), rng.uniform(0, 1)) for _ in range(26)]


def frente(im, t, e):
    s = float(chaves(t, [(4.3, 0), (5.0, 16), (5.4, 20)])); [por(im, GA, x - 30 + s, e['tip'] - 251) for x in XS] if t < 6.1 else None
    if t < 6: [colar(im, BAC[k % 5], XS[k % 4] + s + 8 + (k * 7) % 14 - (k // 4) * 3, e['tip'] - 30 - (k * 23) % 80) for k in range(18)]


def depois(im, t, e):
    for k in range(26):                                                      # bactérias ficam no corte e descem
        x = XS[k % 4]; g, f = LIN[k]; lava = 13.0 + f * .8 if k % 5 else 15.2
        ator(im, t, BAC, [(4.8 + f, (x, 290)), (7.4, (x + 8 * cos(g), 268 + 40 * f)), (9.6, (x + 30 * cos(g), 290 + 60 * f)), (12.6, (x + 34 * cos(g), 296 + 66 * f)), (lava, (x + 60, 160 if k % 5 else 330))], 8, k)
    if 7.8 < t < 10.6:                                                       # íngua
        f = rampa(t, 7.9, 8.4) * (1 - rampa(t, 10.2, 10.6)); r = f * (30 + 8 * rampa(t, 8.6, 9.8)); x, y = 236, 150
        if r > 6: elp(im, x, y, r * 1.35 + 3, r + 3, '#3a1050'); elp(im, x, y, r * 1.35, r, '#c88ae0'); elp(im, x - r * .3, y - r * .3, r * .6, r * .35, '#f0d0ff'); [colar(im, (NEU if k % 2 else BAC)[int(t * 7 + k) % 5], x + r * .8 * cos(k * 1.3 + t), y + r * .5 * sen(k * 1.3 + t)) for k in range(6)]; tubo(im, [(x, y + r + 2), (x - 6, 210), (x - 20, 262), (x - 24, 350)], 5, '#3a1050', '#c88ae0', None); dor_luz(im, t, 8.8, 10.2, x, y, r * 1.35 + 6, 8)
    espuma(im, t, 11.9, 14.3, e['topo'])
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 262), (4.1, 280), (4.5, FIM - 4), (5.4, FIM - 4), (6.1, -60)], FIM, xs=XS, larg=11, boca=1.7, bico=36, estica=28, cav=[(4.4, 1), (5.2, 1.4), (30, 1.4)], nivel=[(5.4, FIM), (7, 270), (9, 250)], incha=13, frente=frente, depois=depois, dor_=(4.1, 8), neu=12, mac=6); mundo = F.mundo
CAM = camera_ferida(350, 1.05)
RELOGIO = [(5.6, '>', 'CÂMERA LENTA'), (7.7, '>>', 'MINUTOS'), (10.6, '>>', 'DIAS SEM LAVAR'), (14.4, '>', 'ÁGUA E SABÃO'), (16.4, '>>', 'HORAS'), (18.6, '>>', 'DIA 2'), (21.2, '>>', 'DIA 5'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.9, 'GARRA', 'GANCHO QUE RASGA', 20, 404, lambda e, t: (132, e['tip'] - 40)), (4.6, 5.9, 'BACTÉRIAS', 'MORAM EMBAIXO DA UNHA', 20, 404, (140, 292)), (6.1, 7.6, 'ELAS FICAM', 'ESCONDIDAS NO CORTE', 20, 404, (132, 296)), (10.7, 11.9, 'DEU ÍNGUA?', 'VÁ AO MÉDICO', 20, 404, (132, 300)), (12.2, 14.0, 'ÁGUA E SABÃO', 'LEVAM QUASE TUDO', 20, 404, em(140, -8))] + cura_etiq(340, ('SEM MARCA', 'FAÇA AS PAZES COM O GATO'), x=132)[1:]
AVISO = (8.0, 10.2, 'NÃO DEIXE|SEM LAVAR!'); CLARAO = [4.05]; TREME = [(4.05, 5.3, 4)]
MUSICA = dict(seed=146, tom=2, bpm=120)
SONS = som_f('rasga', 'rasga', (.32, 'swish', 1), (4.5, 'raspa', 1, .8), (5.0, 'bacteria', .8), (6.4, 'bacteria', 1), (8.0, 'estica', .8, .8), (8.3, 'erro', 1), (9.0, 'alarme', .6), (12.0, 'agua', 1, 2.0), (12.6, 'bolhas', .8, 1), corta=1)
