"""#41 Agulha de máquina no dedo: atravessa e quebra lá dentro. Virada: NÃO CAVE! Certo: não mexer, raio-X mostra a ponta, médico tira."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Agulha no Dedo', 'AGULHA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(410)
BX, BY = 126, 326


def _atelie():
    im = parede('#ffd0dc', '#ffc0d0', 312, None, rng, 40); ret(im, 20, 40, 116, 8, '#b8845a', '#e8b888', '#5a3214')
    for k, c in enumerate(('#e8404a', '#3d63c0', '#ffd84a', '#3f9a40')): x = 28 + k * 27; ret(im, x, 12, 18, 28, c, None, ESC); ret(im, x - 2, 10, 22, 4, '#f4e4c8'); ret(im, x - 2, 36, 22, 4, '#f4e4c8')
    mesa(im, 386, rng, ('#e8e0f0', '#f4eefc', '#d8cee4'), '#c0b4d0')
    for x in range(-10, FW, 24): im[418:470, max(0, x):max(0, x + 12)] = cor('#6ac0c8')
    im[412:420] = cor('#a8e8ec'); im[468:474] = cor('#3a8a94'); return im
BG = _atelie(); MAO = dedao('morena')
def _maq(d):
    """cabeça da máquina; ponta da agulha em (40, 250 + d)."""
    im, al = vazio(240, 300); forma(im, al, [(6, 20), (60, 4), (234, 10), (236, 120), (110, 112), (88, 150), (12, 150), (4, 90)], ['#2a4a7a', '#3f6cb0', '#6a9ae0', '#a8d0ff', '#e0f0ff'], '#0c1c38', 40, 3); bol(im, 176, 62, 25, '#ffffff'); bol(im, 176, 62, 22, '#e8506a'); bol(im, 176, 62, 8, '#ffd0d8'); ret(im, 24, 40, 60, 8, '#ffffff'); ret(im, 24, 56, 40, 6, '#cfe4ff')
    ret(im, 32, 146, 16, 40 + d, '#aeb9cf', None, ESC); ret(im, 34, 146, 4, 38 + d, '#ffffff'); ret(im, 28, 182 + d, 24, 14, '#7f8aa8', '#dfe8f6', ESC); pol(im, [(37, 196 + d), (43, 196 + d), (41, 250 + d), (39, 250 + d)], '#eef4ff', ESC, 1); tubo(im, [(66, 100), (56, 170 + d), (42, 236 + d)], 1, '#7a0f22', '#ff5a6a', None); return pronto(im, al)
MQ = {d: _maq(d) for d in range(0, 41, 8)}
def passo(te): return 0 if te < -.1 else int(round(float(chaves(te, [(-.1, 0), (.3, 40), (.42, 40), (.6, 8), (1.4, 8)])) / 8) * 8)
def maq(te): return MQ[passo(te)]
def pinta(m, al, te):
    if te > .44: tubo(m, [(BX, BY - 2), (BX, BY + 12)], 3, ESC, '#dfe8f6', None)
cena0 = cena_obj(BG, MAO, (BX, BY + 8), maq, (40, 250), [(-4, (BX, -10)), (-2.2, (BX, -10)), (-1.0, (BX, BY - 26)), (.7, (BX, BY - 26)), (1.5, (BX, -10))], dict(r=3, desce=46, halo=36, n=2), 4, (90, 412, 130), linhas='', goteja=(BX, 392, 408, 1.0, 3), pinta=pinta)
def cena(te):
    im = cena0(te)
    if .44 < te < 2.4: tubo(im, [(BX, BY + 6), (BX + 1, BY - 12)], 3, ESC, '#dfe8f6', None)
    return im
CAM_FORA = cam_braco(BX, BY, 2.5); ALVO = (BX, BY + 6); BATE = (.3, 6); GRITO = (.34, 1.05, 'TRRRÁ!', 160, 262, '#e0202a')

# ------------------------------------------------------------ dentro
T = Tecido(411, casca=16, epi=58, derme=94, gord=56, fundo='osso', suor=(22, 310), vaso=114, nervo=148); XC = 165; FIM = 470
def _agu():
    """agulha de máquina com furo e linha; ponta em (30, 470)."""
    im, al = vazio(60, 474); pol(im, [(14, 0), (46, 0), (44, 330), (31, 472), (29, 472), (16, 330)], '#aeb9cf', ESC); pol(im, [(18, 0), (28, 0), (28, 330), (30, 460), (20, 330)], '#ffffff'); lin(im, (38, 0), (37, 330), '#7f8aa8', 3); elp(im, 30, 404, 5, 15, ESC); elp(im, 30, 404, 3, 12, '#4a0818'); tubo(im, [(2, 0), (6, 200), (14, 380), (30, 404)], 3, '#7a0f22', '#ff5a6a', None); return pronto(im, al)
AG = _agu(); AGS = sujar(AG, 200, 470, .58); CORTE = 300; TOCO = tuple(a[:CORTE - 12].copy() for a in AGS); PONTA = AGS[0], AGS[1].copy(); PONTA[1][:CORTE] = False; DEDO = dedo('morena')


def antes(im, t, e):
    if 4.6 < t < 23.4: f = 1 - rampa(t, 19, 23); [cv2.polylines(im, [np.array([(165, 434), (165 + L * .5 * f * sen(a) + 3, 434 + L * .5 * f), (165 + L * f * sen(a), 434 + L * f)], np.int32)], False, cor('#4a2410').tolist(), 2) for a, L in ((-.9, 30), (.7, 36))]


def frente(im, t, e):
    if t < 5.4: por(im, AG if t < 4.1 else AGS, 135, e['tip'] - 472)
    elif t < 13.0:                                                            # partiu: sobra a ponta cravada
        up = float(chaves(t, [(12.0, 0), (12.3, 10), (13.0, 480)])); g = float(chaves(t, [(8.2, 0), (8.6, 7), (9.0, -6), (9.4, 4), (10, 0)])); por(im, girar(PONTA, g, 30, 460) if abs(g) > .4 else PONTA, 135, FIM - 474 - up)
        if t < 6.3: por(im, TOCO, 135 + 30 * rampa(t, 5.4, 6), FIM - 484 - 420 * rampa(t, 5.5, 6.3))
        if t > 11.4: por(im, PINCA, 105, FIM - 474 + CORTE - 290 + float(chaves(t, [(11.4, -380), (12.0, 0), (13.0, 0)])) - up)
    if 7.8 < t < 10.1: x = 165 + 30 * sen(t * 9) * rampa(t, 8.2, 8.5); por(im, girar(ESTI, 12 * sen(t * 9), 20, 280), x - 20, e['topo'][165] - 246 + float(chaves(t, [(7.8, -340), (8.3, 0), (9.6, 0), (10.1, -350)])))
    if 10.2 < t < 11.5:                                                       # raio-X
        f = rampa(t, 10.2, 10.6) * (1 - rampa(t, 11.25, 11.5)); m = YY < 70 + 560 * f; g_ = im[m].mean(1); im[m] = np.stack([g_ * .28, g_ * .5, g_ * .72], 1).astype(np.uint8); o = m & (YY > T.fun + 6); im[o] = np.clip(im[o] * 1.9 + 24, 0, 255).astype(np.uint8); por(im, (np.full_like(PONTA[0], 255), PONTA[1]), 135, FIM - 474) if f > .8 else None; y = int(70 + 560 * f); im[max(0, y - 3):y + 3] = cor('#7df3ff')
def _est():
    im, al = vazio(40, 290); pol(im, [(12, 0), (30, 0), (30, 180), (22, 286), (18, 286), (10, 180)], '#d8a060', '#3a1c0a'); lin(im, (16, 0), (17, 200), '#ffdca0', 3); return pronto(im, al)
ESTI = _est()


def depois(im, t, e): [lascas(im, t, t0, 34, 165, 262, VERM, 1.1, .8, larg=20, seed=s) for t0, s in ((8.4, 3), (9.0, 4), (9.5, 6))]; pontos(im, e['topo'], t, 13.2, 20.6, (165,), 30, 44); gaze(im, e['topo'], t, 13.0, 14.8)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 278), (4.1, 340), (4.5, FIM), (13, FIM)], FIM, larg=13, boca=1.5, bico=60, estica=34, cav=[(8.2, 1), (9.4, 1.7), (13, 1.7), (14, 1.1), (30, 1.1)], nivel=[(4.8, FIM), (6.4, 300), (8.6, 250), (10, 244)], jorro=[(8.3, 0), (9.4, 34), (11, 20), (12.9, 26), (13.3, 0)], incha=10, antes=antes, frente=frente, depois=depois, dor_=(4.1, 10.6), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15); CAM[7] = (9.2, (165, 330, 1.0)); CAM[8] = (11.2, (165, 330, 1.0))
RELOGIO = [(5.3, '>', 'CÂMERA LENTA'), (7.7, '>>', 'SEGUNDOS'), (10.2, '>', 'CÂMERA LENTA'), (11.5, '>', 'RAIO-X'), (15.0, '>', 'NO HOSPITAL')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'AGULHA', '15 FUROS POR SEGUNDO', 20, 404, lambda e, t: (165, e['tip'] - 120)), (4.6, 5.4, 'OSSO', 'ELA CHEGOU ATÉ ELE', 20, 84, (190, 462)), (5.7, 7.5, 'QUEBROU', 'A PONTA FICOU DENTRO', 20, 84, (165, 380)), (10.5, 11.4, 'ACHOU!', 'O METAL BRILHA NO RAIO-X', 10, 84, (165, 390)), (12.0, 13.0, 'MÉDICO', 'TIRA PELO MESMO CAMINHO', 10, 404, em(165, 30))] + cura_etiq(FIM, ('DEDO SALVO', 'DE VOLTA À COSTURA'))
AVISO = (8.0, 10.0, 'NÃO CAVE!'); CLARAO = [4.05, 5.4]; TREME = [(4.05, 5.0, 4), (8.3, 9.6, 3)]
MUSICA = dict(seed=141, tom=0, bpm=128)
SONS = [(0, 'broca', .9, .3), (.3, 'crava', 1.1), (.5, 'ai', 1), (3.0, 'broca', .7, .9), (4.05, 'crava', 1), (4.45, 'toc', 1), (5.4, 'crac', 1.1), (5.5, 'metal', .8), (8.3, 'raspa', .9, 1.2), (8.5, 'erro', 1), (9.0, 'rasga', .8, .4), (10.3, 'zum', .8, 1), (12.0, 'toc', .8), (12.4, 'sobe', .9), (13.4, 'fios', 1, .8)] + CURA_SOM[1:] + [(28.8, 'broca', .5, .5)]
