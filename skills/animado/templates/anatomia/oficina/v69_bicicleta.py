"""#69 Tombo de bicicleta: cai de ombro e a clavícula parte. Virada: NÃO LEVANTE O BRAÇO! Certo: tipoia, hospital; o calinho pode ficar."""
from treino import *
from treino import _tons

NOME, LESAO, DEPOIS = 'Tombo de Bicicleta', 'CLAVÍCULA', 'MESES DEPOIS'
rng = np.random.default_rng(691); CHAO = 418


def _rua():
    im = fundo(['#4ab0f0', '#6cc4f6', '#9cdcfa', '#d0f0fc'], 250); nuvem(im, 66, 60, 18); nuvem(im, 236, 40, 14); morro(im, 240, 12, 34, '#5ab060', '#8ad880', 300); [arvore(im, x, y, r) for x, y, r in ((30, 226, 24), (274, 220, 28))]; predio(im, 196, 150, 44, 110, '#f0b080', '#ffd0a8')
    ret(im, 0, 288, FW, 12, '#c8ccd8', '#ffffff', '#7a8098'); im[300:] = cor('#5a5e74'); salpico(im, 302, FH, ['#4a4e62', '#6c708a', '#7c809c'], 900, rng); [pol(im, [(x, 452), (x + 62, 452), (x + 52, 464), (x - 12, 464)], '#ffd84a') for x in (10, 130, 250)]; return im
BG = _rua()
def roda(im, x, y, r, g): bol(im, x, y, r, '#14141c', 7); bol(im, x, y, r - 5, '#c8d0e0', 2); [lin(im, (x, y), (x + (r - 5) * cos(g + k * pi / 6), y + (r - 5) * sen(g + k * pi / 6)), '#c8d0e0', 1) for k in range(12)]; bol(im, x, y, 5, '#e8404a')
def bike(im, te):
    """bicicleta tombada ao fundo; a roda gira no ar."""
    k = rampa(te, -.8, .2) if te > -3 else 0; x, y = 214 + 10 * k, 268 - 22 * k
    roda(im, x + 34, y + 18, 40, te * 9 * (te > -1.2)); roda(im, x - 60, y + 40, 40, te * 5 * (te > -1.2)); [lin(im, a, b, '#e8404a', 6) for a, b in (((x - 60, y + 40), (x - 26, y)), ((x - 26, y), (x + 22, y - 14)), ((x - 20, y + 42), (x + 22, y - 14)), ((x - 20, y + 42), (x - 60, y + 40)), ((x - 26, y), (x - 20, y + 42)))]; lin(im, (x + 34, y + 18), (x + 18, y - 32), '#aeb9cf', 5); lin(im, (x + 18, y - 32), (x + 40, y - 40), '#14141c', 6)
def _busto(feliz=False):
    """ciclista de frente (cabeça, capacete e ombros), num quadro de 420; ombro esquerdo da tela em (84, 262)."""
    n = 420; im, al = vazio(n, 620); p = PELES['clara'][0]
    carne(im, al, [(210, 180, 30, 210, 252, 36)], 'clara', 8); carne(im, al, [(112, 268, 38, 308, 268, 38), (140, 330, 50, 280, 330, 50), (150, 640, 74, 270, 640, 74)], k=10, tons=['#0a5a6a', '#0f8a94', '#1cb8b8', '#5ae0d4', '#b8fff0'], borda='#04282e')
    for s in (-1, 1): carne(im, al, [(210 + s * 112, 272, 36, 210 + s * 128, 360, 30)], k=7, tons=['#0a5a6a', '#0f8a94', '#1cb8b8', '#5ae0d4'], borda='#04282e'); carne(im, al, [(210 + s * 129, 372, 27, 210 + s * 132, 470, 23), (210 + s * 132, 470, 25, 210 + s * 120, 500, 20)], 'clara', 6)
    a = np.zeros((620, n), bool); carne(im, a, [(174, 250, 14, 210, 262, 12), (210, 262, 12, 246, 250, 14)], 'clara', 6); al |= a; cv2.ellipse(im, (160, 262), (40, 9), 4, 190, 350, cor('#5ae0d4').tolist(), 3); cv2.ellipse(im, (260, 262), (40, 9), -4, 190, 350, cor('#5ae0d4').tolist(), 3)
    carne(im, al, [(210, 108, 52, 210, 146, 46)], 'clara', 8)
    for s in (-1, 1): elp(im, 210 + s * 21, 124, 11, 9, '#ffffff'); bol(im, 210 + s * 21, 125, 6, '#3a2010'); lin(im, (210 + s * 34, 106 + 4), (210 + s * 10, 104), '#6a3a1a', 5)
    if feliz: cv2.ellipse(im, (210, 162), (17, 11), 0, 10, 170, cor('#8a2a3a').tolist(), 5)
    else: elp(im, 210, 168, 13, 11, '#5a1424'); elp(im, 210, 172, 8, 4, '#e8687a')
    lin(im, (210, 134), (206, 148), p[1], 3); lin(im, (206, 148), (214, 149), p[1], 3)
    forma(im, al, [(150, 100), (152, 58), (184, 34), (236, 34), (268, 58), (270, 100), (240, 88), (180, 88)], ['#b01828', '#e03040', '#ff5a5a', '#ff9a90', '#ffd8d0'], '#4a0610', 24); [lin(im, (210 + k * 24, 44 + abs(k) * 5), (210 + k * 28, 82), '#4a0610', 6) for k in (-1, 0, 1)]
    for s in (-1, 1): lin(im, (210 + s * 54, 100), (210 + s * 26, 186), '#1c1c28', 4)
    return im, al
BU, BF = _busto(), _busto(True)
def cena(te):
    im = BG.copy(); bike(im, te); k = float(chaves(te, [(.28, 0), (.36, 1.2), (.5, 1), (15, 1)])) if te > 0 else 0.; x, y, g = chaves(te, [(-4, (150, 372, 0)), (-2.2, (150, 372, 0)), (-1.5, (164, 330, -8)), (0, (176, 232, 36)), (.3, (170, 268, 58)), (.42, (170, 262, 55)), (.7, (170, 268, 57)), (15, (170, 268, 57))]) if te < 15 else (0, 0, 0); s = [a.copy() for a in (BF if te < -1.7 else BU)]
    if te > .3:
        q = np.hypot((np.mgrid[0:620, 0:420][1] - 140) / 52., (np.mgrid[0:620, 0:420][0] - 254) / 38.); pintura(s[0], s[1] & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .8 * rampa(te, .3, .8))
        if te > .9: m = s[1] & (q < 1.05); pintura(s[0], m, '#0d2a5a', .7); G = s[0].copy(); [pol(G, z, '#dff4ff', '#7ab8e0', 2) for z in ([(98, 246), (100, 260), (134, 268), (140, 262), (134, 258), (140, 252)], [(136, 236), (142, 244), (138, 250), (186, 262), (188, 248)])]; s[0][m] = G[m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); s[0][b] = cor('#7df3ff')
    sombra(im, 150, CHAO + 8, 150, 12); r = girar(s, float(g), 210, 220); por(im, r, x - 210, y - 220 + treme(te, 5))
    if .3 < te < 1.5:
        for j in range(12): u = te - .3; bol(im, 90 + (j - 6) * 26 * (.4 + u), CHAO - 60 * u * (1 + j % 3) + 90 * u * u, 5 - 2 * u, '#9a9eb4')
    impacto(im, te, .28, 92, 392, 66, 15); return im
CAM_FORA = [(-4, (150, 330, 1.5)), (-2.8, (150, 320, 1.4)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (146, 338, 1.6)), (2.4, (154, 338, 2.2))]
ALVO = (156, 340); BATE = (.3, 12); GRITO = (.34, 1.05, 'POU!', 170, 84, '#ffe066'); MIRA = 72

# ------------------------------------------------------------ dentro: osso fino logo embaixo da pele, com a artéria do braço por baixo
def dentro(B, s):
    q = [(x, 470 + 10 * sen(x / 40.)) for x in range(-6, W + 7, 4)]; tubo(B, q, 44, '#4a0a22', '#d8506a', '#ff9aa8'); tubo(B, q, 32, '#7a1230', '#8a1636', None)
    y = 560 + 16 * np.cos((X - 165) / 90.); m = YY > y; P = _tons(t_gordura(W, H, s.r, 17), ('#a83a5a', '#e07a90', '#f8a8b4', '#ffd0d4'), [100, 140, 180]); B[m] = P[m]; B[m & (YY < y + 3)] = cor('#fff0f4')
def antes(im, t, e): corrente(im, t, None, lambda x: 470 + 10 * sen(x / 40.), 60, 70, 11)
def depois(im, t, e):
    if 7.4 < t < 10.2: f = rampa(t, 7.6, 8) * (1 - rampa(t, 9.8, 10.2)); f > .05 and seta(im, 262, e['yo'](262, 330) + 70 - 16 * abs(sen(t * 6)), 'c', '#ff5a4a', 1.1 * f)
    f = rampa(t, 11.0, 11.7) * (1 - rampa(t, 22.6, 23.4))
    if f > 0: s = e['topo'] - 1 - 280 * (1 - f); m = (YY < s) & (YY > s - 26) & (np.abs(XX - 165 + (YY - 180) * .3) < 74); im[m] = cor('#3a7ac0'); im[m & ((XX + YY) % 6 < 2)] = cor('#7ab0e8'); im[m & ((YY > s - 2) | (YY < s - 24))] = cor('#1c3a68')
M = Membro(692, sup=236, inf=None, ossos=((316, 366),), camadas=(28, 16, 14), nervo=None, vaso=None, corte=.3, A=-34, passo=26, vao=12, coag=(88, 78), desenha=dentro, antes=antes, depois=depois, incha=14, bojo=24); mundo = M.mundo
CAM = [(a, (b[0], b[1] - (30 if b[2] > 1.2 else -14), b[2])) for a, b in CAM_M]; RELOGIO = rel('TIPOIA', 'SEMANA 1', 'SEMANA 3', 'SEMANA 7', 'MÊS 3')
ETIQ = [(2.96, 3.6, 'CLAVÍCULA', 'LIGA O BRAÇO AO PEITO', 20, 404, (120, 340)), (3.8, 5.2, 'PARTIU', 'A PONTA EMPURRA A PELE', 20, 404, lambda e, t: (150, e['yo'](150, 340))), (5.6, 7.4, 'ARTÉRIA DO BRAÇO', 'ESCAPOU POR POUCO', 20, 404, (200, 470)), (11.6, 12.6, 'TIPOIA', 'O BRAÇO DESCANSA', 20, 404, lambda e, t: (140, e['topo'][140] - 12))] + etq_cura(M, ('OSSO COLADO', 'PODE FICAR UM CALINHO'))
AVISO = (8.0, 10.2, 'NÃO LEVANTE|O BRAÇO!'); CLARAO = [3.66]; TREME = [(3.64, 4.8, 9), (8.0, 9.8, 4)]
MUSICA = dict(seed=169, tom=2, bpm=128)
SONS = som_osso('impacto', (.05, 'raspa', .6, .5), (.5, 'metal', .6), (1.2, 'tique', .5, .8), (7.6, 'estica', .8, .4), (8.1, 'erro', 1), (8.5, 'crac', .6), (9.2, 'crac', .5), (11.1, 'swish', .9), (11.7, 'toc', .7))
