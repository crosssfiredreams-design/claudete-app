"""#37 Aranha-marrom: a picada quase não dói; horas depois a pele morre. Virada: NÃO ESPERE PIORAR! Certo: lavar e ir ao hospital."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Aranha-Marrom', 'PICADA', 'MESES DEPOIS'
rng = np.random.default_rng(370)
BRACO, TOPO = punho('clara', ['#2a5a5a', '#3f8a84', '#6ac0b4', '#b0f0e0', '#0c2828'], 372); BX = 124; BY = int(TOPO[BX])


def _cama():
    im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, 300, ['#2a1c5a', '#3a2a74', '#4a3a8a', '#5a4a9a']); ret(im, 24, 54, 92, 112, '#8a5a3a', '#b8845a', '#4a2c18'); ret(im, 31, 61, 78, 98, '#141440'); bol(im, 86, 88, 13, '#fff4c0'); bol(im, 80, 85, 12, '#141440'); ret(im, 67, 61, 5, 98, '#8a5a3a')
    for k in range(9): bol(im, 38 + (k * 29) % 66, 70 + (k * 37) % 80, 1, '#ffffff')
    ret(im, 218, 210, 80, 92, '#7a4a2a', '#a8744a', '#3a2010'); tubo(im, [(256, 208), (256, 168)], 7, '#3a2010', '#c0a060', None); pol(im, [(228, 170), (284, 170), (270, 128), (242, 128)], '#ffd87a', '#6a4a10')
    im[300:] = cor('#8a9ae0'); [ret(im, 0, y, FW, 3, '#7484cc') for y in range(320, FH, 26)]; im[410:] = cor('#e8ecff'); [cv2.line(im, (x, 410), (x - 30, FH), cor('#c0c8ec').tolist(), 3) for x in range(20, 360, 44)]; ret(im, 0, 407, FW, 5, '#ffffff'); return im
BG = _cama()
def _ara(k):
    """aranha descendo no fio; barriga em (75, 110)."""
    im, al = vazio(150, 116); b, c = '#1c0e06', '#7a4a24'
    for s in (-1, 1):
        for j, (a, h) in enumerate(((-34, 6), (-14, 22), (6, 36), (26, 44))): w = 3 * sen(j * 2 + k); tubo(im, [(75 + s * 8, 66), (75 + s * (36 + j * 4), 34 + a * .5 + w), (75 + s * (56 + j * 3), 66 + h + w)], 4, b, c, None)
    al |= im.any(2); t = ['#3a200e', '#6a4020', '#9a6434', '#cc9458', '#f0c890']; carne(im, al, [(75, 30, 19, 75, 44, 20)], k=4, tons=t, borda=b); carne(im, al, [(75, 74, 16, 75, 88, 13)], k=4, tons=t, borda=b); pol(im, [(68, 66), (82, 66), (77, 82), (76, 92), (74, 92), (73, 82)], '#2a1206')
    [bol(im, 75 + s * 6, 94, 3, '#ffffff') for s in (-1, 1)]; [bol(im, 75 + s * 6, 95, 1, '#100804') for s in (-1, 1)]; [pol(im, [(75 + s * 3, 100), (75 + s * 9, 99), (75 + s * 4, 112)], '#4a1c08', b, 1) for s in (-1, 1)]; return pronto(im, al)
AR = [_ara(0), _ara(1.6)]; NF = ruido(FW, FH, 5, 5, rng)
PTS = [(-4, (BX, -60)), (-2.4, (BX, -60)), (-1.2, (BX, BY - 78)), (-.6, (BX, BY - 70)), (0, (BX, BY - 44)), (.3, (BX, BY + 1)), (.9, (BX, BY)), (1.6, (BX, -70))]
def pinta(m, al, te):
    q = np.hypot((FX_ - BX) / 44., (FY_ - BY - 26) / 28.) + (NF - .5) * .5
    if te > .3: v = rampa(te, .9, 2.2); pintura(m, al & (q < 1.4 * v), '#e8303f', .55); pintura(m, al & (q < 1.05 * v), '#f4e4e8', .6); pintura(m, al & (q < .62 * v), '#4a1a5a', .8)
    elif -4.1 < te < -2.4: pintura(m, al & (q < .7), '#e8a090', .55 * (1 - rampa(te, -3.4, -2.4)))
def fio(im, te): x, y = chaves(te, PTS); y > -40 and lin(im, (BX, 0), (BX, y - 98), '#dce4ff', 1)
cena = cena_obj(BG, BRACO, (BX, BY + 4), lambda te: AR[int(te * 6) % 2], (75, 110), PTS, None, 2, (120, 474, 160, 9), pinta=pinta, atras=fio, linhas='', R=44)
CAM_FORA = cam_braco(BX, BY + 10, 2.3); ALVO = (BX, BY + 26); BATE = (.3, 3); GRITO = (.34, 1.05, 'TIC!', 180, 250, '#ffffff'); MIRA = 66

# ------------------------------------------------------------ dentro
T = Tecido(371, casca=12, epi=50, derme=112, gord=84, fundo='musculo', suor=(18, 314), vaso=128, nervo=166); XC = 165; XS = (142, 188); FIM = 300; RN = ruido(W, H, 9, 9, rng)
def _qui():
    im, al = vazio(44, 250); pol(im, [(2, -10), (42, -10), (40, 90), (33, 170), (23, 247), (21, 247), (11, 170), (4, 90)], '#4a2008', '#1c0a02'); lin(im, (12, 0), (17, 190), '#b87038', 4); return pronto(im, al)
QUI = _qui(); VEN = nuvem_de(rng, 90, XS, 288, 110, 62, 4.4, 3., (11.8, 15.)); RELO = (244, 128)
def necro(t): return rampa(t, 6.4, 10.2) * 1.0 - .55 * rampa(t, 15, 19) - .55 * rampa(t, 19, 23.6)


def antes(im, t, e):
    f = necro(t); q = np.hypot((XX - XC) / 118., (YY - 262) / 118.)
    if f > 0: m = (YY > e['topo']) & (q + (RN - .5) * .7 < f); pintura(im, m, '#4a1450', .55); pintura(im, m & (RN > .5) & (q < .8 * f), '#1a0a1c', .6); b = (YY > e['topo']) & (np.abs(q + (RN - .5) * .7 - f) < .03); im[b] = cor('#ffd8a0')


def depois(im, t, e):
    bolas(im, t, VEN, '#ffb04a', '#6a2c04', 4)
    if 7.2 < t < 10.4:                                                       # relógio correndo: as horas passam
        u = rampa(t, 7.2, 7.5) * (1 - rampa(t, 10.1, 10.4)); R = int(40 * u); R > 4 and (bol(im, *RELO, R + 4, ESC), bol(im, *RELO, R, '#ffffff'), [lin(im, (RELO[0] + R * .8 * cos(g), RELO[1] + R * .8 * sen(g)), (RELO[0] + R * .92 * cos(g), RELO[1] + R * .92 * sen(g)), ESC, 2) for g in np.linspace(0, 2 * pi, 13)], lin(im, RELO, (RELO[0] + R * .75 * cos(t * 8), RELO[1] + R * .75 * sen(t * 8)), RED, 3), lin(im, RELO, (RELO[0] + R * .5 * cos(t * .9), RELO[1] + R * .5 * sen(t * .9)), ESC, 4))
    espuma(im, t, 10.6, 12.6, e['topo']); seringa(im, t, 12.6, 14.6, XC + 60, 300)
    if 13.2 < t < 16: f = rampa(t, 13.2, 14.2) * (1 - rampa(t, 15.2, 16)); [bol(im, XC + 60 + (30 + (k * 31) % 110) * f * cos(k * 2.4), 300 + (20 + (k * 23) % 70) * f * sen(k * 2.4), 4, '#5ad8ff') for k in range(26)]
    for k in range(8): x = 60 + k * 30; ator(im, t, FIBR, [(17.6 + k * .1, (x, 430)), (19.0, (x, 330 - (k % 3) * 20)), (21.6, (x + 6, 290 - (k % 3) * 14)), (23.2, (x, 430))], 3, k)
F = Ferida(T, [(2.95, 90), (3.5, 236), (3.95, 256), (4.1, 280), (4.4, FIM - 4), (5.6, FIM - 4), (6.2, -40)], FIM, xs=XS, larg=6, boca=1.4, bico=30, obj=QUI, pega=(22, 246), some=6.3, estica=18, nivel=[(6, FIM), (7.2, 252)], incha=10, antes=antes, depois=depois, dor_=(7.4, 13), neu=8, mac=6); mundo = F.mundo
CAM = camera_ferida(340, 1.15)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.2, '>>', '2 HORAS'), (8.6, '>>', '12 HORAS'), (10.5, '>>', '24 HORAS'), (12.6, '>', 'ÁGUA E SABÃO'), (16.4, '>', 'NO HOSPITAL'), (18.6, '>>', 'SEMANA 2'), (21.2, '>>', 'SEMANA 5'), (99, '>>', 'MÊS 2')]
ETIQ = [(2.96, 3.9, 'QUELÍCERAS', 'TÃO FINAS QUE NEM DÓI', 20, 404, lambda e, t: (142, e['tip'] - 30)), (4.6, 6.1, 'VENENO', 'DISSOLVE AS CÉLULAS', 20, 84, (190, 300)), (6.3, 7.4, 'HORAS DEPOIS', 'A PELE COMEÇA A MORRER', 20, 404, (165, 290)), (10.9, 12.4, 'LAVE E CORRA', 'QUANTO ANTES MELHOR', 20, 404, em(150, -8)), (12.9, 14.7, 'TRATAMENTO', 'FREIA O VENENO', 20, 84, (225, 300))] + cura_etiq(330, ('PELE NOVA', 'SACUDA A ROUPA'), nomes=[('PLAQUETAS', 'TAMPAM OS FURINHOS'), ('FIBRINA', 'SEGURA A FERIDA'), ('MACRÓFAGOS', 'COMEM O QUE MORREU'), ('FIBROBLASTOS', 'REFAZEM A CARNE'), ('PELE NOVA', 'DEMORA, MAS FECHA')])[1:]
AVISO = (8.0, 10.1, 'NÃO ESPERE|PIORAR!'); CLARAO = [4.05]; TREME = [(8.1, 9.0, 2)]
MUSICA = dict(seed=137, tom=-4, bpm=112)
SONS = [(0, 'swish', .6, .3), (.3, 'toc', .8), (3.0, 'cai', .8, .6), (4.05, 'crava', .7), (4.6, 'bolhas', .8, 1.6), (6.4, 'chia', .9, 1.6), (7.3, 'tique', 1, 2.8), (8.2, 'erro', 1), (9.0, 'chia', .9, 1), (10.7, 'agua', 1, 1.8), (13.1, 'crava', .5), (13.5, 'gelo', .8)] + CURA_SOM[1:] + [(28.6, 'cai', .5, .6)]
