"""#29 Bombinha na mão: explode, abre e queima. Virada: NÃO PONHA GELO! (queimadura). Certo: água corrente 20 min, pano limpo, hospital."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Bombinha na Mão', 'EXPLOSÃO', 'MESES DEPOIS'
rng = np.random.default_rng(290)
BX, BY = 228, 262


def _festa():
    im = fundo(['#3a2a7a', '#5a3a98', '#8a50b0', '#c870b0'], 300)
    for _ in range(40): x, y = int(rng.integers(0, FW)), int(rng.integers(0, 190)); im[y:y + 2, x:x + 2] = cor('#ffe9a0')
    cv2.circle(im, (56, 70), 20, cor('#fff4c8').tolist(), -1); cv2.circle(im, (64, 64), 17, cor('#4a3288').tolist(), -1)
    for y0, f in ((40, 0.), (110, 1.2)):                                     # bandeirinhas
        q = np.array([(x, y0 + 16 * sen(x / FW * pi)) for x in range(0, FW + 1, 6)], np.int32); cv2.polylines(im, [q], False, cor('#ffffff').tolist(), 1)
        for k, x in enumerate(range(8, FW - 14, 30)): y = int(y0 + 16 * sen((x + 9) / FW * pi)); c = ('#ff5a5a', '#ffd84a', '#5ad87a', '#5ac8ff', '#ff8ae0')[(k + int(f)) % 5]; cv2.fillPoly(im, [np.array([(x, y), (x + 19, y), (x + 19, y + 25), (x + 9, y + 17), (x, y + 25)], np.int32)], cor(c).tolist())
    morro(im, 300, 10, 36, '#3a2468', '#5a3a8a', 360, 1.); im[340:] = cor('#7a4a5a'); salpico(im, 342, FH, ['#94606c', '#5e3646'], 700, rng)
    for x, y, r in ((36, 262, 24), (268, 268, 20)): arvore(im, x, y, r, ('#1c2a4a', '#2c4468', '#48689a'), '#3a2440')
    return im
FES = _festa(); MAO, TOPO = punho('morena', ['#0a4a6a', '#1470a0', '#2a9ad8', '#8ad8ff', '#04222f'], 356)
def _bomba():
    im, al = vazio(60, 110); carne(im, al, [(30, 40, 13, 30, 100, 13)], k=3, tons=['#7a0a1a', '#c01a2a', '#ec3a3a', '#ff8a7a'], borda='#2a040a'); im[52:60][al[52:60]] = cor('#ffd84a'); im[74:82][al[74:82]] = cor('#ffd84a'); tubo(im, [(30, 28), (34, 14), (44, 6)], 3, '#1c1c1c', '#d8c8a0', None); al |= im.any(2); return im, al
BOM = _bomba(); NM = ruido(FW, FH, 4, 4, rng); FUM = [(rng.uniform(-1, 1), rng.uniform(-1, .4), rng.uniform(14, 30), rng.uniform(0, 1)) for _ in range(34)]


def cena(te):
    im = FES.copy(); s = ((FX_ - 110) / 160.) ** 2 + ((FY_ - 462) / 10.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8); d = treme(te, 7); m = MAO[0].copy(); q = np.hypot((FX_ - 236) / 62., (FY_ - 330) / 56.) + (NM - .5) * .5; tem = -2.0 < te < .3 or te < -10
    if te >= .3:
        v = rampa(te, .3, .5); pintura(m, MAO[1] & (q < 1.6), '#e8303f', np.clip(1.6 - q, 0, 1) * .8 * v); pintura(m, MAO[1] & (q < 1.15) & (NM > .42), '#2a1c1c', .75 * v); k = MAO[1] & (np.hypot((FX_ - 226) / 26., (FY_ - 322) / 18.) + (NM - .5) * .5 < v); m[k] = cor('#c41a38'); m[k & (NM > .5)] = cor('#8a1028')
        c = m.copy(); [tubo(c, [(210 + j * 9 + 1.5 * sen(z / 7), 330 + z) for z in np.arange(0, (60 - j * 9 % 25) * rampa(te, .7 + j * .1, 1.8 + j * .1), 3)], 4, '#7a0f22', '#d8203a', '#ff8a92') for j in range(5) if te > .95 + j * .1]; m[MAO[1]] = c[MAO[1]]
    elif -4.1 < te < -2.3: pintura(m, MAO[1] & (q < .8), '#f0a890', .5 * (1 - rampa(te, -3.3, -2.3)))
    if tem:
        y = BY - 64 + (110 * (1 - rampa(te, -2.0, -1.5)) if te > -10 else 0); queima = rampa(te, -1.4, .3) if te > -10 else 0; a, b = BX + 14 - 12 * queima, y + 6 + 18 * queima; por(im, (BOM[0][int(b - y):], BOM[1][int(b - y):]), BX - 30, y + int(b - y))
        if te > -1.4:
            for j in range(9): g = j * .7 + te * 31; r = 6 + (j * 5 + int(te * 30) * 3) % 13; cv2.line(im, (int(a), int(b)), (int(a + r * cos(g)), int(b + r * sen(g))), cor(('#ffffff', '#ffe066', '#ff9a2a')[j % 3]).tolist(), 2)
            cv2.circle(im, (int(a), int(b)), 5, (255, 255, 255), -1)
    por(im, (m, MAO[1]), d, 0)
    if .3 < te < 1.5:                                                        # explosão e fumaça
        u = (te - .3) / 1.2
        if u < .28: R = 40 + 330 * u; [cv2.circle(im, (BX, BY + 16), int(R * f), cor(c).tolist(), -1) for f, c in ((1, '#ff7a1a'), (.78, '#ffc02a'), (.5, '#fff4b0'))]; [cv2.line(im, (BX, BY + 16), (int(BX + R * 1.4 * cos(g)), int(BY + 16 + R * 1.4 * sen(g))), cor('#ffe066').tolist(), 5) for g in np.linspace(0, 6.28, 13)[:-1]]
        for x, y, r, f in FUM:
            R = int(r * (1 - max(0, u - .45) / .55)); R > 2 and u > .16 and (cv2.circle(im, (int(BX + x * 95 * u ** .5), int(BY + y * 110 * u ** .5 - 26 * u)), R, cor('#5a5060').tolist(), -1), cv2.circle(im, (int(BX + x * 95 * u ** .5 - 3), int(BY + y * 110 * u ** .5 - 26 * u - 3)), int(R * .8), cor('#8a8094' if f < .6 else '#b0a8b8').tolist(), -1))
    return im


CAM_FORA = [(-4, (200, 316, 1.9)), (-2.8, (200, 312, 1.7)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.7, (214, 326, 1.8)), (2.4, (222, 330, 2.3))]
ALVO = (226, 332); BATE = (.3, 13); GRITO = (.42, 1.1, 'BUM!', 40, 160, '#ffe066'); MIRA = 70

# ------------------------------------------------------------ dentro: cratera larga queimada
T = Tecido(291, casca=17, epi=60, derme=110, gord=80, fundo='musculo', suor=(16, 316), vaso=126, nervo=160); XC = 165; FIM = 384; RN = ruido(W, H, 5, 5, rng)
PAPEL = [(rng.uniform(-60, 60), rng.uniform(0, 1), int(rng.integers(0, 3)), rng.uniform(0, 6)) for _ in range(30)]


def antes(im, t, e):
    f = rampa(t, 4.1, 4.5) * (1 - rampa(t, 16, 22)); q = np.hypot((XX - XC) / 118., (YY - 250) / 150.) + (RN - .5) * .5; pintura(im, (YY >= e['topo']) & (q < 1), '#3a1c14', np.clip(1.15 - q, 0, 1) * .95 * f)
    if 7.8 < t < 11: pintura(im, (YY >= e['topo']) & (q < 1.25), '#dcecff', .5 * rampa(t, 8.2, 9.2) * (1 - rampa(t, 10, 11)))


def depois(im, t, e):
    if t < 4.1:                                                              # tubo descendo com pavio aceso
        y = float(chaves(t, [(2.95, -120), (3.7, 60), (4.05, 74)])); tubo(im, [(XC, y - 90), (XC, y + 100)], 77, '#2a040a', '#d8283a', None); im[int(max(0, y - 90)):int(y + 100), XC - 26:XC - 16] = cor('#ff8a7a'); [ret(im, XC - 37, y + a, 75, 14, '#ffd84a', '#fff0a0') for a in (0, 50)]; r = 10 + 34 * rampa(t, 3.4, 4.05); [cv2.circle(im, (XC, int(y + 134)), int(r * f), cor(c).tolist(), -1) for f, c in ((1, '#ff7a1a'), (.7, '#ffd02a'), (.4, '#ffffff'))]
    if 4.05 < t < 4.75:                                                      # bola de fogo
        u = (t - 4.05) / .7; R = 40 + 190 * u ** .5; [cv2.circle(im, (XC, 236), int(R * f * (1 - u * .9)), cor(c).tolist(), -1) for f, c in ((1, '#ff6a1a'), (.8, '#ffb02a'), (.55, '#fff0a0'))]; [cv2.ellipse(im, (XC, 250), (int(60 + 260 * v), int(40 + 230 * v)), 0, 0, 360, cor('#ffe9c0').tolist(), 3) for v in (u, u - .2) if v > 0]
    if 4.5 < t < 7.4: [cv2.circle(im, (int(XC + x + 8 * sen(t * 2 + g)), int(e['topo'][XC] - 10 - ((t - 4.5) * 60 + f * 160) % 170)), int(13 * (1 - rampa(t, 6, 7.4))) + 1, cor(('#5a5060', '#8a8094', '#6e6476')[c]).tolist(), -1) for x, f, c, g in PAPEL]
    for x, f, c, g in PAPEL:                                                 # papel e pólvora presos
        s = rampa(t, 10.6 + f, 11.3 + f); y = 262 + f * 90
        if t > 4.6 and s < 1: a = cv2.boxPoints(((float(XC + x * (1.1 - .8 * f) + 220 * s), float(y - 90 * s)), (11, 8), g * 57)).astype(np.int32); cv2.fillPoly(im, [a], cor(('#d8283a', '#ffd84a', '#1c1418')[c]).tolist()); cv2.polylines(im, [a], True, cor('#1c0a0a').tolist(), 1)
    gelo(im, e['topo'], t, 7.6, 9.8, XC); esfria(im, e['topo'], rampa(t, 8.1, 9) * (1 - rampa(t, 9.8, 10.8)), t, XC); agua(im, t, 10.0, 12.6, e['topo'], 130, '#6ad0ff'); gaze(im, e['topo'], t, 12.6, 16.2, XC, 140, .7)
F = Ferida(T, [(2.95, 60), (3.9, 200), (4.02, 246), (4.1, 330), (4.3, FIM)], FIM, larg=66, boca=1.45, bico=80, obj=None, estica=12, cav=[(4.05, .5), (4.3, 1.7), (4.7, .9), (5.0, 1.1), (5.3, 1)], nivel=[(4.8, 384), (6.6, 300), (8, 264), (10, 254)], incha=14, antes=antes, depois=depois, dor_=(4.1, 11.5), neu=8, mac=5); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.4, '>>', 'SEGUNDOS'), (9.9, '>', 'CÂMERA LENTA'), (12.6, '>', '20 MINUTOS'), (16.2, '>', 'NO HOSPITAL'), (18.6, '>>', 'SEMANA 1'), (21.2, '>>', 'SEMANA 4'), (99, '>>', 'MÊS 3')]
ETIQ = [(2.96, 3.8, 'PAVIO CURTO', 'NÃO DÁ TEMPO DE SOLTAR', 20, 404, (165, 176)), (4.8, 6.0, 'CRATERA', 'ABRE E QUEIMA JUNTO', 20, 404, (110, 330)), (6.1, 7.4, 'PÓLVORA', 'FICA PRESA NA CARNE', 20, 404, (165, 310)), (10.4, 12.4, 'ÁGUA CORRENTE', 'ESFRIA SEM CONGELAR', 20, 404, em(130, 12)), (12.9, 13.6, 'PANO LIMPO', 'E PRONTO-SOCORRO', 20, 404, em(130, -12))] + cura_etiq(FIM, ('PELE FECHADA', 'MAS FICA A MARCA'))
AVISO = (7.9, 9.8, 'NÃO PONHA|GELO!'); CLARAO = [4.05]; TREME = [(4.05, 5.4, 9)]
MUSICA = dict(seed=129, tom=4, bpm=128)
SONS = [(0, 'chia', 1, .3), (.3, 'impacto', 1.3), (.32, 'crac', .8), (.6, 'ai', 1), (2.95, 'chia', 1, 1.05), (4.05, 'impacto', 1.3), (4.06, 'rasga', 1, .7), (4.1, 'crac', .8), (5.4, 'chia', .7, 1.4), (6.0, 'bolhas', .8, 1.2), (7.8, 'toc', .8), (8.1, 'gelo', 1), (8.3, 'erro', 1), (9.0, 'gelo', .9), (10.1, 'agua', 1, 2.3), (12.9, 'toc', .7)] + CURA_SOM + [(28.4, 'chia', .7, 1.5)]
