"""#36 Picada de escorpião: ele estava no chão, o pé desce; o veneno dispara os nervos. Virada: NÃO AMARRE! Certo: compressa morna e hospital, soro."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Picada de Escorpião', 'PICADA', 'DIAS DEPOIS'
rng = np.random.default_rng(360)
PX, CHAO = 178, 420


def _quarto():
    im = parede('#f0c8a0', '#e8bc90', 340, None, rng, 30); ret(im, 186, 60, 90, 110, '#ffffff'); ret(im, 192, 66, 78, 98, '#5a3a8a'); bol(im, 246, 96, 14, '#fff0b0'); ret(im, 229, 66, 5, 98, '#ffffff'); ret(im, 192, 112, 78, 5, '#ffffff')
    ret(im, 200, 210, 90, 122, '#a85a34', '#d88858', '#4a2410'); [ret(im, 206, y, 78, 34, '#c4703f', '#e89a68', '#7a3c1c') for y in (218, 256, 294)]; [bol(im, 245, y, 4, '#ffd84a') for y in (235, 273, 311)]; return im
BG = _quarto(); P = pe('negra', ('#5a2a8a', '#8044b8', '#a870e0', '#d8b0ff'), '#240a3c', 60)
def esc(im, te):
    x, y = PX - 8, CHAO - 8; b, c, l = '#3a1c04', '#c87a1a', '#ffc860'; a = float(chaves(te, [(-1.5, 0), (-.3, 0), (0, .5), (.3, 1), (.8, .8), (1.4, 0)]))
    for k in range(4): [tubo(im, [(x + 6 + k * 10, y), (x + 6 + k * 10 + s * 9, y - 9), (x + 6 + k * 10 + s * 14, y + 6)], 3, b, c, None) for s in (-1, 1)]
    for s in (0, 1): tubo(im, [(x - 4, y - 2), (x - 26, y - 14 - s * 8), (x - 38, y - 8 - s * 12)], 5, b, c, None); elp(im, x - 44, y - 8 - s * 13, 11, 7, b, 20); elp(im, x - 44, y - 8 - s * 13, 9, 5, c, 20); lin(im, (x - 54, y - 8 - s * 13), (x - 44, y - 8 - s * 13), b, 2)
    elp(im, x + 18, y - 4, 28, 11, b); elp(im, x + 18, y - 4, 26, 9, c); [lin(im, (x + 6 + k * 8, y - 12), (x + 6 + k * 8, y + 3), '#8a4a0c', 2) for k in range(5)]; elp(im, x + 12, y - 8, 12, 2, l); [bol(im, x - 4 + k * 5, y - 8, 2, '#100804') for k in (0, 1)]
    q = [(x + 44 + 30 * sen(u * pi * .95) - 40 * u * a, y - 6 - (44 + 20 * a) * u - 10 * sen(u * pi)) for u in np.linspace(0, 1, 7)]
    for i, (u, v) in enumerate(q): bol(im, u, v, 8 - i * .5, b); bol(im, u, v, 6 - i * .5, c); bol(im, u - 1, v - 2, 2, l)
    u, v = q[-1]; pol(im, [(u - 5, v - 2), (u + 4, v - 5), (u - 12, v - 20)], '#5a2408', b, 1)
cena = cena_pe(BG, P, PX, CHAO, 52, esc)
CAM_FORA = cam_pe(PX, CHAO); ALVO = (PX, CHAO - 118); BATE = (.3, 5); GRITO = (.34, 1.05, 'TZZZ!', 186, 190, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(361, casca=22, epi=62, derme=108, gord=72, fundo='musculo', suor=(), vaso=122, nervo=164); XC = 165; FIM = 372
def _agu():
    """bolha de veneno e aguilhão curvo; ponta em (70, 330)."""
    im, al = vazio(170, 334); carne(im, al, [(96, -20, 60, 92, 90, 48), (92, 90, 48, 84, 150, 28)], k=10, tons=['#7a3c08', '#b0661a', '#dc9434', '#ffc868', '#fff0b8'], borda='#2a1204'); pol(im, curva([(66, 150), (60, 220), (66, 290), (70, 330), (76, 290), (84, 230), (102, 152), (84, 130)], 60), '#4a2008', '#1c0a02'); lin(im, (74, 160), (66, 260), '#c87a34', 4); return pronto(im, al)
AG = _agu(); VEN = nuvem_de(rng, 100, (165,), 340, 140, 74, 4.5, 3.6, (12.6, 15.)); SORO = [(rng.uniform(20, 310), rng.uniform(280, 430), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(30)]


def corda(im, t, t0, t1, topo):
    """garrote apertando dos dois lados."""
    f = rampa(t, t0, t0 + .5) * (1 - rampa(t, t1 - .4, t1))
    for s in (-1, 1): x = 165 + s * (240 - 128 * f); [(tubo(im, [(x + k * 11 - 16, topo[int(np.clip(x, 0, W - 1))] - 40), (x + k * 11 - 6, topo[int(np.clip(x, 0, W - 1))] + 34)], 11, '#4a2c10', '#d8a860', '#ffe0a8')) for k in range(4)]


def depois(im, t, e):
    bolas(im, t, VEN, '#6af0d0', '#0c5a4a', 5)
    if 4.8 < t < 13.6:                                                       # nervo enlouquecido
        f = 1 - rampa(t, 12.4, 13.6)
        for k in range(int(11 * f)): x = (k * 61 + int(t * 11) * 47) % W; y = e['M'].y(x, T.ny(x)); q = [(x, y)] + [(x + 9 * j * (-1) ** k, y - 9 * j + (9 if j % 2 else -5)) for j in (1, 2, 3)]; cv2.polylines(im, [np.array(q, np.int32)], False, cor('#1c5a8a').tolist(), 4); cv2.polylines(im, [np.array(q, np.int32)], False, cor('#c8fcff').tolist(), 2)
    if 7.4 < t < 9.9: f = rampa(t, 7.6, 8.4) * (1 - rampa(t, 9.5, 9.9)); pintura(im, YY > e['topo'], '#3a1470', np.exp(-np.abs((XX - 165) / 112.) ** 5) * np.clip((560 - YY) / 160., 0, 1) * .55 * f); corda(im, t, 7.4, 9.9, e['topo'])
    if 10.1 < t < 12.3:                                                      # compressa morna
        f = rampa(t, 10.5, 11) * (1 - rampa(t, 11.8, 12.3)); gaze(im, e['topo'], t, 10.1, 12.3, XC, 110, 0); pintura(im, (YY > e['topo']), '#ffa04a', np.clip(1 - (YY - 240) / 150., 0, 1) * .34 * f); [cv2.polylines(im, [np.array([(x + 6 * sen(y / 9 + t * 5), y - 24 * ((t * 1.5) % 1)) for y in range(130, 200, 6)], np.int32)], False, cor('#ffe8d0').tolist(), 2) for x in range(80, 260, 40) if f > .5]
    seringa(im, t, 12.3, 14.4, XC, 330)
    for x, y, f, g in SORO: a = 13.1 + f * 1.1; ator(im, t, ANTI, [(a, (XC, 330)), (a + 1.2, (x, y)), (16.6 + f, (x + 8 * sen(g), y - 8)), (18.0 + f, (x, T.vy(x)))], 5, g)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 272), (4.1, 324), (4.4, FIM - 6), (6.3, FIM - 6), (7.0, -60)], FIM, larg=9, boca=1.5, bico=60, obj=AG, pega=(70, 330), some=7.1, estica=30, nivel=[(6.5, FIM), (7.6, 262), (9, 248)], incha=12, depois=depois, dor_=(4.1, 13.), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.3, '>>', 'SEGUNDOS'), (10.0, '>', 'CÂMERA LENTA'), (12.3, '>>', 'A CAMINHO'), (16.4, '>', 'NO HOSPITAL'), (18.6, '>>', 'DIA 1'), (21.2, '>>', 'DIA 3'), (99, '>>', 'DIA 7')]
ETIQ = [(2.96, 3.9, 'FERRÃO', 'FICA NA PONTA DA CAUDA', 20, 404, lambda e, t: (163, e['tip'] - 60)), (4.6, 5.9, 'VENENO', 'ATACA OS NERVOS', 20, 84, (190, 350)), (6.0, 7.2, 'NERVO', 'DISPARA SEM PARAR', 20, 84, (230, 402)), (10.5, 12.2, 'COMPRESSA MORNA', 'ALIVIA A DOR', 20, 404, em(140, -14)), (12.8, 14.3, 'SORO', 'DE GRAÇA NO SUS', 20, 404, (165, 326)), (14.6, 16.4, 'ANTICORPOS', 'PRENDEM O VENENO', 20, 84, (200, 350))] + cura_etiq(FIM, ('NERVO CALMO', 'SACUDA OS SAPATOS'))[2:]
AVISO = (7.6, 9.7, 'NÃO AMARRE!'); CLARAO = [4.05]; TREME = [(4.05, 4.6, 3), (8.0, 9.2, 2)]
MUSICA = dict(seed=136, tom=-5, bpm=128)
SONS = som_f('crava', 'crava', (4.6, 'choque', .9, 1.2), (6.0, 'choque', .8, 1), (7.8, 'estica', 1, .7), (8.2, 'erro', 1), (9.0, 'choque', .6, .6), (10.4, 'toc', .7), (12.8, 'crava', .5), (13.4, 'zum', .5, .8), corta=2)
