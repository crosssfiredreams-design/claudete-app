"""#56 Peso no pé: o halter racha o osso do peito do pé. Virada: NÃO PISE! Certo: pé para cima, gelo no pano, raio-X, bota."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Peso no Pé', 'OSSO', 'MESES DEPOIS'
rng = np.random.default_rng(560)
CHAO = 440; DY = CHAO - 299; BX, BY = 196, 246 + DY; P = pe('clara', ('#1c1c2c', '#34344c', '#565678', '#a0a0c8'), '#08080e', 60)


def _acad():
    im = parede('#4a5a7a', '#435272', 340, None, rng, 60); ret(im, 14, 40, 272, 150, '#a8d0e8', '#e8f8ff', '#1c2236'); [lin(im, (30 + k * 80, 188), (90 + k * 80, 42), '#c8e8f8', 12) for k in range(3)]; ret(im, 0, 250, FW, 10, '#1c2236', '#5a6684')
    for k, x in enumerate((26, 100, 174, 248)): r = 13 + k % 2 * 4; ret(im, x - 12, 246 - r, 46, 7, '#aeb9cf', '#ffffff', ESC); [ret(im, x + a, 236 - r + 3 - 6, 13, 26, ('#e8404a', '#ffd84a', '#5ad8a0', '#5a9ae0')[k], '#ffffff', ESC) for a in (-14, 22)]
    im[340:] = cor('#34344c'); salpico(im, 342, FH, ['#4a4a68', '#5a9ae0', '#28283c', '#e8506a'], 700, rng); return im
BG = _acad()
def _hal():
    """halter de lado, base em (75, 92)."""
    im, al = vazio(150, 96); ret(im, 40, 40, 70, 15, '#aeb9cf', '#ffffff', ESC); [ret(im, x, 40, 2, 15, '#7f8aa8') for x in range(48, 104, 6)]
    for x, h, w in ((14, 88, 24), (0, 66, 15), (112, 88, 24), (135, 66, 15)): y = 47 - h // 2; ret(im, x, y, w, h, '#e8404a'); ret(im, x, y, 6, h, '#ff9a94'); ret(im, x + w - 5, y, 5, h, '#8a1424'); cv2.rectangle(im, (x, y), (x + w - 1, y + h - 1), cor('#2a0408').tolist(), 2)
    return pronto(im, al)
HA = _hal()
def cena(te):
    im = BG.copy(); sombra(im, 170, CHAO + 4, 120, 9); p = P[0].copy(); cx, cy = 196, 252 + 120
    if te > .3: q = np.hypot((FXP - cx) / 60., (FYP - cy) / 44.); pintura(p, P[1] & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .75 * rampa(te, .3, 1.1))
    roxo(p, P[1], te, cx, cy + 4, 42, 28); a = 7 * rampa(te, .28, .34) * (1 - rampa(te, .4, .8)) if te > .2 else 0; por(im, (p, P[1]), treme(te, 5), DY - 120 + a)
    x, y, g = chaves(te, [(-4, (BX, -30, 0)), (-1.8, (BX, -30, 0)), (-.9, (BX, 120, 6)), (-.5, (BX, 110, -5)), (0, (BX, BY - 84, 8)), (.29, (BX, BY - 12, 12)), (.4, (BX + 4, BY - 14, 14)), (.75, (BX + 90, CHAO - 60, 60)), (1.05, (BX + 190, CHAO + 4, 0)), (15, (BX + 190, CHAO + 4, 0))]); y > -20 and por(im, girar(HG, float(g), 125, 97), x - 125, y - 142)
    if -.3 < te < .27: [lin(im, (x - 60 + k * 24, y - 116 - (k * 17) % 24), (x - 60 + k * 24, y - 88), '#ffffff', 2) for k in range(6)]
    if .5 < te < 2.2: [colar(im, ESTR[k % 2], BX - 6 + 50 * cos(te * 4 + k * 2.1), BY - 34 + 12 * sen(te * 4 + k * 2.1)) for k in range(3)]
    impacto(im, te, .28, BX, BY, 70, 15); return im
HG = tuple(np.pad(a, ((50, 50), (50, 50)) + ((0, 0),) * (a.ndim - 2)) for a in HA)
CAM_FORA = [(-4, (180, BY + 6, 1.9)), (-2.8, (176, BY, 1.7)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (184, BY + 6, 1.7)), (2.4, (BX - 4, BY + 8, 2.3))]
ALVO = (BX, BY + 12); BATE = (.3, 11); GRITO = (.34, 1.05, 'TUM!', 26, 150, '#ffffff'); MIRA = 68

# ------------------------------------------------------------ dentro
T = Tecido(561, casca=11, epi=48, derme=90, gord=40, fundo='osso', suor=(20, 312), vaso=96, nervo=124)
def _ferro():
    im, al = vazio(260, 300); t = ['#6a0a18', '#a81828', '#e03040', '#ff6a70', '#ffc0c0']; forma(im, al, [(4, -10), (256, -10), (256, 262), (222, 298), (38, 298), (4, 262)], t, '#2a0408', 34, 2, True); ret(im, 60, 158, 140, 96, '#a81828', '#6a0a18', '#ff8a90'); cv2.putText(im, '10', (78, 226), 0, 1.9, cor('#ffffff').tolist(), 7); cv2.putText(im, 'KG', (150, 226), 0, .8, cor('#ffffff').tolist(), 3); return pronto(im, al)
def frente(im, t, e):
    if 7.8 < t < 10.3:                                                       # peso do corpo ao pisar
        f = rampa(t, 7.9, 8.4) * (1 - rampa(t, 9.9, 10.3)); y = e['topo'][165] - 30 + 10 * abs(sen(t * 6)) - 200 * (1 - f); [pol(im, [(x - 13, y - 86), (x + 13, y - 86), (x + 13, y - 36), (x + 28, y - 36), (x, y), (x - 28, y - 36), (x - 13, y - 36)], '#ff5a4a', '#5a0a14', 3) for x in (92, 165, 238)]; dor_luz(im, t, 8.3, 10, 165, 450, 46, 10)
        x = 165; [lin(im, (x + s * 6, 420 + k * 14), (x + s * (12 + 4 * sen(t * 12)), 428 + k * 14), '#4a0a18', 3) for s in (-1, 1) for k in range(5)]
def depois(im, t, e):
    if 14.0 < t < 22.4:                                                      # bota
        f = rampa(t, 14.0, 14.6) * (1 - rampa(t, 21.9, 22.4)); s = e['topo'] - 2 - 280 * (1 - f); m = (YY < s) & (YY > s - 46); im[m] = cor('#3a4a7a'); im[m & (YY > s - 10)] = cor('#c8d4ec'); im[m & (YY < s - 42)] = cor('#8aa0d8'); im[m & (YY > s - 2)] = cor('#141c34'); [im.__setitem__(m & (np.abs(XX - x) < 15) & (YY < s - 12), cor('#1c2444')) for x in (70, 165, 260)]
F = Pancada(T, _ferro(), 124, 60, 5., True, 1., gelo_=(10.6, 13.6), frente=frente, depois=depois, seed=56, incha=20, volta=4.4, piora=1.4, sai=5.1, mac=9); mundo = F.mundo; CAM = [(a, (165, 290, 1.0)) if 13.4 < a < 17 else (a, c) for a, c in CAM_O]
RELOGIO = [(5.1, '>', 'CÂMERA LENTA'), (7.8, '>>', 'MINUTOS'), (10.3, '>', 'CÂMERA LENTA'), (13.8, '>', 'GELO E PÉ PRA CIMA'), (16.6, '>', 'RAIO-X E BOTA'), (19.4, '>>', 'SEMANA 3'), (22.4, '>>', 'SEMANA 6'), (99, '>>', 'MÊS 3')]
ETIQ = [(2.96, 3.7, '10 QUILOS', 'CAINDO NUM PÉ DESCALÇO', 10, 404, lambda e, t: (165, e['topo'][165] - 30)), (4.1, 5.6, 'RACHOU!', 'OSSO DO PEITO DO PÉ', 20, 84, (165, 450)), (5.8, 7.7, 'SANGUE', 'INCHA EM MINUTOS', 20, 84, (130, 330)), (11.1, 13.2, 'GELO COM PANO', 'E O PÉ BEM ALTO', 20, 404, em(130, 12)), (14.4, 16.4, 'BOTA', 'SEGURA O OSSO PARADO', 20, 84, em(165, -20)), (17.6, 19.6, 'CALO', 'A PONTE ENTRE OS LADOS', 20, 84, (190, 450)), (20.2, 22.2, 'OSTEOBLASTOS', 'TROCAM CALO POR OSSO', 20, 84, (182, 470)), (24.0, 25.85, 'OSSO FORTE', 'TREINE DE TÊNIS', 20, 404, (165, 440))]
AVISO = (8.1, 10.2, 'NÃO PISE!'); CLARAO = [3.8]; TREME = [(3.8, 5.0, 10), (8.4, 9.8, 3)]
MUSICA = dict(seed=156, tom=-5, bpm=112)
SONS = som_p('metal', (.31, 'impacto', 1), (3.81, 'crac', 1.2), (3.84, 'metal', .8), (8.4, 'impacto', .6), (8.5, 'erro', 1), (9.2, 'crac', .8), (10.9, 'toc', .6), (11.2, 'gelo', 1), (12.4, 'gelo', .8), (14.5, 'toc', .8))
