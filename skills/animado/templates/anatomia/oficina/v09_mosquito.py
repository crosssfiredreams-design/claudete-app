"""#9 Picada de mosquito: a tromba procura o vaso, cospe saliva, o corpo solta histamina e coça. Virada: NÃO COCE!"""
from base import *

NOME, LESAO, DEPOIS = 'Picada de Mosquito', 'PICADA', 'DIAS DEPOIS'
rng = np.random.default_rng(99)
MX, MY = 105, 330


# ------------------------------------------------------------ fora: quintal tropical
def _quintal():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 280, ['#3cb0c8', '#5cc4d0', '#86d8d4', '#b4ead8', '#dcf6e0']); nuvem(im, 230, 60, 18); nuvem(im, 60, 96, 13)
    for x in range(FW): a = int(214 - 14 * sen(x / 30) - 6 * sen(x / 11)); im[a:, x] = cor('#2f9468'); im[a:a + 3, x] = cor('#5cbc84')
    ret(im, 176, 150, 110, 120, '#ffd06a', '#ffe8a8', '#c98a2a'); q = np.array([(160, 156), (231, 106), (300, 156)], np.int32); cv2.fillPoly(im, [q], cor('#d9573c').tolist()); cv2.polylines(im, [q], True, cor('#7a2418').tolist(), 2); ret(im, 196, 182, 30, 34, '#4aa3c7', '#9fe0f4', '#27607f'); ret(im, 242, 196, 28, 74, '#a8542c', '#e08a54', '#5a2412'); ret(im, 210, 182, 3, 34, '#fff8ea')
    def folha(x, y, g, L, c, c2, c3):
        for s in np.linspace(-1, 1, 9):
            q = [(x + L * u * cos(g + s * .9 * u), y - L * u * sen(g + s * .9 * u) + 20 * u * u * abs(s)) for u in np.linspace(0, 1, 7)]; tubo(im, q, 7, c, c2, c3)
    for x, y, g, L in ((-6, 300, .9, 120), (306, 330, 2.3, 110), (20, 380, .5, 90), (290, 420, 2.8, 100), (150, 520, 1.5, 120), (60, 520, 1.2, 120), (240, 530, 1.8, 120)): folha(x, y, g, L, '#0f4a34', '#1f8a54', '#5cc878')
    for x, y, c in ((34, 250, '#ff5a7a'), (262, 300, '#ff9a3a'), (278, 286, '#ff9a3a'), (20, 262, '#ff5a7a')):
        for k in range(5): cv2.circle(im, (int(x + 6 * cos(k * 1.257)), int(y + 6 * sen(k * 1.257))), 5, cor(c).tolist(), -1)
        cv2.circle(im, (x, y), 4, cor('#ffe066').tolist(), -1)
    return im
QUINTAL = _quintal()


def _braco():
    im, al = vazio(FW, FH + 40); r = (ruido(FW, FH + 40, 1.2, 1.2, rng) - .5) * .1
    carne(im, al, [(-70, 440, 82, 90, 398, 66), (90, 398, 66, 250, 366, 45), (250, 366, 45, 290, 360, 40)], 'clara', 8, r); carne(im, al, [(284, 352, 40, 340, 330, 46)], 'clara', 6); p = PELES['clara'][0]
    for k in range(26): x = int(rng.uniform(6, 226)); t0 = np.nonzero(al[:, x])[0][0]; y = t0 + int(rng.uniform(2, 60)); cv2.line(im, (x, y), (x + 7, y - 5), cor(p[2]).tolist(), 1)
    for x, L in ((20, 8), (48, 9), (76, 8), (196, 7), (220, 8)): y = int(np.nonzero(al[:, x])[0][0]); cv2.line(im, (x, y + 2), (x + 6, y - L), cor('#8a5a3a').tolist(), 1); al[y - L:y, x:x + 7] |= im[y - L:y, x:x + 7].any(2)
    yy, xx = np.mgrid[0:FH + 40, 0:FW]; q = xx - 252 - 9 * np.sin((yy - 366) / 60.); m = al & (np.abs(q) < 15); tp = np.array([np.nonzero(al[:, x])[0][0] for x in range(FW)]); rel = (yy - tp) / 90.; im[m] = cores('#98a2d0', '#6a72a0', '#444a70', '#2a2c44')[np.digitize(rel, [.12, .45, .75])][m]; im[m & ((np.abs(q) > 13.4) | (rel < .02))] = cor('#12132a'); im[m & (np.abs(q) < 2) & (yy % 11 < 4) & (rel > .5)] = cor('#12132a')      # pulseira do relógio
    cv2.circle(im, (252, 346), 17, cor('#12132a').tolist(), -1); cv2.circle(im, (252, 346), 15, cor('#7df3ff').tolist(), -1); cv2.circle(im, (247, 340), 5, (255, 255, 255), -1); cv2.line(im, (252, 346), (252, 337), cor('#12132a').tolist(), 2); cv2.line(im, (252, 346), (259, 350), cor('#12132a').tolist(), 2)
    return im, al
BRACO = _braco(); TOPOB = int(np.nonzero(BRACO[1][:, MX])[0][0])


def mosquito(te, cheio, voa, pic=0.):
    """tromba termina em (30, 150)."""
    im, al = vazio(200, 180); L = lambda ps, e, c, b='#17131c': tubo(im, ps, e, b, c, None)
    for k, (x, a) in enumerate(((78, -1), (92, 0), (106, 1), (84, -.6), (100, .7))):                                                           # pernas
        s = 6 * sen(te * 30 + k) if voa else 0; L([(x, 84), (x + a * 26 - 14, 58 + s), (x + a * 40 - 8, 112 + s), (x + a * 50, 148 + s)], 2, '#3a3240')
        for u in (.3, .7): p = (int(x + a * (40 + 10 * u) - 8 + 8 * u), int(112 + 36 * u + s)); cv2.circle(im, p, 1, (255, 255, 255), -1)
    w = [(98, 70), (150, 26 + 14 * sen(te * 90)), (184, 34 + 20 * sen(te * 90)), (166, 58), (110, 76)] if voa else [(98, 72), (150, 58), (190, 66), (172, 80), (112, 80)]
    q = [np.round(curva(w, 60)).astype(np.int32)]; cv2.fillPoly(im, q, cor('#dcefff').tolist()); cv2.polylines(im, q, True, cor('#5a6a8a').tolist(), 1); cv2.line(im, (104, 74), (int(w[2][0] - 8), int(w[2][1] + 4)), cor('#8fa8c8').tolist(), 1)
    al |= im.any(2); r = 9 + 7 * cheio; carne(im, al, [(108, 82, 9, 164, 108 + 6 * cheio, r)], k=3, tons=['#3a1420', '#6a1c30', '#a82840', '#e04a58'] if cheio > .25 else ['#1c1824', '#332c3e', '#544a62', '#7a6e8c'], borda='#0c0a10')
    for u in (.25, .45, .65, .85): x, y = 108 + 56 * u, 82 + (26 + 6 * cheio) * u; h = 8 + (r - 9) * u; cv2.line(im, (int(x + 3), int(y - h)), (int(x - 3), int(y + h)), (244, 244, 250), 2)
    carne(im, al, [(92, 74, 14, 102, 78, 13)], k=2, tons=['#1c1824', '#332c3e', '#544a62', '#7a6e8c'], borda='#0c0a10'); cv2.line(im, (90, 64), (96, 82), (244, 244, 250), 2); carne(im, al, [(68, 82, 9, 69, 82, 9)], k=2, tons=['#1c1824', '#332c3e', '#544a62', '#7a6e8c'], borda='#0c0a10')
    cv2.circle(im, (65, 80), 5, cor('#e8303f').tolist(), -1); cv2.circle(im, (63, 78), 2, cor('#ffb0b0').tolist(), -1)
    for a in ((40, 58), (48, 50)): cv2.line(im, (64, 76), a, cor('#544a62').tolist(), 1)
    cv2.line(im, (62, 86), (30, 150), cor('#0c0a10').tolist(), 4); cv2.line(im, (62, 86), (30, 150), cor('#8a5a3a').tolist(), 2); al |= im.any(2); return im, al


def pos(te):
    if te < 0: return chaves(te, [(-4, (330, -80)), (-2.2, (330, -80)), (-1.2, (110, 20)), (-.6, (140, 70)), (0, (MX - 14, TOPOB - 166))]) + np.array([3 * sen(te * 13), 4 * sen(te * 17)]) * (te > -2)
    return chaves(te, [(0, (MX - 14, TOPOB - 166)), (.3, (MX - 30, TOPOB - 146)), (.95, (MX - 30, TOPOB - 144)), (1.25, (210, 40)), (1.7, (330, -100))])


def cena(te):
    im = QUINTAL.copy(); v = rampa(te, .5, 1.8) if te > 0 else .6 * (1 - rampa(te, -3.4, -2.3)); im2, al = BRACO[0].copy(), BRACO[1].copy(); treme = 2 * sen(te * 60) if .3 < te < .5 else 0
    if v > 0:
        yy, xx = np.mgrid[0:FH + 40, 0:FW]; q = np.hypot((xx - MX) / 40, (yy - TOPOB - 10) / 28); pintura(im2, al & (q < 1), '#f0404a', np.clip(1.2 - q, 0, 1) * .8 * v)
        if te > 0: b = 19 * v; carne(im2, al, [(MX - 9, TOPOB + 13 - b * .55, 12, MX + 9, TOPOB + 12 - b * .55, 12)], k=5, tons=['#c83a48', '#e8606a', '#ff8f8c', '#ffbcb0', '#ffe0d4'], borda='#a02838'); cv2.circle(im2, (MX, int(TOPOB + 5 - b * .5)), 2, cor('#7a0f22').tolist(), -1)
    por(im, (im2, al), 0, treme)
    if -2.2 < te < 1.75: x, y = pos(te); por(im, mosquito(te, rampa(te, .4, .95) if te > 0 else 0, not .3 <= te < .98), x, y)
    impacto(im, te, .28, MX, TOPOB, 28, 11); return im


CAM_FORA = [(-4, (MX, 330, 2.1)), (-2.8, (MX, 324, 1.8)), (-1.6, (156, 262, 1.0)), (1.0, (156, 262, 1.0)), (1.6, (MX, 324, 1.8)), (2.4, (MX, 338, 2.5))]
ALVO = (MX, TOPOB + 6); BATE = (.3, 2); GRITO = (.34, 1.05, 'PIC!', 34, 150, '#ff4a3a')

# ------------------------------------------------------------ dentro
T = Tecido(61, casca=9, epi=48, derme=128, gord=74, suor=(22, 312), vaso=140, nervo=164); XC = 165; VAX = 176
SAL = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 1), int(rng.integers(2, 5))) for _ in range(70)]; HIS = [(rng.uniform(0, 2 * pi), rng.uniform(.3, 1), rng.uniform(0, 1), k % 5) for k in range(150)]
MAS = [(84, 340), (128, 326), (214, 330), (262, 344), (238, 372)]
AGUAZ = [(rng.uniform(60, 270), rng.uniform(300, 372), rng.uniform(0, 1)) for _ in range(60)]


def unhas():
    im, al = vazio(300, 300)
    for k in range(3): x = 60 + k * 72; carne(im, al, [(x, 232, 24, x + 34, 60, 27), (x + 34, 60, 27, x + 60, -60, 30)], 'clara', 4); carne(im, al, [(x - 6, 262, 9, x + 4, 206, 14)], k=3, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34')
    return im, al
UNHAS = unhas()


def tromba(t):
    """ponta e caminho: entra, erra, volta, dobra e acha o vaso."""
    y = float(chaves(t, [(2.95, 60), (3.4, 236), (3.9, 330), (4.3, 296), (4.8, 366), (7.0, 366), (7.5, 40)])); x = float(chaves(t, [(3.4, XC), (3.9, XC - 14), (4.3, XC - 4), (4.8, VAX)])); return x, y


def mundo(t):
    alto = float(chaves(t, [(5.6, 0), (7.4, 12), (9.2, 30), (12.4, 36), (15.0, 34), (17.0, 24), (19.5, 11), (22.8, 0)])); h = alto * np.exp(-np.abs((X - XC) / 78.) ** 2.8)
    coca = rampa(t, 10.2, 10.6) * (1 - rampa(t, 12.2, 12.6)); des = 16 * coca * sen((t - 10.2) * 13); frio = GF(t); x0, y0 = tromba(t); d = 7 * rampa(t, 3.3, 3.45) * (1 - rampa(t, 3.6, 4)) * np.exp(-((X - XC) / 16.) ** 2) + coca * 6; topo = T.sup - h + d
    src = T.im
    if abs(des) > .4: src = T.im[YY, np.clip(XX - des * np.clip((T.epi + 20 - YY) / 80., 0, 1), 0, W - 1).astype(int)]
    M = Mapa(src, [T.sup, T.epi, T.gord], [topo, T.epi - h * .82 + d * .6, T.gord]); im = M.im; dil = rampa(t, 6.4, 8.5) * (1 - rampa(t, 16.5, 20)) * (1 - .8 * frio); corrente(im, t, M, T.vy, n=int(30 + 16 * dil), vel=46 + 40 * dil - 26 * frio)
    pintura(im, YY >= topo, '#ff2f45', np.clip(1.1 - np.hypot((XX - XC) / 120., (YY - 300) / 120.), 0, 1) * .5 * rampa(t, 6.4, 9) * (1 - rampa(t, 16, 21)))
    for x, y, f in AGUAZ:                                                    # líquido que vaza e incha
        u = rampa(t, 6.6 + f * 2, 8.2 + f * 2) * (1 - rampa(t, 17 + f * 2, 19 + f * 3)); yy = M.y(x, mistura(T.vy(x), y - 20, u)); r = int(4 * u); r > 0 and (cv2.circle(im, (int(x), int(yy + 2 * sen(t * 2 + f * 9))), r + 1, cor('#3a7ab8').tolist(), -1), cv2.circle(im, (int(x), int(yy + 2 * sen(t * 2 + f * 9))), r, cor('#9fdcff').tolist(), -1))
    for a, b, r, f in ((c[0], c[1], c[3], c[2]) for c in SAL):               # saliva
        u = rampa(t, 4.9 + f * 1.5, 5.6 + f * 1.5) * (1 - rampa(t, 15.5 + f * 2, 16.5 + f * 2))
        if u > 0: x, y = VAX + a * 62 * u, M.y(VAX, 330 + b * 34 * u); cv2.circle(im, (int(x), int(y)), r + 1, cor('#1d5a1c').tolist(), -1); cv2.circle(im, (int(x), int(y)), r, cor('#a8f05a').tolist(), -1); im[int(y) - 1, int(x) - 1] = cor('#f0ffd0')
    for k, (x, y) in enumerate(MAS):                                         # mastócitos estouram histamina
        y1 = M.y(x, y); est = 6.6 + k * .22; inch = 1 + .16 * rampa(t, est - .5, est) * abs(sen(t * 20)); s = MASTO[int(t * 4 + k) % 6]; colar(im, s, x + 1.5 * sen(t * 2 + k), y1 + (sen(t * 24) * 2 if est - .5 < t < est + .5 else 0))
        for j in range(7): g = j * .9 + k; vaz = t > est + j * .12 and t < 20; cv2.circle(im, (int(x + 7 * cos(g)), int(y1 + 7 * sen(g))), 2, cor('#5a2a6e' if vaz else '#ff5ad0').tolist(), -1)
        for g, r, f, kk in HIS:
            if kk != k: continue
            for a0 in ((est, 10.6 + f), (10.7 + f * .5, 15.2 + f)):
                u = (t - a0[0] - f * .8) / 1.3
                if u > 0 and t < a0[1]: R = 60 * r * min(1, u); cv2.circle(im, (int(x + cos(g) * R + 2 * sen(t * 3 + f * 9)), int(y1 + sen(g) * R * .8)), 2, cor('#ff5ad0').tolist(), -1)
    if 7.4 < t < 15: dor(im, t, 7.4, 15, M, T.ny, XC, 175 if coca == 0 else 260)
    if 2.9 < t < 7.5:                                                        # tromba do mosquito
        q = [(XC - 16 - (240 - y) * .1, y) for y in range(-20, int(min(y0, 236)), 8)]
        if y0 > 236: q += [(mistura(XC - 14, x0, ((y - 236) / max(1, y0 - 236)) ** 1.6), y) for y in np.arange(236, y0, 6)]
        q.append((x0 if y0 > 236 else XC - 14, y0)); tubo(im, q, 9, '#2a1a14', '#a8703e', '#f0c080')
        if t > 4.9 and y0 > 340:
            for k in range(9):                                               # sangue subindo, saliva descendo
                u = (t * .9 + k / 9) % 1; i = int((1 - u) * (len(q) - 1)); colar(im, HEM[k % 6], q[i][0], q[i][1])
        if y0 < 236 or True: tubo(im, [(XC - 18 - (240 - y) * .1, y) for y in range(-20, int(min(y0 - 30, 206)), 8)], 17, '#17131c', '#544a62', '#8f82a4') if y0 > 60 else None
    if 7.3 < t < 25: m = (np.abs(XX - XC + 12) < 2 * (1 - rampa(t, 18, 22))) & (YY >= topo - 1) & (YY < topo + 40); im[m] = cor('#7a0f22')
    rala = rampa(t, 10.6, 12.2) * (1 - rampa(t, 18.5, 22.5))                  # arranhões
    if rala > 0:
        for k in range(3):
            x = XC - 46 + k * 44; m = (np.abs(XX - x) < 9 - (YY - topo) * .3) & (YY >= topo - 1) & (YY < topo + 27 * rala); im[m] = cor('#d8203a' if t < 14.5 else '#7a3420'); im[m & ((XX + YY) % 5 < 2)] = cor('#8a1028' if t < 14.5 else '#a65a34')
    if 9.9 < t < 12.8: x = 16 + des * 1.6; y = float(chaves(t, [(9.95, -300), (10.3, 0), (12.3, 0), (12.75, -320)])); por(im, UNHAS, x, topo[XC] - 253 + y)
    for k in range(5): lascas(im, t, 10.5 + k * .35, 12, XC, T.sup[XC] - 30, ('#f2c98c', '#c41a38', '#f08fb0'), .8, .7, larg=70, seed=k)
    for k in range(7): x = 104 + k * 20; ator(im, t, BAC, [(11.6 + k * .1, (x, 150)), (12.3 + k * .1, (x, T.sup[x] - 14)), (13.0 + k * .1, (x + 4, T.sup[x] + 4)), (13.9, (x, T.sup[x] + 2)), (14.6 + k * .05, (x + 220, T.sup[x] - 60))], 8, k)
    agua(im, t, 13.2, 15.0, topo); gelo(im, topo, t, 15.1, 17.6); esfria(im, topo, frio, t)
    for k in range(4): x = 90 + k * 50; ator(im, t, MAC, [(17.4 + k * .15, (x, T.vy(x))), (18.6, (x + 8, M.y(x, 334))), (21.0, (x + 22, M.y(x, 326))), (22.4, (x, T.vy(x)))], 6, k)
    for k in range(5): x = 100 + k * 32; ator(im, t, FIBR, [(20.0 + k * .1, (x, 372)), (21.0, (x + 5, 308)), (23.2, (x - 4, 304)), (24.0, (x, 372))], 3, k)
    return im, dict(topo=topo, x0=x0, y0=y0, M=M)


def GF(t): return rampa(t, 15.6, 16.3) * (1 - rampa(t, 17.6, 18.4))
CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 330, 1.0)), (3.7, (165, 290, 1.25)), (4.9, (170, 340, 1.5)), (6.4, (170, 330, 1.4)), (7.4, (150, 320, 1.5)), (9.0, (165, 300, 1.1)), (10.4, (165, 270, 1.0)), (12.4, (165, 280, 1.1)), (13.4, (165, 280, 1.05)), (15.2, (165, 270, 1.0)), (17.6, (165, 280, 1.0)), (19.0, (165, 300, 1.35)), (21.6, (165, 300, 1.3)), (24.2, (165, 300, 1.1)), (26.2, (165, 330, 1.0))]
RELOGIO = [(6.4, '>', 'CÂMERA LENTA'), (9.9, '>>', 'MINUTOS'), (12.8, '>', 'CÂMERA LENTA'), (15.0, '>', 'LAVANDO'), (17.7, '>', '10 MINUTOS'), (20.0, '>>', 'DIA 1'), (22.8, '>>', 'DIA 2'), (99, '>>', 'DIA 3')]
ETIQ = [(3.3, 4.05, 'TROMBA', 'FINA COMO UM FIO', 20, 404, lambda e, t: (mistura(XC - 14, e['x0'], min(1, max(0, (e['y0'] - 236) / 40))), e['y0'] - 14)),
        (4.1, 5.0, 'PROCURA', 'ATÉ ACHAR O VASO', 20, 404, lambda e, t: (e['x0'], e['y0'])),
        (5.2, 6.7, 'SALIVA', 'NÃO DEIXA COAGULAR', 20, 84, (196, 322)),
        (6.9, 8.3, 'MASTÓCITOS', 'SOLTAM HISTAMINA', 20, 404, lambda e, t: (128, e['M'].y(128, 326))),
        (8.4, 9.9, 'HISTAMINA', 'INCHA E DÁ COCEIRA', 20, 404, lambda e, t: (100, T.ny(100))),
        (12.75, 13.6, 'PELE ABERTA', 'ENTRA BACTÉRIA', 20, 84, lambda e, t: (165, e['topo'][165] + 4)),
        (13.7, 15.0, 'ÁGUA E SABÃO', 'LIMPAM TUDO', 20, 84, lambda e, t: (140, e['topo'][140] - 12)),
        (15.9, 17.6, 'GELO NO PANO', 'ACALMA A COCEIRA', 20, 404, lambda e, t: (120, T.vy(120))),
        (18.4, 20.4, 'MACRÓFAGOS', 'LIMPAM A SALIVA', 20, 404, lambda e, t: (156, e['M'].y(140, 328))),
        (20.8, 22.6, 'O INCHAÇO', 'VAI EMBORA', 20, 84, lambda e, t: (165, e['topo'][165] + 6)),
        (23.9, 25.85, 'PELE CALMA', 'NEM SINAL DELE', 20, 404, lambda e, t: (165, e['topo'][165] + 14))]
AVISO = (10.1, 12.4, 'NÃO COCE!'); CLARAO = []; TREME = [(10.4, 12.3, 3)]
MUSICA = dict(seed=69, tom=4, bpm=128)
SONS = [(0, 'zum', 1, .35), (.3, 'toc', .7), (.95, 'zum', 1.2, .8), (1.0, 'estica', .7, .7), (3.0, 'zum', 1, .5), (3.4, 'toc', .6), (3.9, 'tique', 1, .8), (4.85, 'toc', .8), (5.0, 'bolhas', 1, 1.7), (6.6, 'choque', .6, .5), (7.0, 'mola', 1), (7.4, 'choque', .6, 1.4), (8.4, 'estica', 1, .8), (10.4, 'raspa', 1.1, 1.8), (11.2, 'rasga', .7, .7), (12.3, 'bacteria', 1), (13.2, 'agua', 1, 1.8), (15.6, 'toc', .6), (15.9, 'gelo', 1), (16.8, 'gelo', .8), (18.8, 'nhac', 1), (19.5, 'nhac', 1), (20.2, 'nhac', .8), (20.8, 'cresce', 1, 2.8), (23.6, 'pronto', 1), (28.0, 'zum', 1.2, 1.95)]
