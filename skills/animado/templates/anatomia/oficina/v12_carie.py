"""#12 Cárie: o doce vira ácido, o ácido fura o esmalte, chega no nervo. Virada: NÃO IGNORE A DOR! Certo: dentista e escova."""
from base import *

NOME, LESAO, DEPOIS = 'Cárie no Dente', 'CÁRIE', 'DEPOIS DO DENTISTA'
rng = np.random.default_rng(132)
DX, DY = 150, 268


# ------------------------------------------------------------ fora: boca gigante, dente e pirulito
def _boca():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, FH, ['#ffd86a', '#ffcf58', '#ffc648', '#ffbc3c']); al = np.zeros((FH, FW), bool)
    for k in range(18): g = k / 18 * 2 * pi; q = np.array([(150, 260), (150 + 600 * cos(g), 260 + 600 * sen(g)), (150 + 600 * cos(g + .17), 260 + 600 * sen(g + .17))], np.int32); cv2.fillPoly(im, [q], cor('#ffe28a').tolist())
    m = (np.abs((FX_ - 150) / 158.) ** 2.3 + np.abs((FY_ - 262) / 206.) ** 2.3) < 1; im[m] = cor('#d8465a'); q = (np.abs((FX_ - 150) / 158.) ** 2.3 + np.abs((FY_ - 262) / 206.) ** 2.3); im[m & (q < .9) & (FY_ < 150 - ((FX_ - 150) / 12.) ** 2)] = cor('#ff8a90'); im[m & (q > .93)] = cor('#7a1a30')
    m = (np.abs((FX_ - 150) / 134.) ** 2.3 + np.abs((FY_ - 262) / 178.) ** 2.3) < 1; im[m] = cor('#5a0f28'); d = np.clip((FY_ - 84) / 356., 0, 1); im[m & (np.hypot((FX_ - 150) / 96., (FY_ - 250) / 74.) < 1)] = cor('#3a0818'); b = m & (cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) == 0); im[b] = cor('#2a0410'); BO = m
    g = BO & (FY_ < 128 + 5 * np.sin(FX_ / 8.)); im[g] = cor('#f07a8c'); im[g & (FY_ < 112)] = cor('#ff9aa8')                                  # gengiva de cima
    for k, x in enumerate((44, 82, 122, 164, 204, 242)):                     # dentes de cima
        w = 34; h = [30, 42, 48, 48, 42, 30][k]; t = np.zeros(im.shape, np.uint8); a = np.zeros((FH, FW), bool); carne(t, a, [(x + 8, 116, 11, x + 9, 108 + h, 11), (x + w - 10, 116, 11, x + w - 11, 108 + h, 11)], k=6, tons=['#b8b4c8', '#dcdce8', '#f4f6fa', '#ffffff'], borda='#6a5a7a'); a &= BO; im[a] = t[a]
    lg = np.hypot((FX_ - 150) / 96., (FY_ - 440) / 84.) < 1; lg &= BO; im[lg] = cor('#e85a78'); im[lg & (np.hypot((FX_ - 128) / 60., (FY_ - 412) / 36.) < 1)] = cor('#ff8aa0'); g = BO & (FY_ > 360 + 7 * np.sin(FX_ / 9.)); im[g] = cor('#f07a8c'); im[g & (FY_ < 367 + 7 * np.sin(FX_ / 9.))] = cor('#ffb0b8'); im[g & (FY_ > 400)] = cor('#d85a72')
    for x, s in ((36, .74), (212, .74)):                                     # vizinhos
        t = np.zeros(im.shape, np.uint8); a = np.zeros((FH, FW), bool); carne(t, a, [(x + 14, 316, 16, x + 12, 374, 17), (x + 40, 316, 16, x + 42, 374, 17)], k=8, tons=['#a8a4c0', '#cfd0e2', '#eceef6', '#ffffff'], borda='#5a4a6a'); a &= BO; im[a] = t[a]
    return im, BO
BOCA, BO = _boca()


def _dente():
    im, al = vazio(FW, FH); carne(im, al, [(112, 276, 26, 106, 368, 26), (188, 276, 26, 194, 368, 26), (150, 290, 30, 150, 366, 34)], k=10, tons=['#a8a4c0', '#cfd0e2', '#eceef6', '#ffffff'], borda='#4a3a5a'); al[(FY_ > 374 + 8 * np.sin(FX_ / 14.))] = False
    cv2.polylines(im, [np.array([(126, 262), (142, 274), (152, 270), (164, 275), (178, 262)], np.int32)], False, cor('#8f8aa8').tolist(), 2); return im, al
DENTE = _dente()
def rosto_dente(im, te, dx=0):
    dor_ = .3 < te < 15; f = te < -2.6 and te > -10
    for x in (124, 176):
        if dor_: cv2.line(im, (x - 8, 318), (x + 6, 324), cor('#2a1a3a').tolist(), 3); cv2.line(im, (x + 6, 324), (x - 8, 330), cor('#2a1a3a').tolist(), 3)
        else: cv2.ellipse(im, (x, 322), (7, 10), 0, 0, 360, cor('#2a1a3a').tolist(), -1); cv2.circle(im, (x - 2, 317), 3, (255, 255, 255), -1)
    if dor_: cv2.ellipse(im, (150, 348), (13, 8), 0, 180, 360, cor('#2a1a3a').tolist(), 3)
    else: cv2.ellipse(im, (150, 340), (13, 9), 0, 0, 180, cor('#2a1a3a').tolist(), 3)
    for x in (106, 194): cv2.ellipse(im, (x, 338), (7, 4), 0, 0, 360, cor('#ffa8b8').tolist(), -1)


def pirulito():
    im, al = vazio(200, 280); tubo(im, [(110, 110), (150, 290)], 7, '#8a90a8', '#ffffff', None); yy, xx = np.mgrid[0:280, 0:200]; al |= im.any(2); r = np.hypot(xx - 92, yy - 88); a = np.arctan2(yy - 88, xx - 92); m = r < 62; k = (((a / (2 * pi)) * 3 + r / 42.) * 2 % 2).astype(int); im[m] = cores('#ff3a6a', '#fff0f4')[k][m]; im[m & (k == 0) & (r > 40) & (xx + yy > 200)] = cor('#c81a4a'); im[m & (k == 1) & (xx + yy > 210)] = cor('#ffc4d4'); al |= m
    cv2.ellipse(im, (68, 62), (17, 8), -45, 0, 360, (255, 255, 255), -1); b = m & (r > 60); im[b] = cor('#6a0a2a'); return im, al
PIR = girar(pirulito(), 158, 92, 88)
def pp(te):
    if te < 0: return chaves(te, [(-4, (130, -330)), (-1.9, (130, -330)), (-.8, (96, -40)), (0, (74, 60))])
    return chaves(te, [(0, (74, 60)), (.3, (58, 122)), (.42, (58, 116)), (.6, (58, 124)), (1.2, (130, -330))])


def cena(te):
    im = BOCA.copy(); d = DENTE[0].copy(); sq = 5 * math.exp(-(te - .3) * 5) if te > .3 else 0; rosto_dente(d, te); v = rampa(te, .8, 1.8) if te > 0 else 0
    if v > 0: m = DENTE[1] & (np.hypot((FX_ - DX) / 26., (FY_ - DY + 1) / 17.) + (NR - .5) * .5 < v); d[m] = cor('#3a1c10'); m2 = DENTE[1] & (np.hypot((FX_ - DX) / 36., (FY_ - DY) / 25.) + (NR - .5) * .5 < v) & ~m; pintura(d, m2, '#a8743a', .7)
    if te < -2.2 and te > -10:                                               # restauração brilhando
        for k in range(3): u = (te * .8 + k / 3) % 1; x, y, r = [(116, 270), (186, 258), (168, 292)][k] + (int(9 * sen(u * pi)),); cv2.line(im, (x - r, y), (x + r, y), (255, 255, 255), 2)
    por(im, (d, DENTE[1]), 0, sq)
    if te < -2.2 and te > -10:
        for k in range(3): u = (te * .8 + k / 3) % 1; x, y, r = [(112, 280), (188, 270), (160, 262)][k] + (int(9 * sen(u * pi)),); cv2.line(im, (x - r, y), (x + r, y), cor('#7df3ff').tolist(), 2); cv2.line(im, (x, y - r), (x, y + r), cor('#7df3ff').tolist(), 2)
    if .3 < te < 2.4:                                                        # caldo de açúcar + bactérias
        for k in range(4): x = 118 + k * 22; L = int(26 * rampa(te, .4 + k * .08, 1.2)); L > 2 and tubo(im, [(x, 262), (x, 262 + L)], 5, '#a81a4a', '#ff7aa0', '#ffd0dc') if te < 1.0 else None
        for k in range(7): x = 112 + k * 13; u = rampa(te, .7 + k * .05, 1.1 + k * .05); u > 0 and colar(im, BAC[(k + int(te * 8)) % 5], x, 262 - 6 * abs(sen(te * 9 + k)) - 40 * (1 - u))
    x, y = pp(te); y > -300 and por(im, PIR, x, y); impacto(im, te, .28, 150, 262, 46, 13); return im
NR = ruido(FW, FH, 3, 3, rng)

CAM_FORA = [(-4, (150, 312, 1.9)), (-2.8, (150, 306, 1.7)), (-1.6, (150, 250, 1.0)), (1.0, (150, 250, 1.0)), (1.6, (150, 290, 1.7)), (2.4, (150, 280, 2.4))]
ALVO = (DX, DY); BATE = (.3, 4); GRITO = (.34, 1.05, 'CROC!', 18, 22, '#ff3a6a'); MIRA = 56

# ------------------------------------------------------------ dentro: esmalte, dentina, polpa
XC = 165; SU = 232 - 13 * np.cos((X - XC) / 330. * 2 * pi * 1.5); DEN = SU + 74 + 5 * np.sin(X / 24.); POL = 398 + 30 * ((X - XC) / 165.) ** 2 - 16 * np.exp(-((X - XC) / 40.) ** 2)
def _dentro():
    im = AR.copy(); im[:] = cor('#5a0f28'); n = ruido(W, H, 1.6, 22, rng)
    m = YY >= SU; im[m] = cores('#c4d6ee', '#e4effb', '#ffffff')[np.digitize(n, [.42, .56])][m]; im[m & (((XX + 3 * np.sin(YY / 9.)).astype(int)) % 9 == 0)] = cor('#a4b8d8'); im[m & (YY < SU + 3)] = (255, 255, 255)
    for k in (18, 36, 54): im[np.abs(YY - SU - k) < .7] = cor('#a4b8d8')
    m = YY >= DEN; n = ruido(W, H, 3, 14, rng); im[m] = cores('#e0b068', '#efc682', '#f8d89c')[np.digitize(n, [.44, .58])][m]; im[m & (YY < DEN + 3)] = cor('#a87434')
    for x in range(4, W, 11):
        q = [(x + (XC - x) * .16 * u + 2 * sen(u * 9 + x), DEN[x] + 4 + (POL[x] - DEN[x] - 6) * u) for u in np.linspace(0, 1, 12)]; tubo(im, q, 2, '#c48a44', '#8a5420', None)
    m = YY >= POL; im[m] = cor('#d8506a'); n = ruido(W, H, 8, 5, rng); im[m & (n > .56)] = cor('#ea7488'); im[m & (n < .42)] = cor('#b83a56'); im[m & (YY < POL + 3)] = cor('#7a1a34')
    for x in range(6, W, 12): y = int(POL[x]) + 11; cv2.ellipse(im, (x, y), (5, 8), 0, 0, 360, cor('#7a2a6a').tolist(), -1); cv2.ellipse(im, (x, y), (4, 7), 0, 0, 360, cor('#e09ad0').tolist(), -1); cv2.circle(im, (x, y + 2), 2, cor('#6a1a5a').tolist(), -1)
    for a, c, c2, c3, e in ((-38, '#4a0a22', '#c9304c', '#ff8d92', 13), (36, '#1c2a5a', '#4a6ac8', '#9ab8ff', 11), (0, '#7a5a10', '#f0c93a', '#fff2a0', 10)):
        tubo(im, [(XC + a + 6 * sen(y / 18.), y) for y in range(440, 712, 6)], e, c, c2, c3)
        for g in np.linspace(-1.1, 1.1, 6): tubo(im, [(XC + a + 60 * u * sen(g), 452 - 34 * u * cos(g) + 26 * abs(g) * u * u) for u in np.linspace(0, 1, 7)], max(2, e // 4), c, c2, None)
    return im
BASED = _dentro(); NV = ruido(W, H, 4, 4, rng); NYD = lambda x: 452.
ACU = [(rng.uniform(40, 290), rng.uniform(0, 1), int(rng.integers(0, 3)), rng.uniform(0, 6)) for _ in range(46)]; MUT = [bacteria(g, '#e0a8ff', '#a050d8', '#3a1058') for g in np.linspace(-.7, .7, 5)]; BI = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(40)]


def cova(t):
    """profundidade da cárie e meia largura."""
    return float(chaves(t, [(4.6, 0), (6.6, 34), (8.2, 76), (10.2, 122), (12.2, 158), (13.0, 158)])), float(chaves(t, [(4.6, 14), (6.6, 25), (8.2, 32), (10.2, 48), (12.2, 56), (13, 56)]))


def broca():
    im, al = vazio(90, 330); carne(im, al, [(45, -30, 25, 45, 150, 23), (45, 150, 23, 45, 214, 13)], k=4, tons=['#4a7a9a', '#7ab0cc', '#b8dcec', '#e8f8ff', '#ffffff'], borda='#1c3a50'); tubo(im, [(45, 224), (45, 286)], 7, '#2b3346', '#c8d2e6', '#ffffff'); al |= im.any(2); carne(im, al, [(45, 296, 14, 45, 308, 15)], k=2, tons=['#4a5470', '#7f8aa8', '#aeb9cf', '#dfe8f6'], borda='#1c2236')
    for k in range(-2, 3): cv2.line(im, (45 + k * 6 - 4, 288), (45 + k * 6 + 4, 320), cor('#2b3346').tolist(), 1)
    return im, al
BROCA = broca()
def escova():
    im, al = vazio(460, 150); carne(im, al, [(30, 44, 19, 520, 22, 17)], k=3, tons=['#0f6a8a', '#1fa0c0', '#5ad0e8', '#b8f4ff'], borda='#06303f')
    for k in range(13): x = 22 + k * 12; ret(im, x, 58, 10, 54, ['#ffffff', '#7df3c0', '#ffffff'][k % 3], None, '#8fb8c8'); im[58:112, x:x + 1] = cor('#6a9ab0'); al[58:112, x:x + 11] = True
    return im, al
ESC = escova()


def mundo(t):
    p, w = cova(min(t, 12.9)); im = BASED.copy(); limpa = rampa(t, 13.4, 15.4); res = linear(t, 16.0, 18.4); r2 = YY - SU
    perfil = np.where(r2 < 74, 1 - .25 * np.sin(np.clip(r2 / 74, 0, 1) * pi / 2), .8 + .5 * np.sin(np.clip((r2 - 70) / 90., 0, 1) * pi)) * w * np.clip((p - r2) / 22., 0, 1) ** .5
    toco = np.abs(XX - XC + 0 * YY) + (NV - .5) * 26 * (1 - limpa); buraco = (toco < perfil + (5 if limpa > 0 else 0)) & (r2 >= -1) & (r2 < p + 4 * limpa) if p > 0 else np.zeros((H, W), bool); est = (toco < perfil + 17) & (r2 >= -1) & (r2 < p + 18) & ~buraco if p > 0 else buraco
    for k in range(12):                                                      # sangue na polpa
        y = 700 - (t * 46 + k * 22) % 250; colar(im, HEM[k % 6], XC - 38 + 6 * sen(y / 18.), y)
    dorv = rampa(t, 8.4, 11.5) * (1 - rampa(t, 14.6, 17)); pintura(im, YY > POL, '#ff1a30', (.22 + .2 * sen(t * 11)) * dorv) if dorv > 0 else None
    if 8.6 < t < 14.8:                                                       # nervo gritando
        for k in range(5): y = 450 + ((t * 170 + k * 52) % 250); cv2.ellipse(im, (int(XC + 6 * sen(y / 18.)), int(y)), (5, 7), 0, 0, 360, (255, 255, 255), -1); cv2.ellipse(im, (int(XC + 6 * sen(y / 18.)), int(y) + 5), (5, 5), 0, 0, 360, cor('#ff3a3a').tolist(), -1)
        for k in range(6): g = pi + .35 + k * .49; R = 26 + 7 * sen(t * 16 + k); a, b = XC + cos(g) * R, 446 + sen(g) * R; cv2.line(im, (int(a), int(b)), (int(a + cos(g) * 12), int(b + sen(g) * 12)), cor('#ffe066').tolist(), 3)
    if p > 0:
        pintura(im, est, '#6a3a18', .72 * (1 - limpa)); im[buraco] = cor('#2a100a') if limpa < .5 else cor('#5a0f28'); b = buraco & ~(cv2.erode(buraco.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ((limpa < .5) | (r2 > 4)); im[b] = cor('#7a4a20' if limpa < .5 else '#a87434'); im[buraco & (NV > .6) & (limpa < .4)] = cor('#4a2212')
        if res > 0:                                                          # resina em camadas
            alt = p + 6 - (p + 12) * res; m = buraco & (r2 > alt); q = (r2 // 26).astype(int) % 2; im[m] = cores('#dff0ff', '#c8e2fa')[q][m]; im[m & (np.abs(r2 % 26) < 1.5)] = cor('#9cc0e4'); im[m & (np.abs(r2 - alt) < 3)] = (255, 255, 255); luz = 16.2 < t < 19 and int(t * 5) % 2; luz and pintura(im, m, '#5a8aff', .5)
            if t > 19: pintura(im, m, '#f4faff', .55 * rampa(t, 19, 21))
    # açúcar caindo e bactérias
    for x, f, k, g in ACU:
        a = 3.15 + f * 1.1; y1 = SU[int(x)] - 6; u = linear(t, a, a + .45)
        if u > 0 and t < 5.0 + f * 2.2 and t < 13: s = 5; y = mistura(90, y1, u * u); q = cv2.boxPoints(((x, y), (9, 9), g * 57 + 200 * (1 - u))).astype(np.int32); cv2.fillPoly(im, [q], cor(['#ffffff', '#ffe4f0', '#ffd0e4'][k]).tolist()); cv2.polylines(im, [q], True, cor('#d86a9a').tolist(), 1)
    for a, b, f, fa in BI:
        ini = 4.0 + f * 5.4; fim = 13.3 + (f * 7 % 1) * 1.7; x = XC + a * min(90, 24 + w * 1.05) if b < .4 else XC + a * w * .75; yb = SU[int(np.clip(x, 0, W - 1))]; y = yb - 5 if b < .4 or p < 30 else yb + (p - 14) * (.25 + .75 * b); ator(im, t, MUT, [(ini, (x, yb - 60)), (ini + .5, (x, yb - 5)), (ini + 1.1, (x, y)), (fim, (x, y))], 8, fa)
        if 4.8 < t < 12.6 and t > ini + .8: u = (t * 1.2 + fa) % 1; X1, Y1 = int(x + 6 * sen(fa)), int(y + 5 + 13 * u); cv2.circle(im, (X1, Y1), 2, cor('#c8ff3a').tolist(), -1) if u < .8 else None
    if 13.0 < t < 15.7:                                                      # broca
        y = float(chaves(t, [(13.0, -330), (13.4, 0), (14.4, 88), (15.0, p - 12), (15.3, p - 14), (15.7, -340)])); x = XC + 26 * sen(t * 7) * (13.5 < t < 15.2); por(im, BROCA, x - 45, SU[XC] - 318 + y); 13.4 < t < 15.3 and lascas(im, 13.4 + (t * 2.3) % .8, 13.4, 26, x, SU[XC] + 4, ('#7a4a20', '#f8d89c', '#ffffff'), 1, .7, larg=24, seed=int(t * 2.9))
        if t < 15.4: [cv2.circle(im, (int(XC + 30 + 26 * sen(k * 2.) + 40 * ((t * 2 + k * .2) % 1)), int(SU[XC] - 20 - 70 * ((t * 2 + k * .2) % 1))), 2 + k % 2, cor('#9fe0ff').tolist(), -1) for k in range(12)]
    if 15.9 < t < 18.9:                                                      # luz azul que endurece
        y = -250 * (1 - rampa(t, 15.9, 16.2)) - 270 * rampa(t, 18.5, 18.9); q = np.array([(XC - 9, SU[XC] - 70 + y), (XC + 9, SU[XC] - 70 + y), (XC + 40, SU[XC] + 10), (XC - 40, SU[XC] + 10)], np.int32); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [q], 1); 16.2 < t < 18.5 and pintura(im, (m > 0), '#7ab0ff', .35 + .2 * (int(t * 5) % 2)); tubo(im, [(XC, SU[XC] - 78 + y), (XC + 8, SU[XC] - 150 + y), (XC + 60, SU[XC] - 260 + y)], 17, '#12132a', '#444a70', '#98a2d0')
    if 19.2 < t < 23.4:                                                      # escova com flúor
        x = 22 + 34 * sen((t - 19.2) * 9); y = float(chaves(t, [(19.2, -260), (19.6, 0), (22.9, 0), (23.4, -280)])); por(im, ESC, x, SU[XC] - 104 + y)
        for k in range(34): a = (k * 41 + 9) % W; r = 4 + k % 7; u = rampa(t, 19.6 + k * .02, 20.2 + k * .02) * (1 - rampa(t, 22.6, 23.2)); u > .1 and (cv2.circle(im, (a, int(SU[a] - 6 - k % 9 + 3 * sen(t * 8 + k))), int(r * u) + 1, cor('#8fc8e0').tolist(), -1), cv2.circle(im, (a, int(SU[a] - 6 - k % 9 + 3 * sen(t * 8 + k))), int(r * u), (255, 255, 255), -1))
    if t > 20.4:                                                             # flúor entrando no esmalte
        for k in range(30): x = (k * 47 + 13) % W; u = rampa(t, 20.4 + (k % 9) * .2, 21.2 + (k % 9) * .2); f = 1 - rampa(t, 24.6, 25.8); y = int(SU[x] - 12 + (22 + k % 24) * u); 0 < u and f > 0 and cv2.circle(im, (x, y), 3, cor('#3ad0b0').tolist(), -1); u > .9 and f > .1 and cv2.circle(im, (x, int(SU[x] - 12 + (22 + k % 24) * u)), 1, (255, 255, 255), -1)
        g = (t * 120) % 520 - 60; m = (YY >= SU) & (YY < DEN) & (np.abs(XX - g + (YY - 240) * .5) < 9) & (t > 23.4); pintura(im, m, '#ffffff', .7)
    return im, dict(p=p, w=w)


CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 320, 1.0)), (4.0, (165, 230, 1.45)), (5.4, (165, 240, 1.6)), (6.8, (165, 256, 1.45)), (8.4, (165, 310, 1.3)), (10.4, (165, 350, 1.15)), (12.4, (165, 340, 1.0)), (13.4, (165, 270, 1.05)), (15.6, (165, 290, 1.15)), (16.4, (165, 280, 1.15)), (18.6, (165, 270, 1.15)), (20.0, (165, 240, 1.15)), (22.6, (165, 250, 1.3)), (24.4, (165, 300, 1.0)), (26.2, (165, 330, 1.0))]
RELOGIO = [(4.4, '>', 'CÂMERA LENTA'), (6.4, '>>', 'MINUTOS'), (8.4, '>>', 'SEMANAS'), (11.0, '>>', 'MESES'), (13.0, '>', 'DE MADRUGADA'), (18.9, '>', 'NO DENTISTA'), (23.4, '>>', 'TODO DIA'), (99, '>>', 'MESES DEPOIS')]
ETIQ = [(2.96, 3.8, 'ESMALTE', 'MAIS DURO QUE OSSO', 20, 404, (120, 262)),
        (3.9, 5.2, 'BACTÉRIAS', 'ADORAM AÇÚCAR', 20, 404, (165, 238)),
        (5.4, 7.6, 'ÁCIDO', 'DERRETE O ESMALTE', 20, 404, lambda e, t: (165, 226 + e['p'] * .8)),
        (7.9, 9.15, 'DENTINA', 'MAIS MOLE: CAI RÁPIDO', 20, 404, lambda e, t: (165 + e['w'] * .8, 226 + e['p'] * .96)),
        (9.2, 10.9, 'NERVO', 'AGORA DÓI DE VERDADE', 20, 84, (165, 446)),
        (13.5, 15.4, 'DENTISTA', 'TIRA A PARTE PODRE', 20, 404, lambda e, t: (150, 330)),
        (16.2, 18.4, 'RESINA', 'ENDURECE COM LUZ', 20, 404, (165, 350)),
        (19.8, 21.4, 'ESCOVA', 'TIRA A PLACA', 20, 404, (150, 222)),
        (21.6, 23.4, 'FLÚOR', 'REFORÇA O ESMALTE', 20, 404, (107, 252)),
        (24.0, 25.85, 'DENTE SALVO', 'MAS SEGURA O DOCE!', 20, 404, (165, 262))]
AVISO = (10.95, 13.0, 'NÃO IGNORE|A DOR!'); CLARAO = [10.95]; TREME = [(11.0, 12.6, 2), (13.5, 15.2, 1)]
MUSICA = dict(seed=102, tom=5, bpm=128)
SONS = [(0, 'cai', .8, .28), (.3, 'crac', .9), (.36, 'mola', 1), (.8, 'bacteria', 1), (3.1, 'tique', 1.3, 1.4), (4.2, 'bacteria', 1), (5.0, 'chia', .7, 1.8), (6.9, 'chia', .6, 1.4), (7.4, 'rasga', .5, .8), (8.6, 'choque', .8, 1.2), (9.6, 'impacto', .3), (10.2, 'impacto', .3), (11.0, 'erro', 1), (11.6, 'choque', .8, 1.2), (13.4, 'broca', 1.2, 1.9), (16.2, 'gelo', 1), (17.0, 'gelo', 1), (17.8, 'gelo', 1), (18.6, 'pronto', .8), (19.6, 'raspa', .7, 3.2), (21.2, 'cresce', .9, 1.8), (23.6, 'sobe', 1), (24.0, 'pronto', 1), (28.4, 'cai', .8, .6)]
