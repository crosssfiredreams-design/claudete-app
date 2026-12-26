"""#66 Soco no saco sem luva: parte o osso do dedo mindinho (fratura do boxeador). Virada: NÃO DÊ OUTRO SOCO! Certo: gelo, raio-X, tala com o dedo vizinho."""
from treino import *

NOME, LESAO, DEPOIS = 'Soco Sem Luva', 'OSSO DA MÃO', 'SEMANAS DEPOIS'
rng = np.random.default_rng(661)


def _ring():
    im = fundo(['#1c1438', '#2c1c50', '#40286a', '#5a3a84'], 330); [pol(im, [(x, 0), (x + 30, 0), (x + 70 + k * 10, 330), (x - 60 + k * 10, 330)], '#4a3478') for k, x in enumerate((30, 190))]
    for _ in range(90): x, y = int(rng.integers(0, FW)), int(rng.integers(210, 300)); bol(im, x, y, 6, ('#2a1a48', '#3a2460', '#241640')[_ % 3]); bol(im, x, y - 3, 3, '#6a4a8a')
    for y, c in ((306, '#e8404a'), (342, '#ffffff'), (378, '#4a8af0')): ret(im, 0, y, FW, 7, c, '#ffffff', ESC)
    im[430:] = cor('#d8dcec'); salpico(im, 432, FH, ['#b8bcd4', '#eef0fa'], 500, rng); ret(im, 0, 422, FW, 10, '#4a8af0', '#a8d0ff', ESC); return im
BG = _ring()
def _saco():
    im, al = vazio(170, 520); carne(im, al, [(80, 116, 66, 80, 400, 66)], k=4, tons=['#4a0812', '#8a1424', '#c8243a', '#ec4a5a', '#ff9a9a'], borda='#200408'); [ret(im, 14, y, 132, 5, '#5a0a18') for y in (110, 400)]; ret(im, 14, 230, 132, 54, '#ffffff', None, None); im[230:284][~al[230:284]] = 0; cv2.putText(im, 'BOX', (18, 268), 0, 1., cor('#c8243a').tolist(), 3)
    for s in (-1, 1): tubo(im, [(80, 0), (80 + s * 44, 66)], 4, '#14161e', '#aeb9cf', '#ffffff')
    al |= im.any(2); al[230:284, :13] = False; al[230:284, 148:] = False; return im, al
SA = _saco(); PU = punho('clara', ['#0a4a7a', '#1a7ac0', '#4ab0f0', '#a8e0ff', '#04203a'], 300)[0]
def cena(te):
    im = BG.copy(); x = float(chaves(te, [(-4, -40), (-2.4, -40), (-1.2, -120), (-.5, -150), (0, -84), (.3, -26), (.42, -30), (1.0, -58), (15, -58)])); g = float(chaves(te, [(-4, 0), (.28, 0), (.42, 13), (.9, -5), (1.4, 5), (2.0, -2), (2.6, 0), (15, 0)])) if te > -1 else 2 * sen(te * 2) * rampa(-te, 1, 2)
    S = tuple(np.pad(a, ((0, 60), (60, 60)) + ((0, 0),) * (a.ndim - 2)) for a in SA); por(im, girar(S, g, 140, 0), 194 + 14 - 60 - (0), -30); s = [a.copy() for a in PU]; q = np.hypot((FX_ - 252) / 38., (FY_ - 336) / 34.)
    if te > .3:
        pintura(s[0], s[1] & (q < 1), '#ff2a3a', np.clip(1.3 - q, 0, 1) * .85 * rampa(te, .3, .8)); roxo(s[0], s[1], te, 246, 336, 30, 26); v = rampa(te, .3, .45); m = s[1] & (FX_ > 214) & (FY_ > 318); o = np.round(12 * v * np.clip((FX_ - 214) / 40., 0, 1)).astype(int); a, b = s[0].copy(), s[1].copy(); ys = np.clip(FY_ - o, 0, FH - 1); z = b[ys, FX_] & (FX_ > 214) & (FY_ > 318); s[0][z] = a[ys, FX_][z]; s[1] |= z
    if 0 < te < 15 and te > .9: osso_x(s[0], s[1], (170, 318), (276, 352), 8, 1, 2, 5, (228, 330))
    por(im, s, x + treme(te, 3), 0)
    if -.4 < te < .28: [lin(im, (x + 30 + (k * 29) % 60, 236 + k * 22), (x - 50 + (k * 29) % 60, 236 + k * 22), '#ffffff', 3) for k in range(7)]
    impacto(im, te, .28, 236, 306, 68, 16); return im
CAM_FORA = [(-4, (150, 300, 1.7)), (-2.8, (150, 300, 1.5)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (170, 318, 1.7)), (2.4, (176, 328, 2.4))]
ALVO = (176, 330); BATE = (.3, 11); GRITO = (.34, 1.05, 'POW!', 24, 170, '#ffe066'); MIRA = 66

# ------------------------------------------------------------ dentro: os quatro ossos compridos da mão, um por dedo
def _meta(y, r, h):
    im = np.zeros((H, W, 3), np.uint8); e, o = t_esponja(W, H, rng), t_osso(W, H, rng); M_ = np.zeros((H, W), bool)
    for caps in ([(-20, y, r + 4, 40, y, r - 1), (40, y, r - 1, 200, y, r - 2), (200, y, r - 2, 234, y, r + 5)], [(278, y, r + 3, 292, y, r - 1), (292, y, r - 1, 350, y, r - 2)]):
        m, l, d = volume(W, H, caps, 4); im[m] = o[m]; k = m & (d > r * .42); im[k] = e[k]; im[m & (np.abs(d - r * .42) < .8)] = cor('#a88a5c'); c = m & (d < 5) & ((XX > 236) & (XX < 262) | (XX < 284) & (XX > 262)); im[c] = cor('#c8ecff'); im[m & (d < 1.5)] = cor('#7a5238'); M_ |= m
    return im, M_
YS = (262, 318, 374, 432); PE_ = [_meta(y, r, 0) for y, r in zip(YS, (18, 19, 18, 16))]
def _tendao(B, s):
    for y in (290, 346, 403): tubo(B, [(x, y + 3 * sen(x / 26.)) for x in range(-6, W + 7, 5)], 8, '#8a7a90', '#e8e4f4', '#ffffff')
def couro(im, t, x):
    m = XX > x; im[m] = cor('#c8243a'); im[m & (XX < x + 5)] = cor('#ff9a9a'); im[m & (XX > x + 14) & (XX < x + 17) & (YY % 14 < 9)] = cor('#ffe0c0'); im[m & (XX > x + 26)] = cor('#8a1424'); im[m & (XX < x + 1.6)] = cor('#200408')
def depois(im, t, e):
    ps = [(3.0, 3.6, 4.3)] + [(a - .3, a, a + .32) for a in (8.25, 9.1)]
    for a, b, c in ps:
        if a < t < c: couro(im, t, 296 + 60 * (1 - rampa(t, a, b)) + 60 * rampa(t, b + .1, c)); b - .02 < t < b + .16 and [lin(im, (288, 250 + k * 40), (258 - 12 * (k % 2), 240 + k * 42), '#fff3b0', 4) for k in range(6)]
    gelo(im, e['topo'], t, 10.5, 12.0, 165, 90); esfria(im, e['topo'], rampa(t, 10.9, 11.4) * (1 - rampa(t, 11.8, 12.6)), t)
M = Membro(662, sup=200, inf=490, pecas=PE_, quebra=(3,), camadas=(22, 10, 8), nervo=None, vaso=None, desenha=_tendao, corte=-.5, A=20, passo=24, vao=10, xc=186, coag=(76, 52), depois=depois, gesso=('ortese', 12.2, 22.8, ('#2a2a3c', '#ffd84a', '#5a5a78')), volta=(11.6, 12.4), incha=18, bojo=14, lascas_=10); mundo = M.mundo
CAM = [(2.2, (180, 350, 1.1)), (3.0, (180, 350, 1.0)), (3.7, (184, 370, 1.1)), (4.5, (186, 420, 1.45)), (6.4, (186, 420, 1.4)), (7.4, (180, 340, 1.0)), (10.2, (180, 340, 1.0)), (12.4, (180, 350, 1.0)), (13.6, (184, 410, 1.45)), (20.4, (184, 410, 1.4)), (22.6, (180, 370, 1.1)), (24.4, (180, 350, 1.0)), (26.2, (180, 350, 1.0))]
RELOGIO = rel('GELO E TALA', 'SEMANA 1', 'SEMANA 2', 'SEMANA 4', 'SEMANA 6')
ETIQ = [(2.96, 3.6, 'SACO DE PANCADA', 'DURO E SEM LUVA', 20, 84, (292, 330)), (3.8, 5.2, 'METACARPO', 'O DO DEDO MINDINHO CEDE', 10, 84, lambda e, t: (186, e['yo'](186, 432))), (5.6, 7.4, 'A PONTA CAIU', 'O NÓ DO DEDO SOME', 20, 84, lambda e, t: (232, e['yo'](232, 432))), (10.8, 11.9, 'GELO NO PANO', 'E A MÃO PRO ALTO', 20, 404, em(130, 12))] + etq_cura(M, ('MÃO INTEIRA', 'LUVA E FAIXA, SEMPRE')); ETIQ[4] = (12.8, 13.9, 'TALA', 'PRENDE NO DEDO VIZINHO', 20, 84, lambda e, t: (150, e['base'][150] + 14))
AVISO = (8.1, 10.3, 'NÃO DÊ|OUTRO SOCO!'); CLARAO = [3.66]; TREME = [(3.62, 4.6, 9), (8.25, 8.7, 7), (9.1, 9.6, 7)]
MUSICA = dict(seed=166, tom=-2, bpm=128)
SONS = som_osso('impacto', (1.0, 'metal', .4), (3.0, 'swish', .8), (8.25, 'impacto', 1), (8.3, 'erro', 1), (9.1, 'impacto', 1), (9.12, 'crac', .8), (10.9, 'gelo', .9), (12.3, 'mola', .9), (12.8, 'toc', .8))
