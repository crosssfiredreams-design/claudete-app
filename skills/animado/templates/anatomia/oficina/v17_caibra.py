"""#17 Cãibra na panturrilha: o nervo dispara sem parar e o músculo trava. Virada: NÃO ESTIQUE A PONTA DO PÉ! Certo: puxar o pé pra você."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Cãibra na Panturrilha', 'CÃIBRA', 'MINUTOS DEPOIS'
rng = np.random.default_rng(170)
BX, BY = 96, 300


def _quarto():
    im = fundo(['#4a4aa8', '#5a5cc0', '#7074d4', '#8a90e4'], 330)
    for x in range(12, FW, 40):
        for y in range(16, 320, 40): cv2.circle(im, (x + (y // 40 % 2) * 20, y), 2, cor('#a4aaf4').tolist(), -1)
    ret(im, 164, 36, 108, 118, '#1c2050', '#ffffff', '#c8ccf0'); ret(im, 170, 42, 96, 106, '#241f6a'); cv2.circle(im, (236, 76), 18, cor('#fff4c0').tolist(), -1); cv2.circle(im, (244, 70), 15, cor('#241f6a').tolist(), -1); [cv2.circle(im, p, 1, (255, 255, 255), -1) for p in ((184, 60), (200, 96), (222, 124), (190, 130), (252, 116))]; ret(im, 214, 42, 5, 106, '#ffffff')
    ret(im, 16, 64, 114, 60, '#1c1c34', '#5a5a8a', '#0a0a18')
    for x, d in ((28, '3'), (68, '0'), (94, '0')):                          # relógio 3:00
        for k, (a, b, w, h) in enumerate(((0, 0, 16, 4), (12, 0, 4, 18), (12, 18, 4, 18), (0, 32, 16, 4), (0, 18, 4, 18), (0, 0, 4, 18), (0, 16, 16, 4))):
            if (d == '0' and k != 6) or (d == '3' and k not in (4, 5)): ret(im, x + a, 76 + b, w, h, '#ff4a5a')
    for y in (84, 100): ret(im, 53, y, 5, 5, '#ff4a5a')
    im[330:] = cor('#f4f0ff'); ret(im, 0, 326, FW, 8, '#ffffff', None, '#b8b4dc'); [cv2.line(im, (x, 340), (x - 26, FH), cor('#d8d4f0').tolist(), 3) for x in range(30, 360, 56)]; im[424:] = cor('#e8788a'); ret(im, 0, 420, FW, 7, '#ffb0ba', None, '#a84458'); [ret(im, x, 440 + (x // 30 % 2) * 24, 14, 14, '#ffd0d6') for x in range(10, FW, 30)]; return im
QUA = _quarto()
def _perna(no, pux):
    """perna deitada de bruços; no = caroço da cãibra, pux = pé puxado."""
    im, al = vazio(FW, FH); r = PR; k = no
    a = math.radians(44 - 70 * pux); x, y = 190 + 56 * cos(a), 362 + 56 * sen(a)
    caps = [(-80, 344, 66, 10, 336, 58), (10, 336, 58, 92, 330 - 4 * k, 56), (92, 330 - 4 * k, 56, 164, 350, 34), (164, 350, 34, 194, 358, 29), (194, 358, 29, x, y, 19), (194, 360, 28, 182, 374, 23), (x, y, 19, x + 15 * cos(a), y + 15 * sen(a), 12)]
    if no > .1: caps.append((74, 306 - 20 * no, 30, 108, 306 - 20 * no, 30))                 # o caroço faz parte da mesma pele
    carne(im, al, caps, 'morena', 9, r); return im, al
PR = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; P0 = _perna(0, .35); P1 = [_perna(v, .35 - .5 * v) for v in (.25, .5, .75, 1)]
def raio(im, x, y, k=1.):
    q = np.array([(x - 6 * k, y - 74 * k), (x + 18 * k, y - 74 * k), (x + 6 * k, y - 44 * k), (x + 20 * k, y - 44 * k), (x, y), (x + 2 * k, y - 32 * k), (x - 14 * k, y - 32 * k)], np.int32); cv2.fillPoly(im, [q], cor('#ffe04a').tolist()); cv2.polylines(im, [q], True, cor('#6a3a00').tolist(), 3)


def cena(te):
    im = QUA.copy(); s = ((FX_ - 120) / 190.) ** 2 + ((FY_ - 396) / 13.) ** 2 < 1; im[s] = (im[s] * .82).astype(np.uint8); v = rampa(te, .3, .55) if te > 0 else 0; d = 2 * sen(te * 60) if .3 < te < 2.4 else 0
    p = P0 if v < .1 else P1[min(3, int(v * 4))]; p = p[0].copy(), p[1]
    if v > 0: q = np.hypot((FX_ - 90) / 58., (FY_ - 296) / 40.); pintura(p[0], p[1] & (q < 1), '#e8303f', np.clip(1.15 - q, 0, 1) * .75 * v)
    por(im, p, d, 0); tubo(im, [(-10, 262), (22, 268), (34, 300), (28, 350), (34, 404), (20, 430)], 9, '#7a2440', '#e8788a', '#ffb0ba'); m = FX_ < 24 + 6 * np.sin(FY_ / 17.); m &= FY_ > 262; im[m] = cor('#e8788a'); im[m & ((FX_ // 12 + FY_ // 12) % 3 == 0)] = cor('#ffd0d6')
    if -2.0 < te < .3 or te < -10: y = float(chaves(te, [(-2, -20), (-1.3, 232), (-.6, 226), (0, 246), (.3, 284)])); raio(im, BX, y, 1.15)
    if .35 < te < 2.4:
        for k in range(3): u = (te * 1.6 + k / 3) % 1; [cv2.line(im, (int(BX + (54 + 20 * u) * cos(g)), int(284 + (44 + 16 * u) * sen(g))), (int(BX + (66 + 22 * u) * cos(g)), int(284 + (56 + 18 * u) * sen(g))), cor('#ffe04a').tolist(), 3) for g in (-2.5, -2.0, -1.57, -1.1, -.6)] if k == int(te * 6) % 3 else None
    impacto(im, te, .28, BX, 280, 58, 14); return im


CAM_FORA = [(-4, (112, 320, 1.8)), (-2.8, (116, 312, 1.6)), (-1.6, (150, 252, 1.0)), (.9, (150, 252, 1.0)), (1.6, (104, 300, 1.7)), (2.4, (BX, 296, 2.3))]
ALVO = (BX, 292); BATE = (.3, 6); GRITO = (.34, 1.05, 'TRAVOU!', 146, 206, '#ffe066'); MIRA = 66

# ------------------------------------------------------------ dentro: pele fina e músculo em ação
T = Tecido(171, casca=9, epi=38, derme=50, gord=30, fundo='musculo', suor=(), vaso=0, nervo=0); XC = 165; M0 = 372
FIB = 6; ALT = 44; CAL = [(int(rng.integers(0, FIB)), rng.uniform(0, 1), rng.uniform(-.4, .4), rng.uniform(0, 1)) for _ in range(150)]; SANG = [(rng.uniform(0, 1), rng.uniform(-6, 6), int(rng.integers(0, 6))) for _ in range(40)]


def aperto(t):
    a = float(chaves(t, [(4.1, 0), (4.9, .72), (7.9, .72), (8.7, 1), (10.4, 1), (12.6, .1), (13.4, -.12), (15, 0)])); return a + (.03 * sen(t * 46) if 4.6 < t < 10.6 else 0)
def calcio(t): return float(chaves(t, [(4.1, 0), (4.8, 1), (13.4, 1), (17.6, 0)]))


def sarc(im, y, t, a, h, fase):
    """uma fibra: linhas Z, filamentos grossos (miosina) e finos (actina) que deslizam."""
    L = 92 - 34 * a; y0, y1 = int(y), int(y + h - 5); im[y0:y1] = cor('#a82a48'); im[y0:y0 + 2] = cor('#e8788c'); im[y1 - 2:y1] = cor('#5a0f28'); xs = XC + (np.arange(-6, 7) + fase) * L
    for z in xs:
        if z < -L or z > W + L: continue
        for k in range(4):                                                   # actina presa na linha Z
            yy = y0 + 6 + k * (h - 15) / 3; [cv2.line(im, (int(z), int(yy)), (int(z + s * 32), int(yy)), cor('#ffd06a').tolist(), 2) for s in (-1, 1)]
        cx = z + L / 2
        for k in range(3):                                                   # miosina com cabecinhas
            yy = int(y0 + 6 + (k + .5) * (h - 15) / 3); cv2.line(im, (int(cx - 24), yy), (int(cx + 24), yy), cor('#5a0a3a').tolist(), 5); cv2.line(im, (int(cx - 23), yy), (int(cx + 23), yy), cor('#ff5a9a').tolist(), 3)
            for j in (-20, -13, -6, 6, 13, 20): dx = int(3 * sen(t * 14 + j)) if .05 < abs(a) else 0; cv2.line(im, (int(cx + j), yy), (int(cx + j + dx), yy - 4 if (j // 7 + k) % 2 else yy + 4), cor('#ffc0dc').tolist(), 2)
        cv2.polylines(im, [np.array([(int(z + (2 if i % 2 else -2)), y0 + i * (y1 - y0) // 8) for i in range(9)], np.int32)], False, cor('#2a0a3a').tolist(), 3)


def mundo(t):
    a = aperto(t); inch = 34 * max(0, a) * np.exp(-((X - XC) / 96.) ** 2); topo = T.sup - inch; M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 600], [topo, T.epi - inch, T.gord - inch * .95, T.fun - inch * .9, 600]); im = M.im; tela = np.zeros((H, W, 3), np.uint8); tela[:] = cor('#6a1430')
    for k in range(FIB + 2): sarc(tela, 330 + k * ALT, t, a, ALT, (.5 if k % 2 else 0))
    im2 = np.zeros_like(im); desl = (T.fun - inch * .9 * np.clip(1 - 0 * X, 0, 1)); m = YY > desl + 34; sy = np.clip(YY + (inch * .55)[None], 0, H - 1).astype(int); im2 = tela[sy, XX]; im[m] = im2[m]; e_ = m & (YY < desl + 37); im[e_] = cor('#f4dce8')
    q = lambda x: float(desl[int(np.clip(x, 0, W - 1))] + 17)                # nervo grosso entre gordura e músculo
    tubo(im, [(x, q(x)) for x in range(-6, W + 8, 6)], 17, '#7a5410', '#f0c040', '#fff2a8'); rapido = 4.0 < t < 13.4 * 1.0
    if 3.2 < t < 13.2:
        f = 1 - rampa(t, 11.6, 13.2); n = 7 if t > 4 else 2
        for k in range(n):
            x = (t * (330 if t > 4 else 150) + k * (W + 40) / n) % (W + 40) - 20; f > .15 and (cv2.circle(im, (int(x), int(q(x))), 9, cor('#ff4a2a').tolist(), -1), cv2.circle(im, (int(x), int(q(x))), 5, (255, 255, 255), -1), [cv2.line(im, (int(x), int(q(x)) + 8), (int(x + s * 7), int(q(x)) + 20), cor('#ffe04a').tolist(), 2) for s in (-1, 1)])
    c = calcio(t)
    for k, fx, dy, f in CAL:                                                 # cálcio
        if f < c: y = 330 + k * ALT + 20 + dy * 26; x = fx * W + 7 * sen(t * 5 + f * 40); y1 = y - inch[int(np.clip(x, 0, W - 1))] * .55; y1 > q(x) + 22 and (cv2.circle(im, (int(x), int(y1)), 4, cor('#0a4a5a').tolist(), -1), cv2.circle(im, (int(x), int(y1)), 3, cor('#5af0ff').tolist(), -1), cv2.circle(im, (int(x) - 1, int(y1) - 1), 1, (255, 255, 255), -1))
    if t > 13.2:                                                             # sangue volta entre as fibras
        for k in (1, 3): y = 330 + k * ALT - 2; w = 8 * rampa(t, 13.2, 15.2); w > 2 and tubo(im, [(x, y + 3 * sen(x / 30.)) for x in range(-6, W + 8, 8)], int(w * 2), '#5a0a1c', '#d83048', '#ff8a92'); [colar(im, HEM[s], (u * W + t * 90) % (W + 20) - 10, y + d * w / 10 + 3 * sen(((u * W + t * 90) % (W + 20)) / 30.)) for u, d, s in SANG if w > 6]
    if 4.4 < t < 11: pintura(im, m, '#ff1a30', .16 + .1 * sen(t * 13))
    # mãos: 8-10 empurram a ponta (piora); 10.6-13 puxam
    if 7.5 < t < 10.2: s = 26 * rampa(t, 8.0, 8.7); y = 420 - 330 * 0; [por(im, ST, x, 392) for x in ()]; [seta(im, XC + l * (118 - s), 448, -l) for l in (-1, 1)]
    if 10.6 < t < 13.4: s = 44 * rampa(t, 10.8, 12.4); [seta(im, XC + l * (62 + s), 448, l) for l in (-1, 1)]
    if t > 14.4:                                                             # água e sais
        for k in range(26): u = rampa(t, 14.6 + (k % 9) * .3, 16 + (k % 9) * .3); f = 1 - rampa(t, 20 + (k % 5) * .3, 21 + (k % 5) * .3); x = (k * 61 + 20) % W; y = mistura(290, 350 + (k * 37) % 190, u); u > .02 and f > .1 and (cv2.circle(im, (x, int(y)), 5, cor('#0a4a8a').tolist(), -1), cv2.circle(im, (x, int(y)), 4, cor(('#5ab8ff', '#a4e0ff', '#ffffff')[k % 3]).tolist(), -1))
    return im, dict(topo=topo, q=q)
def seta(im, x, y, l):
    q = np.array([(x + l * 46, y), (x + l * 14, y - 30), (x + l * 14, y - 13), (x - l * 34, y - 13), (x - l * 34, y + 13), (x + l * 14, y + 13), (x + l * 14, y + 30)], np.int32); cv2.fillPoly(im, [q], cor('#ffffff').tolist()); cv2.polylines(im, [q], True, cor('#1c1c44').tolist(), 4)


CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 330, 1.0)), (4.2, (165, 340, 1.1)), (5.4, (165, 420, 1.45)), (7.0, (165, 420, 1.35)), (8.0, (165, 380, 1.0)), (10.4, (165, 380, 1.0)), (12.6, (165, 400, 1.05)), (14.4, (165, 410, 1.3)), (17.4, (165, 420, 1.3)), (20.0, (165, 410, 1.15)), (23.6, (165, 390, 1.05)), (26.2, (165, 340, 1.0))]
RELOGIO = [(4.0, '>', '3 DA MANHÃ'), (7.4, '>', 'CÂMERA LENTA'), (10.4, '>', 'O ERRO'), (13.4, '>', 'O JEITO CERTO'), (17.6, '>', '1 MINUTO'), (21.6, '>>', '3 MINUTOS'), (99, '>>', '10 MINUTOS')]
ETIQ = [(2.96, 3.9, 'NERVO', 'MANDA O MÚSCULO MEXER', 20, 84, lambda e, t: (165, e['q'](165))), (4.2, 5.2, 'CURTO-CIRCUITO', 'DISPARA SEM PARAR', 20, 84, lambda e, t: (165, e['q'](165))), (5.4, 6.4, 'CÁLCIO', 'MANDA APERTAR', 20, 84, (140, 410)), (6.5, 7.6, 'FIBRAS', 'PUXAM E NÃO SOLTAM', 20, 84, (165, 430)),
        (10.8, 12.0, 'PUXE O PÉ', 'NA DIREÇÃO DO JOELHO', 20, 84, (165, 430)), (12.1, 13.6, 'FIBRA ESTICA', 'E O NERVO SE ACALMA', 20, 84, (165, 430)), (14.0, 15.6, 'SANGUE VOLTA', 'TRAZ OXIGÊNIO', 20, 84, (150, 374)), (15.8, 17.6, 'CÁLCIO SAI', 'A FIBRA RELAXA', 20, 84, (210, 440)), (18.0, 20.0, 'ÁGUA E DESCANSO', 'AJUDAM A EVITAR', 20, 84, (142, 424)), (20.6, 22.8, 'ALONGUE', 'ANTES DE DORMIR', 20, 84, (165, 430)), (23.6, 25.85, 'SOLTOU!', 'PODE VOLTAR A DORMIR', 20, 84, (165, 430))]
AVISO = (7.9, 10.0, 'NÃO ESTIQUE|A PONTA DO PÉ!'); CLARAO = [4.1]; TREME = [(4.1, 5.4, 4), (8.4, 10.2, 5)]
MUSICA = dict(seed=117, tom=-4, bpm=128)
SONS = [(0, 'zum', .8, .3), (.3, 'choque', 1.2, .5), (.34, 'crac', .7), (.6, 'ai', 1), (3.2, 'tique', .8, .8), (4.1, 'choque', 1.2, 1.4), (4.4, 'estica', 1, .6), (5.4, 'plaq', .7, .8), (6.0, 'choque', .7, 1.2), (8.2, 'estica', 1.1, .6), (8.4, 'erro', 1), (8.9, 'choque', 1, 1.2), (10.8, 'swish', .8), (11.0, 'estica', 1, 1.2), (12.6, 'mola', .9), (13.4, 'agua', .7, 1.2), (15.0, 'bolhas', .7, 1.4), (16.4, 'sobe', .8), (18.2, 'agua', .5, .8), (20.8, 'cresce', .8, 1.8), (23.7, 'pronto', 1), (28.5, 'zum', .6, 1)]
