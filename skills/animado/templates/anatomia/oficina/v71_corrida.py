"""#71 Corrida todo dia: cada pisada deixa uma trinquinha até o osso do pé rachar. Virada: NÃO CORRA COM DOR! Certo: parar, bota, 6 a 8 semanas."""
from treino import *

NOME, LESAO, DEPOIS = 'Corrida Sem Descanso', 'OSSO CANSADO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(711); CHAO = 424


def _orla():
    im = fundo(['#5a3a8a', '#a84a8a', '#f07a6a', '#ffb870'], 270); bol(im, 78, 214, 34, '#ffe8a0'); im[250:292] = cor('#c05a80'); [lin(im, (int(rng.integers(0, 290)), y), (int(rng.integers(0, 290)) + 16, y), '#ffc890', 2) for y in range(254, 290, 5)]
    for x, h in ((22, 190), (252, 216)): tubo(im, [(x, 300), (x + 6, 300 - h * .5), (x + 14, 300 - h)], 8, '#2a1430', '#5a2a4a', None); [cv2.ellipse(im, (int(x + 14 + 24 * cos(g)), int(300 - h + 16 * sen(g))), (28, 7), math.degrees(g), 0, 360, cor('#2a4a4a').tolist(), -1) for g in (-2.8, -2.0, -1.1, -.3, .4, 2.7)]
    ret(im, 0, 292, FW, 10, '#f0e0d0', '#ffffff', '#8a6a80'); im[302:] = cor('#6a5a7a'); salpico(im, 304, FH, ['#5a4a6a', '#7c6c8c', '#8c7c9c'], 900, rng); [pol(im, [(x, 452), (x + 70, 452), (x + 60, 462), (x - 10, 462)], '#ffffff') for x in (-10, 110, 230)]; return im
BG = _orla()
def _perna():
    im, al = vazio(FW, 440); s = np.zeros((440, FW), bool); r = None; carne(im, al, [(84, -40, 46, 98, 120, 44), (98, 120, 44, 104, 300, 27), (104, 300, 27, 112, 366, 30)], 'negra', 8, r); m, l, _ = volume(FW, 440, [(104, 296, 31, 110, 360, 33)], 5); m &= np.mgrid[0:440, 0:FW][0] > 304; pintar(im, m, l, ['#b8c4dc', '#dce4f2', '#ffffff'], [.35, .6], '#5a6684'); al |= m; im[318:324][m[318:324]] = cor('#ff5a7a')
    forma(im, al, [(70, 360), (78, 336), (112, 344), (150, 340), (180, 366), (232, 384), (250, 402), (244, 414), (70, 414)], ['#a8c800', '#d0f020', '#e8ff6a', '#f8ffc8'], '#2a3a04', 24); ret(im, 68, 410, 182, 12, '#ffffff', None, '#a8b4cc'); [ret(im, x, 420, 14, 7, '#ff5a7a', None, '#8a1c3a') for x in range(72, 244, 22)]; al |= im.any(2)
    for k in range(4): lin(im, (134 + k * 13, 350 + k * 6), (150 + k * 13, 342 + k * 7), '#ff5a7a', 4)
    cv2.ellipse(im, (110, 392), (34, 12), 0, 180, 330, cor('#ff5a7a').tolist(), 6); return im, al
PN = _perna(); SOLA = 427
def passada(te):
    """(x, y, giro): duas pisadas antes da que dói."""
    if te > .3: return chaves(te, [(.3, (0, 0, 0)), (.5, (0, -26, 8)), (.9, (0, -46, 14)), (2.4, (0, -44, 14))])
    if te < -2.2: return np.zeros(3)
    u = ((te - .3) / .62) % 1; return np.array([0, -118 * sen(pi * u) ** 1.2, 24 * sen(2 * pi * u) + 6 * sen(pi * u)])
def cena(te):
    im = BG.copy(); x, y, g = passada(te); sombra(im, 160, CHAO + 4, 100 + y * .4, 8); s = [a.copy() for a in PN]; yy, xx = np.mgrid[0:440, 0:FW]
    dor_ = rampa(te, .3, .8) if te > 0 else .5 * rampa(te, -1.8, 0) if te > -2 else 0
    if dor_ > 0: q = np.hypot((xx - 184) / 50., (yy - 384) / 32.); pintura(s[0], s[1] & (q < 1), '#ff2a3a', np.clip(1.3 - q, 0, 1) * .85 * dor_)
    if 0 < te < 15 and te > .9:
        a = np.zeros((FH, FW), bool); a[:440] = s[1]; z = np.zeros((FH, FW, 3), np.uint8); z[:440] = s[0]; osso_x(z, a, (130, 372), (222, 402), 8, .35, 0, 3); s[0] = z[:440]
    por(im, girar(s, float(g), 110, 400), x + 6, CHAO - SOLA + y + treme(te, 3))
    if te < .28 and te > -2.2: [lin(im, (2 + (j * 37) % 40, 210 + j * 34), (52 + (j * 37) % 40, 210 + j * 34), '#ffffff', 2) for j in range(6)]
    for b in (-1.56, -.94, -.32): b < te < b + .3 and [bol(im, 60 + 24 * j, CHAO - 2 - 26 * (te - b) * (1 + j % 3), 5 - 10 * (te - b), '#d8c8e0') for j in range(8)]
    0 < te < 2.4 and te > .4 and dor_luz(im, te, .3, 2.4, 190, CHAO - 44 + y, 34, 9); impacto(im, te, .28, 196, CHAO - 26, 66, 15); return im
CAM_FORA = [(-4, (160, 360, 1.7)), (-2.8, (160, 350, 1.5)), (-1.6, (150, 260, 1.0)), (.9, (150, 260, 1.0)), (1.6, (170, 330, 1.7)), (2.4, (190, 340, 2.3))]
ALVO = (194, 342); BATE = (.3, 10); GRITO = (.34, 1.05, 'AI!', 180, 196, '#ffe066'); MIRA = 66

# ------------------------------------------------------------ dentro: metatarso; as trincas vão somando a cada pisada, sem sair do lugar
PIS = [2.98 + k * .34 for k in range(14)]
def pulso(t): return max([math.exp(-(t - p) * 9) for p in PIS if t >= p] or [0]) if t < 7.7 else max([math.exp(-(t - p) * 9) for p in (8.0, 8.45, 8.9, 9.35) if t >= p] or [0]) if t < 10 else 0.
def raio(im, x, y, L, g, esp): z = min(5., .1 * L); q = [(x + L * u * cos(g) + (z if k % 2 else -z) * sen(g), y + L * u * sen(g) + (z if k % 2 else -z) * cos(g)) for k, u in enumerate(np.linspace(0, 1, 7))]; q = np.array(q, np.int32); cv2.polylines(im, [q], False, cor('#8a5a40').tolist(), esp + 3); cv2.polylines(im, [q], False, cor('#3a0814').tolist(), esp)
def depois(im, t, e):
    f = pulso(t)
    if f > .15: b = e['base']; [cv2.polylines(im, [np.array([(x, b[x] - 14 - 40 * (1 - f) - 10 * k) for x in range(70 - 6 * k, 262 + 6 * k, 6)], np.int32)], False, cor('#ffe04a').tolist(), 3) for k in range(3)]
    y1 = 384 + e['A']; u = float(chaves(t, [(2.98, 0), (7.6, 1), (7.9, 1), (9.8, 1.35), (15.4, 1.3), (20.5, 0)]))
    if u > .02:
        for k, (x, L, g, t0) in enumerate(((165, 62, -1.5, 0), (140, 34, -1.8, .25), (192, 36, -1.3, .4), (120, 22, -1.6, .6), (214, 22, -1.4, .7))): v = min(1.3, max(0, (u - t0) / (1 - t0))); v > .05 and raio(im, x, y1, L * v, g, 3 if k == 0 else 2)
        t > 5 and dor_luz(im, t, 5, 10, 165, y1 - 30, 40, 9)
    c = rampa(t, 14.6, 17) * (1 - rampa(t, 20.8, 23.6)); d = rampa(t, 17.4, 19.6)
    if c > 0: h = np.exp(-np.abs((X - 165) / 74.) ** 2.4); m = (YY > y1 - 1) & (YY < y1 + 26 * c * h); im[m] = (CALO if d > .5 else CART)[m]; m2 = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[m2] = cor('#8a3a5a' if d < .5 else '#8a5a40')
    if 12 < t < 22.2:
        for k in range(6): l = 1 if k % 2 else -1; ator(im, t, MAC if k < 3 else OSTEO, [((12.6 if k < 3 else 16.8) + k * .1, (165 + l * 170, 372 + k * 5)), ((13.6 if k < 3 else 17.8) + k * .1, (165 + l * 34, 350 + k * 8)), (15.8 if k < 3 else 20.6, (165 - l * 16, 356 + k * 6)), (16.6 if k < 3 else 21.6, (165 + l * 170, 372))], 6, k)
        for k in range(3): ator(im, t, CLAS, [(20.0 + k * .1, (330, 396)), (20.9, (210 - k * 40, 398)), (21.8, (170 - k * 10, 394)), (22.2, (-10, 396))], 7, k)
    f = rampa(t, 10.8, 11.5) * (1 - rampa(t, 22.8, 23.5))
    if f > 0:                                                                # bota: por cima e sola curva por baixo
        for d_, l in ((YY - (e['topo'] - 1 - 300 * (1 - f)), -1), ((e['base'] + 1 + 300 * (1 - f)) - YY, 1)): q = -np.broadcast_to(d_, (H, W)); L = 32 if l < 0 else 46; m = (q > 0) & (q < L); im[m] = cor('#2a3a6a'); im[m & (q < 9)] = cor('#c8d4ec'); im[m & (q > L - 5)] = cor('#7a90d0' if l < 0 else '#141c34'); [im.__setitem__(m & (np.abs(XX - x) < 15) & (q > 11), cor('#141c34')) for x in ((70, 165, 260) if l < 0 else ())]
class Pe(Membro):
    def estado(s, t): return -13 * pulso(t), 0, 0, 0
M = Pe(712, sup=226, inf=500, ossos=((300, 384),), nervo=None, vaso=274, camadas=(22, 14, 10), incha=13, depois=depois, esp_vaso=14, inteiro=True); mundo = M.mundo
CAM = CAM_M; RELOGIO = [(4.2, '>', 'PASSO A PASSO'), (5.8, '>>', 'KM 10'), (7.7, '>>', 'KM 30'), (10.3, '>', 'MAIS UM TREINO'), (12.6, '>', 'BOTA'), (14.2, '>>', 'DIA 5'), (16.8, '>>', 'SEMANA 2'), (20.2, '>>', 'SEMANA 5'), (99, '>>', 'SEMANA 8')]
ETIQ = [(3.0, 4.2, 'METATARSO', 'OSSO DO MEIO DO PÉ', 20, 84, (110, 342)), (4.4, 5.8, 'TRINQUINHA', 'TÃO FINA QUE NEM DÓI', 20, 404, (165, 376)), (6.0, 7.6, 'SEM DESCANSO', 'NÃO DÁ TEMPO DE COLAR', 20, 404, (165, 350)), (11.6, 12.6, 'BOTA', 'TIRA O PESO DO OSSO', 20, 404, lambda e, t: (130, e['topo'][130] - 18)), (13.4, 15.2, 'FAXINEIROS', 'LIMPAM A TRINCA', 20, 84, (190, 362)), (15.6, 17.2, 'CALO MOLE', 'UM CURATIVO NO OSSO', 20, 84, (165, 396)), (17.8, 19.9, 'OSTEOBLASTOS', 'FABRICAM OSSO NOVO', 20, 84, (150, 370)), (20.6, 22.6, 'OSTEOCLASTOS', 'LIXAM A SOBRA', 20, 84, (176, 396)), (24.2, 25.85, 'OSSO MAIS FORTE', 'DESCANSO FAZ PARTE', 20, 404, (165, 342))]
AVISO = (8.0, 10.2, 'NÃO CORRA|COM DOR!'); CLARAO = [8.9]; TREME = [(8.0, 9.8, 4)]
MUSICA = dict(seed=171, tom=5, bpm=128)
SONS = [(.3, 'impacto', 1.1), (.32, 'crac', .8), (.5, 'ai', 1), (.0, 'swish', .8, .25)] + [(p, 'toc', .7) for p in PIS if p < 7.6] + [(4.0, 'crac', .5), (5.4, 'crac', .6), (6.8, 'crac', .7), (8.0, 'impacto', .8), (8.1, 'erro', 1), (8.45, 'impacto', .8), (8.9, 'crac', 1.1), (9.35, 'impacto', .8), (10.9, 'mola', .9), (11.5, 'toc', .8), (13.2, 'nhac', 1), (14.2, 'nhac', .9), (15.0, 'cresce', 1, 1.6), (17.6, 'tique', 1, 1.4), (18.6, 'cresce', 1, 1.5), (21.0, 'raspa', .6, 1), (23.2, 'sobe', .9), (24.2, 'pronto', 1), (27.6, 'toc', .8), (28.2, 'toc', .8), (28.8, 'toc', .8), (29.4, 'swish', .8, .5)]
