"""#32 Picada de cobra: duas presas injetam veneno que derrete o tecido. Virada: NÃO CHUPE O VENENO! Certo: parado, hospital, soro antiofídico."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Picada de Cobra', 'PICADA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(320)
BX, BY = 128, 330


def _mata():
    im = fundo(['#6cc8a0', '#8ad8a8', '#b4e8b8', '#dcf6cc'], 260)
    for x, w, c in ((150, 26, '#5a9a70'), (206, 20, '#6aae80'), (262, 30, '#4a8a62')): ret(im, x, 0, w, 300, c, None, None); im[0:300, x:x + 5] = cor('#8acca0')
    for x, y, r in ((170, 30, 34), (230, 14, 38), (290, 44, 32)): cv2.circle(im, (x, y), r + 2, cor('#1c5a34').tolist(), -1); cv2.circle(im, (x, y), r, cor('#2f8a4a').tolist(), -1); cv2.circle(im, (x - 9, y - 9), r // 2, cor('#5cb86a').tolist(), -1)
    morro(im, 274, 8, 26, '#4a9a4a', '#7cc868', 330, 1.); im[312:] = cor('#c89058'); salpico(im, 314, FH, ['#a87040', '#e0b078', '#8a5a30', '#7ab050'], 900, rng)
    for x in range(140, FW, 13): h = 18 + (x * 7) % 16; [cv2.line(im, (x, 316), (x + a, 316 - h + abs(a)), cor('#2f8a3a').tolist(), 3) for a in (-6, 0, 7)]
    return im
MATA = _mata(); PERNA = coxa('negra', ('#8a5a1a', '#c08a2a', '#e8b84a', '#ffe08a'), '#3a2408', 60)


def _cobra(aberta):
    """cabeça de jararaca virada para a esquerda; boca perto de (12, 60)."""
    im, al = vazio(210, 190); t = ['#3a2a14', '#6a4a20', '#a07a38', '#c8a860', '#ecd49a']; b = '#1c1206'
    carne(im, al, [(110, 66, 25, 156, 92, 27), (156, 92, 27, 150, 140, 29), (150, 140, 29, 230, 168, 30)], k=6, tons=t, borda=b)
    for x, y in ((128, 70), (160, 96), (150, 132), (184, 154)): cv2.fillPoly(im, [np.array([(x - 11, y), (x, y - 13), (x + 11, y), (x, y + 13)], np.int32)], cor('#4a3014').tolist()); cv2.fillPoly(im, [np.array([(x - 5, y), (x, y - 6), (x + 5, y), (x, y + 6)], np.int32)], cor('#8a6430').tolist())
    d = 26 if aberta else 6; forma(im, al, [(30, 62 + d), (60, 60 + d), (104, 62), (112, 84), (80, 88 + d // 2), (40, 78 + d)], t, b, 16)
    if aberta: cv2.fillPoly(im, [np.array([(30, 52), (104, 56), (100, 74), (36, 86)], np.int32)], cor('#e8687a').tolist()); al |= im.any(2)
    forma(im, al, [(10, 44), (28, 22), (70, 14), (116, 32), (124, 62), (100, 66), (54, 58), (16, 60)], t, b, 24)
    if aberta: [(cv2.fillPoly(im, [np.array([(x, 55), (x + 9, 55), (x + 1, 82)], np.int32)], (255, 255, 250)), cv2.polylines(im, [np.array([(x, 55), (x + 9, 55), (x + 1, 82)], np.int32)], True, cor('#4a3a2a').tolist(), 1)) for x in (20, 34)]; al |= im.any(2)
    cv2.ellipse(im, (58, 34), (9, 8), 0, 0, 360, cor('#1c1206').tolist(), -1); cv2.ellipse(im, (58, 34), (7, 6), 0, 0, 360, cor('#ffd02a').tolist(), -1); cv2.line(im, (58, 29), (58, 39), cor('#1c1206').tolist(), 2); cv2.line(im, (46, 24), (70, 28), cor('#1c1206').tolist(), 3); cv2.circle(im, (20, 42), 2, cor('#1c1206').tolist(), -1); return im, al
CO = _cobra(True); CF = _cobra(False)
def cx(te):
    if te < 0: return float(chaves(te, [(-4, 340), (-2.2, 340), (-1.2, 206), (-.5, 214), (0, 168)]))
    return float(chaves(te, [(0, 168), (.3, 106), (.75, 108), (1.4, 340)]))


def cena(te):
    im = MATA.copy(); d = treme(te, 4); por(im, ferir(PERNA, te, BX, BY, r=4, desce=44, halo=46, n=2, furos=((-6, -8), (4, 12)), marca='#a05a4a'), d, 0); x = cx(te)
    if x < 330: por(im, CO if -.7 < te < 1.0 else CF, x, BY - 72 + (3 * sen(te * 6) if te < 0 else 0))
    if -.3 < te < .28: riscos(im, x + 150, BY - 30, 60, 6, 9)
    impacto(im, te, .28, BX + 10, BY, 52, 13); return im


CAM_FORA = camf(134, 322, 2.3, 262); ALVO = (BX, BY + 2); BATE = (.3, 6); GRITO = (.34, 1.05, 'NHAC!', 180, 226, '#ffffff'); MIRA = 60

# ------------------------------------------------------------ dentro: duas presas, veneno amarelo
T = Tecido(321, casca=11, epi=48, derme=100, gord=80, fundo='musculo', suor=(18, 312), vaso=118, nervo=158); XC = 165; XS = (92, 238); FIM = 400
def _presa():
    im, al = vazio(90, 420); carne(im, al, [(45, -40, 34, 45, 200, 26), (45, 200, 26, 45, 330, 13), (45, 330, 13, 45, 414, 3)], k=5, tons=['#a89878', '#d8c8a0', '#f2e8cc', '#fffaf0', '#ffffff'], borda='#4a3a20'); tubo(im, [(45, 0), (45, 392)], 7, '#8a7a20', '#e8f04a', None); return im, al
PRE = _presa(); VEN = [(int(rng.integers(0, 2)), rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(130)]; SORO = [(rng.uniform(20, 310), rng.uniform(280, 440), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(34)]
RN = ruido(W, H, 9, 9, rng)


def antes(im, t, e):
    f = rampa(t, 4.8, 9.5) * (1 - rampa(t, 15.2, 19))
    if f > 0: q = np.minimum(np.hypot((XX - XS[0]) / 105., (YY - 350) / 120.), np.hypot((XX - XS[1]) / 105., (YY - 350) / 120.)); m = (YY > e['topo']) & (q + (RN - .5) * .9 < f); pintura(im, m, '#5a1a50', .5); pintura(im, m & (RN > .55), '#1c0a20', .45)


def depois(im, t, e):
    for l, f, a, s, g in VEN:                                                # gotas de veneno que se espalham e somem com o soro
        t0 = 4.4 + f * 3.4; u = rampa(t, t0, t0 + 4.4); fim = 14.6 + s * 2.4
        if t > t0 and t < fim: x = XS[l] + a * 125 * u + 4 * sen(t * 3 + g); y = 330 + 60 * (s - .3) + 130 * (s - .5) * u + 4 * cos(t * 3 + g); r = 5 if f < .5 else 4; cv2.circle(im, (int(x), int(y)), r, cor('#5a6a0a').tolist(), -1); cv2.circle(im, (int(x), int(y)), r - 1, cor('#d8f03a').tolist(), -1); cv2.circle(im, (int(x) - 1, int(y) - 1), 1, (255, 255, 255), -1)
    if 8.0 < t < 10.2:                                                       # boca sugando: não sai nada
        y = e['topo'][XC] - 76 + float(chaves(t, [(8.0, -260), (8.5, 0), (9.7, 0), (10.2, -280)])) + 3 * sen(t * 18); q = np.hypot((XX - XC) / 122., (YY - y - 26) / 46.) < 1; im[q] = cor('#7a1a30'); im[np.hypot((XX - XC) / 117., (YY - y - 26) / 41.) < 1] = cor('#e8566a'); im[np.hypot((XX - XC) / 100., (YY - y - 12) / 16.) < 1] = cor('#ff9aa4'); im[np.hypot((XX - XC) / 78., (YY - y - 38) / 18.) < 1] = cor('#4a0a1c')
        for k in range(6): u = (t * 2 + k / 6) % 1; cv2.circle(im, (XS[k % 2] + int((XC - XS[k % 2]) * u * .6), int(e['topo'][XC] - 40 * u)), 3, cor('#e2354a').tolist(), -1)
    seringa(im, t, 12.6, 14.8, XC, T.vy(XC) + 2 + (e['topo'][XC] - T.sup[XC]) * .4)
    for x, y, f, g in SORO:                                                  # soro: anticorpos em Y pegam o veneno
        a = 13.5 + f * 1.2; ator(im, t, ANTI, [(a, (XC, T.vy(XC))), (a + 1.3, (x, y)), (17.4 + f, (x + 8 * sen(g), y - 8)), (18.8 + f, (x, T.vy(x)))], 5, g)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 276), (4.1, 330), (4.4, FIM - 4), (6.9, FIM - 4), (7.6, -60)], FIM, xs=XS, larg=10, boca=1.5, bico=70, obj=PRE, pega=(45, 414), some=7.7, estica=34, nivel=[(6.9, FIM), (7.8, 290), (8.6, 250), (10, 244)], jorro=None, incha=22, antes=antes, depois=depois, dor_=(4.1, 12.5), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.3, '>', 'CÂMERA LENTA'), (12.4, '>>', 'A CAMINHO'), (16.4, '>', 'NO HOSPITAL')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'PRESAS', 'SÃO DUAS AGULHAS', 20, 404, lambda e, t: (92, e['tip'] - 40)), (4.7, 6.6, 'VENENO', 'INJETADO LÁ NO FUNDO', 20, 84, (100, 350)), (6.8, 7.9, 'TECIDO', 'COMEÇA A DERRETER', 20, 84, (240, 390)),
        (10.4, 12.3, 'FIQUE PARADO', 'E VÁ AO HOSPITAL', 20, 404, (165, 330)), (13.2, 14.9, 'SORO', 'O ÚNICO QUE FUNCIONA', 20, 404, (165, 322)), (15.1, 16.6, 'ANTICORPOS', 'PRENDEM O VENENO', 20, 84, (200, 350)),
        (16.8, 18.5, 'MACRÓFAGOS', 'FAZEM A FAXINA', 20, 84, (98, 330)), (18.9, 20.7, 'FIBROBLASTOS', 'TECEM DE BAIXO', 20, 84, lambda e, t: (92, min(e['cura'], 390) + 4)), (21.4, 23.2, 'PELE NOVA', 'FECHA POR ÚLTIMO', 20, 84, em(92, 8)), (24.0, 25.85, 'TUDO LIMPO', 'O SORO SALVOU', 20, 404, em(165, 10))]
AVISO = (8.1, 10.1, 'NÃO CHUPE|O VENENO!'); CLARAO = [4.05]; TREME = [(4.05, 4.8, 4), (8.5, 9.7, 2)]
MUSICA = dict(seed=132, tom=-5, bpm=120)
SONS = [(0, 'chia', .7, .3), (.3, 'nhac', 1.2), (.3, 'crava', .8), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (4.05, 'crava', 1), (4.6, 'bolhas', 1, 2), (6.4, 'chia', .7, 1.4), (7.0, 'swish', .8), (8.4, 'estica', .8, 1), (8.6, 'erro', 1), (10.5, 'alarme', .8), (11.5, 'alarme', .6), (13.1, 'crava', .6), (13.6, 'zum', .6, .8), (14.6, 'plaq', .8, 1.2)] + CURA_SOM[2:] + [(28.0, 'chia', .5, .6)]
