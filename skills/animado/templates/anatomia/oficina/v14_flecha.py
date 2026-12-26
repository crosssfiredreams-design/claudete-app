"""#14 Flecha no braço: atravessa até o osso e tapa o próprio furo. Virada: NÃO PUXE! Certo: deixar firme, médico tira, gaze e pontos."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Flecha no Braço', 'FLECHADA', 'MESES DEPOIS'
rng = np.random.default_rng(140)
BX, BY = 134, 284


def _campo():
    im = fundo(['#f8b86a', '#ffd08a', '#ffe4ac', '#fff2d0'], 230); nuvem(im, 214, 54, 16, '#fff8e8'); nuvem(im, 268, 110, 11, '#fff8e8'); morro(im, 226, 16, 38, '#8ab86a', '#b4d88a', 300, 1.); morro(im, 256, 8, 22, '#5a9a52', '#86c070', 330, 2.)
    for x, y, r in ((196, 214, 15), (228, 224, 12)): arvore(im, x, y, r)
    im[300:] = cor('#7ac05a'); salpico(im, 302, FH, ['#5aa044', '#a4e07a', '#4a8a3a'], 900, rng)
    for x, y, r in ((262, 262, 25), (212, 278, 15)):                         # alvos
        for a in (-1, 1): cv2.line(im, (x, y), (x + a * r, y + r * 2), cor('#8a5426').tolist(), 4)
        for k, c in enumerate(('#ffffff', '#2a2c44', '#4aa3e0', '#e8404a', '#ffd84a')): cv2.circle(im, (x, y), int(r * (1 - k * .19)), cor(c).tolist(), -1)
        cv2.circle(im, (x, y), r, cor('#2a2c44').tolist(), 1)
    return im
CAMPO = _campo(); BRACO, TOPO = punho('clara', ['#1a3a7a', '#2a5ab0', '#4a86e0', '#8ab8ff', '#0a1838'], 344)


def flecha(L=170):
    """flecha deitada, ponta na esquerda em (0, 20)."""
    im, al = vazio(L, 40); tubo(im, [(24, 20), (L - 6, 20)], 6, '#3a1c0a', '#c98a4a', '#ffd9a0'); cv2.fillPoly(im, [np.array([(0, 20), (30, 8), (24, 20), (30, 32)], np.int32)], cor('#aeb9cf').tolist()); cv2.fillPoly(im, [np.array([(0, 20), (30, 8), (24, 20)], np.int32)], cor('#eef4ff').tolist()); cv2.polylines(im, [np.array([(0, 20), (30, 8), (24, 20), (30, 32)], np.int32)], True, cor('#1c2236').tolist(), 1)
    for s in (-1, 1): q = np.array([(L - 46, 20 + s * 2), (L - 34, 20 + s * 13), (L - 4, 20 + s * 13), (L - 14, 20 + s * 2)], np.int32); cv2.fillPoly(im, [q], cor('#e8404a' if s < 0 else '#b01a34').tolist()); cv2.polylines(im, [q], True, cor('#4a0614').tolist(), 1)
    al |= im.any(2); return im, al
FL = flecha()
FL = tuple(np.rot90(a, 1).copy() for a in FL)                                # em pé, ponta para baixo (20, 170)
def _dentro():
    im, al = vazio(120, 640); tubo(im, [(60, -10), (60, 540)], 25, '#3a1c0a', '#b87838', None); im[:540, 52:57] = cor('#e8b070'); im[:540, 65:70] = cor('#8a5426')
    for y in range(20, 540, 37): cv2.line(im, (57, y), (57, y + 16), cor('#8a5426').tolist(), 1)
    for y in range(478, 540, 9): cv2.line(im, (48, y), (72, y - 3), cor('#f4e8d0').tolist(), 3)
    q = np.array([(60, 638), (22, 566), (48, 548), (48, 532), (72, 532), (72, 548), (98, 566)], np.int32); cv2.fillPoly(im, [q], cor('#7f8aa8').tolist()); cv2.fillPoly(im, [np.array([(60, 638), (22, 566), (48, 548), (58, 548)], np.int32)], cor('#dfe8f6').tolist()); cv2.line(im, (60, 552), (60, 630), (255, 255, 255), 2); cv2.polylines(im, [q], True, cor('#1c2236').tolist(), 2); al |= im.any(2); return im, al
FD = _dentro()
def fy(te): return float(chaves(te, [(-4, -40), (-1.5, -40), (-.4, 236), (0, 250)])) if te < 0 else 250 + 72 * min(1, te / .3)


def cena(te):
    im = CAMPO.copy(); d = treme(te, 5); por(im, ferir(BRACO, te, BX, BY + 10, r=8, desce=92, halo=42, n=4), 0, d)
    if te >= .3: q = FL[0][:152], FL[1][:152]; por(im, q, BX - 20 + 2 * sen(te * 50) * math.exp(-(te - .3) * 3), fy(te) - 170 + d)   # a ponta ficou lá dentro
    elif fy(te) > -30:
        for k in range(5): a = int(fy(te) - 176 - (k * 23) % 40); cv2.line(im, (BX - 18 + k * 9, a - 50), (BX - 18 + k * 9, a), (255, 255, 255), 2)
        por(im, FL, BX - 20, fy(te) - 170)
    gotas(im, te, BX + 4, BY + 96, 486, .9, 4, 0); impacto(im, te, .28, BX, BY + 6, 56, 14); return im


CAM_FORA = camf(BX, BY + 6, 2.2, 250); ALVO = (BX, BY + 8); BATE = (.3, 8); GRITO = (.34, 1.05, 'TCHÁ!', 176, 150, '#d8202a'); MIRA = 58

# ------------------------------------------------------------ dentro: vai até o osso
T = Tecido(141, casca=10, epi=46, derme=80, gord=44, fundo='musculo', suor=(20, 312), vaso=100, nervo=120); XC = 165; YO = 520
_o, _e = t_osso(W, H, rng), t_esponja(W, H, rng); _m = YY >= YO + 3 * np.sin(X / 40); T.im[_m] = cor('#e8b85a'); T.im[_m & (YY < YO + 3)] = cor('#8a4a24'); _m = YY >= YO + 9; T.im[_m] = _o[_m]; _m = YY >= YO + 74 + 5 * np.sin(X / 20); T.im[_m] = _e[_m]


def antes(im, t, e):
    if 4.6 < t < 23.8:
        for a, L in ((-.9, 34), (-.2, 42), (.5, 30), (1.0, 26)): f = 1 - rampa(t, 19, 23); x, y = XC, YO + 10; L > 0 and f > .05 and cv2.polylines(im, [np.array([(x, y), (x + L * f * sen(a) * .5 + 4, y + L * f * .5), (x + L * f * sen(a), y + L * f * cos(a))], np.int32)], False, cor('#4a2410').tolist(), 2)
    for k in range(4): ator(im, t, OSTEO, [(18.8 + k * .15, (XC + (k - 1.5) * 60, YO + 60)), (19.8, (XC + (k - 1.5) * 15, YO + 24)), (22.4, (XC + (k - 1.5) * 13, YO + 18)), (23.4, (XC + (k - 1.5) * 60, YO + 60))], 7, k)


def depois(im, t, e):
    if 6.9 < t < 8.9: x = float(chaves(t, [(6.9, 240), (7.4, 0), (8.5, 0), (8.9, 240)])); y = e['tip'] - 392; [por(im, s, XC + (6 + x if l > 0 else -116 - x), y) for l, s in ((1, MAO_D), (-1, MAO_E))]
    gaze(im, e['topo'], t, 10.75, 13.2); pontos(im, e['topo'], t, 13.0, 21.2, (XC,), 44, 74); lascas(im, t, 7.9, 40, XC, 250, VERM, 1.2, .8, larg=20, seed=6); lascas(im, t, 4.62, 20, XC, YO, ('#fbf3dd', '#dcc9a2'), .7, .6, larg=14, seed=3)


def _mao(l):
    im, al = vazio(120, 90)
    for a, b in ((58, 0), (34, 1)): carne(im, al, [(150, b * 34 + 16, 19, 60, a - 12, 16), (60, a - 12, 16, 22, 46, 13)], 'clara', 3)
    carne(im, al, [(22, 41, 5, 38, 36, 6)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34'); return (im, al) if l > 0 else (im[:, ::-1], al[:, ::-1])
MAO_D, MAO_E = _mao(1), _mao(-1)
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.98, 284), (4.1, 340), (4.6, YO + 6), (7.4, YO + 6), (7.9, YO - 26), (8.3, YO - 18), (8.8, YO - 22), (9.9, YO - 22), (10.7, -60)], YO + 4, larg=25, boca=1.55, bico=60, obj=FD, pega=(60, 638), some=10.8, nivel=[(4.7, 520), (6, 340), (7.5, 300), (8.0, 262), (9.8, 250), (10.6, 240)], jorro=[(7.8, 0), (8.4, 24), (9.8, 26), (10.4, 78), (10.75, 86), (11.2, 8), (12, 0)],
           fecha=[(13.0, 1), (13.9, .5), (17, .5)], antes=antes, depois=depois, dor_=(4.1, 9.2), incha=7)
F.obj2 = sujar(FD, 340, 638, .55); mundo = F.mundo

CAM = camera_ferida(524, 1.1)
RELOGIO = [(4.9, '>', 'CÂMERA LENTA'), (6.9, '>>', 'SEGUNDOS'), (9.0, '>', 'CÂMERA LENTA'), (13.4, '>', 'NO HOSPITAL'), (16.4, '>>', 'HORAS'), (18.6, '>>', 'SEMANA 1'), (21.2, '>>', 'SEMANA 3'), (99, '>>', 'MÊS 2')]
ETIQ = [(2.96, 3.9, 'PELE', 'ESTICA ATÉ RASGAR', 20, 404, em(120, 24)), (4.65, 5.7, 'OSSO', 'PAROU A FLECHA', 20, 84, (190, YO + 24)), (5.8, 7.0, 'TAMPÃO', 'ELA SEGURA O SANGUE', 20, 84, lambda e, t: (188, 344)),
        (9.2, 10.6, 'SÓ O MÉDICO TIRA', 'COM TUDO PRONTO', 20, 404, lambda e, t: (165, max(230, e['tip'] - 160))), (11.3, 12.9, 'GAZE', 'APERTA E ENCHARCA', 20, 404, em(140, -14))] + cura_etiq(520, ('BRAÇO FECHADO', 'O OSSO TAMBÉM'), nomes=[('PONTOS', 'JUNTAM AS BORDAS'), ('FIBRINA', 'COSTURA POR DENTRO'), ('MACRÓFAGOS', 'FAZEM A FAXINA'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')])
AVISO = (7.1, 8.9, 'NÃO PUXE!'); CLARAO = [4.05]; TREME = [(4.05, 4.9, 5), (7.8, 8.6, 3)]
MUSICA = dict(seed=114, tom=2, bpm=120)
SONS = [(0, 'swish', 1, .3), (.3, 'crava', 1.1), (.36, 'mola', 1), (.5, 'ai', 1), (3.0, 'swish', 1, .5), (3.5, 'estica', 1, .5), (4.05, 'rasga', 1, .5), (4.6, 'crac', 1), (5.0, 'bolhas', .7, 1.4), (7.4, 'estica', 1, .5), (7.9, 'rasga', 1, .5), (8.0, 'erro', 1), (10.0, 'estica', .8, .6), (10.4, 'bolhas', 1, 1), (10.9, 'toc', .8), (13.1, 'fios', 1, .8)] + CURA_SOM + [(28.6, 'swish', .9, .8)]
