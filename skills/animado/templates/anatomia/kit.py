"""Kit do estilo Anatomia: texturas de tecido, células, volume em tons chapados, câmera e letreiros.
Tudo é desenhado num mundo de pixels grandes e ampliado sem suavizar. Serve para qualquer vídeo da série."""
import math
import os
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from computador import abrir_fonte

SW, SH = 270, 480                      # tela em pixels grandes (x4 = 1080x1920)


def cor(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


def cores(*hs): return np.stack([cor(h) for h in hs])


def rampa(t, a, b):
    """0 antes de a, 1 depois de b, suave no meio."""
    if b <= a: return float(t >= b)
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def linear(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def mistura(a, b, u): return a + (b - a) * u


def chaves(t, ks):
    """ks = [(tempo, valor ou tupla)], com aceleração suave entre as chaves."""
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b: return mistura(np.array(va, float), np.array(vb, float), rampa(t, a, b))
    return np.array(ks[-1][1], float)


# ------------------------------------------------------------------ texturas
def voronoi(w, h, pts, ex=1.0, ey=1.0):
    """distância à 1ª e 2ª semente, índice da 1ª e vetor até ela. ex/ey achatam as células."""
    yy, xx = np.mgrid[0:h, 0:w]
    d, i = cKDTree(pts * [ex, ey]).query(np.stack([xx.ravel() * ex, yy.ravel() * ey], 1), k=2)
    i0 = i[:, 0].reshape(h, w)
    return d[:, 0].reshape(h, w), d[:, 1].reshape(h, w), i0, xx - pts[i0, 0], yy - pts[i0, 1]


def malha(w, h, px, py, tremor, rng):
    pts = []
    for j, y in enumerate(np.arange(-py, h + py, py)):
        for x in np.arange(-px, w + px, px):
            pts.append((x + (px / 2 if j % 2 else 0) + rng.uniform(-1, 1) * tremor, y + rng.uniform(-1, 1) * tremor))
    return np.array(pts)


def t_celulas(w, h, rng, px=12, py=10):
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, px, py, 1.6, rng))
    tons = cores('#f08fb0', '#f7a3bf', '#e883a8')
    im = tons[rng.integers(0, 3, i.max() + 1)[i]]
    im[dy > 2.6] = cor('#d86c98')
    im[(d1 < 3.3)] = cor('#ffd0dc')
    im[(d1 < 2.3)] = cor('#a13366')
    im[(d1 < 1.1)] = cor('#6e1c4c')
    im[d2 - d1 < 1.5] = cor('#a83f73')
    return im


def t_basais(w, h, rng):
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, 7.5, 14, .8, rng), 1.0, .55)
    im = cores('#a8326f', '#b93d7a', '#98295f')[rng.integers(0, 3, i.max() + 1)[i]]
    im[(dx < -1.2)] = cor('#cf5a92')
    im[np.hypot(dx * 1.2, dy * .6) < 1.9] = cor('#4d1240')
    im[d2 - d1 < 1.2] = cor('#641a4c')
    return im


def t_casca(w, h, rng):
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, 14, 3.6, 1.0, rng), .28, 1.0)
    im = cores('#e8b878', '#f2c98c', '#dca765')[rng.integers(0, 3, i.max() + 1)[i]]
    im[dy < -.9] = cor('#ffe3b0')
    im[d2 - d1 < .8] = cor('#a8683f')
    return im


def ruido(w, h, sx, sy, rng):
    n = gaussian_filter(rng.standard_normal((h, w)), (sy, sx), mode='wrap')
    return (n - n.min()) / (n.max() - n.min())


def t_derme(w, h, rng, base='#cc6a8c'):
    im = np.empty((h, w, 3), np.uint8); im[:] = cor(base)
    n = ruido(w, h, 16, 7, rng)
    im[n > .56] = cor('#d67a98'); im[n < .4] = cor('#be5c82')
    f = np.abs((n * 9) % 1 - .5)
    quebra = ruido(w, h, 9, 5, rng)
    im[(f < .05) & (quebra > .5)] = cor('#eda3b8')
    im[(f > .47) & (quebra < .45)] = cor('#a34873')
    return im


def t_gordura(w, h, rng, p=23):
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, p, p * .8, 4.5, rng))
    ang = rng.uniform(-.5, .5, i.max() + 1)[i]
    a = np.arctan2(dy, dx) + ang
    im = np.empty((h, w, 3), np.uint8); im[:] = cor('#e2b04c')
    im[(a > -2.7) & (a < -1.1)] = cor('#ffe28a')
    im[(a > -1.1) & (a < 0.2)] = cor('#f3c863')
    im[(a > .2) & (a < 1.7)] = cor('#bb8130')
    im[d1 < 4.2] = cor('#f3c863')
    b = d2 - d1
    im[b < 5.2] = cor('#8d5426'); im[b < 4.0] = cor('#b9607c'); im[b < 1.3] = cor('#d58a9e')
    return im


def t_osso(w, h, rng):
    im = np.empty((h, w, 3), np.uint8); im[:] = cor('#efe2c4')
    n = ruido(w, h, 40, 2.4, rng)
    im[n > .58] = cor('#fbf3dd'); im[n < .4] = cor('#dcc9a2')
    im[np.abs((n * 8) % 1 - .5) < .05] = cor('#c9b288')
    for _ in range(w * h // 520):                       # lacunas
        x, y, c = rng.integers(0, w), rng.integers(3, h - 3), rng.integers(3, 7)
        cv2.line(im, (int(x), int(y)), (int(x + c), int(y)), cor('#6b4636').tolist(), 1)
        im[min(h - 1, y + 1), x:x + c] = cor('#fff8e6')
    for x in range(35, w, 92):                          # ósteons
        y = int(rng.integers(h // 3, 2 * h // 3))
        for r in (15, 11, 7): cv2.ellipse(im, (x, y), (r, r // 2), 0, 0, 360, cor('#c2a87c').tolist(), 1)
        cv2.ellipse(im, (x, y), (4, 2), 0, 0, 360, cor('#9c1f3c').tolist(), -1)
    return im


def t_esponja(w, h, rng):
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, 25, 19, 6, rng))
    im = cores('#5a0f28', '#6d1530', '#4a0a22')[rng.integers(0, 3, i.max() + 1)[i]]
    im[(dy > 3)] = cor('#7f1f3a')
    g = rng.random(i.max() + 1)[i] < .3
    im[g & (np.hypot(dx + 2, dy) < 4.5)] = cor('#d9983f')
    im[g & (np.hypot(dx + 3, dy + 1.5) < 1.8)] = cor('#ffdf92')
    b = d2 - d1
    im[b < 7.5] = cor('#3a0819'); im[b < 6.3] = cor('#cdb68e'); im[b < 4.4] = cor('#f3e8cd')
    return im


def t_pedras(w, h, rng, px, py, tons, borda):
    """pedrinhas facetadas (asfalto)."""
    d1, d2, i, dx, dy = voronoi(w, h, malha(w, h, px, py, px * .28, rng), 1, px / py)
    k = rng.integers(0, len(tons), i.max() + 1)[i]
    im = cores(*tons)[k].astype(int)
    im[(dy * px / py - dx * .6) < -px * .16] += 26
    im[(dy * px / py - dx * .6) > px * .2] -= 24
    im = np.clip(im, 0, 255).astype(np.uint8)
    im[d2 - d1 < max(1.1, px * .11)] = cor(borda)
    return im


def tubo(im, pts, esp, borda, meio, luz):
    p = np.round(np.array(pts)).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(im, [p], False, cor(borda).tolist(), esp + 2)
    cv2.polylines(im, [p], False, cor(meio).tolist(), esp)
    if luz: cv2.polylines(im, [p - [[[max(1, esp // 4), 0]]]], False, cor(luz).tolist(), 1)


# ------------------------------------------------------------------ sprites
def sprite(linhas, paleta):
    h, w = len(linhas), max(map(len, linhas)); s = np.zeros((h, w, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, c in enumerate(l):
            if c in paleta: s[y, x, :3] = cor(paleta[c]); s[y, x, 3] = 255
    return s


def sprite_forma(w, h, f, borda):
    """f(x, y) -> (dentro, cor) em arrays; ganha contorno de 1 px."""
    yy, xx = np.mgrid[0:h, 0:w]
    d, c = f(xx - (w - 1) / 2, yy - (h - 1) / 2)
    d = d.astype(np.uint8); s = np.zeros((h, w, 4), np.uint8); s[..., :3] = c; s[..., 3] = d * 255
    b = (d > 0) & (cv2.erode(d, np.ones((3, 3), np.uint8), borderValue=0) == 0)
    s[b, :3] = cor(borda)
    return s


def hemacia(ang, seco=0.0):
    def f(x, y):
        a, b = x * math.cos(ang) + y * math.sin(ang), -x * math.sin(ang) + y * math.cos(ang)
        d = (a / 4.4) ** 2 + (b / 3.3) ** 2 <= 1
        c = np.empty(x.shape + (3,), np.uint8); c[:] = cor('#c41a38')
        c[y > 1] = cor('#96102c'); c[np.hypot(a, b) < 1.3] = cor('#8a0d28'); c[(y < -1) & (x < 1)] = cor('#f2697a')
        return d, c
    s = sprite_forma(10, 10, f, '#4d0619')
    if seco: s[..., :3] = (s[..., :3] * (1 - seco) + cor('#5b2418') * seco * (.55 + s[..., :1] / 330.)).clip(0, 255)
    return s


def estrela(r, pontas, dentro, borda, claro, meio, escuro, nucleo=None, giro=0.0, irregular=0.0, achat=1.0):
    n = int(r * 2 + 3)
    def f(x, y):
        y = y / achat; a = np.arctan2(y, x) + giro; q = np.hypot(x, y)
        raio = r * (dentro + (1 - dentro) * (.5 + .5 * np.cos(a * pontas)) + irregular * np.sin(a * 2 + 1.3))
        c = np.empty(x.shape + (3,), np.uint8); c[:] = cor(meio)
        c[(x + y) > r * .35] = cor(escuro); c[(x + y) < -r * .25] = cor(claro)
        if nucleo:
            c[np.hypot(x * .8, y) < r * .42] = cor(borda); c[np.hypot(x * .8, y) < r * .33] = cor(nucleo)
        return q <= raio, c
    return sprite_forma(n, n, f, borda)


def colar(im, s, x, y, alfa=1.0):
    """cola o sprite centrado em (x, y), recortando nas bordas."""
    h, w = s.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    a, b, c, d = max(0, x0), max(0, y0), min(im.shape[1], x0 + w), min(im.shape[0], y0 + h)
    if a >= c or b >= d: return
    p = s[b - y0:d - y0, a - x0:c - x0]; m = p[..., 3] > 0
    r = im[b:d, a:c]
    r[m] = p[..., :3][m] if alfa >= 1 else (r[m] * (1 - alfa) + p[..., :3][m] * alfa).astype(np.uint8)


# ------------------------------------------------------------------ volume em tons chapados
def volume(w, h, capsulas, k=7.0):
    """capsulas = [(x1, y1, r1, x2, y2, r2)]. Devolve máscara e luz 0..1 (somente os tons, sem cor)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    soma = np.zeros((h, w), np.float32); perto = np.full((h, w), 1e9, np.float32)
    for x1, y1, r1, x2, y2, r2 in capsulas:
        vx, vy = x2 - x1, y2 - y1
        u = np.clip(((xx - x1) * vx + (yy - y1) * vy) / max(1e-6, vx * vx + vy * vy), 0, 1)
        r = r1 + (r2 - r1) * u; d = np.hypot(xx - x1 - vx * u, yy - y1 - vy * u)
        soma += np.exp(np.clip((r - d) / k, -30, 30)); perto = np.minimum(perto, d - r)
    dist = k * np.log(soma + 1e-9)                       # > 0 dentro, união macia
    m = dist > 0
    z = np.sqrt(np.clip(dist, 0, 34) * (68 - np.clip(dist, 0, 34)))
    z = gaussian_filter(z, 1.6)
    gy, gx = np.gradient(z); n = np.sqrt(gx * gx + gy * gy + 1)
    luz = (-gx * -.50 + -gy * -.62 + .60) / n            # luz do alto, à esquerda
    return m, np.clip(luz, 0, 1), dist


def pintar(im, m, luz, tons, cortes, borda=None):
    """tons do escuro para o claro; cortes tem um valor a menos."""
    im[m] = cores(*tons)[np.digitize(luz, cortes)][m]
    if borda:
        d = m.astype(np.uint8); b = (d > 0) & (cv2.erode(d, np.ones((3, 3), np.uint8), borderValue=1) == 0)
        im[b] = cor(borda)


# ------------------------------------------------------------------ câmera e letreiros
def camera(mundo, cx, cy, z, ox=0, oy=0):
    """recorta o mundo em 540x960 sem suavizar; ox/oy = tremida em pixels grandes."""
    h, w = mundo.shape[:2]
    xs = np.clip(((np.arange(540) + .5) / 2 - SW / 2) / z + cx + ox, 0, w - 1).astype(int)
    ys = np.clip(((np.arange(960) + .5) / 2 - SH / 2) / z + cy + oy, 0, h - 1).astype(int)
    return mundo[ys[:, None], xs[None]]


def na_tela(x, y, cam): return ((x - cam[0]) * cam[2] + SW / 2, (y - cam[1]) * cam[2] + SH / 2)


_f = {}
ESC = {8: 3, 16: 3}                    # tamanho de cada pixel da letra (em meios pixels grandes)


def texto(im, x, y, s, c='#ffffff', tam=8, fundo='#050708'):
    """escreve em pixels grandes na imagem 540x960 (cada pixel da fonte = 2x2)."""
    if not s: return 0
    if tam not in _f: _f[tam] = abrir_fonte('Silkscreen-Regular.ttf', tam)
    m = np.array(_f[tam].getmask(s, mode='1')).reshape(_f[tam].getmask(s, mode='1').size[::-1]) > 0
    topo = _f[tam].getbbox(s)[1]
    h, w = m.shape; g = np.zeros((h + 2, w + 2), np.uint8); g[1:-1, 1:-1] = m
    halo = cv2.dilate(g, np.ones((3, 3), np.uint8)) > 0
    e = ESC[tam]; g = np.repeat(np.repeat(g > 0, e, 0), e, 1); halo = np.repeat(np.repeat(halo, e, 0), e, 1)
    X, Y = int(x * 2) - e, int(y * 2) + topo * e - e
    a, b, c2, d = max(0, X), max(0, Y), min(im.shape[1], X + g.shape[1]), min(im.shape[0], Y + g.shape[0])
    if a < c2 and b < d:
        r = im[b:d, a:c2]
        r[halo[b - Y:d - Y, a - X:c2 - X]] = cor(fundo); r[g[b - Y:d - Y, a - X:c2 - X]] = cor(c)
    return w


def largura(s, tam=8):
    if tam not in _f: _f[tam] = abrir_fonte('Silkscreen-Regular.ttf', tam)
    return _f[tam].getlength(s) * ESC[tam] / 2


def risco(im, x1, y1, x2, y2, c='#ffffff', esp=1):
    cv2.line(im, (int(x1 * 2), int(y1 * 2)), (int(x2 * 2), int(y2 * 2)), cor('#050708').tolist(), esp * 2 + 2)
    cv2.line(im, (int(x1 * 2), int(y1 * 2)), (int(x2 * 2), int(y2 * 2)), cor(c).tolist(), esp * 2)


def relogio(im, modo, s):
    """modo: '>' lento, '>>' avanço, '<<' volta."""
    x, y = 20, 56
    for k in range(len(modo)):
        for i in range(4):
            c = i if modo[0] == '>' else 3 - i
            X = (x + c + k * 6) * 2; Y0, Y1 = (y + i) * 2, (y + 8 - i) * 2
            Y0, Y1 = ((y + i) * 2, (y + 8 - i) * 2)
            im[Y0:Y1, X:X + 2] = 255
    texto(im, x + len(modo) * 6 + 4, y - 4, s)


def etiqueta(im, cam, t, t0, t1, nome, faz, lx, ly, ax, ay):
    """nome branco + função amarela digitados, com linha até o alvo (ax, ay no mundo)."""
    if not t0 <= t < t1: return
    n = int((t - t0) * 60); px, py = na_tela(ax, ay, cam)
    larg = max(largura(nome), largura(faz)); base = ly + 33; lx = min(lx, 260 - larg)
    meio = min(max(px, lx + 4), lx + larg - 4); u = rampa(t, t0, t0 + .22)
    if py < ly: base = ly - 2
    risco(im, px + (meio - px) * (1 - u) * 0, py, mistura(px, meio, u), mistura(py, base, u))
    im[int(py * 2) - 4:int(py * 2) + 4, int(px * 2) - 4:int(px * 2) + 4] = 255
    im[int(py * 2) - 2:int(py * 2) + 2, int(px * 2) - 2:int(px * 2) + 2] = 5
    v = min(1, (t - t0) * 6); a = im[int(ly * 2):int(ly * 2) + 66, int(lx * 2) - 12:int(lx * 2 - 12 + (larg * 2 + 22) * v)]
    a[:] = (a * .22 + np.array([5, 8, 18]) * .78).astype(np.uint8)
    texto(im, lx, ly, nome[:n]); texto(im, lx, ly + 14, faz[:max(0, n - len(nome))], '#ffcf4a')


def mira(im, x, y, r, c='#b8ffd9'):
    for sx in (-1, 1):
        for sy in (-1, 1):
            risco(im, x + sx * r, y + sy * r, x + sx * r * .5, y + sy * r, c)
            risco(im, x + sx * r, y + sy * r, x + sx * r, y + sy * r * .5, c)
