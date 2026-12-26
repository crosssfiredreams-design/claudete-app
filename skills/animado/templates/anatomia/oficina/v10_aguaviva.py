"""#10 Queimadura de água-viva: o tentáculo dispara arpões com veneno. Virada: NÃO USE ÁGUA DOCE! Certo: vinagre e pinça."""
from base import *

NOME, LESAO, DEPOIS = 'Água-Viva', 'ÁGUA-VIVA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(110)
AX, AY = 148, 296


# ------------------------------------------------------------ fora: fundo do mar claro
def _mar():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 410, ['#8ef0ea', '#5edcdf', '#38c2d4', '#27a5c8', '#1f88b8', '#1f74a8'])
    for x, w in ((30, 26), (110, 40), (214, 30), (270, 18)): q = np.array([(x, 0), (x + w, 0), (x + w - 70, 400), (x - 100, 400)], np.int32); m = np.zeros((FH, FW), np.uint8); cv2.fillPoly(m, [q], 1); pintura(im, m > 0, '#d8fff4', .2)
    for x in range(FW): a = int(400 + 8 * sen(x / 26)); im[a:, x] = cor('#f0d898'); im[a:a + 4, x] = cor('#fff2c4')
    for _ in range(400): x, y = int(rng.integers(0, FW)), int(rng.integers(412, FH)); im[y, x:x + 2] = cor(['#d0ae68', '#fff2c4', '#b8925a'][int(rng.integers(0, 3))])
    for x, y, c, c2 in ((34, 404, '#ff6a7a', '#ffa8b0'), (262, 408, '#ff9a4a', '#ffcf90'), (284, 402, '#b06ae0', '#dcb0ff')):
        for k in range(6): g = .4 + k * .46; tubo(im, [(x, y), (x + 18 * cos(g), y - 24 * sen(g)), (x + 28 * cos(g + .2), y - 50 * sen(g + .1))], 7, '#5a1a3a', c, c2)
    for x, y, s, c, c2 in ((56, 250, 1, '#ffd23f', '#fff2a0'), (238, 330, -1, '#ff7a3a', '#ffc490'), (90, 340, 1, '#ffd23f', '#fff2a0')):
        cv2.ellipse(im, (x, y), (13, 8), 0, 0, 360, cor('#3a2a50').tolist(), -1); cv2.ellipse(im, (x, y), (12, 7), 0, 0, 360, cor(c).tolist(), -1); cv2.fillPoly(im, [np.array([(x - s * 11, y), (x - s * 21, y - 8), (x - s * 21, y + 8)], np.int32)], cor(c).tolist()); cv2.line(im, (x, y - 5), (x, y + 5), (255, 255, 255), 3); cv2.circle(im, (x + s * 7, y - 2), 1, (20, 16, 30), -1); cv2.line(im, (x - 4, y - 5), (x + 5, y - 5), cor(c2).tolist(), 1)
    return im
MAR = _mar()


def _perna():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; carne(im, al, [(190, -60, 62, 176, 120, 58), (176, 120, 58, 168, 240, 46), (168, 240, 46, 164, 372, 33), (164, 372, 33, 160, 426, 34)], 'morena', 9, r)
    carne(im, al, [(160, 424, 32, 96, 452, 24), (96, 452, 24, 70, 460, 17)], 'morena', 7); p = PELES['morena'][0]; pintura(im, al & (np.hypot((FX_ - 176) / 9., (FY_ - 408) / 10.) < 1), p[2], .55); cv2.ellipse(im, (177, 409), (10, 11), 0, 10, 150, cor(p[1]).tolist(), 2); cv2.ellipse(im, (64, 452), (8, 4), -18, 0, 360, cor(p[0]).tolist(), -1); cv2.ellipse(im, (64, 452), (6, 3), -18, 0, 360, cor('#f7c3bf').tolist(), -1)
    for q in ([(204, 60), (196, 150), (186, 230)], [(150, 330), (148, 370)], [(56, 468), (72, 470), (84, 466)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[1]).tolist(), 1)
    i2, a2 = vazio(FW, FH); carne(i2, a2, [(200, -80, 84, 188, 120, 76)], k=7, tons=['#a03a10', '#e0641c', '#ff9438', '#ffc070'], borda='#4a1804'); ba = 82 + (FX_ - 190) * .12 + 2 * np.sin(FX_ / 9.); i2[FY_ > ba - 9] = (i2[FY_ > ba - 9] * .86).astype(np.uint8); i2[np.abs(FY_ - ba + 9) < 1] = cor('#fff2d0'); i2[np.abs(FY_ - ba) < 1.6] = cor('#4a1804'); a2 &= FY_ < ba + 1; cv2.line(i2, (222, 0), (228, 72), cor('#fff2d0').tolist(), 4)
    s = al & (FY_ >= ba) & (FY_ < ba + 7); im[s] = (im[s] * .7).astype(np.uint8); im[a2] = i2[a2]; al |= a2; return im, al
PERNA = _perna()


def medusa(im, te, x, y, puls):
    """sino em (x, y) + tentáculos ondulando."""
    r = 40 + 4 * puls
    for k in range(9):
        a = x - r * .8 + k * r * .2; q = [(a + (9 + 16 * u) * sen(u * 5 + te * 4 + k * 1.3) * u + (22 * u * u if x < 120 else -22 * u * u) * 0, y + 14 + 150 * u * (.7 + .3 * ((k * 7) % 5) / 4)) for u in np.linspace(0, 1, 14)]; tubo(im, q, 3 if k % 2 else 4, '#6a2a7a', '#ff9ae0' if k % 2 else '#d86ad0', '#ffd8f8' if k % 2 == 0 else None)
    m = np.hypot((FX_ - x) / r, (FY_ - y) / (r * .95)) < 1; m &= FY_ < y + 12 + 4 * np.sin(FX_ / 4. + te * 5); l = np.hypot((FX_ - x + r * .35) / r, (FY_ - y + r * .5) / r); c = cores('#fff0ff', '#ffc0f0', '#f08ae0', '#c45ac8')[np.digitize(l, [.3, .62, .95])]; im[m] = (im[m] * .18 + c[m] * .82).astype(np.uint8)
    b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#6a2a7a')
    for a in (-16, 0, 16): cv2.ellipse(im, (int(x + a), int(y - 6)), (6, 9), 0, 0, 360, cor('#ff7ac8').tolist(), 2)


def pm(te):
    if te < 0: return chaves(te, [(-4, (-90, 60)), (-2.6, (-90, 60)), (-1.2, (20, 90)), (0, (72, 150))])
    return chaves(te, [(0, (72, 150)), (.3, (98, 164)), (.55, (92, 160)), (1.4, (-90, 90))])
MARCAS = [[(118 + 9 * sen(u * 7 + k) + k * 13, AY - 44 + 92 * u + k * 4) for u in np.linspace(0, 1, 12)] for k in range(4)]


def cena(te):
    im = MAR.copy(); s = ((FX_ - 130) / 90.) ** 2 + ((FY_ - 472) / 9.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8); d = PERNA[0].copy(); v = rampa(te, .35, 1.6) if te > 0 else 1 - rampa(te, -3.3, -2.2); rec = 5 * sen((te - .3) * 40) * math.exp(-(te - .3) * 4) if te > .3 else 0
    if v > 0 and te < 15:
        g = np.zeros((FH, FW), np.uint8); [cv2.polylines(g, [np.round(q).astype(np.int32)], False, 1, 5) for q in MARCAS]; lar = cv2.dilate(g, np.ones((13, 13), np.uint8)) > 0
        if te > 0: pintura(d, lar & PERNA[1], '#ff5a5a', .5 * v); pintura(d, (g > 0) & PERNA[1], '#c81a38', .9 * v); d[(g > 0) & PERNA[1] & ((FY_ + FX_ // 3) % 9 < 3) & (v > .6)] = cor('#ee6a68')
        else: pintura(d, (g > 0) & PERNA[1], '#e8907a', .5 * v)
    por(im, (d, PERNA[1]), rec, 0); x, y = pm(te); medusa(im, te, x, y, sen(te * 6)) if x > -80 else None
    if .28 < te < .6:
        for k in range(10): a, b = 110 + (k * 29) % 62, AY - 44 + (k * 41) % 96; cv2.line(im, (a, b), (a + 7, b - 8 * (-1) ** k), cor('#ffff9a').tolist(), 2); cv2.line(im, (a + 7, b - 8 * (-1) ** k), (a + 11, b + 3), cor('#ffff9a').tolist(), 2)
    for k in range(14): u = (te * .35 + k * .137) % 1; b = (k * 61 + 10) % FW; cv2.circle(im, (int(b + 5 * sen(u * 12 + k)), int(470 - 480 * u)), 2 + k % 3, cor('#e8fffa').tolist(), 1)
    return im


CAM_FORA = [(-4, (146, 296, 2.1)), (-2.8, (146, 292, 1.8)), (-1.6, (150, 250, 1.0)), (.8, (150, 250, 1.0)), (1.5, (146, 292, 1.8)), (2.4, (142, 296, 2.3))]
ALVO = (AX - 8, AY); BATE = (.3, 3); GRITO = (.36, 1.1, 'ZAAAP!', 150, 60, '#ffff6a'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(71, casca=9, epi=50, derme=126, gord=74, suor=(18, 314), vaso=134, nervo=160); XC = 165
CAPS = [(38 + k * 25.5, k) for k in range(11)]; VEN = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 1), int(rng.integers(2, 4)), k % 11) for k in range(150)]
PRIM = {1, 3, 5, 7, 9}                                                       # disparam no toque; as outras só com água doce
def tiro(k): return 3.75 + (k // 2) * .1 if k in PRIM else 9.35 + k * .06


def capsula(im, x, y, disp, t):
    """bolsinha com arpão enrolado; disp = 0 armada, 1 disparada."""
    cv2.ellipse(im, (int(x), int(y)), (11, 14), 0, 0, 360, cor('#4a1a5a').tolist(), -1); cv2.ellipse(im, (int(x), int(y)), (9, 12), 0, 0, 360, cor('#ffb0f0' if not disp else '#c890c8').tolist(), -1); cv2.ellipse(im, (int(x - 3), int(y - 5)), (2, 4), 20, 0, 360, (255, 240, 255), -1)
    if not disp:
        for r in (3, 5, 7): cv2.ellipse(im, (int(x), int(y + 1)), (r, r - 1), 0, 30 * r, 30 * r + 270, cor('#7a2a9a').tolist(), 1)
        cv2.line(im, (int(x), int(y + 6)), (int(x), int(y + 15)), cor('#fff2a0').tolist(), 2)


def garrafa():
    im, al = vazio(150, 220); carne(im, al, [(96, 30, 40, 70, 108, 38), (70, 108, 38, 46, 156, 13), (46, 156, 13, 38, 178, 11)], k=6, tons=['#5a7a1c', '#8fb03a', '#c4dc6a', '#eaf4b0', '#ffffff'], borda='#2a3a0c'); carne(im, al, [(38, 176, 14, 37, 180, 14)], k=1, tons=['#5a7a1c', '#8fb03a', '#c4dc6a'], borda='#2a3a0c'); cv2.ellipse(im, (36, 187), (10, 5), 18, 0, 360, cor('#2a3a0c').tolist(), -1); cv2.ellipse(im, (36, 188), (7, 3), 18, 0, 360, cor('#dce86a').tolist(), -1)
    q = np.array([(52, 48), (124, 72), (108, 118), (38, 92)], np.int32); cv2.fillPoly(im, [q], cor('#fff8ea').tolist()); cv2.polylines(im, [q], True, cor('#2a3a0c').tolist(), 1); cv2.circle(im, (82, 84), 13, cor('#e0503a').tolist(), -1); cv2.circle(im, (78, 80), 5, cor('#ff9a80').tolist(), -1); cv2.line(im, (84, 71), (88, 64), cor('#3a8a3a').tolist(), 3); return im, al
GARR = garrafa()


def mundo(t):
    ven = rampa(t, 4.1, 6.2) + .6 * rampa(t, 9.6, 11); fora_ = rampa(t, 16.6, 21.5); alto = float(chaves(t, [(4.4, 0), (7, 12), (9.4, 15), (11, 26), (15, 26), (18.5, 13), (22.6, 0)])); h = alto * np.exp(-np.abs((X - XC) / 128.) ** 4) * (1 + .14 * np.sin(X / 9.) * rampa(t, 5, 7)); topo = T.sup - h
    M = Mapa(T.im, [T.sup, T.epi, T.gord], [topo, T.epi - h * .75, T.gord]); im = M.im; corrente(im, t, M, T.vy, vel=46 + 28 * (5 < t < 17)); pintura(im, YY >= topo, '#ff2f45', np.clip(1.1 - np.hypot((XX - XC) / 165., (YY - 290) / 110.), 0, 1) * .46 * min(1, ven) * (1 - fora_)); pintura(im, YY >= topo, '#b04ae0', np.clip(1.05 - np.hypot((XX - XC) / 150., (YY - 262) / (10 + 60 * min(1.4, ven))), 0, 1) * .5 * min(1, ven) * (1 - fora_))
    dor(im, t, 4.0, 8.6, M, T.ny, 150, 230); dor(im, t, 9.6, 12.4, M, T.ny, 180, 260)
    desc = float(chaves(t, [(2.95, -170), (3.6, 0), (14.6, 0), (15.0, -8), (15.7, -260)])); some = t > 15.8; trava = rampa(t, 12.3, 13.4)
    prof = lambda k: 34 + (k * 17) % 30
    for x, k in CAPS:                                                        # arpões na pele
        u = rampa(t, tiro(k), tiro(k) + .13); solta = rampa(t, 14.6, 15.0)
        if u <= 0 or solta >= 1: continue
        y0 = topo[int(x)] - 6 + desc; y1 = topo[int(x)] + prof(k) * u * (1 - solta); q = [(x + 2.4 * sen(y / 4.), y) for y in np.arange(y0, y1, 2)]
        if len(q) > 1: tubo(im, q, 2, '#4a1a5a', '#fff2a0', None)
        cv2.fillPoly(im, [np.array([(x - 5, y1 - 5), (x + 5, y1 - 5), (x, y1 + 6)], np.int32)], cor('#fff8d0').tolist()); cv2.polylines(im, [np.array([(x - 5, y1 - 5), (x + 5, y1 - 5), (x, y1 + 6)], np.int32)], True, cor('#4a1a5a').tolist(), 1)
    for a, b, f, r, k in VEN:                                                # veneno se espalhando
        t0 = tiro(k) + .15 + f * .5; u = rampa(t, t0, t0 + 1.6) * (1 if t < 17 else 1 - rampa(t, 17 + f * 2.6, 17.7 + f * 2.6))
        if u > 0: x = CAPS[k][0] + a * 26 * u; y = topo[int(np.clip(x, 0, W - 1))] + prof(k) + b * 48 * u; cv2.circle(im, (int(x), int(y)), r + 1, cor('#4a0a6a').tolist(), -1); cv2.circle(im, (int(x), int(y)), r, cor('#d07aff').tolist(), -1); im[min(H - 1, int(y) - 1), int(np.clip(x - 1, 0, W - 1))] = 255
    if not some and t > 2.9:                                                 # tentáculo
        yb = topo - 6 + desc; m = (YY < yb) & (YY > yb - 46 + 6 * np.sin(X / 14. + t * 2)); im[m] = cor('#f08ae0'); im[m & (YY > yb - 7)] = cor('#ffc0f0'); im[m & (YY < yb - 36)] = cor('#c45ac8'); im[m & ((XX + (YY * .7).astype(int)) % 23 < 2)] = cor('#ffd8f8'); e = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0); im[e] = cor('#6a2a7a')
        if trava > 0: pintura(im, m, '#e8f0a0', .45 * trava)
        for x, k in CAPS: capsula(im, x, yb[int(x)] - 17 + (sen(t * 40 + k) * 1.5 if tiro(k) - .35 < t < tiro(k) else 0), t > tiro(k), t); (12.9 < t and k not in PRIM) and None
        for x, k in CAPS:
            if tiro(k) < t < tiro(k) + .14: cv2.circle(im, (int(x), int(topo[int(x)] - 3)), 9, cor('#ffffb0').tolist(), -1)
    agua(im, t, 8.7, 10.9, topo - (44 if t < 15 else 0), 44, '#7ad8ff')
    if 11.4 < t < 14.6: agua(im, t, 11.7, 14.2, topo - 44, 44, '#dce86a'); x = float(chaves(t, [(11.3, 330), (11.8, 190), (13.6, 150), (14.2, 330)])); jor = 11.8 < t < 13.6; xb, yb = int(x + 5), int(topo[int(np.clip(x, 0, W - 1))] - 40); jor and tubo(im, [(xb + 1.5 * sen(y / 5. - t * 22), y) for y in range(168, max(172, yb), 4)], 8, '#8a9a2a', '#dce86a', '#fbffd0'); por(im, GARR, x - 30, -22)
    if 14.2 < t < 15.8: y = float(chaves(t, [(14.2, -300), (14.6, 0), (15.0, -8), (15.7, -262)])); por(im, PIN, XC - 60, topo[XC] - 324 + y)
    for k in range(6): x = 70 + k * 38; ator(im, t, NEU, [(15.4 + k * .1, (x, T.vy(x))), (16.6 + k * .1, (x + 5, M.y(x, 314))), (19.2, (x - 5, M.y(x, 306))), (20.3, (x, T.vy(x)))], 7, k)
    for k in range(5): x = 60 + k * 50; ator(im, t, MAC, [(16.2 + k * .12, (x, T.vy(x))), (17.4 + k * .1, (x + 6, M.y(x, 296))), (19.8, (x + 20, M.y(x, 288))), (21.2, (x, T.vy(x)))], 6, k)
    for k in range(6): x = 76 + k * 36; ator(im, t, FIBR, [(19.8 + k * .1, (x, 372)), (20.8, (x + 5, 312)), (23.2, (x - 4, 308)), (24.0, (x, 372))], 3, k)
    return im, dict(topo=topo, desc=desc, M=M)


PIN = pinca()
CAM = [(2.2, (165, 330, 1.2)), (3.0, (165, 320, 1.0)), (3.7, (165, 236, 1.6)), (4.4, (165, 262, 1.5)), (6.4, (165, 300, 1.2)), (8.4, (165, 260, 1.05)), (9.6, (165, 240, 1.25)), (11.0, (165, 250, 1.1)), (12.2, (165, 240, 1.0)), (14.6, (165, 240, 1.05)), (16.2, (165, 270, 1.05)), (18.0, (165, 290, 1.35)), (21.0, (165, 290, 1.3)), (24.2, (165, 300, 1.1)), (26.2, (165, 330, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (8.6, '>>', 'SEGUNDOS'), (11.2, '>', 'CÂMERA LENTA'), (14.3, '>', 'DO JEITO CERTO'), (15.8, '>', 'COM CUIDADO'), (18.4, '>>', 'HORAS'), (21.4, '>>', 'DIA 3'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.75, 'TENTÁCULO', 'CHEIO DE CÁPSULAS', 20, 404, lambda e, t: (165, e['topo'][165] - 22 + e['desc'])),
        (3.85, 5.0, 'ARPÕES', 'ACELERAM MAIS QUE BALA', 20, 404, lambda e, t: (165.5, e['topo'][165] + 30)),
        (5.2, 6.7, 'VENENO', 'ATACA OS NERVOS', 20, 404, (150, 300)),
        (6.8, 8.5, 'CÁPSULAS ARMADAS', 'AINDA VÃO DISPARAR', 20, 404, lambda e, t: (140, e['topo'][140] - 22)),
        (12.2, 14.1, 'VINAGRE', 'TRAVA AS CÁPSULAS', 20, 404, lambda e, t: (140, e['topo'][140] - 22)),
        (14.4, 15.7, 'PINÇA', 'NUNCA COM A MÃO', 20, 404, lambda e, t: (165, e['topo'][165] - 26 + e['desc'])),
        (16.8, 18.6, 'NEUTRÓFILOS', 'CHEGAM PRIMEIRO', 20, 84, lambda e, t: (150, e['M'].y(150, 312))),
        (18.7, 20.6, 'MACRÓFAGOS', 'LIMPAM O VENENO', 20, 404, lambda e, t: (172, e['M'].y(160, 292))),
        (21.4, 23.2, 'PELE', 'SE REFAZ', 20, 84, lambda e, t: (165, e['topo'][165] + 8)),
        (24.0, 25.85, 'VENENO ZERO', 'MAR LIBERADO', 20, 404, lambda e, t: (165, e['topo'][165] + 14))]
AVISO = (8.95, 11.0, 'NÃO JOGUE|ÁGUA DOCE!'); CLARAO = [3.75, 9.45]; TREME = [(3.75, 4.4, 3), (9.4, 10.2, 3)]
MUSICA = dict(seed=80, tom=-1, bpm=120)
SONS = [(0, 'bolhas', .7, .3), (.3, 'choque', 1.1, .6), (.36, 'ai', 1), (3.0, 'cai', .8, .5), (3.75, 'choque', 1.1, .6), (3.8, 'crava', .5), (4.4, 'bolhas', 1, 1.8), (6.8, 'tique', 1, 1.4), (8.7, 'agua', 1, 2.1), (9.4, 'choque', 1.2, .8), (9.5, 'erro', .9), (11.8, 'agua', .9, 2.3), (12.6, 'chia', .5, .8), (14.6, 'metal', .7), (15.0, 'mola', 1), (15.3, 'sobe', 1), (17.0, 'nhac', 1), (17.8, 'nhac', 1), (18.5, 'nhac', 1), (19.2, 'nhac', .8), (20.0, 'cresce', 1, 3.6), (23.9, 'pronto', 1), (28.4, 'bolhas', .7, 1.5)]
