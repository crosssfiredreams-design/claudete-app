"""#31 Torção no tornozelo: o ligamento estica, rasga e sangra. Virada: NÃO FORCE O PÉ! Certo: gelo, faixa, pé pra cima, volta aos poucos."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Torção no Tornozelo', 'TORÇÃO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(310)
CHAO = 408


def _calcada():
    im = fundo(['#ffd070', '#ffdc88', '#ffe8a8', '#fff2c8'], 290); [predio(im, x, y, w, 300 - y, c, c2, j) for x, y, w, c, c2, j in ((150, 90, 50, '#4ab0a0', '#8ae0cc', '#fff4c0'), (204, 130, 44, '#e8785a', '#ffb090', '#fff4c0'), (252, 66, 60, '#5a80c8', '#98b8f0', '#fff4c0'))]
    ret(im, 0, 286, FW, 10, '#c8b48a'); im[296:] = cor('#d8ccc0'); [ret(im, 0, y, FW, 3, '#b4a698') for y in (330, 372)]; [cv2.line(im, (x, 296), (x - 40, CHAO + 8), cor('#b4a698').tolist(), 3) for x in range(20, 380, 66)]; im[CHAO + 8:] = cor('#5a5e70'); ret(im, 0, CHAO + 4, FW, 14, '#f4ecd8', '#ffffff', '#9a8c74'); salpico(im, CHAO + 22, FH, ['#6e7286', '#484c5a'], 500, rng); return im
CAL = _calcada(); PE = pe('negra', ('#c89a10', '#f0c42a', '#ffe06a', '#fff4b8'), '#4a3604', 90); FYP, FXP = np.mgrid[0:FH + 120, 0:FW]
def _pedra():
    im, al = vazio(80, 60); forma(im, al, [(4, 44), (14, 18), (38, 6), (62, 16), (76, 42), (60, 56), (18, 56)], ['#5a5048', '#8a7c6e', '#b8a896', '#dccfbc'], '#2a221c', 26); return im, al
PED = _pedra(); GIR = {a: girar(PE, a, 96, 330) for a in range(-24, 5, 4)}


def cena(te):
    im = CAL.copy(); ang = float(chaves(te, [(-4, 0), (0, 0), (.22, 0), (.36, -24), (.6, -18), (1.0, -8), (2.4, -4)])) if te > -3 else 0.; y = float(chaves(te, [(-4, 104), (-2.4, 104), (-1.2, 26), (0, 44), (.25, 80), (.4, 88), (1.0, 82)])); s = ((FX_ - 170) / 122.) ** 2 + ((FY_ - CHAO + 2) / 9.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8)
    p = GIR[int(round(ang / 4) * 4)]; p = p[0].copy(), p[1]; v = rampa(te, .4, 1.8) if te > 0 else 0
    if te > -2.3 or te < -10: por(im, PED, 196, CHAO - 50)
    if v > 0: q = np.hypot((FXP - 106) / 34., (FYP - 330) / 30.); pintura(p[0], p[1] & (q < 1), '#c08a68', np.clip(1 - q, 0, 1) * 1.1 * v); q = np.hypot((FXP - 112) / 54., (FYP - 338) / 46.); pintura(p[0], p[1] & (q < 1), '#d82a5a', np.clip(1.2 - q, 0, 1) * .7 * v); q = np.hypot((FXP - 118) / 40., (FYP - 354) / 22.); pintura(p[0], p[1] & (q < 1), '#4a1a6a', np.clip(1 - q, 0, 1) * .85 * v)
    por(im, p, treme(te, 3), y - 120)
    if .3 < te < 1.3: [cv2.line(im, (int(112 + 50 * cos(g)), int(y + 214 + 50 * sen(g))), (int(112 + 72 * cos(g)), int(y + 214 + 72 * sen(g))), cor('#ffffff').tolist(), 4) for g in (-2.6, -2.1, 2.6, 3.1)]
    impacto(im, te, .28, 232, CHAO - 44, 40, 12); return im


CAM_FORA = [(-4, (140, 316, 1.7)), (-2.8, (140, 312, 1.6)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (120, 300, 1.7)), (2.4, (112, 298, 2.2))]
ALVO = (112, 300); BATE = (.3, 7); GRITO = (.34, 1.05, 'CRAC!', 178, 190, '#ffffff'); MIRA = 76

# ------------------------------------------------------------ dentro: dois ossos e o ligamento no meio
XC = 165; Y1, Y2 = 262, 440; _o, _e = t_osso(W, H, rng), t_esponja(W, H, rng); RN = ruido(W, H, 9, 9, rng); CX = 10 * np.sin(X / 34.)
FUN = np.empty((H, W, 3), np.uint8); FUN[:] = cores('#7a1a3a', '#8e2446', '#a43256')[np.digitize(ruido(W, H, 22, 6, rng), [.42, .58])]
FI = [(18 + k * 9.6 + rng.uniform(-2, 2), rng.uniform(0, 6), rng.uniform(.25, .75), 30 < k * 9.6 < 190, rng.uniform(0, 1)) for k in range(31)]; SG = [(rng.uniform(40, 220), rng.uniform(290, 420), rng.uniform(0, 1), int(rng.integers(0, 6)), rng.uniform(0, 6)) for _ in range(230)]
PIC = [(rng.uniform(0, W), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(20)]


def abre(t): return float(chaves(t, [(3.1, 0), (3.9, 34), (4.3, 74), (5.4, 44), (7.6, 30), (8.2, 74), (8.7, 40), (9.1, 78), (9.8, 40), (11.4, 14), (13, 0)]))
def osso(im, b, cima):
    m = YY < b if cima else YY > b; d = (b - YY) if cima else (YY - b); im[m] = _o[m]; k = m & (d > 58 + 5 * np.sin(XX / 20.)); im[k] = _e[k]; im[m & (d < 15)] = cor('#a8dce8'); im[m & (d < 15) & (d > 10)] = cor('#7ab8cc'); im[m & (d < 4)] = cor('#e4fbff'); im[m & (d < 1.4)] = cor('#1c4a5a')


def mundo(t):
    ab = abre(t); y1 = Y1 - ab * .4 + CX; y2 = Y2 + ab * .6 - CX; im = FUN.copy(); roto = t > 4.15; cura = rampa(t, 16.4, 22.4); sang = rampa(t, 4.3, 7.4) * (1 - rampa(t, 15.6, 19))
    if sang > 0: pintura(im, (YY > y1) & (YY < y2) & (np.hypot((XX - 130) / 130., (YY - 350) / 90.) + (RN - .5) * .5 < sang), '#5a0a20', .7)
    osso(im, y1[None], True); osso(im, y2[None], False)
    for x, f, h, quebra, s in FI:                                            # fibras do ligamento
        a, b = y1[int(np.clip(x, 0, W - 1))] - 4, y2[int(np.clip(x, 0, W - 1))] + 4; folga = max(0, 1 - ab / 30.); on = lambda u: x + (5 * folga + .6) * sen(u * 19 + f); c = ('#8a6a3a', '#f0dcae', '#fffaf0') if s < .6 else ('#7a5a30', '#dcc48e', '#fff2d4')
        if not (quebra and roto) or cura > .98: tubo(im, [(on(u), a + (b - a) * u) for u in np.linspace(0, 1, 22)], 8, *c); continue
        r = min(1, (t - 4.15) / .35); g = (1 - cura) * r; y_ = h + 0.
        for l in (0, 1):                                                     # pontas soltas que encolhem
            fim = y_ - .17 * g if l == 0 else y_ + .17 * g; us = np.linspace(0, fim, 14) if l == 0 else np.linspace(1, fim, 14); q = [(on(u) + (12 * g * sen(i * .8 + f) * (i / 13) ** 2), a + (b - a) * u) for i, u in enumerate(us)]; tubo(im, q, 8, *c); xx, yy = q[-1]; cura < .9 and [cv2.line(im, (int(xx), int(yy)), (int(xx + d), int(yy + (9 if l == 0 else -9))), cor('#fff2d4').tolist(), 1) for d in (-6, -2, 3, 7)]
        if cura > 0 and t < 23.4: u0, u1 = y_ - .17, y_ + .17; k = min(1, cura * 1.4); [tubo(im, [(on(u) + d, a + (b - a) * u) for u in np.linspace(u0, u0 + (u1 - u0) * k, 7)], 3, '#8a4a5a', '#ffb8c0', None) for d in (-2, 2)]
    pal = HEM if t < 12.8 else HEM_ROXA if t < 16 else HEM_VERDE
    for x, y, f, s, g in SG: 4.3 + f * 3 < t < 15.4 + f * 3 and colar(im, pal[s], x + 4 * sen(t * 1.6 + g) - 30 * (1 - rampa(t, 4.3 + f * 3, 5.2 + f * 3)), y + 3 * cos(t * 1.5 + g))
    if 4.15 < t < 11.4:                                                      # dor nas fibras rompidas
        for k in range(7): g = k * .9 + t * 2; R = 26 + 10 * sen(t * 15 + k); x, y = 128 + 74 * cos(k * 2.1), 350 + 40 * sen(k * 1.7); f = 1 - rampa(t, 10.4, 11.4); f > .3 and int(t * 9 + k) % 2 and cv2.line(im, (int(x), int(y)), (int(x + 15 * cos(g)), int(y + 15 * sen(g))), cor('#ffe04a').tolist(), 3)
    for t0, s in ((4.15, 1), (8.2, 4), (9.1, 7)): lascas(im, t, t0, 46, 128, 350, ('#f0dcae', '#fffaf0', '#e2354a', '#8a1028'), 1.1, .8, larg=80, seed=s)
    if 10.1 < t < 13.4:                                                      # gelo dos dois lados
        f = rampa(t, 10.6, 11.6) * (1 - rampa(t, 12.9, 13.6)); pintura(im, YY > 0, '#8ad4ff', .34 * f); [colar_floco(im, x, 150 + u * 380 + 6 * sen(t * 2 + g), 6) for x, u, g in PIC if f > .3]
    if 13.0 < t < 17.4:                                                      # faixa enrolando
        n = 7 * rampa(t, 13.1, 14.6) * (1 - rampa(t, 16.7, 17.4))
        for k in range(7):
            w = min(1, max(0, n - k)); y = 236 + k * 36; L = int(W * w)
            if L > 4: q = np.array([(0, y + 14), (L, y + 14 - 22 * L / W), (L, y + 40 - 22 * L / W), (0, y + 40)], np.int32); b = im.copy(); cv2.fillPoly(b, [q], cor('#f0d0a8').tolist()); [cv2.line(b, (x, int(y + 16 - 22 * x / W)), (x, int(y + 38 - 22 * x / W)), cor('#d8b080').tolist(), 1) for x in range(3, L, 7)]; cv2.polylines(b, [q], True, cor('#7a5030').tolist(), 2); im[:] = cv2.addWeighted(b, .8, im, .2, 0)
    for k in range(6): x = 40 + k * 34; ator(im, t, MAC, [(14.6 + k * .1, (x, 700)), (16.2, (x + 8, 390 - (k % 3) * 34)), (18.0, (x - 10, 330 + (k % 3) * 34)), (19.6, (x + 6, 360)), (20.8, (x, 720))], 5, k)
    for k in range(9): x = 36 + k * 21; ator(im, t, FIBR, [(16.6 + k * .1, (x, 720)), (18.0 + k * .1, (x, 320 + (k * 29) % 70)), (20.4, (x + 6, 372 - (k * 23) % 60)), (22.6, (x, 340 + (k * 31) % 50)), (23.8, (x, 720))], 3, k)
    return im, dict(y1=y1, y2=y2)
def colar_floco(im, x, y, r): [cv2.line(im, (int(x - r * cos(g)), int(y - r * sen(g))), (int(x + r * cos(g)), int(y + r * sen(g))), cor('#f4fcff').tolist(), 2) for g in (0, 1.05, 2.1)]


CAM = [(2.2, (165, 350, 1.2)), (3.0, (165, 350, 1.0)), (3.9, (165, 350, 1.15)), (5.0, (140, 350, 1.4)), (7.0, (140, 350, 1.3)), (8.0, (165, 350, 1.0)), (10.0, (165, 350, 1.0)), (13.0, (165, 350, 1.05)), (15.4, (165, 350, 1.05)), (17.6, (140, 350, 1.3)), (21.0, (140, 350, 1.35)), (24.0, (165, 350, 1.05)), (26.2, (165, 350, 1.0))]
RELOGIO = [(5.4, '>', 'CÂMERA LENTA'), (7.6, '>>', 'SEGUNDOS'), (10.0, '>', 'TENTANDO ANDAR'), (12.9, '>', '20 MINUTOS'), (16.2, '>>', 'DIA 2'), (18.6, '>>', 'SEMANA 1'), (21.4, '>>', 'SEMANA 3'), (99, '>>', 'SEMANA 6')]
ETIQ = [(2.96, 4.0, 'LIGAMENTO', 'AMARRA OSSO COM OSSO', 20, 84, (165, 340)), (4.3, 5.8, 'FIBRAS ROMPIDAS', 'ESTICOU DEMAIS', 20, 84, (130, 350)), (6.0, 7.5, 'SANGUE', 'INCHA E FICA ROXO', 20, 84, (120, 380)), (10.6, 12.6, 'GELO NO PANO', 'E O PÉ PRA CIMA', 20, 84, (165, 330)), (13.6, 15.4, 'FAIXA', 'SEGURA SEM APERTAR', 20, 84, (150, 340)), (16.0, 17.6, 'INCHOU MUITO?', 'FAÇA UM RAIO-X', 20, 84, (150, 350)), (18.0, 19.6, 'FIBROBLASTOS', 'FAZEM FIBRA NOVA', 20, 84, (120, 340)), (20.0, 22.0, 'COLÁGENO', 'EMENDA AS PONTAS', 20, 84, (130, 350)), (23.6, 25.85, 'LIGAMENTO FIRME', 'VOLTE AOS POUCOS', 20, 84, (165, 350))]
AVISO = (7.9, 9.9, 'NÃO FORCE O PÉ!'); CLARAO = [4.15]; TREME = [(4.15, 5.0, 7), (8.1, 9.6, 5)]
MUSICA = dict(seed=131, tom=1, bpm=120)
SONS = [(0, 'cai', .8, .28), (.3, 'crac', 1.2), (.34, 'impacto', .7), (.5, 'ai', 1), (3.1, 'estica', 1, .9), (4.15, 'rasga', 1.2, .7), (4.2, 'crac', .9), (5.0, 'bolhas', .9, 2), (8.0, 'estica', .9, .4), (8.2, 'rasga', 1, .4), (8.4, 'erro', 1), (9.1, 'rasga', 1, .5), (10.4, 'toc', .8), (10.8, 'gelo', 1), (12.0, 'gelo', .8), (13.1, 'raspa', .7, 1.4), (14.7, 'pronto', .5), (16.6, 'nhac', .9), (17.4, 'nhac', .8), (18.4, 'fios', 1, 1.6), (20.0, 'cresce', 1, 2.8), (23.2, 'sobe', .9), (23.8, 'pronto', 1), (28.4, 'cai', .7, .6)]
