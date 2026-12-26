"""#11 Osso quebrado: a chuteira acerta a canela, o osso parte, vira coágulo, calo mole, calo duro e osso novo. Virada: NÃO MEXA!"""
from base import *

NOME, LESAO, DEPOIS = 'Osso Quebrado', 'FRATURA', 'MESES DEPOIS'
rng = np.random.default_rng(121)
OX, OY = 124, 268


# ------------------------------------------------------------ fora: campinho de futebol
def _campo():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 210, ['#3f9ae0', '#62b2ea', '#8ecbf2', '#c0e4f8']); nuvem(im, 60, 60, 17); nuvem(im, 236, 90, 13)
    for x in range(0, FW, 6):                                                # arquibancada
        for y in range(152, 226, 9): c = ['#e8694a', '#f2b33d', '#4aa3c7', '#e9e2cf', '#d9548a', '#7dbb5b'][int(rng.integers(0, 6))]; cv2.circle(im, (x + (y % 2) * 3, y), 3, cor(c).tolist(), -1); cv2.circle(im, (x + (y % 2) * 3, y - 4), 2, cor(['#5e2c22', '#a75c3c', '#eeb288'][int(rng.integers(0, 3))]).tolist(), -1)
    ret(im, 0, 224, FW, 26, '#f4f7ff', '#ffffff', '#9fb0d0')
    for x, w, c in ((8, 60, '#e8694a'), (80, 74, '#2f8a4a'), (166, 52, '#f2b33d'), (230, 64, '#4a6ae0')): ret(im, x, 229, w, 16, c)
    for y in range(250, FH): im[y] = cor('#4fae48' if int(math.sqrt(y - 250) * 1.1) % 2 else '#62c258')
    for _ in range(500): x, y = int(rng.integers(0, FW)), int(rng.integers(252, FH - 4)); im[y:y + 2 + (y - 250) // 70, x] = cor(['#3a8f3a', '#8ae070'][int(rng.integers(0, 2))])
    for x in (196, 280): ret(im, x, 176, 4, 78, '#ffffff', None, '#b0bcd0')
    ret(im, 196, 174, 88, 4, '#ffffff')
    for k in range(0, 84, 8): cv2.line(im, (200 + k, 178), (200 + k, 250), cor('#dfe8f6').tolist(), 1)
    for k in range(178, 250, 8): cv2.line(im, (200, k), (280, k), cor('#dfe8f6').tolist(), 1)
    im[410:418] = cor('#f4f7ff'); return im
CAMPO = _campo()


def _perna(meia):
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; carne(im, al, [(96, -60, 60, 104, 60, 50), (104, 60, 50, 92, 170, 46), (92, 170, 46, 100, 330, 32), (100, 330, 32, 102, 420, 30)], 'negra', 9, r); p = PELES['negra'][0]
    pintura(im, al & (np.hypot((FX_ - 106) / 26., (FY_ - 34) / 24.) < 1), p[3], .5); pintura(im, al & (np.hypot((FX_ - 100) / 15., (FY_ - 26) / 13.) < 1), p[3], .6); cv2.ellipse(im, (106, 36), (30, 27), 0, 20, 160, cor(p[1]).tolist(), 2); cv2.polylines(im, [np.array([(128, 100), (134, 190), (126, 290)], np.int32)], False, cor(p[3]).tolist(), 2)
    m, l, _ = volume(FW, FH, [(98, 322, 37, 102, 424, 34)], 5); m &= FY_ > 320 + 3 * np.sin(FX_ / 5.); pintar(im, m, l, ['#b8c4dc', '#dce4f2', '#ffffff'], [.35, .6], '#5a6684'); al |= m; b = m & (FY_ > 330) & (FY_ < 346) & (FY_ % 16 < 9); im[b] = cores('#a8202f', '#e8404a')[(l[b] > .5).astype(int)]
    forma(im, al, [(64, 420), (70, 404), (100, 412), (136, 404), (152, 424), (196, 444), (206, 462), (196, 470), (64, 470)], ['#0f2a5a', '#1a48a0', '#2f72dc', '#6aa8ff'], '#081633', 16)
    for x in range(74, 196, 24): ret(im, x, 468, 10, 9, '#ffd23f', '#fff2a0', '#a86a1a'); al[468:477, x:x + 10] = True
    for k in range(3): cv2.line(im, (112 + k * 13, 424 + k * 5), (126 + k * 13, 418 + k * 6), (255, 255, 255), 2)
    return im, al
PERNA = _perna(1)


def _chute():
    im, al = vazio(300, 200); carne(im, al, [(330, 24, 46, 196, 70, 32)], k=5, tons=['#7a1018', '#b81c2a', '#ea3a40', '#ff7a6a'], borda='#3a0608')
    for u in (.3, .42): x, y = mistura(196, 330, u), mistura(70, 24, u); cv2.line(im, (int(x - 12), int(y - 36)), (int(x + 12), int(y + 38)), (255, 246, 238), 5)
    forma(im, al, [(20, 96), (40, 66), (90, 52), (150, 40), (190, 34), (220, 60), (222, 96), (200, 122), (120, 126), (40, 124)], ['#1c1c28', '#34344a', '#565678', '#8c8cb0'], '#0a0a12', 24)
    for k in range(4): cv2.line(im, (92 + k * 18, 54 - k * 3), (100 + k * 18, 74 - k * 3), cor('#ffe066').tolist(), 3)
    cv2.polylines(im, [np.array([(126, 116), (150, 86), (190, 78)], np.int32)], False, cor('#ffe066').tolist(), 6)
    for x in (44, 76, 112, 156, 190): ret(im, x, 122, 12, 12, '#ffe066', '#fff8c0', '#b8862a'); al[122:134, x:x + 12] = True
    return im, al
CHUTE = girar(_chute(), 14, 150, 100)
def cx(te): return float(chaves(te, [(-4, 340), (-1.5, 340), (0, 150)])) if te < 0 else (150 - 34 * te / .3 if te < .3 else float(chaves(te, [(.3, 116), (.5, 126), (1.05, 340)])))


def cena(te):
    im = CAMPO.copy(); v = rampa(te, .4, 1.6) if te > 0 else 0; s = ((FX_ - 130) / 88.) ** 2 + ((FY_ - 476) / 8.) ** 2 < 1; im[s] = (im[s] * .66).astype(np.uint8); d, al = PERNA[0].copy(), PERNA[1]
    # bola voltando ao fundo
    if te > .3: x, y = 150 + 170 * (te - .3), 330 - 210 * (te - .3) + 160 * (te - .3) ** 2
    else: x, y = 176, 452 - abs(sen(te * 5)) * 4
    if x < 330 and (te > -2 or te < 0): cv2.circle(im, (int(x) + 44 * (te <= .3), int(y)), 17, cor('#1a1a28').tolist(), -1); cv2.circle(im, (int(x) + 44 * (te <= .3), int(y)), 15, (252, 252, 255), -1); [cv2.circle(im, (int(x + 44 * (te <= .3) + 9 * cos(te * 5 + k * 1.257)), int(y + 9 * sen(te * 5 + k * 1.257))), 3, (26, 26, 40), -1) for k in range(5)]
    if te > .3:                                                              # a canela entorta no meio
        f = 13 * rampa(te, .3, .36) * (1 - .55 * rampa(te, .5, 1.1)); off = np.round(-f * np.exp(-np.abs((np.arange(FH) - OY) / 62.) ** 1.3)).astype(int); xs = np.clip(FX_ - off[:, None], 0, FW - 1); d, al = d[FY_, xs], al[FY_, xs]
    if v > 0:
        q = np.hypot((FX_ - OX + 8) / 38, (FY_ - OY) / 50); pintura(d, al & (q < 1), '#c02a50', np.clip(1.2 - q, 0, 1) * .75 * v)
        if te > 1.0:                                                         # raio-x mostrando o osso partido
            a = rampa(te, 1.0, 1.6); m = al & (np.abs(FX_ - 100) < 46) & (np.abs(FY_ - OY) < 62 * a); pintura(d, m, '#0d2a5a', .72)
            for lado in (-1, 1): ox = 98 + (5 if lado > 0 else -4); b = m & (np.abs(FX_ - ox - (FY_ - OY) * .03) < 14) & ((FY_ - OY + 5 * np.sin(FX_ / 2.7)) * lado > 3); d[b] = cor('#dff4ff'); d[b & (np.abs(FX_ - ox) < 6)] = cor('#8fc8ee')
            b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); d[b] = cor('#7df3ff')
    por(im, (d, al), 0, 0); x = cx(te)
    if x < 335: por(im, CHUTE, x, 198)
    if -.6 < te < .28:
        for k in range(8): y = 226 + k * 14; a = int(x + 170 + (k * 47) % 60); cv2.line(im, (a, y), (a + 60, y - 12), (255, 255, 255), 2)
    impacto(im, te, .28, 136, OY + 4, 56, 14); return im


CAM_FORA = [(-4, (112, 268, 2.1)), (-2.8, (116, 268, 1.8)), (-1.6, (150, 250, 1.0)), (.75, (150, 250, 1.0)), (1.5, (110, 266, 1.8)), (2.4, (104, 268, 2.3))]
ALVO = (102, OY); BATE = (.3, 9); GRITO = (.34, 1.05, 'CREC!', 166, 130, '#ffe066'); MIRA = 74

# ------------------------------------------------------------ dentro: pele fina, músculo, osso inteiro com tutano
XC = 165; Y1, Y2, Y3, Y4 = 336, 376, 470, 510                               # osso duro / tutano / osso duro
def _mundo0():
    T = Tecido(81, sup=226, casca=6, epi=24, derme=60, gord=16, suor=(), vaso=0, nervo=0, alcas=False, papila=4); im = T.im; r = rng; m = YY >= 292; mu = t_musculo(W, H, r); im[m] = mu[m]; im[m & (YY < 294)] = cor('#e8ecf8')
    m = YY >= Y1 - 8; im[m] = cor('#e8b85a'); im[m & (YY < Y1 - 6)] = cor('#8a4a24'); o, e = t_osso(W, H, r), t_esponja(W, H, r); m = YY >= Y1; im[m] = o[m]; im[m & (YY < Y1 + 2)] = cor('#9c7a50'); q = Y2 + 5 * np.sin(X / 13); m = (YY >= q); im[m] = e[m]; im[m & (YY < q + 2)] = cor('#a88a5c'); q = Y3 + 5 * np.sin(X / 15 + 2); m = YY >= q; im[m] = o[m]; im[m & (YY < q + 2)] = cor('#a88a5c')
    m = YY >= Y4; im[m] = cor('#e8b85a'); im[m & (YY < Y4 + 2)] = cor('#8a4a24'); m = YY >= Y4 + 8; im[m] = mu[m]; im[m & (YY < Y4 + 10)] = cor('#5c1230')
    q = [(x, 424 + 7 * sen(x / 22)) for x in range(-6, W + 7, 4)]; tubo(im, q, 16, '#4a0a22', '#e0697e', None); tubo(im, q, 11, '#7a1230', '#7d1230', None); q = [(x, 314 + 4 * sen(x / 24)) for x in range(-6, W + 7, 4)]; tubo(im, q, 5, '#7a5a10', '#f0c93a', '#fff2a0'); return T, im
T, BASEO = _mundo0(); VT = lambda x: 424 + 7 * math.sin(x / 22); NY = lambda x: 314 + 4 * math.sin(x / 24)
RACHA = (6 * np.sin(np.arange(H) / 5.) + 4 * np.sin(np.arange(H) / 2.3 + 1) + 5 * np.sin(np.arange(H) / 13.)); D = np.abs(XX - XC - RACHA[:, None])
CEL = monte(rng, 70, 262, 300, 540, 8, 6.4); CART = t_celulas(W, H, rng, 13, 11); _g = CART.astype(int).mean(2); CART = cores('#1f5a78', '#3f93b0', '#7cc8d8', '#c0f0f0')[np.digitize(_g, [90, 140, 178])]
CALO = t_esponja(W, H, rng); _g = CALO.astype(int).mean(2); CALO = cores('#8a6a8a', '#c9a8a0', '#ecdcc4', '#fff6e4')[np.digitize(_g, [60, 130, 200])]; FIO = fios(rng, 20, 136, 200, 46)
CLAS = [estrela(16, 9, .84, '#6a1a3a', '#ffc0d8', '#e8709c', '#b8406c', '#5a1a6a', g) for g in np.linspace(0, .6, 6)]


def mundo(t):
    cr = rampa(t, 3.62, 3.8); ab = 9 * cr; dy = float(chaves(t, [(3.62, 0), (3.85, 22), (7.8, 18), (10.4, 18), (11.6, 0)])); mex = rampa(t, 7.9, 8.2) * (1 - rampa(t, 9.6, 9.9))
    dy += mex * 17 * sen((t - 7.9) * 11); ab += mex * 5 * cos((t - 7.9) * 11); ab = mistura(ab, 5, rampa(t, 10.4, 11.6)) if t > 10 else ab
    incha = float(chaves(t, [(4.2, 0), (7, 12), (9.8, 22), (12, 16), (16, 10), (22, 0)])); bat = 26 * rampa(t, 3.5, 3.65) * (1 - rampa(t, 3.8, 4.4)); topo = T.sup - incha * np.exp(-((X - XC) / 90.) ** 2) + bat * np.exp(-np.abs((X - XC) / 60.) ** 2.4)
    # pele e músculo esticam; o osso é rígido: lado direito desce, lado esquerdo sobe um pouco
    lado = np.where(XX > XC + RACHA[:, None], 1, -1); base_ = 292 + (topo - T.sup) * .5
    M = Mapa(BASEO, [T.sup, 292, Y1 - 8], [topo, base_, Y1 - 8.]); im = M.im
    des = dy * .5 * np.clip(1.25 - np.abs(XX - XC) / 260., .3, 1) * lado; ys = YY - des; ho = ab * .5 * lado * np.clip(1.2 - np.abs(XX - XC) / 200., 0, 1); xs = np.clip(XX - ho, 0, W - 1).astype(int); ys_ = np.clip(ys, 0, H - 1).astype(int); osso = (ys >= Y1 - 8) & (ys < Y4 + 8)
    im[~osso & (YY > Y1 - 20)] = cor('#7a1c3a'); m = ~osso & (YY > Y1 - 14); im[m & (YY < 420)] = BASEO[np.clip(YY - 34, 294, Y1 - 10), XX][m & (YY < 420)]; k = ~osso & (YY >= 420); im[k] = BASEO[np.clip(YY + 14, 0, H - 1), XX][k]; im[osso] = BASEO[ys_, xs][osso]
    fenda = osso & (D < ab * (1 + .3 * np.sin(YY / 3.))) if cr > 0 else np.zeros((H, W), bool); mole, duro, fim = rampa(t, 13.6, 16.0), rampa(t, 16.6, 19.6), rampa(t, 20.4, 24.4)
    # sangue nos vasos do tutano
    for k in range(30):
        x = (k * 11.6 + t * 40) % (W + 20) - 10
        if cr > 0 and fim < .8 and abs(x - XC) < ab + 12: continue
        i = int(np.clip(x, 0, W - 1)); colar(im, HEM[k % 6], x, VT(x) + des[int(VT(x)), i] + 2.5 * sen(k * 2.4))
    if cr > 0 and fim < 1:
        bojo = 1 + 26 * rampa(t, 4.0, 6.6) * (1 - fim) if t < 24.4 else 1; h = np.exp(-np.abs((X - XC) / 62.) ** 2.6)
        coag = (YY > Y1 - 8 - bojo * h - 4) & (YY < Y4 + 8 + bojo * h * .8) & ~osso & (h > .12)[None]; tudo = fenda | coag; q0 = rampa(t, 3.9, 6.2)
        sangue = tudo & (mole < 1 if True else tudo); encher(im, t, sangue, CEL, HEM if t < 11.8 else HEM_SECA, q0, 1 - rampa(t, 11.6, 12.6), '#7a0c26' if t < 12 else '#5a1420')
        if t < 5.8: pass
        cs = np.abs(XX - XC) / 70. + .18 * np.sin(YY / 7.)                    # os calos crescem das pontas para o centro
        m = tudo & (cs > 1.15 - 1.3 * mole) if mole < 1 else tudo; m &= mole > 0; im[m] = CART[m]
        m = tudo & (cs > 1.15 - 1.3 * duro) if duro < 1 else tudo; m &= duro > 0; im[m] = CALO[m]
        b = tudo & (cv2.erode(tudo.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0) & ~fenda; im[b] = cor('#3a0612' if t < 14 else '#2a5a70' if t < 18 else '#a88a5c')
        if t > 11.8 and mole < .9: rede(im, t, 11.9, FIO, np.full(W, Y1 - 20.), np.full(W, Y4 + 16.), 1.1, 14.2)
        if fim > 0: m = fenda & (cs > 1.1 - 1.25 * fim); im[m] = BASEO[m]
    pintura(im, (YY >= topo) & (YY < Y1 + 20), '#c01a4a', np.clip(1.1 - np.hypot((XX - XC) / 125., (YY - 300) / 80.), 0, 1) * .5 * rampa(t, 4.2, 6.5) * (1 - rampa(t, 14, 19)))
    if t < 10.6: dor(im, t, 3.7, 10.6, M, NY, XC, 175 if not mex else 260)
    lascas(im, t, 3.65, 60, XC, Y1 + 30, ('#fbf3dd', '#efe2c4', '#c41a38', '#dcc9a2'), 1.3, .9, larg=26); lascas(im, t, 8.1, 30, XC, Y1 + 20, ('#fbf3dd', '#c41a38'), .9, .8, larg=20, seed=2); lascas(im, t, 8.9, 30, XC, Y1 + 40, ('#fbf3dd', '#c41a38'), .9, .8, larg=20, seed=4)
    if 2.9 < t < 5.0:                                                        # travas da chuteira
        y = float(chaves(t, [(2.95, -260), (3.5, -4), (3.65, 26), (3.85, 26), (4.6, -300)])); yb = T.sup[XC] + y; sola = (YY < yb - 30) & (np.abs(XX - XC) < 128); im[sola] = cores('#2a2a3c', '#3c3c54')[((XX + YY) // 9 % 2)][sola]; im[sola & (YY > yb - 36)] = cor('#0a0a12')
        for a in (-92, -30, 30, 92): u = np.clip((YY - yb + 30) / 30., 0, 1); m = (np.abs(XX - XC - a) < 19 - 6 * u) & (YY >= yb - 31) & (YY < yb - (0 if abs(a) < 50 else 8)); im[m] = cor('#ffd23f'); im[m & (XX - XC - a < -6)] = cor('#fff2a0'); im[m & (XX - XC - a > 8)] = cor('#b8862a'); e = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[e] = cor('#4a3208')
    if 7.4 < t < 10.3:                                                       # mãos puxando
        y = float(chaves(t, [(7.4, -260), (7.9, 0), (9.7, 0), (10.2, -280)])); w = mex * sen((t - 7.9) * 11)
        for lado_, s in ((-1, DE), (1, DD)): x = XC + lado_ * 100; por(im, s, x - 100, topo[int(np.clip(x, 0, W - 1))] - 305 + y + 9 * w * lado_)
    ges = rampa(t, 10.7, 11.5) * (1 - rampa(t, 21.6, 22.4))                   # gesso
    if t > 10.6 and ges > 0:
        s = topo - 1 - 260 * (1 - rampa(t, 10.7, 11.5)) - 280 * rampa(t, 21.6, 22.4); m = (YY < s) & (YY > s - 34); im[m] = cor('#f4f7ff'); im[m & (((YY - s).astype(int) + (XX // 3)) % 9 < 2)] = cor('#c4d0e6'); im[m & (YY > s - 6)] = cor('#ffe8d0'); im[m & ((YY > s - 1.5) | (YY < s - 32.5))] = cor('#5a6684')
        for a, c in ((104, '#ff5a7a'), (190, '#4a8ae0')): i = int(a); y = int(s[i] - 20); cv2.circle(im, (a - 3, y - 2), 4, cor(c).tolist(), -1); cv2.circle(im, (a + 4, y - 2), 4, cor(c).tolist(), -1); cv2.fillPoly(im, [np.array([(a - 7, y), (a + 8, y), (a, y + 8)], np.int32)], cor(c).tolist())
    for k in range(3): ator(im, t, MAC, [(11.8 + k * .15, (100 + k * 65, 424)), (13.0, (128 + k * 38, [352, 440, 372][k])), (15.0, (136 + k * 30, [400, 356, 470][k])), (16.0, (100 + k * 65, 424))], 6, k)
    for k in range(8): g = k * .785; ator(im, t, OSTEO, [(16.2 + k * .1, (XC + 110 * cos(g), 424 + 100 * sen(g))), (17.2 + k * .12, (XC + 52 * cos(g), 424 + 84 * sen(g))), (19.2 + k * .1, (XC + 20 * cos(g), 424 + 78 * sen(g))), (20.6, (XC + 110 * cos(g), 424 + 100 * sen(g)))], 7, k)
    for k in range(4): yk = (Y1 - 22) if k < 2 else (Y4 + 20); s = -1 if k % 2 else 1; ator(im, t, CLAS, [(19.8 + k * .1, (XC + s * 120, yk)), (21.0, (XC + s * 46, yk)), (23.6, (XC + s * 8, yk + (10 if k < 2 else -10))), (24.6, (XC + s * 120, yk))], 7, k)
    return im, dict(topo=topo)


DD = dedo('morena'); DE = tuple(a[:, ::-1] for a in DD); CAM = [(2.2, (165, 380, 1.2)), (3.0, (165, 360, 1.0)), (3.65, (165, 370, 1.1)), (4.2, (165, 420, 1.35)), (6.0, (165, 400, 1.3)), (7.4, (165, 340, 1.0)), (9.8, (165, 340, 1.05)), (11.4, (165, 340, 1.0)), (13.0, (165, 410, 1.35)), (16.0, (165, 410, 1.35)), (18.6, (165, 416, 1.4)), (20.4, (165, 400, 1.15)), (22.4, (165, 390, 1.1)), (24.2, (165, 380, 1.05)), (26.2, (165, 380, 1.0))]
RELOGIO = [(4.6, '>', 'CÂMERA LENTA'), (7.6, '>>', 'MINUTOS'), (10.4, '>', 'CÂMERA LENTA'), (11.8, '>', 'NO HOSPITAL'), (13.6, '>>', 'DIA 1'), (16.4, '>>', 'SEMANA 2'), (19.8, '>>', 'SEMANA 6'), (22.4, '>>', 'MÊS 3'), (99, '>>', 'MÊS 6')]
ETIQ = [(2.96, 3.6, 'TÍBIA', 'O OSSO DA CANELA', 20, 404, (110, 352)),
        (3.75, 5.0, 'PARTIU', 'DOIS PEDAÇOS', 20, 84, (165, 362)),
        (5.2, 7.2, 'COÁGULO', 'TAPA A FALHA', 20, 84, (165, 424)),
        (10.5, 11.75, 'OSSO NO LUGAR', 'E GESSO PARA FIRMAR', 20, 404, lambda e, t: (150, e['topo'][150] - 16)),
        (12.0, 13.6, 'FIBRINA', 'PRIMEIRA PONTE', 20, 84, (165, 350)),
        (14.0, 16.0, 'CALO MOLE', 'FEITO DE CARTILAGEM', 20, 84, (190, 326)),
        (17.0, 19.2, 'OSTEOBLASTOS', 'CONSTROEM OSSO', 20, 84, (165, 344)),
        (20.4, 22.6, 'OSTEOCLASTOS', 'LIXAM A SOBRA', 20, 84, (190, 320)),
        (24.0, 25.85, 'OSSO INTEIRO', 'PRONTO PARA O JOGO', 20, 404, (165, 356))]
AVISO = (7.8, 10.2, 'NÃO MEXA!'); CLARAO = [3.65, 8.1]; TREME = [(3.62, 4.4, 6), (8.0, 9.6, 3)]
MUSICA = dict(seed=91, tom=-4, bpm=120)
SONS = [(0, 'swish', 1), (.3, 'crac', 1), (.3, 'impacto', .8), (.45, 'ai', 1), (3.0, 'cai', 1, .5), (3.65, 'crac', 1.2), (3.65, 'impacto', 1), (4.2, 'bolhas', 1, 2.4), (7.5, 'swish', 1), (8.1, 'crac', .7), (8.12, 'erro', .8), (8.9, 'crac', .6), (10.7, 'mola', 1), (11.4, 'toc', .8), (11.9, 'fios', 1, 1.2), (13.2, 'nhac', .8), (13.8, 'cresce', 1, 2.2), (16.8, 'tique', 1.1, 1.4), (18.2, 'cresce', 1, 1.6), (20.8, 'raspa', .6, 1.6), (22.0, 'sobe', 1), (23.8, 'tique', .7, .5), (24.4, 'pronto', 1), (29.3, 'swish', .9, .7)]
