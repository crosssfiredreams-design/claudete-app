"""#65 Leg press: o joelho trava reto, dobra ao contrário e o ligamento cruzado arrebenta. Virada: NÃO TRAVE O JOELHO! Certo: 192, hospital, cirurgia com enxerto."""
from treino import *

NOME, LESAO, DEPOIS = 'Leg Press Travado', 'LIGAMENTO', 'MESES DEPOIS'
rng = np.random.default_rng(651); BG = academia(rng, 380, ('#3a6a5a', '#346052'), '#2c3444', False)
D = np.array([.755, -.655]); N = np.array([.655, .755])                      # direção da perna e da plataforma


def cena(te):
    im = BG.copy(); ret(im, 0, 210, FW, 8, '#1c2236', '#5a6684'); b = float(chaves(te, [(-4, .25), (-3, .25), (-2.0, 1), (-.2, .06), (.1, 0), (15, 0)])) if te < .3 else 0.; k = float(chaves(te, [(.24, 0), (.36, 1.15), (.5, 1), (15, 1)])) if te > 0 else 0.; d = treme(te, 4)
    h = np.array([-34, 398.]); f = np.array([236, 164.]) - D * (66 * b + 34 * k); j = (h + f) / 2 + N * (-92 * b + 46 * k) + [d, 0]; pl = f + D * 30
    for s in (-1, 1): lin(im, pl + N * 60 * s + D * 10, pl + N * 60 * s + D * 170, '#7f8aa8', 9)
    z = pl + D * 44; anilha(im, z[0] + 26, z[1] - 6, 58, ('#2a5ac8', '#7aa8ff', '#122a6a'), '40'); anilha(im, z[0] + 4, z[1] + 30, 46)
    pol(im, [pl - N * 92, pl + N * 92, pl + N * 92 + D * 18, pl - N * 92 + D * 18], '#aeb9cf', ESC, 3); [lin(im, pl + N * a, pl + N * a + D * 16, '#5c6684', 2) for a in range(-80, 90, 14)]
    a = membro_f(im, [(*h, 66, *(j * .93 + h * .07), 40), (*j, 41, *(j * .55 + f * .45), 38), (*(j * .55 + f * .45), 37, *f, 23)], 'morena', 9)
    q = np.hypot((FX_ - j[0] + N[0] * 10) / 24., (FY_ - j[1] + N[1] * 10) / 24.); pintura(im, a & (q < 1), PELES['morena'][0][4], .5); s = np.zeros((FH, FW), bool); u = j * .28 + h * .72; carne(im, s, [(*h, 76, *u, 58)], k=6, tons=['#1c1c3a', '#30306a', '#4a4aa0', '#7a7ad8'], borda='#0a0a1c')
    m, l, _ = volume(FW, FH, [(*(f - D * 34), 29, *(f - D * 6), 28)], 4); pintar(im, m, l, ['#b8c4dc', '#dce4f2', '#ffffff'], [.35, .6], '#5a6684')
    s = np.zeros((FH, FW), bool); carne(im, s, [(*(f + N * 26 + D * 10), 22, *(f - N * 46 + D * 14), 15), (*(f + N * 6), 26, *(f + N * 22 + D * 8), 24)], k=5, tons=['#8a1a10', '#d83a20', '#ff6a40', '#ffa880'], borda='#3a0804'); lin(im, pl - D * 4 + N * 46, pl - D * 4 - N * 58, '#ffffff', 6)
    if te > .3: q = np.hypot((FX_ - j[0]) / 58., (FY_ - j[1]) / 52.); pintura(im, a & (q < 1), '#ff2a3a', np.clip(1.25 - q, 0, 1) * .7 * rampa(te, .3, .9))
    roxo(im, a, te, *j, 44, 40)
    if 0 < te < 15 and te > .9: osso_x(im, a, j + (h - j) * .42 , j + (f - j) * .55, 14, .4, 0, 0, j); bol(im, *(j - N * 34), 10, '#dff4ff')
    if -1.6 < te < .3: suor_f(im, te, [(j[0] - 20, j[1] - 46), (j[0] - 70, j[1] + 6)]); [seta(im, *(pl + D * 6 + N * a - D * (10 * abs(sen(te * 6)))), 'e', '#ffe04a', .7) for a in (-66,)]
    impacto(im, te, .28, *j, 70, 15); return im
CAM_FORA = [(-4, (130, 280, 1.6)), (-2.8, (130, 280, 1.4)), (-1.6, (150, 260, 1.0)), (.9, (150, 260, 1.0)), (1.6, (126, 304, 1.6)), (2.4, (118, 312, 2.1))]
ALVO = (118, 312); BATE = (.3, 11); GRITO = (.34, 1.05, 'CLOC!', 20, 150, '#ffe066'); MIRA = 72

# ------------------------------------------------------------ dentro: a junta do joelho aberta, com os ligamentos cruzados no meio
def _osso(caps, cart):
    """ponta de osso com cartilagem azulada na borda cart(x, y)."""
    im = np.zeros((H, W, 3), np.uint8); m, l, d = volume(W, H, caps, 10); e, o = t_esponja(W, H, rng), t_osso(W, H, rng); im[m] = e[m]; b = m & (d < 11); im[b] = o[b]; c = m & (d < 10) & cart; im[c] = cor('#a8dcf0'); im[c & (d < 5)] = cor('#e0f8ff'); im[m & (d < 1.6)] = cor('#5a4030'); return im, m
FEM = _osso([(-30, 336, 46, 60, 336, 44), (60, 336, 44, 104, 346, 62)], XX > 96); TIB = _osso([(236, 350, 58, 262, 350, 52), (262, 350, 52, 360, 350, 42)], XX < 200); PAT = _osso([(142, 246, 15, 178, 250, 14)], YY > 250)
def _junta(B, s):
    q = np.hypot((XX - 170) / 118., (YY - 344) / 122.); m = (q < 1) & (YY > s.m0 - 2) & (YY < s.m1 + 2); B[m] = cor('#e8b85a'); B[m & (q < .93)] = cor('#f0cf7a'); B[m & (q < .93) & ((XX * 3 + YY * 5) % 23 < 3)] = cor('#fff0b8'); B[m & (q > .97)] = cor('#8a5426')
    tubo(B, [(20, 262), (90, 244), (150, 236), (190, 244), (250, 290), (330, 312)], 13, '#8a7a90', '#e8e4f4', '#ffffff')
LA, LB = (150, 306), (196, 372)
def lig(im, a, b, solto, c1, c2, borda, seed, esp=15):
    """ligamento de fibras entre a e b; solto = 0 inteiro .. 1 arrebentado."""
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / max(1., np.hypot(*(b - a))); n = np.array([-u[1], u[0]]); L = np.hypot(*(b - a))
    if solto < .02:
        lin(im, a, b, borda, esp + 4); lin(im, a, b, c1, esp); [lin(im, a + n * k, b + n * k, c2, 2) for k in (-esp * .3, 0, esp * .3)]; return
    for p, s in ((a, 1), (b, -1)):
        c = L * (.5 - .2 * solto); lin(im, p, p + u * s * c, borda, esp + 4); lin(im, p, p + u * s * c, c1, esp)
        for k in range(5): o = n * (k - 2) * esp * .24; q = p + u * s * c * .8 + o; z = [q, q + u * s * 10 + o * .8, q + u * s * (16 + 5 * (k % 2)) + o * 1.9 + n * 4 * sen(k * 2 + seed)]; tubo(im, z, 3, borda, c2, None)
CEL = monte(rng, 60, 280, 236, 470, 7.8, 6.4)
def depois(im, t, e):
    O = lambda p: (p[0], p[1] + e['off'][int(p[0])]); q = np.hypot((XX - 170) / 104., (YY - 344 - e['A']) / 108.) + (NG_ - .5) * .5; g = float(chaves(t, [(3.7, 0), (5.4, .55), (8, .8), (10.4, .84), (12.2, .7), (13.6, 0)]))
    livre = ~e['ossos']
    if g > .05: encher(im, t, (q < g) & livre, CEL, HEM, 1, 1, '#8a0c2a', '#4a0618')
    [pol(im, [O(p) for p in z], '#5aa8c8', '#1c4a6a', 2) for z in (((150, 280), (206, 278), (206, 300), (186, 296)), ((150, 416), (206, 418), (206, 398), (188, 402)))]   # meniscos
    lig(im, O((136, 392)), O((204, 398)), 0, '#c8b8d8', '#f0e8ff', '#5a4a70', 1, 13); st = rampa(t, 3.6, 3.72)
    if t < 12.4: r = rampa(t, 11.8, 12.4); a, b = O(LA), O(LB); r < 1 and lig(im, a, b, st, '#ffb8c0' if st else '#e8dcf4', '#ffffff' if not st else '#ffe0e4', '#6a3a50', 2, max(3, int(15 * (1 - r))))
    if t > 12.4:                                                             # enxerto novo passando pelo túnel
        u = rampa(t, 12.4, 13.8); a, b = np.array(O(LA), float), np.array(O(LB), float); v = (b - a) / np.hypot(*(b - a)); c = rampa(t, 16, 23); cc = lambda x, y: '#%02x%02x%02x' % tuple(int(i) for i in cor(x) * (1 - c) + cor(y) * c)
        i0, i1 = a - v * 44, b + v * 46; lig(im, i0, i0 + (i1 - i0) * u, 0, cc('#f0c050', '#e8dcf4'), cc('#ffe8a0', '#ffffff'), cc('#7a5010', '#6a5a80'), 3, 14)
        for p, w in ((a - v * 24, 14.0), (b + v * 26, 14.3)):
            f = rampa(t, w, w + .4)
            if f > 0: lin(im, p - v * 11 * f, p + v * 11 * f, '#1c2236', 13); lin(im, p - v * 10 * f, p + v * 10 * f, '#aeb9cf', 9); [lin(im, p + v * k - np.array([-v[1], v[0]]) * 4, p + v * (k + 2) + np.array([-v[1], v[0]]) * 4, '#5c6684', 1) for k in range(-8, 9, 4)]
    pt = e['off'][160]; im2, m2 = PAT; oy = int(pt - 4 * rampa(t, 4.4, 7) * (1 - rampa(t, 12, 16)) * 3); ys = np.clip(YY - oy, 0, H - 1); m = m2[ys, XX]; im[m] = im2[ys, XX][m]
    lascas(im, t, 3.66, 46, 172, 340 + e['A'], ('#ffe0e4', '#e2354a', '#ffffff'), 1.1, .9, larg=26); 3.7 < t < 10.4 and dor_luz(im, t, 3.7, 10.4, 172, 338 + e['A'], 40, 10)
    if 3.0 < t < 3.66 or 7.8 < t < 10.1: w = 10 * abs(sen(t * 6)); seta(im, 70 + w, 132 if t > 5 else 336, 'd', '#ff5a4a' if t > 5 else '#ffe04a', 1.); seta(im, 262 - w, 132 if t > 5 else 350, 'e', '#ff5a4a' if t > 5 else '#ffe04a', 1.)
    for k in range(4): ator(im, t, MAC, [(13.0 + k * .12, (60 + k * 70, 470)), (14.2, (120 + k * 34, 300 + (k % 2) * 90)), (15.6, (130 + k * 28, 330)), (16.6, (60 + k * 70, 470))], 6, k)
    for k in range(7): u = k / 6.; x, y = LA[0] + (LB[0] - LA[0]) * u, LA[1] + (LB[1] - LA[1]) * u; ator(im, t, FIBR, [(16.4 + k * .12, (60 + k * 36, 470)), (17.8 + k * .1, (x + 12 * (-1) ** k, y)), (22.2, (x + 6 * (-1) ** k, y - 4)), (23.4, (60 + k * 36, 470))], 3, k)
    apoio(im, t, e, 'ortese', 10.7, 19.6, ('#2a2a3c', '#5a5a78', '#e8404a'))
NG_ = ruido(W, H, 11, 11, np.random.default_rng(6))
def antes(im, t, e):
    o = np.round(e['off']).astype(int); ys = np.clip(YY - o, 0, H - 1); e['ossos'] = FEM[1][ys, XX] | TIB[1][ys, XX]
F = np.zeros((H, W, 3), np.uint8); F[FEM[1]] = FEM[0][FEM[1]]; F[TIB[1]] = TIB[0][TIB[1]]; J = FEM[1] | TIB[1]; J2 = J.copy(); J2[340:342, 165] = True; F[340:342, 165] = cor('#f0cf7a')
M = Membro(652, sup=190, inf=512, pecas=[(F, J2)], camadas=(22, 14, 10), nervo=486, vaso=462, desenha=_junta, A=64, passo=0, vao=0, inteiro=True, antes=antes, depois=depois, incha=22, esp_vaso=15, mexe=.8, cy=340, dobra=[(3.1, 0), (3.6, .55), (3.74, 1.12), (4.3, .95), (7.6, .3), (8.0, .5), (9.8, .5), (10.4, 0)]); mundo = M.mundo
CAM = [(a, (165, b[1], b[2])) for a, b in CAM_M]; RELOGIO = [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', 'MINUTOS'), (10.3, '>', 'O ERRO'), (12.2, '>', 'JOELHO FIRME'), (15.0, '>', 'CIRURGIA'), (17.4, '>>', 'SEMANA 2'), (20.4, '>>', 'MÊS 3'), (22.6, '>>', 'MÊS 6'), (99, '>>', 'MÊS 9')]
ETIQ = [(2.96, 3.6, 'LIGAMENTO CRUZADO', 'O CINTO DO JOELHO', 10, 404, lambda e, t: (173, 339 + e['A'])), (3.8, 5.3, 'ARREBENTOU', 'JOELHO DOBROU AO CONTRÁRIO', 10, 84, lambda e, t: (173, 339 + e['A'])), (5.7, 7.5, 'ARTÉRIA', 'ESTICADA: É EMERGÊNCIA', 20, 404, lambda e, t: (190, e['y'](190, 462))), (10.9, 12.1, 'IMOBILIZADOR', 'E DIRETO PRO HOSPITAL', 20, 404, lambda e, t: (130, e['topo'][130] - 16)), (12.9, 15.0, 'ENXERTO', 'TENDÃO VIRA LIGAMENTO', 20, 84, (164, 326)), (15.4, 17.2, 'PARAFUSOS', 'SEGURAM ATÉ PEGAR', 20, 84, (212, 396)), (17.9, 20.0, 'FIBROBLASTOS', 'TECEM FIBRA NOVA', 20, 84, (184, 356)), (20.8, 22.8, 'FISIOTERAPIA', 'DEIXA A FIBRA FORTE', 20, 84, (173, 339)), (24.0, 25.85, 'JOELHO FIRME', 'NUNCA ESTIQUE ATÉ O FIM', 10, 404, (173, 339))]
AVISO = (8.1, 10.2, 'NÃO TRAVE|O JOELHO!'); CLARAO = [3.66]; TREME = [(3.64, 4.8, 9), (8.2, 9.6, 3)]
MUSICA = dict(seed=165, tom=0, bpm=112)
SONS = [(0, 'swish', .7, .3), (.3, 'crac', 1.1), (.31, 'impacto', 1), (.5, 'ai', 1), (3.0, 'estica', 1, .6), (3.66, 'rasga', 1.2), (3.68, 'crac', .8), (4.2, 'bolhas', 1, 2.4), (8.0, 'estica', .8, 1.2), (8.2, 'erro', 1), (10.8, 'mola', .9), (11.4, 'toc', .8), (12.5, 'swish', .9, .8), (14.0, 'broca', .6, .4), (14.4, 'broca', .6, .4), (15.0, 'nhac', .9), (16.6, 'cresce', 1, 2.4), (19.6, 'swish', .6), (20.8, 'tique', .9, 1.6), (22.8, 'sobe', .9), (24.0, 'pronto', 1), (27.6, 'metal', .5), (29.2, 'estica', .8, .6)]
