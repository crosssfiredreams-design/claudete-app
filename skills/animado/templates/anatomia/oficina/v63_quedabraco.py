"""#63 Queda de braço: o úmero torce e parte em espiral, com o nervo do lado. Virada: NÃO TENTE ENDIREITAR! Certo: apoiar no corpo, 192, órtese."""
from treino import *

NOME, LESAO, DEPOIS = 'Queda de Braço', 'ÚMERO PARTIDO', 'MESES DEPOIS'
rng = np.random.default_rng(631)


def _bar():
    im = parede('#7a3a4a', '#6c3242', 300, None, rng, 50); [ret(im, 0, y, FW, 9, '#a86c3c', '#e8b070', '#3a1c0a') for y in (96, 176)]
    for k, x in enumerate(range(10, 296, 26)):
        for y in (96, 176): h = 34 + (k * 7 + y) % 18; c = ('#3a9a5a', '#e8a03a', '#d8e4f0', '#5a8ae0', '#e8506a')[(k + y) % 5]; ret(im, x, y - h, 14, h, c, '#ffffff', ESC); ret(im, x + 4, y - h - 11, 6, 11, c); ret(im, x, y - h // 2, 14, 9, '#fff0c8')
    ret(im, 96, 14, 108, 30, '#1c1428', '#ffd84a', '#ffd84a'); cv2.putText(im, 'ARENA', (106, 37), 0, .78, cor('#ff5a7a').tolist(), 2); im[300:] = cor('#4a2430'); mesa(im, 402, rng); return im
BG = _bar(); S0, E0, H0 = (-30, 222), (146, 398), (190, 206)
def pose(te):
    """ombro, meio, cotovelo, mão."""
    k = float(chaves(te, [(-4, 0), (.28, 0), (.36, 1.15), (.5, 1), (15, 1)])) if te > 0 else 0.; f = float(chaves(te, [(-4, 0), (-1.8, 0), (0, 1), (.3, 1.2), (.36, 3.4), (.7, 3), (15, 3)])) if te > -4.1 else 0
    z = 1.6 * sen(te * 60) * (-1.6 < te < .3); mm = np.array([58, 310.]) + [-20 * k, 40 * k]; return np.array(S0, float), mm, np.array(E0, float) + [-6 * k, -2 * k], np.array(H0, float) + [-13 * f + z, 7 * max(0, f - 1) + z]
def cena(te):
    im = BG.copy(); s, m, e, h = pose(te); d = treme(te, 4); h[0] += d; o = np.array([298, 402.])
    membro_f(im, [(*(o + [60, -20]), 40, *o, 30), (*o, 30, *(o * .55 + h * .45), 34), (*(o * .55 + h * .45), 34, *(h + [16, 14]), 22)], 'clara', 7)                              # adversário
    a = membro_f(im, [(*s, 44, *m, 37), (*m, 36, *e, 29), (*e, 29, *(e * .55 + h * .45), 33), (*(e * .55 + h * .45), 33, *(h + [-10, 14]), 22)], 'morena', 8); y, x = (m + e) / 2
    cz = volume(FW, FH, [(*s, 50, *m, 44), (*m, 44, *(m + (e - m) * .8), 34)], 3)[0]; 0 < te < 15 and pintura(im, a & cz & (np.hypot((FX_ - m[0] - 8) / 60., (FY_ - m[1] - 8) / 50.) < 1), '#ff2a3a', .42 * rampa(te, .3, .8)); roxo(im, a & cz, te, m[0] + 8, m[1] + 6, 46, 40)
    if 0 < te < 15 and te > .9: osso_x(im, a & cz, m + (s - m) * .72, m + (e - m) * .72, 11, 1, -3, 9, m)
    for k in range(4): membro_f(im, [(*(h + [-26 + k * 3, -24 + k * 13]), 9, *(h + [12 + k * 2, -28 + k * 13]), 9)], ('clara', 'clara', 'clara', 'clara')[k], 3)                       # dedos do adversário
    membro_f(im, [(*(h + [-8, 6]), 18, *(h + [-20, -22]), 11), (*(h + [-20, -22]), 11, *(h + [4, -38]), 9)], 'morena', 4); membro_f(im, [(*(h + [22, 8]), 18, *(h + [26, -20]), 11)], 'clara', 4)
    -1.6 < te < .3 and pintura(im, a & cz & (np.hypot((FX_ - m[0]) / 40., (FY_ - m[1]) / 40.) < 1), '#ff2a3a', .4 * rampa(te, -1.6, -.2))
    if -1.8 < te < .3: suor_f(im, te, [(20, 226), (100, 330), (170, 296), (262, 330)]); f = rampa(te, -1.6, -.2); [lin(im, (h[0] + 44 + k * 9, h[1] - 34 + k * 16), (h[0] + 70 + k * 6 + 6 * sen(te * 20), h[1] - 40 + k * 16), '#ffffff', 2) for k in range(4) if f > .3]
    impacto(im, te, .28, 44, 336, 62, 14); return im
CAM_FORA = [(-4, (120, 300, 1.7)), (-2.8, (124, 296, 1.5)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (100, 320, 1.6)), (2.4, (72, 330, 2.1))]
ALVO = (62, 340); BATE = (.3, 10); GRITO = (.34, 1.05, 'CREC!', 14, 150, '#ffe066'); MIRA = 74

# ------------------------------------------------------------ dentro: um osso só, partido em espiral, com o nervo abraçado nele
def torcao(im, t, e):
    if 2.9 < t < 3.66:
        for k in range(3): u = (t * 1.6 + k / 3.) % 1; x = 60 + 210 * u; cv2.ellipse(im, (int(x), int(e['yo'](x, 350))), (16, 66), 0, 200, 340, cor('#ffd84a').tolist(), 4); pol(im, [(x + 6, e['yo'](x, 350) - 34), (x + 24, e['yo'](x, 350) - 26), (x + 10, e['yo'](x, 350) - 8)], '#ffd84a')
    if 3.7 < t < 10.6: q = [(x, e['y'](x, 408 + 4 * sen(x / 24.)) - 16 * math.exp(-((x - 172) / 20.) ** 2)) for x in range(110, 236, 5)]; tubo(im, q, 8, '#7a2a10', '#ff9a3a' if int(t * 10) % 2 else '#ffe04a', '#ffffff'); dor_luz(im, t, 3.7, 10.4, 172, e['y'](172, 400) - 10, 18, 7)
    puxao(im, t, e)
M = Membro(632, sup=200, inf=506, ossos=((304, 392),), nervo=408, vaso=290, corte=.95, A=58, passo=26, vao=10, coag=(92, 100), depois=torcao, gesso=('ortese', 11.2, 23.0), dor_=(3.7, 10.6)); mundo = M.mundo
CAM = CAM_M; RELOGIO = rel('NO HOSPITAL', 'SEMANA 2', 'SEMANA 6', 'SEMANA 11', 'MÊS 4')
ETIQ = [(2.96, 3.6, 'FORÇA DE TORÇÃO', 'TORCE O OSSO COMO PANO', 10, 404, (130, 380)), (3.8, 5.2, 'ÚMERO', 'PARTIU EM ESPIRAL', 20, 84, lambda e, t: (165, e['yo'](165, 348))), (5.6, 7.5, 'NERVO RADIAL', 'PASSA COLADO NO OSSO', 20, 404, lambda e, t: (172, e['y'](172, 400) - 10)), (11.6, 12.6, 'ÓRTESE', 'APERTA E FIRMA', 20, 404, lambda e, t: (130, e['topo'][130] - 16))] + etq_cura(M, ('OSSO COLADO', 'APOSTE NO PAR OU ÍMPAR'))
AVISO = (8.0, 10.2, 'NÃO TENTE|ENDIREITAR!'); CLARAO = [3.66, 8.2]; TREME = [(3.64, 4.8, 8), (8.0, 9.8, 4)]
MUSICA = dict(seed=163, tom=-3, bpm=128)
SONS = som_osso('estica', (.32, 'impacto', .8), (4.6, 'choque', .8, 1.2), (7.5, 'swish', .8), (8.1, 'erro', 1), (8.4, 'crac', .7), (9.2, 'choque', .7, .8), (11.4, 'mola', .9), (11.9, 'toc', .9), (12.0, 'toc', .8))
