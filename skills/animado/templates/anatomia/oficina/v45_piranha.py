"""#45 Mordida de piranha: dentes em triângulo que cortam feito tesoura. Virada: NÃO VOLTE PRA ÁGUA! Certo: sair, apertar com pano limpo, lavar, posto."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Mordida de Piranha', 'MORDIDA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(450)
BRACO, TOPO = punho('morena', None, 372); BX = 120; BY = int(TOPO[BX])


def _rio():
    im = fundo_mar(rng, 440, ('#7ac8a0', '#4aa888', '#2f8a78', '#1f6a64'), ('#8a6a3a', '#6a4c24', '#b08c50', '#4a3418'))
    for x, h in ((14, 120), (34, 170), (262, 190), (284, 130)): tubo(im, [(x + 7 * sen(z / 17.), 446 - z) for z in range(0, h, 5)], 8, '#0e3a2a', '#3fa860', '#8ae08a')
    for x, y, s in ((230, 70, 1), (262, 110, 1), (214, 134, 1)): elp(im, x, y, 22, 14, '#1a4a4a'); pol(im, [(x + 18, y), (x + 34, y - 11), (x + 34, y + 11)], '#1a4a4a'); bol(im, x - 11, y - 3, 3, '#ff6a4a')
    return im
BG = _rio()
def _pir(ab):
    """piranha olhando para a esquerda; boca em (40, 120) de uma tela 220x220. ab = boca aberta."""
    im, al = vazio(220, 220); b = '#1a0c10'; pol(im, [(168, 108), (212, 70), (202, 110), (212, 152)], '#7a2a2a', b); pol(im, [(96, 62), (128, 28), (144, 66)], '#7a2a2a', b); pol(im, [(104, 150), (126, 184), (138, 148)], '#c8402a', b)
    forma(im, al, [(44, 100), (62, 70), (100, 54), (146, 74), (176, 106), (146, 138), (100, 160), (66, 152), (44, 134)], ['#2a4a5a', '#3f6a7a', '#6a9aa4', '#a4ccd0', '#e0f4f0'], b, 40); m = (FYQ > 118 + 6 * np.sin(FXQ / 9.)) & al; pintura(im, m, '#e8402a', .7)
    for x, y in ((104, 86), (122, 96), (140, 92), (112, 110), (132, 114), (150, 110)): cv2.ellipse(im, (x, y), (6, 5), 0, -80, 80, cor('#2a4a5a').tolist(), 2)
    pol(im, [(34, 112 - ab), (70, 116), (34, 122 + ab)], '#4a0814', b); [pol(im, [(34 + k * 8, 112 - ab + k * ab / 4.5), (42 + k * 8, 112 - ab + (k + 1) * ab / 4.5), (37 + k * 8, 124 - ab * .55 + k * ab / 7.)], '#ffffff', b, 1) for k in range(4)]; [pol(im, [(34 + k * 8, 122 + ab - k * ab / 4.5), (42 + k * 8, 122 + ab - (k + 1) * ab / 4.5), (37 + k * 8, 110 + ab * .55 - k * ab / 7.)], '#ffffff', b, 1) for k in range(4)]
    bol(im, 74, 92, 11, b); bol(im, 74, 92, 9, '#ffd84a'); bol(im, 72, 92, 4, '#000000'); lin(im, (62, 78), (86, 86), b, 5); return pronto(im, al)
FYQ, FXQ = np.mgrid[0:220, 0:220]; PI = [girar(_pir(a), 62, 110, 110) for a in (8, 24)]                       # boca vai para perto de (86, 177)
def pinta(m, al, te):
    if te > .34:
        c = m.copy()
        for k in range(6): x = BX - 25 + k * 10; y = BY + 12 + 7 * sen(k * pi / 5); pol(c, [(x - 5, y - 6), (x + 5, y - 6), (x, y + 8)], '#5a0a18', '#c41a38', 2)
        m[al] = c[al]
    elif -4.1 < te < -2.4: [pintura(m, al & (np.hypot(FX_ - BX + 25 - k * 10, FY_ - BY - 13 - 7 * sen(k * pi / 5)) < 5), '#ffc0a0', .6 * (1 - rampa(te, -3.2, -2.4))) for k in range(6)]
def extra(im, te):
    if .3 < te < 3:
        for k in range(26): u = (te - .3) * (.5 + (k % 5) * .12); r = 4 + 12 * u; x, y = BX + (k * 37 % 70 - 35) * (1 + u), BY + 4 - 60 * u - (k * 13) % 20; r < 20 and pintura(im, (FX_ - x) ** 2 + (FY_ - y) ** 2 < r * r, '#c41a38', max(0, .5 - .22 * u))
    for k in range(9): y = 440 - ((te * 60 + k * 53) % 430); bol(im, 20 + (k * 61) % 260 + 4 * sen(y / 14.), y, 2 + k % 3, '#c8fff0', 1)
cena = cena_obj(BG, BRACO, (BX, BY + 12), lambda te: PI[1 if te < .27 else 0], (86, 172), [(-4, (330, -40)), (-2, (330, -40)), (-.9, (BX + 44, BY - 90)), (0, (BX + 14, BY - 34)), (.3, (BX, BY + 16)), (.7, (BX + 3, BY + 14)), (1.4, (340, 60))], dict(r=4, desce=0, halo=50, n=0), 5, linhas='', pinta=pinta, extra=extra)
CAM_FORA = cam_braco(BX, BY + 6, 2.3); ALVO = (BX, BY + 14); BATE = (.3, 7); GRITO = (.34, 1.05, 'NHAC!', 20, 236, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(451, casca=13, epi=54, derme=108, gord=78, fundo='musculo', suor=(), vaso=120, nervo=158); XS = (62, 131, 200, 269); XC = 165; FIM = 352
def _dentes():
    """gengiva e quatro dentes em lâmina; pontas em y = 400."""
    im, al = vazio(W, 404); yy, xx = np.mgrid[0:404, 0:W]
    for x in XS:
        pol(im, [(x - 33, 240), (x + 33, 240), (x + 20, 330), (x, 402), (x - 20, 330)], '#e8eef4', '#1a0c10'); pol(im, [(x - 28, 244), (x - 8, 244), (x - 3, 380)], '#ffffff'); pol(im, [(x + 30, 244), (x + 16, 330), (x + 3, 388), (x + 14, 300)], '#a8b4c8')
        for k in range(9): y = 262 + k * 14; w = 31 - (y - 240) * (13 / 90.) if y < 330 else 20 - (y - 330) * (20 / 72.); [pol(im, [(x + s * w, y), (x + s * (w + 4), y + 5), (x + s * (w - 2), y + 9)], '#e8eef4', '#1a0c10', 1) for s in (-1, 1)]
    g = 250 + 13 * np.cos((xx - XS[0]) * 2 * pi / 69.); m = yy < g; im[m] = cor('#c8405a'); im[m & (yy > g - 7)] = cor('#ff8a9a'); im[m & (yy > g - 2)] = cor('#3a0814'); im[yy < 150] = cor('#2f5a6a'); im[(yy < 150) & ((xx // 11 + yy // 9) % 2 == 0)] = cor('#4a7a88'); im[(yy > 148) & (yy < 153)] = cor('#1a0c10'); return pronto(im, al)
DEN = _dentes()


def frente(im, t, e):
    if t < 6.2: s = 5 * sen(t * 26) if 4.4 < t < 5.5 else 0; por(im, DEN, s, e['tip'] - 401)
    if 7.7 < t < 10.6:                                                       # água do rio com o cardume
        f = rampa(t, 7.7, 8.3) * (1 - rampa(t, 10.1, 10.6)); s = e['topo'] - 92 * f + 5 * np.sin(X / 19. - t * 5); m = (YY > s) & (YY < e['topo'] + 60 * f); im[m] = (im[m] * .5 + cor('#2f8a78') * .5).astype(np.uint8); im[m & (YY < s + 3)] = cor('#c8fff0')
        for k in range(3): por(im, MINI, float(mistura(340, 26 + k * 100, rampa(t, 8.0 + k * .15, 8.7 + k * .15))) + 380 * rampa(t, 9.8, 10.4), e['topo'][60 + k * 100] - 74 + 6 * sen(t * 5 + k) + 10 * (k % 2))
def _mini(): s = _pir(20); return tuple(cv2.resize(a.astype(np.uint8), (76, 76), interpolation=cv2.INTER_NEAREST) for a in s)
MINI = _mini(); MINI = MINI[0], MINI[1] > 0


def depois(im, t, e): [lascas(im, t, t0, 44, XC, 246, VERM, 1.2, .9, larg=120, seed=s) for t0, s in ((4.6, 3), (5.1, 4))]; gaze(im, e['topo'], t, 10.8, 13.2, XC, 140); espuma(im, t, 13.2, 15., e['topo'])
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 268), (4.1, 300), (4.5, FIM - 6), (5.5, FIM - 6), (6.2, -60)], FIM, xs=XS, larg=15, boca=1.7, bico=60, estica=36, cav=[(4.4, 1), (5.5, 1.3), (12, 1.3), (14, 1), (30, 1)], nivel=[(5.5, FIM), (6.8, 262), (9, 246)], jorro=[(5.8, 0), (7.2, 30), (10.8, 34), (12.6, 0)], incha=11, frente=frente, depois=depois, dor_=(4.1, 11), neu=8, mac=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.6, '>', 'CÂMERA LENTA'), (7.6, '>>', 'SEGUNDOS'), (10.6, '>', 'CHEIRO DE SANGUE'), (13.2, '>', 'FORA DA ÁGUA'), (15.0, '>', 'ÁGUA E SABÃO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'DENTES', 'TRIÂNGULOS QUE CORTAM', 20, 404, lambda e, t: (131, e['tip'] - 40)), (4.5, 5.7, 'TESOURA', 'ENCAIXAM E ARRANCAM', 20, 404, (131, 330)), (6.2, 7.6, 'SANGUE', 'ESPALHA NA ÁGUA', 20, 404, em(165, -10)), (11.3, 13.0, 'APERTE COM PANO', 'ATÉ PARAR DE SANGRAR', 20, 404, em(165, -10)), (13.6, 14.9, 'VÁ AO POSTO', 'LIMPAR E VER A VACINA', 20, 404, (131, 300))] + cura_etiq(FIM, ('FECHOU TUDO', 'RESPEITE O AVISO DO RIO'), x=131)[1:]
AVISO = (8.0, 10.3, 'NÃO VOLTE|PRA ÁGUA!'); CLARAO = [4.05]; TREME = [(4.05, 5.5, 5)]
MUSICA = dict(seed=145, tom=-1, bpm=128)
SONS = som_f('nhac', 'crava', (0, 'bolhas', .8, .8), (4.4, 'nhac', 1), (4.6, 'rasga', 1, .5), (5.1, 'rasga', 1, .5), (6.0, 'swish', .8), (6.3, 'bolhas', 1, 1.2), (8.0, 'agua', .8, 1.6), (8.3, 'erro', 1), (8.9, 'alarme', .7), (11.2, 'toc', .7), (13.3, 'agua', 1, 1.5), corta=1)
