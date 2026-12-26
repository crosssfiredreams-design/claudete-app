"""#39 Bicho-de-pé: a pulga entra de cabeça e vira uma bola de ovos. Virada: NÃO CUTUQUE! Certo: posto de saúde tira inteiro, limpo; vacina de tétano; calçado."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Bicho-de-Pé', 'BICHO-DE-PÉ', 'SEMANAS DEPOIS'
rng = np.random.default_rng(390)
PX, CHAO = 178, 420


def _sitio():
    im = campo(rng, 312, c=('#7ac05a', '#5aa044', '#a4e07a', '#4a8a3a'), arv=((258, 226, 28),)); ret(im, 128, 196, 74, 92, '#e8d0a0', '#fff0cc', '#a88850'); pol(im, [(118, 200), (165, 156), (212, 200)], '#c8503a', '#5a1a10'); ret(im, 152, 236, 26, 52, '#6a3c1c', '#a86c3c')
    for x in range(-4, FW, 34): ret(im, x, 286, 8, 46, '#a87850', '#d8a878', '#5a3a20')
    ret(im, 0, 296, FW, 6, '#a87850', '#d8a878'); im[334:] = cor('#d8a068'); salpico(im, 336, FH, ['#b88048', '#f0c090', '#a06c38'], 1000, rng); return im
BG = _sitio(); P = pe('morena', ('#2a5a8a', '#3a7ab8', '#6aa8e0', '#b0d8ff'), '#0c2038', 74)
def _pul(R=0):
    """pulga vista de lado, em pé, boca para cima em (30, 4)."""
    im, al = vazio(64, 74); b = '#2a0c04'; tubo(im, [(38, 44), (54, 34), (58, 66)], 5, b, '#a84c1c', None); tubo(im, [(24, 44), (10, 38), (8, 64)], 4, b, '#a84c1c', None); tubo(im, [(36, 28), (48, 18)], 3, b, '#a84c1c', None); al |= im.any(2)
    carne(im, al, [(31, 24, 10, 32, 48, 17)], k=4, tons=['#5a1c08', '#8a3414', '#c05a24', '#f0904a', '#ffc890'], borda=b); [lin(im, (18, y), (46, y + 2), '#5a1c08', 2) for y in (34, 42, 50)]; bol(im, 27, 18, 4, '#ffffff'); bol(im, 27, 17, 2, '#000000'); tubo(im, [(30, 12), (30, 4)], 3, b, '#5a1c08', None); return pronto(im, al)
PUL = _pul()
def objeto(im, te):
    y = float(chaves(te, [(-1.5, 0), (-.9, 0), (-.6, 34), (-.3, 0), (0, 8), (.3, 40), (2.4, 40)])); te < .32 and por(im, PUL, PX - 30, CHAO - 72 - y)
    for k in range(3): x = (118, 236, 262)[k]; h = abs(sen(te * 4 + k)) * 20; elp(im, x, CHAO + 12 + k * 9 - h, 5, 4, '#2a0c04'); elp(im, x, CHAO + 12 + k * 9 - h, 3, 3, '#c05a24')
def extra(im, te):
    if te > .3: y = 299 + float(chaves(te, [(.3, CHAO - 60 - 299), (.45, CHAO - 65 - 299), (.95, CHAO - 120 - 299), (2.4, CHAO - 124 - 299)])); r = int(4 + 11 * rampa(te, .7, 1.6)); elp(im, PX, y - 14, r + 3, r, '#c88a50'); elp(im, PX, y - 14, r, r - 3, '#fff4dc'); bol(im, PX, y - 14, max(2, r // 3), '#2a0c04')
cena = cena_pe(BG, P, PX, CHAO, 60, objeto, 2, (50, 30), False, extra, R=46)
CAM_FORA = cam_pe(PX, CHAO); ALVO = (PX, CHAO - 136); BATE = (.3, 3); GRITO = (.34, 1.05, 'TOIM!', 186, 190, '#ffffff'); MIRA = 58

# ------------------------------------------------------------ dentro
T = Tecido(391, casca=20, epi=62, derme=110, gord=74, fundo='musculo', suor=(), vaso=136, nervo=168); XC = 165; FIM = 326; OV = [(rng.uniform(0, 1) ** .5, rng.uniform(0, 2 * pi), rng.uniform(0, 1)) for _ in range(46)]; DD = dedo('morena')
def R_(t): return float(chaves(t, [(4.4, 15), (7.4, 46), (12.2, 48)]))


def frente(im, t, e):
    if t > 13.2: return
    up = float(chaves(t, [(12.1, 0), (12.4, 14), (13.2, 420)])); R = R_(t); b = '#2a0c04'
    if t < 4.45:                                                             # ainda magrinha, entrando de cabeça
        y = e['tip']; a = np.zeros((H, W), bool); [tubo(im, [(165 + s * 12, y - 50 - k * 12), (165 + s * (36 + k * 5), y - 66 - k * 12), (165 + s * (32 + k * 5), y - 92 - k * 12 + 5 * sen(t * 20 + k))], 6, b, '#a84c1c', None) for s in (-1, 1) for k in range(3)]; carne(im, a, [(165, y - 16, 9, 165, y - 64, 22)], k=5, tons=['#5a1c08', '#8a3414', '#c05a24', '#f0904a', '#ffc890'], borda=b); [lin(im, (147, y - 44 - k * 11), (183, y - 44 - k * 11), '#5a1c08', 2) for k in range(4)]; [(bol(im, 165 + s * 6, y - 20, 4, '#ffffff'), bol(im, 165 + s * 6, y - 18, 2, '#000000')) for s in (-1, 1)]; return
    y = 246 + R * .95 + 8 - up; a = np.zeros((H, W), bool); carne(im, a, [(165, y, R * 1.12, 165, y + 1, R * 1.12)], k=8, tons=['#a88850', '#d8c088', '#f4e8c0', '#fffcec', '#ffffff'], borda='#5a3a14')
    n = rampa(t, 5.2, 7.4)
    for q, g, f in OV:
        if f < n: x1, y1 = 165 + cos(g) * q * R * .86, y + sen(g) * q * R * .86; elp(im, x1, y1, 7, 5, '#b89048'); elp(im, x1, y1, 5, 4, '#fff8d8'); bol(im, x1 - 1, y1 - 1, 1, '#ffffff')
    tubo(im, [(165, y - R * .8), (165, y - R * 1.15)], 13, b, '#8a3414', None); [bol(im, 165 + s * 3, y - R * 1.15 - 3, 2, '#ffffff') for s in (-1, 1)]; carne(im, a, [(165, y + R * 1.1, 9, 165, y + R * 1.2, 8)], k=3, tons=['#5a1c08', '#8a3414', '#c05a24', '#f0904a'], borda=b); [(bol(im, 165 + s * 5, y + R * 1.16, 3, '#ffffff'), bol(im, 165 + s * 5, y + R * 1.18, 1, '#000000')) for s in (-1, 1)]
    if 7.8 < t < 10.1:                                                       # agulha suja cutucando
        d = float(chaves(t, [(7.8, -340), (8.3, 0), (8.6, -26), (8.9, 14), (9.2, -20), (9.5, 10), (10.1, -360)])); s = float(chaves(t, [(8.3, 0), (8.9, 26), (9.5, -22)])); tubo(im, [(236 + s, y - 330 + d), (190 + s, y - 10 + d)], 9, ESC, '#aeb9cf', '#ffffff'); pol(im, [(183 + s, y - 12 + d), (196 + s, y - 10 + d), (184 + s, y + 18 + d)], '#dfe8f6', ESC, 1)
    if 11.2 < t: por(im, PINCA, 105, y - R - 306 + float(chaves(t, [(11.2, -330), (11.8, 0), (13.2, 0)])))


def depois(im, t, e):
    for k in range(16): x = 165 + (k - 8) * 11; ator(im, t, BAC, [(8.4 + (k % 5) * .14, (184, 270)), (9.8, (x, 300 + (k * 29) % 70)), (13.6, (x + 6, 296 + (k * 29) % 70)), (14.6 + (k % 4) * .1, (x, 150))], 8, k)
    lascas(im, t, 8.9, 34, 184, 262, VERM + ['#fff8d8'], 1.1, .8, larg=20, seed=4); lascas(im, t, 9.5, 34, 150, 262, VERM + ['#fff8d8'], 1.1, .8, larg=20, seed=7); espuma(im, t, 13.4, 15., e['topo']); curativo(im, e['topo'], t, 15.0, 17.6)
F = Ferida(T, [(2.95, 100), (3.5, 236), (3.95, 262), (4.1, 280), (4.5, FIM), (13.2, FIM + 24)], FIM + 26, larg=50, boca=.62, bico=70, estica=22, cav=[(4.05, .3), (4.4, .34), (7.4, 1), (30, 1)], nivel=[(12.2, FIM + 26), (13.3, 330), (14.4, 262)], incha=16, frente=frente, depois=depois, dor_=(7.9, 11), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.25)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.6, '>>', 'DIAS'), (10.3, '>', 'CÂMERA LENTA'), (13.3, '>', 'NO POSTO DE SAÚDE'), (15.0, '>', 'ÁGUA E SABÃO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'PULGA DA AREIA', 'MENOR QUE UM GRÃO', 20, 404, lambda e, t: (165, e['tip'] - 40)), (4.7, 5.9, 'ELA CRESCE', 'ATÉ VIRAR UMA BOLA', 20, 404, (165, 300)), (6.0, 7.5, 'OVOS', 'SÃO MAIS DE CEM', 20, 84, (178, 306)), (11.2, 13.0, 'SAI INTEIRO', 'COM MATERIAL LIMPO', 20, 404, (165, 300)), (13.6, 14.9, 'TÉTANO', 'VEJA SUA VACINA', 20, 404, (150, 300))] + cura_etiq(FIM, ('PÉ LIVRE', 'ANDE CALÇADO NA AREIA'))[1:]
AVISO = (7.9, 9.9, 'NÃO CUTUQUE!'); CLARAO = [4.05]; TREME = [(4.05, 4.5, 2), (8.6, 9.7, 3)]
MUSICA = dict(seed=139, tom=4, bpm=120)
SONS = [(0, 'mola', 1), (.3, 'crava', .8), (.36, 'mola', 1), (3.0, 'mola', .8), (4.05, 'crava', .9), (4.5, 'raspa', .7, .6), (5.2, 'estica', .8, 1.2), (6.0, 'plaq', .9, 1.2), (8.3, 'crava', .8), (8.5, 'erro', 1), (8.9, 'rasga', .9, .4), (9.2, 'bacteria', 1), (9.5, 'rasga', .9, .4), (11.8, 'toc', .7), (12.3, 'sobe', 1), (13.5, 'agua', 1, 1.4)] + CURA_SOM[1:] + [(28.8, 'mola', .8)]
