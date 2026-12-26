"""Motor da série de TREINO: o membro aparece inteiro e deitado (pele em cima e embaixo, osso no meio), dobra junto quando quebra e cola de novo.
M = Membro(seed, ossos=[(y0, y1)], quebra=(0,), ...); mundo = M.mundo. Ganchos: antes(im,t,e) atrás do osso; depois(im,t,e) na frente."""
from lote3 import *

_r = np.random.default_rng(630)
def _tons(t, cs, lim): g = t.astype(int).mean(2); return cores(*cs)[np.digitize(g, lim)]
CART = _tons(t_celulas(W, H, _r, 13, 11), ('#b8406c', '#e8709c', '#ffa8c4', '#ffdce8'), [100, 150, 190])
CALO = _tons(t_esponja(W, H, _r), ('#8a5a4a', '#d8b48c', '#f4e4c0', '#fffaea'), [60, 130, 200])
CLAS = [estrela(15, 9, .84, '#6a2a08', '#ffc890', '#e8883a', '#b8581c', '#5a1a08', g) for g in np.linspace(0, .6, 6)]
NG = ruido(W, H, 11, 11, _r); RIPA = madeira(W, 40, _r, ('#d8984e', '#eab068', '#c07c3a'), '#8a5220')


def pele_dupla(im, rng, sup, inf, epi=26, derme=20, gord=18, suor=False):
    """pinta pele, derme, gordura e músculo entre sup e inf (inf=None: segue até o fundo). Devolve (topo do músculo, fim do músculo)."""
    cel, bas, cas, der, gor, mus = t_celulas(W, H, rng), t_basais(W, H, rng), t_casca(W, H, rng), t_derme(W, H, rng), t_gordura(W, H, rng, 15), t_musculo(W, H, rng, 11)
    def lado(d):
        """d = distância até a superfície."""
        on = 3 * np.sin(XX / 6.6); m = (d >= 0); im[m & (d < 400)] = mus[m & (d < 400)]
        a, b, c = epi + on, epi + derme + 3 * np.sin(XX / 21.), epi + derme + gord + 3 * np.sin(XX / 27. + 1)
        for q, t in ((c, gor), (b, der), (a, cel)): k = m & (d < q); im[k] = t[k]; im[k & (d > q - 1.6)] = cor('#8d3f63')
        k = m & (d < a) & (d > a - 9); im[k] = bas[k]; k = m & (d < 7); im[k] = cas[k]; im[m & (d < 1.6)] = cor('#fff0cf'); im[m & (np.abs(d - 7) < 1)] = cor('#a8683f')
    im[:] = AR; meio = (sup + inf) / 2 if inf else H + 400; s = np.zeros((H, W), bool); s[:] = YY < meio; t = im.copy(); lado((YY - sup).astype(float)); a = im.copy()
    if inf: im[:] = t; lado((inf - YY).astype(float)); a[~s] = im[~s]
    im[:] = a; return sup + epi + derme + gord, (inf - epi - derme - gord if inf else H)


def osso_faixa(y0, y1, rng, cort=.24, onda=2.):
    """osso comprido: casca dura branca e tutano vermelho com uma veia. Devolve (imagem, máscara)."""
    im = np.zeros((H, W, 3), np.uint8); h = y1 - y0; a, b = y0 + onda * np.sin(X / 37.), y1 + onda * np.sin(X / 31. + 2); m = (YY >= a) & (YY < b); o, e = t_osso(W, H, rng), t_esponja(W, H, rng); im[m] = o[m]
    q0, q1 = a + h * cort + 2 * np.sin(X / 9.), b - h * cort + 2 * np.sin(X / 11.); k = m & (YY > q0) & (YY < q1); im[k] = e[k]; im[k & ((YY < q0 + 1.6) | (YY > q1 - 1.6))] = cor('#a88a5c'); y = (y0 + y1) / 2
    tubo(im, [(x, y + 3 * sen(x / 19.)) for x in range(-6, W + 7, 4)], max(4, int(h * .12)), '#4a0a22', '#d8385a', '#ff9aa8'); im[m & ((YY < a + 2) | (YY > b - 2))] = cor('#8a5a40'); im[~m] = 0; return im, m


class Membro:
    def __init__(s, seed, sup=196, inf=500, ossos=((300, 396),), quebra=(0,), nervo=None, vaso=None, corte=.0, jag=1., A=46, passo=16, vao=8, xc=165, incha=16, coag=(86, 96), camadas=None, pecas=None, desenha=None, mexe=1., dobra=None, dor_=(3.7, 10.4), antes=None, depois=None, gesso=None, volta=(10.5, 11.6), bojo=22, cy=None, esp_vaso=17, lascas_=9, cura_=(14.2, 24.2), inteiro=False):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); r = np.random.default_rng(seed); s.r = r; B = np.zeros((H, W, 3), np.uint8); s.m0, s.m1 = pele_dupla(B, r, sup, inf, *(camadas or ())); s.desenha and s.desenha(B, s)
        s.vy = (lambda x, a=vaso: a + 5 * sen(x / 30.)) if vaso else None; s.ny = (lambda x, a=nervo: a + 4 * sen(x / 24.)) if nervo else None
        if vaso: q = [(x, s.vy(x)) for x in range(-6, W + 7, 4)]; tubo(B, q, esp_vaso + 5, '#4a0a22', '#e0697e', None); tubo(B, q, esp_vaso, '#7a1230', '#7d1230', None)
        if nervo: tubo(B, [(x, s.ny(x)) for x in range(-6, W + 7, 4)], 7, '#7a5a10', '#f0c93a', '#fff2a0')
        s.B = B; s.O = pecas or [osso_faixa(a, b, r) for a, b in ossos]; s.lim = [(int(np.nonzero(m[:, xc])[0][0]), int(np.nonzero(m[:, xc])[0][-1])) for _, m in s.O]; s.cy = cy or int(np.mean([sum(s.lim[k]) / 2 for k in quebra]))
        y = np.arange(H); s.corta = xc + corte * (y - s.cy) + jag * (6 * np.sin(y / 5.) + 4 * np.sin(y / 2.3 + 1) + 4 * np.sin(y / 13.)); s.cel = monte(r, 20, 310, s.m0, min(s.m1 + A + 20, 650), 7.6, 6.2); s.fio = fios(r, 26, xc - 48, xc + 48, 46)
        s.cac = [(r.uniform(-34, 34), r.uniform(-1, 1), r.uniform(0, 3), r.uniform(5, 10), r.uniform(0, 1)) for _ in range(lascas_ * len(quebra))]
    def estado(s, t):
        """(dobra, degrau, vão, sacudida) no tempo t."""
        q = s.volta; A = float(chaves(t, s.dobra or [(3.2, 0), (3.62, .2), (3.74, 1.1), (4.1, .92), (7.8, .8), (q[0], .8), (q[1], 0)])); mex = s.mexe * rampa(t, 7.9, 8.2) * (1 - rampa(t, 9.7, 10.)); k = rampa(t, 3.62, 3.76); u = rampa(t, *q)
        w = mex * sen((t - 7.9) * 11); return s.A * A + 9 * w, s.passo * k * (1 - u) + 8 * w, (s.vao * k * (1 - .55 * u) + 4 * mex * abs(w)) if t < 24.6 else 0., mex
    def mundo(s, t):
        A, de, ab, mex = s.estado(t); dx = np.abs(X - s.xc).astype(float); tenda = 1 - dx / 175.; suave = 1 - (np.sqrt(dx ** 2 + 34. ** 2) - 34) / 145.; inch = s.incha * float(chaves(t, [(4.1, 0), (7, .7), (10, 1.1), (13, .8), (17, .35), (22, 0)])) * np.exp(-((X - s.xc) / 84.) ** 2)
        topo = s.sup + A * suave - inch; F, D = [s.sup, s.m0], [topo, s.m0 + A * suave - inch * .6]
        if s.inf: F += [s.m1, s.inf]; D += [s.m1 + A * suave + inch * .6, s.inf + A * suave + inch]
        else: F += [660]; D += [660]
        M = Mapa(s.B, F, D); im = M.im; e = dict(topo=topo, base=D[-1] if s.inf else None, M=M, y=M.y, A=A, mex=mex, off=A * suave, yo=lambda x, y: y + A * (1 - abs(x - s.xc) / 175.) + (de if x > s.xc else 0)); cy = s.cy + A
        if s.vy: corrente(im, t, M, s.vy, 34, 46, s.esp_vaso * .28)
        if s.ny: dor(im, t, *s.dor_, M, s.ny, s.xc)
        s.antes and s.antes(im, t, e); c0, c1 = s.cura_; roto = 3.62 < t < c1 + .4 and not s.inteiro
        mole, duro, lixa = rampa(t, 14.4, 16.6), rampa(t, 17.2, 19.8), rampa(t, 20.8, c1 - .2); limpa = rampa(t, 13.6, 16.4)
        if 3.7 < t < 17 and not s.inteiro:                                                     # poça de sangue ao redor
            q = np.hypot((XX - s.xc) / s.coag[0], (YY - cy) / s.coag[1]) + (NG - .5) * .7; g = float(chaves(t, [(3.7, 0), (5.2, .7), (8, .95), (10, 1.04), (13, .95)])) * (1 - limpa * .95); m = (q < g) & (YY > D[1] - 6) & (YY < (D[2] + 6 if s.inf else 640)); pintura(im, (q < g + .34) & (YY > topo + 8) & (YY < (e['base'] - 8 if s.inf else H)), '#a8103a', .35 * (1 - limpa)); encher(im, t, m, s.cel, HEM if t < 12.4 else HEM_SECA, 1, 1 - rampa(t, 12, 13), '#7a0c26' if t < 12.6 else '#5a1420', '#4a0618')
        tudo = np.zeros((H, W), bool); fenda = tudo.copy()
        for k, (oi, om) in enumerate(s.O):                                   # ossos
            if k not in s.quebra or not roto:
                o = np.round(A * suave).astype(int); ys = np.clip(YY - o, 0, H - 1); m = om[ys, XX]; im[m] = oi[ys, XX][m]; tudo |= m
                continue
            for l in (-1, 1):
                off = np.round(A * tenda + (de if l > 0 else 0)).astype(int); ys = np.clip(YY - off, 0, H - 1); xs = XX - int(round(l * ab / 2.)); v = (xs >= 0) & (xs < W); xs = np.clip(xs, 0, W - 1); m = om[ys, xs] & (v | (np.abs(XX - s.xc) > 100)) & ((xs - s.corta[ys]) * l > 0); im[m] = oi[ys, xs][m]
                b = m & (np.abs(xs - s.corta[ys]) < 2.2); im[b] = cor('#7a2030' if t < 16 else '#c9a878'); tudo |= m
            y0, y1 = s.lim[k]; d2 = de / 2; ya, yb = y0 + A * tenda + d2, y1 + A * tenda + d2; f = (YY > ya - 1) & (YY < yb + 1) & ~tudo & (np.abs(XX - s.xc) < 80); fenda |= f; h = np.exp(-np.abs((X - s.xc) / 52.) ** 2.6); bj = s.bojo * rampa(t, 14.2, 16.4) * (1 - lixa); reg = f | ((YY > ya - bj * h) & (YY < yb + bj * h) & ~tudo & (h > .1)[None]); cs = np.abs(XX - s.xc) / 66. + .16 * np.sin(YY / 7.)
            if t < 16.8: encher(im, t, f, s.cel, HEM if t < 12.4 else HEM_SECA, 1, 1 - rampa(t, 12, 13), '#8a0c2a' if t < 12.6 else '#5a1420')
            for u, tex in ((mole, CART), (duro, CALO)):
                if u > 0: m = reg & (cs > 1.12 - 1.3 * u) if u < 1 else reg; im[m] = tex[m]
            if mole > .1 and lixa < 1: b = reg & (cv2.erode(reg.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) == 0) & ~f; im[b] = cor('#8a3a5a' if t < 18.4 else '#8a5a40')
            if lixa > 0: m = f & (cs > 1.1 - 1.25 * lixa); ys = np.clip(YY - np.round(A * tenda).astype(int), 0, H - 1); m &= om[ys, XX]; im[m] = oi[ys, XX][m]
        if s.inteiro: s.gesso and apoio(im, t, e, *s.gesso); s.depois and s.depois(im, t, e); return im, e
        if 3.74 < t < 15.6:                                                  # cacos presos no sangue
            for j, (a, b, g, r_, f) in enumerate(s.cac):
                if t > 13.6 + f * 1.8: continue
                y0, y1 = s.lim[s.quebra[j % len(s.quebra)]]; u = rampa(t, 3.74, 4.2); x, y = s.xc + a * (.4 + .6 * u), (y0 + y1) / 2 + b * (y1 - y0) * .5 * u + cy - s.cy; q = [(x + r_ * cos(g), y + r_ * sen(g)), (x + r_ * .45 * cos(g + 1.7), y + r_ * .45 * sen(g + 1.7)), (x - r_ * .9 * cos(g), y - r_ * .9 * sen(g)), (x + r_ * .4 * cos(g - 1.5), y + r_ * .4 * sen(g - 1.5))]; pol(im, q, '#fff8e4', '#6a3a30', 1)
        if 12 < t < 16.2: rede(im, t, 12.1, s.fio, np.full(W, s.lim[s.quebra[0]][0] - 16.), np.full(W, s.lim[s.quebra[-1]][1] + 16.), 1.1, 16.)
        lascas(im, t, 3.66, 54, s.xc, s.cy + 6, ('#fff8e4', '#efe2c4', '#e2354a', '#dcc9a2'), 1.3, .9, larg=30); mex > .3 and dor_luz(im, t, 7.9, 10, s.xc, cy, 46, 11); s.elenco(im, t); s.gesso and apoio(im, t, e, *s.gesso); s.depois and s.depois(im, t, e); return im, e
    def elenco(s, im, t):
        y0, y1 = s.lim[s.quebra[0]][0], s.lim[s.quebra[-1]][1]; c, h, x = (y0 + y1) / 2., (y1 - y0) / 2. + 14, s.xc
        for k in range(6): l = 1 if k % 2 else -1; y = c + h * (-.8 + .32 * k); ator(im, t, MAC, [(12.9 + k * .12, (x + l * 175, y)), (13.9 + k * .1, (x + l * 46, y)), (15.4, (x + l * 12, y + 8)), (16.6, (x + l * 170, y))], 6, k)
        for k in range(8): l = 1 if k % 2 else -1; y = c + h * (-.95 + .27 * k); ator(im, t, OSTEO, [(16.8 + k * .08, (x + l * 175, y)), (17.8 + k * .08, (x + l * 50, y)), (19.6, (x + l * 24, y)), (20.8, (x + l * 175, y))], 7, k)
        for j, q in enumerate(s.quebra):
            for k in range(4): a, b = s.lim[q]; l = 1 if k % 2 else -1; y = a - 10 if k < 2 else b + 10; ator(im, t, CLAS, [(20.4 + k * .1 + j * .1, (x + l * 175, y)), (21.4, (x + l * 48, y)), (23.6, (x + l * 6, y + (6 if k < 2 else -6))), (24.4, (x + l * 175, y))], 7, k)


def apoio(im, t, e, tipo, t0=11.2, t1=23.0, cs=None):
    """gesso, tala de madeira, órtese ou tecido apertando o membro por fora (em cima e embaixo)."""
    f = rampa(t, t0, t0 + .7) * (1 - rampa(t, t1, t1 + .7))
    if f <= 0: return
    tp = float(np.min(e['topo'])) - 3 if tipo == 'tala' else e['topo'] - 1; s = tp - 300 * (1 - f); b = e['base']
    lados = [(YY - s, -1)] + ([(((float(np.max(b)) + 3 if tipo == 'tala' else b + 1) + 320 * (1 - f)) - YY, 1)] if b is not None else [])
    for d, l in lados:
        z = np.broadcast_to(d, (H, W)); esp = 30 if tipo != 'tecido' else 17; m = (z < 0) & (z > -esp); q = -z
        if tipo == 'gesso': im[m] = cor('#f4f7ff'); im[m & ((q.astype(int) + XX // 3) % 9 < 2)] = cor('#c4d0e6'); im[m & (q < 6)] = cor('#ffe8d0')
        elif tipo == 'tala':
            im[m] = RIPA[np.clip(q, 0, 39).astype(int), XX][m]; im[m & (q < 7)] = cor('#fff6e4'); im[m & (q > esp - 4)] = cor('#ffdca0')
        elif tipo == 'ortese': a, c, g = cs or ('#2a6ac8', '#5a9af0', '#143a78'); im[m] = cor(a); im[m & (q > esp - 7)] = cor(c); im[m & (q < 8)] = cor('#dce8fa'); im[m & ((XX // 6) % 9 == 0) & (q > 11) & (q < 23)] = cor(g)
        else: a, c, g = cs or ('#3a7ac0', '#7ab0e8', '#1c3a68'); im[m] = cor(a); im[m & ((XX + q.astype(int)) % 6 < 2)] = cor(c); im[m & (q > esp - 3)] = cor(g)
        im[m & ((q < 1.6) | (q > esp - 1.6))] = cor('#2a3048')
    if b is not None and tipo in ('tala', 'ortese') and f > .97:
        for x in (52, 278):
            y0, y1 = float(np.min(e['topo'])) - 34, float(np.max(b)) + 34; u = rampa(t, t0 + .7, t0 + 1.2); y1 = mistura(y0, y1, u); ret(im, x - 12, y0, 24, y1 - y0, '#f4f7ff' if tipo == 'tala' else '#1c2444'); ret(im, x - 12, y0, 4, y1 - y0, '#ffffff' if tipo == 'tala' else '#4a5a94'); ret(im, x + 9, y0, 3, y1 - y0, '#a8b4cc' if tipo == 'tala' else '#0c1024')


def puxao(im, t, e, t0=7.4, t1=10.2, pele='morena', xs=(68, 262)):
    """dois dedos empurrando o osso quebrado (o erro)."""
    if not t0 < t < t1: return
    y = float(chaves(t, [(t0, -280), (t0 + .5, 0), (t1 - .5, 0), (t1, -300)])); w = e['mex'] * sen((t - 7.9) * 11); d = dedo(pele)
    for l, s, x in ((-1, espelho(d), xs[0]), (1, d, xs[1])): por(im, s, x - (109 if l < 0 else 100), e['topo'][x] - 318 + y + 8 * w * l)
def seta(im, x, y, d, c='#ff5a4a', r=1.):
    """seta grossa; d = 'b' baixo, 'c' cima, 'd' direita, 'e' esquerda."""
    q = np.array([(-11, -52), (11, -52), (11, -22), (26, -22), (0, 6), (-26, -22), (-11, -22)], float) * r
    if d == 'c': q = -q
    elif d == 'd': q = q[:, ::-1]
    elif d == 'e': q = -q[:, ::-1]
    pol(im, q + [x, y], c, '#4a0810', 3)


CAM_M = [(2.2, (165, 350, 1.1)), (3.0, (165, 350, 1.0)), (3.7, (165, 370, 1.05)), (4.5, (165, 390, 1.35)), (6.4, (165, 390, 1.3)), (7.4, (165, 340, 1.0)), (10.2, (165, 340, 1.0)), (12.0, (165, 350, 1.0)), (13.4, (165, 350, 1.3)), (16.6, (165, 350, 1.35)), (20.4, (165, 350, 1.3)), (22.6, (165, 350, 1.1)), (24.4, (165, 350, 1.0)), (26.2, (165, 350, 1.0))]
def rel(cuidado='NO HOSPITAL', s1='SEMANA 1', s2='SEMANA 3', s3='SEMANA 8', fim='MÊS 3'): return [(5.0, '>', 'CÂMERA LENTA'), (7.7, '>>', 'MINUTOS'), (10.3, '>', 'CÂMERA LENTA'), (12.6, '>', cuidado), (14.2, '>>', 'DIA 2'), (16.8, '>>', s1), (20.2, '>>', s2), (22.6, '>>', s3), (99, '>>', fim)]
def etq_cura(M, final, n=None, q=0):
    """etiquetas da cura do osso; troque as que quiser em n = {índice: (nome, frase)}."""
    a, b = M.lim[M.quebra[q]]; x, c = M.xc, (a + b) // 2; L = [('FIBRINA', 'REDE QUE SEGURA TUDO'), ('FAXINEIROS', 'COMEM OS CACOS'), ('CALO MOLE', 'PONTE DE CARTILAGEM'), ('OSTEOBLASTOS', 'FABRICAM OSSO NOVO'), ('OSTEOCLASTOS', 'LIXAM A SOBRA')]
    for k, v in (n or {}).items(): L[k] = v
    T = [(12.7, 13.8), (14.0, 15.3), (15.6, 17.2), (17.8, 19.9), (21.0, 23.0)]; P = [(x, c), (x + 30, c), (x + 16, a - 8), (x + 24, c), (x + 30, a - 8)]
    return [(*T[k], *L[k], 20, 84, P[k]) for k in range(5)] + [(24.2, 25.85, *final, 20, 404, (x, c))]
def som_osso(bate, *meio, corta=()):
    b = [(0, 'swish', .9, .3), (.3, bate, 1.1), (.3, 'crac', .9), (.5, 'ai', 1), (3.0, 'estica', .9, .6), (3.65, 'crac', 1.3), (3.66, 'impacto', 1), (4.2, 'bolhas', 1, 2.4), (12.2, 'fios', 1, 1.2), (13.9, 'nhac', 1), (14.6, 'nhac', .9), (15.3, 'cresce', 1, 1.6), (17.4, 'tique', 1, 1.4), (18.6, 'cresce', 1, 1.5), (21.2, 'raspa', .6, 1.8), (23.2, 'sobe', .9), (24.2, 'pronto', 1), (28.6, 'swish', .8, .6)]
    return [x for k, x in enumerate(b) if k not in corta] + list(meio)


# ------------------------------------------------------------ fora: gente e academia
def membro_f(im, caps, pele, k=7, rug=None):
    """desenha um membro (cápsulas) direto na cena; devolve a máscara."""
    a = np.zeros((FH, FW), bool); carne(im, a, caps, pele, k, rug); return a
def academia(rng, chao=340, c=('#5a4a7a', '#514270'), piso='#34344c', pesos=True):
    im = parede(c[0], c[1], chao, None, rng, 60); ret(im, 14, 34, 272, 146, '#a8d0e8', '#e8f8ff', '#1c2236'); [lin(im, (30 + k * 80, 178), (90 + k * 80, 36), '#c8e8f8', 12) for k in range(3)]
    if pesos:
        ret(im, 0, 250, FW, 10, '#1c2236', '#5a6684')
        for k, x in enumerate((26, 100, 174, 248)): ret(im, x - 12, 233, 46, 7, '#aeb9cf', '#ffffff', ESC); [ret(im, x + a, 223, 13, 27, ('#e8404a', '#ffd84a', '#5ad8a0', '#5a9ae0')[k], '#ffffff', ESC) for a in (-14, 22)]
    im[chao:] = cor(piso); salpico(im, chao + 2, FH, ['#4a4a68', '#5a9ae0', '#28283c', '#e8506a'], 700, rng); return im
def anilha(im, x, y, r, c=('#c81e30', '#ff6a60', '#6a0a14'), kg='20'):
    bol(im, x, y, r + 2, '#14101c'); bol(im, x, y, r, c[0]); bol(im, x, y, r * .82, c[2], 3); cv2.ellipse(im, (int(x), int(y)), (int(r * .92), int(r * .92)), 0, 190, 280, cor(c[1]).tolist(), 4); bol(im, x, y, r * .3, '#7f8aa8'); bol(im, x, y, r * .3, '#14101c', 2); bol(im, x, y, r * .12, '#eef4ff')
    if kg and r > 40: cv2.putText(im, kg, (int(x - r * .3), int(y + r * .72)), 0, r / 62., (255, 255, 255), max(2, int(r / 20)))
def osso_x(im, al, p1, p2, r=11, quebrado=0., dx=0, dy=0, meio=None):
    """osso em raio-X azul por cima do membro, de p1 a p2 (dobrando em meio), com degrau (dx, dy) quando quebrado > 0."""
    p1, p2 = np.array(p1, float), np.array(p2, float); mm = (p1 + p2) / 2 if meio is None else np.array(meio, float)
    m = volume(FW, FH, [(*p1, r * 2.6, *mm, r * 2.6), (*mm, r * 2.6, *p2, r * 2.6)], 3)[0] & al; pintura(im, m, '#0d2a5a', .66); g = im.copy(); d = np.array([dx, dy], float) * quebrado
    for a, s in ((p1, -1), (p2, 1)):
        u = (mm - a) / np.hypot(*(mm - a)); n = np.array([-u[1], u[0]]); q = d * (s > 0); a, b = a + q, mm + q - u * 3 * quebrado
        z = [a + n * r, a - n * r] + [b - n * r * (1 - 2 * k / 6.) + u * (4 if k % 2 else -3) * quebrado for k in range(7)]; pol(g, z, '#dff4ff', '#7ab8e0', 2); lin(g, a, b - u * 6, '#8fc8ee', max(2, r // 2))
    im[m] = g[m]; b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#7df3ff')
def suor_f(im, te, pts, n=2):
    """gotinhas de esforço antes da batida."""
    for k, (x, y) in enumerate(pts): u = (te * 1.6 + k * .37) % 1; elp(im, x + (k % 2 * 2 - 1) * 14 * u, y - 14 * u + 26 * u * u, 3, 4, '#ffffff'); elp(im, x + (k % 2 * 2 - 1) * 14 * u, y - 14 * u + 26 * u * u, 2, 3, '#6ad0ff')
