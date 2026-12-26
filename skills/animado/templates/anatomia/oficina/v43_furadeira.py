"""#43 Furadeira na mão: a broca enrola a carne. Virada: NÃO GIRE AO CONTRÁRIO! Certo: tirar da tomada, deixar a broca parada, hospital."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Furadeira no Dedo', 'FURO', 'MESES DEPOIS'
rng = np.random.default_rng(430)
BX, BY = 122, 326


def _oficina():
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor('#c8a070'); [bol(im, x, y, 1, '#8a6438') for x in range(6, FW, 14) for y in range(6, 300, 14)]
    tubo(im, [(52, 60), (52, 140)], 9, '#3a1c0a', '#d89a50', '#ffd8a0'); pol(im, [(28, 40), (72, 40), (80, 50), (72, 62), (28, 62)], '#8f9cb8', ESC); tubo(im, [(236, 60), (236, 118)], 9, ESC, '#e8404a', '#ff9a94'); tubo(im, [(236, 118), (236, 172)], 5, ESC, '#dfe8f6', '#ffffff')
    pol(im, [(262, 44), (290, 60), (268, 176), (256, 172)], '#aeb9cf', ESC); mesa(im, 388, rng); im[402:430] = madeira(FW, 28, rng, ('#e8c088', '#f4d4a0', '#dcb078'), '#b0804c'); ret(im, 0, 400, FW, 3, '#ffe8c0'); ret(im, 0, 430, FW, 4, '#6a4018')
    for x, y in ((200, 398), (226, 394), (262, 399)): cv2.ellipse(im, (x, y), (9, 6), 0, 0, 300, cor('#f4d4a0').tolist(), 3)
    return im
BG = _oficina(); MAO = dedao('negra')
def _fur(k):
    """furadeira de cima; ponta da broca em (60, 250)."""
    im, al = vazio(230, 256); t = ['#8a5a04', '#d8980c', '#ffc42a', '#ffe47a', '#fff8d0']
    forma(im, al, [(24, 10), (96, 10), (100, 80), (92, 146), (30, 146), (20, 80)], t, '#2a1a04', 34, 2); pol(im, [(92, 40), (228, 26), (229, 78), (96, 92)], '#34344c', '#0a0a14'); pol(im, [(96, 43), (226, 30), (226, 42), (96, 54)], '#8a8ab0'); [lin(im, (x, 48 - (x - 92) * .1), (x + 4, 84 - (x - 92) * .09), '#0a0a14', 3) for x in range(140, 226, 16)]; pol(im, [(104, 88), (122, 86), (118, 104), (104, 104)], '#e8404a', '#4a0614'); [lin(im, (36, y), (84, y), '#8a5a04', 3) for y in (40, 52, 64)]
    pol(im, [(38, 146), (82, 146), (74, 182), (46, 182)], '#7f8aa8', ESC); lin(im, (48, 148), (52, 180), '#eef4ff', 4); pol(im, [(53, 182), (67, 182), (67, 236), (60, 252), (53, 236)], '#aeb9cf', ESC, 1); [lin(im, (54, y + k), (66, y - 9 + k), ESC, 2) for y in range(192, 238, 11)]; return pronto(im, al)
FU = [_fur(k) for k in (0, 3, 6, 9)]
cena = cena_obj(BG, MAO, (BX, BY + 8), lambda te: FU[int(te * 24) % 4 if te < 1 else 0], (60, 250), [(-4, (BX, -30)), (-2.2, (BX, -30)), (-1, (BX, BY - 46)), (-.5, (BX, BY - 50)), (0, (BX, BY - 26)), (.3, (BX, BY + 16)), (.75, (BX, BY + 16)), (1.4, (BX + 20, -30))], dict(r=6, desce=62, halo=40, n=4, marca='#8a4a3a'), 6, (90, 412, 130), linhas='', goteja=(BX, 392, 410, .9, 5), extra=lambda im, te: lascas(im, te, .3, 30, BX, BY, VERM, .7, .7, larg=8))
CAM_FORA = cam_braco(BX, BY, 2.4); ALVO = (BX, BY + 8); BATE = (.3, 9); GRITO = (.34, 1.05, 'VRRRR!', 20, 262, '#ffffff'); MIRA = 58

# ------------------------------------------------------------ dentro
T = Tecido(431, casca=15, epi=56, derme=98, gord=60, fundo='osso', suor=(18, 314), vaso=116, nervo=152); XC = 165; FIM = 476; BL = 470
def _broca(f):
    """broca em espiral, ponta em (40, 470); f = fase do giro."""
    im, al = vazio(80, 476); yy, xx = np.mgrid[0:476, 0:80]; w = np.where(yy < 430, 23, np.maximum(0, 23 - (yy - 430) * .56)); m = np.abs(xx - 40) < w; u = (yy + (xx - 40) * 1.1 + f * 62) % 62; im[m] = cor('#aeb9cf'); im[m & (u < 26)] = cor('#4a5470'); im[m & (u >= 26) & (u < 31)] = cor('#ffffff'); im[m & (u > 54)] = cor('#7f8aa8'); al |= m; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0); im[b] = cor(ESC); return im, al
BR = [_broca(k / 8.) for k in range(8)]; BRS = [sujar(b, 210, 470, .5) for b in BR]; FIT = [(rng.uniform(250, 450), rng.uniform(0, 6)) for _ in range(12)]


def fase_(t): return float(chaves(t, [(2.9, 0), (5.0, 9), (5.3, 9.4), (7.9, 9.4), (9.4, 4.5), (9.7, 4.4)])) if t > 5 else (t - 2.9) * 4.4
def antes(im, t, e):
    if 4.6 < t < 23.4: f = 1 - rampa(t, 19, 23); [cv2.polylines(im, [np.array([(165, 452), (165 + L * .5 * f * sen(a) + 3, 452 + L * .5 * f), (165 + L * f * sen(a), 452 + L * f)], np.int32)], False, cor('#4a2410').tolist(), 2) for a, L in ((-1.0, 36), (.1, 40), (.9, 32))]; [ator(im, t, OSTEO, [(18.6 + k * .1, (165 + (k - 1.5) * 70, 520)), (19.8, (165 + (k - 1.5) * 18, 478)), (22.4, (165 + (k - 1.5) * 16, 474)), (23.4, (165 + (k - 1.5) * 70, 520))], 6, k) for k in range(4)]


def frente(im, t, e):
    if t > 12.7: return
    up = float(chaves(t, [(11.6, 0), (12.7, 540)])); k = int(fase_(t) * 8) % 8; por(im, (BR if t < 4.1 else BRS)[k], 125, e['tip'] - BL - up)
    if 4.2 < t < 11.6:                                                       # fibras enroladas na broca
        n = int(12 * rampa(t, 4.2, 5.2)); r = fase_(t) * 2 * pi
        for y, f in FIT[:n]: tubo(im, [(165 + (28 + 8 * u) * cos(r + f + u * 5), y + 10 * u - e['tip'] * 0) for u in np.linspace(0, 1, 9)], 3, '#7a1230', '#ff9aa8', None)
    if 4.0 < t < 5.2 or 8.0 < t < 9.6: [lin(im, (165 + s * 40, y), (165 + s * 62, y - 8 * s * (1 if t < 6 else -1)), '#ffffff', 2) for s in (-1, 1) for y in (90, 130, 170)]


def depois(im, t, e):
    [lascas(im, t, t0, 44, 165, 250, VERM, 1.3, .9, larg=26, seed=s) for t0, s in ((4.4, 3), (4.8, 4), (8.3, 5), (8.8, 6), (9.2, 7))]; gaze(im, e['topo'], t, 12.55, 14.4); pontos(im, e['topo'], t, 14.0, 21.0, (165,), 42, 66)
    if 10.1 < t < 11.4:                                                      # tomada desligada
        f = rampa(t, 10.1, 10.4) * (1 - rampa(t, 11.2, 11.4)); y = int(mistura(-60, 130, f)); ret(im, 214, y, 60, 56, '#f4f7ff', '#ffffff', '#5a6684'); [bol(im, x, y + 28, 5, ESC) for x in (232, 256)]; x = 214 - 60 * rampa(t, 10.5, 10.9); ret(im, x - 42, y + 12, 34, 32, '#34344c', '#8a8ab0', '#0a0a14'); [ret(im, x - 8, y + b, 14, 5, '#ffd84a') for b in (18, 32)]; tubo(im, [(x - 42, y + 28), (x - 80, y + 34), (x - 130, y - 40)], 6, '#0a0a14', '#34344c', None)
F = Ferida(T, [(2.95, 60), (3.5, 236), (3.95, 280), (4.1, 330), (4.9, FIM - 6), (12.7, FIM - 6)], FIM, larg=26, boca=1.5, bico=50, estica=36, cav=[(8.0, 1), (9.4, 1.55), (12.8, 1.5), (14.8, 1), (30, 1)], fecha=[(14.0, 1), (15.0, .55), (30, .55)], nivel=[(5.2, FIM), (7, 330), (8.6, 256), (10, 244)], jorro=[(8.2, 0), (9.3, 48), (11.4, 24), (12.2, 60), (12.6, 40), (13, 0)], incha=9, antes=antes, frente=frente, depois=depois, dor_=(4.1, 11), neu=6); mundo = F.mundo
CAM = camera_ferida(FIM, 1.1)
RELOGIO = [(5.4, '>', 'CÂMERA LENTA'), (7.8, '>>', 'SEGUNDOS'), (10.0, '>', 'CÂMERA LENTA'), (11.5, '>', 'DESLIGUE DA TOMADA'), (16.4, '>', 'NO HOSPITAL'), (18.6, '>>', 'SEMANA 1'), (21.2, '>>', 'SEMANA 3'), (99, '>>', 'MÊS 2')]
ETIQ = [(2.96, 3.9, 'BROCA', 'GIRA 50 VEZES POR SEGUNDO', 10, 404, lambda e, t: (165, e['tip'] - 90)), (4.6, 5.9, 'ENROLOU', 'A CARNE GRUDA NA ESPIRAL', 10, 84, (190, 330)), (6.0, 7.6, 'OSSO', 'A PONTA CHEGOU NELE', 20, 84, (186, 466)), (10.3, 11.4, 'SEM ENERGIA', 'NÃO TEM NOVO SUSTO', 20, 404, (165, 330)), (11.7, 12.7, 'SÓ O MÉDICO TIRA', 'COM ANESTESIA', 20, 404, em(165, 20))] + cura_etiq(FIM, ('DEDO FECHADO', 'O OSSO TAMBÉM'), nomes=[('PLAQUETAS', 'GRUDAM NAS BORDAS'), ('PONTOS', 'JUNTAM A PELE'), ('MACRÓFAGOS', 'FAZEM A FAXINA'), ('OSTEOBLASTOS', 'CONSERTAM O OSSO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')])
AVISO = (7.9, 9.9, 'NÃO GIRE|AO CONTRÁRIO!'); CLARAO = [4.05]; TREME = [(4.05, 5.2, 6), (8.1, 9.5, 4)]
MUSICA = dict(seed=143, tom=-3, bpm=128)
SONS = [(0, 'broca', 1.2, .5), (.3, 'rasga', 1, .5), (.5, 'ai', 1), (2.9, 'broca', 1.1, 2.2), (4.05, 'rasga', 1.1, .9), (4.9, 'crac', .9), (5.6, 'bolhas', .8, 1.6), (8.0, 'broca', 1.1, 1.5), (8.3, 'rasga', 1, .7), (8.5, 'erro', 1), (10.6, 'toc', 1), (11.7, 'sobe', .8), (12.8, 'toc', .7), (14.1, 'fios', 1, .8)] + CURA_SOM[1:] + [(28.8, 'broca', .6, 1)]
