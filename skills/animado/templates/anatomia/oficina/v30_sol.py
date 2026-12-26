"""#30 Queimadura de sol: o raio UV quebra o DNA, a pele morre e descasca. Virada: NÃO PUXE A PELE! Certo: sombra, água fresca, hidratante, protetor."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Queimadura de Sol', 'QUEIMADO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(300)
BX = 120


def _praia():
    im = fundo(['#38b8f0', '#5cc8f4', '#8adcf8', '#c0f0fc'], 250); im[244:300] = cor('#1a9ac8')
    for k in range(26): x, y = int(rng.integers(0, FW)), int(rng.integers(248, 296)); cv2.line(im, (x, y), (x + 10, y), cor(('#5ad0ec', '#0f7aa8')[k % 2]).tolist(), 2)
    for x in range(FW): a = int(298 + 4 * sen(x / 11.)); im[a:a + 5, x] = 255; im[a + 5:, x] = cor('#f4d890')
    salpico(im, 308, FH, ['#e0bc68', '#fff0c0', '#d0a850'], 900, rng); tubo(im, [(250, 214), (266, 330)], 6, '#5a3214', '#f4f4f4', None)
    for k in range(6): a0, a1 = pi + k * pi / 6, pi + (k + 1) * pi / 6; q = np.array([(248, 216)] + [(248 + 52 * cos(a), 216 + 42 * sen(a)) for a in np.linspace(a0, a1, 6)], np.int32); cv2.fillPoly(im, [q], cor(('#ff5a5a', '#ffffff')[k % 2]).tolist())
    return im
PRAIA = _praia(); MAO, TOPO = punho('clara', None, 372); NM = ruido(FW, FH, 6, 6, rng)
def sol(im, te, bravo):
    x, y = 118, 92
    for k in range(12): g = k * pi / 6 + te * .5; r = 62 + 5 * sen(te * 6 + k); q = np.array([(x + r * cos(g - .13), y + r * sen(g - .13)), (x + (r + 24) * cos(g), y + (r + 24) * sen(g)), (x + r * cos(g + .13), y + r * sen(g + .13))], np.int32); cv2.fillPoly(im, [q], cor('#ff9a1a').tolist())
    for r, c in ((55, '#c85a08'), (52, '#ffb81a'), (43, '#ffd84a')): cv2.circle(im, (x, y), r, cor(c).tolist(), -1)
    cv2.ellipse(im, (x - 20, y - 22), (15, 8), -35, 0, 360, cor('#fff6c0').tolist(), -1)
    for s in (-1, 1): cv2.ellipse(im, (x + s * 17, y - 2), (6, 9), 0, 0, 360, cor('#3a1c08').tolist(), -1); cv2.circle(im, (x + s * 17 - 2, y - 6), 2, (255, 255, 255), -1); bravo and cv2.line(im, (x + s * 28, y - 20), (x + s * 9, y - 12), cor('#3a1c08').tolist(), 5)
    cv2.ellipse(im, (x, y + 18), (14, 9), 0, 0 if bravo else 10, 180 if bravo else 170, cor('#3a1c08').tolist(), -1 if bravo else 3)


def cena(te):
    im = PRAIA.copy(); s = ((FX_ - 120) / 160.) ** 2 + ((FY_ - 482) / 9.) ** 2 < 1; im[s] = (im[s] * .75).astype(np.uint8); m = MAO[0].copy(); bravo = te > -1.8 or te < -10; sol(im, te, bravo); marca = np.abs(FX_ - 176 - 3 * np.sin(FY_ / 12.)) < 13
    if te > .3: v = rampa(te, .3, 1.8); pintura(m, MAO[1] & ~marca, '#ff2f3a', .62 * v); pintura(m, MAO[1] & ~marca & (NM > .62), '#ffb0a0', .6 * v)
    elif -4.1 < te < -2.4: pintura(m, MAO[1] & ~marca, '#c87a48', .28 * (1 - rampa(te, -3.4, -2.4)))
    por(im, (m, MAO[1]), 0, treme(te, 2))
    if -1.6 < te < 2.2 or te < -10:                                          # raios UV
        for k in range(5): u = (te * 1.6 + k * .37) % 1; x = 74 + k * 24; y0, y1 = 158, TOPO[min(FW - 1, x)] - 4; y = mistura(y0, y1 - 34, u) if te < .3 else mistura(y0, y1 - 24, u); q = [(x + 5 * sen((z + y) / 6.), y + z) for z in range(0, 34, 3)]; tubo(im, q, 6, '#4a0a8a', '#b04aff', '#f0d0ff'); cv2.fillPoly(im, [np.array([(x - 9, int(y) + 32), (x + 9, int(y) + 32), (x, int(y) + 46)], np.int32)], cor('#8a2ae0').tolist())
    if .5 < te < 2.4: [cv2.polylines(im, [np.array([(x + 5 * sen(z / 7. + te * 7), TOPO[x] - 8 - z) for z in range(0, 34, 4)], np.int32)], False, cor('#ff6a4a').tolist(), 3) for x in (60, 100, 140)]
    impacto(im, te, .28, BX, TOPO[BX] + 6, 62, 14); return im


CAM_FORA = [(-4, (BX + 14, 350, 1.8)), (-2.8, (BX + 14, 344, 1.6)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (BX + 14, 346, 1.6)), (2.4, (BX, 354, 2.2))]
ALVO = (BX, TOPO[BX] + 40); BATE = (.3, 4); GRITO = (.34, 1.05, 'TSSS!', 188, 128, '#e0202a'); MIRA = 70

# ------------------------------------------------------------ dentro
T = Tecido(301, casca=15, epi=74, derme=108, gord=80, fundo='musculo', suor=(16, 316), vaso=138, nervo=172); XC = 165
RAIO = [(18 + (k * 53) % 300, rng.uniform(0, 1), rng.uniform(34, 104)) for k in range(26)]; MORTA = [(12 + (k * 43) % 310, 258 + (k * 29) % 48, rng.uniform(0, 1)) for k in range(46)]; MEL = [((k * 37 + 9) % W, 256 + (k * 17) % 40, rng.uniform(0, 1)) for k in range(120)]
def raio(im, x, y, c=('#4a0a8a', '#b04aff', '#f4d8ff')): tubo(im, [(x + 5 * sen((z + y) / 6.), y - 44 + z) for z in range(0, 36, 3)], 6, *c); cv2.fillPoly(im, [np.array([(x - 8, int(y) - 11), (x + 8, int(y) - 11), (x, int(y) + 3)], np.int32)], cor(c[1]).tolist())
def dna(im, t, xc, y, larg, quebra, conserta):
    """dupla-hélice deitada que parte no meio."""
    for i in range(27):
        u = i / 26 - .5; g = u * 13 + t * 1.6; ab = quebra * (1 - conserta) * (26 if u > 0 else -26); x = xc + u * larg + ab; dy = ab * .35 * (1 if u > 0 else -1) * sen(u * 5); a, b = y + 26 * sen(g) + dy, y - 26 * sen(g) + dy
        if abs(u) < .05 and quebra > .5 and conserta < .5: continue
        cv2.line(im, (int(x), int(a)), (int(x), int(b)), cor(('#ffd84a', '#5ad8a0', '#ff7ab0', '#6ab8ff')[i % 4]).tolist(), 3); [(cv2.circle(im, (int(x), int(v)), 6, cor('#1c1440').tolist(), -1), cv2.circle(im, (int(x), int(v)), 4, cor(c).tolist(), -1)) for v, c in ((a, '#b8a0ff'), (b, '#7ae0ff'))]


def mundo(t):
    desc = rampa(t, 8.0, 9.4) * (1 - rampa(t, 16, 18.4)); inch = 7 * rampa(t, 5, 8) * (1 - rampa(t, 12, 17)); topo = T.sup - inch * np.exp(-((X - XC) / 140.) ** 2); M = Mapa(T.im, [T.sup, T.epi, T.gord, 600], [topo, T.epi - inch * .6, T.gord, 600]); im = M.im
    corrente(im, t, M, T.vy, vel=50); dor(im, t, 4.6, 12.0, M, T.ny, XC); v = rampa(t, 4.4, 8) * (1 - rampa(t, 13, 20)); pintura(im, YY > topo, '#ff2030', np.clip(1.2 - (YY - 240) / 190., 0, 1) * .55 * v)
    if v > 0: [cv2.circle(im, (x, int(M.y(x, T.epi[x] + 20))), int(9 + 3 * sen(t * 5 + x)), cor('#ff5a6a').tolist(), 2) for x in range(30, 320, 48)]  # vasos dilatados
    if 3.0 < t < 8.0:
        for x, f, p in RAIO:
            u = ((t - 3.0) * 1.05 + f) % 1; y = mistura(70, topo[x] + p, u); t > 3 + f * .3 and raio(im, x, y)
            if u > .9: cv2.circle(im, (x, int(y)), 9, cor('#ffe066').tolist(), -1); cv2.circle(im, (x, int(y)), 5, (255, 255, 255), -1)
    for x, y, f in MORTA:                                                    # células queimadas
        a = rampa(t, 5.6 + f * 2, 6.2 + f * 2) * (1 - rampa(t, 15.5 + f * 2, 16.5 + f * 2)); y1 = int(M.y(x, y))
        if a > .3: cv2.circle(im, (x, y1), 8, cor('#5a2a20').tolist(), -1); cv2.circle(im, (x, y1), 6, cor('#c8906a').tolist(), -1); [cv2.line(im, (x - 3, y1 - 3 * s), (x + 3, y1 + 3 * s), cor('#5a2a20').tolist(), 2) for s in (-1, 1)]
    if 6.1 < t < 7.95: f = rampa(t, 6.1, 6.4) * (1 - rampa(t, 7.6, 7.95)); c = (np.hypot((XX - XC) / 142., (YY - 330) / 66.) < f); im[c] = cor('#241a52'); b = c & (np.hypot((XX - XC) / 142., (YY - 330) / 66.) > f * .95); im[b] = cor('#ffe066'); f > .9 and dna(im, t, XC, 330, 200, rampa(t, 6.7, 6.9), 0)
    if desc > .02:                                                           # pele morta levantando em lascas
        im2 = im.copy(); puxa = rampa(t, 9.9, 10.8) * (1 - rampa(t, 11.6, 12))
        for a, b, s in ((14, 84, 1), (96, 178, -1), (190, 250, 1), (258, 318, -1)):
            cai = rampa(t, 16.0 + a / 200, 17.4 + a / 200)
            for x in range(a, b):
                w = (x - a) / (b - a); w = w if s > 0 else 1 - w; y0 = int(topo[x]); L = desc * 26 * w ** 2 + (puxa * 96 * w if a == 96 else 0) + cai * 260; seg = im2[y0:y0 + 13, x].copy(); im[y0:y0 + 13, x] = cor('#ff8a94') if w > .1 else seg; y1 = int(y0 - L); y1 > 2 and im.__setitem__((slice(y1, y1 + 13), x), (seg * .55 + cor('#fff0dc') * .45).astype(np.uint8)); y1 > 2 and im.__setitem__((slice(y1 + 12, y1 + 14), x), cor('#a87a5a')); y1 > 2 and im.__setitem__((slice(y1, y1 + 1), x), cor('#a87a5a'))
    if 9.4 < t < 12: por(im, PINCA, 178 - 60 - 78, float(chaves(t, [(9.4, -340), (9.85, topo[100] - 292 - 26), (9.9, topo[100] - 318), (10.8, topo[100] - 414), (11.4, topo[100] - 414), (12, -400)])))
    if 10.2 < t < 13: q = (np.abs(XX - 137) < 40) & (YY > topo) & (YY < topo + 24 * rampa(t, 10.2, 10.9)); im[q] = cor('#c41a38'); encher(im, t, q, CELR, HEM, 1, 1, '#8a1028'); lascas(im, t, 10.3, 40, 137, 244, VERM, 1, .8, larg=36)
    agua(im, t, 12.2, 14.2, topo, 90, '#8ae4ff')
    if 14.1 < t < 17: e_ = 15 * rampa(t, 14.5, 15.1) * (1 - rampa(t, 16.2, 17)) * (1 + .25 * np.sin(X / 15.)); m = (YY < topo + 1) & (YY > topo - e_); im[m] = cor('#c8f4d0'); im[m & (YY < topo - e_ + 3)] = cor('#ffffff'); [cv2.circle(im, (x, int(topo[x] + 8 + 50 * ((t * .8 + f) % 1))), 3, cor('#5ad8a0').tolist(), -1) for x, y, f in MORTA[:26] if 14.8 < t < 16.6]
    for x, y, f in MEL:                                                      # melanina sobe como guarda-chuva
        a = rampa(t, 17.6 + f * 1.4, 18.8 + f * 1.4); b = 1 - rampa(t, 24.6, 26) * .0
        if a > 0: y1 = int(mistura(T.epi[x] - 6, y, a)); cv2.circle(im, (int(x), y1), 3, cor('#5a2c10').tolist(), -1); cv2.circle(im, (int(x), y1 - 1), 1, cor('#b8703a').tolist(), -1)
    for k in range(6): x = 40 + k * 50; ator(im, t, MAC, [(13.4 + k * .1, (x, T.vy(x))), (15, (x + 10, 292)), (17, (x - 14, 280)), (18.6, (x, T.vy(x)))], 5, k)
    if 17.9 < t < 20.4: f = rampa(t, 17.9, 18.2) * (1 - rampa(t, 20.2, 20.4)); q = np.hypot((XX - XC) / 142., (YY - 360) / 66.); im[q < f] = cor('#241a52'); im[(q < f) & (q > f * .95)] = cor('#5ad8a0'); f > .9 and dna(im, t, XC, 360, 200, 1, rampa(t, 18.7, 19.3))
    if t > 20.8:                                                             # protetor rebate os raios
        e_ = 17 * rampa(t, 20.8, 21.4) * (1 - rampa(t, 25.2, 26)); m = (YY < topo + 1) & (YY > topo - e_ - 2 * np.sin(X / 9.)); im[m] = cor('#f8fbff'); im[m & (YY < topo - e_ + 3)] = cor('#8ad0ff')
        if t < 25.2:
            for x, f, p in RAIO[:14]:
                u = ((t - 21.2) * .9 + f) % 1
                if t > 21.4: yb = topo[x] - 20; u < .5 and raio(im, x, mistura(70, yb, u * 2)); u >= .5 and tubo(im, [(x + (z + 60 * (u - .5) * 2) * .8, yb - z - 60 * (u - .5) * 2 + 4 * sen(z / 5.)) for z in range(0, 34, 3)], 6, '#4a0a8a', '#b04aff', '#f4d8ff')
    return im, dict(topo=topo)
PINCA = pinca(); CELR = monte(rng, 92, 182, 226, 276, 7.8, 6.2)

CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 300, 1.0)), (4.4, (165, 260, 1.15)), (6.0, (165, 290, 1.1)), (7.8, (165, 300, 1.1)), (9.0, (165, 250, 1.3)), (11.0, (150, 230, 1.15)), (12.4, (165, 250, 1.0)), (14.4, (165, 250, 1.1)), (17.0, (165, 270, 1.2)), (18.4, (165, 320, 1.1)), (20.4, (165, 310, 1.1)), (21.6, (165, 250, 1.05)), (24.2, (165, 260, 1.0)), (26.2, (165, 340, 1.0))]
RELOGIO = [(6.0, '>', 'CÂMERA LENTA'), (8.0, '>>', '1 HORA NO SOL'), (11.9, '>>', 'DIA 3'), (14.2, '>', 'BANHO FRESCO'), (17.4, '>', 'HIDRATANTE'), (20.6, '>>', 'SEMANA 1'), (99, '>', 'NA PRÓXIMA VEZ')]
ETIQ = [(3.2, 4.8, 'RAIO UV', 'VOCÊ NÃO VÊ NEM SENTE', 20, 404, (165, 262)), (4.9, 6.0, 'VASOS', 'ABREM: PELE VERMELHA', 20, 404, lambda e, t: (126, 330)), (6.3, 7.7, 'DNA', 'O RAIO PARTE AO MEIO', 20, 84, (165, 330)), (8.2, 9.5, 'PELE MORTA', 'DESCOLA SOZINHA', 20, 404, em(90, -10)), (12.5, 14.0, 'ÁGUA FRESCA', 'TIRA O CALOR', 20, 404, em(130, 10)), (14.7, 16.4, 'HIDRATANTE', 'E BEBA MUITA ÁGUA', 20, 404, em(150, -6)), (18.2, 20.0, 'CONSERTO', 'ENZIMAS COLAM O DNA', 20, 84, (165, 360)), (21.6, 23.6, 'PROTETOR SOLAR', 'O RAIO NÃO PASSA', 20, 404, em(165, -8)), (23.9, 25.85, 'MELANINA', 'O GUARDA-SOL DA PELE', 20, 404, (120, 280))]
AVISO = (9.7, 11.7, 'NÃO PUXE|A PELE!'); CLARAO = [6.75]; TREME = [(10.0, 11.2, 3)]
MUSICA = dict(seed=130, tom=3, bpm=112)
SONS = [(0, 'zum', .9, .3), (.3, 'chia', 1.2, 1), (.6, 'ai', 1), (3.0, 'zum', .8, .8), (3.9, 'zum', .8, .8), (4.8, 'chia', .9, 1.4), (6.75, 'crac', 1), (6.8, 'choque', .7, .6), (8.2, 'raspa', .6, 1), (10.0, 'rasga', 1.1, .9), (10.2, 'erro', 1), (12.3, 'agua', 1, 1.7), (14.5, 'bolhas', .7, 1), (15.8, 'nhac', .8), (16.6, 'swish', .7), (18.7, 'plaq', 1, .8), (19.4, 'pronto', .7), (20.9, 'swish', .8), (21.8, 'mola', .5), (22.6, 'mola', .5), (23.4, 'sobe', .9), (24.0, 'pronto', 1), (28.4, 'zum', .6, 1)]
