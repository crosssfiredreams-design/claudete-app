"""#7 Farpa no dedo: a lasca entra torta, incha, cutucar quebra e empurra. Virada: NÃO CUTUQUE! Certo: pinça limpa no mesmo ângulo."""
from base import *

NOME, LESAO, DEPOIS = 'Farpa no Dedo', 'FARPA', 'DIAS DEPOIS'
rng = np.random.default_rng(77)
VX, VY = 124, 336                                                            # ponto do dedo


# ------------------------------------------------------------ fora: varanda com corrimão de madeira
def _varanda():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 240, ['#ff9a6a', '#ffb27a', '#ffcb8e', '#ffe0a8', '#fff0c8']); cv2.circle(im, (72, 170), 34, cor('#fff8dc').tolist(), -1); cv2.circle(im, (72, 170), 27, (255, 255, 255), -1)
    for x, y, r in ((190, 70, 15), (246, 110, 12), (40, 84, 11)): nuvem(im, x, y, r, '#ffeedd')
    for base_, amp, f, c, c2 in ((206, 22, 40, '#b8708c', '#d08aa0'), (236, 14, 26, '#7a5a8c', '#9474a4'), (270, 9, 17, '#3f6a5a', '#5a8a6c')):
        for x in range(FW): a = int(base_ - amp * sen(x / f + base_)); im[a:380, x] = cor(c); im[a:a + 3, x] = cor(c2)
    im[380:] = cor('#2f5448')
    for _ in range(60): x, y = int(rng.integers(0, FW)), int(rng.integers(290, FH)); cv2.circle(im, (x, y), int(rng.integers(5, 12)), cor(['#3f7a5a', '#2f6448', '#58986a'][int(rng.integers(0, 3))]).tolist(), -1)
    for x in (30, 118, 206, 294): ret(im, x - 9, 400, 18, 110, '#a86434', '#e8a868', '#5a2c12'); im[400:, x - 9:x - 6] = cor('#d08a50'); im[400:, x + 6:x + 9] = cor('#6a3818')
    n = ruido(FW, 64, 46, 1.5, rng); t = cores('#b87440', '#cf8c54', '#9c5c30')[np.digitize(n, [.42, .6])]; t[np.abs((n * 10) % 1 - .5) < .07] = cor('#70401e'); im[352:416] = t; im[352:356] = cor('#f0b880'); im[410:416] = cor('#5a2c12')
    for x, y in ((70, 384), (230, 392)): cv2.ellipse(im, (x, y), (13, 6), 0, 0, 360, cor('#70401e').tolist(), 2); cv2.ellipse(im, (x, y), (5, 2), 0, 0, 360, cor('#4a2410').tolist(), -1)
    for x, L in ((24, 9), (52, 12), (176, 10), (206, 14), (262, 9)): cv2.fillPoly(im, [np.array([(x, 354), (x + 7, 354), (x - L // 2, 354 - L)], np.int32)], cor('#cf8c54').tolist())
    return im
VAR = _varanda()


def lasca(comp, r, cs=('#5a2c12', '#8f5428', '#c08048', '#e8b478')):
    """lasca deitada: ponta na esquerda, em (0, r+3)."""
    h = 2 * r + 7; im, al = vazio(comp, h); yy, xx = np.mgrid[0:h, 0:comp]; raio = np.minimum(r, .5 + xx / comp * r * 2.4) + .8 * np.sin(xx / 6.); al = np.abs(yy - h // 2) <= raio; n = ruido(comp, h, 14, .9, np.random.default_rng(4))
    im[al] = cores(*cs[1:])[np.digitize(n - (yy - h / 2) / h * .5, [.42, .62])][al]; im[al & (np.abs((n * 8) % 1 - .5) < .07)] = cor(cs[0]); b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#2e1406'); return im, al
def deitar(s, ang, lado=900):
    """põe a ponta da lasca no centro de um quadro grande e gira."""
    im, al = vazio(lado, lado); c = lado // 2; h, w = s[1].shape; w = min(w, lado - c); im[c - h // 2:c - h // 2 + h, c:c + w] = s[0][:, :w]; al[c - h // 2:c - h // 2 + h, c:c + w] = s[1][:, :w]; return girar((im, al), ang, c, c)
L_FORA = deitar(lasca(70, 5), 209, 200)                                      # ponta para cima e para a direita, raiz na madeira


def _dedo():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1
    for a, b in ((46, 0), (30, 1)): carne(im, al, [(330, 60 + b * 30, 34, 236 + b * 14, 190 + b * 26, 26), (236 + b * 14, 190 + b * 26, 26, 250 + b * 10, 236 + b * 10, 21)], 'morena', 4)
    carne(im, al, [(330, 20, 48, 214, 180, 31), (214, 180, 31, 140, 306, 27), (140, 306, 27, 132, 318, 25)], 'morena', 6, r); p = PELES['morena'][0]
    for k in range(3): cv2.line(im, (196 + k * 5, 178 + k * 5), (214 + k * 5, 190 + k * 5), cor(p[1]).tolist(), 1)
    for k in range(4): cv2.ellipse(im, (138, 312), (6 + k * 5, 4 + k * 4), -55, 20, 200, cor(p[2]).tolist(), 1)                                  # digital
    carne(im, al, [(112, 296, 7, 142, 246, 11)], k=3, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34'); return im, al
DEDO = _dedo()


def desl(te):
    if te < 0: return chaves(te, [(-4, (0, -46)), (-2.4, (0, -46)), (-1.4, (150, -90)), (0, (84, 2))])
    if te < .3: u = te / .3; return np.array([84 * (1 - u), 2 + 6 * u])
    return chaves(te, [(.3, (0, 8)), (.42, (-6, 8)), (.9, (4, -40)), (1.4, (0, -46))])


def cena(te):
    im = VAR.copy(); dx, dy = desl(te); m = ((FX_ - 146 - dx) / 40.) ** 2 + ((FY_ - 356) / 4.) ** 2 < 1; im[m] = (im[m] * .6).astype(np.uint8)
    preso = te > .3; f = 1 if te > 0 else 1 - rampa(te, -3.2, -2.4); d = DEDO[0].copy()
    if te > .3 or te < -2.4: q = np.hypot((FX_ - VX - 6) / 26, (FY_ - VY + 14) / 24); pintura(d, DEDO[1] & (q < 1), '#e8303f' if te > 0 else '#f0a090', np.clip(1.2 - q, 0, 1) * (.7 if te > 0 else .4) * f * (rampa(te, .3, 1.4) if te > 0 else 1))
    if not preso: por(im, L_FORA, 112 - 100, 326 - 100)               # espetada na madeira, esperando
    if preso: por(im, L_FORA, 128 + dx - 100, 322 + dy - 100)
    por(im, (d, DEDO[1]), dx, dy)
    if preso:                                                                # a parte de dentro aparece por baixo da pele + gota de sangue
        a, b = int(VX + dx), int(VY + dy - 16); cv2.line(im, (a - 1, b + 2), (a + 20, b - 10), cor('#7a2a1a').tolist(), 5); cv2.line(im, (a - 1, b + 2), (a + 18, b - 9), cor('#b0603a').tolist(), 2); r = int(5 * rampa(te, .7, 1.8)); r and (cv2.circle(im, (a, b + 3), r + 1, cor('#7a0f22').tolist(), -1), cv2.circle(im, (a, b + 3), r, cor('#d8203a').tolist(), -1), cv2.circle(im, (a - 1, b + 1), max(1, r // 3), cor('#ff9aa4').tolist(), -1))
    if -.9 < te < .3:
        for k in range(8): y = 250 + k * 13; x = int(150 + dx + 60 + (k * 37) % 60); cv2.line(im, (x, y), (x + 26 + k * 5 % 20, y), cor('#fff6e0').tolist(), 1)
    impacto(im, te, .28, 122, 330, 36, 12); return im


CAM_FORA = [(-4, (132, 270, 2.1)), (-2.8, (134, 268, 1.8)), (-1.6, (152, 262, 1.0)), (.7, (152, 262, 1.0)), (1.5, (130, 272, 1.9)), (2.4, (128, 274, 2.7))]
ALVO = lambda te: (VX + 4, VY - 14 + desl(te)[1]); BATE = (.3, 4); GRITO = (.36, 1.1, 'FINC!', 30, 120, '#ff4a3a'); MIRA = 50

# ------------------------------------------------------------ dentro
T = Tecido(41, casca=16, epi=62, derme=104, gord=76, suor=(20, 312)); ANG = math.radians(33); CA, SA_ = cos(ANG), sen(ANG); EX, EY = 116, 246    # entrada; vai para a direita e para baixo
U = (XX - EX) * CA + (YY - EY) * SA_; V_ = -(XX - EX) * SA_ + (YY - EY) * CA   # ao longo / atravessado
L_IN = lasca(330, 11); L_IN = (np.ascontiguousarray(L_IN[0][:, ::-1]), np.ascontiguousarray(L_IN[1][:, ::-1]))                                 # ponta na direita
def _girada():
    im, al = vazio(900, 900); h, w = L_IN[1].shape; im[450 - h // 2:450 - h // 2 + h, 450 - w:450] = L_IN[0]; al[450 - h // 2:450 - h // 2 + h, 450 - w:450] = L_IN[1]; return girar((im, al), -33, 450, 450)
L_IN = _girada(); CEL = monte(rng, 90, 290, 226, 380, 7.6, 6); FIO = fios(rng, 26, 110, 236, 46)
RECEP = [(60, 300), (104, 316), (214, 300), (262, 306), (290, 296)]
PLQ = [(rng.uniform(0, 1), rng.uniform(-9, 9), int(rng.integers(0, 6)), rng.uniform(0, 1)) for _ in range(60)]


def recorta(s, m): return s[0], s[1] & m


def mundo(t):
    fim = 122.; ent = float(chaves(t, [(3.05, -150), (3.5, -12), (3.8, 10), (4.5, fim), (8.7, fim), (9.1, fim + 26), (10.9, fim + 26), (11.5, fim + 8), (12.4, -40), (12.8, -330)]))
    incha = 12 * rampa(t, 5.6, 8.4) * (1 - rampa(t, 15.5, 20)); afun = 13 * rampa(t, 3.5, 3.8) * (1 - rampa(t, 3.9, 4.5)); topo = T.sup - incha * np.exp(-((X - 170) / 88.) ** 2) + afun * np.exp(-((X - EX) / 26.) ** 2)
    k_ = topo - T.sup; M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun], [topo, T.epi + k_ * .7, T.gord + k_ * .2, T.fun]); im = M.im; furo = 3.8 < t; corrente(im, t, M, T.vy, vel=46 + 30 * (6 < t < 15))
    verm = rampa(t, 4.6, 8.4) * (1 - rampa(t, 16, 21)); pintura(im, YY >= topo, '#ff2f45', np.clip(1.1 - np.hypot((XX - 178) / 108., (YY - 296) / 96.), 0, 1) * .5 * verm)
    for x, y in RECEP:                                                       # sensores do dedo
        y = M.y(x, y); p = 1 + .25 * max(0, sen(t * 14 + x)) * (4 < t < 7.2)
        for r, c in ((9, '#7a5a10'), (7, '#fff2a0'), (4, '#f0c93a'), (2, '#7a5a10')): cv2.ellipse(im, (int(x), int(y)), (int(r * p * .8), int(r * p)), 0, 0, 360, cor(c).tolist(), -1)
    dor(im, t, 3.9, 7.4, M, T.ny, 190); dor(im, t, 9.0, 10.8, M, T.ny, 200)
    prof = fim + (26 if t > 9.1 else 0); cura = rampa(t, 16.8, 23.2); aberto = furo and cura < 1; atual = min(ent, prof) if t < 11 else prof
    lim = atual * (1 - cura); alt = 12.5 if t < 12.6 else 12.5 - 3 * rampa(t, 12.6, 13.6); buraco = (np.abs(V_ + 1.4 * np.sin(U / 8)) < alt * np.clip((atual + 6 - U) / 22., 0, 1)) & (U < lim) & (U > -40) & (YY >= topo) if aberto else np.zeros((H, W), bool)
    if t > 16.8: m = (np.abs(V_ + 1.4 * np.sin(U / 8)) < 12.5) & (U >= lim) & (U < prof) & (YY >= topo); pintura(im, m, '#ffb8c4', .5 * (1 - rampa(t, 23.4, 26)))
    if aberto:
        b = cv2.dilate(buraco.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; im[b & (YY > topo)] = cor('#5c0d22'); encher(im, t, buraco & (U < (400 if t > 12.6 else ent)), CEL, HEM if t < 15.8 else HEM_SECA, linear(t, 4.2, 5.4), 1 - rampa(t, 14.4, 15.4), '#6d0d24')
        if t > 13.9: rede(im, t, 14.9, FIO, np.maximum(topo, EY + (X - EX) * math.tan(ANG) - 13), np.maximum(topo + 1, np.minimum(EY + (X - EX) * math.tan(ANG) + 13, 400)) * (X < EX + lim * CA) + 0., 1.1, 19) if t < 19 else None
        for u0, v, g, f in PLQ:
            a = rampa(t, 13.9 + f, 14.6 + f); uu, vv = u0 * 60 - 4, v
            if a > 0 and uu < lim: colar(im, PLAQ[g], EX + uu * CA - vv * SA_ - 60 * (1 - a), max(topo[EX] + 3, EY + uu * SA_ + vv * CA) - 60 * (1 - a))
        if 12.4 < t < 14.4: g = 13 * rampa(t, 12.4, 12.9) * (1 - rampa(t, 13.7, 14.3)); m = ((XX - EX) / 19.) ** 2 + ((YY - topo - 2) / max(1., g)) ** 2 < 1; m &= YY < topo + 2; im[m] = cor('#c41a38'); im[m & (YY < topo - g * .55)] = cor('#ff8a92')
        if t > 16.0: s = rampa(t, 16.0, 17.0) * (1 - rampa(t, 22.6, 23.2)); m = ((XX - EX - 2) / (17. * max(.05, s))) ** 2 + ((YY - topo - 2) / (9. * max(.05, s))) ** 2 < 1; im[m] = CROSTA[m]
    qb = 9.05 < t                                                            # depois de cutucar, a lasca racha
    if t < 12.85:
        s = L_IN; por(im, s, EX + ent * CA - 450, EY + ent * SA_ - 450)
        if qb and t < 12.8:
            for a in (46, 78): x, y = EX + (ent - a) * CA, EY + (ent - a) * SA_; cv2.line(im, (int(x + 9 * SA_), int(y - 9 * CA)), (int(x - 7 * SA_ + 3), int(y + 7 * CA)), cor('#2e1406').tolist(), 2)
    if qb:
        for k in range(5):                                                   # caquinhos que ficam
            x, y = EX + (92 + k * 11) * CA + 7 * sen(k * 3.), EY + (92 + k * 11) * SA_ - 9 * cos(k * 2.); f = 16.2 + k * .35
            if t < f: cv2.rectangle(im, (int(x), int(y)), (int(x) + 5, int(y) + 2), cor('#e8b478').tolist(), -1); cv2.rectangle(im, (int(x) - 1, int(y) - 1), (int(x) + 6, int(y) + 3), cor('#2e1406').tolist(), 1)
    for k in range(10):                                                      # bactérias da madeira
        x, y = EX + (14 + k * 10.5) * CA + 13 * sen(k * 2.3), EY + (14 + k * 10.5) * SA_ + 14 * cos(k * 1.7); a = 5.0 + k * .14; y = max(y, topo[int(x)] + 8); ator(im, t, BAC, [(a, (x, y)), (14.9 + k * .16, (x, y))], 8, k)
    if 8.2 < t < 10.6: y = float(chaves(t, [(8.2, -240), (8.65, 0), (9.0, 26), (9.3, 8), (9.6, 26), (9.9, 6), (10.1, 10), (10.6, -260)])); por(im, AGULHA, EX + 8 - 29, topo[EX] - 322 + y)
    lascas(im, t, 9.0, 26, EX + 8, T.sup[EX], ('#e8b478', '#c41a38', '#f2c98c'), .9, .7, larg=10)
    if 10.7 < t < 13.0:                                                      # pinça no mesmo ângulo
        c = float(chaves(t, [(10.7, 210), (11.3, 0), (11.5, 0)])); g = ent - 178; x, y = EX + g * CA - c * CA, EY + g * SA_ - c * SA_; por(im, PINCA, x - 260, y - 260)
    lascas(im, t, 3.8, 24, EX, T.sup[EX] + 4, ('#f2c98c', '#f08fb0', '#c41a38'), .7, .7, larg=12, seed=3); agua(im, t, 13.0, 14.1, topo)
    for k in range(6): x = 130 + k * 26; ator(im, t, NEU, [(6.4 + k * .15, (x, T.vy(x))), (7.8 + k * .1, (EX + (40 + k * 16) * CA - 20 * SA_ * (1 if k % 2 else -1), EY + (40 + k * 16) * SA_ + 21 * CA * (1 if k % 2 else -1))), (15.6 + k * .1, (EX + (34 + k * 17) * CA - 15 * SA_ * (1 if k % 2 else -1), EY + (34 + k * 17) * SA_ + 16 * CA * (1 if k % 2 else -1))), (17.2, (x, T.vy(x)))], 7, k)
    for k in range(3): x = 150 + k * 50; ator(im, t, MAC, [(15.0 + k * .15, (x, T.vy(x))), (16.3 + k * .3, (EX + (96 + k * 17) * CA, EY + (96 + k * 17) * SA_ + (-12 if k == 1 else 10))), (18.2, (EX + (70 + k * 22) * CA, EY + (70 + k * 22) * SA_ + 14)), (19.6, (x, T.vy(x)))], 6, k)
    for k in range(6): u = 130 - k * 24; a = 17.2 + k * .75; x, y = EX + u * CA, EY + u * SA_; ator(im, t, FIBR, [(a, (x + 40, y + 60)), (a + .8, (x + 8, y + 18)), (a + 2, (x - 10, y + 12)), (a + 2.8, (x + 30, y + 66))], 3, k)
    return im, dict(topo=topo, ent=ent, lim=lim)


CROSTA = t_pedras(W, H, rng, 8, 5, ['#7a3420', '#8f4327', '#5f2618', '#a65a34'], '#32110b')
def _ag():
    im, al = vazio(60, 330); cv2.fillPoly(im, [np.array([(22, 0), (36, 0), (35, 230), (29, 324), (23, 230)], np.int32)], cor('#b9c4d8').tolist()); al |= im.any(2); im[:, 24:27][al[:, 24:27]] = 255; b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#2b3346'); return im, al
AGULHA = _ag()
def _pi():
    a = pinca(); im, al = vazio(520, 520); im[260 - 296:, ] if False else None; im[0:264, 200:320] = a[0][32:296]; al[0:264, 200:320] = a[1][32:296]; return girar((im, al), 90 - 33 - 8, 260, 260)
PINCA = _pi()

P = lambda u, v=0: (EX + u * CA - v * SA_, EY + u * SA_ + v * CA)
CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 330, 1.0)), (3.8, (140, 262, 1.4)), (4.6, (165, 290, 1.3)), (6.0, (170, 300, 1.15)), (7.8, (170, 290, 1.4)), (8.7, (160, 270, 1.05)), (10.4, (165, 280, 1.15)), (11.4, (150, 260, 1.05)), (12.8, (150, 260, 1.05)), (14.2, (140, 280, 1.4)), (15.6, (160, 285, 1.4)), (17.0, (180, 300, 1.45)), (20.0, (165, 290, 1.35)), (22.6, (160, 280, 1.4)), (24.4, (165, 300, 1.1)), (26.2, (165, 330, 1.0))]
RELOGIO = [(4.7, '>', 'CÂMERA LENTA'), (6.3, '>>', 'SEGUNDOS'), (8.2, '>>', 'HORAS'), (10.6, '>', 'CÂMERA LENTA'), (12.9, '>', 'DO JEITO CERTO'), (14.2, '>', 'LAVANDO'), (16.9, '>>', 'HORAS'), (20.4, '>>', 'DIA 2'), (99, '>>', 'DIA 5')]
ETIQ = [(2.96, 3.75, 'PONTA DO DEDO', 'CHEIA DE NERVOS', 20, 404, (214, 300)),
        (3.8, 5.0, 'LASCA SUJA', 'ENTRA DE LADO', 20, 404, lambda e, t: P(e['ent'] - 30)),
        (5.2, 6.5, 'SENSORES', 'POR ISSO DÓI TANTO', 20, 404, (262, 304)),
        (6.7, 8.2, 'BACTÉRIAS', 'VIERAM NA MADEIRA', 20, 84, (150, 262)),
        (11.2, 12.9, 'PINÇA LIMPA', 'NO MESMO ÂNGULO', 20, 404, lambda e, t: P(max(e['ent'] - 170, -110))),
        (13.0, 14.1, 'ÁGUA E SABÃO', 'FAZEM A LIMPEZA', 20, 84, lambda e, t: (150, e['topo'][150] - 12)),
        (14.2, 15.4, 'PLAQUETAS', 'FECHAM A PORTA', 20, 404, P(20)),
        (15.6, 17.4, 'MACRÓFAGOS', 'COMEM OS CAQUINHOS', 20, 84, P(110)),
        (18.4, 20.6, 'COLÁGENO NOVO', 'PREENCHE O TÚNEL', 20, 404, lambda e, t: P(e['lim'] + 16)),
        (21.4, 23.2, 'PELE NOVA', 'EMPURRA A CASQUINHA', 20, 84, lambda e, t: (120, e['topo'][120] + 4)),
        (24.0, 25.85, 'DEDO NOVO', 'NEM MARCA FICOU', 20, 404, lambda e, t: (130, e['topo'][130] + 14))]
AVISO = (8.4, 10.4, 'NÃO CUTUQUE!'); CLARAO = [9.0]; TREME = [(3.8, 4.4, 2), (9.0, 10.0, 3)]
MUSICA = dict(seed=47, tom=-3, bpm=120)
SONS = [(0, 'raspa', 1, .3), (.3, 'toc', 1), (.36, 'ai', 1), (3.0, 'swish', .8), (3.5, 'estica', 1, .3), (3.8, 'rasga', 1, .6), (5.0, 'choque', .6, 1.0), (6.6, 'bacteria', 1), (7.6, 'nhac', .7), (8.2, 'swish', 1), (9.0, 'crac', .8), (9.02, 'erro', .9), (9.6, 'toc', .8), (11.3, 'metal', .7), (11.6, 'estica', 1, .8), (12.4, 'mola', 1.2), (12.5, 'pronto', .8), (13.0, 'agua', 1, 1.2), (13.9, 'plaq', 1, 1.2), (14.9, 'fios', .9, 1), (16.3, 'nhac', 1), (16.8, 'nhac', 1), (17.4, 'nhac', 1), (18.0, 'cresce', 1, 4.8), (23.2, 'pronto', 1), (29.2, 'raspa', .8, .8)]
