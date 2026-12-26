"""#25 Ouriço no pé: vários espinhos entram e quebram. Virada: NÃO ESMAGUE! Certo: água morna alivia, pinça tira um por um."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Ouriço no Pé', 'ESPINHOS', 'SEMANAS DEPOIS'
rng = np.random.default_rng(250)
PX = 170; CHAO = 420


def _mar():
    im = fundo(['#5ad8e8', '#38c0dc', '#22a4cc', '#1888b8'], 420)
    for k in range(5): x = 20 + k * 70; q = np.array([(x, 0), (x + 26, 0), (x - 30, 420), (x - 76, 420)], np.int32); a = im.copy(); cv2.fillPoly(a, [q], cor('#a4f4f8').tolist()); im[:] = cv2.addWeighted(a, .22, im, .78, 0)
    morro(im, 340, 16, 30, '#1c7aa0', '#48b0cc', 430, 1.)
    for x, c, c2 in ((206, '#e8506a', '#ff94a4'), (262, '#f0904a', '#ffc890'), (40, '#b060d0', '#dca0f0')):
        for a in (-1.0, -.5, 0, .5, 1.0): tubo(im, [(x, 414), (x + 26 * sen(a), 414 - 44 * cos(a)), (x + 34 * sen(a), 414 - 62 * cos(a))], 9, '#5a1430', c, c2)
    for x, y, s in ((226, 120, 1), (252, 176, 1), (206, 226, -1)): cv2.ellipse(im, (x, y), (15, 8), 0, 0, 360, cor('#ffd02a').tolist(), -1); cv2.fillPoly(im, [np.array([(x + 13 * s, y), (x + 25 * s, y - 8), (x + 25 * s, y + 8)], np.int32)], cor('#ff9a2a').tolist()); cv2.circle(im, (x - 8 * s, y - 2), 2, cor('#1c1c2c').tolist(), -1); cv2.line(im, (x, y - 7), (x, y + 7), (255, 255, 255), 2)
    im[CHAO:] = cor('#f0d890'); salpico(im, CHAO + 2, FH, ['#d8b868', '#fff0b8', '#c8a050'], 700, rng); return im
MAR = _mar(); PE = pe('negra', ('#c84a1a', '#f0702a', '#ff9a4a', '#ffd08a'), '#4a1a08', 60)
def _our():
    im, al = vazio(150, 110)
    for L, e, c, l in ((66, 6, '#3a1a5a', '#7a4ab0'), (58, 5, '#5a2a88', '#b088e8')):
        for a in np.linspace(-1.55, 1.55, 13 if L > 60 else 10): tubo(im, [(75, 88), (75 + L * sen(a) * 1.02, 88 - L * cos(a))], e, '#140824', c, l)
    al |= im.any(2); carne(im, al, [(56, 90, 18, 94, 90, 18)], k=4, tons=['#1c0c34', '#3a1a5a', '#5a2a88', '#8a58c0'], borda='#0c0418'); cv2.circle(im, (64, 84), 6, (255, 255, 255), -1); cv2.circle(im, (86, 84), 6, (255, 255, 255), -1); cv2.circle(im, (65, 83), 3, cor('#140824').tolist(), -1); cv2.circle(im, (87, 83), 3, cor('#140824').tolist(), -1); return im, al
OUR = _our(); FYP, FXP = np.mgrid[0:FH + 120, 0:FW]


def py(te):
    if te < 0: return float(chaves(te, [(-4, 118), (-2.4, 118), (-1.2, 4), (0, 20)]))
    return float(chaves(te, [(0, 20), (.3, 54), (.45, 48), (.95, -6), (2.4, -10)]))


def cena(te):
    im = MAR.copy(); y = py(te); s = ((FX_ - 170) / 110.) ** 2 + ((FY_ - CHAO - 4) / 8.) ** 2 < 1; im[s] = (im[s] * .72).astype(np.uint8); sola = 299 + y; p = PE[0].copy()
    if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FXP - PX) / 60., (FYP - 419) / 34.); pintura(p, PE[1] & (q < 1), '#e8303f', np.clip(1.2 - q, 0, 1) * .8 * v)
    if te > .3 or te < -2.6:
        if te > .3: [tubo(im, [(PX - 34 + k * 17, sola - 12), (PX - 36 + k * 18, sola + 26 - (k * 7) % 10)], 5, '#140824', '#5a2a88', '#b088e8') for k in range(5)]
    if te > -1.5 or te < -10: por(im, OUR, PX - 75 + int(230 * (1 - rampa(te, -1.5, -.8))), CHAO - 104 + (2 * sen(te * 5) if te < 0 else 0))
    por(im, (p, PE[1]), 0, y - 120)
    if .4 < te < 15: [cv2.circle(im, (int(PX - 34 + k * 17 + 6 * sen(te * 3 + k)), int(sola + 6 - 0 + 30 * ((te * .8 + k * .21) % 1))), 3, cor('#e2354a').tolist(), -1) for k in range(5)]
    for k in range(7): u = (te * .4 + k / 7 + 10) % 1; cv2.circle(im, (int(30 + (k * 71) % 250 + 5 * sen(u * 9)), int(400 - 400 * u)), 2 + k % 3, cor('#dcfcff').tolist(), 1)
    impacto(im, te, .28, PX, 358, 54, 14); return im


CAM_FORA = [(-4, (150, 350, 1.9)), (-2.8, (150, 340, 1.7)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (PX, 304, 1.8)), (2.4, (PX, 304, 2.3))]
ALVO = (PX, 298); BATE = (.3, 6); GRITO = (.34, 1.05, 'AAAI!', 176, 70, '#ffffff'); MIRA = 62

# ------------------------------------------------------------ dentro: cinco espinhos
T = Tecido(251, casca=24, epi=64, derme=104, gord=70, fundo='musculo', suor=(), vaso=124, nervo=160); XS = (55, 110, 165, 220, 275); XC = 165; FIM = 372
def _esp(h=330):
    im, al = vazio(40, h); q = np.array([(9, 0), (31, 0), (22, h - 2), (18, h - 2)], np.int32); cv2.fillPoly(im, [q], cor('#5a2a88').tolist()); cv2.fillPoly(im, [np.array([(9, 0), (17, 0), (20, h - 2), (18, h - 2)], np.int32)], cor('#b088e8').tolist()); al |= im.any(2)
    for y in range(6, h, 13): im[y:y + 4][al[y:y + 4]] = cor('#3a1460')
    cv2.polylines(im, [q], True, cor('#140824').tolist(), 2); return im, al
ESP = _esp(); PINC = pinca(); TOX = [(int(rng.integers(0, 5)), rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(70)]
def _pedra():
    im, al = vazio(330, 150); forma(im, al, [(20, 80), (50, 24), (130, 8), (230, 14), (300, 50), (318, 100), (270, 138), (160, 144), (60, 136)], ['#3a4050', '#5c6478', '#868ea4', '#b0b8cc', '#dce2f0'], '#161a26', 60); return im, al
PED = _pedra()


def saida(k): return 12.0 + k * .3
def frente(im, t, e):
    tip = e['tip']
    for k, x in enumerate(XS):
        prof = [0, -26, 6, -18, -4][k]; y = tip + prof; topo = e['topo'][x]
        if t < 6.0: por(im, ESP, x - 20, y - 328)
        elif t < 8.35: s = ESP[0], ESP[1] & (np.arange(330)[:, None] > 328 - (y - topo) - 16 + (k * 5) % 9); por(im, s, x - 20, y - 328)          # quebrou rente à pele
        else:                                                                # em pedaços
            a, fim = saida(k), saida(k) + .7; s0 = ESP[1]; dy = 0 if t < a else -360 * rampa(t, a, fim); L = int(y - topo) + 6
            if t < fim:
                for j in range(4): c = s0 & (np.arange(330)[:, None] > 328 - L + j * L // 4) & (np.arange(330)[:, None] < 328 - L + (j + 1) * L // 4 - 5); por(im, (ESP[0], c), x - 20 + (6 if j % 2 else -5) * rampa(t, 8.35, 8.5) * (1 - rampa(t, a - .3, a)), y - 328 + dy)
            if a - .35 < t < fim: por(im, PINC, x - 60, topo - 292 + dy - 300 * (1 - rampa(t, a - .35, a)))
    if 6.0 < t < 6.7:
        for k, x in enumerate(XS): u = t - 6.0; por(im, girar((ESP[0][:120], ESP[1][:120]), 160 * u * (1 if k % 2 else -1)), x - 20 + (k - 2) * 60 * u, 90 - 240 * u + 420 * u * u)
    if 7.4 < t < 9.3: y = float(chaves(t, [(7.4, -330), (7.9, -110), (8.1, -120), (8.35, 4), (8.6, 0), (9.3, -340)])); por(im, PED, 0, e['topo'][XC] - 144 + y)


def depois(im, t, e):
    for k, a, f, g in TOX:                                                   # irritante do espinho
        t0 = 4.4 + f * 3; u = rampa(t, t0, t0 + 3)
        if t0 < t < 11.6 + f * 1.4: cv2.circle(im, (int(XS[k] + a * 32 * u), int(300 + f * 70 + 8 * sen(t * 2 + g))), 3, cor('#c060ff').tolist(), -1); cv2.circle(im, (int(XS[k] + a * 32 * u) - 1, int(299 + f * 70 + 8 * sen(t * 2 + g))), 1, (255, 255, 255), -1)
    agua(im, t, 9.5, 11.9, e['topo'], 90, '#ffb07a')
    if 9.9 < t < 11.7: [cv2.polylines(im, [np.array([(x + 6 * sen(y / 9 + t * 5), y - 30 * ((t * 1.5) % 1)) for y in range(130, 206, 6)], np.int32)], False, cor('#ffe8d0').tolist(), 2) for x in range(50, 300, 46)]
    lascas(im, t, 8.35, 60, XC, 250, ('#5a2a88', '#b088e8', '#e2354a', '#ffffff'), 1.2, .8, larg=130, seed=3)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 272), (4.1, 320), (4.5, 362), (8.3, 362), (8.36, 370), (13.0, 370)], FIM, xs=XS, larg=8, boca=1.4, bico=60, obj=None, estica=30, nivel=[(4.6, 370), (6.5, 262), (8, 246)], incha=12, frente=frente, depois=depois, dor_=(4.1, 10.4), neu=10, mac=5); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.2, '>>', 'SEGUNDOS'), (9.4, '>', 'CÂMERA LENTA'), (11.6, '>>', 'ÁGUA MORNA'), (13.9, '>', 'UM POR UM')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'ESPINHOS', 'OCOS E QUEBRADIÇOS', 20, 404, lambda e, t: (165, e['tip'] - 30)), (4.5, 5.9, 'SUBSTÂNCIA', 'QUEIMA E INCHA', 20, 404, (120, 330)), (6.1, 7.3, 'QUEBROU', 'A PONTA FICOU DENTRO', 20, 404, (165, 320)), (9.8, 11.5, 'CALOR', 'ALIVIA A DOR', 20, 404, em(130, 20)), (12.0, 13.4, 'PINÇA', 'TIRA PEDAÇO POR PEDAÇO', 20, 404, em(165, 30))] + cura_etiq(FIM, ('SOLA NOVA', 'NENHUM PEDAÇO FICOU'))
AVISO = (7.5, 9.4, 'NÃO ESMAGUE!'); CLARAO = [4.05, 8.34]; TREME = [(4.05, 4.7, 3), (8.34, 9.2, 5)]
MUSICA = dict(seed=125, tom=0, bpm=128)
SONS = [(0, 'cai', .8, .28), (.3, 'crava', 1.1), (.4, 'crava', .8), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (4.05, 'crava', 1), (4.15, 'crava', .9), (4.25, 'crava', .8), (5.0, 'chia', .6, .9), (6.0, 'crac', 1), (8.34, 'impacto', 1.1), (8.36, 'crac', .8), (8.5, 'erro', 1), (9.6, 'agua', 1, 1.8), (12.0, 'toc', .7), (12.3, 'toc', .75), (12.6, 'toc', .8), (12.9, 'toc', .85), (13.2, 'toc', .9)] + CURA_SOM[1:] + [(27.6, 'bolhas', .5, 1.4)]
