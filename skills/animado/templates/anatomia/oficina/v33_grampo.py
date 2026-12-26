"""#33 Grampo no dedo: as duas pernas entram e ficam presas. Virada: NÃO PUXE TORTO! Certo: lavar, tirar reto com pinça limpa, ver a vacina."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Grampo no Dedo', 'GRAMPO', 'DIAS DEPOIS'
rng = np.random.default_rng(330)
BX, BY = 122, 326


def _escritorio():
    im = parede('#a8d8d0', '#98ccc4', 300, None, rng, 34); quadro_p(im, 28, 54, 76, 56, '#ffe0a0', '#f0905a'); ret(im, 190, 40, 84, 100, '#ffffff', None, '#8a94b4'); ret(im, 190, 40, 84, 20, '#e8404a')
    for a in range(6):
        for b in range(4): ret(im, 197 + a * 12, 68 + b * 16, 8, 10, '#ffd84a' if (a + b * 6) == 15 else '#dce4f2')
    mesa(im, 392, rng); ret(im, 214, 322, 40, 72, '#3d63c0', '#5f8ae0', '#1c2f6b')
    for x, c in ((220, '#ffd84a'), (232, '#e8404a'), (244, '#3f9a40')): tubo(im, [(x, 324), (x + (x - 232) * .4, 270)], 7, ESC, c, None); pol(im, [(x + (x - 232) * .4 - 4, 270), (x + (x - 232) * .4 + 4, 270), (x + (x - 232) * .5, 256)], '#ffe0b0', ESC, 1)
    for k, c in enumerate(('#ffffff', '#eef2fa', '#ffffff')): ret(im, 150 + k * 6, 440 - k * 7, 120, 9, c, None, '#a8b0c8')
    return im
BG = _escritorio(); MAO = dedao('clara')


def _gramp(ab):
    """grampeador de lado, boca na esquerda; o grampo sai em (26, 122)."""
    im, al = vazio(220, 140); t = ['#6a0a14', '#a81a28', '#e03a42', '#ff7a72', '#ffc0b0']
    pol(im, [(16, 104), (210, 104), (210, 116), (16, 116)], '#aeb9cf', ESC); pol(im, [(16, 104), (36, 104), (36, 122), (16, 122)], '#dfe8f6', ESC); al |= im.any(2)
    s = np.zeros_like(im), np.zeros_like(al); forma(s[0], s[1], [(8, 100), (10, 72), (40, 60), (150, 58), (212, 72), (214, 102), (120, 104)], t, '#2e0408', 26); lin(s[0], (40, 72), (150, 68), '#ffd0c0', 3); por(im, girar(s, ab, 206, 96), 0, 0); al |= girar(s, ab, 206, 96)[1]; return im, al
G1, G2 = _gramp(-9), _gramp(0)
def pinta(m, al, te):
    if te > .3: tubo(m, [(BX - 13, BY + 3), (BX + 13, BY + 3)], 4, ESC, '#dfe8f6', '#ffffff'); [tubo(m, [(BX + s * 13, BY + 3), (BX + s * 13, BY + 9)], 4, ESC, '#aeb9cf', None) for s in (-1, 1)]
cena = cena_obj(BG, MAO, (BX, BY + 8), lambda te: G2 if .22 < te < .7 else G1, (26, 122), [(-4, (BX, -120)), (-2, (BX, -120)), (-.9, (BX, 270)), (0, (BX, 292)), (.3, (BX, 326)), (.6, (BX, 326)), (1.4, (BX + 60, -140))], dict(r=3, desce=40, halo=36, n=2, furos=((-13, 0), (13, 0))), chao=(90, 414, 130), pinta=pinta, goteja=(BX, 392, 410, 1.1, 3))
CAM_FORA = cam_braco(BX, BY, 2.5); ALVO = (BX, BY + 8); BATE = (.3, 5); GRITO = (.34, 1.05, 'CLAC!', 20, 196, '#e0202a')

# ------------------------------------------------------------ dentro
T = Tecido(331, casca=16, epi=58, derme=108, gord=80, fundo='musculo', suor=(20, 312), vaso=126, nervo=160); XS = (106, 224); FIM = 372
def _grampo():
    """grampo inteiro: pontas em (30, 150) e (148, 150)."""
    im, al = vazio(178, 156); tubo(im, [(30, 142), (30, 16), (148, 16), (148, 142)], 13, ESC, '#aeb9cf', None); lin(im, (30, 13), (148, 13), '#ffffff', 3); [lin(im, (x - 3, 20), (x - 3, 138), '#eef4ff', 3) for x in (30, 148)]; [pol(im, [(x - 7, 138), (x + 7, 138), (x + 5, 155)], '#dfe8f6', ESC, 1) for x in (30, 148)]; return pronto(im, al)
GR = tuple(np.pad(a, ((90, 40), (70, 70)) + ((0, 0),) * (a.ndim - 2)) for a in _grampo()); GS = sujar(GR, 120, 246, .55); BACT = [(4.5 + k * .1, XS[k % 2]) for k in range(10)]


def frente(im, t, e):
    if t > 12.7: return
    g = float(chaves(t, [(7.6, 0), (8.1, 17), (8.5, 8), (8.9, 21), (9.5, 0)])); s = GR if t < 4.1 else GS; y = e['tip'] - 155
    por(im, girar(s, g, 100, 210) if abs(g) > .5 else s, 6, y - 90)
    if t < 5.6: b = y + 6 - 300 * rampa(t, 4.9, 5.6); ret(im, 60, max(0, b - 130), 210, min(130, b), '#aeb9cf', None, '#1c2236'); ret(im, 60, b - 12, 210, 5, '#ffffff')
    if 7.2 < t < 9.8: por(im, DD, 224 - 100, y + 12 - 316 - 40 * sen(math.radians(g)) * 2 + float(chaves(t, [(7.2, -320), (7.6, 0), (9.3, 0), (9.8, -330)])))
    if 11.3 < t: por(im, PINCA, 165 - 60, y + 22 - 296 + float(chaves(t, [(11.3, -330), (11.8, 0), (12.7, 0)])))


def depois(im, t, e):
    for k, (t0, x) in enumerate(BACT): ator(im, t, BAC, [(t0, (x, 262)), (t0 + 1.4, (x + 22 * (-1) ** (k // 2), 290 + (k * 17) % 60)), (10.6, (x + 18 * (-1) ** (k // 2), 286 + (k * 17) % 60)), (11.2 + k * .04, (x + 60, 160))], 8, k)
    espuma(im, t, 9.7, 11.4, e['topo']); curativo(im, e['topo'], t, 13.0, 16.2, 40, 290)
    for t0, s in ((7.9, 4), (8.7, 5)): lascas(im, t, t0, 30, 224, 270, VERM, 1, .7, larg=16, seed=s)
DD = dedo('clara')
F = Ferida(T, [(2.95, 40), (3.5, 236), (3.95, 268), (4.1, 320), (4.4, FIM - 6), (11.9, FIM - 6), (12.7, -80)], FIM, xs=XS, larg=9, boca=1.5, bico=50, estica=30, nivel=[(4.6, FIM), (7.8, 300), (8.8, 252), (12.6, 246)], incha=10, frente=frente, depois=depois, dor_=(4.1, 9.8), neu=8); mundo = F.mundo
CAM = camera_ferida(FIM, 1.15)
RELOGIO = [(5.2, '>', 'CÂMERA LENTA'), (7.2, '>>', 'SEGUNDOS'), (9.6, '>', 'CÂMERA LENTA'), (11.4, '>', 'ÁGUA E SABÃO'), (13.2, '>', 'PUXE RETO')] + RELOGIO_CURA[:1] + [(18.6, '>>', 'DIA 2'), (21.2, '>>', 'DIA 5'), (99, '>>', 'DIA 10')]
ETIQ = [(2.96, 3.9, 'GRAMPO', 'DUAS PONTAS AFIADAS', 20, 404, lambda e, t: (106, e['tip'] - 24)), (4.4, 5.8, 'FICOU PRESO', 'A PELE AGARRA O METAL', 20, 84, (106, 320)), (5.9, 7.2, 'BACTÉRIAS', 'ENTRARAM DE CARONA', 20, 404, (128, 310)), (9.9, 11.2, 'LAVE BEM', 'ANTES DE MEXER', 20, 404, em(150, -10)), (11.8, 12.8, 'PINÇA LIMPA', 'OS DOIS LADOS JUNTOS', 20, 404, lambda e, t: (165, max(120, e['tip'] - 140)))] + cura_etiq(FIM, ('DEDO NOVO', 'NEM SINAL DO GRAMPO'), x=106)
AVISO = (7.6, 9.5, 'NÃO PUXE TORTO!'); CLARAO = [4.05]; TREME = [(4.05, 4.7, 4), (7.8, 9.2, 2)]
MUSICA = dict(seed=133, tom=2, bpm=128)
SONS = som_f('crac', 'crava', (4.1, 'metal', .8), (4.6, 'bacteria', .8), (7.7, 'estica', .9, .4), (7.9, 'rasga', .9, .4), (8.1, 'erro', 1), (8.7, 'rasga', .9, .4), (9.8, 'agua', 1, 1.5), (11.9, 'metal', .6), (12.2, 'sobe', .8), (13.2, 'toc', .7))
