"""#4 Prego no pé: a ponta estica a pele, fura até o músculo e leva sujeira. Virada: NÃO ARRANQUE! Depois lavar e vacina."""
from base import *

NOME, LESAO, DEPOIS = 'Prego no Pé', 'FURO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(44)
PX, PY = 150, 318                                                           # ponta do prego lá fora
FERR = ['#3a2a2c', '#6a4e48', '#96705e', '#bd9680', '#ead0b8']


# ------------------------------------------------------------ fora: quintal em obra
def _obra():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 200, ['#58b4e8', '#7cc6ee', '#a6daf4', '#d2eef8']); nuvem(im, 50, 60, 15); nuvem(im, 236, 44, 18); nuvem(im, 262, 110, 12)
    for j, y in enumerate(range(168, 300, 14)):                             # muro de tijolo
        for x in range(-14 + (j % 2) * 15, FW, 30):
            c = ['#d9774a', '#cc6840', '#e58a58'][int(rng.integers(0, 3))]
            if y < 182 and 90 < x < 190: continue
            ret(im, x, y, 28, 12, c, '#f5ab7a', '#9c4326')
            for k in (7, 14, 21): ret(im, x + k - 2, y + 4, 4, 4, '#7a3018')
    im[182:300][(im[182:300] == im[0, 0]).all(2)] = cor('#c9bba4')
    ret(im, 0, 296, FW, 204, '#e3c489')
    for _ in range(900): x, y = int(rng.integers(0, FW)), int(rng.integers(298, FH)); im[y, x:x + 2] = cor(['#c9a468', '#f5dfae', '#b8925a'][int(rng.integers(0, 3))])
    for x, w in ((20, 5), (34, 5)): ret(im, x, 120, w, 180, '#e0a040', '#ffd080', '#8a5a1c')
    for y in range(140, 290, 24): ret(im, 14, y, 32, 5, '#e0a040', '#ffd080', '#8a5a1c')
    ret(im, 226, 250, 52, 50, '#4aa3c7', '#8fd6ee', '#27607f'); ret(im, 220, 244, 64, 8, '#6fc0de', '#b8ecfa', '#27607f'); cv2.ellipse(im, (252, 246), (30, 34), 0, 180, 360, cor('#7f8aa0').tolist(), 2)
    n = ruido(FW, 60, 40, 1.6, rng); t = cores('#d29a58', '#e3b070', '#bd8244')[np.digitize(n, [.42, .6])]; t[np.abs((n * 9) % 1 - .5) < .06] = cor('#9a6430'); im[398:458] = t; im[398:401] = cor('#ffd9a0'); im[436:438] = cor('#7a4a20'); im[438:458] = (im[438:458] * .72).astype(np.uint8); im[456:466] = (im[456:466] * .6).astype(np.uint8)
    for x in (44, 262): cv2.circle(im, (x, 420), 4, cor('#5a3a20').tolist(), -1); cv2.circle(im, (x - 1, 419), 2, cor('#c9ced8').tolist(), -1)
    return im
OBRA = _obra()


def prego(comp, r, ponta):
    """prego com a ponta para baixo, centrado; comp = altura."""
    w = 2 * r + 9; im, al = vazio(w, comp); yy, xx = np.mgrid[0:comp, 0:w]; x = xx - w // 2; raio = np.minimum(r, (comp - yy) / ponta * r); al = np.abs(x) <= raio
    q = x / np.maximum(raio, 1) + (ruido(w, comp, 1.5, 4, np.random.default_rng(2)) - .5) * .9; im[al] = cores(*FERR[::-1])[np.digitize(q, [-.55, -.1, .35, .7])][al]
    n = ruido(w, comp, 2, 3, np.random.default_rng(6)); im[al & (n > .62)] = cor('#b8602a'); im[al & (n > .7)] = cor('#e08a3a'); im[al & (n < .27)] = cor('#7a3418'); b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0); im[b] = cor('#260d07'); return im, al
P_FORA = prego(98, 6, 20); P_FORA = (P_FORA[0][::-1].copy(), P_FORA[1][::-1].copy()); P_FORA[0][92:, 1:-1] = cor('#96705e'); P_FORA[0][92:94, 1:-1] = cor('#ead0b8'); P_FORA[1][92:, 1:-1] = True; P_FORA[0][97:, 1:-1] = cor('#260d07')
P_DENTRO = prego(420, 14, 52)


def _pe():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1
    carne(im, al, [(84, -60, 46, 90, 150, 37), (90, 150, 37, 88, 262, 42), (84, 268, 42, 150, 266, 33), (96, 214, 42, 176, 252, 36), (176, 256, 34, 240, 278, 27)], 'morena', 8, r); p = PELES['morena'][0]
    for x, y, a in ((284, 290, 12), (276, 286, 14), (264, 281, 19)): carne(im, al, [(x - 22, y - 8, a, x, y, a)], 'morena', 3)
    carne(im, al, [(270, 270, 6, 279, 275, 6)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34')
    for q in ([(96, 60), (104, 130), (112, 190)], [(140, 214), (170, 234), (206, 250)], [(64, 292), (80, 302), (104, 304)], [(130, 292), (150, 288), (172, 288)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[1]).tolist(), 1)
    tornozelo(im, al, 108, 200, 'morena', 10)
    roupa(im, al, [(80, -60, 60, 85, 170, 54)], 110, ['#4a3a1c', '#6e5a2c', '#94803f', '#b8a45c'], '#2a200e')
    return im, al
PE = _pe(); PE_ALTO = tuple(np.concatenate([np.repeat(a[:1], 120, 0), a]) for a in PE); SOLA = 299                                                        # altura da sola em cima do prego


def altura(te):
    if te < 0: return float(chaves(te, [(-4, -58), (-2.4, -58), (-1.5, -150), (-.8, -156), (0, -34)]))
    if te < .32: return -34 + 124 * (te / .32) ** 1.3 if te < .3 else 90
    return float(chaves(te, [(.32, 90), (.62, 88), (.85, 20), (1.3, -58)]))


def cena(te):
    im = OBRA.copy(); dy = altura(te); f = np.clip(1 + (dy - 90) / 260, .3, 1); m = ((FX_ - 170) / (130 * f)) ** 2 + ((FY_ - 404) / (5 * f)) ** 2 < 1; im[m] = (im[m] * .66).astype(np.uint8)
    tabua = im[398:468].copy(); preso = te > .3; por(im, P_FORA, PX - 10, PY + 2 + (dy - 90 if preso else 0)); im[398:468] = tabua if not preso or dy > 84 else im[398:468]
    if preso and dy <= 84: cv2.circle(im, (PX, 404), 4, cor('#5a3a20').tolist(), -1)
    treme = int(round(3 * sen(te * 70) * math.exp(-(te - .3) * 4))) if .3 < te < 1.6 else 0; pe = PE[0]
    por(im, PE_ALTO, treme, dy - 120)
    y = SOLA + dy
    if te > .3 or te < -2.2:
        f = 1 if te > 0 else 1 - rampa(te, -3.2, -2.3); q = np.hypot((FX_ - PX) / 24, (FY_ - y + 6) / 14); a = np.zeros((FH, FW), bool); d = int(round(dy)); a[max(0, d):FH + min(0, d)] = PE[1][max(0, -d):FH - max(0, d)]; pintura(im, a & (q < 1), '#d8203a' if te > 0 else '#e88a80', np.clip(1.2 - q, 0, 1) * .8 * f)
    if .55 < te < 15:                                                       # sangue pingando
        u = rampa(te, .55, 1.4); L = int(44 * u); y -= 3; cv2.ellipse(im, (PX, int(y)), (11, 4), 0, 0, 360, cor('#8a1028').tolist(), -1); tubo(im, [(PX - 3, y), (PX - 3, y + L)], 3, '#7a0f22', '#d8203a', '#ff8a92')
        for k in range(4):
            v = ((te - .8) * 1.5 + k / 4) % 1
            if te > .9: cv2.circle(im, (PX - 3, int(y + L + (398 - y - L) * v * v)), 3, cor('#d8203a').tolist(), -1)
        e = int(20 * rampa(te, 1.1, 2.2)); cv2.ellipse(im, (PX + 1, 404), (e, e // 4), 0, 0, 360, cor('#b01830').tolist(), -1) if e > 3 else None
    if -1.0 < te < .25:
        for k in range(10): x, y2 = (k * 53 + 20) % FW, int((k * 131 + te * 700) % 560) - 60; im[max(0, y2):max(0, y2 + 26), x] = 255
    if -4 < te < .25 and int(te * 6) % 2 == 0: cv2.line(im, (PX - 9, PY - 2), (PX - 13, PY - 8), (255, 255, 255), 1); cv2.line(im, (PX + 9, PY - 2), (PX + 13, PY - 8), (255, 255, 255), 1)
    impacto(im, te, .28, PX, 390, 56); return im


CAM_FORA = [(-4, (150, 262, 2.0)), (-2.8, (150, 262, 1.8)), (-1.6, (152, 262, 1.0)), (.95, (152, 262, 1.0)), (1.6, (150, 262, 1.7)), (2.4, (150, 256, 2.3))]
ALVO = lambda te: (PX, SOLA + 4 + altura(te)); BATE = (.3, 7); GRITO = (.36, 1.1, 'AAAI!', 92, 70, '#ffe066')

# ------------------------------------------------------------ dentro
T = Tecido(11, casca=20, epi=60, derme=92, gord=80, fundo='musculo', suor=(24, 308), vaso=116, nervo=140); XC = 165; FIM = 488
CEL = monte(rng, 138, 194, 226, 500, 7.6, 6); TETANO = [bacteria(g, '#f0b8ff', '#b05ad8', '#4a1866') for g in np.linspace(-.7, .7, 5)]
SUJ = [estrela(r, 5, .8, c, d, e, f, giro=g) for r, g, c, d, e, f in ((3, 0, '#3a1a0c', '#e0a060', '#a85a28', '#6a3418'), (4, 1, '#2a2018', '#a89a80', '#6e6048', '#484030'), (4, .4, '#3a1a0c', '#e0a060', '#a85a28', '#6a3418'))]
GR = [(rng.choice([-1, 1]) * rng.uniform(3, 13), rng.uniform(250, 470), int(rng.integers(0, 3)), rng.uniform(0, 1)) for _ in range(26)]
FIO = fios(rng, 34, 146, 184, 40); PLQ = [(rng.uniform(-13, 13), rng.uniform(0, 1), int(rng.integers(0, 6)), rng.uniform(0, 1)) for _ in range(70)]
def _anti():
    im = np.zeros((13, 13, 4), np.uint8)
    for e, c in ((4, '#0e4a78'), (2, '#7fe0ff')):
        for a, b in (((6, 12), (6, 6)), ((6, 6), (2, 1)), ((6, 6), (10, 1))): t = im[..., :3].copy(); cv2.line(t, a, b, cor(c).tolist(), e); im[..., :3] = t; al = im[..., 3].copy(); cv2.line(al, a, b, 255, e); im[..., 3] = al
    return im
Y_ = [_anti()] * 2 + [cv2.rotate(_anti(), cv2.ROTATE_180)] * 2


def ponta(t): return float(chaves(t, [(3.0, 60), (3.45, 236), (4.0, 292), (4.12, 330), (4.7, FIM), (7.3, FIM), (7.75, FIM - 16), (8.05, 400), (8.5, -10)]))


def mundo(t):
    tip = ponta(t); furou = t > 4.05; d0 = max(0, min(tip, 294) - T.sup[XC]) * (1 - .72 * rampa(t, 4.05, 4.3)); puxa = -20 * rampa(t, 7.3, 7.75) * (1 - rampa(t, 7.8, 8.2))
    d = (d0 * (1 - rampa(t, 4.7, 5.6)) + puxa) * np.exp(-np.abs((X - XC) / 34.) ** 1.5); incha = 9 * rampa(t, 5.5, 8) * (1 - rampa(t, 17, 22)) * np.exp(-((X - XC) / 85.) ** 2)
    topo = T.sup + d - incha; M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 560], [topo, T.epi + d * .8 - incha * .7, T.gord + d * .35, T.fun + d * .12, 560]); im = M.im
    larg = 13.5 if t < 8.1 else mistura(13.5, 11, rampa(t, 8.1, 9)); fundo = min(tip, FIM) if t < 5 else FIM
    cura = float(chaves(t, [(17.4, FIM), (19.2, 398), (21.0, 318), (23.4, 240), (24.0, 225)])) if t > 17.4 else 999
    aberto = furou and t < 24
    W2 = larg * np.clip((fundo + 2 - YY) / 40., 0, 1); buraco = (np.abs(XX - XC + 2 * np.sin(YY / 9)) < W2) & (YY >= topo - 1) & (YY < min(fundo, cura)) if aberto else np.zeros((H, W), bool)
    fora = (XC - 16, XC + 16) if aberto and cura > T.vy(XC) else None; corrente(im, t, M, T.vy, fora=fora); dor(im, t, 4.1, 7.6, M, T.ny, XC)
    if furou and t < 23: verm = rampa(t, 4.2, 7) * (1 - rampa(t, 18, 23)); pintura(im, (YY >= topo) & (YY < 540), '#ff3a4a', np.clip(1 - np.abs(XX - XC) / 78., 0, 1) * .42 * verm)
    if t > 17.4:                                                             # tecido novo, de baixo para cima
        m = (np.abs(XX - XC + 2 * np.sin(YY / 9)) < larg + 2) & (YY >= np.maximum(cura, topo)) & (YY < FIM); pintura(im, m, '#ffb0bc', .5 * (1 - rampa(t, 24, 26.5)) + .06)
    if aberto:
        borda = cv2.dilate(buraco.astype(np.uint8), np.ones((3, 5), np.uint8)) > 0; im[borda & (YY > topo)] = cor('#5c0d22')
        cheio = 0 if t < 5 else 1.; nivel = float(chaves(t, [(4.3, FIM), (5.4, 470), (7.8, 440), (8.3, 236), (9.2, 214), (10.4, 214), (11.6, 250), (13.5, 232)])); m = buraco & (YY > nivel)
        encher(im, t, m, CEL, HEM if t < 16.6 else HEM_SECA, 1, 1 - rampa(t, 14.6, 15.6), '#8a1028', None)
        if 8.2 < t < 11.4:                                                   # sangue transborda
            u = rampa(t, 8.2, 9.0) * (1 - rampa(t, 10.4, 11.2)); g = 20 * u * np.exp(-((X - XC) / (20 + 26 * u)) ** 4); m = (YY >= topo - g) & (YY < topo + 2) & (g > 1)[None]; encher(im, t, m, [(x, y - 26, a, b) for x, y, a, b in CEL2], HEM, 1, 1, '#b01830', '#5a0a18')
        if t > 13.6:
            for x, h, g, f in PLQ:
                u = rampa(t, 13.6 + f, 14.3 + f)
                if u > 0 and t < 19: y = mistura(topo[XC] - 40, topo[XC] + 5 + h * 90, u); (y < cura) and colar(im, PLAQ[g], XC + x * (.8 if u > .9 else 1.6), y)
            if t < 21.5: rede(im, t, 14.6, FIO, np.full(W, topo[XC]), np.full(W, min(cura, 400.)), 1.2, 20.5)
        if t > 16.2 and cura > 250:                                          # casquinha
            s = rampa(t, 16.2, 17.2); m = (np.abs(XX - XC) < larg + 5) & (YY >= topo - 4 * s) & (YY < topo + 12 * s); im[m] = CROSTA[m]; im[m & (YY < topo - 4 * s + 1.5)] = cor('#d08a58')
    for x, y, g, f in GR:                                                    # sujeira e tétano na ferida
        y0 = min(y, fundo - 14)
        if 4.6 + f < t < 11.6 + f * .6 and y0 < tip + 300: sobe = rampa(t, 10.4 + f * .5, 11.5 + f * .6); colar(im, SUJ[g], XC + x + 120 * sobe * sobe, mistura(y0, T.sup[XC] - 14, rampa(sobe, 0, .7)))
    for k in range(9):
        x, y = XC + [-9, 8, -4, 10, -10, 3, 9, -7, 0][k], 268 + k * 23; a = 5.2 + k * .16
        if k < 4: ator(im, t, TETANO, [(a, (x, y)), (10.5, (x, y)), (11.0 + k * .1, (x, T.sup[XC] - 12)), (11.6 + k * .1, (x + 230, T.sup[XC] - 20))], 8, k)
        else:
            fim = 13.0 + (k - 4) * .22; ator(im, t, TETANO, [(a, (x, y)), (fim, (x, y))], 8, k)
            for j in (-1, 1): ator(im, t, Y_, [(11.9 + k * .05, (XC + j * 90, T.vy(XC + j * 90))), (12.7 + (k - 4) * .12, (x + j * 9, y + 2)), (fim, (x + j * 8, y))], 3, k + j, 1)
    if t < 8.55: por(im, P_DENTRO, XC - P_DENTRO[0].shape[1] // 2, tip - 420)
    lascas(im, t, 4.05, 34, XC, T.sup[XC] + 8, ('#f2c98c', '#f08fb0', '#c41a38', '#ffd9a8'), .9, .8); lascas(im, t, 8.0, 50, XC, T.sup[XC], ('#c41a38', '#e2354a', '#8a1028'), 1.3, .9, larg=10, seed=2)
    if 6.6 < t < 8.7:                                                        # dedos puxando o prego
        x = float(chaves(t, [(6.6, 240), (7.2, 0), (9, 0)])); y = tip - 420 + 60; por(im, MAO_D, XC + 6 + x, y - 40); por(im, MAO_E, XC - 116 - x, y - 40)
    agua(im, t, 9.9, 11.8, topo, 5)
    for k in range(5): x = 98 + k * 34; lado = XC + (-20 if x < XC else 20); ator(im, t, NEU, [(15.4 + k * .1, (x, T.vy(x))), (16.6 + k * .1, (lado, 300 + k * 34)), (18.4, (lado, 292 + k * 34)), (19.4, (x, T.vy(x)))], 7, k)
    for k in range(3): x = 70 + k * 95; ator(im, t, MAC, [(15.8 + k * .15, (x, T.vy(x))), (17.0, (XC + [-30, 28, 30][k], [440, 350, 455][k])), (19.0, (XC + [-26, 26, 26][k], [420, 330, 430][k])), (20.2, (x, T.vy(x)))], 6, k)
    for k in range(7): a = 17.8 + k * .5; y = 474 - k * 34; ator(im, t, FIBR, [(a, (XC + (70 if k % 2 else -70), y + 14)), (a + .7, (XC + (20 if k % 2 else -20), y)), (a + 2.2, (XC + (12 if k % 2 else -12), y - 14)), (a + 3, (XC + (74 if k % 2 else -74), y))], 3, k)
    if t > 23: pintura(im, (np.abs(XX - XC) < 7) & (YY >= topo) & (YY < topo + 34), '#fff0e0', .5 * rampa(t, 23.2, 24))
    return im, dict(topo=topo, tip=tip, cura=cura, M=M)


CEL2 = monte(rng, 110, 222, 232, 272, 7.6, 6); CROSTA = t_pedras(W, H, rng, 9, 6, ['#7a3420', '#8f4327', '#5f2618', '#a65a34'], '#32110b')
def _mao(lado):
    im, al = vazio(120, 90)
    for a, b in ((58, 0), (34, 1)): carne(im, al, [(150, b * 34 + 16, 19, 60, a - 12, 16), (60, a - 12, 16, 22, 46, 13)], 'morena', 3)
    carne(im, al, [(22, 41, 5, 38, 36, 6)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34'); return (im, al) if lado > 0 else (im[:, ::-1], al[:, ::-1])
MAO_D, MAO_E = _mao(1), _mao(-1)

CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 330, 1.0)), (3.9, (165, 270, 1.45)), (4.7, (165, 380, 1.3)), (5.6, (165, 372, 1.45)), (6.9, (165, 340, 1.0)), (8.4, (165, 300, 1.0)), (9.6, (165, 300, 1.15)), (11.4, (165, 310, 1.05)), (12.4, (165, 360, 1.3)), (13.6, (165, 350, 1.4)), (14.8, (165, 290, 1.5)), (16.6, (165, 370, 1.25)), (19.0, (165, 370, 1.2)), (21.5, (165, 320, 1.4)), (24.2, (165, 310, 1.15)), (26.2, (165, 340, 1.0))]
RELOGIO = [(4.95, '>', 'CÂMERA LENTA'), (7.0, '>>', 'SEGUNDOS'), (8.7, '>', 'CÂMERA LENTA'), (9.9, '>>', 'MINUTOS'), (11.9, '>', 'LAVANDO'), (13.6, '>>', 'MESMO DIA'), (15.3, '>>', 'HORAS'), (17.4, '>>', 'DIA 3'), (20.8, '>>', 'SEMANA 1'), (99, '>>', 'SEMANA 3')]
ETIQ = [(2.96, 3.9, 'SOLA DO PÉ', 'PELE GROSSA', 20, 392, (118, 262)),
        (3.95, 5.1, 'PREGO', 'RASGA 4 CAMADAS', 20, 392, lambda e, t: (165, min(e['tip'] - 40, 420))),
        (5.3, 6.9, 'TÉTANO', 'VEM NA TERRA SUJA', 20, 84, (157, 268)),
        (8.75, 9.95, 'SEM O PREGO', 'O SANGUE JORRA', 20, 84, lambda e, t: (165, e['topo'][165] - 6)),
        (10.15, 11.8, 'ÁGUA E SABÃO', 'TIRAM A SUJEIRA', 20, 84, lambda e, t: (130, e['topo'][130] - 12)),
        (12.0, 13.75, 'VACINA EM DIA', 'ANTICORPOS ATACAM', 20, 84, (165, 360)),
        (13.95, 15.4, 'PLAQUETAS', 'TAMPAM O FURO', 20, 404, lambda e, t: (165, e['topo'][165] + 24)),
        (15.7, 17.3, 'MACRÓFAGOS', 'FAZEM A FAXINA', 20, 84, (193, 350)),
        (18.0, 20.0, 'FIBROBLASTOS', 'TECEM DE BAIXO', 20, 84, lambda e, t: (165, min(e['cura'], 470) + 6)),
        (20.9, 22.7, 'TECIDO NOVO', 'SOBE ATÉ A PELE', 20, 404, lambda e, t: (165, min(e['cura'], 470) + 8)),
        (24.0, 25.85, 'FURO FECHADO', 'SOBROU UM PONTINHO', 20, 404, lambda e, t: (165, e['topo'][165] + 8))]
AVISO = (7.05, 8.7, 'NÃO ARRANQUE!'); CLARAO = [4.05, 8.0]; TREME = [(4.0, 4.7, 3), (7.3, 8.6, 3)]
MUSICA = dict(seed=14, tom=-2, bpm=120)
SONS = [(0, 'cai', 1, .28), (.3, 'crava', 1), (.4, 'ai', 1), (.95, 'bolhas', .6, 1), (3.0, 'swish', 1), (3.45, 'estica', 1, .6), (4.05, 'rasga', 1, .6), (4.1, 'crava', 1), (5.2, 'bacteria', 1), (6.1, 'bacteria', .8), (6.6, 'swish', .8), (7.3, 'estica', 1, .6), (8.0, 'rasga', 1, .5), (8.02, 'erro', 1), (8.3, 'bolhas', 1, 1.4),
        (10.0, 'agua', 1, 1.8), (12.1, 'choque', .6, .6), (13.0, 'nhac', .8), (13.4, 'nhac', .8), (13.7, 'plaq', 1, 1.3), (15.0, 'fios', 1, 1.2), (16.8, 'nhac', 1), (17.3, 'nhac', .8), (18.2, 'cresce', 1, 5.2), (23.9, 'pronto', 1), (28.6, 'sobe', .6, .5)]
