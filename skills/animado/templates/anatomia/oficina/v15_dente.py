"""#15 Dente de leite: o alicate puxa antes da hora. Virada: NÃO ARRANQUE ANTES DA HORA! Certo: a raiz é absorvida, ele cai sozinho e o permanente nasce."""
from ferida import *
from cenas import *
from v12_carie import BOCA, BO

NOME, LESAO, DEPOIS = 'Dente de Leite', 'DENTE MOLE', 'MESES DEPOIS'
rng = np.random.default_rng(150)
_q = (np.abs((FX_ - 150) / 158.) ** 2.3 + np.abs((FY_ - 262) / 206.) ** 2.3); FUNDO = BOCA.copy(); _f = _q >= 1; _g = np.arctan2(FY_ - 262., FX_ - 150.); FUNDO[_f] = cores('#4ab8f0', '#6cc8f6')[((_g / (2 * pi) * 18) % 1 > .5).astype(int)][_f]
DB = '#4a3a5a'


def _dente(leite):
    im, al = vazio(FW, FH)
    if leite: carne(im, al, [(134, 300, 17, 130, 372, 17), (166, 300, 17, 170, 372, 17), (150, 306, 22, 150, 372, 24)], k=8, tons=['#b0aec8', '#dcdcec', '#f8f9fd', '#ffffff'], borda=DB)
    else: carne(im, al, [(112, 280, 22, 108, 368, 24), (188, 280, 22, 192, 368, 24), (150, 284, 26, 150, 366, 32)], k=8, tons=['#b8ae9c', '#e4dcc8', '#f8f4e6', '#ffffff'], borda=DB); [cv2.line(im, (x, 262), (x, 274), cor('#cfc4a8').tolist(), 2) for x in (134, 166)]
    al[(FY_ > 374 + 8 * np.sin(FX_ / 14.))] = False; return im, al
LEITE, PERM = _dente(True), _dente(False)
def cara(im, dor_, y=0):
    for x in (137, 163):
        if dor_: cv2.line(im, (x - 6, 318 + y), (x + 5, 323 + y), cor('#2a1a3a').tolist(), 3); cv2.line(im, (x + 5, 323 + y), (x - 6, 328 + y), cor('#2a1a3a').tolist(), 3)
        else: cv2.ellipse(im, (x, 322 + y), (5, 8), 0, 0, 360, cor('#2a1a3a').tolist(), -1); cv2.circle(im, (x - 1, 318 + y), 2, (255, 255, 255), -1)
    cv2.ellipse(im, (150, (346 if dor_ else 337) + y), (9, 7), 0, 180 if dor_ else 0, 360 if dor_ else 180, cor('#2a1a3a').tolist(), 3)


def _alicate(ab):
    """alicate vindo de cima; as pontas fecham em (110, 300)."""
    im, al = vazio(220, 330)
    for s in (-1, 1):
        tubo(im, [(110 - s * 4, 190), (110 - s * (26 + ab), 90), (110 - s * (30 + ab * 1.4), -10)], 27, '#5a0a10', '#e83a3a', '#ffa08a'); a = 20 + ab
        q = [(110 - s * 12, 176), (110 + s * 20, 184), (110 + s * (a + 24), 236), (110 + s * (a + 20), 300), (110 + s * a, 304), (110 + s * (a - 2), 250), (110 + s * 2, 214)]; cv2.fillPoly(im, [np.array(q, np.int32)], cor('#8f9cb8' if s > 0 else '#c8d2e6').tolist()); cv2.polylines(im, [np.array(q, np.int32)], True, cor('#1c2236').tolist(), 2); [cv2.line(im, (int(110 + s * (a - 1)), y), (int(110 + s * (a + 7)), y), cor('#1c2236').tolist(), 2) for y in range(262, 302, 7)]
    cv2.circle(im, (110, 194), 17, cor('#1c2236').tolist(), -1); cv2.circle(im, (110, 194), 14, cor('#dfe8f6').tolist(), -1); cv2.circle(im, (110, 194), 5, cor('#5a6684').tolist(), -1); al |= im.any(2); return im, al
ALI = [tuple(np.concatenate([np.repeat(a[:1], 90, 0), a]) for a in _alicate(v)) for v in (15, 22, 34)]
def ay(te):
    if te < 0: return float(chaves(te, [(-4, -380), (-2.0, -380), (-1.0, -72), (-.5, -78), (0, -48)]))
    return float(chaves(te, [(0, -48), (.26, 26), (.34, 26), (.5, 4), (.7, 14), (.95, 0), (1.2, 8), (1.9, -380)]))


def cena(te):
    im = FUNDO.copy(); novo = -4.1 < te < -2.2; y = ay(te); up = 0
    if .34 < te < 1.25: up = y - 26
    elif te >= 1.25: up = -14 * (1 - rampa(te, 1.25, 1.5)) - 4
    d = (PERM if novo else LEITE)[0].copy(); al = (PERM if novo else LEITE)[1]; cara(d, .3 < te < 15, 6 if not novo else 0)
    a = 5 * sen(te * 26) if .34 < te < 1.3 else 0; s = girar((d, al), a, 150, 372) if a else (d, al)
    if .34 < te < 15:                                                        # gengiva abrindo
        v = rampa(te, .34, .7); cv2.ellipse(im, (150, 372), (36, 15), 0, 0, 360, cor('#8a1028').tolist(), -1); s = s[0], s[1] & (FY_ < 376 - up)
    por(im, s, 0, up)
    if te > .5 and te < 15: [tubo(im, [(116 + k * 17 + 2 * sen(z / 8.), 374 + z) for z in np.arange(0, (46 - (k * 13) % 22) * rampa(te, .5 + k * .1, 1.7 + k * .1), 3)], 5, '#7a0f22', '#d8203a', '#ff8a92') for k in range(5) if te > .75 + k * .1]
    if novo or -2.35 < te < -2.0:
        for k in range(4): u = (te * .8 + k / 4) % 1; x, y0, r = [(98, 280), (200, 268), (172, 250), (120, 340)][k] + (int(10 * sen(u * pi)),); cv2.line(im, (x - r, y0), (x + r, y0), (255, 255, 255), 2); cv2.line(im, (x, y0 - r), (x, y0 + r), (255, 255, 255), 2)
    if -2.35 < te < -2.05: [cv2.circle(im, (150, 320), int(74 * f), cor(c).tolist(), -1) for f, c in ((1, '#ffe066'), (.7, '#ffffff'))]
    if y > -350: por(im, ALI[0 if .24 < te < 1.3 else 1 if te < .24 and te > -.15 else 2], 40, y - 90)
    impacto(im, te, .28, 150, 312, 52, 13); return im


CAM_FORA = [(-4, (150, 318, 1.8)), (-2.8, (150, 312, 1.6)), (-1.6, (150, 250, 1.0)), (1.0, (150, 250, 1.0)), (1.7, (150, 320, 1.7)), (2.4, (150, 336, 2.4))]
ALVO = (150, 344); BATE = (.3, 6); GRITO = (.36, 1.05, 'NHEC!', 18, 22, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro: gengiva, osso, raiz e o dente novo embaixo
XC = 165; GY = 236 + 6 * np.cos((X - XC) / 40.); RN = ruido(W, H, 7, 7, rng)
def _base():
    im = AR.copy(); m = YY >= GY; c = t_celulas(W, H, rng); im[m] = c[m]; d = YY - GY - 40 - 8 * np.sin(X / 13.); k = d > 0; im[k] = cores('#c85a80', '#dc7494', '#ec94ac')[np.digitize(ruido(W, H, 14, 8, rng), [.42, .6])][k]; im[k & (d < 3)] = cor('#8a2a5a'); im[m & (YY < GY + 4)] = cor('#ffd0d4'); im[m & (YY < GY + 1.5)] = cor('#7a2a40')
    b = 344 + 7 * np.sin(X / 30.); o = YY > b; im[o] = t_osso(W, H, rng)[o]; o = YY > b + 26; im[o] = t_esponja(W, H, rng)[o]; im[(YY > b - 3) & (YY < b + 2)] = cor('#e8b85a'); return im
BASE_ = _base()
def _sp(w, h, coroa, tons, serra):
    """dente: coroa em cima, raiz afinando para baixo."""
    im, al = vazio(w, h); c = w / 2; r = c - 6; top = [(c - r * .84, 10), (c - r * .3, 4 if serra else 7), (c, 11 if serra else 6), (c + r * .3, 4 if serra else 7), (c + r * .84, 10)]
    forma(im, al, top + [(c + r, coroa * .5), (c + r * .74, coroa), (c + r * .56, coroa + (h - coroa) * .5), (c + r * .16, h - 6), (c - r * .16, h - 6), (c - r * .56, coroa + (h - coroa) * .5), (c - r * .74, coroa), (c - r, coroa * .5)], tons, DB, int(r), 2)
    yy, xx = np.mgrid[0:h, 0:w]; ra = al & (yy > coroa + 6 * np.cos((xx - c) / r * 1.6)); im[ra] = (im[ra] * np.array([.95, .84, .62])).astype(np.uint8); im[al & (np.abs(yy - coroa - 6 * np.cos((xx - c) / r * 1.6)) < 1.5)] = cor('#a88a5a')
    p = al & (np.abs(xx - c) < np.interp(yy, [coroa * .45, coroa * .75, h - 30], [2, r * .32, 4])) & (yy > coroa * .45); im[p] = cor('#e8506a'); im[p & (np.abs(xx - c) < 2.5)] = cor('#ffd84a'); e = (cv2.dilate(p.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~p; im[e] = cor('#8a1a34'); return im, al
ML = _sp(112, 300, 104, ['#b0aec8', '#dcdcec', '#f8f9fd', '#ffffff'], False); MP = _sp(156, 400, 150, ['#b8ae9c', '#e4dcc8', '#f8f4e6', '#ffffff'], True); ML = np.pad(ML[0], ((80, 80), (80, 80), (0, 0))), np.pad(ML[1], 80); YL, XL = np.mgrid[-80:380, -80:192]; YP, XP = np.mgrid[0:400, 0:156]; ONL = 5 * np.sin(XL / 7.) + 4 * np.sin(XL / 3.1 + 1); COM = [(rng.uniform(-50, 50), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(9)]; HX = [(rng.uniform(-60, 60), rng.uniform(0, 1), int(rng.integers(0, 6)), rng.uniform(0, 6)) for _ in range(90)]; CEL = monte(rng, 90, 240, 224, 330, 7.8, 6.2)


def raiz(t): return float(chaves(t, [(10.4, 300), (15.2, 122)]))
def perm(t): return float(chaves(t, [(10.4, 474), (15.2, 388), (18.4, 372), (23.4, 132)]))
def cola(im, s, x, y, halo, c):
    a = np.zeros((H, W), bool); t = np.zeros((H, W, 3), np.uint8); por(t, s, x, y); a = t.any(2)
    if halo: k = (cv2.dilate(a.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (halo * 2 + 1,) * 2)) > 0) & (YY > GY + 2); im[k] = cor(c); im[k & (cv2.erode(k.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0)] = cor('#8a2a50')
    im[a] = t[a]


def mundo(t):
    im = BASE_.copy(); r = raiz(t); yp = perm(t); up = float(chaves(t, [(4.1, 0), (4.6, -10), (5.0, -3), (5.5, -13), (6.0, -4), (7.2, -8), (7.8, -34), (8.3, -22), (8.8, -48), (9.3, -44), (10.0, 0), (15.2, 0), (15.6, -6)])); ang = 4 * sen(t * 9) if 4.2 < t < 9 else 5 * sen(t * 11) if 14.6 < t < 15.6 else 0; fora = t > 15.6
    cres = float(chaves(t, [(10.4, 176), (15.2, 230), (18.4, 260), (23.4, 400)])); sp = MP[0], MP[1] & (YP < cres + 4 * np.sin(XP / 6.)); cola(im, sp, XC - 78, yp, 9, '#ff9ab8')
    if not fora:
        s = ML[0], ML[1] & (YL < r + ONL); s = girar(s, ang, 136, 280) if ang else s; cola(im, s, XC - 136, 48 + up, 6 + int(-up / 5), '#ff8aa4' if t < 7.6 or t > 9.8 else '#8a1028')
        if t < 10.6:                                                         # fibras que seguram
            for k in range(9):
                for l in (-1, 1): y = 262 + k * 17; w = float(np.interp(y, [230, 330, 428], [44, 32, 10])); x = XC + l * w; roto = 7.7 < t < 9.8 and k % 3 != 1; tubo(im, [(x, y + up), (x + l * (7 if roto else 19), y + (up if roto else 0) + 4)], 3, '#8a3a5a', '#fff0d8', None)
    if 15.6 <= t < 17.0: u = (t - 15.6) / 1.4; s = girar((ML[0], ML[1] & (YL < 122 + ONL)), -200 * u, 136, 140); por(im, s, XC - 136 + 150 * u, 42 - 260 * u + 230 * u * u)
    if 7.7 < t < 10.4 or 15.6 < t < 19:                                      # sangue
        f = 1 - rampa(t, 9.6, 10.4) if t < 11 else 1 - rampa(t, 18, 19)
        for x, a, s, g in HX: a0 = (7.7 if t < 11 else 15.6) + a * 1.2; u = rampa(t, a0, a0 + .7); forte = t < 11; 0 < u and a < f and (forte or a < .5) and colar(im, HEM[s], XC + x * (1.05 if forte else .7) * u, float(GY[XC]) + 4 + (30 * sen(g) + 10) * u * (1 if forte else .4))
    if 4.0 < t < 9.7:                                                        # alicate
        y = float(chaves(t, [(4.0, -340), (4.35, 0), (9.2, 0), (9.7, -340)])); por(im, ALIG, XC - 165, 128 + up + 78 - 300 + y)
    if 4.3 < t < 9.4: [cv2.line(im, (int(XC + 60 * cos(g)), int(420 + 46 * sen(g))), (int(XC + (74 + 7 * sen(t * 17 + g * 3)) * cos(g)), int(420 + 60 * sen(g))), cor('#ffe04a').tolist(), 4) for g in np.linspace(.2, 2.94, 7)] if int(t * 8) % 3 else None
    for k, (x, f, g) in enumerate(COM):                                      # células que comem a raiz
        a = 10.2 + f * .8; y = 128 + r + 8; w = float(np.interp(y, [230, 330, 428], [40, 26, 8])) + 8; x1 = XC + (k - 4) / 4. * w; ator(im, t, COME, [(a, (XC + (60 if x > 0 else -60) + x, 520)), (a + 1.0, (x1, 128 + raiz(a + 1.0) + 6)), (12.6, (XC + (k - 4) / 4. * 24, 128 + raiz(12.6) + 6)), (13.9, (XC + (k - 4) / 4. * 32, 128 + raiz(13.9) + 6)), (15.0, (XC + (k - 4) / 4. * 38, 128 + raiz(15.0) + 6)), (16.2, (XC + (90 if x > 0 else -90), 500))], 7, g)
    if 10.8 < t < 15: [cv2.circle(im, (int(XC - 34 + (k * 17) % 68), int(128 + r + 4 + 20 * ((t * 1.4 + k * .13) % 1))), 2, cor('#fff4d8').tolist(), -1) for k in range(12)]
    gaze(im, GY - 4, t, 16.8, 18.7, XC, 66, .45)
    if 19 < t < 23.4: [cv2.polylines(im, [np.array([(XC + l * 104 - 11, int(y) + 11), (XC + l * 104, int(y)), (XC + l * 104 + 11, int(y) + 11)], np.int32)], False, (255, 255, 255), 4) for l in (-1, 1) for y in (300 - (t * 60) % 44, 344 - (t * 60) % 44, 388 - (t * 60) % 44)]
    if t > 23.2:
        for k in range(5): u = (t * .9 + k / 5) % 1; x, y0, q = [(110, 160), (212, 150), (176, 206), (130, 214), (165, 134)][k] + (int(12 * sen(u * pi)),); cv2.line(im, (x - q, y0), (x + q, y0), cor('#7df3ff').tolist(), 3); cv2.line(im, (x, y0 - q), (x, y0 + q), cor('#7df3ff').tolist(), 3)
    return im, dict(r=128 + r + up, yp=yp, up=up)
COME = MAC
def _alig():
    im, al = vazio(330, 330)
    for s in (-1, 1): a = 45; q = [(165 - s * 10, 60), (165 + s * 40, 90), (165 + s * (a + 44), 170), (165 + s * (a + 38), 300), (165 + s * a, 310), (165 + s * a, 200), (165 + s * 6, 130)]; cv2.fillPoly(im, [np.array(q, np.int32)], cor('#8f9cb8' if s > 0 else '#c8d2e6').tolist()); cv2.polylines(im, [np.array(q, np.int32)], True, cor('#1c2236').tolist(), 3); [cv2.line(im, (165 + s * a, y), (165 + s * (a + 12), y), cor('#1c2236').tolist(), 3) for y in range(214, 306, 11)]; tubo(im, [(165 - s * 8, 74), (165 - s * 40, -20)], 40, '#5a0a10', '#e83a3a', '#ffa08a')
    cv2.circle(im, (165, 92), 30, cor('#1c2236').tolist(), -1); cv2.circle(im, (165, 92), 26, cor('#dfe8f6').tolist(), -1); cv2.circle(im, (165, 92), 9, cor('#5a6684').tolist(), -1); al |= im.any(2); return im, al
ALIG = _alig()


CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 330, 1.0)), (4.4, (165, 300, 1.0)), (6.2, (165, 330, 1.2)), (7.4, (165, 290, 1.0)), (9.6, (165, 290, 1.0)), (11.4, (165, 380, 1.25)), (13.4, (165, 340, 1.2)), (15.2, (165, 290, 1.05)), (17.0, (165, 270, 1.05)), (18.8, (165, 320, 1.0)), (22.0, (165, 310, 1.0)), (24.0, (165, 270, 1.05)), (26.2, (165, 320, 1.0))]
RELOGIO = [(6.8, '>', 'CÂMERA LENTA'), (9.6, '>', 'ANTES DA HORA'), (10.6, '<', 'VOLTANDO'), (13.0, '>>', 'SEMANAS'), (15.4, '>>', 'MESES'), (18.6, '>', 'NA HORA CERTA'), (99, '>>', 'MESES DEPOIS')]
ETIQ = [(2.96, 4.0, 'DENTE DE LEITE', 'RAIZ AINDA COMPRIDA', 20, 404, (165, 330)), (4.6, 5.7, 'FIBRAS', 'SEGURAM A RAIZ', 20, 404, (212, 300)), (5.8, 7.0, 'DENTE NOVO', 'JÁ ESTÁ ESPERANDO', 20, 84, (165, 500)), (10.9, 12.8, 'CÉLULAS COMILONAS', 'DISSOLVEM A RAIZ', 20, 84, lambda e, t: (165, e['r'] + 8)), (13.0, 14.8, 'SEM RAIZ', 'O DENTE FICA MOLE', 20, 404, lambda e, t: (165, e['r'])),
        (15.6, 16.7, 'CAIU!', 'QUASE NÃO SANGRA', 20, 404, (165, 246)), (17.2, 18.5, 'GAZE', 'MORDA POR 10 MINUTOS', 20, 404, (140, 226)), (19.2, 21.2, 'PERMANENTE', 'EMPURRA PRA CIMA', 20, 404, lambda e, t: (165, e['yp'] + 24)), (21.4, 23.2, 'RAIZ NOVA', 'CRESCE JUNTO', 20, 404, lambda e, t: (165, min(390, e['yp'] + 200))), (23.8, 25.85, 'DENTE NOVO', 'CUIDE: É O ÚLTIMO!', 20, 404, (165, 190))]
AVISO = (7.4, 9.5, 'NÃO ARRANQUE|ANTES DA HORA!'); CLARAO = [7.75]; TREME = [(4.4, 6.0, 2), (7.7, 9.0, 5)]
MUSICA = dict(seed=115, tom=6, bpm=120)
SONS = [(0, 'swish', .8, .28), (.3, 'metal', .9), (.36, 'crac', 1), (.55, 'ai', 1), (4.3, 'metal', .8), (4.6, 'estica', 1, .5), (5.4, 'estica', .9, .5), (6.4, 'tique', .7, .7), (7.7, 'rasga', 1.1, .5), (7.9, 'erro', 1), (8.7, 'crac', .8), (9.8, 'zum', .8, .7), (10.9, 'nhac', .8), (11.6, 'nhac', .8), (12.3, 'nhac', .8), (13.0, 'nhac', .8), (13.7, 'nhac', .8), (14.7, 'mola', .8), (15.6, 'mola', 1), (16.0, 'swish', .8), (17.0, 'toc', .7), (18.9, 'cresce', 1.1, 4.3), (23.3, 'sobe', 1), (23.9, 'pronto', 1), (28.4, 'swish', .7, .6)]
