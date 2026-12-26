"""#48 Corte de papel: raso, quase não sangra e deixa os nervos no ar. Virada: NÃO LAMBA! Certo: lavar e cobrir com curativo."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Corte de Papel', 'CORTE', 'DIAS DEPOIS'
rng = np.random.default_rng(480)
BX, BY = 126, 326


def _esc():
    im = parede('#a8d8f0', '#98ccec', 316, None, rng, 30); ret(im, 24, 40, 100, 74, '#1c2236', '#5a6684'); ret(im, 30, 46, 88, 62, '#2f5a9a'); [ret(im, 38, 54 + k * 10, 60 - k * 9, 4, '#8ac0ff') for k in range(5)]; ret(im, 66, 114, 16, 16, '#1c2236'); ret(im, 46, 130, 56, 6, '#1c2236')
    quadro_p(im, 200, 50, 62, 50, '#ffe0a0', '#e8804a'); mesa(im, 388, rng); ret(im, 218, 352, 44, 42, '#e8506a', '#ff9aa8', '#7a1a30'); [tubo(im, [(228 + k * 8, 356), (222 + k * 14, 312)], 5, ESC, c, None) for k, c in enumerate(('#ffd84a', '#5ad8a0', '#6ab8ff'))]
    pol(im, [(150, 430), (290, 424), (298, 480), (140, 488)], '#ffffff', '#8a94b4'); [lin(im, (154, 440 + k * 10), (284, 435 + k * 10), '#a8b4cc', 1) for k in range(5)]; return im
BG = _esc(); MAO = dedao('clara')
def _folha():
    """folha em pé, canto afiado embaixo em (40, 236)."""
    im, al = vazio(200, 244); pol(im, [(12, 14), (170, -10), (196, 200), (40, 238)], '#ffffff', '#5a6684'); [lin(im, (30 + k * 2.6, 36 + k * 19), (160 + k * 2.6, 16 + k * 19), '#6a7aa0' if k else '#e8506a', 3) for k in range(9)]; lin(im, (40, 236), (194, 200), '#a8c4ff', 3); return pronto(im, al)
FO = _folha()
def pinta(m, al, te):
    if te > .3:
        n = m.copy(); L = 46 * rampa(te, .3, .55); tubo(n, [(BX - 20, BY + 5), (BX - 20 + L * .5, BY + 11), (BX - 20 + L, BY + 14)], 2, '#8a1028', '#e2354a', None); te > 1 and [bol(n, BX - 12 + k * 14, BY + 11 + k * 2, 1 + 2 * rampa(te, 1, 2), '#d8203a') for k in range(3)]; m[al] = n[al]
    elif -4.1 < te < -2.4: v = 1 - rampa(te, -3.2, -2.4); n = m.copy(); lin(n, (BX - 20, BY + 5), (BX + 26, BY + 14), '#ffb0a0', 2); m[:] = (m * (1 - v) + n * v).astype(np.uint8)
cena = cena_obj(BG, MAO, (BX, BY + 8), FO, (40, 236), [(-4, (330, 200)), (-2.2, (330, 200)), (-1, (BX - 40, BY - 34)), (0, (BX - 36, BY - 16)), (.3, (BX - 18, BY + 8)), (.6, (BX + 40, BY + 10)), (1.2, (340, BY - 90))], dict(r=1, desce=0, halo=40, n=0, furos=()), 2, (90, 412, 130), linhas='', pinta=pinta)
CAM_FORA = cam_braco(BX, BY, 2.6); ALVO = (BX + 2, BY + 10); BATE = (.3, 4); GRITO = (.34, 1.05, 'ZIP!', 26, 262, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro
T = Tecido(481, casca=17, epi=62, derme=108, gord=76, fundo='musculo', suor=(), vaso=146, nervo=0); XC = 165; FIM = 312; NX = (60, 95, 130, 200, 235, 270)
def _pap():
    """borda da folha vista de perto: fibras e dentes de serra; ponta em (50, 330)."""
    im, al = vazio(100, 334); yy, xx = np.mgrid[0:334, 0:100]; w = 21 + 3 * np.sin(yy / 4.) * (yy % 9 < 5); m = (np.abs(xx - 50) < np.where(yy < 300, w, w * np.clip((334 - yy) / 34., 0, 1))); n = ruido(100, 334, 7, 2, rng); im[m] = cores('#c8d0dc', '#eef2f8', '#ffffff')[np.digitize(n, [.4, .55])][m]; al |= m
    for k in range(34): y = 8 + k * 9; x0 = 50 + 18 * (1 if k % 2 else -1); lin(im, (x0, y), (x0 + (11 if k % 2 else -11), y + 6), '#ffffff', 2); lin(im, (36, y), (62, y + (k * 5) % 9 - 4), '#a8b4c8', 1)
    al |= im.any(2); b = al & (cv2.erode(al.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#5a6684'); return im, al
PAP = _pap()


def antes(im, t, e):
    """nervinhos subindo até a pele, cada um com uma carinha."""
    nervinhos(im, t, e['M'], NX, 278, lambda x, t: 4.2 < t < 12.2 and (x in (130, 200) or 8.4 < t < 10), t > 20)
def frente(im, t, e):
    if t < 5.8: s = 26 * sen((t - 4) * 6) * (4.0 < t < 5.1); por(im, PAP, 115, e['tip'] - 332 - abs(s) * .3)
    if 7.7 < t < 10.4:                                                       # língua cheia de bactérias
        a = np.zeros((H, W), bool); y = float(chaves(t, [(7.7, -260), (8.2, 0), (9.8, 0), (10.4, -290)])); x = 165 + 60 * sen((t - 8) * 5); carne(im, a, [(x, 120 + y, 66, x, 176 + y, 58)], k=8, tons=['#a83a54', '#d8587a', '#f07a94', '#ff9ab0', '#ffc8d4'], borda='#5a0a24'); lin(im, (x, 60 + y), (x, 196 + y), '#a83a54', 4); [bol(im, x + (k * 29) % 90 - 45, 90 + y + (k * 37) % 100, 3, '#ffc8d4') for k in range(16)]; [colar(im, BAC[(k + int(t * 8)) % 5], x + (k * 31) % 96 - 48, 176 + y + (k * 17) % 50) for k in range(10)]
def depois(im, t, e):
    for k in range(18): f = (k * .37) % 1; ator(im, t, BAC, [(8.4 + f, (110 + k * 6, 236)), (9.8 + f * .4, (165 + (k - 9) * 3, 262 + 34 * f)), (12, (165 + (k - 9) * 3, 262 + 36 * f)), (13.0 + f * .4, (260, 150))], 8, k)
    espuma(im, t, 11.6, 13.4, e['topo']); curativo(im, e['topo'], t, 13.5, 17.8)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.9, 262), (4.1, 280), (4.6, FIM - 4), (5.2, FIM - 4), (5.8, -60)], FIM, larg=17, boca=1.5, bico=36, estica=24, nivel=[(5.0, FIM), (8, 300), (12, 296), (14, 290)], incha=5, antes=antes, frente=frente, depois=depois, dor_=(99, 100), neu=4, mac=3, cura=(17.4, 23.4)); mundo = F.mundo
CAM = camera_ferida(330, 1.3)
RELOGIO = [(5.4, '>', 'CÂMERA LENTA'), (7.6, '>>', 'SEGUNDOS'), (11.4, '>', 'CÂMERA LENTA'), (13.4, '>', 'ÁGUA E SABÃO'), (16.4, '>', 'CURATIVO'), (18.6, '>>', 'HORAS'), (21.2, '>>', 'DIA 1'), (99, '>>', 'DIA 3')]
ETIQ = [(2.96, 3.9, 'PAPEL', 'DE PERTO, É UMA SERRA', 20, 404, lambda e, t: (165, e['tip'] - 60)), (4.7, 6.0, 'NERVOS', 'O DEDO É CHEIO DELES', 20, 404, (130, 282)), (6.1, 7.6, 'QUASE SEM SANGUE', 'OS NERVOS FICAM NO AR', 10, 404, (165, 296)), (10.4, 11.5, 'BOCA', 'TEM MILHÕES DE GERMES', 20, 404, (165, 280)), (13.8, 15.2, 'CURATIVO', 'COBRIU, PAROU DE ARDER', 10, 404, em(140, -8))] + cura_etiq(336, ('NEM LEMBRA MAIS', 'ATÉ A PRÓXIMA FOLHA'))[2:]
AVISO = (8.1, 10.1, 'NÃO LAMBA!'); CLARAO = [4.05]; TREME = [(4.05, 5.1, 3), (8.3, 9.6, 2)]
MUSICA = dict(seed=148, tom=4, bpm=120)
SONS = som_f('swish', 'rasga', (.32, 'rasga', .8, .3), (4.3, 'raspa', 1, .8), (5.4, 'alarme', .5), (6.4, 'choque', .6, .8), (8.2, 'plaq', .8), (8.4, 'erro', 1), (9.0, 'bacteria', 1), (11.7, 'agua', 1, 1.5), (14.0, 'toc', .8), corta=1)
