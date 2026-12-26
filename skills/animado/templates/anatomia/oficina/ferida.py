"""Motor de ferimento: um ou mais furos/cortes que abrem, sangram, recebem cuidado e fecham de baixo para cima.
F = Ferida(T, ponta=[(t, y)...], fim=480, ...); mundo = F.mundo. Extras de cada vídeo entram em antes(im,t,e) e depois(im,t,e)."""
from base import *

CROSTA = t_pedras(W, H, np.random.default_rng(8), 9, 6, ['#7a3420', '#8f4327', '#5f2618', '#a65a34'], '#32110b')
NV = ruido(W, H, 3, 3, np.random.default_rng(12)); NS = ruido(W, H, 4, 13, np.random.default_rng(13))
VERM = ['#c41a38', '#e2354a', '#8a1028', '#f08fb0', '#ffd9a8']


def _anti():
    im = np.zeros((13, 13, 4), np.uint8)
    for e, c in ((4, '#0e4a78'), (2, '#7fe0ff')):
        for a, b in (((6, 12), (6, 6)), ((6, 6), (2, 1)), ((6, 6), (10, 1))): t = im[..., :3].copy(); cv2.line(t, a, b, cor(c).tolist(), e); im[..., :3] = t; al = im[..., 3].copy(); cv2.line(al, a, b, 255, e); im[..., 3] = al
    return im
ANTI = [_anti()] * 2 + [cv2.rotate(_anti(), cv2.ROTATE_180)] * 2


def sujar(s, de, ate, corte=.56, c='#c41a38'):
    """mancha de sangue o sprite entre as alturas de e ate."""
    im, al = s[0].copy(), s[1]; h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]; n = np.tile(NS, (1 + h // H, 1 + w // W))[:h, :w]; m = al & (yy >= de) & (yy < ate) & (n > corte); im[m] = cor(c); im[m & (n > corte + .1)] = cor('#8a1028'); return im, al


def gaze(im, surf, t, t0, t1, xc=165, meia=92, sangue=1.):
    """compressa que desce, aperta e encharca."""
    if not t0 < t < t1: return
    d = 300 * (1 - rampa(t, t0, t0 + .45)) + 330 * rampa(t, t1 - .5, t1); s = surf + 3 - d; esp = 30 + 2 * np.sin(X / 9); m = (YY < s) & (YY >= s - esp) & (np.abs(X - xc) < meia)[None]; im[m] = cor('#f1f3f8')
    for k in (9, 18, 25): im[m & (np.abs(YY - s + k + 1.5 * np.sin(X / 14 + k)) < .8)] = cor('#c3cbdc')
    a = (esp * .8 * rampa(t, t0 + .4, t0 + 2.2) * np.exp(-((X - xc) / (meia * .72)) ** 4) + 3 * np.sin(X / 5)) * sangue; k = m & (YY > s - a); im[k] = cor('#c8203c'); im[k & ((XX + YY) % 4 == 0)] = cor('#8a1028'); k = m & (YY > s - a - 5) & ~k & ((XX + YY) % 2 == 0) & (a > 3)[None]; im[k] = cor('#e88a98')
    b = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#5a6684')


def pontos(im, topo, t, t0, t1, xs=(165,), meia=36, fundo=70):
    """ponto de costura visto de lado: a linha desce de um lado e sobe do outro."""
    if not t0 < t < t1: return
    u = rampa(t, t0, t0 + .9)
    for xc in xs:
        q = [(xc + meia * cos(pi * (1 - v)), topo[int(np.clip(xc + meia * cos(pi * (1 - v)), 0, W - 1))] + fundo * sen(pi * v)) for v in np.linspace(0, u, max(2, int(26 * u)))]; tubo(im, q, 4, '#0a1a3a', '#4a8af0', '#cfe4ff')
        if u >= 1: tubo(im, [(xc - meia, topo[xc - meia] - 1), (xc, topo[xc] - 4), (xc + meia, topo[xc + meia] - 1)], 4, '#0a1a3a', '#4a8af0', '#cfe4ff'); [tubo(im, [(xc, topo[xc] - 5), (xc + a, topo[xc] - 22)], 3, '#0a1a3a', '#4a8af0', None) for a in (-12, 11)]; cv2.circle(im, (xc, int(topo[xc] - 5)), 5, cor('#0a1a3a').tolist(), -1); cv2.circle(im, (xc, int(topo[xc] - 5)), 3, cor('#7ab0ff').tolist(), -1)


def _ser():
    im, al = vazio(90, 330); tubo(im, [(45, 190), (45, 326)], 5, '#2b3346', '#dfe8f6', '#ffffff'); al |= im.any(2); carne(im, al, [(45, 10, 25, 45, 160, 25)], k=2, tons=['#7ab0cc', '#b8dcec', '#e4f6ff', '#ffffff'], borda='#1c3a50'); im[70:176, 24:67][al[70:176, 24:67]] = cor('#ffd84a'); im[70:176, 30:36] = cor('#fff2a0'); im[70:73, 22:69] = cor('#1c3a50')
    for y in range(84, 174, 14): im[y:y + 2, 52:66] = cor('#1c3a50')
    carne(im, al, [(45, 188, 11, 45, 196, 9)], k=1, tons=['#4a7a9a', '#7ab0cc', '#b8dcec'], borda='#1c3a50'); return im, al
SER = _ser()
def seringa(im, t, t0, t1, x, y):
    """agulha que desce até (x, y)."""
    if t0 < t < t1: por(im, SER, x - 45, y - 326 + float(chaves(t, [(t0, -420), (t0 + .5, 0), (t1 - .5, 0), (t1, -440)])))


def sangue_topo(im, t, topo, h, xc, meia, cels, spr=HEM):
    """monte de sangue acima da pele."""
    if h < 1: return
    g = h * np.exp(-np.abs((X - xc) / meia) ** 3.4) * (1 + .12 * np.sin(X / 7 + t * 2)); m = (YY >= topo - g) & (YY < topo + 2) & (g > 1.5)[None]; encher(im, t, m, cels, spr, 1, 1, '#b01830', '#5a0a18')


class Ferida:
    def __init__(s, T, ponta, fim, xs=(165,), larg=14, boca=1.5, bico=40, entra=4.05, estica=44, obj=None, pega=(0, 0), some=99., cav=None, fecha=None, nivel=None, jorro=None, incha=9, dor_=(4.1, 8.), cura=(17.4, 24.), antes=None, depois=None, seed=5, neu=6, mac=4, casca=True, frente=None, topo_extra=None):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); r = np.random.default_rng(seed); g = np.arange(0, 30.02, .01); s.cum = np.maximum.accumulate([float(chaves(u, ponta)) for u in g])
        a = max(8, int(min(xs) - larg * 3.4)); b = min(W - 8, int(max(xs) + larg * 3.4)); s.cel = monte(r, a, b, 224, fim + 4, 7.8, 6.2); s.cel2 = monte(r, 20, W - 20, 110, 262, 7.8, 6.2); n = len(xs); sp = fim - 246
        s.plq = [(xs[k % n], r.choice([-1, 1]), r.uniform(0, 1), r.uniform(0, 1), int(r.integers(0, 6))) for k in range(46 + 14 * n)]; s.fio = [(xs[k % n], r.uniform(.03, .93), r.uniform(-.1, .1), r.uniform(2, 9), r.uniform(0, 1)) for k in range(int(26 + sp * n / 9))]
    def hw(s, y, x=None): f = 1 - np.clip((y - 246) / (.42 * (s.fim - 246)), 0, 1); return s.larg * (1 + (s.boca - 1) * f ** 1.5) * np.clip((s.fim + 2 - y) / s.bico, 0, 1) ** .6
    def mundo(s, t):
        T, xs, fim = s.T, s.xs, s.fim; tip = float(chaves(t, s.ponta)); furou = t > s.entra; prof = min(s.cum[int(t * 100)], fim); k = (float(chaves(t, s.cav)) if s.cav else 1.) * (float(chaves(t, s.fecha)) if s.fecha else 1.)
        d0 = max(0, min(tip + 2 - 240, s.estica)) * (1 - .8 * rampa(t, s.entra, s.entra + .22)) * (1 - rampa(t, s.entra + .4, s.entra + 1.2)); d = d0 * np.max([np.exp(-np.abs((X - x) / (s.larg + 24.)) ** 1.6) for x in xs], 0); xc = int(np.mean(xs))
        inch = s.incha * rampa(t, s.entra + 1, s.entra + 4) * (1 - rampa(t, 17, 22.5)) * np.exp(-((X - xc) / (80. + (max(xs) - min(xs)) / 2)) ** 2); topo = T.sup + d - inch + (s.topo_extra(t) if s.topo_extra else 0)
        M = Mapa(T.im, [T.sup, T.epi, T.gord, T.fun, 600], [topo, T.epi + d * .85 - inch * .75, T.gord + d * .4 - inch * .2, T.fun + d * .12, 600]); im = M.im; c0, c1 = s.cura; cura = float(chaves(t, [(c0, fim + 4), (c1 - .6, 244), (c1, 222)])) if t > c0 else 999.; aberto = furou and t < c1
        e = dict(topo=topo, tip=tip, cura=cura, M=M, prof=prof, k=k); hwm = s.hw(YY.astype(float)) * k * np.clip((prof + 2 - YY) / s.bico, 0, 1) ** .5 + (NV - .5) * 5 if aberto else None; bur = np.zeros((H, W), bool); cheia = bur.copy()
        if aberto:
            for x in xs: cheia |= np.abs(XX - x) < hwm
            cheia &= (YY >= topo - 1) & (YY < prof); bur = cheia & (YY < cura)
        larg = s.larg * k * 1.1; corrente(im, t, M, T.vy, fora=(min(xs) - larg - 4, max(xs) + larg + 4) if aberto and cura > T.vy(165) and prof > T.vy(165) and len(xs) == 1 else None); dor(im, t, *s.dor_, M, T.ny, xc)
        if furou: v = rampa(t, s.entra, s.entra + 2.5) * (1 - rampa(t, 18, 23.4)); pintura(im, YY >= topo, '#ff3048', np.clip(1.15 - np.hypot((XX - xc) / (70. + s.larg * 2 + (max(xs) - min(xs)) / 2), (YY - 300) / (max(110., fim - 230))), 0, 1) * .5 * v)
        if t > c0: pintura(im, cheia & (YY >= cura) if aberto else np.max([np.abs(XX - x) < s.hw(YY.astype(float)) for x in xs], 0) & (YY >= topo) & (YY < fim), '#ffb4c0', .5 * (1 - rampa(t, c1, 26)))
        if s.antes: s.antes(im, t, e)
        if aberto:
            b = (cv2.dilate(bur.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~bur & (YY > topo); im[b & (YY < cura)] = cor('#8a1c38'); im[bur] = cor('#4a0818')
            q = s.nivel or [(s.entra + .1, fim), (s.entra + 1.5, 262), (9, 246)]; nv = float(chaves(t, q)); seco = t > 16.4; encher(im, t, bur & (YY > np.maximum(nv, topo - 1)), s.cel, HEM_SECA if seco else HEM, 1, 1 - rampa(t, 14, 15.4), '#5a1420' if seco else '#8a1028')
            if not seco: r = im[bur & (YY > nv)]
        if s.jorro and t < 14: sangue_topo(im, t, topo, float(chaves(t, s.jorro)), xc, s.larg * s.boca + 26 + (max(xs) - min(xs)) / 2 + .5 * float(chaves(t, s.jorro)), s.cel2)
        if t > 13.2 and aberto:
            yy = lambda h: 248 + h * (fim - 262)
            for x, h, dh, c, f in s.fio:                                     # teia de fibrina de parede a parede
                y1, y2 = yy(h), yy(min(.95, max(0, h + dh))); u = rampa(t, 14.5 + f * 1.5, 15.1 + f * 1.5)
                if u > 0 and max(y1, y2) < cura - 4: a, b2 = x - s.hw(y1) * k, x + s.hw(y2) * k; tubo(im, [(mistura(a, b2, w * u), mistura(y1, y2, w * u) + c * sen(w * u * pi)) for w in np.linspace(0, 1, 8)], 1, '#8a4a3a', '#ffeeb8' if t < 18 else '#e0b888', None)
            for x, l, h, f, g in s.plq:
                u = rampa(t, 13.3 + f * 1.2, 14 + f * 1.2); y = yy(h); 0 < u and y < cura - 4 and colar(im, PLAQ[g], x + l * s.hw(y) * k * mistura(.1, .86, u), mistura(y - 60, y, u))
            if s.casca and t > 16:
                u = rampa(t, 16, 17.2) * (1 - rampa(t, c1 - .9, c1 - .1))
                for x in xs: w = s.hw(246.) * k + 7; m = (np.abs(XX - x) < w) & (YY >= topo - 5 * u) & (YY < topo + 12 * u); im[m] = CROSTA[m]; im[m & (YY < topo - 5 * u + 1.5)] = cor('#d08a58')
        if s.obj and t < s.some:
            for x in xs: por(im, s.obj2 if hasattr(s, 'obj2') and t > s.entra + .15 else s.obj, x - s.pega[0], tip - s.pega[1])
        if s.frente: s.frente(im, t, e)
        lascas(im, t, s.entra, 40, xc, 246, VERM, 1.1, .8, larg=int(14 + (max(xs) - min(xs)) / 2))
        for j in range(s.neu):
            x = xs[j % len(xs)]; l = 1 if (j // len(xs)) % 2 else -1; y = mistura(280, min(fim - 20, 460), (j + .5) / s.neu); w = s.hw(y) + 9; xv = float(np.clip(x + l * 90, 14, W - 14)); ator(im, t, NEU, [(15. + j * .1, (xv, T.vy(xv))), (16.1 + j * .1, (x + l * w, y)), (18.2, (x + l * w * .6, y - 6)), (19.4, (xv, T.vy(xv)))], 7, j)
        for j in range(s.mac): x = xs[j % len(xs)]; l = -1 if j % 2 else 1; y = mistura(290, min(fim - 24, 450), (j + .5) / s.mac); xv = float(np.clip(x + l * 110, 14, W - 14)); ator(im, t, MAC, [(15.6 + j * .15, (xv, T.vy(xv))), (17., (x + l * s.hw(y) * .5, y)), (18.8, (x - l * s.hw(y) * .4, y - 26)), (20.2, (xv, T.vy(xv)))], 6, j)
        for j in range(7): x = xs[j % len(xs)]; l = 1 if j % 2 else -1; a = c0 + .2 + j * (c1 - c0 - 2.6) / 7; y = float(mistura(fim - 8, 270, j / 6.)); w = s.hw(y) + 6; ator(im, t, FIBR, [(a, (x + l * (w + 60), y + 16)), (a + .7, (x + l * w * .7, y)), (a + 1.9, (x + l * w * .5, y - 14)), (a + 2.8, (x + l * (w + 64), y))], 3, j)
        if s.depois: s.depois(im, t, e)
        return im, e


# ------------------------------------------------------------ atalhos de montagem
def em(x, dy=10): return lambda e, t: (x, e['topo'][x] + dy)
def cura_etiq(fim, final, x=165, nomes=None):
    n = nomes or [('PLAQUETAS', 'GRUDAM NAS BORDAS'), ('FIBRINA', 'COSTURA O BURACO'), ('MACRÓFAGOS', 'FAZEM A FAXINA'), ('FIBROBLASTOS', 'TECEM DE BAIXO'), ('PELE NOVA', 'FECHA POR ÚLTIMO')]
    y = [(13.6, 14.9), (15.0, 16.6), (16.8, 18.5), (18.9, 20.7), (21.4, 23.2)]; p = [em(x - 8, 40), em(x, 54), (x + 6, min(fim - 40, 340)), lambda e, t: (x, min(e['cura'], fim - 10) + 6), em(x, 8)]; l = [(20, 404), (20, 404), (20, 84), (20, 84), (20, 84)]
    return [(a, b, *n[k], *l[k], p[k]) for k, (a, b) in enumerate(y)] + [(24.0, 25.85, *final, 20, 404, em(x, 10))]
CURA_SOM = [(13.4, 'plaq', 1, 1.5), (14.8, 'fios', 1, 1.5), (16.6, 'nhac', 1), (17.2, 'nhac', .9), (17.9, 'nhac', .8), (18.4, 'cresce', 1, 4.9), (23.4, 'sobe', .9), (24.1, 'pronto', 1)]
def camera_ferida(fim, perto=1.35, xc=165): m = min(420, (240 + fim) / 2); return [(2.2, (xc, 340, 1.2)), (3.0, (xc, 320, 1.0)), (3.9, (xc, 270, 1.4)), (4.8, (xc, m, 1.2)), (6.2, (xc, m, perto)), (7.6, (xc, 310, 1.0)), (9.2, (xc, 300, 1.0)), (11.2, (xc, 290, 1.05)), (13.2, (xc, 300, 1.1)), (14.6, (xc, 310, 1.45)), (16.6, (xc, m, 1.25)), (19.0, (xc, m, 1.2)), (21.6, (xc, 310, 1.4)), (24.2, (xc, 310, 1.12)), (26.2, (xc, 340, 1.0))]
RELOGIO_CURA = [(16.4, '>>', 'HORAS'), (18.6, '>>', 'DIA 3'), (21.2, '>>', 'SEMANA 1'), (99, '>>', 'SEMANA 3')]
