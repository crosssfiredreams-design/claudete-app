"""#67 Flexão: o punho cede com o peso do corpo e o rádio quebra na ponta. Virada: NÃO GIRE A MÃO! Certo: apoiar, gelo no pano, gesso."""
from treino import *

NOME, LESAO, DEPOIS = 'Flexão de Braço', 'RÁDIO', 'MESES DEPOIS'
rng = np.random.default_rng(671)


def _quadra():
    im = fundo(['#ff9a6a', '#ffb87a', '#ffd89a', '#ffeec0'], 300); bol(im, 232, 120, 34, '#fff4c8'); morro(im, 262, 14, 30, '#b06a8a', '#d890a0', 320)
    for x, w, h in ((0, 46, 90), (52, 34, 130), (92, 40, 74), (226, 36, 104), (266, 34, 140)): predio(im, x, 300 - h, w, h, '#7a4a7a', '#a86a90', '#ffe08a')
    ret(im, 0, 300, FW, 9, '#5a3a5a', '#ffd0a0'); im[309:] = cor('#3a8a8a'); salpico(im, 311, FH, ['#2f7878', '#4aa0a0', '#56b0ac'], 800, rng); pol(im, [(0, 372), (300, 356), (300, 470), (0, 490)], '#e85a7a', '#8a1c3a', 3); [lin(im, (0, 384 + k * 20), (300, 368 + k * 19), '#ff86a0', 2) for k in range(5)]; return im
BG = _quadra()
def cena(te):
    im = BG.copy(); u = float(chaves(te, [(-4, 0), (-2.2, 0), (-1.1, 1), (0, .12), (.28, 0), (15, 0)])) if te < .29 else 0; k = float(chaves(te, [(.28, 0), (.37, 1.15), (.5, 1), (15, 1)])) if te > 0 else 0; d = treme(te, 4)
    o = np.array([214 - 8 * k + d, 92 + 66 * u + 30 * k]); c = np.array([88 - 34 * u - 14 * k + d, 206 + 34 * u + 22 * k]); p = np.array([150 - 40 * k + d, 366 + 16 * k]); m = np.array([170, 408.]); sombra(im, 190, 426, 110, 11)
    b = membro_f(im, [(o[0] + 20, o[1] - 6, 74, 380, o[1] + 34, 86)], 'negra', 6); im[b] = 0; z = np.zeros((FH, FW), bool); carne(im, z, [(o[0] + 30, o[1] - 10, 76, 400, o[1] + 40, 88)], k=6, tons=['#7a5a04', '#c8a010', '#ffd03a', '#ffe88a', '#fff8d0'], borda='#4a3404')
    a = membro_f(im, [(*o, 46, *c, 32), (*c, 31, *(c * .5 + p * .5), 31), (*(c * .5 + p * .5), 31, *p, 19), (*p, 19, *m, 17)], 'negra', 8)
    b = np.zeros((FH, FW), bool); [carne(im, b, [(192 + q * 2, 408 + q * 5, 9, x, y, 7)], 'negra', 2) for q, (x, y) in enumerate(((272, 392), (286, 405), (282, 419), (262, 431)))]; carne(im, b, [(160, 412, 10, 128, 436, 8)], 'negra', 3); carne(im, b, [(m[0] - 2, m[1] + 1, 16, 198, 414, 15)], 'negra', 5); a |= b
    for x, y in ((272, 392), (286, 405), (282, 419), (262, 431)): elp(im, x + 2, y - 2, 4, 3, '#f7c3bf')
    if te > .3: q = np.hypot((FX_ - p[0]) / 50., (FY_ - p[1]) / 46.); pintura(im, a & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .7 * rampa(te, .3, .9))
    roxo(im, a, te, p[0], p[1], 34, 34)
    if 0 < te < 15 and te > .9: osso_x(im, a, p + (c - p) * .52, m + [10, 2], 9, 1, 5, 0, p)
    if -1.4 < te < .3: suor_f(im, te, [(c[0] + 34, c[1] - 30), (c[0] - 20, c[1] + 40), (o[0] - 50, o[1] - 10)]); seta(im, 232, 262 + 8 * abs(sen(te * 6)), 'b', '#ffe04a', .8)
    impacto(im, te, .28, 124, 378, 62, 14); return im
CAM_FORA = [(-4, (156, 350, 1.8)), (-2.8, (154, 340, 1.6)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (136, 350, 1.7)), (2.4, (126, 366, 2.3))]
ALVO = (122, 378); BATE = (.3, 9); GRITO = (.34, 1.05, 'CLEC!', 20, 236, '#ffffff'); MIRA = 70

# ------------------------------------------------------------ dentro: dois ossos, mas só o rádio parte, perto da mão
def antes(im, t, e):
    if 2.9 < t < 3.66:
        for k in range(2): u = (t * 1.8 + k / 2.) % 1; seta(im, 30 + 90 * u, e['yo'](60, 306), 'd', '#ffe04a', .7); seta(im, 300 - 90 * u, e['yo'](270, 306), 'e', '#ffe04a', .7)
def depois(im, t, e):
    if 7.4 < t < 10.2:                                                       # a mão girando: seta de volta
        f = rampa(t, 7.6, 8) * (1 - rampa(t, 9.8, 10.2)); w = sen((t - 7.9) * 11)
        if f > .1: cv2.ellipse(im, (165, 140), (74, 40), 0, 200 + 26 * w, 200 + 26 * w + 230 * f, cor('#4a0810').tolist(), 15); cv2.ellipse(im, (165, 140), (74, 40), 0, 200 + 26 * w, 200 + 26 * w + 230 * f, cor('#ff5a4a').tolist(), 9); g = math.radians(200 + 26 * w + 230 * f); x, y = 165 + 74 * cos(g), 140 + 40 * sen(g); pol(im, [(x + 18, y - 10), (x - 20, y - 8), (x - 2, y + 22)], '#ff5a4a', '#4a0810', 3)
    gelo(im, e['topo'], t, 10.4, 11.9, 165, 84); esfria(im, e['topo'], rampa(t, 10.8, 11.3) * (1 - rampa(t, 11.7, 12.6)), t)
M = Membro(672, sup=204, inf=508, ossos=((284, 340), (380, 420)), quebra=(0,), nervo=452, vaso=362, corte=-.35, A=44, passo=-20, vao=9, coag=(84, 74), antes=antes, depois=depois, gesso=('gesso', 12.0, 22.9), volta=(11.5, 12.4), esp_vaso=12, bojo=18); mundo = M.mundo
CAM = CAM_M; RELOGIO = rel('GELO E GESSO', 'SEMANA 1', 'SEMANA 3', 'SEMANA 6', 'MÊS 3')
ETIQ = [(2.96, 3.6, 'PESO DO CORPO', 'TODO EM CIMA DO PUNHO', 10, 404, (120, 312)), (3.8, 5.2, 'RÁDIO', 'PARTIU PERTO DA MÃO', 20, 84, lambda e, t: (165, e['yo'](165, 306))), (5.6, 7.4, 'ULNA', 'A VIZINHA AGUENTOU', 20, 404, lambda e, t: (190, e['y'](190, 400))), (10.7, 11.8, 'GELO NO PANO', 'E BRAÇO APOIADO', 20, 404, em(130, 12))] + etq_cura(M, ('PUNHO FORTE', 'AQUEÇA ANTES'))
ETIQ[4] = (12.9, 13.8, 'GESSO', 'O OSSO FICA PARADO', 20, 404, lambda e, t: (130, e['topo'][130] - 16))
AVISO = (8.0, 10.2, 'NÃO GIRE A MÃO!'); CLARAO = [3.66]; TREME = [(3.64, 4.8, 8), (8.0, 9.8, 3)]
MUSICA = dict(seed=167, tom=4, bpm=120)
SONS = som_osso('impacto', (4.8, 'bolhas', .6, 1.6), (7.7, 'swish', .8), (8.1, 'erro', 1), (8.5, 'crac', .6), (9.2, 'crac', .5), (10.8, 'gelo', 1), (11.4, 'gelo', .7), (12.1, 'mola', .9), (12.6, 'toc', .8))
