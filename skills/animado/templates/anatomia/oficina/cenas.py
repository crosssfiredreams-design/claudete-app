"""Cenário e corpo do lado de fora: fundos, membros grandes, ferida com sangue escorrendo."""
from base import *

ACO = ['#4a5470', '#7f8aa8', '#aeb9cf', '#dfe8f6', '#ffffff']


def fundo(cs, ate=280): im = np.zeros((FH, FW, 3), np.uint8); degrade(im, 0, ate, cs); im[ate:] = cor(cs[-1]); return im
def morro(im, base_, amp, f, c, c2, ate=FH, fase=0.):
    for x in range(FW): a = int(base_ - amp * sen(x / f + fase) - amp * .4 * sen(x / (f * .37) + fase * 2)); im[a:ate, x] = cor(c); im[a:a + 3, x] = cor(c2)
def salpico(im, y0, y1, cs, n, rng, esp=2):
    for _ in range(n): x, y = int(rng.integers(0, FW)), int(rng.integers(y0, y1)); im[y:y + 1 + int(rng.integers(0, 2)), x:x + esp] = cor(cs[int(rng.integers(0, len(cs)))])
def arvore(im, x, y, r, c=('#1c5a34', '#2f8a4a', '#6cc870'), tronco='#7a4a24'):
    ret(im, x - 4, y, 8, r + 24, tronco, None, None)
    for a, b, q in ((-r * .7, 4, .7), (r * .7, 4, .7), (0, -r * .35, 1)):
        cv2.circle(im, (int(x + a), int(y + b)), int(r * q) + 2, cor(c[0]).tolist(), -1); cv2.circle(im, (int(x + a), int(y + b)), int(r * q), cor(c[1]).tolist(), -1); cv2.circle(im, (int(x + a - r * .25 * q), int(y + b - r * .3 * q)), int(r * q * .5), cor(c[2]).tolist(), -1)
def predio(im, x, y, w, h, c, c2, jan='#ffe9a0'):
    ret(im, x, y, w, h, c, c2)
    for a in range(x + 6, x + w - 8, 14):
        for b in range(y + 10, y + h - 10, 18): ret(im, a, b, 8, 10, jan if (a * 7 + b * 3) % 5 else '#5a7a9a')
def madeira(w, h, rng, cs=('#c98a50', '#dda468', '#b0733c'), veio='#8a5426'): n = ruido(w, h, 42, 2, rng); t = cores(*cs)[np.digitize(n, [.42, .6])]; t[np.abs((n * 9) % 1 - .5) < .06] = cor(veio); return t


def coxa(pele, tons=('#0f4a4a', '#1a6a64', '#2f9488', '#7ad0bc'), borda='#062424', barra=96, meia=None):
    """coxa, joelho e canela de lado; frente para a direita. Borda da coxa em y = 180: x perto de 166."""
    rng = np.random.default_rng(5); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES[pele][0]
    carne(im, al, [(70, -60, 86, 92, 120, 74), (92, 120, 74, 116, 286, 50), (118, 300, 49, 86, 390, 47), (86, 390, 47, 66, 540, 33)], pele, 8, r)
    pintura(im, al & (np.hypot((FX_ - 138) / 24., (FY_ - 300) / 26.) < 1), p[4], .45); pintura(im, al & (np.hypot((FX_ - 144) / 12., (FY_ - 292) / 13.) < 1), p[5], .6); cv2.ellipse(im, (134, 304), (30, 30), 0, 40, 150, cor(p[1]).tolist(), 2); cv2.ellipse(im, (136, 280), (24, 16), 0, 190, 300, cor(p[2]).tolist(), 2)
    for q in ([(60, 200), (82, 270), (90, 300)], [(120, 130), (134, 200), (138, 250)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[2]).tolist(), 1)
    roupa(im, al, [(66, -60, 96, 88, 190, 84)], barra, list(tons), borda)
    if meia: m, l, _ = volume(FW, FH, [(76, 440, 46, 66, 540, 37)], 4); m &= FY_ > 440 + 2 * np.sin(FX_ / 5.); pintar(im, m, l, ['#b8c4dc', '#dce4f2', '#ffffff'], [.35, .6], '#5a6684'); al |= m
    return im, al


def braco(pele, tons=('#7a1a2a', '#b02a3a', '#e04a50', '#ff9080'), borda='#3a0a14', barra=130):
    """braço em pé, com manga em cima. Borda direita em y = 220: x perto de 168."""
    rng = np.random.default_rng(6); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES[pele][0]
    carne(im, al, [(104, -60, 70, 112, 130, 58), (112, 130, 58, 120, 250, 50), (120, 250, 50, 118, 330, 45), (118, 330, 46, 136, 540, 33)], pele, 8, r)
    for q in ([(128, 150), (142, 200), (142, 250)], [(92, 320), (110, 328), (130, 324)], [(96, 330), (108, 336)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[2]).tolist(), 1)
    roupa(im, al, [(100, -70, 92, 110, 220, 72)], barra, list(tons), borda); return im, al


def antebraco(pele, inclina=-32):
    """antebraço deitado que entra pela esquerda. Devolve (sprite, topo(x))."""
    rng = np.random.default_rng(7); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; k = inclina
    carne(im, al, [(-70, 390, 74, 90, 390 + k * .6, 60), (90, 390 + k * .6, 60, 240, 390 + k * 1.5, 42), (240, 390 + k * 1.5, 42, 380, 390 + k * 2, 44)], pele, 8, r); topo = np.array([np.nonzero(al[:, x])[0][0] for x in range(FW)]); p = PELES[pele][0]
    for _ in range(22): x = int(rng.uniform(6, 280)); y = topo[x] + int(rng.uniform(4, 60)); cv2.line(im, (x, y), (x + 7, y - 4), cor(p[2]).tolist(), 1)
    return (im, al), topo


def punho(pele, manga=None, y=330):
    """antebraço deitado com a mão fechada à direita (lê como BRAÇO na hora). Devolve (sprite, topo(x))."""
    rng = np.random.default_rng(9); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES[pele][0]
    carne(im, al, [(-80, y + 14, 70, 60, y + 4, 60), (60, y + 4, 60, 186, y - 6, 38), (186, y - 6, 38, 226, y - 8, 38)], pele, 8, r)
    carne(im, al, [(222, y - 12, 40, 238, y + 2, 42)], pele, 6, r)
    for k in range(4): carne(im, al, [(238, y - 34 + k * 21, 13, 268 - k * 3, y - 32 + k * 21, 12)], pele, 3)
    carne(im, al, [(206, y - 40, 13, 238, y - 50, 12), (238, y - 50, 12, 262, y - 44, 10)], pele, 3); carne(im, al, [(258, y - 47, 5, 266, y - 44, 5)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34')
    for q in ([(196, y - 30), (199, y - 8), (195, y + 14)], [(60, y + 30), (110, y + 22), (160, y + 16)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[2]).tolist(), 1)
    topo = np.where(al.any(0), al.argmax(0), 400)
    if manga:
        m, l, _ = volume(FW, FH, [(-80, y + 14, 82, 34, y + 6, 71)], 5); m &= FX_ < 44 + 3 * np.sin(FY_ / 9.); pintar(im, m, l, manga[:4], [.25, .5, .75], manga[4]); al |= m; im[m & (FX_ > 36 + 3 * np.sin(FY_ / 9.)) & (FX_ < 39 + 3 * np.sin(FY_ / 9.))] = cor(manga[3])
    return (im, al), topo


def dedao(pele):
    """mão que entra pela esquerda com o indicador esticado e unha; topo do dedo perto de y = 326."""
    rng = np.random.default_rng(10); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES[pele][0]
    for y, x in ((424, 30), (404, 70)): carne(im, al, [(-40, y + 14, 34, x, y - 4, 25), (x, y - 4, 25, x + 46, y - 14, 21)], pele, 4)
    carne(im, al, [(-70, 420, 74, 6, 380, 44), (6, 380, 44, 86, 360, 36), (86, 360, 36, 176, 358, 30)], pele, 8, r)
    for a in (0, 7, 14): cv2.line(im, (54 + a, 340 - a // 3), (62 + a, 360 - a // 3), cor(p[1]).tolist(), 1)
    m = volume(FW, FH, [(160, 338, 11, 192, 344, 13)], 4); u = m[0] & al; im[u] = cores('#c97a80', '#eaa8a8', '#f9cfc8', '#ffeae0')[np.digitize(m[1], [.4, .62, .85])][u]; b = u & (cv2.erode(u.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0); im[b] = cor('#8a4a48'); return im, al


def pe(pele, tons=('#1c2f6b', '#2b4796', '#3d63c0', '#5f8ae0'), borda='#101a40', barra=110):
    """pé de lado, dedos para a direita; sola perto de y = 299."""
    rng = np.random.default_rng(8); im, al = vazio(FW, FH); r = (ruido(FW, FH, 1.2, 1.2, rng) - .5) * .1; p = PELES[pele][0]
    carne(im, al, [(84, -60, 46, 90, 150, 37), (90, 150, 37, 88, 262, 42), (84, 268, 42, 150, 266, 33), (96, 214, 42, 176, 252, 36), (176, 256, 34, 236, 274, 27), (236, 274, 26, 272, 285, 17)], pele, 8, r)
    carne(im, al, [(270, 270, 6, 279, 275, 6)], k=2, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34')
    for q in ([(96, 60), (104, 130), (112, 190)], [(140, 214), (170, 234), (206, 250)], [(130, 292), (150, 288), (172, 288)]): cv2.polylines(im, [np.array(q, np.int32)], False, cor(p[1]).tolist(), 1)
    tornozelo(im, al, 108, 200, pele, 10); roupa(im, al, [(80, -60, 60, 85, 170, 54)], barra, list(tons), borda); s = im, al; return tuple(np.concatenate([np.repeat(a[:1], 120, 0), a]) for a in s)


def ferir(s, te, x, y, t0=.3, r=9, desce=70, halo=34, n=4, furos=((0, 0),), marca='#e8907a'):
    """devolve o sprite com a ferida em (x, y): buraco, vermelhidão e sangue escorrendo; antes do acidente (te < 0) só a marca sumindo."""
    im, al = s[0].copy(), s[1]; h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]
    if te < 0:
        f = 1 - rampa(te, -3.3, -2.3)
        if f > 0:
            for a, b in furos: pintura(im, al & (np.hypot((xx - x - a) / (r + 3.), (yy - y - b) / (r + 3.)) < 1), marca, .6 * f)
        return im, al
    if te < t0: return im, al
    v = rampa(te, t0, t0 + 1.2); q = np.hypot((xx - x) / halo, (yy - y) / (halo * .9)); pintura(im, al & (q < 1), '#e8303f', np.clip(1.2 - q, 0, 1) * .7 * v); c = im.copy()
    for a, b in furos:
        cv2.circle(c, (int(x + a), int(y + b)), r + 2, cor('#c41a38').tolist(), -1); cv2.circle(c, (int(x + a), int(y + b)), max(2, r - 2), cor('#4a0614').tolist(), -1)
        for k in range(n):
            L = desce * (1 - .22 * ((k * 3) % 4)) * rampa(te, t0 + .1 + k * .12, t0 + 1.5 + k * .15); x0 = x + a + (k - (n - 1) / 2) * r * .75
            if L > 3 and desce: tubo(c, [(x0 + 1.5 * sen(z / 9 + k), y + b + z) for z in np.arange(0, L, 3)], 4, '#7a0f22', '#d8203a', '#ff8a92')
    im[al] = c[al]; return im, al


def gotas(im, te, x, y, chao, t0=.6, n=5, vento=0):
    """gotas caindo da ferida e poça no chão."""
    if not t0 < te < 15: return
    for k in range(n):
        v = ((te - t0) * 1.4 + k / n) % 1
        if te - t0 > k / n / 1.4: cv2.circle(im, (int(x + vento * v + (k % 3 - 1) * 5), int(y + (chao - y) * v * v)), 3, cor('#d8203a').tolist(), -1)
    e = int(24 * rampa(te, t0 + .5, t0 + 1.8)); e > 3 and cv2.ellipse(im, (int(x + vento), int(chao)), (e, max(2, e // 5)), 0, 0, 360, cor('#b01830').tolist(), -1)


def riscos(im, x, y, w=60, n=6, passo=9, c='#ffffff'):
    """linhas de velocidade à direita do objeto."""
    for k in range(n): a = int(x + (k * 23) % 40); b = int(y + (k - n / 2) * passo); cv2.line(im, (a, b), (a + w - (k * 17) % 30, b), cor(c).tolist(), 2)


def deitar_h(s): return np.rot90(s[0], 1).copy(), np.rot90(s[1], 1).copy()
def treme(te, forca=4, t0=.3): return forca * sen((te - t0) * 70) * math.exp(-(te - t0) * 4) if t0 < te < t0 + 1.4 else 0
def camf(x, y, z=2.3, my=250, mx=150): return [(-4, (x, y, 2.0)), (-2.8, (x, y, 1.8)), (-1.6, (mx, my, 1.0)), (.9, (mx, my, 1.0)), (1.6, (x, y, 1.75)), (2.4, (x, y, z))]
