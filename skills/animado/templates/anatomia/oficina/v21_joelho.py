"""#21 Joelho ralado: o asfalto lixa a pele e deixa areia. Virada: NÃO SOPRE! (leva bactéria da boca). Certo: água e sabão, tirar areia, curativo."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Joelho Ralado', 'RALADO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(210)
KX = 176; CHAO = 402


def _rua():
    im = fundo(['#ffb088', '#ffc89a', '#ffe0b4', '#fff0d0'], 230); cv2.circle(im, (232, 110), 30, cor('#fff4c0').tolist(), -1); cv2.circle(im, (232, 110), 25, cor('#ffe066').tolist(), -1); morro(im, 214, 14, 40, '#c87a8a', '#e8a0a4', 260, 1.4)
    for x, y, r in ((40, 214, 20), (272, 210, 22), (206, 222, 15)): arvore(im, x, y, r)
    ret(im, 0, 262, FW, 22, '#d8d0d8', '#f4eef4', '#948a98'); im[284:] = cor('#54586a'); salpico(im, 286, FH, ['#6a6e82', '#40434f', '#80859a', '#343640'], 2600, rng, 3); ret(im, 0, 300, FW, 5, '#ffd84a')
    return im
RUA = _rua()
def _joelho():
    im, al = vazio(FW, FH + 120); r = (ruido(FW, FH + 120, 1.2, 1.2, rng) - .5) * .1; p = PELES['morena'][0]
    carne(im, al, [(70, 510, 36, -90, 540, 30), (168, 440, 46, 70, 508, 36)], 'morena', 6, r); carne(im, al, [(30, -60, 88, 150, 330, 66), (150, 330, 66, 172, 424, 50)], 'morena', 9, r)
    yy, xx = np.mgrid[0:FH + 120, 0:FW]; pintura(im, al & (np.hypot((xx - 176) / 34., (yy - 420) / 30.) < 1), p[4], .45); pintura(im, al & (np.hypot((xx - 184) / 16., (yy - 412) / 14.) < 1), p[5], .55); cv2.ellipse(im, (172, 424), (40, 36), 0, 30, 150, cor(p[1]).tolist(), 2)
    roupa(im, al, [(24, -60, 100, 140, 300, 82)], 210, ['#7a5a10', '#b88a1a', '#e8b83a', '#ffe08a'], '#3a2806'); return im, al
JO = _joelho(); YJ, XJ = np.mgrid[0:FH + 120, 0:FW]; NJ = ruido(FW, FH + 120, 3, 3, rng); RISC = ruido(FW, FH + 120, 14, 1.6, rng)


def dy(te):
    if te < 0: return float(chaves(te, [(-4, -160), (-2.4, -150), (-1.2, -118), (0, -98)]))
    return float(chaves(te, [(0, -98), (.3, -70), (.45, -72), (1.0, -112), (2.4, -112)]))


def cena(te):
    im = RUA.copy(); y = dy(te); s = ((FX_ - KX) / 104.) ** 2 + ((FY_ - CHAO - 4) / 10.) ** 2 < 1; im[s] = (im[s] * .6).astype(np.uint8); p = JO[0].copy(); q = np.hypot((XJ - 182) / 40., (YJ - 440) / 32.) + (NJ - .5) * .5
    if te > .3:
        v = rampa(te, .3, .9); m = JO[1] & (q < v); pintura(p, JO[1] & (q < 1.5), '#e8303f', np.clip(1.5 - q, 0, 1) * .6 * v); p[m] = cor('#c4283c'); p[m & (RISC > .55)] = cor('#8a1028'); p[m & (RISC < .4)] = cor('#ff8a86'); p[m & (NJ > .66)] = cor('#3a3c4a')
        c = p.copy(); [tubo(c, [(160 + k * 11 + 1.5 * sen(z / 7), 446 + z) for z in np.arange(0, (34 - k * 5 % 13) * rampa(te, .7 + k * .1, 1.8 + k * .1), 3)], 4, '#7a0f22', '#d8203a', '#ff8a92') for k in range(5) if te > .95 + k * .1]; p[JO[1]] = c[JO[1]]
    elif te < -2.3 and te > -10: pintura(p, JO[1] & (q < 1), '#f0a890', .45 * (1 - rampa(te, -3.3, -2.3)))
    por(im, (p, JO[1]), 0, y)
    if te < .28 and te > -.35: [cv2.line(im, (120 + k * 24, int(y) + 490 - 44), (120 + k * 24, int(y) + 470 - 44 - (k * 17) % 22), (255, 255, 255), 2) for k in range(0)]
    if .25 < te < 1.1:
        for k in range(16): u = (te - .3) / .8; a = -.2 - k * .17; r = 24 + 70 * u * (.5 + (k * 7 % 5) / 8); 0 < u < 1 and cv2.circle(im, (int(KX + cos(a) * r), int(CHAO - 6 + sen(a) * r * .7 + 60 * u * u)), 2 + k % 3, cor(('#80859a', '#40434f', '#d8203a')[k % 3]).tolist(), -1)
    impacto(im, te, .28, KX + 8, CHAO - 12, 60, 14); return im


CAM_FORA = [(-4, (166, 290, 1.9)), (-2.8, (166, 296, 1.7)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (178, 326, 1.8)), (2.4, (178, 326, 2.3))]
ALVO = (182, 328); BATE = (.3, 8); GRITO = (.34, 1.05, 'RASG!', 178, 170, '#e0202a'); MIRA = 70

# ------------------------------------------------------------ dentro: raspão largo e raso
T = Tecido(211, casca=14, epi=56, derme=116, gord=76, fundo='musculo', suor=(20, 312), vaso=132, nervo=168, papila=10); XC = 165; FIM = 306
def _asf():
    im = t_pedras(520, 230, rng, 22, 18, ['#4a4e60', '#5c6276', '#747a90', '#383c4a'], '#1c1e28'); al = np.zeros((230, 520), bool); xx = np.arange(520); b = 176 + 14 * np.sin(xx / 13.) + 12 * np.sin(xx / 7.3 + 1); al[:] = np.arange(230)[:, None] < b; im[(np.arange(230)[:, None] > b - 3) & al] = cor('#14161e'); return im, al
ASF = _asf(); GR = [(rng.uniform(80, 250), rng.uniform(262, 298), int(rng.integers(4, 9)), int(rng.integers(0, 3)), rng.uniform(0, 1)) for _ in range(26)]; DEDOS = dedo('morena')
def _labio():
    im, al = vazio(200, 130); t = ['#8a2438', '#c4485a', '#e8787f', '#ffb0ac']; forma(im, al, [(22, 62), (52, 30), (84, 16), (100, 24), (116, 16), (148, 30), (178, 62), (100, 66)], t, '#4a0a1c', 26); forma(im, al, [(22, 62), (100, 60), (178, 62), (150, 96), (100, 112), (50, 96)], t, '#4a0a1c', 26); cv2.ellipse(im, (100, 62), (30, 17), 0, 0, 360, cor('#4a0a1c').tolist(), -1); cv2.ellipse(im, (100, 63), (25, 13), 0, 0, 360, cor('#1c0208').tolist(), -1); [cv2.line(im, (100 + a, 62 + b), (100 + a * 2, 62 + b * 2), cor('#a83448').tolist(), 2) for a, b in ((-34, -8), (34, -8), (-34, 10), (34, 10), (0, -22), (0, 23))]; return im, al
LAB = _labio()


def frente(im, t, e):
    for k, (x, y, r, c, f) in enumerate(GR):                                 # areia presa
        s = rampa(t, 10.3 + f * 1.4, 11.0 + f * 1.4)
        if t > 4.4 + f * .5 and s < 1: a = int(x + 190 * s), int(y - 90 * s - (0 if t > 4.9 + f * .5 else 40 * (1 - rampa(t, 4.4 + f * .5, 4.9 + f * .5)))); cv2.circle(im, a, r, cor('#14161e').tolist(), -1); cv2.circle(im, a, r - 1, cor(('#5c6276', '#747a90', '#a08a68')[c]).tolist(), -1); cv2.circle(im, (a[0] - r // 3, a[1] - r // 3), max(1, r // 3), cor('#b8bed0').tolist(), -1)


def depois(im, t, e):
    if t < 5.5: x = -20 - 170 * rampa(t, 3.8, 4.9); y = float(chaves(t, [(2.95, -330), (3.7, -6), (4.0, 14), (4.8, 26), (5.5, -330)])); por(im, ASF, x, e['topo'][20] - 176 + y - 6)
    if 6.9 < t < 9.4:                                                        # soprando
        y = float(chaves(t, [(6.9, -220), (7.4, 0), (8.9, 0), (9.4, -240)])); por(im, LAB, XC - 100, 46 + y)
        if 7.4 < t < 9:
            for k in range(7): u = (t * 1.7 + k / 7) % 1; x = XC - 66 + k * 22; cv2.polylines(im, [np.array([(x + 5 * sen(v * 7 + t * 9), 128 + 90 * u + 26 * v) for v in np.linspace(0, 1, 7)], np.int32)], False, cor('#d8f4ff').tolist(), 2)
    for k in range(16): x = 92 + k * 10; a = 7.5 + (k * 7 % 11) * .1; ator(im, t, BAC, [(a, (XC + (k - 8) * 3, 118)), (a + .8, (x, 262)), (a + 1.6, (x + 4, 276 + (k * 5) % 20)), (11.0 + k * .05, (x, 276 + (k * 5) % 20)), (11.7 + k * .05, (x + 160, 150))], 8, k)
    agua(im, t, 9.7, 12.2, e['topo'], 70, '#7ad8ff')
    if 9.9 < t < 12: [(cv2.circle(im, (int((k * 47 + t * 60) % W), int(e['topo'][k * 47 % W] - 4 - (k * 11) % 26)), 4 + k % 5, cor('#f4fcff').tolist(), -1), cv2.circle(im, (int((k * 47 + t * 60) % W), int(e['topo'][k * 47 % W] - 4 - (k * 11) % 26)), 4 + k % 5, cor('#7ab8d8').tolist(), 1)) for k in range(26)]
    curativo(im, e['topo'], t, 12.3, 16.0, 18, 312, XC); lascas(im, t, 4.2, 60, XC, 246, VERM + ['#5c6276'], 1.2, .9, larg=90, seed=2); lascas(im, t, 4.6, 60, XC, 246, VERM, 1.1, .8, larg=90, seed=3)
F = Ferida(T, [(2.95, 60), (3.7, 240), (4.0, 262), (4.6, 296), (5.2, FIM)], FIM, larg=82, boca=1.12, bico=22, obj=None, estica=14, nivel=[(4.8, 306), (6.4, 282), (8.4, 268), (13, 262), (16, 250)], incha=6, frente=frente, depois=depois, dor_=(4.1, 9.6), neu=6, mac=4, seed=4, cura=(17.6, 24.)); mundo = F.mundo
CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 320, 1.0)), (3.9, (165, 250, 1.2)), (5.2, (165, 270, 1.3)), (6.6, (165, 280, 1.3)), (7.4, (165, 250, 1.0)), (9.4, (165, 260, 1.05)), (12.2, (165, 260, 1.05)), (13.6, (165, 270, 1.2)), (16.0, (165, 280, 1.4)), (19.0, (165, 285, 1.4)), (22.0, (165, 280, 1.4)), (24.2, (165, 300, 1.12)), (26.2, (165, 340, 1.0))]
RELOGIO = [(5.4, '>', 'CÂMERA LENTA'), (6.9, '>>', 'SEGUNDOS'), (9.6, '>', 'CÂMERA LENTA'), (12.2, '>', 'ÁGUA E SABÃO'), (16.0, '>>', 'HORAS'), (18.6, '>>', 'DIA 3'), (21.2, '>>', 'SEMANA 1'), (99, '>>', 'SEMANA 2')]
ETIQ = [(2.96, 3.8, 'ASFALTO', 'PARECE UMA LIXA', 20, 404, lambda e, t: (165, 226)), (4.3, 5.5, 'PELE', 'SAI EM TIRAS', 20, 404, (120, 300)), (5.7, 6.9, 'AREIA', 'FICA GRUDADA DENTRO', 20, 404, lambda e, t: (GR[0][0], GR[0][1])), (10.2, 12.0, 'ÁGUA E SABÃO', 'LEVAM TUDO EMBORA', 20, 404, em(150, 10)), (12.7, 13.6, 'CURATIVO', 'MANTÉM LIMPO', 20, 404, em(130, -6)),
        (13.8, 15.2, 'PLAQUETAS', 'GRUDAM NAS BORDAS', 20, 404, (130, 284)), (15.4, 16.8, 'FIBRINA', 'FAZ A REDE', 20, 404, (180, 286)), (17.0, 18.8, 'CASQUINHA', 'DEIXE CAIR SOZINHA', 20, 84, em(165, 2)), (19.2, 21.0, 'FIBROBLASTOS', 'TECEM POR BAIXO', 20, 404, lambda e, t: (165, min(300, e['cura'] + 8))), (21.4, 23.2, 'PELE NOVA', 'AINDA ROSADA', 20, 84, em(165, 14)), (24.0, 25.85, 'JOELHO NOVO', 'PRONTO PRA CORRER', 20, 404, em(165, 10))]
AVISO = (7.6, 9.4, 'NÃO SOPRE!'); CLARAO = [4.0]; TREME = [(4.0, 5.2, 4)]
MUSICA = dict(seed=121, tom=2, bpm=128)
SONS = [(0, 'cai', .8, .28), (.3, 'impacto', .9), (.32, 'raspa', 1.2, .5), (.5, 'ai', 1), (3.0, 'cai', .9, .7), (3.9, 'raspa', 1.3, 1.1), (4.1, 'rasga', 1, .8), (5.6, 'toc', .5), (6.0, 'bolhas', .7, 1), (7.4, 'swish', .8, .8), (8.2, 'swish', .8, .7), (7.8, 'erro', 1), (8.6, 'bacteria', 1), (9.8, 'agua', 1, 2.2), (12.6, 'toc', .7)] + CURA_SOM + [(28.0, 'swish', .6, .6)]
