"""#62 Pimenta na boca: a capsaicina engana o nervo do calor. Virada: NÃO BEBA ÁGUA! Certo: leite (a caseína carrega a capsaicina embora)."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Pimenta na Boca', 'LÍNGUA', 'MINUTOS DEPOIS'
rng = np.random.default_rng(620); ROS = rosto('morena'); BX, BY = 150, 346


def _rest():
    im = parede('#f0b85a', '#e8ac4c', 400, None, rng, 30); [pol(im, [(x, 20), (x + 34, 20), (x + 17, 58)], c) for x, c in zip(range(-6, FW, 38), ('#e8404a', '#3aa85a', '#ffffff') * 3)]; ret(im, 0, 16, FW, 4, '#5a3214'); ret(im, 0, 410, FW, 90, '#c8404a'); [ret(im, x, 410 + y, 20, 20, '#ffffff') for y in range(0, 90, 20) for x in range((y // 20 % 2) * 20, FW, 40)]; return im
BG = _rest()
def _pim():
    """pimenta na diagonal; ponta em (12, 28)."""
    im, al = vazio(190, 150); t = ['#7a0a10', '#b81420', '#e8303a', '#ff7a6a', '#ffd0c0']; forma(im, al, [(12, 28), (44, 30), (92, 44), (130, 70), (146, 100), (128, 116), (98, 104), (60, 72), (28, 48)], t, '#3a0408', 26); c = np.zeros_like(al); forma(im, c, [(118, 96), (138, 82), (156, 96), (150, 114), (134, 122), (120, 114)], ['#1c5a1c', '#3a9a34', '#7ad85a', '#d0ffa8'], '#0a2a0a', 12); tubo(im, [(146, 108), (164, 122), (170, 140)], 8, '#0a2a0a', '#3a9a34', '#9af07a'); return pronto(im, al | c)
PM = _pim()
def fogo(im, x, y, L, t, r=26):
    for c, k in (('#c8200a', 1.), ('#ff7a1a', .76), ('#ffd84a', .5), ('#fffbe0', .24)):
        q = [(x - r * .5 * k, y)] + [(x - r * k * (1 + .5 * j / 5.) + 5 * sen(t * 16 + j * 2), y + L * k * j / 6.) for j in range(1, 6)] + [(x + 5 * sen(t * 13), y + L * k)] + [(x + r * k * (1 + .5 * j / 5.) + 5 * sen(t * 14 + j * 3), y + L * k * j / 6.) for j in range(5, 0, -1)] + [(x + r * .5 * k, y)]; pol(im, q, c)
def cena(te):
    im = BG.copy(); r = ROS[0].copy(); al = ROS[1]; q = te > .3; v = rampa(te, .3, 1.2) if q else 0
    if q: pintura(r, al & (FY_ > 170), '#ff2018', np.clip((FY_ - 165) / 130., 0, 1) * .62 * v)
    for s in (-1, 1): olho(r, 150 + s * 50, 220, 1.15 if q else .95, 'morena', 1 if q else 0, (0, 0) if q else (3, 6) if te > -1.6 else (0, 0))
    ab = te > -1.4
    if ab: elp(r, BX, BY + 4, 38, 30, '#5a1424'); elp(r, BX, BY + 4, 34, 26, '#2a0610'); ret(r, BX - 24, BY - 20, 48, 9, '#ffffff'); elp(r, BX, BY + 18, 24, 14, '#e8405a' if q else '#e8687a'); lin(r, (BX, BY + 10), (BX, BY + 28), '#a8283e', 2)
    else: boca(r, 'sorri', 350)
    if q: [elp(r, 150 + s * (74 + (k * 7) % 14), 200 + ((te * 60 + k * 44) % 130), 4, 7, '#8ad8ff') for s in (-1, 1) for k in range(3)]
    por(im, (r, al), treme(te, 3), 0); x, y = chaves(te, [(-4, (330, 380)), (-2, (330, 380)), (-1, (214, 352)), (-.5, (222, 354)), (0, (186, 350)), (.28, (BX - 4, BY + 6)), (.6, (BX + 10, BY + 8)), (1.0, (330, 400))])
    if x < 310: por(im, PM, x - 12, y - 28)
    if .4 < te < 2.4: fogo(im, BX, BY + 6, 150 * rampa(te, .4, .8) + 8 * sen(te * 20), te); [cv2.polylines(im, [np.array([(150 + s * 122 + s * z * .3 + 5 * sen(z / 6. + te * 9), 240 - z) for z in range(0, 50, 4)], np.int32)], False, cor('#ffffff').tolist(), 4) for s in (-1, 1)]
    impacto(im, te, .28, BX, BY, 60, 14); return im
CAM_FORA = [(-4, (150, 320, 1.8)), (-2.8, (150, 310, 1.6)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (150, BY - 4, 1.6)), (2.4, (150, BY + 10, 2.2))]
ALVO = (BX, BY + 10); BATE = (.3, 5); GRITO = (.34, 1.05, 'FOGO!', 24, 96, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro: a língua, com papilas e nervos do calor
T = Tecido(621, casca=5, epi=56, derme=112, gord=2, fundo='musculo', suor=(), vaso=124, nervo=0); XC = 165; NX = (30, 84, 138, 192, 246, 300)
PAPI = -20 * np.abs(np.sin((X - 3) * pi / 54.)) ** .6 + 6; CAPS = [(rng.uniform(10, 320), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(54)]; CAS = [(rng.uniform(10, 320), rng.uniform(0, 1)) for _ in range(16)]
def pimx(t): return float(chaves(t, [(2.95, -330), (3.6, 0), (5.0, 0), (5.8, -340)]))
def _seca():
    """pedaço de pimenta cortado, com placenta e sementes; base em (165, 200)."""
    im, al = vazio(W, 204); forma(im, al, [(-20, -20), (350, -20), (340, 120), (260, 178), (165, 198), (70, 178), (-10, 120)], ['#7a0a10', '#b81420', '#e8303a', '#ff7a6a'], '#3a0408', 60); c = np.zeros_like(al); forma(im, c, [(30, -20), (300, -20), (286, 90), (220, 140), (165, 152), (110, 140), (44, 90)], ['#ff9a7a', '#ffc0a0', '#ffe0c8'], '#a81c1c', 30)
    for k in range(9): x, y = 70 + (k * 47) % 190, 30 + (k * 31) % 90; elp(im, x, y, 12, 8, '#a87828', k * 30); elp(im, x, y, 10, 6, '#ffe8a0', k * 30)
    return pronto(im, al)
SEC = _seca()


def mundo(t):
    ap = 26 * rampa(t, 3.5, 3.8) * (1 - rampa(t, 4.8, 5.4)); topo = T.sup + PAPI * (1 - .6 * (ap / 26.)) + ap * np.exp(-((X - XC) / 130.) ** 4); M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 600], [topo, T.epi + ap * .5, T.gord, T.fun, 600]); im = M.im; corrente(im, t, M, T.vy, vel=46 + 30 * (4 < t < 14))
    quente = rampa(t, 4.4, 6.5) * (1 - rampa(t, 13.6, 17)); pintura(im, YY > topo, '#ff3a10', np.clip(1.2 - (YY - 230) / 210., 0, 1) * .5 * quente)
    def solta(f): return 12.0 + f * 2.2
    nervinhos(im, t, M, NX, 284, lambda x, t: 4.6 + (x % 7) * .1 < t < 13.2 + (x % 5) * .3, t > 14.8, 446)
    if 4.8 < t < 13:                                                         # fogo de mentira em cima dos nervos
        for x in NX: y = M.y(x, 284) - 14; h = 20 + 6 * sen(t * 15 + x); [pol(im, [(x - 11 * k, y), (x - 7 * k + 2 * sen(t * 12 + x), y - h * .6 * k), (x, y - h * k), (x + 8 * k, y - h * .55 * k), (x + 11 * k, y)], c) for k, c in ((1, '#e8400a'), (.6, '#ffc83a'))]
    if 2.9 < t < 5.9:
        yt = min(topo[XC], 262) - 198 + pimx(t); por(im, SEC, 0, yt); r_ = int(yt) + 3
        if 0 < r_ < 200: im[:r_] = im[r_]
    esp = rampa(t, 8.4, 9.6)
    for x, f, g in CAPS:                                                     # capsaicina
        a = rampa(t, 3.9 + f, 5.2 + f)
        if a <= 0 or t > solta(f) + 1.4: continue
        n = NX[int(f * 97) % 6]; x1 = mistura(x, n + 24 * cos(g), a); x1 = mistura(x1, np.clip(n + 60 * cos(g * 3), 6, 324), esp); y1 = mistura(topo[int(np.clip(x, 0, W - 1))], M.y(int(np.clip(x1, 0, W - 1)), 268 + 16 * sen(g) + (30 * sen(g * 2) if t > 9 else 0)), a)
        if t > solta(f): u = rampa(t, solta(f), solta(f) + 1.3); c0 = CAS[int(f * 160) % 16]; x1, y1 = mistura(x1, c0[0], u), mistura(y1, topo[int(c0[0])] - 30, u)
        x1 += 2 * sen(t * 5 + g); pol(im, [(x1, y1 - 7), (x1 + 6, y1 + 4), (x1 - 6, y1 + 4)], '#ff2a1a', '#4a0408', 2); bol(im, x1, y1, 1, '#ffffff')
    if 7.7 < t < 10.4: agua(im, t, 7.8, 10.4, topo, 0, '#49b6ee'); [colar(im, FLO, 0, 0) for _ in range(0)]; 8.4 < t < 10 and [pol(im, [(XC + s * (60 + (t * 90 + k * 30) % 90), 262), (XC + s * (60 + (t * 90 + k * 30) % 90), 280), (XC + s * (74 + (t * 90 + k * 30) % 90), 271)], '#ffffff', '#1c2236') for s in (-1, 1) for k in range(2)]
    if 10.9 < t < 15.6:                                                      # leite com caseína
        f = rampa(t, 10.9, 11.7) * (1 - rampa(t, 14.8, 15.6)); s = topo - 64 * f + 4 * np.sin(X / 17. - t * 5); m = (YY > s) & (YY < topo + 1); im[m] = cor('#f8f8ff'); im[m & (YY < s + 4)] = cor('#ffffff'); im[m & (YY > topo - 7)] = cor('#d4d8f0'); im[m & (np.abs(YY - s - 14 - 3 * np.sin(X / 23. + t * 3)) < 1)] = cor('#dcdff4')
        if f > .5:
            for x, g in CAS: y = topo[int(x)] - 30 + 6 * sen(t * 3 + g * 9) - 60 * rampa(t, 14.8, 15.5); bol(im, x, y, 13, '#8a8ac0'); bol(im, x, y, 11, '#e4e4ff'); [bol(im, x + s * 4, y - 2, 2, '#1c1c44') for s in (-1, 1)]; cv2.ellipse(im, (int(x), int(y + 2)), (5, 3), 0, 10, 170, cor('#1c1c44').tolist(), 2); t > 12 + g and [pol(im, [(x + 11 * cos(h), y + 9 * sen(h) - 5), (x + 11 * cos(h) + 5, y + 9 * sen(h) + 4), (x + 11 * cos(h) - 5, y + 9 * sen(h) + 4)], '#ff2a1a', '#4a0408', 1) for h in (.6, 2.4, 4.2)]
    if 16 < t < 23: [ator(im, t, ESTR, [(16.2 + k * .5, (NX[k], 262)), (17 + k * .5, (NX[k], 200)), (18.4 + k * .5, (NX[k] + 8, 120))], 0, k) for k in range(6)]
    lascas(im, t, 3.8, 40, XC, 250, ('#ff2a1a', '#ffc83a', '#ffe8a0'), 1.1, .8, larg=120); return im, dict(topo=topo, M=M)


CAM = [(2.2, (165, 300, 1.2)), (3.0, (165, 250, 1.0)), (4.4, (165, 260, 1.05)), (6.0, (165, 290, 1.35)), (7.6, (165, 260, 1.05)), (10.4, (165, 260, 1.05)), (12, (165, 260, 1.15)), (14.8, (165, 260, 1.15)), (17, (165, 290, 1.4)), (21.6, (165, 290, 1.4)), (24, (165, 280, 1.05)), (26.2, (165, 320, 1.0))]
RELOGIO = [(4.8, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.8, '>', 'O ERRO DE TODO MUNDO'), (15.6, '>', 'UM COPO DE LEITE'), (20.0, '>>', '5 MINUTOS'), (99, '>>', '20 MINUTOS')]
ETIQ = [(3.0, 4.3, 'PIMENTA', 'SOLTA CAPSAICINA', 20, 404, lambda e, t: (165, 200)), (4.8, 6.1, 'NERVO DO CALOR', 'ELA ENCAIXA E O ENGANA', 20, 404, (138, 284)), (6.2, 7.7, 'FOGO FALSO', 'NÃO QUEIMOU DE VERDADE', 20, 404, (192, 270)), (11.2, 12.8, 'CASEÍNA', 'A PROTEÍNA DO LEITE', 20, 404, lambda e, t: (CAS[0][0] * .6 + 60, e['topo'][165] - 30)), (13.0, 14.9, 'DETERGENTE NATURAL', 'ARRANCA A CAPSAICINA', 20, 404, lambda e, t: (165, e['topo'][165] - 26)), (17.0, 19.6, 'NERVO CALMO', 'O ALARME DESLIGOU', 20, 404, (138, 284)), (23.4, 25.85, 'SEM MARCA', 'A LÍNGUA ESTÁ INTEIRA', 20, 404, (192, 284))]
AVISO = (8.1, 10.4, 'NÃO BEBA ÁGUA!'); CLARAO = [3.8]; TREME = [(3.8, 4.6, 3), (4.8, 7.4, 2)]
MUSICA = dict(seed=162, tom=5, bpm=128)
SONS = [(0, 'swish', .8, .3), (.3, 'nhac', 1.2), (.4, 'chia', 1.1, 1.2), (.7, 'ai', 1), (3.0, 'cai', .9, .6), (3.8, 'plaq', 1), (4.4, 'chia', 1, 1.4), (5.0, 'alarme', .9), (6.4, 'alarme', .7), (7.9, 'agua', 1, 2), (8.3, 'erro', 1), (9.0, 'alarme', .8), (11.0, 'bolhas', 1, 1.2), (12.4, 'plaq', .9, 1.6), (14.6, 'sobe', .8), (16.4, 'pronto', .7), (18.0, 'cresce', .7, 2), (23.0, 'sobe', .8), (23.6, 'pronto', 1), (28.4, 'swish', .8, .8)]
