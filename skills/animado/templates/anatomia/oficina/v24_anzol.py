"""#24 Anzol no dedo: a fisga trava lá dentro. Virada: NÃO PUXE PRA TRÁS! Certo: anestesia, médico cobre a fisga e solta."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Anzol no Dedo', 'FISGADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(240)
BX, BY = 118, 326


def _lago():
    im = fundo(['#5ac0e8', '#84d0f0', '#b4e4f8', '#e4f6fc'], 210); nuvem(im, 90, 60, 18); nuvem(im, 238, 104, 14); cv2.circle(im, (236, 46), 18, cor('#ffe066').tolist(), -1); morro(im, 200, 14, 34, '#5aa07a', '#8ac8a0', 250, .5); morro(im, 216, 8, 20, '#3a8a5a', '#6cc07a', 250, 2.)
    im[226:] = cor('#2a8ac0')
    for k in range(60): x, y = int(rng.integers(0, FW)), int(rng.integers(230, 400)); cv2.line(im, (x, y), (x + 8 + k % 14, y), cor(('#5ab4e0', '#1c70a4', '#a4e0f8')[k % 3]).tolist(), 2)
    im[400:] = madeira(FW, 100, rng); ret(im, 0, 396, FW, 6, '#ffd9a0', None, '#5a3214'); [ret(im, x, 402, 3, 98, '#5a3214') for x in (64, 150, 236)]
    for x in (258,): ret(im, x, 330, 20, 120, '#a86c3c', '#e0a468', '#5a3214'); ret(im, x - 3, 326, 26, 10, '#dda468', '#ffd9a0', '#5a3214')
    return im
LAGO = _lago(); MAO = dedao('negra')


def _anzol(e, k=1.):
    """anzol com a ponta virada para baixo em (60, 300) e haste para a direita."""
    P = lambda *v: [(int(round(x * k)), int(round(y * k))) for x, y in v]; im, al = vazio(int(330 * k), int(310 * k)); q = [(60, 296), (60, 240), (60, 170)] + [(118 - 58 * cos(a), 170 - 62 * sen(a)) for a in np.linspace(.15, pi / 2, 12)] + [(170, 106), (250, 100)]
    z = e / k; tubo(im, [(x * k, y * k) for x, y in q], e, '#1c2236', '#aeb9cf', '#ffffff'); cv2.fillPoly(im, [np.array(P((60 - z / 2, 270), (60 + z / 2, 270), (60, 308)), np.int32)], cor('#c8d2e6').tolist()); cv2.fillPoly(im, [np.array(P((62, 296), (60 + z * 1.5, 252), (62, 262)), np.int32)], cor('#dfe8f6').tolist()); cv2.polylines(im, [np.array(P((62, 298), (60 + z * 1.5, 252), (62, 262)), np.int32)], False, cor('#1c2236').tolist(), 2)
    cv2.ellipse(im, P((262, 99))[0], (int(13 * k) + 1, int(10 * k) + 1), 0, 0, 360, cor('#1c2236').tolist(), e // 2 + 2); cv2.ellipse(im, P((262, 99))[0], (int(13 * k) + 1, int(10 * k) + 1), 0, 0, 360, cor('#aeb9cf').tolist(), max(2, e // 2 - 1)); al |= im.any(2); return im, al
AN = _anzol(17); AF = _anzol(10, .5)                                            # ponta em (30, 153)


def ay(te):
    if te < 0: return float(chaves(te, [(-4, -150), (-2.0, -150), (-.9, 266), (-.5, 260), (0, 284)]))
    return float(chaves(te, [(0, 284), (.3, 338), (.42, 334), (.6, 340)]))


def cena(te):
    im = LAGO.copy(); d = treme(te, 4); s = ((FX_ - 90) / 130.) ** 2 + ((FY_ - 420) / 9.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8); m = ferir(MAO, te, BX, BY + 8, r=6, desce=50, halo=36, n=3, marca='#a05a4a'); por(im, m, d, 0); y = ay(te)
    if y > -100 and te < 15 and not te < -3:
        s = AF
        if te > .28: a = AF[1].copy(); a[153 - 16:] = False; s = AF[0], a
        por(im, s, BX - 30 + d, y - 153); x1, y1 = BX - 30 + d + 137, y - 153 + 48; pts = np.array([(x1 + (255 - x1) * u + 0, y1 + (-20 - y1) * u + 26 * sen(u * pi) * (te < .3)) for u in np.linspace(0, 1, 12)], np.int32); cv2.polylines(im, [pts], False, (255, 255, 255), 2)
    if -.3 < te < .28: [cv2.line(im, (BX - 28 + k * 11, int(y) - 170 - (k * 17) % 24), (BX - 28 + k * 11, int(y) - 134), (255, 255, 255), 2) for k in range(5)]
    gotas(im, te, BX, 390, 424, 1.0, 4); impacto(im, te, .28, BX, BY, 50, 12); return im


CAM_FORA = [(-4, (BX + 14, BY + 14, 2.0)), (-2.8, (BX + 14, BY + 14, 1.8)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (BX + 8, BY + 8, 1.8)), (2.4, (BX, BY + 8, 2.4))]
ALVO = (BX, BY + 12); BATE = (.3, 6); GRITO = (.34, 1.05, 'FISGOU!', 20, 196, '#e0202a'); MIRA = 58

# ------------------------------------------------------------ dentro
T = Tecido(241, casca=17, epi=60, derme=106, gord=80, fundo='musculo', suor=(20, 312), vaso=128, nervo=160); XC = 150; FIM = 404


def frente(im, t, e):
    if 11.9 < t < 13.7:                                                      # capa oca cobre a fisga
        y = float(chaves(t, [(11.9, -330), (12.5, 0), (12.8, 0), (13.6, -430)])); x = XC + 13; m = (np.abs(XX - x) < 9) & (YY < FIM - 26 + y); im[m] = cor('#5ac0e0'); im[m & (XX < x - 3)] = cor('#c4f2ff'); im[m & (np.abs(XX - x) > 7)] = cor('#0f4a64')


def depois(im, t, e):
    if 7.2 < t < 9.0: lascas(im, t, 7.7, 30, XC + 8, 340, VERM, 1, .7, larg=16, seed=8); lascas(im, t, 8.3, 30, XC + 8, 340, VERM, 1, .7, larg=16, seed=9)
    seringa(im, t, 9.5, 11.7, 236, T.ny(236) - 14)
    if 10.1 < t < 14.4:                                                      # anestesia apaga o nervo
        f = rampa(t, 10.2, 11.2) * (1 - rampa(t, 13.6, 14.4)); q = np.hypot((XX - 210) / (110. * f + 1), (YY - 400) / (62. * f + 1)); pintura(im, (q < 1) & (YY > e['topo']), '#6ad8ff', np.clip(1 - q, 0, 1) * .7 * f)
        for k in range(18): g = k * 2.4; r = (20 + (k * 29) % 80) * f; cv2.circle(im, (int(210 + r * cos(g)), int(398 + r * .55 * sen(g))), 3, cor('#ffe85a').tolist(), -1)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.98, 280), (4.1, 330), (4.7, FIM - 6), (7.4, FIM - 6), (7.7, FIM - 34), (8.0, FIM - 14), (8.3, FIM - 38), (8.8, FIM - 10), (12.8, FIM - 10), (13.6, -60)], FIM, xs=(XC,), larg=15, boca=1.4, bico=70, obj=AN, pega=(60, 306), some=13.7, estica=40, nivel=[(4.8, 400), (6.4, 300), (7.6, 262), (8.4, 246), (9, 242)], jorro=[(7.6, 0), (8.6, 30), (10, 30), (13.2, 24), (13.8, 0)],
           cav=[(7.4, 1), (8.4, 1.5), (30, 1.5)], frente=frente, depois=depois, incha=13, dor_=(4.1, 10.8)); mundo = F.mundo
CAM = camera_ferida(FIM, 1.3, 165)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.0, '>>', 'SEGUNDOS'), (9.4, '>', 'CÂMERA LENTA'), (11.8, '>', 'NO POSTO'), (13.9, '>', 'SEM DOR')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'ANZOL', 'FEITO PRA ENTRAR', 20, 404, lambda e, t: (150, e['tip'] - 20)), (4.8, 6.7, 'FISGA', 'ABRE E TRAVA LÁ DENTRO', 20, 84, lambda e, t: (168, e['tip'] - 44)), (10.0, 11.7, 'ANESTESIA', 'DESLIGA O NERVO', 20, 84, (210, 398)), (12.1, 13.2, 'CAPINHA', 'COBRE A FISGA E SOLTA', 20, 404, (164, 330))] + cura_etiq(FIM, ('DEDO FECHADO', 'PRONTO PRA PESCAR'), x=150)
AVISO = (7.1, 9.2, 'NÃO PUXE|PRA TRÁS!'); CLARAO = [4.05]; TREME = [(4.05, 4.7, 3), (7.5, 8.8, 3)]
MUSICA = dict(seed=124, tom=5, bpm=112)
SONS = [(0, 'swish', .9, .3), (.3, 'crava', 1), (.36, 'estica', .8, .4), (.5, 'ai', 1), (3.0, 'metal', .6), (3.5, 'estica', 1, .5), (4.05, 'crava', 1), (4.7, 'mola', .7), (5.4, 'bolhas', .7, 1.2), (7.4, 'estica', 1, .4), (7.7, 'rasga', 1, .4), (7.8, 'erro', 1), (8.3, 'rasga', 1, .4), (10.0, 'crava', .5), (10.3, 'gelo', .8), (12.4, 'toc', .8), (12.9, 'sobe', .9)] + CURA_SOM + [(28.2, 'swish', .8, .8)]
