"""#16 Faca no dedo: escorrega no tomate e corta fundo. Virada: NÃO PONHA PÓ DE CAFÉ! Certo: água corrente, apertar com pano, pontos."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Faca no Dedo', 'CORTE', 'SEMANAS DEPOIS'
rng = np.random.default_rng(160)
BX, BY = 126, 326


def _cozinha():
    im = fundo(['#ffe9b8', '#ffe0a0', '#ffd88c'], 340)
    for y in range(0, 300, 34):
        for x in range(-20, FW, 50): ret(im, x + (y // 34 % 2) * 25, y, 48, 32, '#fff4d8', '#ffffff', '#e8c88c')
    ret(im, 176, 40, 104, 118, '#9fdcf4', '#d8f6ff', '#5a9ab8'); ret(im, 224, 40, 6, 118, '#ffffff'); ret(im, 176, 94, 104, 6, '#ffffff'); ret(im, 170, 156, 116, 9, '#ffffff', None, '#b8a078'); cv2.circle(im, (200, 72), 13, cor('#ffe066').tolist(), -1)
    for x, c, c2 in ((196, '#e8694a', '#ffa98a'), (252, '#4aa3c7', '#9fe0f4')): ret(im, x, 244, 40, 58, c, c2, '#5a3a2a'); ret(im, x + 6, 258, 28, 18, '#fff8ea')
    ret(im, 0, 300, FW, 8, '#ffffff', None, '#b8a890'); im[308:] = cor('#7ac0b0'); im[374:] = madeira(FW, FH - 374, rng); ret(im, 0, 372, FW, 5, '#ffe0b0'); ret(im, 0, 440, FW, 4, '#8a5426'); im[444:] = cor('#5aa090'); return im
COZ = _cozinha()


def _mao():
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES['morena'][0]
    for y, x in ((424, 30), (404, 70)): carne(im, al, [(-40, y + 14, 34, x, y - 4, 25), (x, y - 4, 25, x + 46, y - 14, 21)], 'morena', 4)
    carne(im, al, [(-70, 420, 74, 6, 380, 44), (6, 380, 44, 86, 360, 36), (86, 360, 36, 176, 358, 30)], 'morena', 8, r)
    for a in (0, 7, 14): cv2.line(im, (54 + a, 340 - a // 3), (62 + a, 360 - a // 3), cor(p[1]).tolist(), 1)
    m = volume(FW, FH, [(160, 338, 11, 192, 344, 13)], 4); u = m[0] & al; im[u] = cores('#c97a80', '#eaa8a8', '#f9cfc8', '#ffeae0')[np.digitize(m[1], [.4, .62, .85])][u]; b = u & (cv2.erode(u.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#8a4a48'); return im, al
MAO = _mao()
def _tomate():
    im, al = vazio(110, 100); forma(im, al, [(6, 40), (24, 14), (56, 16), (88, 14), (104, 42), (96, 78), (56, 92), (14, 78)], ['#8a1420', '#c4242e', '#ec4438', '#ff7a58', '#ffc0a0'], '#4a0812', 40)
    for g in np.linspace(.2, pi - .2, 5): cv2.line(im, (55, 18), (int(55 + 26 * cos(g)), int(20 + 10 * sen(g))), cor('#2f8a3a').tolist(), 4)
    al |= im.any(2); return im, al
TOM = _tomate()
def _faca():
    """faca vista de lado, gume embaixo; o corte acontece em (40, 96)."""
    im, al = vazio(300, 130); q = np.array([(4, 92), (26, 60), (60, 42), (146, 40), (146, 96), (20, 98)], np.int32); cv2.fillPoly(im, [q], cor('#aeb9cf').tolist()); cv2.fillPoly(im, [np.array([(4, 92), (22, 78), (146, 76), (146, 96), (20, 98)], np.int32)], cor('#eef4ff').tolist()); cv2.line(im, (60, 45), (146, 43), cor('#7f8aa8').tolist(), 3); cv2.line(im, (90, 54), (130, 54), (255, 255, 255), 3); cv2.polylines(im, [q], True, cor('#1c2236').tolist(), 2); al |= im.any(2)
    carne(im, al, [(158, 62, 15, 212, 65, 17)], k=3, tons=['#1c1c2c', '#34344c', '#565678', '#8a8ab0'], borda='#0a0a14'); [cv2.circle(im, (x, 63), 3, cor('#dfe8f6').tolist(), -1) for x in (166, 186, 206)]; return im, al
FAC = _faca()
def fk(te):
    if te < 0: return chaves(te, [(-4, (320, -160)), (-2.0, (320, -160)), (-.8, (86, 176)), (0, (90, 206))])
    return chaves(te, [(0, (90, 206)), (.3, (86, 240)), (.45, (84, 244)), (.62, (92, 236)), (1.3, (330, -160))])


def cena(te):
    im = COZ.copy(); por(im, TOM, 196, 306); d = treme(te, 4); s = ((FX_ - 90) / 130.) ** 2 + ((FY_ - 398) / 12.) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8); m = ferir(MAO, te, BX, BY + 6, r=5, desce=0, halo=34)
    if te >= .3:                                                             # talho, não furo
        c = m[0].copy(); L = 24 * rampa(te, .3, .5); q = [(BX - 5 + 4 * sen(v * 3), BY - 4 + L * v * 1.3) for v in np.linspace(0, 1, 9)]; tubo(c, q, 9, '#c41a38', '#4a0614', None)
        for k in range(5):
            Z = (52 - (k * 13) % 24) * rampa(te, .42 + k * .1, 1.7 + k * .1)
            if Z > 3: tubo(c, [(BX - 9 + k * 5 + 1.5 * sen(z / 8 + k), BY + 6 + k * 4 + z) for z in np.arange(0, Z, 3)], 4, '#7a0f22', '#d8203a', '#ff8a92')
        m[0][m[1]] = c[m[1]]
    por(im, m, d, 0); gotas(im, te, BX + 4, 392, 412, 1.0, 4); x, y = fk(te)
    if x < 310: por(im, girar(FAC, 6, 40, 96), x, y - 8)
    if -.3 < te < .28: [cv2.line(im, (120 + k * 26, int(y) - 6 - (k * 17) % 20), (120 + k * 26, int(y) + 24), (255, 255, 255), 2) for k in range(6)]
    impacto(im, te, .28, BX, BY, 50, 12); return im


CAM_FORA = [(-4, (BX + 8, BY + 10, 2.1)), (-2.8, (BX + 8, BY + 10, 1.8)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (BX + 8, BY + 8, 1.8)), (2.4, (BX, BY + 6, 2.4))]
ALVO = (BX - 2, BY + 12); BATE = (.3, 6); GRITO = (.34, 1.05, 'ZÁS!', 18, 196, '#e0202a'); MIRA = 58

# ------------------------------------------------------------ dentro
T = Tecido(161, casca=15, epi=58, derme=96, gord=60, fundo='musculo', suor=(24, 306), vaso=112, nervo=152); XC = 165
def _lamina():
    im, al = vazio(150, 420); q = [(12, 0), (138, 0), (138, 210), (76, 416), (74, 416), (12, 210)]; cv2.fillPoly(im, [np.array(q, np.int32)], cor('#aeb9cf').tolist()); cv2.fillPoly(im, [np.array([(12, 0), (62, 0), (62, 210), (75, 416), (12, 210)], np.int32)], cor('#dfe8f6').tolist()); cv2.fillPoly(im, [np.array([(12, 210), (138, 210), (75, 416)], np.int32)], cor('#7f8aa8').tolist()); cv2.fillPoly(im, [np.array([(12, 210), (68, 210), (75, 416)], np.int32)], cor('#f4f8ff').tolist()); al |= im.any(2)
    for y in range(8, 206, 9): cv2.line(im, (16, y), (134, y + 2), cor('#c8d2e6').tolist(), 1)
    cv2.polylines(im, [np.array(q, np.int32)], True, cor('#1c2236').tolist(), 2); return im, al
LAM = _lamina(); PO = [(rng.uniform(-88, 88), rng.uniform(0, 1), int(rng.integers(3, 6)), int(rng.integers(0, 3))) for _ in range(190)]; DD = dedo('morena')


def frente(im, t, e):
    if 7.4 < t < 12.4:                                                       # pó de café: cai, entope e leva bactéria
        for x, f, r, k in PO:
            a = 7.5 + f * 1.3; x1 = XC + x; y1 = e['topo'][int(np.clip(x1, 0, W - 1))] - 3 - f * 22 * math.exp(-(x / 60) ** 2); u = linear(t, a, a + .4); s = rampa(t, 11.1 + f * .7, 11.7 + f * .7)
            if u > 0 and s < 1: q = (int(x1 + 230 * s), int(mistura(60, y1, u * u) - 40 * s)); cv2.circle(im, q, r, cor('#1c0c06').tolist(), -1); cv2.circle(im, q, r - 1, cor(('#4a2814', '#6a3c1c', '#3a1c0e')[k]).tolist(), -1); cv2.circle(im, (q[0] - 1, q[1] - 1), 1, cor('#a8703c').tolist(), -1)
        for k in range(9): x = XC - 24 + k * 6; ator(im, t, BAC, [(8.6 + k * .1, (x, e['topo'][XC] - 8)), (10.2, (XC + (k - 4) * 5, 270 + (k * 37) % 100)), (11.4, (XC + (k - 4) * 5, 268 + (k * 37) % 100)), (12.1, (XC + 130, 150))], 8, k)


def depois(im, t, e):
    agua(im, t, 10.9, 12.5, e['topo'], 60, '#6ad0ff'); gaze(im, e['topo'], t, 12.4, 14.0); pontos(im, e['topo'], t, 14.1, 21.4, (XC,), 46, 70)
F = Ferida(T, [(2.95, 60), (3.5, 236), (4.0, 282), (4.12, 330), (4.7, 426), (5.4, 430), (6.0, -40)], 430, larg=20, boca=2.3, bico=110, obj=LAM, pega=(75, 416), some=6.1, estica=40, nivel=[(5.3, 430), (6.6, 270), (7.4, 246), (9, 242)], jorro=[(6.0, 0), (7.0, 40), (7.8, 54), (10.9, 40), (11.6, 4)],
           fecha=[(14.1, 1), (15.0, .5), (18, .5)], antes=None, frente=frente, depois=depois, incha=10, dor_=(4.2, 10.4)); mundo = F.mundo
CAM = camera_ferida(430, 1.35)
RELOGIO = [(6.1, '>', 'CÂMERA LENTA'), (7.4, '>>', 'SEGUNDOS'), (10.8, '>', 'CÂMERA LENTA'), (12.4, '>', 'ÁGUA CORRENTE'), (14.0, '>', 'APERTE COM PANO'), (16.4, '>>', 'NO POSTO')] + RELOGIO_CURA[1:]
ETIQ = [(2.96, 3.9, 'FIO DA FACA', 'MAIS FINO QUE A CÉLULA', 20, 404, lambda e, t: (165, e['tip'] - 14)), (4.3, 5.7, 'PELE ABERTA', 'ATÉ A GORDURA', 20, 404, (188, 330)), (6.1, 7.3, 'VASO CORTADO', 'POR ISSO JORRA', 20, 404, (196, 350)),
        (9.6, 10.8, 'BACTÉRIAS', 'VÊM JUNTO COM O PÓ', 20, 404, (165, 300)), (12.7, 13.9, 'PRESSÃO', '10 MINUTOS SEM SOLTAR', 20, 404, em(150, -12))] + cura_etiq(430, ('DEDO FECHADO', 'SÓ UMA LINHA'), nomes=[('PONTOS', 'JUNTAM AS BORDAS'), ('FIBRINA', 'COSTURA POR DENTRO'), ('MACRÓFAGOS', 'FAZEM A FAXINA'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')])
AVISO = (7.5, 9.5, 'NÃO PONHA|PÓ DE CAFÉ!'); CLARAO = [4.05]; TREME = [(4.05, 4.9, 4)]
MUSICA = dict(seed=116, tom=4, bpm=120)
SONS = [(0, 'swish', 1, .3), (.3, 'crava', 1), (.32, 'metal', .8), (.5, 'ai', 1), (3.0, 'metal', .8), (3.5, 'estica', 1, .5), (4.05, 'rasga', 1.1, .7), (5.4, 'swish', .8), (6.0, 'bolhas', 1, 1.6), (7.6, 'raspa', .8, 1.4), (7.7, 'erro', 1), (9.0, 'bacteria', 1), (10.9, 'agua', 1, 1.5), (12.8, 'toc', .8), (14.2, 'fios', 1, .8)] + CURA_SOM[1:] + [(28.0, 'swish', .8, .8)]
