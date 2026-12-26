"""#72 Levantamento com a coluna torta: a vértebra amassa na frente. Virada: NÃO LEVANTE A PESSOA! Certo: deitada e parada, 192, colete."""
from treino import *

NOME, LESAO, DEPOIS = 'Peso com a Coluna Torta', 'VÉRTEBRA', 'MESES DEPOIS'
rng = np.random.default_rng(721); BG = academia(rng, 372, ('#6a3a5a', '#603452'), '#2c2c3a'); CH = 452


def costas(k, a):
    """linha das costas (ombro -> quadril): a = arco torto, k = estalo."""
    P = np.array([(52, 214), (112, 196 - 26 * a), (176, 206 - 40 * a - 26 * k), (240, 268 - 10 * k)], float); return np.array([(1 - u) ** 3 * P[0] + 3 * (1 - u) ** 2 * u * P[1] + 3 * (1 - u) * u * u * P[2] + u ** 3 * P[3] for u in np.linspace(0, 1, 12)])
def cena(te):
    im = BG.copy(); a = float(chaves(te, [(-4, .1), (-2.4, .1), (-1.2, .7), (0, 1.1), (.3, 1.25), (15, 1.1)])) if te < 15 else 0; k = float(chaves(te, [(.28, 0), (.36, 1.2), (.5, 1), (15, 1)])) if te > 0 else 0.; s = float(chaves(te, [(-4, 0), (-1.6, 0), (0, 40), (.3, 52), (.6, 0), (15, 0)])); d = treme(te, 4); z = 1.5 * sen(te * 58) * (-1.5 < te < .3)
    L = costas(k, a) + [d, -s * .35]; by = CH - 58 - s; sombra(im, 70, CH + 4, 80, 8)
    membro_f(im, [(236, 296, 60, 262, 400, 48), (262, 400, 46, 240, 560, 38)], 'morena', 8); c = np.zeros((FH, FW), bool); carne(im, c, [(238, 292 - s * .3, 70, 262, 376, 56)], k=8, tons=['#1c1c28', '#34344c', '#565678', '#8c8cb0'], borda='#08080e')
    t = membro_f(im, [(*(L[i] + [4, 44]), 48 - (i > 7) * 4, *(L[i + 1] + [4, 44]), 48 - (i > 7) * 4) for i in range(0, 11, 2)] + [(*(L[-1] + [4, 44]), 46, 236, 300 - s * .3, 52)], 'morena', 10); c = np.zeros((FH, FW), bool); carne(im, c, [(244, 318 - s * .3, 62, 262, 380, 56)], k=8, tons=['#1c1c28', '#34344c', '#565678', '#8c8cb0'], borda='#08080e')
    o = L[0] + [6, 36]; membro_f(im, [(*o, 36, o[0] + 10, (o[1] + by) / 2, 25), (o[0] + 10, (o[1] + by) / 2, 25, 72, by + z, 18)], 'morena', 7); anilha(im, 72 + z, by + z, 56, ('#c81e30', '#ff6a60', '#6a0a14'), '50'); membro_f(im, [(66, by + z - 4, 13, 80, by + z + 2, 12)], 'morena', 3)
    m = (L[7] + L[8]) / 2 + [0, 22]; f = rampa(te, .3, .8) if te > 0 else .55 * rampa(te, -1.6, 0) if te > -2 else 0
    if f > 0: q = np.hypot((FX_ - m[0]) / 50., (FY_ - m[1] - 6) / 40.); pintura(im, t & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .75 * f)
    if 0 < te < 15 and te > .9:
        v = rampa(te, .9, 1.3); q = np.min([np.hypot(FX_ - p[0] - 2, FY_ - p[1] - 20) for p in L[3:]], 0); w = t & (q < 25 * v); pintura(im, w, '#0d2a5a', .72); G = im.copy()
        for i in range(3, 11):
            p = (L[i] + L[i + 1]) / 2 + [2, 20]; u = (L[i + 1] - L[i]) / np.hypot(*(L[i + 1] - L[i])); n = np.array([-u[1], u[0]]); r = i == 7; pol(G, [p - u * 8 - n * 11, p + u * 8 - n * 11, p + u * (3 if r else 8) + n * 12, p - u * (3 if r else 8) + n * 12], '#ff6a6a' if r else '#dff4ff', '#ffffff' if r else '#7ab8e0', 2)
        im[w] = G[w]; b = w & (cv2.erode(w.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#7df3ff')
    if -1.6 < te < .3: suor_f(im, te, [(40, 250), (120, 214), (190, 220)]); seta(im, 72, 176 - 8 * abs(sen(te * 6)), 'c', '#ffe04a', .7)
    te > .3 and .32 < te < .6 and [lin(im, (10 + k * 22, CH - 4), (4 + k * 22, CH - 18), '#c8c8d8', 3) for k in range(6)]; impacto(im, te, .28, *m, 66, 15); return im
CAM_FORA = [(-4, (170, 260, 1.6)), (-2.8, (170, 260, 1.4)), (-1.6, (150, 270, 1.0)), (.9, (150, 270, 1.0)), (1.6, (180, 224, 1.7)), (2.4, (196, 216, 2.3))]
ALVO = (198, 216); BATE = (.3, 10); GRITO = (.34, 1.05, 'CREC!', 130, 96, '#ffe066'); MIRA = 66

# ------------------------------------------------------------ dentro: coluna de lado; frente à esquerda, medula e pele à direita
VT, VB = 316, 392                                                             # vértebra que amassa
def _col():
    r = rng; im = AR.copy(); im[:] = t_musculo(W, H, r)[...]; o, e = t_osso(W, H, r), t_esponja(W, H, r); cel, der = np.rot90(t_celulas(H, W, r)), np.rot90(t_derme(H, W, r)); g = np.rot90(t_gordura(H, W, r, 15))
    im[:, 198:236] = cor('#c8e4f4'); im[:, 198:200] = cor('#5a4a70'); im[:, 234:236] = cor('#5a4a70'); m = (XX > 206) & (XX < 228); im[m] = cor('#f0c93a'); [im.__setitem__(m & (np.abs(XX - x - 2 * np.sin(YY / 17.)) < 1), cor('#fff2a0')) for x in (211, 217, 223)]; im[(np.abs(XX - 206) < 1.2) | (np.abs(XX - 228) < 1.2)] = cor('#7a5a10')
    M_ = np.zeros((H, W), bool); P = 100
    for k in range(-3, 4):
        y = VT + k * P; q = [(58, y), (70, y + 6), (184, y + 6), (196, y), (190, y + 38), (196, y + 76), (184, y + 70), (70, y + 70), (58, y + 76), (66, y + 38)]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(q, np.int32)], 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); m = m > 0; im[m] = e[m]; im[m & (d < 9)] = o[m & (d < 9)]; im[m & (d < 2)] = cor('#7a5238'); M_ |= m
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([(236, y + 8), (262, y + 14), (296, y + 44), (290, y + 62), (256, y + 50), (236, y + 44)], np.int32)], 1); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); m = m > 0; im[m] = o[m]; im[m & (d < 2)] = cor('#7a5238')
        y += 76; q = (np.abs(XX - 127) / 70.) ** 6 + (np.abs(YY - y - 12) / 15.) ** 4; m = (q < 1) & ~M_; im[m] = cor('#5a9ab8'); im[m & ((XX + YY * 2) % 9 < 3)] = cor('#8accdc'); m = np.hypot((XX - 127) / 38., (YY - y - 12) / 9.) < 1; im[m] = cor('#c8f4f0'); im[m & (YY < y + 9)] = cor('#ffffff')
    for x0, x1, t in ((302, 309, g), (309, 326, cel)): im[:, x0:x1] = t[:H, x0:x1]
    im[:, 301:303] = cor('#8d3f63'); im[:, 326:] = cor('#ffe3b0'); return im
B0 = _col(); PX = np.clip((205 - X) / 150., 0, 1) ** .8; CEL = monte(rng, 56, 214, 300, 420, 7.8, 6.4); RCH = [([(62, 350), (84, 344), (104, 356), (126, 346), (150, 354)], 0), ([(84, 344), (92, 326), (90, 318)], .3), ([(104, 356), (112, 374), (108, 390)], .4), ([(126, 346), (136, 330)], .55), ([(150, 354), (168, 346), (186, 352)], .7)]
def mundo(t):
    k = float(chaves(t, [(3.1, 0), (3.6, .22), (3.76, 1.1), (4.2, 1), (7.9, 1), (10.4, 1), (12, .75), (17, .7), (22, .2), (24, .14)])) if t < 25.9 else .14; mex = rampa(t, 7.9, 8.2) * (1 - rampa(t, 9.7, 10.)); k += .22 * mex * (.5 + .5 * sen((t - 7.9) * 11)); c = 40 * k * PX + 2 * k
    M = Mapa(B0, [0, 1, VT + 4, VB - 4, 698], [-2 + c * 0, 1 + c, VT + 4 + c, VB - 4, 698]); im = M.im; topo_ = 1 + c; im[(YY < topo_)] = B0[np.clip(YY + 100 - np.round(c).astype(int), 0, H - 1), XX][YY < topo_]; e = dict(M=M, y=M.y, topo=np.full(W, 60.))
    roto = 3.66 < t; cura = rampa(t, 17, 21.6); m = (YY > VT + 4 + c) & (YY < VB - 4) & (XX > 62) & (XX < 194)
    fr = 12 * rampa(t, 3.7, 4.0) * (1 - rampa(t, 18, 22)) + 7 * mex * abs(sen((t - 7.9) * 11))                                  # lasca empurra a medula
    if fr > .5: tubo(im, [(217 + fr * .8 * math.exp(-((y - 356) / 26.) ** 2), y) for y in range(292, 424, 4)], 20, '#7a5a10', '#f0c93a' if int(t * 10) % 2 or t > 11 else '#ff8a4a', '#fff2a0'); pol(im, [(190, 336), (200 + fr, 350), (198 + fr, 362), (190, 378)], '#fbf3dd', '#7a5238', 2)
    if roto and cura < 1:
        g = rampa(t, 3.8, 6.4) * (1 - rampa(t, 14, 16.4)); n = m & (np.hypot((XX - 100) / 74., (YY - 360) / 40.) + (NG - .5) * .8 < g * 1.05); g > .05 and encher(im, t, n, CEL, HEM if t < 12.6 else HEM_SECA, 1, 1 - rampa(t, 12, 13), '#7a0c26' if t < 12.6 else '#5a1420'); mole = rampa(t, 14.6, 16.6)
        if mole > 0: tx = CART if t < 17.6 else CALO; q = m & (np.hypot((XX - 104) / 78., (YY - 360) / 42.) + (NG - .5) * .5 < mole * (1 - .0 * cura)); q &= (XX - 60) / 140. + (NG - .5) * .4 > cura * 1.25 - .2; im[q] = tx[q]
        for q, f in RCH:
            if rampa(t, 3.66, 3.9) > f * .9 and t < 17.5 + f * 3: z = np.array([(x, M.y(x, y)) for x, y in q], np.int32); cv2.polylines(im, [z], False, cor('#8a5a40').tolist(), 8); cv2.polylines(im, [z], False, cor('#3a0814').tolist(), 4)
    if 3.0 < t < 3.7 or 7.9 < t < 10: [seta(im, x, 246 + c[x] + 10 * abs(sen(t * 7)), 'b', '#ffe04a' if t < 5 else '#ff5a4a', 1.) for x in (90, 164)]
    lascas(im, t, 3.68, 46, 100, 350, ('#fff8e4', '#e2354a', '#dcc9a2'), 1.1, .9, larg=40); dor_luz(im, t, 3.8, 10.4, 96, 356, 40, 10)
    if 3.8 < t < 10.6:
        for q in range(5): y = 356 + ((t * 170 + q * 70) % 340); y < 696 and (bol(im, 217, y, 7, '#ff5a5a'), bol(im, 217, y, 4, '#ffffff'))
    for q in range(5): ator(im, t, MAC, [(13.0 + q * .12, (20, 330 + q * 14)), (14.2, (80 + q * 22, 346 + (q % 2) * 22)), (15.6, (96 + q * 16, 356)), (16.6, (20, 330 + q * 14))], 6, q)
    for q in range(7): ator(im, t, OSTEO, [(17.0 + q * .1, (20, 320 + q * 12)), (18.2, (76 + q * 17, 342 + (q % 3) * 16)), (21.6, (84 + q * 16, 350 + (q % 2) * 16)), (22.6, (20, 330 + q * 10))], 7, q)
    f = rampa(t, 11.2, 11.9) * (1 - rampa(t, 22.4, 23.1))
    if f > 0:                                                                # colete dos dois lados
        for x0, s in ((330 - 64 * f, 1), (48 * f - 34, -1)): q = (XX >= x0) & (XX < x0 + 34 + 30 * (s > 0)); im[q] = cor('#dce8fa'); im[q & ((XX - x0) > 7) & ((XX - x0) < 27)] = cor('#f8fbff'); im[q & ((np.abs(XX - x0) < 2) | (np.abs(XX - x0 - 33) < 2))] = cor('#2a3a6a'); im[q & (YY % 74 < 18)] = cor('#4a8af0'); im[q & ((YY % 74 == 0) | (YY % 74 == 18))] = cor('#1c3a68')
    e['c'] = c; return im, e
CAM = [(2.2, (165, 350, 1.1)), (3.0, (165, 340, 1.0)), (3.7, (160, 350, 1.1)), (4.6, (135, 356, 1.5)), (6.2, (150, 356, 1.4)), (7.4, (165, 330, 1.0)), (10.4, (165, 330, 1.0)), (12.4, (165, 340, 1.0)), (13.8, (140, 352, 1.45)), (20.4, (140, 352, 1.4)), (22.6, (165, 346, 1.1)), (24.4, (165, 340, 1.0)), (26.2, (165, 340, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.4, '>', 'O ERRO'), (12.6, '>', 'LIGUE 192'), (14.4, '>>', 'DIA 3'), (17.0, '>>', 'SEMANA 2'), (20.2, '>>', 'SEMANA 6'), (22.6, '>>', 'SEMANA 10'), (99, '>>', 'MÊS 3')]
ETIQ = [(2.96, 3.6, 'VÉRTEBRA', 'SEGURA O CORPO TODO', 20, 404, (127, 354)), (3.9, 5.3, 'AMASSOU', 'O PESO FOI TODO PRA FRENTE', 8, 84, lambda e, t: (96, 356)), (5.7, 7.5, 'MEDULA', 'O FIO QUE COMANDA AS PERNAS', 8, 84, (222, 350)), (11.0, 12.6, 'DEITADA E PARADA', 'E COLETE NO HOSPITAL', 20, 404, (288, 372)), (13.2, 14.6, 'FAXINEIROS', 'COMEM O QUE QUEBROU', 20, 84, (110, 356)), (15.2, 17.0, 'CALO MOLE', 'PREENCHE O AMASSADO', 20, 84, (104, 360)), (17.9, 20.2, 'OSTEOBLASTOS', 'FABRICAM OSSO NOVO', 20, 84, (110, 356)), (24.0, 25.85, 'OSSO CURADO', 'UM TIQUINHO MAIS BAIXO', 20, 404, (100, 350))]
AVISO = (8.1, 10.3, 'NÃO LEVANTE|A PESSOA!'); CLARAO = [3.68]; TREME = [(3.64, 4.8, 9), (8.0, 9.8, 4)]
MUSICA = dict(seed=172, tom=-5, bpm=112)
SONS = [(0, 'estica', .8, .3), (.3, 'crac', 1.2), (.31, 'impacto', .9), (.5, 'ai', 1), (.6, 'metal', .9), (3.0, 'estica', 1, .6), (3.66, 'crac', 1.3), (3.68, 'impacto', 1.1), (4.0, 'choque', .8, 1), (4.6, 'bolhas', .9, 1.8), (8.0, 'swish', .7), (8.2, 'erro', 1), (8.6, 'choque', .8, .8), (9.3, 'crac', .6), (11.3, 'mola', .9), (12.0, 'toc', .8), (13.8, 'nhac', 1), (14.6, 'nhac', .9), (15.2, 'cresce', 1, 1.6), (17.6, 'tique', 1, 1.4), (18.8, 'cresce', 1, 2), (22.5, 'swish', .7), (23.2, 'sobe', .9), (24.1, 'pronto', 1), (28.4, 'metal', .5), (29.2, 'estica', .8, .6)]
