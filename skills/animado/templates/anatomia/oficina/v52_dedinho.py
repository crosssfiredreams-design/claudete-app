"""#52 Dedinho na quina: o osso mais fino do pé contra a madeira. Virada: NÃO APERTE NO SAPATO! Certo: gelo no pano, prender no dedo vizinho; torto ou sem pisar = raio-X."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Dedinho na Quina', 'DEDINHO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(520)
CHAO = 430; BX, BY = 214, CHAO - 24; P = pe('morena', ('#2a4a8a', '#4a72c0', '#7aa4e8', '#c0dcff'), '#0e1c40', 70)


def _sala():
    im = parede('#6a5a9a', '#5e4e8c', 330, ('#8a5a7a', '#9a6a8a', '#7a4c6c'), rng, 30) if False else parede('#5a5490', '#524c86', 340, None, rng, 30); ret(im, 30, 50, 80, 90, '#1a2a5a', '#e8e0ff', '#2a2450'); bol(im, 84, 80, 14, '#fff4c0'); bol(im, 90, 76, 12, '#1a2a5a'); [bol(im, x, y, 1, '#ffffff') for x, y in ((44, 70), (56, 104), (98, 118), (50, 126))]; ret(im, 68, 50, 4, 90, '#e8e0ff')
    ret(im, 190, 120, 120, 12, '#a86c3c', '#e8b070', '#3a1c0a'); ret(im, 200, 40, 50, 80, '#c8506a', '#ff9ab0', '#4a1024'); ret(im, 212, 56, 26, 8, '#ffe0a0'); ret(im, 256, 60, 40, 60, '#3a9a8a', '#8ae4d0', '#0e3a34'); return im
BG = _sala()
def movel(im):
    ret(im, 196, 262, 120, 30, '#a86c3c', '#ffd098', '#3a1c0a'); ret(im, 192, 258, 124, 8, '#c98a50', '#ffe0b0', '#3a1c0a'); pol(im, [(222, 292), (262, 292), (254, CHAO + 6), (230, CHAO + 6)], '#a86c3c', '#3a1c0a'); pol(im, [(226, 294), (236, 294), (238, CHAO + 2), (232, CHAO + 2)], '#e8b070'); sombra(im, 244, CHAO + 8, 26, 6)
def cena(te):
    im = BG.copy(); sombra(im, 100, CHAO + 4, 90, 8); movel(im); p = P[0].copy()
    if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FXP - 266) / 44., (FYP - 398) / 34.); pintura(p, P[1] & (q < 1), '#ff2a3a', np.clip(1.3 - q, 0, 1) * .85 * v)
    roxo(p, P[1], te, 266, 398, 26, 20)
    d = float(chaves(te, [(-4, -84), (-2.4, -84), (-1.2, -150), (-.5, -160), (0, -112), (.3, -60), (.4, -58), (.9, -86), (2.4, -86)])); y = float(chaves(te, [(-2.4, 0), (-1.2, -14), (0, -14), (.3, 0)])) if te < .3 else -12 * abs(sen((te - .4) * 6)) * (.4 < te < 1.5)
    por(im, (p, P[1]), d + treme(te, 4), CHAO - 299 - 120 + y)
    if -.4 < te < .28: riscos(im, max(0, d + 60), CHAO - 40, 54, 6, 11)
    if .4 < te < 2.2: [colar(im, ESTR[k % 2], BX + d + 60 + 34 * cos(te * 5 + k * 2.1), BY - 34 + 10 * sen(te * 5 + k * 2.1)) for k in range(3)]
    impacto(im, te, .28, BX + 6, BY, 60, 14); return im
CAM_FORA = [(-4, (170, CHAO - 44, 2.0)), (-2.8, (166, CHAO - 50, 1.8)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (186, BY - 6, 1.8)), (2.4, (182, BY, 2.4))]
ALVO = (182, BY); BATE = (.3, 9); GRITO = (.34, 1.05, 'PÁ!', 206, 176, '#ffffff'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(521, casca=16, epi=52, derme=88, gord=40, fundo='osso', suor=(20, 312), vaso=98, nervo=124)
def _quina():
    im, al = vazio(240, 300); q = [(0, -4), (240, -4), (240, 130), (132, 288), (120, 296), (108, 288), (0, 130)]; m = np.zeros((300, 240), np.uint8); cv2.fillPoly(m, [np.array(q, np.int32)], 1); m = m > 0; im[m] = madeira(240, 300, rng, ('#a86c3c', '#c08048', '#8a5428'), '#5a3214')[m]; xx = np.mgrid[0:300, 0:240][1]; im[m & (xx > 122)] = (im[m & (xx > 122)] * .72).astype(np.uint8); lin(im, (120, 0), (120, 292), '#ffd8a0', 4); cv2.polylines(im, [np.array(q, np.int32)], True, cor('#2a1206').tolist(), 3); al |= m; return pronto(im, al)
def frente(im, t, e):
    if 7.8 < t < 10.4:                                                       # sapato apertando
        f = rampa(t, 7.8, 8.4) * (1 - rampa(t, 9.9, 10.4)); s = e['topo'] - 220 * (1 - f) + 5 * sen(t * 12) * (8.4 < t < 9.9); m = (YY < s) & (YY > s - 90); im[m] = cor('#d83a4a'); im[m & (YY > s - 12)] = cor('#f4f4f4'); im[m & (YY > s - 3)] = cor('#5a0a18'); im[m & (YY < s - 86)] = cor('#ff9aa4'); im[m & (np.abs(YY - s + 40) < 2) & (XX % 12 < 7)] = cor('#ffd0d4'); dor_luz(im, t, 8.4, 9.9, 165, 380, 40, 9)
def depois(im, t, e):
    if 14.0 < t < 22.6:                                                      # esparadrapo prendendo no vizinho
        f = rampa(t, 14.0, 14.5) * (1 - rampa(t, 22.1, 22.6)); s = e['topo'] - 1 - 260 * (1 - f); m = (YY < s) & (YY > s - 13) & (np.abs(XX - 165) < 118); im[m] = cor('#f4ead0'); im[m & ((XX // 3 + YY // 3) % 3 == 0)] = cor('#d8c8a0'); im[m & ((YY > s - 2) | (YY < s - 11))] = cor('#7a6a44')
F = Pancada(T, _quina(), 46, 66, 1.7, True, .8, (105, 145, 185, 225), (10.6, 13.4), depois=depois, frente=frente, seed=52, incha=20, volta=4.3, piora=1.3, sai=5.0, mac=7); mundo = F.mundo; CAM = CAM_O
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.4, '>', 'CÂMERA LENTA'), (13.8, '>', '15 MINUTOS'), (16.6, '>', 'PRESO NO VIZINHO'), (19.4, '>>', 'SEMANA 2'), (22.4, '>>', 'SEMANA 4'), (99, '>>', 'SEMANA 6')]
ETIQ = [(2.96, 3.7, 'QUINA', 'TODO O PESO NUM PONTO', 20, 404, lambda e, t: (165, e['topo'][165] - 20)), (4.1, 5.6, 'TRINCOU!', 'OSSO FINO COMO LÁPIS', 20, 84, (165, 450)), (5.8, 7.7, 'INCHAÇO', 'O SANGUE VAZA E LATEJA', 20, 84, (130, 330)), (11.1, 13.2, 'GELO COM PANO', 'MENOS INCHAÇO E DOR', 20, 404, em(130, 12)), (14.4, 16.4, 'TORTO OU NÃO PISA?', 'RAIO-X NO HOSPITAL', 10, 84, (165, 450)), (17.6, 19.6, 'CALO', 'COLA MOLE NA TRINCA', 20, 84, (190, 450)), (20.2, 22.4, 'OSTEOBLASTOS', 'VIRAM OSSO DE NOVO', 20, 84, (182, 470)), (24.0, 25.85, 'INTEIRO', 'ATÉ A PRÓXIMA QUINA', 20, 404, (165, 440))]
AVISO = (8.1, 10.2, 'NÃO APERTE|NO SAPATO!'); CLARAO = [3.8]; TREME = [(3.8, 4.8, 8), (8.5, 9.8, 3)]
MUSICA = dict(seed=152, tom=-4, bpm=112)
SONS = som_p('toc', (.31, 'crac', .8), (3.82, 'crac', 1.2), (8.2, 'estica', .8, .4), (8.5, 'erro', 1), (9.0, 'alarme', .6), (10.9, 'toc', .6), (11.2, 'gelo', 1), (12.4, 'gelo', .8), (14.4, 'raspa', .6, .5))
