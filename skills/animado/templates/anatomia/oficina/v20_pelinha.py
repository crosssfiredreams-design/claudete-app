"""#20 Pelinha da unha: puxa e leva pele viva junto. Virada: NÃO MORDA! (a boca leva bactéria, vira pus). Certo: cortar rente, água e sabão, creme."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Pelinha da Unha', 'PELE VIVA', 'DIAS DEPOIS'
rng = np.random.default_rng(200)
BX, BY = 122, 334


def _sala_aula():
    im = fundo(['#ffc8dc', '#ffd4e4', '#ffe0ec'], 380); [cv2.circle(im, (x + (y // 36 % 2) * 18, y), 5, cor('#ffb0cc').tolist(), -1) for y in range(14, 380, 36) for x in range(10, FW, 36)]
    ret(im, 0, 392, FW, 108, '#5a8ad8', '#8ab8ff', '#2a4a8a'); im[396:] = cor('#6a9ae8'); [ret(im, x, 430, 34, 3, '#8ab8ff') for x in range(0, FW, 60)]
    for x, h, c, c2 in ((214, 96, '#ff6a8a', '#ffa8bc'), (240, 116, '#ffd84a', '#fff0a0'), (266, 86, '#5ad0a0', '#a8f0d0')): ret(im, x, 392 - h, 23, h, c, c2, '#5a3a5a'); ret(im, x + 5, 392 - h + 12, 12, 8, '#ffffff')
    return im
SALA = _sala_aula(); MAO = dedao('clara'); p_ = PELES['clara'][0]


def _pinch(gap):
    """dois dedos descendo em pinça; as pontas se encontram em (110, 300)."""
    im, al = vazio(220, 310)
    carne(im, al, [(40, -40, 34, 62, 170, 27), (62, 170, 27, 98 - gap, 284, 18)], 'morena', 6); carne(im, al, [(190, -40, 36, 166, 160, 29), (166, 160, 29, 124 + gap, 282, 20)], 'morena', 6)
    carne(im, al, [(60 - gap + 14, 250, 7, 82 - gap + 6, 284, 7)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34'); return im, al
PI = [_pinch(g) for g in (0, 7, 16)]
def py(te):
    if te < 0: return float(chaves(te, [(-4, -340), (-2.0, -340), (-1.0, -34), (-.5, -40), (0, -26)]))
    return float(chaves(te, [(0, -26), (.22, 6), (.3, 6), (.7, -54), (.95, -60), (1.7, -350)]))


def cena(te):
    im = SALA.copy(); s = ((FX_ - 90) / 130.) ** 2 + ((FY_ - 414) / 9.) ** 2 < 1; im[s] = (im[s] * .75).astype(np.uint8); m = MAO[0].copy(), MAO[1]; v = rampa(te, .32, .7) if te > 0 else 0; sao = te < -2.2 and te > -10; y = py(te)
    if v > 0:
        q = np.hypot((FX_ - BX + 6) / 48., (FY_ - 342) / 32.); pintura(m[0], m[1] & (q < 1), '#e8303f', np.clip(1.1 - q, 0, 1) * .8 * v); x0 = 146; x1 = int(146 - 52 * v); c = m[0].copy(); tubo(c, [(x, 338 + 2 * sen(x / 7.) - (146 - x) * .06) for x in range(x1, x0 + 1, 4)], 15, '#8a1028', '#e2354a', '#ff8a92')
        for k in range(4): L = (44 - (k * 11) % 20) * rampa(te, .9 + k * .12, 2.1 + k * .1); L > 3 and tubo(c, [(100 + k * 13 + 1.5 * sen(z / 7.), 344 + z) for z in np.arange(0, L, 3)], 4, '#7a0f22', '#d8203a', '#ff8a92')
        m[0][m[1]] = c[m[1]]
    por(im, m, treme(te, 2), 0)
    if not sao:                                                              # a pelinha
        if te < .3 or te > 15: tubo(im, [(146, 336), (134, 326), (122, 316 - (4 if -.6 < te < .3 else 0)), (112, 312)], 9, '#7a3a2a', p_c(4), p_c(5))
        elif te < 1.75: yp = 300 + y; tubo(im, [(94 if te > .7 else 146 - 52 * v, 336), (100, 330 + (yp - 336) * .3), (108, yp + 14), (BX - 10, yp + 2)] if te < .75 else [(BX - 16, yp + 44), (BX - 6, yp + 28), (BX - 14, yp + 14), (BX - 10, yp)], 9, '#7a3a2a', p_c(4), '#ff9aa0')
    if y > -330: por(im, PI[0 if .2 < te < 1.8 else 1 if -.1 < te < .2 else 2], BX - 10 - 110, y)
    impacto(im, te, .28, BX, 330, 44, 12); return im
def p_c(k): c = p_[k]; return c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(v) for v in c)


CAM_FORA = [(-4, (BX + 16, BY + 10, 2.0)), (-2.8, (BX + 16, BY + 10, 1.8)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (BX + 8, BY + 8, 1.8)), (2.4, (BX, BY + 8, 2.5))]
ALVO = (BX, BY + 10); BATE = (.3, 4); GRITO = (.34, 1.05, 'RIIIP!', 182, 200, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro: uma tira de pele descolando
T = Tecido(201, casca=14, epi=58, derme=120, gord=74, fundo='osso', suor=(20, 312), vaso=134, nervo=170, papila=10); XC = 165; FIM = 318; DE = _pinch(0)
TIRA = T.im.copy()


def frente(im, t, e):
    """a tira levanta da direita para a esquerda, como adesivo."""
    if t < 5.5:
        u = rampa(t, 3.3, 4.75); solta = rampa(t, 4.75, 5.5); xa = 122 + 96 * (1 - u); L = 218 - xa; ty = 250 * solta
        if L > 3:
            q = []
            for i in range(22): w = i / 21; a = w * 1.9; R = 28 + L * .55; q.append((xa + R * sen(a) * .8 + L * .12 * w, 242 - R * (1 - cos(a)) * 1.15 - 4 - ty))
            tubo(im, q, 31, '#6a2434', '#e87a98', None); tubo(im, [(x - 0, y - 7) for x, y in q], 13, '#a8703c', '#f0c48a', '#fff0d0'); [cv2.circle(im, (int(x), int(y + 6)), 3, cor('#7a2a6a').tolist(), -1) for x, y in q[1::2]]
            x, y = q[-1]; por(im, DE, x - 110, y - 296)
        else: por(im, DE, 218 - 110, 236 - 296 - 120 * (1 - rampa(t, 2.95, 3.3)))


def _dentes():
    im, al = vazio(330, 330); ret(im, 0, 0, 330, 200, '#f07a8c', '#ffb0b8', '#8a2440'); al[:200] = True
    for k, x in enumerate((22, 92, 168, 242)): carne(im, al, [(x + 16, 190, 27, x + 18, 276 - (6 if k in (0, 3) else 0), 30), (x + 48, 190, 27, x + 46, 276 - (6 if k in (0, 3) else 0), 30)], k=9, tons=['#a8a4c0', '#cfd0e2', '#eceef6', '#ffffff'], borda='#4a3a5a')
    return im, al
DT = _dentes()
def _tesoura():
    im, al = vazio(330, 160)
    for s in (-1, 1): q = np.array([(6, 82 + s * 3), (150, 82 + s * 26), (200, 82 + s * 16), (190, 82 - s * 4), (110, 82)], np.int32); cv2.fillPoly(im, [q], cor('#c8d2e6' if s < 0 else '#8f9cb8').tolist()); cv2.polylines(im, [q], True, cor('#1c2236').tolist(), 2); tubo(im, [(190, 82 - s * 6), (260, 82 + s * 32), (330, 82 + s * 46)], 21, '#0a3a5a', '#2aa0d8', '#a4e4ff')
    cv2.circle(im, (178, 82), 9, cor('#1c2236').tolist(), -1); cv2.circle(im, (178, 82), 6, cor('#f4f8ff').tolist(), -1); al |= im.any(2); return im, al
TES = _tesoura()


def depois(im, t, e):
    f = rampa(t, 8.4, 9.6) * (1 - rampa(t, 11.4, 13)); q = np.hypot((XX - XC) / 78., (YY - 290) / 44.); f > 0 and pintura(im, (q < 1) & (YY > e['topo']), '#f4f0a0', np.clip(1 - q, 0, 1) * .85 * f)
    for k in range(18): x = 118 + k * 6; a = 7.9 + (k * 5 % 9) * .06; ator(im, t, BAC, [(a, (x, 200)), (a + .7, (x, 268)), (a + 1.8, (x, 276 + (k * 11) % 44)), (11.2 + k * .04, (x, 276 + (k * 13) % 40)), (12.0 + k * .04, (x + 140, 160))], 8, k)
    if 6.9 < t < 9.2: y = float(chaves(t, [(6.9, -330), (7.6, -40), (7.85, 14), (8.3, 10), (9.2, -350)])); por(im, DT, 0, e['topo'][40] - 306 + y)
    for k in range(5): x = 110 + k * 28; ator(im, t, NEU, [(8.4 + k * .1, (x, T.vy(x))), (9.5 + k * .1, (x, 316 - (k % 2) * 24)), (11.4, (x + 6, 312)), (12.6, (x, T.vy(x)))], 7, k)
    agua(im, t, 10.0, 12.2, e['topo'], 100, '#7ad8ff')
    if 10.2 < t < 12: [(cv2.circle(im, (int((k * 47 + t * 60) % W), int(e['topo'][k * 47 % W] - 4 - (k * 11) % 26)), 4 + k % 5, cor('#f4fcff').tolist(), -1), cv2.circle(im, (int((k * 47 + t * 60) % W), int(e['topo'][k * 47 % W] - 4 - (k * 11) % 26)), 4 + k % 5, cor('#7ab8d8').tolist(), 1)) for k in range(24)]
    if 5.5 < t < 13.6 and not 7.6 < t < 8.6: s = 1 if t < 12.9 else 0; L = 24 * s + 1; L > 2 and tubo(im, [(122 - 34, e['topo'][88] + 1), (104, e['topo'][104] - 10), (118, e['topo'][118] - 26)], 10, '#7a3a2a', '#f0c48a', '#fff0d0')      # toco de pelinha
    if 12.1 < t < 13.7: x = float(chaves(t, [(12.1, 340), (12.7, 84), (12.95, 80), (13.7, 360)])); por(im, TES, x, e['topo'][100] - 92)
    if 12.9 < t < 13.6: u = (t - 12.9) / .7; tubo(im, [(104 - 40 * u, e['topo'][104] - 14 - 120 * u), (118 - 40 * u, e['topo'][118] - 28 - 120 * u)], 10, '#7a3a2a', '#f0c48a', '#fff0d0')
    if 21.6 < t < 25.6: e_ = 13 * rampa(t, 21.8, 22.6) * (1 - rampa(t, 24.8, 25.6)) * (1 + .25 * np.sin(X / 15.)); m = (YY < e['topo'] + 1) & (YY > e['topo'] - e_); im[m] = cor('#fff4d8'); im[m & (YY < e['topo'] - e_ + 3)] = cor('#ffffff')
F = Ferida(T, [(2.95, 60), (3.4, 240), (3.6, 252), (4.7, 304), (5.0, FIM)], FIM, larg=44, boca=1.2, bico=26, obj=None, entra=3.6, estica=2, cav=[(3.6, .25), (4.75, 1)], nivel=[(4.9, 318), (6.6, 270), (8.4, 252), (12, 248)], incha=16, frente=frente, depois=depois, dor_=(3.6, 11.0), neu=6, mac=4); mundo = F.mundo
CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 300, 1.0)), (4.0, (165, 230, 1.0)), (5.4, (165, 240, 1.05)), (6.6, (165, 290, 1.35)), (7.4, (165, 250, 1.0)), (9.6, (165, 270, 1.15)), (12.2, (165, 260, 1.05)), (13.8, (165, 270, 1.15)), (15.2, (165, 290, 1.45)), (18.0, (165, 290, 1.4)), (21.4, (165, 280, 1.35)), (24.2, (165, 290, 1.1)), (26.2, (165, 340, 1.0))]
RELOGIO = [(5.4, '>', 'CÂMERA LENTA'), (6.9, '>>', 'SEGUNDOS'), (8.4, '>', 'O ERRO'), (9.9, '>>', 'DIA 2: PUS'), (12.2, '>', 'ÁGUA E SABÃO'), (14.0, '>', 'CORTE RENTE'), (16.4, '>>', 'HORAS'), (18.6, '>>', 'DIA 2'), (21.2, '>>', 'DIA 4'), (99, '>>', 'DIA 7')]
ETIQ = [(3.4, 4.7, 'PELINHA', 'PUXA A PELE VIVA JUNTO', 20, 404, (165, 262)), (5.2, 6.8, 'NERVOS', 'POR ISSO ARDE TANTO', 20, 404, lambda e, t: (130, 330)), (9.2, 9.95, 'PUS', 'A BOCA TEM BACTÉRIA', 20, 404, (165, 296)), (10.4, 12.0, 'ÁGUA E SABÃO', 'LAVAM A BACTÉRIA', 20, 404, em(130, 12)), (12.4, 13.5, 'TESOURA LIMPA', 'CORTE SEM PUXAR', 20, 404, em(104, -10)),
        (13.7, 14.9, 'PLAQUETAS', 'GRUDAM NAS BORDAS', 20, 404, em(150, 40)), (15.0, 16.6, 'FIBRINA', 'COSTURA O BURACO', 20, 404, em(165, 44)), (16.8, 18.5, 'MACRÓFAGOS', 'FAZEM A FAXINA', 20, 84, (171, 284)), (18.9, 20.7, 'FIBROBLASTOS', 'TECEM DE BAIXO', 20, 404, lambda e, t: (165, min(e['cura'], 306) + 6)), (22.2, 23.8, 'CREME', 'PELE HIDRATADA NÃO SOLTA', 20, 404, em(150, -5)), (24.0, 25.85, 'DEDO LISINHO', 'E SEM PELINHA', 20, 404, em(165, 10))]
AVISO = (7.2, 9.1, 'NÃO MORDA!'); CLARAO = [4.75]; TREME = [(3.7, 5.0, 3), (7.85, 8.5, 4)]
MUSICA = dict(seed=120, tom=7, bpm=128)
SONS = [(0, 'swish', .7, .28), (.3, 'rasga', 1.1, .5), (.6, 'ai', 1), (3.2, 'toc', .5), (3.5, 'rasga', 1, 1.2), (4.75, 'crac', .8), (5.4, 'choque', .6, .9), (6.0, 'bolhas', .7, 1), (7.85, 'nhac', 1.2), (7.95, 'erro', 1), (8.2, 'bacteria', 1), (9.2, 'bolhas', .6, .7), (10.1, 'agua', 1, 2), (12.8, 'metal', .8), (12.9, 'crac', .6)] + CURA_SOM + [(22.0, 'raspa', .4, .8), (28.2, 'swish', .6, .6)]
