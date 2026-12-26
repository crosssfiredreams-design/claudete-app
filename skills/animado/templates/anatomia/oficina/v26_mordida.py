"""#26 Mordida de cachorro: caninos + saliva; o vírus da raiva sobe pelo nervo. Virada: NÃO DEIXE PRA LÁ! Certo: água e sabão 15 min e vacina."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Mordida de Cachorro', 'MORDIDA', 'SEMANAS DEPOIS'
rng = np.random.default_rng(260)
BX, BY = 126, 330


def _quintal():
    im = fundo(['#7ac8f0', '#98d6f4', '#c0e8fa'], 230); nuvem(im, 232, 52, 17)
    for x in range(-6, FW, 26): ret(im, x, 150, 22, 160, '#fff4e0', '#ffffff', '#c8b490'); cv2.fillPoly(im, [np.array([(x, 151), (x + 11, 136), (x + 21, 151)], np.int32)], cor('#fff4e0').tolist())
    ret(im, 0, 186, FW, 10, '#e8d8b8', '#ffffff', '#c8b490'); ret(im, 0, 262, FW, 10, '#e8d8b8', '#ffffff', '#c8b490'); im[306:] = cor('#6cc058'); salpico(im, 308, FH, ['#4a9a40', '#9ce07a', '#3a8038'], 900, rng)
    for x, y, c in ((190, 320, '#ff6a8a'), (222, 470, '#ffd84a'), (272, 330, '#ffffff'), (200, 440, '#ff6a8a')): [cv2.circle(im, (x + a, y + b), 3, cor(c).tolist(), -1) for a, b in ((-4, 0), (4, 0), (0, -4), (0, 4))]; cv2.circle(im, (x, y), 2, cor('#e89a1a').tolist(), -1)
    return im
QUI = _quintal(); PERNA = coxa('clara', ('#3a3a8a', '#5a58b8', '#8480e0', '#b8b4ff'), '#16163a', 70)


def _cao(aberta):
    im, al = vazio(230, 210); t = ['#5a2c10', '#8a4a1c', '#b8702e', '#dc9a50', '#f4c888']; b = '#2a1206'
    carne(im, al, [(150, 90, 50, 250, 190, 62)], k=8, tons=t, borda=b); carne(im, al, [(140, 74, 46, 146, 86, 48)], k=8, tons=t, borda=b)
    d = 22 if aberta else 0; forma(im, al, [(26, 98 + d), (70, 96 + d // 2), (120, 90), (128, 116), (80, 126 + d // 2), (34, 118 + d)], ['#8a7a68', '#c8b8a0', '#f0e4d0', '#ffffff'], b, 16)
    if aberta: cv2.fillPoly(im, [np.array([(26, 88), (120, 84), (116, 104), (30, 114)], np.int32)], cor('#a82a44').tolist()); cv2.ellipse(im, (76, 108), (32, 7), 8, 0, 360, cor('#ff8aa0').tolist(), -1); al |= im.any(2)
    forma(im, al, [(10, 74), (22, 56), (70, 48), (120, 40), (134, 84), (100, 98), (30, 96), (12, 88)], ['#8a7a68', '#c8b8a0', '#f0e4d0', '#ffffff'], b, 26); cv2.ellipse(im, (18, 64), (12, 9), 0, 0, 360, cor('#1c1420').tolist(), -1); cv2.ellipse(im, (15, 61), (4, 2), 0, 0, 360, cor('#8a8098').tolist(), -1)
    if aberta: [(cv2.fillPoly(im, [np.array(q, np.int32)], (255, 255, 250)), cv2.polylines(im, [np.array(q, np.int32)], True, cor('#4a3a2a').tolist(), 1)) for q in (((22, 92), (34, 93), (27, 114)), ((46, 94), (54, 94), (50, 104)), ((62, 94), (70, 93), (66, 103)), ((28, 122), (38, 121), (34, 104)))]; al |= im.any(2)
    cv2.ellipse(im, (100, 52), (9, 9), 0, 0, 360, (255, 255, 255), -1); cv2.circle(im, (97, 53), 5, cor('#1c1420').tolist(), -1); cv2.line(im, (84, 36), (112, 46), cor(b).tolist(), 5); carne(im, al, [(148, 40, 16, 176, 86, 21), (176, 86, 21, 172, 118, 14)], k=4, tons=t[:4], borda=b); tubo(im, [(150, 138), (184, 118), (214, 96)], 11, '#5a0a14', '#e03040', '#ff8a92'); al |= im.any(2); return im, al
CA, CB = _cao(True), _cao(False)
def cx(te):
    if te < 0: return float(chaves(te, [(-4, 340), (-2.2, 340), (-1.2, 184), (-.5, 192), (0, 152)]))
    return float(chaves(te, [(0, 152), (.3, 100), (.85, 104), (1.4, 340)]))


def cena(te):
    im = QUI.copy(); d = treme(te, 4); por(im, ferir(PERNA, te, BX, BY, r=5, desce=54, halo=46, n=2, furos=((-8, -12), (6, 14), (10, -14))), d, 0); x = cx(te)
    if x < 330: por(im, CA if -.8 < te < 1.1 else CB, x + (2 * sen(te * 40) if .3 < te < .9 else 0), BY - 106)
    if -.3 < te < .28: riscos(im, x + 170, BY - 60, 60, 6, 9)
    impacto(im, te, .28, BX + 8, BY, 54, 13); return im


CAM_FORA = camf(134, 322, 2.3, 262); ALVO = (BX, BY); BATE = (.3, 7); GRITO = (.34, 1.05, 'NHAC!', 178, 178, '#e0202a'); MIRA = 62

# ------------------------------------------------------------ dentro
T = Tecido(261, casca=11, epi=48, derme=104, gord=76, fundo='musculo', suor=(20, 312), vaso=98, nervo=136); XC = 165; XS = (86, 244); FIM = 420
def _canino():
    im, al = vazio(130, 420); carne(im, al, [(74, -60, 62, 70, 120, 50), (70, 120, 50, 66, 280, 30), (66, 280, 30, 65, 408, 7)], k=8, tons=['#a08a60', '#d0bc8c', '#f0e4c0', '#fffaf0', '#ffffff'], borda='#4a3a1c'); return im, al
CAN = _canino()
def _virus():
    out = []
    for g in np.linspace(-.6, .6, 5):
        im, al = vazio(27, 27); c, s = cos(g), sen(g); q = lambda x, y: (int(13 + c * x - s * y), int(13 + s * x + c * y))
        for k in range(-7, 8, 3): cv2.line(im, q(k, -8), q(k, 8), cor('#0f4a1c').tolist(), 1)
        cv2.line(im, q(-7, 0), q(6, 0), cor('#0f4a1c').tolist(), 11); cv2.line(im, q(-7, 0), q(6, 0), cor('#4ad84a').tolist(), 7); cv2.line(im, q(-6, -2), q(5, -2), cor('#c0ffa0').tolist(), 2); al |= im.any(2); out.append(np.dstack([im, al.astype(np.uint8) * 255]))
    return out
VIRUS = _virus(); VI = [(int(rng.integers(0, 2)), rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(34)]; ACV = [(rng.uniform(20, 310), rng.uniform(290, 420), rng.uniform(0, 1), rng.uniform(0, 6)) for _ in range(30)]


def depois(im, t, e):
    for l, a, h, f, g in VI:                                                 # vírus entra na saliva e vai pro nervo
        x0 = XS[l]; t0 = 4.5 + f * 1.4; xn = float(np.clip(x0 + a * 60, 14, W - 14)); lava = f < .55; pts = [(t0, (x0 + a * 18, 260)), (t0 + 1.2, (x0 + a * 22, 280 + 100 * h))]
        pts += [(11.6 + f, (x0 + a * 18, 262)), (12.3 + f, (x0 + a * 60, 120))] if lava else [(7.6 + f, (xn, T.ny(xn))), (13.6 + f, (float(np.clip(xn + 70, 14, W - 14)), T.ny(min(W - 14, xn + 70)))), (15.4 + f, (float(np.clip(xn + 82, 14, W - 14)), T.ny(min(W - 14, xn + 82))))]
        ator(im, t, VIRUS, pts, 6, g)
    if 9.9 < t < 12.9:                                                       # água e sabão
        agua(im, t, 9.9, 12.9, e['topo'], 120, '#8ae0ff')
        for k in range(46): u = rampa(t, 10.2 + k * .02, 10.8 + k * .02) * (1 - rampa(t, 12.3, 12.8)); x = (k * 53) % W; r = int((6 + (k * 7) % 11) * u); y = int(e['topo'][x] - 6 - (k * 13) % 34 + 4 * sen(t * 6 + k)); r > 1 and (cv2.circle(im, (x, y), r + 1, cor('#7ab8d8').tolist(), -1), cv2.circle(im, (x, y), r, cor('#f4fcff').tolist(), -1), cv2.circle(im, (x - r // 3, y - r // 3), max(1, r // 4), cor('#ffc0e8').tolist(), -1))
    seringa(im, t, 12.8, 14.8, XC, 312)
    for x, y, f, g in ACV: a = 13.7 + f * 1.0; ator(im, t, ANTI, [(a, (XC, 312)), (a + 1.2, (x, y)), (17.0 + f, (x + 8 * sen(g), y - 8)), (18.4 + f, (x, T.vy(x)))], 5, g)
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.95, 280), (4.1, 330), (4.5, FIM - 8), (5.9, FIM - 8), (6.6, -60)], FIM, xs=XS, larg=22, boca=1.6, bico=90, obj=CAN, pega=(65, 414), some=6.7, estica=40, nivel=[(5.9, FIM), (7.0, 280), (8.0, 250), (9, 244)], jorro=None, incha=16, depois=depois, dor_=(4.1, 9.6), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.05)
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.2, '>>', 'SEGUNDOS'), (9.7, '>>', 'DIAS SEM CUIDAR'), (12.8, '>', '15 MINUTOS'), (15.6, '>', 'NO POSTO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'CANINOS', 'FURAM EM VEZ DE CORTAR', 20, 404, lambda e, t: (92, e['tip'] - 40)), (4.8, 6.4, 'SALIVA', 'PODE TRAZER A RAIVA', 20, 84, (100, 330)), (6.6, 7.7, 'NERVO', 'O CAMINHO DO VÍRUS', 20, 404, lambda e, t: (165, T.ny(165))),
        (10.4, 12.6, 'ÁGUA E SABÃO', 'DESMANCHA O VÍRUS', 20, 404, em(130, -14)), (13.1, 14.8, 'VACINA', 'CHEGA ANTES DO VÍRUS', 20, 404, (165, 316)), (15.0, 16.6, 'ANTICORPOS', 'MARCAM O INVASOR', 20, 84, (190, 350)),
        (16.8, 18.5, 'MACRÓFAGOS', 'FAZEM A FAXINA', 20, 84, (92, 330)), (18.9, 20.7, 'FIBROBLASTOS', 'TECEM DE BAIXO', 20, 84, lambda e, t: (86, min(e['cura'], 400) + 4)), (21.4, 23.2, 'PELE NOVA', 'FECHA POR ÚLTIMO', 20, 84, em(86, 8)), (24.0, 25.85, 'PROTEGIDO', 'A VACINA SALVOU', 20, 404, em(165, 10))]
AVISO = (7.8, 9.7, 'NÃO DEIXE|PRA LÁ!'); CLARAO = [4.05]; TREME = [(4.05, 4.9, 5), (7.9, 8.6, 2)]
MUSICA = dict(seed=126, tom=-2, bpm=128)
SONS = [(0, 'swish', .9, .3), (.3, 'nhac', 1.3), (.32, 'crava', .8), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (3.5, 'estica', .9, .4), (4.05, 'crava', 1), (4.1, 'rasga', .9, .5), (5.0, 'bacteria', 1), (6.0, 'bolhas', .9, 1.4), (7.9, 'erro', 1), (8.4, 'choque', .6, .9), (10.0, 'agua', 1, 2.4), (13.3, 'crava', .5), (13.8, 'zum', .6, .8), (14.8, 'fios', 1, 1.5)] + CURA_SOM[2:] + [(28.4, 'swish', .8, .6)]
