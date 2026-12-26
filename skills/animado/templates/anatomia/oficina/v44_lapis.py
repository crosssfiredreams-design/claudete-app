"""#44 Lápis na mão: a ponta de grafite quebra e fica. Virada: NÃO É CHUMBO! Certo: lavar, tirar a ponta com pinça; a manchinha cinza pode ficar para sempre."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Lápis no Braço', 'PONTA PRESA', 'ANOS DEPOIS'
rng = np.random.default_rng(440)
BRACO, TOPO = punho('clara', ['#f0f4ff', '#ffffff', '#ffffff', '#ffffff', '#5a6684'], 350); BX = 126; BY = int(TOPO[BX])


def _escola():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#ffe4a8'); ret(im, 16, 36, 268, 168, '#8a5426', '#c98a50', '#4a2810'); ret(im, 24, 44, 252, 152, '#1f5a48'); [ret(im, 24 + (k * 83) % 200, 50 + (k * 37) % 130, 40, 2, '#2a6c58') for k in range(16)]
    for q in ([(196, 102), (212, 70), (228, 102)], [(202, 91), (222, 91)], [(240, 100), (240, 72), (254, 72), (254, 84), (240, 84), (256, 100)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor('#f4fff8').tolist(), 3)
    bol(im, 60, 92, 21, '#f4fff8', 3); [bol(im, x, 86, 3, '#f4fff8') for x in (53, 67)]; cv2.ellipse(im, (60, 94), (11, 9), 0, 10, 170, cor('#f4fff8').tolist(), 3); ret(im, 120, 190, 60, 7, '#ffffff', None, '#a8a0b0')
    ret(im, 0, 296, FW, 12, '#e8b870', '#ffe0b0', '#8a5a24'); mesa(im, 388, rng, ('#e8b060', '#f4c478', '#d89c4c'), '#b0742c'); pol(im, [(30, 420), (190, 414), (206, 486), (16, 492)], '#ffffff', '#8a94b4'); [lin(im, (30 - k * 2, 430 + k * 11), (192 + k * 2, 425 + k * 11), '#8ac0f0', 1) for k in range(6)]; ret(im, 232, 432, 44, 24, '#ff8aa8', '#ffc0d0', '#a83a5a'); return im
BG = _escola()
def _lap():
    """lápis em pé, ponta em (18, 220)."""
    im, al = vazio(36, 224); ret(im, 5, 0, 26, 20, '#ff8aa8', '#ffc8d8'); ret(im, 5, 20, 26, 14, '#aeb9cf', '#ffffff', ESC); ret(im, 5, 34, 26, 138, '#ffc42a'); ret(im, 5, 34, 8, 138, '#ffe88a'); ret(im, 23, 34, 8, 138, '#d8900c'); pol(im, [(5, 172), (31, 172), (22, 206), (14, 206)], '#f0c890'); pol(im, [(14, 204), (22, 204), (18, 222)], '#34344c'); cv2.polylines(im, [np.array([(5, 0), (5, 172), (18, 222), (31, 172), (31, 0)], np.int32)], False, cor('#3a2404').tolist(), 2); return pronto(im, al)
LAP = _lap(); LAPQ = LAP[0], LAP[1].copy(); LAPQ[1][204:] = False
def pinta(m, al, te):
    if te > .3: bol(m, BX, BY + 10, 4, '#34344c')
    elif -4.1 < te < -2.4: pintura(m, al & (np.hypot(FX_ - BX, FY_ - BY - 10) < 4), '#6a7088', .9 * (1 - rampa(te, -3.0, -2.4)))
cena = cena_obj(BG, BRACO, (BX, BY + 10), lambda te: LAPQ if te > .5 else LAP, (18, 220), [(-4, (BX, -30)), (-2.2, (BX, -30)), (-1, (BX, BY - 70)), (0, (BX, BY - 44)), (.3, (BX, BY + 12)), (.6, (BX, BY + 8)), (1.3, (BX + 40, -30))], dict(r=4, desce=34, halo=40, n=2), pinta=pinta, chao=(120, 474, 150, 8))
CAM_FORA = cam_braco(BX, BY, 2.5); ALVO = (BX, BY + 12); BATE = (.3, 5); GRITO = (.34, 1.05, 'CREC!', 180, 252, '#e0202a'); MIRA = 56

# ------------------------------------------------------------ dentro
T = Tecido(441, casca=13, epi=54, derme=112, gord=82, fundo='musculo', suor=(20, 312), vaso=128, nervo=164); XC = 165; FIM = 372
def _den():
    """ponta do lápis por dentro: madeira e grafite; ponta em (70, 420)."""
    im, al = vazio(140, 424); ret(im, 10, 0, 120, 190, '#ffc42a'); ret(im, 10, 0, 34, 190, '#ffe88a'); ret(im, 98, 0, 32, 190, '#d8900c'); pol(im, [(10, 180), (40, 194), (70, 182), (100, 194), (130, 180), (92, 316), (48, 316)], '#f0c890'); [lin(im, (30 + k * 16, 196), (54 + k * 7, 312), '#d8a464', 2) for k in range(6)]; pol(im, [(48, 312), (92, 312), (72, 422), (68, 422)], '#34344c'); pol(im, [(54, 312), (66, 312), (69, 404)], '#8a90a8'); cv2.polylines(im, [np.array([(10, 0), (10, 184), (48, 316), (70, 422), (92, 316), (130, 184), (130, 0)], np.int32)], False, cor('#2a1a04').tolist(), 2); return pronto(im, al)
DEN = _den(); GRA = DEN[0], DEN[1].copy(); GRA[1][:330] = False; TOCO = DEN[0], DEN[1].copy(); TOCO[1][334:] = False; POZ = [(rng.uniform(-34, 34), rng.uniform(270, 368), rng.uniform(4.6, 7), int(rng.integers(1, 4)), rng.uniform(0, 1)) for _ in range(70)]


def frente(im, t, e):
    if t < 5.2: por(im, DEN, 95, e['tip'] - 421)
    elif t < 13.2:
        up = float(chaves(t, [(12.2, 0), (13.2, 480)])); por(im, GRA, 95, FIM - 427 - up)
        if t < 6.2: por(im, girar(TOCO, -14 * rampa(t, 5.2, 6), 70, 330), 95 + 40 * rampa(t, 5.3, 6.2), FIM - 427 - 460 * rampa(t, 5.3, 6.2) ** 1.5)
        pinca_em(im, t, 11.5, 13.2, 165, FIM - 427 + 336, 480, .55)
    if 7.8 < t < 10.4:                                                       # tabela: grafite é carbono
        u = rampa(t, 7.8, 8.1) * (1 - rampa(t, 10.1, 10.4)); y = int(mistura(-90, 128, u))
        for x, s, c, c2, ok in ((74, 'Pb', '#8a94b4', '#e2354a', 0), (196, 'C', '#5ad8a0', '#1f8a4a', 1)):
            ret(im, x, y, 62, 62, c, '#ffffff', ESC); g = im[y + 16:y + 50, x + 8:x + 56]; g.shape[0] > 30 and y > 0 and cv2.putText(im, s, (x + (8 if len(s) > 1 else 18), y + 44), 0, 1.0, cor(ESC).tolist(), 3)
            if t > 8.4 and not ok: lin(im, (x, y), (x + 62, y + 62), RED, 6); lin(im, (x + 62, y), (x, y + 62), RED, 6)
            if t > 8.8 and ok: lin(im, (x + 34, y + 62), (x + 44, y + 74), '#1f8a4a', 7); lin(im, (x + 44, y + 74), (x + 70, y + 40), '#1f8a4a', 7)


def depois(im, t, e):
    for dx, y, t0, r, f in POZ:                                              # pozinho de grafite; um pouco fica para sempre
        if t > t0 and (f < .3 or t < 14 + f * 6): bol(im, 165 + dx * rampa(t, t0, t0 + 2) * (.5 if f < .3 and t > 20 else 1), y if f > .3 else mistura(y, 316, rampa(t, 17, 23)), r, '#34344c'); r > 1 and bol(im, 164 + dx * rampa(t, t0, t0 + 2) * (.5 if f < .3 and t > 20 else 1), (y if f > .3 else mistura(y, 316, rampa(t, 17, 23))) - 1, 1, '#8a90a8')
    lascas(im, t, 5.2, 34, 165, 290, ('#34344c', '#8a90a8', '#f0c890'), 1, .8, larg=20, seed=4); espuma(im, t, 13.2, 15., e['topo'])
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 280), (4.1, 316), (4.5, FIM - 6), (13.1, FIM - 6)], FIM, larg=17, boca=1.8, bico=70, estica=40, nivel=[(5.3, FIM), (7, 300), (9, 256), (12, 248)], incha=11, frente=frente, depois=depois, dor_=(4.1, 9), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.3)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.5, '>', 'O MEDO DE TODA MÃE'), (13.3, '>', 'PINÇA LIMPA'), (15.0, '>', 'ÁGUA E SABÃO')] + RELOGIO_CURA[:2] + [(21.2, '>>', 'SEMANA 2'), (99, '>>', 'ANOS')]
ETIQ = [(2.96, 3.9, 'GRAFITE', 'DURO E QUEBRADIÇO', 20, 404, lambda e, t: (165, e['tip'] - 30)), (5.3, 6.6, 'CREC!', 'A PONTA FICOU DENTRO', 20, 84, (165, 330)), (6.7, 7.7, 'PÓ CINZA', 'PINTA A PELE POR DENTRO', 10, 404, (180, 320)), (10.25, 11.7, 'GRAFITE É CARBONO', 'NÃO ENVENENA', 20, 404, (165, 340)), (11.8, 13.1, 'TIRE A PONTA', 'SE NÃO SAIR, MÉDICO', 20, 404, em(165, 26))] + cura_etiq(FIM, ('TATUAGEM', 'O PONTINHO PODE FICAR'))[1:]; ETIQ[-1] = (24.0, 25.85, 'TATUAGEM', 'O PONTINHO PODE FICAR', 20, 404, (165, 316))
AVISO = (8.0, 10.2, 'NÃO É CHUMBO!'); CLARAO = [4.05, 5.2]; TREME = [(4.05, 4.7, 3), (5.2, 5.8, 3)]
MUSICA = dict(seed=144, tom=5, bpm=120)
SONS = som_f('crava', 'crava', (.4, 'crac', .8), (5.2, 'crac', 1.1), (6.0, 'raspa', .5, .8), (8.0, 'alarme', .6), (8.4, 'erro', .8), (8.9, 'pronto', 1), (11.9, 'toc', .7), (12.3, 'sobe', .9), (13.3, 'agua', 1, 1.5), corta=1)
