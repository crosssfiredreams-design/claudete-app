"""#64 Supino: a barra escapa, cai no peito e parte a costela. Virada: NÃO ENFAIXE! (prende a respiração, dá pneumonia). Certo: médico, gelo, respirar fundo."""
from treino import *
from treino import _tons

NOME, LESAO, DEPOIS = 'Supino Sem Ajuda', 'COSTELA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(641)


def _chao():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#3a3e5a'); salpico(im, 0, FH, ['#4a5070', '#2c3048', '#5a9ae0', '#e8506a'], 1300, rng); [ret(im, x, 0, 2, FH, '#2c3048') for x in (52, 248)]; ret(im, 84, 0, 132, FH, '#1c1c2c', None, None); ret(im, 90, 0, 120, FH, '#a81e34'); ret(im, 90, 0, 8, FH, '#d84058'); ret(im, 200, 0, 10, FH, '#6a0e20'); return im
BG = _chao()
def _tronco():
    """peito visto de cima, com a cabeça no alto."""
    im, al = vazio(FW, FH); p = PELES['morena'][0]
    carne(im, al, [(150, 130, 32, 150, 210, 38)], 'morena', 8); carne(im, al, [(92, 226, 40, 208, 226, 40), (100, 290, 54, 200, 290, 54), (112, 520, 58, 188, 520, 58), (122, 300, 58, 116, 520, 56), (178, 300, 58, 184, 520, 56)], 'morena', 16)
    carne(im, al, [(150, 84, 50, 150, 112, 43)], 'morena', 8); forma(im, al, [(100, 92), (98, 50), (120, 22), (180, 22), (202, 50), (200, 92), (186, 62), (114, 62)], ['#1c0e0a', '#341a10', '#4a2818', '#6a3c24'], '#0a0402', 24)
    m = al & (FY_ > 236 + 26 * np.exp(-((FX_ - 150) / 34.) ** 2)) & (FX_ > 56) & (FX_ < 244) | al & (FY_ > 190) & ((np.abs(FX_ - 104) < 13) | (np.abs(FX_ - 196) < 13)); _, l, _ = volume(FW, FH, [(100, 290, 60, 200, 290, 60), (112, 520, 60, 188, 520, 60), (122, 300, 60, 116, 520, 58), (178, 300, 60, 184, 520, 58)], 16); im[m] = cores('#0a4a3a', '#127a5c', '#1ca87c', '#4ad8a4', '#a8ffdc')[np.digitize(l, [.3, .5, .72, .9])][m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#04241a')
    return im, al
TR = _tronco()
def cena(te):
    im = BG.copy(); s = [a.copy() for a in TR]; d = treme(te, 4); by = float(chaves(te, [(-4, 200), (-2.6, 200), (-1.7, 206), (-1.0, 150), (-.3, 158), (0, 196), (.3, 292), (.42, 286), (.7, 290), (1.0, 270), (1.6, -60)])) if te < 15 else 0
    f = rampa(te, .26, .3) * (1 - rampa(te, .9, 1.2)) if te > 0 else 0
    if te > .3: q = np.hypot((FX_ - 150) / 104., (FY_ - 292) / 34.); pintura(s[0], s[1] & (q < 1), '#ff2a3a', np.clip(1.2 - q, 0, 1) * .75 * rampa(te, .3, .8))
    if 0 < te < 15 and te > .95:                                             # costelas em raio-X
        a = rampa(te, .95, 1.3); q = np.hypot((FX_ - 150) / (88. * a), (FY_ - 300) / (70. * a)); m = s[1] & (q < 1); pintura(s[0], m, '#0d2a5a', .8); G = s[0].copy(); lin(G, (150, 230), (150, 350), '#dff4ff', 13)
        for k in range(4):
            for l in (-1, 1): y = 246 + k * 30; z = [(150 + l * (6 + u * 92), y - 16 * sen(u * 2.6) + 22 * u * u + (7 if k == 2 and l > 0 and u > .5 else 0)) for u in np.linspace(0, 1, 14)]; z = z if not (k == 2 and l > 0) else [z[:7], z[7:]]; [tubo(G, w, 9, '#7ab8e0', '#dff4ff', '#ffffff') for w in ([z] if len(z) == 14 else z)]
        s[0][m] = G[m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); s[0][b] = cor('#7df3ff')
    por(im, s, d, 0); ab = 1. if te < 0 and te > -4.1 and te < -1.2 else 1.35
    for l in (-1, 1): elp(im, 150 + l * 19 + d, 94, 10, 8 * ab, '#ffffff'); bol(im, 150 + l * 19 + d, 97, 5, '#2a1408'); lin(im, (150 + l * 32 + d, 78), (150 + l * 9 + d, 80 + 5 * (te > -1.2)), '#0a0402', 5)
    lin(im, (150 + d, 104), (146 + d, 114), '#84422e', 3)
    if te > -1.2: elp(im, 150 + d, 130, 13, 9, '#5a1424'); ret(im, 141 + d, 124, 18, 4, '#ffffff')
    else: cv2.ellipse(im, (150, 124), (12, 7), 0, 15, 165, cor('#6a1c2a').tolist(), 3)
    solto = te > .95 and te < 15; z = 2 * sen(te * 55) * (-1. < te < .1)
    for l in (-1, 1):                                                        # braços e mãos
        h = np.array([150 + l * 96, by if not solto else 292 + 40 * rampa(te, .95, 1.5)]); c = np.array([150 + l * 146, min(330, max(240, h[1] + 66))]); membro_f(im, [(150 + l * 92, 226, 34, *c, 27), (*c, 27, *h, 20)], 'morena', 6)
    if by > -40:
        y = by + z; tubo(im, [(-10, y), (150, y + 5 * f), (310, y)], 13, '#14161e', '#aeb9cf', '#ffffff'); [lin(im, (x, y - 5), (x + 3, y + 5), '#5c6684', 1) for x in range(70, 232, 5)]
        for l in (-1, 1):
            for w, h2, c in ((8, 88, '#c81e30'), (22, 74, '#2a5ac8')): x = 150 + l * (150 - w); ret(im, x - 7, y - h2, 14, h2 * 2, c, '#ffffff', '#14161e'); ret(im, x - 7, y - h2, 4, h2 * 2, '#ff8a80' if w == 8 else '#7aa8ff')
    if not solto: [[membro_f(im, [(150 + l * 96 - 14 + k * 9, by + z - 8, 6, 150 + l * 96 - 14 + k * 9, by + z + 8, 6)], 'morena', 2) for k in range(4)] for l in (-1, 1)]
    else: [membro_f(im, [(150 + l * 92, 292 + 40 * rampa(te, .95, 1.5), 20, 150 + l * 84, 300 + 40 * rampa(te, .95, 1.5), 17)], 'morena', 4) for l in (-1, 1)]
    if -.3 < te < .28: [lin(im, (40 + k * 32, by - 62 - (k * 17) % 24), (40 + k * 32, by - 24), '#ffffff', 2) for k in range(8)]
    impacto(im, te, .28, 150, 292, 76, 16); return im
CAM_FORA = [(-4, (150, 190, 1.5)), (-2.8, (150, 200, 1.4)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (170, 296, 1.7)), (2.4, (192, 304, 2.3))]
ALVO = (200, 306); BATE = (.3, 12); GRITO = (.34, 1.05, 'CRAC!', 78, 330, '#ffe066'); MIRA = 66

# ------------------------------------------------------------ dentro: pele, músculo do peito, costela e o pulmão respirando embaixo
PUL = _tons(t_gordura(W, H, np.random.default_rng(9), 18), ('#8a2a4a', '#d8708a', '#f8a4b4', '#ffd0d8'), [90, 140, 180]); RP = np.random.default_rng(12); CAT = [(RP.uniform(10, 320), RP.uniform(18, 150), RP.uniform(0, 1), RP.uniform(0, 6)) for _ in range(70)]
def ar(t):
    """quanto o pulmão está cheio (px que a borda sobe)."""
    if t < 3.6: return 9 * sen(t * 3)
    if t < 7.6: return 4 * sen(t * 7) - 5
    if t < 10.2: return -16 + 1.2 * sen(t * 5)
    if t < 17: return 15 * sen((t - 10.2) * 2.6) + 4
    return 9 * sen(t * 2.4)
def antes(im, t, e):
    y = 452 + e['off'] * .32 - ar(t) + 8 * ((X - 165) / 165.) ** 2; m = YY > y; o = np.clip(YY - np.round(y).astype(int) + 420, 0, H - 1); im[m] = PUL[o, XX][m]; im[m & (YY < y + 4)] = cor('#fff0f4'); im[(YY > y - 7) & (YY <= y)] = cor('#c8e4f4')
    f = rampa(t, 8.2, 9.8) * (1 - rampa(t, 11.2, 13.4))
    if f > 0:
        pintura(im, m & (YY > y + 5), '#7a9a3a', .45 * f)
        for x, d, a, g in CAT:
            if a < f: b = y[int(x)] + d + 3 * sen(t * 2 + g); (bol(im, x, b, 6, '#5a7a1a'), bol(im, x, b, 4, '#b8d860')) if a > .35 else colar(im, BAC[int(t * 7 + g) % 5], x, b)
    if 3.7 < t < 6: pintura(im, m & (np.hypot((XX - 165) / 90., (YY - y) / 46.) < 1), '#7a1a4a', .5 * (1 - rampa(t, 5, 6)))
def depois(im, t, e):
    if 2.9 < t < 5:                                                          # a barra, vista de ponta
        y = e['topo'][165] - 47 - 330 * (1 - rampa(t, 2.92, 3.3)) - 380 * rampa(t, 4.3, 4.95); bol(im, 165, y, 50, '#14161e'); bol(im, 165, y, 47, '#7f8aa8'); bol(im, 160, y - 6, 38, '#aeb9cf'); bol(im, 154, y - 13, 24, '#dfe8f6'); [lin(im, (165 + 41 * cos(g), y + 41 * sen(g)), (165 + 47 * cos(g), y + 47 * sen(g)), '#4a5470', 2) for g in np.arange(0, 6.28, .3)]; cv2.putText(im, '60 KG', (131, int(y) + 8), 0, .68, cor('#14161e').tolist(), 2)
    if 7.3 < t < 10.4: b = e['base']; e['base'] = None; apoio(im, t, e, 'tecido', 7.4, 9.8, ('#e8e4d8', '#c8c0b0', '#6a6458')); e['base'] = b; f = rampa(t, 7.6, 8.1) * (1 - rampa(t, 9.6, 10)); [seta(im, x, e['topo'][x] - 26 + 5 * sen(t * 9), 'b', '#ff5a4a', .8 * f) for x in (70, 260) if f > .1]
    gelo(im, e['topo'], t, 10.6, 12.4, 165, 90); esfria(im, e['topo'], rampa(t, 11, 11.6) * (1 - rampa(t, 12.2, 13)), t)
    if 12.6 < t < 16.6: f = sen((t - 10.2) * 2.6); [seta(im, x, 620 - 20 * f, 'c' if cos((t - 10.2) * 2.6) > 0 else 'b', '#7df3ff', .8) for x in (80, 250)]
M = Membro(642, sup=214, inf=None, ossos=((338, 392),), camadas=(28, 20, 18), vaso=414, nervo=None, corte=.25, A=50, passo=18, vao=10, coag=(84, 66), antes=antes, depois=depois, incha=13, bojo=20, esp_vaso=10, dobra=[(3.2, 0), (3.6, .55), (3.74, 1.15), (4.3, .9), (4.8, .42), (10.5, .4), (11.6, 0)]); mundo = M.mundo
CAM = [(2.2, (165, 370, 1.1)), (3.0, (165, 350, 1.0)), (3.7, (165, 380, 1.05)), (4.6, (165, 390, 1.3)), (6.4, (165, 420, 1.2)), (7.4, (165, 410, 1.0)), (10.4, (165, 410, 1.0)), (13.0, (165, 400, 1.0)), (14.6, (165, 370, 1.3)), (20.4, (165, 370, 1.3)), (22.6, (165, 390, 1.1)), (24.4, (165, 400, 1.0)), (26.2, (165, 390, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.4, '>>', 'MINUTOS'), (10.3, '>>', 'DIAS ENFAIXADO'), (12.6, '>', 'MÉDICO E GELO'), (14.2, '>>', 'DIA 2'), (16.8, '>>', 'SEMANA 1'), (20.2, '>>', 'SEMANA 3'), (99, '>>', 'SEMANA 6')]
ETIQ = [(2.96, 3.6, 'BARRA', '60 QUILOS NO PEITO', 20, 404, lambda e, t: (165, e['topo'][165] - 8)), (3.9, 5.3, 'COSTELA', 'DOBROU E PARTIU', 20, 404, lambda e, t: (165, e['yo'](165, 364))), (5.7, 7.2, 'PULMÃO', 'LOGO ALI EMBAIXO', 20, 84, (120, 480))] + etq_cura(M, ('RESPIRA!', 'USE TRAVA E PARCEIRO'), {0: ('RESPIRE FUNDO', 'LIMPA O PULMÃO')}); ETIQ[3] = (12.7, 13.9, 'RESPIRE FUNDO', 'DE HORA EM HORA', 20, 84, (150, 470))
AVISO = (8.2, 10.3, 'NÃO ENFAIXE|O PEITO!'); CLARAO = [3.66]; TREME = [(3.62, 4.6, 9)]
MUSICA = dict(seed=164, tom=-5, bpm=120)
SONS = som_osso('metal', (.32, 'impacto', 1.1), (3.0, 'cai', 1, .4), (3.68, 'metal', .8), (7.5, 'raspa', .6, .8), (8.3, 'erro', 1), (8.6, 'bacteria', .8, 1.2), (11.0, 'gelo', .9), (12.7, 'zum', .5, .9), (14.9, 'zum', .4, .9))
