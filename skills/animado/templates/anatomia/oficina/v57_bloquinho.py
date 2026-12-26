"""#57 Pecinha de montar no pé: não fura, mas a sola é cheia de nervos. Virada: NÃO ANDE NO ESCURO! Certo: sentar, olhar a sola, gelo no pano; se cortou, lavar."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Pisou no Bloquinho', 'SOLA DO PÉ', 'UM DIA DEPOIS'
rng = np.random.default_rng(570); PX, CHAO = 178, 430; P = pe('negra', ('#2a7a5a', '#3aa078', '#6ad0a4', '#b8f4d8'), '#0a2a1c', 78)


def bloco(im, x, y, w, h, c, n):
    """bloco com pinos; (x, y) = canto de cima do corpo."""
    k = cor(c).astype(int); cl, es = '#%02x%02x%02x' % tuple(np.clip(k + 60, 0, 255)), '#%02x%02x%02x' % tuple(np.clip(k - 70, 0, 255)); p = w / n
    for j in range(n): ret(im, x + p * (j + .2), y - h * .24, p * .6, h * .26, c, cl, None); cv2.rectangle(im, (int(x + p * (j + .2)), int(y - h * .24)), (int(x + p * (j + .8)), int(y)), cor(es).tolist(), 1)
    ret(im, x, y, w, h, c, cl, es); ret(im, x, y, max(2, w * .06), h, cl); cv2.rectangle(im, (int(x), int(y)), (int(x + w), int(y + h)), cor(es).tolist(), 1 if w < 60 else 3)
def _quarto():
    im = parede('#3a4a8a', '#34437e', 336, None, rng, 30); ret(im, 24, 46, 74, 84, '#101c44', '#e8e8ff', '#1a2450'); bol(im, 74, 76, 13, '#fff4c0'); [bol(im, x, y, 1, '#ffffff') for x, y in ((38, 66), (50, 110), (86, 116))]; ret(im, 59, 46, 4, 84, '#c8d0f0'); ret(im, 206, 214, 100, 122, '#a8486a', '#e88aa8', '#3a1024'); ret(im, 196, 236, 110, 30, '#e8e8f8', '#ffffff', '#7a84b0')
    im[336:] = cor('#5a6aa8'); [ret(im, 0, y, FW, 3, '#4c5a94') for y in range(352, FH, 22)]; elp(im, 150, 462, 170, 44, '#7a4a9a'); elp(im, 150, 462, 158, 38, '#a06ac0')
    for x, y, c, n in ((26, 446, '#3a8ae8', 3), (74, 472, '#ffd02a', 2), (228, 470, '#3ab85a', 3), (118, 482, '#e8404a', 2), (262, 440, '#ff8a2a', 2)): bloco(im, x, y, n * 11, 14, c, n)
    return im
BG = _quarto()
def objeto(im, te): bloco(im, PX - 24, CHAO - 14, 48, 22, '#e8303a', 3)
def extra(im, te):
    if .3 < te < 2.4: [colar(im, ESTR[k % 2], PX + 80 * cos(te * 4 + k * 1.57), 250 + 16 * sen(te * 4 + k * 1.57)) for k in range(4)]
cena = cena_pe(BG, P, PX, CHAO, 20, objeto, 5, (52, 34), False, extra)
CAM_FORA = cam_pe(PX, CHAO); ALVO = (PX, CHAO - 98); BATE = (.3, 8); GRITO = (.34, 1.05, 'AAAI!', 186, 170, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(571, casca=24, epi=66, derme=96, gord=84, fundo='osso', suor=(), vaso=134, nervo=0); NX = (45, 85, 125, 165, 205, 245, 285)
def _bl():
    im, al = vazio(230, 300); ret(im, 0, 0, 230, 236, '#e8303a'); ret(im, 0, 0, 14, 236, '#ff8a8a'); ret(im, 210, 0, 20, 236, '#a01424'); cv2.rectangle(im, (0, -4), (229, 236), cor('#4a0610').tolist(), 3)
    for x in (18, 128): ret(im, x, 236, 84, 62, '#e8303a'); ret(im, x, 236, 10, 62, '#ff8a8a'); ret(im, x + 72, 236, 12, 62, '#a01424'); cv2.rectangle(im, (x, 236), (x + 84, 297), cor('#4a0610').tolist(), 3)
    return pronto(im, al)
def nervos(im, t, e): nervinhos(im, t, e['M'], NX, 292, lambda x, t: 3.6 < t < 10.6 - .02 * abs(x - 165) and (abs(x - 165) < 90 or t < 6.4), t > 15, 520)
def frente(im, t, e):
    if 7.7 < t < 10.4:                                                       # escuro com lanterna que acende no fim
        f = rampa(t, 7.7, 8.1) * (1 - rampa(t, 10.0, 10.4)); m = YY < e['topo'] - 2; im[m] = (im[m] * (1 - .75 * f)).astype(np.uint8); y = float(mistura(-120, 0, f)); luz = t > 9.1
        for k, (x, c) in enumerate(((56, '#3a8ae8'), (150, '#ffd02a'), (246, '#3ab85a'))): bloco(im, x - 34, e['topo'][x] - 50 + y * (1 + k), 68, 40, c if luz else '#1c2444', 2); [bol(im, x + s * 10, e['topo'][x] - 32 + y * (1 + k), 5, '#ffffff') or bol(im, x + s * 10, e['topo'][x] - 31 + y * (1 + k), 2, '#e02020') for s in (-1, 1)]
F = Pancada(T, _bl(), 108, 56, 3.4, False, .3, (125, 205), (11.0, 13.8), antes=nervos, frente=frente, seed=57, incha=10, volta=4.4, dor_=(99, 100), piora=1.1, sai=5.1, mac=5); mundo = F.mundo; CAM = CAM_P
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.6, '>', 'LUZ APAGADA'), (14.0, '>', 'SENTE E ESFRIE'), (17.0, '>>', 'MINUTOS'), (21.0, '>>', '1 HORA'), (99, '>>', 'DIA SEGUINTE')]
ETIQ = [(2.96, 3.7, 'QUINAS DURAS', 'NÃO AMASSAM NADA', 20, 404, lambda e, t: (165, e['topo'][165] - 30)), (4.1, 5.6, 'NERVOS', 'A SOLA TEM MILHARES', 20, 404, lambda e, t: (165, e['M'].y(165, 292))), (5.8, 7.6, 'SEU PESO', 'TODO EM CIMA DE DOIS PINOS', 10, 404, em(110, 10)), (11.5, 13.6, 'GELO COM PANO', 'ACALMA OS NERVOS', 20, 404, em(130, 12)), (14.3, 16.4, 'OLHE A SOLA', 'SE CORTOU, LAVE', 20, 404, em(150, 6)), (17.0, 19.2, 'MACRÓFAGOS', 'LIMPAM O ROXINHO', 20, 84, (174, 340)), (24.0, 25.85, 'TUDO EM PAZ', 'AGORA GUARDE AS PEÇAS', 20, 404, em(165, 10))]
AVISO = (8.0, 10.2, 'NÃO ANDE|NO ESCURO!'); CLARAO = [3.8]; TREME = [(3.8, 5.0, 8)]
MUSICA = dict(seed=157, tom=6, bpm=128)
SONS = som_p('toc', (.32, 'crac', .8), (3.9, 'alarme', .9), (5.4, 'alarme', .7), (7.8, 'swish', .7), (8.2, 'erro', .9), (9.1, 'tique', 1, .3), (11.3, 'toc', .6), (11.6, 'gelo', 1), (12.8, 'gelo', .8))
