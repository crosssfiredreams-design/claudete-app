"""#53 Olho roxo: soco de luva estoura vasinhos na pele mais fina do corpo. Virada: NÃO ASSOE O NARIZ! (se o osso trincou, o ar entra em volta do olho). Certo: gelo no pano, médico se a visão mudar."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Olho Roxo', 'OLHO ROXO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(530)
BX, BY = 200, 226; ROS = rosto('clara')


def _ringue():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#2a2050'); [pol(im, [(150, -20), (150 + 700 * cos(k * .349), -20 + 700 * sen(k * .349)), (150 + 700 * cos(k * .349 + .17), -20 + 700 * sen(k * .349 + .17))], '#382c6a') for k in range(9)]
    for k in range(70): x, y = int(rng.integers(0, FW)), int(rng.integers(120, 330)); bol(im, x, y, 9, '#1a1438'); bol(im, x, y, 7, ('#4a3a80', '#5a4a92', '#403272')[k % 3])
    for y, c in ((336, '#e8404a'), (386, '#f4f4f4'), (436, '#3a7ae0')): ret(im, 0, y, FW, 9, c, '#ffffff', '#1a1438')
    ret(im, 0, 470, FW, 40, '#8ac0e8', '#d0ecff'); return im
BG = _ringue()
def _luva():
    """luva vindo da direita; punho em (12, 70)."""
    im, al = vazio(260, 150); t = ['#6a0a18', '#a81828', '#e03040', '#ff6a70', '#ffc0c0']; b = '#2a0408'; carne(im, al, [(150, 74, 34, 270, 84, 36)], k=4, tons=['#d8dce8', '#eef2fa', '#ffffff'], borda='#4a5470'); forma(im, al, [(12, 66), (28, 26), (74, 10), (124, 22), (154, 52), (156, 98), (118, 126), (64, 130), (22, 108)], t, b, 44); forma(im, al, [(40, 30), (74, 14), (110, 26), (112, 46), (74, 52), (44, 50)], t, b, 16); lin(im, (30, 88), (104, 94), '#a81828', 3); return pronto(im, al)
LU = _luva()
def cena(te):
    im = BG.copy(); emp = -26 * rampa(te, .28, .34) * (1 - rampa(te, .5, 1.0)) if te > .2 else 0; r = ROS[0].copy(); al = ROS[1]; roxo(r, al, te, BX, BY + 4, 44, 36, 1.); dentro_ = te > .27; fecha = .18 if te > .27 else 1.
    if te < -2.4 and te > -4.1: pass
    olho(r, 100, BY - 4, 1.1 if dentro_ and te < 1.2 else .95, 'clara', 1 if dentro_ else 0, (0, 0) if te < -1.6 or dentro_ else (6, 0)); olho(r, BX, BY - 4, fecha, 'clara', 1 if dentro_ else 0, (0, 0) if te < -1.6 else (7, 0))
    if te > .5: v = rampa(te, .5, 1.6); elp(r, BX, BY + 4, 32, 4 + 16 * v, '#6a2050'); elp(r, BX - 3, BY, 27, 2 + 12 * v, '#a84a80'); lin(r, (BX - 26, BY + 6), (BX + 26, BY + 6), '#2a0a28', 3)
    boca(r, 'dor' if te > .27 else 'o' if te > -1.4 else 'sorri'); por(im, (r, al), emp + treme(te, 4), 0); x = float(chaves(te, [(-4, 340), (-2.0, 340), (-.8, 262), (-.4, 274), (0, 222), (.28, BX - 22), (.42, BX - 20), (1.1, 340)])); x < 320 and por(im, LU, x - 12, BY - 72)
    if -.4 < te < .27: riscos(im, x + 150, BY - 50, 60, 7, 16)
    if .5 < te < 2.4: [colar(im, ESTR[k % 2], 150 + 110 * cos(te * 3 + k * 1.57), 52 + 20 * sen(te * 3 + k * 1.57)) for k in range(4)]
    impacto(im, te, .28, BX, BY, 70, 15); return im
CAM_FORA = [(-4, (180, 236, 1.8)), (-2.8, (176, 236, 1.6)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (186, BY + 6, 1.7)), (2.4, (BX - 6, BY + 4, 2.3))]
ALVO = (BX, BY + 2); BATE = (.3, 9); GRITO = (.34, 1.05, 'POU!', 24, 70, '#ffffff'); MIRA = 70

# ------------------------------------------------------------ dentro: pele fina da pálpebra, gordura fofa e osso fino
T = Tecido(531, casca=8, epi=34, derme=70, gord=92, fundo='osso', suor=(), vaso=88, nervo=120, papila=6)
def _lu2():
    im, al = vazio(300, 300); t = ['#6a0a18', '#a81828', '#e03040', '#ff6a70', '#ffc0c0']; forma(im, al, [(6, -30), (294, -30), (290, 150), (250, 260), (150, 298), (50, 260), (10, 150)], t, '#2a0408', 90); [lin(im, (40 + k * 74, 60), (52 + k * 66, 220), '#a81828', 4) for k in range(4)]; return pronto(im, al)
AR_ = [(rng.uniform(-70, 70), rng.uniform(0, 1), int(rng.integers(5, 11))) for _ in range(26)]
def frente(im, t, e):
    if 8.0 < t < 12.4:                                                       # ar do nariz subindo pela trinca
        for x, f, r in AR_:
            u = (t - 8.2 - f * 1.4) / 1.0; f1 = 1 - rampa(t, 11.6, 12.4)
            if u > 0 and r * f1 > 2: y = mistura(470, 300 + 60 * f, min(1, u)); X1 = 165 + x * min(1, u) ** 1.5 + 3 * sen(t * 4 + r); bol(im, X1, y, r * f1 + 1, '#2a4a7a'); bol(im, X1, y, r * f1, '#c8ecff'); bol(im, X1 - r * .3, y - r * .3, max(1, r * .3), '#ffffff')
        8.2 < t < 10 and [pol(im, [(150 + k * 30 - 9, 560 - (t * 90 + k * 20) % 60), (150 + k * 30 + 9, 560 - (t * 90 + k * 20) % 60), (150 + k * 30, 542 - (t * 90 + k * 20) % 60)], '#c8ecff', '#2a4a7a') for k in (0, 1)]
F = Pancada(T, _lu2(), 122, 58, 2.6, True, 1.15, (60, 100, 140, 185, 225, 268), (10.8, 13.6), frente=frente, seed=53, incha=30, volta=4.2, piora=1.2, sai=4.9, mac=9); mundo = F.mundo; CAM = CAM_P[:4] + [(5.2, (165, 330, 1.2)), (7.2, (165, 330, 1.2)), (8.2, (165, 330, 1.0)), (10.4, (165, 330, 1.0))] + CAM_P[7:]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.9, '>>', 'MINUTOS'), (10.6, '>', 'CÂMERA LENTA'), (13.8, '>', '15 MINUTOS'), (16.4, '>>', 'DIA 2'), (18.8, '>>', 'DIA 5'), (21.4, '>>', 'DIA 9'), (99, '>>', 'DIA 14')]
ETIQ = [(2.96, 3.7, 'PÁLPEBRA', 'A PELE MAIS FINA DO CORPO', 10, 404, lambda e, t: (165, e['topo'][165] + 12)), (4.1, 5.4, 'VASINHOS', 'ESTOURAM NA HORA', 20, 404, (140, 326)), (5.6, 7.7, 'INCHAÇO', 'O OLHO FECHA SOZINHO', 20, 404, em(165, 20)), (11.3, 13.4, 'GELO COM PANO', 'SEM APERTAR O OLHO', 20, 404, em(130, 12)), (14.0, 15.6, 'VISÃO DUPLA?', 'HOSPITAL NA HORA', 20, 84, (110, 330)), (15.8, 17.2, 'MACRÓFAGOS', 'COMEM O SANGUE VELHO', 20, 84, (174, 340)), (17.6, 19.4, 'FICA VERDE', 'SANGUE SENDO RECICLADO', 20, 84, (200, 330)), (20.6, 22.8, 'FICA AMARELO', 'JÁ ESTÁ ACABANDO', 20, 84, (200, 330)), (24.0, 25.85, 'OLHO NOVO', 'LEVANTE A GUARDA!', 20, 404, em(165, 10))]
AVISO = (8.2, 10.4, 'NÃO ASSOE|O NARIZ!'); CLARAO = [3.8]; TREME = [(3.8, 4.8, 8)]
MUSICA = dict(seed=153, tom=-2, bpm=128)
SONS = som_p('impacto', (3.82, 'crac', .8), (8.2, 'swish', 1, .6), (8.4, 'erro', 1), (8.8, 'bolhas', 1, 1.4), (11.1, 'toc', .6), (11.4, 'gelo', 1), (12.6, 'gelo', .8))
