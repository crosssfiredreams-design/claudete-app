"""#60 Limão na pele + sol: o suco vira bomba com raio UV (fitofotodermatose). Virada: NÃO VÁ PRO SOL! Certo: lavar com água e sabão, cobrir; bolha grande = médico; mancha some em semanas ou meses."""
from lote3 import *

NOME, LESAO, DEPOIS = 'Limão na Pele', 'QUEIMADURA', 'MESES DEPOIS'
rng = np.random.default_rng(600); BRACO, TOPO = punho('clara', None, 376); BX = 118; BY = int(TOPO[BX]); NF = ruido(FW, FH, 5, 5, rng)


def _pisc():
    im = fundo(['#4ab8f0', '#78ccf4', '#a8e0f8', '#d4f2fc'], 250); nuvem(im, 40, 70, 13); ret(im, 0, 250, FW, 74, '#1aa0d0', '#e8faff'); [lin(im, (int(rng.integers(0, FW)),) * 1 + (int(rng.integers(256, 320)),), (0, 0), '#1aa0d0', 1) for _ in range(0)]
    for k in range(34): x, y = int(rng.integers(0, FW)), int(rng.integers(258, 318)); lin(im, (x, y), (x + 12, y), ('#6ad8f0', '#0f80b0')[k % 2])
    im[322:] = cor('#f4e8d4'); ret(im, 0, 320, FW, 6, '#ffffff', None, '#b8a888'); [lin(im, (x, 326), (150 + (x - 150) * 1.5, FH), '#d8c8a8', 2) for x in range(-60, 380, 44)]; lin(im, (0, 400), (FW, 400), '#d8c8a8', 2); return im
BG = _pisc()
def sol(im, x, y, te):
    for k in range(12): g = k * pi / 6 + te * .5; r = 42 + 4 * sen(te * 6 + k); pol(im, [(x + r * cos(g - .13), y + r * sen(g - .13)), (x + (r + 18) * cos(g), y + (r + 18) * sen(g)), (x + r * cos(g + .13), y + r * sen(g + .13))], '#ff9a1a')
    [bol(im, x, y, r, c) for r, c in ((37, '#c85a08'), (35, '#ffb81a'), (28, '#ffd84a'))]; [(elp(im, x + s * 12, y - 2, 4, 6, '#3a1c08'), lin(im, (x + s * 19, y - 14), (x + s * 6, y - 8), '#3a1c08', 4)) for s in (-1, 1)]; elp(im, x, y + 13, 9, 6, '#3a1c08')
def _lim(ap):
    """meio limão espremido, corte para baixo; pinga em (60, 96)."""
    im, al = vazio(120, 110); a = 6 * ap; elp(im, 60, 50, 50 - a, 42 + a * .4, '#1c4a0c'); elp(im, 60, 50, 47 - a, 39 + a * .4, '#4aa028'); elp(im, 46, 34, 16, 9, '#a8e870', -30); elp(im, 60, 70, 48 - a, 20, '#1c4a0c'); elp(im, 60, 70, 45 - a, 18, '#e8f8b0'); elp(im, 60, 70, 39 - a, 15, '#b8e04a'); [lin(im, (60, 70), (60 + (38 - a) * cos(g), 70 + 14 * sen(g)), '#f4ffd0', 2) for g in np.arange(0, 6.2, .7)]; bol(im, 60, 70, 3, '#f4ffd0'); return pronto(im, al)
LI = [_lim(0), _lim(1)]
def pinta(m, al, te):
    q = np.hypot((FX_ - BX) / 46., (FY_ - BY - 24) / 22.) + (NF - .5) * .7
    if te > .3:
        v = rampa(te, .32, .7); n = m.copy(); f = 1 - rampa(te, .8, 1.4); f > .1 and pintura(m, al & (q < 1.0 * v), '#d8f060', .6 * f); w = rampa(te, .9, 1.9); pintura(m, al & (q < 1.15 * w), '#e8303a', .7)
        for x, y, r in ((-20, 16, 9), (4, 26, 12), (24, 18, 8), (-6, 38, 6)): r = int(r * rampa(te, 1.1, 2.0)); r > 2 and (bol(m, BX + x, BY + y, r, '#a83028'), bol(m, BX + x, BY + y, r - 1, '#ffd89a'), bol(m, BX + x - r * .3, BY + y - r * .3, max(1, r // 3), '#ffffff'))
    elif -4.1 < te < -2.2: pintura(m, al & (q < 1), '#8a5030', .6 * (1 - rampa(te, -3.6, -2.4)))
def cena0(te):
    im = BG.copy(); sombra(im, 120, 478, 150, 9); sol(im, 226, 84, te); m = BRACO[0].copy(); pinta(m, BRACO[1], te); por(im, (m, BRACO[1]), 0, treme(te, 2))
    x = float(chaves(te, [(-4, -140), (-2.2, -140), (-1.2, BX - 4), (.5, BX - 4), (1.2, -140)])); s = LI[1 if -.5 < te < .4 else 0]; x > -110 and por(im, s, x - 56, 150)
    if -.55 < te < .5:
        for k in range(7): u = ((te + .55) * 2.2 - k * .16); 0 < u < 1 and (elp(im, BX + (k * 17) % 34 - 17, mistura(244, BY + 6, u * u), 5, 8, '#5a8a14'), elp(im, BX + (k * 17) % 34 - 17, mistura(244, BY + 6, u * u), 3, 6, '#d8f060'))
        elp(im, BX, 262, 7, 11, '#5a8a14'); elp(im, BX, 262, 5, 9, '#d8f060'); bol(im, BX - 2, 259, 2, '#ffffff')
    if .3 < te < 2.3:
        for k in range(3): u = (te * 1.5 + k * .37) % 1; x0, y0 = 206 - 70 * u + k * 12, 128 + (BY - 150) * u; [tubo(im, [(x0 - z * .42 + 4 * sen(z / 5.), y0 + z) for z in range(0, 32, 3)], 6, '#4a0a8a', '#b04aff', '#f0d0ff')]
        lascas(im, te, .3, 24, BX, BY + 4, ('#d8f060', '#a8d83a', '#ffffff'), .6, .6, larg=16)
    impacto(im, te, .28, BX, BY + 8, 54, 13); return im
cena = cena0; CAM_FORA = cam_braco(BX, BY + 8, 2.2); ALVO = (BX, BY + 24); BATE = (.3, 3); GRITO = (.34, 1.05, 'SPLASH!', 20, 296, '#ffffff'); MIRA = 72

# ------------------------------------------------------------ dentro
T = Tecido(601, casca=15, epi=70, derme=108, gord=80, fundo='musculo', suor=(18, 314), vaso=136, nervo=170); XC = 165
MOL = [(rng.uniform(64, 266), rng.uniform(0, 1), rng.uniform(254, 304)) for _ in range(40)]; MEL = [(int(rng.integers(50, 280)), rng.uniform(256, 300), rng.uniform(0, 1)) for k in range(130)]; MORTA = [(74 + (k * 43) % 184, 258 + (k * 29) % 42, rng.uniform(0, 1)) for k in range(30)]
def raio(im, x, y): tubo(im, [(x + 5 * sen((z + y) / 6.), y - 44 + z) for z in range(0, 36, 3)], 6, '#4a0a8a', '#b04aff', '#f4d8ff'); pol(im, [(x - 8, y - 11), (x + 8, y - 11), (x, y + 3)], '#b04aff')
def mundo(t):
    bo = rampa(t, 10.2, 11.4) * (1 - rampa(t, 15.6, 17.4)); perf = np.clip(1 - ((X - XC) / 88.) ** 2, 0, 1) ** .7; alt = 44 * bo * perf; inch = 8 * rampa(t, 7, 9) * (1 - rampa(t, 14, 18)) * np.exp(-((X - XC) / 120.) ** 2); C_ = T.sup + 40
    topo = T.sup - inch - alt; M = Mapa(T.im, [T.sup, C_, (C_, C_), T.epi, T.gord, 600], [topo, C_ - inch - alt, C_ - inch, T.epi - inch * .6, T.gord, 600]) if False else Mapa(T.im, [T.sup, C_, C_, T.epi, T.gord, 600], [topo, C_ - inch - alt, C_ - inch, T.epi - inch * .6, T.gord, 600]); im = M.im
    if bo > .02: m = (YY >= C_ - inch - alt) & (YY < C_ - inch) & (alt > .5)[None]; im[m] = cor('#ffe49a'); im[m & (YY < C_ - inch - alt + 3)] = cor('#fff6d0'); im[m & (YY > C_ - inch - 3)] = cor('#e0a850'); [bol(im, XC + (k * 31) % 130 - 65, C_[XC] - inch[XC] - 6 - (k * 13) % 26 * bo, 2, '#ffffff', 1) for k in range(12) if bo > .8]
    corrente(im, t, M, T.vy, vel=50); dor(im, t, 8, 12.6, M, T.ny, XC); v = rampa(t, 7.8, 10) * (1 - rampa(t, 13, 19)); pintura(im, YY > topo, '#ff2030', np.clip(1.2 - np.hypot((XX - XC) / 130., (YY - 290) / 120.), 0, 1) * .6 * v)
    if 3.2 < t < 13.8:                                                       # filme de suco
        e_ = 11 * rampa(t, 3.6, 4.2) * (1 - rampa(t, 12.8, 13.6)) * (np.abs(X - XC) < 112) * (1 + .2 * np.sin(X / 9. + t * 2)); m = (YY < topo + 1) & (YY > topo - e_); im[m] = cor('#c8e84a'); im[m & (YY < topo - e_ + 2)] = cor('#f8ffd0')
        if t < 4.2: u = rampa(t, 3.0, 3.7); [(elp(im, XC + k * 50, mistura(20, topo[XC] - 6, u ** 2), 15, 21, '#5a8a14'), elp(im, XC + k * 50, mistura(20, topo[XC] - 6, u ** 2), 12, 18, '#d8f060'), elp(im, XC - 4 + k * 50, mistura(14, topo[XC] - 12, u ** 2), 4, 6, '#ffffff')) for k in (-1, 0, 1) if t < 3.72]
    for x, f, y in MOL:                                                      # furocumarina: molécula adormecida que acorda no sol
        a = rampa(t, 4.2 + f, 5.4 + f); s = rampa(t, 11.8 + f, 12.6 + f); ac = t > 8.0 + f * 1.4
        if a > 0 and s < 1 and not (ac and t > 9.6 + f): y1 = mistura(topo[int(x)] - 5, M.y(x, y), a) - 120 * s; r = 6 if not ac else 8 + 3 * sen(t * 30 + f * 9); pol(im, [(x + r * cos(g), y1 + r * sen(g)) for g in np.arange(0, 6.2, pi / 3)], '#ffe04a' if ac else '#7ac83a', '#a83a04' if ac else '#1c4a0c', 2); ac and dor_luz(im, t, 0, 99, x, y1, 9, 5)
    for x, y, f in MORTA:
        a = rampa(t, 9.0 + f, 9.6 + f) * (1 - rampa(t, 16 + f * 2, 17 + f * 2)); y1 = M.y(x, y)
        if a > .3: bol(im, x, y1, 8, '#5a2a20'); bol(im, x, y1, 6, '#c8906a'); [lin(im, (x - 3, y1 - 3 * s), (x + 3, y1 + 3 * s), '#5a2a20') for s in (-1, 1)]
    if 7.7 < t < 10.6:
        sy = float(chaves(t, [(7.7, -80), (8.2, 84), (10.0, 84), (10.6, -80)])); sol(im, 262, sy, t)
        for k in range(12): u = ((t - 7.8) * 1.1 + k * .37) % 1; x = 60 + (k * 53) % 210; t > 8.1 and raio(im, x, mistura(70, topo[x] + 30, u))
    espuma(im, t, 12.5, 14.4, topo); gaze(im, topo, t, 14.5, 16.8, XC, 104, .0)
    for x, y, f in MEL:                                                      # melanina: a mancha escura
        a = rampa(t, 16.4 + f * 1.4, 17.6 + f * 1.4) * (1 - rampa(t, 21.6 + f * 2.4, 22.8 + f * 2.4))
        if a > .1: y1 = mistura(T.epi[x] - 6, y, a); bol(im, x, y1, 4, '#4a2008'); bol(im, x, y1 - 1, 2, '#a8683a')
    for k in range(6): x = 60 + k * 42; ator(im, t, MAC if k % 2 else FIBR, [(14.0 + k * .1, (x, T.vy(x))), (15.6, (x + 10, 300)), (18, (x - 14, 290)), (19.6, (x, T.vy(x)))], 5, k)
    return im, dict(topo=topo, M=M)


CAM = [(2.2, (165, 340, 1.2)), (3.0, (165, 260, 1.0)), (4.4, (165, 260, 1.15)), (6.4, (165, 280, 1.35)), (7.6, (165, 240, 1.0)), (10.6, (165, 250, 1.0)), (12.4, (165, 250, 1.05)), (15, (165, 270, 1.15)), (18, (165, 290, 1.35)), (21.6, (165, 290, 1.35)), (24.2, (165, 300, 1.05)), (26.2, (165, 340, 1.0))]
RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.6, '>>', 'MINUTOS'), (10.2, '>', 'NO SOL'), (12.6, '>>', '1 DIA DEPOIS'), (14.4, '>', 'ÁGUA E SABÃO'), (16.4, '>>', 'DIA 3'), (19.6, '>>', 'SEMANA 2'), (22.6, '>>', 'MÊS 1'), (99, '>>', 'MESES')]
ETIQ = [(3.0, 4.2, 'SUCO DE LIMÃO', 'PARECE INOFENSIVO', 20, 404, em(165, -6)), (4.6, 6.0, 'FUROCUMARINA', 'ENTRA NA PELE QUIETINHA', 20, 404, (170, 280)), (6.1, 7.6, 'ADORMECIDA', 'SÓ ACORDA COM O SOL', 20, 404, (130, 284)), (10.9, 12.8, 'BOLHA', 'QUEIMA DE DENTRO PRA FORA', 10, 404, em(165, 22)), (13.8, 15.6, 'BOLHA GRANDE?', 'NÃO FURE, VÁ AO MÉDICO', 10, 404, em(150, 10)), (17.4, 19.4, 'MANCHA ESCURA', 'A PELE SE DEFENDE', 20, 404, (150, 284)), (19.8, 21.8, 'PROTETOR SOLAR', 'PRA MANCHA NÃO ESCURECER', 10, 404, em(165, 4)), (24.0, 25.85, 'SUMIU!', 'CAIPIRINHA SÓ NA SOMBRA', 10, 404, em(165, 10))]
AVISO = (8.1, 10.3, 'NÃO VÁ PRO SOL!'); CLARAO = [8.6]; TREME = [(8.6, 10, 2)]
MUSICA = dict(seed=160, tom=3, bpm=112)
SONS = [(0, 'bolhas', .7, .3), (.3, 'plaq', 1), (.4, 'agua', .7, .5), (.9, 'chia', 1.1, 1), (1.2, 'ai', .9), (3.0, 'cai', .7, .6), (3.7, 'plaq', 1), (4.4, 'bolhas', .8, 1.2), (7.9, 'zum', .9, 1.4), (8.3, 'erro', 1), (8.7, 'choque', .8, .8), (9.0, 'chia', 1.1, 1.6), (10.0, 'cresce', .7, .8), (12.6, 'agua', 1, 1.8), (14.8, 'toc', .7), (15.4, 'nhac', .8), (16.2, 'swish', .6), (17.0, 'plaq', .8, 1.2), (20.0, 'tique', .5, 1.4), (23.2, 'sobe', .9), (24.0, 'pronto', 1), (28.8, 'swish', .6, .5)]
