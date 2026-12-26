"""#54 Nariz sangrando: bolada rompe a rede de vasinhos da frente. Virada: NÃO INCLINE PRA TRÁS! Certo: cabeça para a frente, apertar a parte mole 10 min, respirar pela boca."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Nariz Sangrando', 'NARIZ', 'DIAS DEPOIS'
rng = np.random.default_rng(540)
BX, BY = 150, 284; ROS = rosto('morena'); BO = bola_fut(48); BOL_ = [girar(BO, a) for a in range(0, 360, 24)]


def _quadra():
    im = campo(rng, 330, arv=()); ret(im, 0, 190, FW, 60, '#5a6a9a', '#8a9acc')
    for y in range(196, 248, 11): [bol(im, x + (y // 11 % 2) * 4, y, 3, ('#ffd84a', '#ff6a5a', '#ffffff', '#5ad8a0', '#ff9ad0')[(x * 7 + y * 3) % 5]) for x in range(3, FW, 9)]
    return im
BG = _quadra()
def cena(te):
    im = BG.copy(); emp = 10 * rampa(te, .28, .34) * (1 - rampa(te, .5, .9)) if te > .2 else 0; r = ROS[0].copy(); al = ROS[1]; q = np.hypot((FX_ - BX) / 46., (FY_ - BY) / 44.)
    if te > .3: pintura(r, al & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .7 * rampa(te, .3, 1.2))
    boca(r, 'o' if te > -1.4 else 'sorri', 352)
    if te > .4:
        for s in (-1, 1): L = (78 if s > 0 else 54) * rampa(te, .4, 1.9); L > 3 and tubo(r, [(BX + s * 12 + 2 * sen(z / 9.), 297 + z) for z in np.arange(0, L, 3)], 7, '#7a0f22', '#d8203a', '#ff8a92')
    for s in (-1, 1): olho(r, 150 + s * 50, 222, .15 if .27 < te < .8 else 1., 'morena', 1 if te > .27 else 0, (0, -5) if -1.6 < te < .3 else (0, 6) if te > .8 else (0, 0))
    por(im, (r, al), treme(te, 5), -emp); x, y = chaves(te, [(-4, (300, -90)), (-1.8, (300, -90)), (0, (214, 176))] if te < 0 else [(0, (214, 176)), (.28, (BX + 4, BY - 8)), (.4, (BX + 4, BY - 8)), (1.1, (330, -60))]); k = 1 + .25 * (te if 0 < te < .3 else 0)
    if y > -80: por(im, BOL_[int(te * 20) % 15], x - 52, y - 52); -.4 < te < .27 and [lin(im, (x + 40 + a * 14, y - 40 + a * 8), (x + 84 + a * 14, y - 84 + a * 8), '#ffffff', 2) for a in (-2, -1, 0, 1, 2)]
    if te > 1: [bol(im, BX + 12, 378 + ((te * 70 + k * 30) % 90), 4, '#d8203a') for k in range(3)]
    if .5 < te < 2.2: [colar(im, ESTR[k % 2], 150 + 110 * cos(te * 3 + k * 1.57), 52 + 20 * sen(te * 3 + k * 1.57)) for k in range(4)]
    impacto(im, te, .28, BX, BY, 70, 15); return im
CAM_FORA = [(-4, (150, 270, 1.8)), (-2.8, (150, 264, 1.6)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (150, BY + 10, 1.7)), (2.4, (150, BY + 14, 2.3))]
ALVO = (BX, BY + 14); BATE = (.3, 9); GRITO = (.34, 1.05, 'BONC!', 24, 80, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro: a cabeça cortada de lado, olhando para a direita
SH = -42; PIV = (126, 480); V0 = (268, 282)
def _cabeca():
    im, al = vazio(W, H); p, b = PELES['morena']; fora = [(136, 66), (206, 82), (250, 132), (258, 186), (256, 218), (276, 252), (312, 284), (302, 304), (272, 306), (284, 326), (268, 340), (282, 356), (270, 376), (268, 404), (232, 432), (196, 446), (192, 500), (196, 720), (48, 720), (52, 520), (40, 420), (12, 300), (14, 190), (60, 96)]
    forma(im, al, fora, p, b, 26, 2); d = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5); m = d > 9; im[m] = cor('#e88a9a'); n = ruido(W, H, 9, 9, rng); im[m & (n > .55)] = cor('#f0a0ac'); im[m & (n < .42)] = cor('#d8748a'); im[(d > 9) & (d < 11)] = cor('#8a3050')
    cr = np.hypot((XX - 128) / 104., (YY - 182) / 100.) + .02 * np.sin(XX / 7.); im[(cr < 1) & m] = cor('#5a3a20'); im[(cr < .98) & m] = cor('#f4ead0'); im[(cr < .98) & m & (n > .56)] = cor('#e0d0a8'); im[cr < .87] = cor('#4a1a3a'); im[cr < .845] = cor('#f4a8b8'); w = np.abs(np.sin(XX / 11. + 2.4 * np.sin(YY / 13.)) + np.sin(YY / 10. + 2 * np.sin(XX / 15.))); im[(cr < .845) & (w < .28)] = cor('#b85a7a'); im[(cr < .845) & (w > 1.5)] = cor('#ffd0d8')
    pol(im, [(292, 299), (276, 262), (256, 232), (224, 238), (176, 262), (150, 288), (146, 322), (200, 312), (262, 306)], '#3a0c24', '#8a2a4a', 3)
    for y, x0, x1 in ((252, 200, 244), (272, 184, 250), (292, 176, 250)): tubo(im, [(x0, y + 6), (x0 + 14, y - 2), ((x0 + x1) / 2, y), (x1, y + 2)], 11, '#7a1a3a', '#e87a94', '#ffb8c8')
    pol(im, [(262, 306), (200, 312), (158, 324), (160, 334), (210, 326), (262, 320)], '#f4ead0', '#8a4a50'); pol(im, [(272, 338), (258, 326), (204, 332), (160, 346), (150, 388), (190, 396), (256, 366)], '#4a0c20', '#8a2a4a', 2); t = np.zeros_like(al); forma(im, t, [(254, 356), (226, 338), (184, 346), (160, 372), (166, 410), (206, 404), (248, 376)], ['#a83a54', '#d8587a', '#f07a94', '#ff9ab0', '#ffc8d4'], '#5a0a24', 20); [ret(im, 256, y, 9, 13, '#ffffff', None, '#8a94b4') for y in (320, 350)]
    tubo(im, [(148, 296), (140, 350), (134, 420), (130, 520), (130, 720)], 25, '#8a2a4a', '#3a0c24', None); tubo(im, [(176, 440), (170, 520), (168, 720)], 21, '#5a7aa0', '#1c2c4a', None); [lin(im, (160, y), (180, y), '#a8c8e8', 4) for y in range(470, 710, 16)]
    [ret(im, 60 + 3 * sen(k), 320 + k * 40, 34, 31, '#f4ead0', '#ffffff', '#8a6a44') for k in range(10)]
    for k in range(7): g = k * .9; tubo(im, [(V0[0] + 16 * cos(g) * u + 4 * sen(u * 7 + k), V0[1] + 15 * sen(g) * u) for u in np.linspace(0, 1, 8)], 2, '#7a0f22', '#ff3a4a', None)
    im[~al] = 0; return im, al
CB = _cabeca(); BG2 = AR.copy(); BG2[330:] = cor('#203864'); BOG = bola_fut(84)


def ang(t): return float(chaves(t, [(3.6, 0), (3.85, 9), (4.4, 0), (7.8, 0), (8.5, 24), (10.2, 24), (11.2, -13), (17.0, -13), (18.4, 0)]))
def gira(p, g): a = math.radians(g); x, y = p[0] - PIV[0], p[1] - PIV[1]; return SH + PIV[0] + x * cos(a) + y * sen(a), PIV[1] - x * sen(a) + y * cos(a)
def pelo(cam, u):
    n = len(cam) - 1; u = min(max(u, 0), .9999) * n; k = int(u); return mistura(cam[k][0], cam[k + 1][0], u - k), mistura(cam[k][1], cam[k + 1][1], u - k)
GARG = [V0, (238, 304), (190, 306), (150, 316), (138, 380), (132, 470), (130, 700)]
def dentro_(g): x, y = gira(V0, g); return x, y


def mundo(t):
    im = BG2.copy(); g = ang(t); s = girar(CB, g, *PIV) if abs(g) > .3 else CB; dx = -10 * rampa(t, 3.72, 3.85) * (1 - rampa(t, 4.0, 4.6)); por(im, s, dx + SH, 0); vx, vy = gira(V0, g); vx += dx
    sang = rampa(t, 4.0, 4.6) * (1 - rampa(t, 12.4, 14.0))
    if 3.9 < t < 21: f = rampa(t, 3.9, 4.3) * (1 - rampa(t, 18, 21)); q = np.hypot(XX - vx, YY - vy) / 30.; pintura(im, (q < 1) & (YY > 0), '#ff2030', np.clip(1.2 - q, 0, 1) * .7 * f); bol(im, vx, vy, 6 * f, '#4a0614')
    if t > 4.0 and sang > 0:
        nx, ny = gira((290, 301), g)
        for k in range(26):
            u = (t * .75 + k / 26.) % 1
            if t - 4.0 < u / .75 or (k / 26.) > sang: continue
            tras = 8.3 < t < 10.6
            if tras: x, y = pelo(GARG, u); x, y = gira((x, y), g)
            elif u < .3: x, y = mistura(vx, nx + dx, u / .3), mistura(vy, ny, u / .3)
            else: v = (u - .3) / .7; x, y = nx + dx + (k % 3 - 1) * 3, ny + 340 * v * v
            colar(im, HEM[k % 6], x, y)
    if 2.9 < t < 4.7: x = float(chaves(t, [(2.95, 480), (3.7, 346), (3.85, 330), (4.0, 334), (4.7, 520)])); por(im, girar(BOG, t * 160), x - 88, 272 - 88 - 30 * (x - 346) / 100. * (t > 4))
    if 8.4 < t < 10.6: x, y = gira((130, 610), g); f = rampa(t, 8.6, 9.2) * (1 - rampa(t, 10.2, 10.6)); [colar(im, HEM[k % 6], x + (k * 7) % 22 - 11, y + 20 - (k // 4) * 7) for k in range(int(28 * f))]
    if 11.0 < t < 17.0:                                                      # dedos apertando a parte mole
        y = float(chaves(t, [(11.0, 260), (11.6, 0), (16.4, 0), (17.0, 260)])); px, py = gira((284, 272), g); por_dedo(im, DP, px + y + 2, py - y * .4)
    if t > 12.0:                                                             # tampão
        for k in range(24): f = (k * .37) % 1; ator(im, t, PLAQ, [(12.0 + f, (vx - 60, vy + 20)), (12.8 + f, (vx + (k % 6 - 2.5) * 5, vy + (k // 6 - 1.5) * 6)), (19.4 + f, (vx + (k % 6 - 2.5) * 5, vy + (k // 6 - 1.5) * 6)), (20.6 + f, (vx - 50, vy + 24))], 0, k, 1.)
        if 13.4 < t < 21: [lin(im, (vx - 18, vy + k * 5), (vx - 18 + 36 * rampa(t, 13.4 + k * .1, 14.4 + k * .1), vy + ((k * 7) % 5 - 2) * 4), '#ffeeb8', 1) for k in range(-3, 4)]
        for k in range(4): ator(im, t, FIBR, [(17.4 + k * .2, (vx - 70, vy + 10)), (18.8, (vx - 14 + k * 9, vy + 12 - (k % 2) * 22)), (21.2, (vx - 12 + k * 8, vy + 10 - (k % 2) * 20)), (22.6, (vx - 80, vy + 10))], 3, k)
        ator(im, t, MAC, [(16.8, (vx - 80, vy + 14)), (18.0, (vx - 6, vy + 4)), (20.4, (vx + 6, vy - 2)), (21.6, (vx - 80, vy + 14))], 5, 1)
    lascas(im, t, 3.86, 44, 240, 290, VERM, 1, .8, larg=20); 4.0 < t < 7.6 and dor_luz(im, t, 4, 7.6, vx, vy, 34, 9)
    if t > 22.4:                                                             # ar entrando livre
        for k in range(8): u = (t * .5 + k / 8.) % 1; x, y = pelo([(290, 330), (248, 300), (198, 300), (138, 304), (106, 330), (124, 450), (126, 640)], u); bol(im, x, y, 4, '#c8f4ff', 1)
    return im, dict(v=(vx, vy), g=g)
DP = dedo_g('clara', -74)
CAM = [(2.2, (165, 300, 1.0)), (3.0, (180, 262, 1.0)), (3.9, (190, 280, 1.1)), (5.0, (225, 320, 1.35)), (7.4, (225, 330, 1.3)), (8.3, (165, 320, 1.0)), (9.6, (165, 420, 1.0)), (10.6, (165, 340, 1.0)), (12.0, (215, 340, 1.15)), (13.6, (255, 326, 1.75)), (17.0, (255, 326, 1.75)), (18.4, (228, 290, 1.75)), (21.6, (228, 290, 1.75)), (23.4, (180, 300, 1.05)), (26.2, (165, 300, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.6, '>', 'CÂMERA LENTA'), (12.4, '>', 'QUEIXO PRA BAIXO'), (17.0, '>>', '10 MINUTOS APERTANDO'), (19.4, '>>', 'HORAS'), (22.4, '>>', 'DIA 3'), (99, '>>', 'DIA 7')]
_v = lambda e, t: e['v']
ETIQ = [(2.96, 3.7, 'NARIZ', 'CHEIO DE VASINHOS', 20, 404, _v), (4.4, 5.9, 'ESTOUROU!', 'A REDE BEM NA FRENTE', 20, 84, _v), (6.0, 7.7, 'SANGUE', 'ASSUSTA, MAS É POUCO', 20, 404, _v), (10.7, 11.9, 'CABEÇA PRA FRENTE', 'O SANGUE SAI, NÃO DESCE', 10, 404, _v), (12.2, 14.2, 'APERTE A PARTE MOLE', 'E RESPIRE PELA BOCA', 10, 404, _v), (14.5, 16.4, 'PLAQUETAS', 'FAZEM A TAMPA', 20, 84, _v), (16.7, 18.8, 'PASSOU DE 20 MINUTOS?', 'VÁ AO HOSPITAL', 10, 404, _v), (19.2, 21.2, 'FIBROBLASTOS', 'CONSERTAM O VASINHO', 20, 84, _v), (23.6, 25.85, 'RESPIROU!', 'NÃO CUTUQUE A CASQUINHA', 10, 404, _v)]
AVISO = (8.0, 10.4, 'NÃO INCLINE|PRA TRÁS!'); CLARAO = [3.8]; TREME = [(3.8, 4.7, 7)]
MUSICA = dict(seed=154, tom=1, bpm=120)
SONS = [(0, 'swish', 1, .28), (.3, 'impacto', 1.1), (.34, 'mola', .9), (.5, 'ai', 1), (3.0, 'swish', .9, .6), (3.82, 'impacto', 1.2), (4.0, 'rasga', .8, .4), (4.6, 'bolhas', 1, 2.4), (8.0, 'estica', .7, .5), (8.4, 'erro', 1), (8.8, 'bolhas', 1, 1.4), (10.7, 'swish', .7), (11.6, 'toc', .9), (12.4, 'tique', .7, 2.6), (13.0, 'plaq', 1, 1.4), (14.0, 'fios', 1, 1.2), (18.0, 'nhac', .9), (19.0, 'cresce', 1, 2.6), (22.6, 'swish', .8, .8), (23.4, 'sobe', .9), (23.9, 'pronto', 1), (28.6, 'swish', .8, .8)]
