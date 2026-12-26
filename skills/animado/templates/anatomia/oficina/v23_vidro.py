"""#23 Caco de vidro no pé: pisa descalço, o caco entra. Virada: NÃO CAVOUQUE! (empurra mais fundo). Certo: raio-X acha o vidro, médico tira."""
from ferida import *
from cenas import *

NOME, LESAO, DEPOIS = 'Caco de Vidro no Pé', 'VIDRO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(230)
CHAO = 384


def _sala():
    im = fundo(['#a8c8f0', '#b8d4f4', '#c8e0f8'], 300);
    for x in range(0, FW, 24): im[:290, x:x + 2] = cor('#98b8e4')
    ret(im, 168, 60, 110, 86, '#8a5426', '#c98a50', '#4a2a10'); ret(im, 176, 68, 94, 70, '#ffe0a0'); morro(im, 118, 12, 18, '#e8784a', '#ffb080', 138); im[60:146, :168] = im[20:21, :168]; ret(im, 168, 60, 8, 86, '#8a5426'); ret(im, 270, 60, 8, 86, '#8a5426'); im[60:146, 278:] = im[20:21, 278:]
    ret(im, 190, 210, 90, 80, '#e8694a', '#ffa98a', '#98321f'); ret(im, 180, 198, 110, 16, '#ff8a68', '#ffc0a8', '#98321f'); ret(im, 0, 284, FW, 14, '#ffffff', None, '#8fa8d0'); im[298:] = madeira(FW, FH - 298, rng)
    for y in (330, 372, 424): ret(im, 0, y, FW, 2, '#8a5426')
    return im
SALA = _sala(); PE = pe('clara', ('#8a2a5a', '#b83a7a', '#e05a9a', '#ff9ac8'), '#3a0a24', 70)


def _caco(w, h):
    im, al = vazio(w, h); q = np.array([(w * .1, h * .02), (w * .62, h * .1), (w * .95, h * .3), (w * .74, h * .62), (w * .5, h - 2), (w * .3, h * .6), (w * .04, h * .34)], np.int32); cv2.fillPoly(im, [q], cor('#6ad0b0').tolist()); cv2.fillPoly(im, [np.array([q[0], q[1], q[4], q[5]], np.int32)], cor('#a4f0d4').tolist()); cv2.fillPoly(im, [np.array([q[1], q[2], q[3]], np.int32)], cor('#3aa084').tolist())
    cv2.line(im, tuple(int(v) for v in (w * .3, h * .14)), tuple(int(v) for v in (w * .42, h * .6)), (255, 255, 255), max(2, w // 22)); cv2.line(im, tuple(int(v) for v in q[1]), tuple(int(v) for v in q[4]), cor('#dcfff2').tolist(), 1); al |= im.any(2); cv2.polylines(im, [q], True, cor('#0c3a30').tolist(), 2); al |= im.any(2); return im, al
CF = _caco(30, 50); CF = CF[0][::-1], CF[1][::-1]; CD = _caco(96, 220); PX = 176


def py(te):
    if te < 0: return float(chaves(te, [(-4, 84), (-2.2, 84), (-1.2, 10), (0, 30)]))
    return float(chaves(te, [(0, 30), (.3, 66), (.45, 62), (.9, 14), (2.4, 10)]))


def cena(te):
    im = SALA.copy(); y = py(te); s = ((FX_ - 170) / (110. + y * .3)) ** 2 + ((FY_ - CHAO - 6) / 9.) ** 2 < 1; im[s] = (im[s] * .68).astype(np.uint8)
    for x, w, a in ((86, 12, 0), (236, 16, 1), (262, 9, 0)): cv2.fillPoly(im, [np.array([(x, CHAO + 8), (x + w, CHAO + 8), (x + w - 3, CHAO - w + 6), (x + 3, CHAO - w // 2 + 4)], np.int32)], cor('#8ae8c8').tolist()); cv2.polylines(im, [np.array([(x, CHAO + 8), (x + w, CHAO + 8), (x + w - 3, CHAO - w + 6), (x + 3, CHAO - w // 2 + 4)], np.int32)], True, cor('#0c3a30').tolist(), 1)
    sola = 299 + y
    if -1.5 < te < .3: por(im, CF, PX - 15 + int(190 * (1 - rampa(te, -1.5, -1.0))), CHAO - 42); [cv2.line(im, (PX + a, CHAO - 50 + b), (PX + a * 2, CHAO - 60 + b * 2), (255, 255, 255), 2) for a, b in ((-9, 0), (9, 0), (0, -5))] if te > -.95 and int(te * 6) % 2 else None
    p = PE[0].copy()
    if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FXP - PX) / 44., (FYP - 419) / 34.); pintura(p, PE[1] & (q < 1), '#e8303f', np.clip(1.2 - q, 0, 1) * .8 * v)
    if te >= .3: por(im, CF, PX - 15, sola - 14)
    por(im, (p, PE[1]), 0, y - 120)
    if .3 < te < 15:
        for k in range(4):
            L = (30 - k * 5) * rampa(te, .5 + k * .1, 1.4 + k * .1); L > 3 and tubo(im, [(PX - 10 + k * 7, sola - 3 + z) for z in np.arange(0, L, 3)], 4, '#7a0f22', '#d8203a', '#ff8a92')
        gotas(im, te, PX, sola + 22, CHAO + 8, .7, 5)
    impacto(im, te, .28, PX, CHAO - 14, 52, 13); return im
FYP, FXP = np.mgrid[0:FH + 120, 0:FW]


CAM_FORA = [(-4, (150, 330, 1.9)), (-2.8, (150, 320, 1.7)), (-1.6, (150, 250, 1.0)), (.9, (150, 250, 1.0)), (1.6, (PX, 318, 1.8)), (2.4, (PX, 318, 2.4))]
ALVO = (PX, 314); BATE = (.3, 6); GRITO = (.34, 1.05, 'CREC!', 176, 160, '#e0202a'); MIRA = 60

# ------------------------------------------------------------ dentro (sola do pé virada para cima)
T = Tecido(231, casca=26, epi=68, derme=90, gord=70, fundo='musculo', suor=(20, 312), vaso=118, nervo=158); XC = 165; FIM = 452
PINC = pinca()


def _raio(im, e, t):
    if 10.3 < t < 12.3:                                                      # raio-X varrendo: o vidro acende
        y0 = float(chaves(t, [(10.3, 100), (11.1, 600), (12.0, 600), (12.3, 100)])); m = YY < y0; g = im[m].mean(1) * .45; im[m] = np.stack([g * .5, g * .8, g * 1.25 + 24], 1).clip(0, 255).astype(np.uint8); s = CD[1]; x, y = int(XC - 48), int(e['tip'] - 218); b = np.zeros((H, W), bool); b[max(0, y):y + 220, x:x + 96] = s[max(0, -y):]; b &= m; im[b] = cor('#eafcff'); d = (cv2.dilate(b.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~b & m; im[d] = cor('#5ad0ff'); im[np.abs(YY - y0) < 2] = cor('#9ff0ff')


def depois(im, t, e):
    if 6.7 < t < 9.4: y = float(chaves(t, [(6.7, -340), (7.2, -30), (7.6, 10), (7.9, -10), (8.3, 10), (8.8, -6), (9.4, -360)])); por(im, PINC, XC - 60 + 12 * sen(t * 9), e['tip'] - 220 - 290 + y)
    lascas(im, t, 7.6, 24, XC, 300, ('#a4f0d4', '#e2354a', '#ffffff'), .8, .7, larg=20, seed=4); lascas(im, t, 8.3, 24, XC, 320, ('#a4f0d4', '#e2354a', '#ffffff'), .8, .7, larg=20, seed=6); _raio(im, e, t)
    if 12.4 < t < 13.95: y = float(chaves(t, [(12.4, -330), (12.8, 0), (13.0, 0), (13.8, -470)])); por(im, PINC, XC - 60, 452 - 220 - 284 + y)
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.98, 284), (4.12, 330), (4.7, 392), (7.5, 392), (7.65, 416), (8.2, 416), (8.35, 440), (8.8, 446), (13.0, 446), (13.8, -30)], FIM, larg=30, boca=1.4, bico=100, obj=CD, pega=(48, 218), some=13.85, estica=42, nivel=[(5.0, 440), (6.4, 280), (7.4, 248), (9, 242)], jorro=[(5.6, 0), (6.8, 26), (8.4, 54), (10.0, 44), (13.0, 30), (13.5, 0)],
           fecha=[(13.6, 1), (14.8, .7), (18, .7)], depois=depois, incha=10, dor_=(4.1, 10.2)); mundo = F.mundo
CAM = camera_ferida(FIM, 1.2)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (6.8, '>>', 'SEGUNDOS'), (9.6, '>', 'CÂMERA LENTA'), (12.3, '>', 'RAIO-X'), (14.2, '>', 'NO POSTO')] + RELOGIO_CURA
ETIQ = [(2.96, 3.9, 'SOLA DO PÉ', 'A PELE MAIS GROSSA', 20, 404, em(110, 14)), (4.5, 5.7, 'VIDRO', 'CORTA DOS DOIS LADOS', 20, 84, (186, 300)), (5.8, 6.8, 'SANGUE', 'TENTA LAVAR O FURO', 20, 84, (138, 290)), (10.6, 12.1, 'O VIDRO BRILHA', 'AGORA DÁ PRA VER', 20, 404, (165, 340)), (12.5, 13.4, 'MÉDICO', 'TIRA INTEIRO', 20, 404, lambda e, t: (165, max(250, e['tip'] - 60)))] + cura_etiq(FIM, ('PÉ FECHADO', 'E SEMPRE DE CHINELO'))
AVISO = (7.3, 9.4, 'NÃO CAVOUQUE!'); CLARAO = [4.05]; TREME = [(4.05, 4.8, 4), (7.6, 9.0, 3)]
MUSICA = dict(seed=123, tom=1, bpm=128)
SONS = [(0, 'cai', .8, .28), (.3, 'crac', 1.1), (.34, 'metal', .5), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (3.6, 'estica', .9, .4), (4.05, 'crac', 1), (4.1, 'rasga', 1, .5), (5.4, 'bolhas', .9, 1.5), (7.2, 'swish', .9), (7.6, 'crava', 1), (7.7, 'erro', 1), (8.3, 'crava', 1), (10.3, 'zum', 1, .9), (11.1, 'tique', .8, .8), (13.0, 'estica', .8, .5), (13.7, 'sobe', .8)] + CURA_SOM[1:] + [(28.0, 'tique', .5, .8)]
