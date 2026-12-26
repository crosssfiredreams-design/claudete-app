"""Peças comuns do #33 em diante: cenários, montagem da cena de fora, rosto, motor de pancada (Pancada) e atalhos de som e etiqueta."""
from ferida import *
from cenas import *

ESC, BRA = '#1c2236', (255, 255, 255)
def lin(im, a, b, c, e=2): cv2.line(im, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), cor(c).tolist(), e)
def bol(im, x, y, r, c, e=-1): cv2.circle(im, (int(x), int(y)), int(r), cor(c).tolist(), e)
def elp(im, x, y, a, b, c, g=0, e=-1): cv2.ellipse(im, (int(x), int(y)), (int(a), int(b)), g, 0, 360, cor(c).tolist(), e)
def pol(im, q, c, borda=None, e=2):
    q = np.round(np.array(q, float)).astype(np.int32); cv2.fillPoly(im, [q], cor(c).tolist())
    if borda: cv2.polylines(im, [q], True, cor(borda).tolist(), e)
def pronto(im, al): al |= im.any(2); return im, al
def espelho(s): return s[0][:, ::-1].copy(), s[1][:, ::-1].copy()
def sombra(im, x, y, a, b=9): s = ((FX_ - x) / a) ** 2 + ((FY_ - y) / b) ** 2 < 1; im[s] = (im[s] * .7).astype(np.uint8)


# ------------------------------------------------------------ cenários
def parede(c, c2, chao_y, piso, rng, listra=26):
    im = np.zeros((FH, FW, 3), np.uint8); im[:] = cor(c)
    for x in range(0, FW, listra): im[:, x:x + 3] = cor(c2)
    ret(im, 0, chao_y - 12, FW, 12, '#ffffff', None, '#a8a0b0'); im[chao_y:] = madeira(FW, FH - chao_y, rng, *piso) if piso else madeira(FW, FH - chao_y, rng); return im
def mesa(im, y, rng, cs=('#c98a50', '#dda468', '#b0733c'), veio='#8a5426'): im[y:] = madeira(FW, FH - y, rng, cs, veio); ret(im, 0, y - 4, FW, 5, '#ffe0b0', None, '#5a3214')
def quadro_p(im, x, y, w, h, ceu, m): ret(im, x - 5, y - 5, w + 10, h + 10, '#8a5426', '#c98a50', '#4a2810'); ret(im, x, y, w, h, ceu); [im.__setitem__((slice(int(y + h * .62 - 9 * sen(a / 9.)), y + h), a), cor(m)) for a in range(x, x + w)]
def praia(rng, areia=310):
    im = fundo(['#38b8f0', '#5cc8f4', '#8adcf8', '#c0f0fc'], 220); nuvem(im, 70, 60, 17); nuvem(im, 236, 90, 14); im[214:areia] = cor('#1a9ac8')
    for k in range(40): x, y = int(rng.integers(0, FW)), int(rng.integers(220, areia - 8)); cv2.line(im, (x, y), (x + 11, y), cor(('#5ad0ec', '#0f7aa8')[k % 2]).tolist(), 2)
    for x in range(FW): a = int(areia + 4 * sen(x / 11.)); im[a:a + 5, x] = 255; im[a + 5:, x] = cor('#f4d890')
    salpico(im, areia + 10, FH, ['#e0bc68', '#fff0c0', '#d0a850'], 900, rng); return im
def fundo_mar(rng, chao=420, cs=('#5ad8e8', '#38c0dc', '#22a4cc', '#1888b8'), areia=('#f0d890', '#d8b868', '#fff0b8', '#c8a050')):
    im = fundo(list(cs), chao)
    for k in range(5): x = 20 + k * 70; q = np.array([(x, 0), (x + 26, 0), (x - 30, chao), (x - 76, chao)], np.int32); a = im.copy(); cv2.fillPoly(a, [q], (235, 255, 250)); im[:] = cv2.addWeighted(a, .2, im, .8, 0)
    im[chao:] = cor(areia[0]); salpico(im, chao + 2, FH, areia[1:], 700, rng); return im
def peixe(im, x, y, s, c, r=15): pol(im, [(x + (r - 2) * s, y), (x + (r + 10) * s, y - 8), (x + (r + 10) * s, y + 8)], c); elp(im, x, y, r, r * .55, c); bol(im, x - r * .5 * s, y - 2, 2, '#1c1c2c')
def campo(rng, grama=300, ceu=('#6cc0f0', '#98d6f4', '#c8ecfa'), c=('#6cc058', '#4a9a40', '#9ce07a', '#3a8038'), arv=((176, 236, 20), (262, 226, 26))):
    im = fundo(list(ceu), grama - 40); nuvem(im, 70, 56, 17); nuvem(im, 240, 74, 14); morro(im, grama - 38, 12, 34, c[1], c[2], grama + 20, .7)
    for x, y, r in arv: arvore(im, x, y, r)
    im[grama:] = cor(c[0]); salpico(im, grama + 2, FH, c[1:], 900, rng); return im
def mata(rng, chao=330, terra=('#a8784a', '#8a5a30', '#c89a68', '#6a9a48')):
    im = fundo(['#6cc8a0', '#8ad8a8', '#b4e8b8', '#dcf6cc'], 280)
    for x, w, c in ((20, 22, '#5a9a70'), (150, 26, '#5a9a70'), (206, 20, '#6aae80'), (262, 30, '#4a8a62')): ret(im, x, 0, w, chao, c); im[0:chao, x:x + 5] = cor('#8acca0')
    for x, y, r in ((30, 24, 36), (100, 6, 30), (170, 30, 34), (230, 14, 38), (290, 44, 32)): bol(im, x, y, r + 2, '#1c5a34'); bol(im, x, y, r, '#2f8a4a'); bol(im, x - 9, y - 9, r // 2, '#5cb86a')
    morro(im, chao - 34, 8, 26, '#4a9a4a', '#7cc868', chao + 10, 1.); im[chao:] = cor(terra[0]); salpico(im, chao + 2, FH, terra[1:], 900, rng); return im
def cacto(im, x, y, h):
    for q, e in (([(x, y), (x, y - h)], 17), ([(x, y - h * .35), (x + 22, y - h * .4), (x + 22, y - h * .72)], 10), ([(x, y - h * .5), (x - 20, y - h * .55), (x - 20, y - h * .82)], 10)): tubo(im, q, e, '#1c4a24', '#3f9a4a', '#8adc7c')


# ------------------------------------------------------------ montagem da cena de fora
def cena_obj(bg, membro, alvo, obj, anc, pts, kw=None, forca=4, chao=None, R=54, linhas='v', goteja=None, pinta=None, extra=None, atras=None):
    """objeto (sprite ou função te -> sprite) anda pelas chaves pts com a ponta em anc; membro parado. pinta(im, al, te) mexe só no membro."""
    def cena(te):
        im = bg.copy(); d = treme(te, forca); chao and sombra(im, *chao); atras and atras(im, te)
        m = ferir(membro, te, *alvo, **kw) if kw is not None else (membro[0].copy(), membro[1]); pinta and pinta(m[0], m[1], te); por(im, m, d, 0)
        s = obj(te) if callable(obj) else obj; x, y = chaves(te, pts)
        if s is not None and -300 < x < 420 and y > -230:
            por(im, s, x - anc[0], y - anc[1])
            if -.3 < te < .28 and linhas == 'v': [cv2.line(im, (int(x - 30 + k * 12), int(y - s[0].shape[0] * .9) - (k * 17) % 24), (int(x - 30 + k * 12), int(y - s[0].shape[0] * .9) + 30), BRA, 2) for k in range(6)]
            if -.3 < te < .28 and linhas == 'h': riscos(im, x + s[0].shape[1] - anc[0] - 10, y, 60, 6, 9)
        extra and extra(im, te); goteja and gotas(im, te, *goteja); impacto(im, te, .28, *alvo, R, 13); return im
    return cena


FYP, FXP = np.mgrid[0:FH + 120, 0:FW]
def cena_pe(bg, P, px, chao, alt, objeto, forca=3, halo=(60, 34), fura=True, extra=None, cola=None, R=54):
    """pé que desce e pisa em algo de altura alt sobre o chão. objeto(im, te) desenha a coisa; cola(im, te, sola) o que ficou preso."""
    hit = chao - alt - 299; solo = chao - 297
    def cena(te):
        im = bg.copy(); y = float(chaves(te, [(-4, solo), (-2.4, solo), (-1.2, hit - 52), (0, hit - 34)] if te < 0 else [(0, hit - 34), (.3, hit), (.45, hit - 5), (.95, hit - 60), (2.4, hit - 64)])); sombra(im, 170, chao + 4, 110, 8)
        p = P[0].copy()
        if te > .3: v = rampa(te, .3, 1.2); q = np.hypot((FXP - px) / halo[0], (FYP - 416) / halo[1]); pintura(p, P[1] & (q < 1), '#e8303f', np.clip(1.2 - q, 0, 1) * .8 * v)
        if te > -1.5: objeto(im, te)
        cola and te > .3 and cola(im, te, 299 + y); por(im, (p, P[1]), treme(te, forca), y - 120)
        if fura and .4 < te < 15: [bol(im, px - 10 + k * 7 + 4 * sen(te * 3 + k), 299 + y + 4 + 34 * ((te * .8 + k * .27) % 1), 3, '#e2354a') for k in range(4)]
        extra and extra(im, te); impacto(im, te, .28, px, chao - alt, R, 13); return im
    return cena
def cam_pe(px, chao): return [(-4, (150, chao - 74, 1.9)), (-2.8, (150, chao - 80, 1.7)), (-1.6, (150, 262, 1.0)), (.9, (150, 262, 1.0)), (1.6, (px, chao - 118, 1.8)), (2.4, (px, chao - 118, 2.3))]
def cam_braco(x, y, z=2.3): return [(-4, (x + 10, y + 14, 2.0)), (-2.8, (x + 10, y + 10, 1.8)), (-1.6, (150, 256, 1.0)), (.9, (150, 256, 1.0)), (1.6, (x + 6, y + 8, 1.8)), (2.4, (x, y + 8, z))]


NMF = ruido(FW, FH + 120, 5, 5, np.random.default_rng(77))
def roxo(im, al, te, x, y, a, b, forte=1.):
    """mancha roxa irregular que nasce depois da batida e some amarelada no fim."""
    h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]; q = np.hypot((xx - x) / a, (yy - y) / b) + (NMF[:h, :w] - .5) * .45
    if te > .3: v = rampa(te, .4, 2.0); pintura(im, al & (q < 1.35 * v), '#e8506a', .5); pintura(im, al & (q < v), '#7a2a8a', .72 * forte); pintura(im, al & (q < .6 * v), '#3a1a6a', .6 * forte)
    elif -4.1 < te < -2.4: pintura(im, al & (q < 1), '#d8c04a', .4 * (1 - rampa(te, -3.4, -2.4)))


# ------------------------------------------------------------ rosto de frente
def rosto(pele, cabelo=('#1c0e0a', '#341a10', '#4a2818', '#6a3c24'), rng=np.random.default_rng(4)):
    im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .06; p, b = PELES[pele]
    carne(im, al, [(150, 400, 50, 150, 560, 56)], pele, 8, r); [carne(im, al, [(150 + s * 116, 236, 19, 150 + s * 112, 274, 14)], pele, 5) for s in (-1, 1)]
    forma(im, al, [(44, 150), (150, 70), (256, 150), (258, 250), (236, 330), (190, 392), (150, 404), (110, 392), (64, 330), (42, 250)], p, b, 60, 4, extra=r)
    o = np.zeros((FH, FW), bool); forma(im, o, [(30, 190), (28, 100), (80, 34), (150, 16), (222, 34), (272, 100), (270, 190), (252, 168), (232, 128), (180, 138), (120, 120), (72, 142), (50, 168)], list(cabelo), '#0a0402', 40); al |= o
    m, l, d = volume(FW, FH, [(150, 220, 10, 150, 282, 19), (134, 290, 11, 166, 290, 11)], 9); im[m & (d < 3) & (FY_ > 262)] = cor(p[1]); u = m & (d >= 3); im[u & (l > .8)] = cor(p[5]); im[u & (l < .42)] = cor(p[2]); [elp(im, 150 + s * 12, 297, 5, 3, p[0]) for s in (-1, 1)]; return im, al
def olho(im, x, y, aberto=1., pele='morena', triste=0, olhar=(0, 0)):
    p = PELES[pele][0]; s = 1 if x > 150 else -1
    if aberto > .25: a = max(4, int(17 * aberto)); elp(im, x, y, 27, a + 2, p[0]); elp(im, x, y, 25, a, '#ffffff'); r = min(12, a); bol(im, x + olhar[0], y + olhar[1], r, '#4a2a14'); bol(im, x + olhar[0], y + olhar[1], max(2, r - 5), '#140a08'); bol(im, x + olhar[0] - 4, y + olhar[1] - 4, 2, '#ffffff')
    else: cv2.ellipse(im, (int(x), int(y - 4)), (26, 10), 0, 10, 170, cor(p[0]).tolist(), 4)
    q = [(x - s * 28, y - 32 - triste * 12), (x, y - 38), (x + s * 30, y - 28 + triste * 4)]; tubo(im, q, 8, '#0a0402', '#341a10', None)
def boca(im, tipo, y=346):
    if tipo == 'o': elp(im, 150, y, 18, 15, '#5a1424'); elp(im, 150, y, 14, 11, '#2a0610'); elp(im, 150, y + 7, 9, 4, '#e8687a')
    elif tipo == 'dor': pol(im, [(116, y - 8), (184, y - 8), (178, y + 14), (122, y + 14)], '#ffffff', '#5a1424', 3); [lin(im, (x, y - 8), (x, y + 13), '#5a1424', 2) for x in range(128, 180, 13)]; lin(im, (118, y + 3), (182, y + 3), '#5a1424', 2)
    else: cv2.ellipse(im, (150, y - 8), (32, 16), 0, 15, 165, cor('#8a2a3a').tolist(), 5)


# ------------------------------------------------------------ motor de pancada (a pele não abre)
class Pancada:
    """obj = sprite que desce com a base em (w/2, h); larg = meia largura do afundamento; osso = trinca no osso; cores: vermelho, roxo, verde, amarelo."""
    def __init__(s, T, obj, larg=100., fundo_=62, potencia=2.4, osso=False, mancha=1., vasos=(88, 126, 165, 205, 244), gelo_=(10.5, 13.4), antes=None, depois=None, frente=None, seed=1, incha=15, volta=4.2, dor_=(3.8, 9.6), piora=1.5, sai=4.9, mac=9):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); r = np.random.default_rng(seed); s.rn = ruido(W, H, 12, 9, r)
        s.vaza = [(r.choice(vasos), r.uniform(0, 1), r.uniform(4.2, 8.6), int(r.integers(0, 6)), r.uniform(0, 6)) for _ in range(int(330 * mancha))]; s.tr = [(-2 + 7 * sen(k * 2.3) * (k > 0), k * 13.) for k in range(9)]
    def forca(s, t): return rampa(t, 3.5, 3.8) * (1 - rampa(t, s.volta, s.volta + .7))
    def mundo(s, t):
        T, XC = s.T, 165; perfil = np.exp(-np.abs((X - XC) / s.larg) ** s.potencia); d = s.fundo_ * s.forca(t) * perfil; inch = s.incha * rampa(t, 5, 8) * (1 - rampa(t, 11, 17)) * np.exp(-((X - XC) / 92.) ** 2)
        topo = T.sup + d - inch; M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 640], [topo, T.epi + d * .9 - inch * .7, T.gord + d * .55 - inch * .15, T.fun + d * .12, 640]); im = M.im; e = dict(topo=topo, M=M)
        corrente(im, t, M, T.vy); dor(im, t, *s.dor_, M, T.ny, XC); s.antes and s.antes(im, t, e)
        esp = float(chaves(t, [(4.2, 0), (6, .55), (8.2, .8), (10.2, .8 + .25 * s.piora), (12, .8 + .25 * s.piora), (18, 1.05), (24, .8)])); q = np.hypot((XX - XC) / 132., (YY - 326) / 66.) + (s.rn - .5) * .55
        if t > 4.2 and s.mancha > 0:
            c = [(4.2, '#e02a48'), (9, '#b01a58'), (13, '#6a2088'), (16, '#4a3a90'), (18, '#3f8a4a'), (20.4, '#8aa83a'), (22.4, '#e0c040'), (26, '#f0d880')]; k = next((i for i in range(len(c) - 1) if c[i][0] <= t < c[i + 1][0]), len(c) - 2); u = rampa(t, c[k][0], c[k + 1][0]); cc = (cor(c[k][1]) * (1 - u) + cor(c[k + 1][1]) * u).astype(np.uint8)
            pintura(im, (YY > topo + 16) & (YY < T.fun) & (q < esp), cc, np.clip((esp - q) * 3, 0, 1) * .62 * min(1, s.mancha) * (1 - rampa(t, 22, 24.6)))
        if 3.75 < t < 18 and s.mancha > 0:
            for x in s.vasos: y = M.y(x, T.vy(x) - 12); [cv2.line(im, (x, int(y)), (int(x + 10 * cos(a)), int(y + 10 * sen(a))), cor('#ffb0b8').tolist(), 2) for a in (-2.6, -2.0, -1.2, -.6)]; bol(im, x, y, 4, '#5a0a18')
        if s.osso: s.trinca(im, t, M)
        pal = HEM if t < 12.6 else HEM_ROXA if t < 16.6 else HEM_VERDE; mult = float(chaves(t, [(8.2, 1), (10.2, s.piora), (12, s.piora)]))
        for x, b, t0, k, g in s.vaza:
            u = rampa(t, t0, t0 + 1.2)
            if t0 < t < 17.2 + g / 6 * 5: R = 46 * b ** .5 * mult; x1, y1 = x + cos(g) * R * u + 2 * sen(t * 2 + g), T.vy(x) - 14 + sen(g) * R * .75 * u; y1 < T.gord[0] + 40 and colar(im, pal[k], x1, M.y(int(np.clip(x1, 0, W - 1)), y1))
        if 2.9 < t < s.sai and s.obj: h, w = s.obj[1].shape; yb = float(chaves(t, [(2.95, -270), (3.5, 0), (s.volta, 0), (s.sai, -360)])); por(im, s.obj, XC - w / 2, 242 + s.fundo_ * s.forca(t) + yb - h + 2)
        lascas(im, t, 3.82, 40, XC, 330, ('#ff8a92', '#e2354a', '#ffe066'), 1, .8, larg=int(s.larg)); s.depois and s.depois(im, t, e)
        if s.gelo_: a, b = s.gelo_; gelo(im, topo, t, a, b, XC); esfria(im, topo, rampa(t, a + .5, a + 1.5) * (1 - rampa(t, b - .2, b + 1)), t, XC)
        if s.mancha > 0:
            for k in range(s.mac): x = 40 + k * 31; a = 14.2 + (k % 4) * .3; ator(im, t, MAC, [(a, (x, T.vy(x))), (a + 1.3, (x + 10, 322 + (k * 37) % 50)), (a + 4.2, (x - 14, 316 + (k * 23) % 60)), (a + 6.6, (x + 14, 330 + (k * 31) % 40)), (a + 8.2, (x, T.vy(x)))], 5, k)
            for k in range(5): x = 92 + k * 38; ator(im, t, FIBR, [(16.4 + k * .1, (x + 30, 400)), (17.6, (x, T.vy(x) - 12)), (19.6, (x + 4, T.vy(x) - 10)), (20.6, (x + 40, 400))], 3, k)
        s.frente and s.frente(im, t, e); return im, e
    def trinca(s, im, t, M):
        """osso racha em 3.8, ganha calo e volta a ser osso."""
        if t < 3.78: return
        y0 = float(M.y(165, s.T.fun[165] + 8)); ab = float(chaves(t, [(3.78, 0), (3.95, 7), (8, 6), (13, 5), (17, 4), (23.4, 0)])); calo = rampa(t, 15.5, 18) * (1 - rampa(t, 22.4, 25)); duro = rampa(t, 19, 22)
        if calo > 0: q = np.hypot((XX - 165) / 52., (YY - y0 - 30) / 60.); m = (q < 1) & (YY > y0 - 16 * calo); pintura(im, m, '#f4ead0' if duro > .5 else '#8ad8c8', np.clip(1.3 - q, 0, 1) * .85 * calo)
        if ab > .4:
            for esp, c in ((int(ab * 2) + 4, '#7a4a30'), (int(ab * 2), '#4a0a18')): cv2.polylines(im, [np.array([(165 + a, y0 + b) for a, b in s.tr], np.int32)], False, cor(c).tolist(), max(1, esp))
            for l, k, L in ((1, 3, 34), (-1, 5, 28)): a, b = s.tr[k]; cv2.polylines(im, [np.array([(165 + a, y0 + b), (165 + a + l * L * .5, y0 + b + 9), (165 + a + l * L, y0 + b + 5)], np.int32)], False, cor('#6a3020').tolist(), max(1, int(ab * .6)))
        lascas(im, t, 3.82, 26, 165, y0, ('#fbf3dd', '#dcc9a2', '#ffffff'), .8, .7, larg=26, seed=9)
        for k in range(6): l = 1 if k % 2 else -1; ator(im, t, OSTEO, [(17.4 + k * .12, (165 + l * 120, y0 + 20 + k * 12)), (18.6, (165 + l * 20, y0 + 10 + k * 13)), (22.4, (165 + l * 16, y0 + 14 + k * 12)), (23.6, (165 + l * 120, y0 + 20 + k * 12))], 6, k)


CAM_P = [(2.2, (165, 340, 1.2)), (3.0, (165, 320, 1.0)), (3.9, (165, 290, 1.1)), (5.2, (165, 330, 1.35)), (7.2, (165, 320, 1.3)), (8.2, (165, 280, 1.0)), (10.4, (165, 280, 1.0)), (13.2, (165, 290, 1.05)), (14.8, (165, 330, 1.35)), (17.0, (165, 330, 1.35)), (20.0, (165, 320, 1.25)), (22.6, (165, 310, 1.1)), (24.2, (165, 310, 1.05)), (26.2, (165, 340, 1.0))]
CAM_O = [(2.2, (165, 340, 1.2)), (3.0, (165, 330, 1.0)), (3.9, (165, 370, 1.1)), (5.2, (165, 430, 1.35)), (7.2, (165, 420, 1.2)), (8.2, (165, 300, 1.0)), (10.4, (165, 300, 1.0)), (13.2, (165, 310, 1.0)), (15.4, (165, 420, 1.25)), (22.4, (165, 440, 1.3)), (24.2, (165, 380, 1.0)), (26.2, (165, 340, 1.0))]
SOM_P = [(14.2, 'zum', .5, .8), (15.6, 'nhac', 1), (16.4, 'nhac', .9), (17.4, 'cresce', .9, 2), (18.4, 'nhac', .8), (20.6, 'cresce', .9, 2.2), (23.4, 'sobe', 1), (24.1, 'pronto', 1), (28.6, 'cai', .8, .6)]
def som_f(bate, dentro, *meio, corta=0):
    """sons do vídeo de ferimento: batida de fora, entrada por dentro, os do meio e a cura."""
    return [(0, 'swish', .9, .3), (.3, bate, 1.1), (.5, 'ai', 1), (3.0, 'cai', .8, .6), (3.5, 'estica', .9, .4), (4.05, dentro, 1.1)] + list(meio) + CURA_SOM[corta:] + [(28.6, 'swish', .8, .6)]
def som_p(bate, *meio): return [(0, 'cai', 1, .28), (.3, bate, 1.1), (.34, 'impacto', .7), (.5, 'ai', 1), (3.0, 'cai', 1, .7), (3.8, 'impacto', 1.2), (4.6, 'bolhas', 1, 2.4)] + list(meio) + SOM_P
RED = '#e2354a'


def dor_luz(im, t, t0, t1, x, y, R=26, n=7, c='#ffe04a'):
    """raiozinhos amarelos em volta de um ponto."""
    if t0 < t < t1 and int(t * 9) % 2:
        for k in range(n): g = k * 2 * pi / n + t; lin(im, (x + R * cos(g), y + R * sen(g)), (x + (R + 14) * cos(g), y + (R + 14) * sen(g)), c, 3)
def bolas(im, t, lista, c, borda, r=4):
    """partículas (t0, x0, y0, dx, dy, fase, fim) que se espalham."""
    for t0, x, y, dx, dy, g, fim in lista:
        if t0 < t < fim: u = rampa(t, t0, t0 + 2.6); a, b = int(x + dx * u + 3 * sen(t * 3 + g)), int(y + dy * u + 3 * cos(t * 3 + g)); bol(im, a, b, r, borda); bol(im, a, b, r - 1, c); bol(im, a - 1, b - 1, 1, '#ffffff')
def nuvem_de(rng, n, xs, y, a=110, b=70, t0=4.5, dur=3., fim=(12., 15.)): return [(t0 + rng.uniform(0, dur), xs[int(rng.integers(0, len(xs)))], y, rng.uniform(-a, a), rng.uniform(-b, b), rng.uniform(0, 6), rng.uniform(*fim)) for _ in range(n)]
def espuma(im, t, t0, t1, topo):
    agua(im, t, t0, t1, topo, 90, '#8ae0ff')
    for k in range(46):
        u = rampa(t, t0 + .3 + k * .02, t0 + .9 + k * .02) * (1 - rampa(t, t1 - .6, t1 - .1)); x = (k * 53) % W; r = int((6 + (k * 7) % 11) * u); y = int(topo[x] - 6 - (k * 13) % 34 + 4 * sen(t * 6 + k))
        if r > 1: bol(im, x, y, r + 1, '#7ab8d8'); bol(im, x, y, r, '#f4fcff'); bol(im, x - r // 3, y - r // 3, max(1, r // 4), '#ffc0e8')
PINCA, PINCA_ = pinca(), None
def pinca_em(im, t, t0, t1, x, y, sobe=420, pega=.5):
    """pinça desce até (x, y), pega e sobe; devolve quanto subiu."""
    if not t0 < t < t1: return 0.
    dy = float(chaves(t, [(t0, -360), (t0 + pega, 0), (t0 + pega + .25, 0), (t1, -sobe)])); por(im, PINCA, x - 60, y - 296 + dy); return -dy if t > t0 + pega else 0.


def dedo_g(pele, g, inverte=False):
    """dedo girado sem cortar as beiradas: (sprite, ponta). Cole com por(im, s, x - ponta[0], y - ponta[1])."""
    s = dedo(pele); s = espelho(s) if inverte else s; s = tuple(np.pad(a, ((200, 200), (200, 200)) + ((0, 0),) * (a.ndim - 2)) for a in s); p = ((109 if inverte else 100) + 200, 526); return girar(s, g, *p), p
def por_dedo(im, d, x, y): por(im, d[0], x - d[1][0], y - d[1][1])
def nervinhos(im, t, M, xs, y1, grita, feliz=False, base=470):
    """terminações nervosas com carinha; grita(x, t) diz quem está doendo."""
    for k, x in enumerate(xs):
        g = grita(x, t); tubo(im, [(x + 4 * sen(y / 13. + k), M.y(x, y)) for y in range(y1, base, 6)], 5, '#7a5a10', '#f0c93a', '#fff2a0'); r = 10 + (2 * sen(t * 26) if g else 0); y = M.y(x, y1)
        bol(im, x, y, r + 2, '#7a5a10'); bol(im, x, y, r, '#ff6a4a' if g else '#ffd84a'); [bol(im, x + s * 4, y - 2, 2, '#1c1408') for s in (-1, 1)]
        if g: elp(im, x, y + 5, 3, 4, '#5a0a14'); dor_luz(im, t, 0, 99, x, y, 15, 7)
        elif feliz: cv2.ellipse(im, (int(x), int(y + 2)), (5, 4), 0, 10, 170, cor('#5a0a14').tolist(), 2)
        else: elp(im, x, y + 5, 4, 1, '#5a0a14')
def bola_fut(R=50):
    n = 2 * R + 8; c = n // 2; im, al = vazio(n, n); yy, xx = np.mgrid[0:n, 0:n]; m = np.hypot(xx - c, yy - c) < R; l = np.clip(1 - np.hypot(xx - c * .7, yy - c * .64) / (R * 1.68), 0, 1); im[m] = cores('#8a94b4', '#c4cce0', '#eef2fa', '#ffffff')[np.digitize(l, [.3, .5, .72])][m]; t = im.copy()
    for g, r in [(0, 0)] + [(k * 2 * pi / 5 - pi / 2, R * .84) for k in range(5)]:
        x, y = c + r * cos(g), c + r * sen(g); e = R * (.34 if r == 0 else .28); r and cv2.line(t, (c, c), (int(x), int(y)), cor('#24263c').tolist(), 2); cv2.fillPoly(t, [np.array([(x + e * cos(a + g), y + e * sen(a + g)) for a in np.linspace(0, 2 * pi, 6)[:-1]], np.int32)], cor('#24263c').tolist())
    im[m] = t[m]; im[m & (np.hypot(xx - c, yy - c) > R - 2)] = cor('#14162a'); al |= m; return im, al
