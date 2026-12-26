"""Base comum dos vídeos de anatomia: tecido em camadas que estica, abre e fecha; elenco de células; objetos; câmera; montagem.
Cada vídeo é um arquivo (v03_bolha.py...) com: cena(te), CAM_FORA, ALVO, mundo(t), CAM, RELOGIO, ETIQ, AVISO, SONS, MUSICA."""
import math
import cv2
import numpy as np
from kit import *

DUR = 30.0
W, H = 330, 700                       # mundo de dentro (SUP perto de 240: sobra ar para os objetos)
FW, FH = 300, 500                     # mundo de fora
X = np.arange(W); YY, XX = np.mgrid[0:H, 0:W]
FY_, FX_ = np.mgrid[0:FH, 0:FW]
sen, cos, pi = math.sin, math.cos, math.pi
PELES = {'morena': (['#5e2c22', '#84422e', '#a75c3c', '#c67b50', '#dd9a6a', '#f0b988'], '#3a1712'),
         'clara': (['#8a4638', '#b56a50', '#d9936c', '#eeb288', '#f9cfa8', '#ffe6cb'], '#54261e'),
         'negra': (['#2c1613', '#47251b', '#643726', '#824d34', '#9f6646', '#bf885f'], '#1a0b0a')}
CORT = [.17, .36, .56, .76, .925]


def _ar():
    c = ['#0d1830', '#122242', '#182c54', '#203864']; im = np.empty((H, W, 3), np.uint8)
    for y in range(H):
        f = min(2.99, max(0, (y - 60) / 62)); k = int(f); im[y] = cor(c[k])
        if f - k > .7: im[y, (y % 2)::2] = cor(c[k + 1])
    return im
AR = _ar()


# ------------------------------------------------------------ tecido
def t_musculo(w, h, rng, p=13):
    yy, xx = np.mgrid[0:h, 0:w]; on = yy + 3 * np.sin(xx / 37) + 1.4 * np.sin(xx / 13 + 2); f = on / p; k = np.floor(f).astype(int); q = f - k
    im = cores('#b5384c', '#c4445a', '#a83048')[k % 3]; lst = (xx + (k * 3) + (2 * np.sin(q * 3)).astype(int)) % 6 < 2
    im[lst] = cor('#8c2440'); im[(q > .15) & (q < .34) & ~lst] = cor('#e67a86'); im[q > .84] = cor('#5c1230'); im[q < .1] = cor('#7a1c3a')
    for _ in range(w * h // 900):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h)); cv2.ellipse(im, (x, y), (4, 2), 0, 0, 360, cor('#3f1450').tolist(), -1); im[y, x] = cor('#a878d0')
    return im


class Tecido:
    """pele em camadas. sup = altura da superfície; casca, epi, derme, gord = espessuras; fundo = 'osso' ou 'musculo'."""
    def __init__(s, seed, sup=240, casca=12, epi=54, derme=112, gord=74, fundo='osso', suor=(30, 304), vaso=126, nervo=176, papila=8, alcas=True, esp_vaso=19):
        r = np.random.default_rng(seed); s.r = r
        s.sup = sup + 3 * np.sin(X / 31 + seed) + 1.4 * np.sin(X / 9 + 1); s.epi = s.sup + epi + papila * np.sin(X / 6.6); s.casca = s.sup + casca
        s.gord = sup + epi + derme + 7 * np.sin(X / 27 + 2); s.fun = s.gord + gord + 3 * np.sin(X / 40); s.y0 = sup
        s.vy = lambda x, a=sup + vaso: a + 8 * math.sin(x / 34); s.ny = lambda x, a=sup + nervo: a + 6 * math.sin(x / 26)
        im = t_derme(W, H, r); n = ruido(W, H, 5, 3, r); im[(YY > s.epi) & (YY < s.epi + 26) & (n > .5)] = cor('#e08ba2')
        for _ in range(66):
            x, y, L, f = r.uniform(-10, W), r.uniform(sup + epi + 34, sup + epi + derme - 8), r.uniform(20, 55), r.uniform(0, 6)
            tubo(im, [(x + L * u, y + 4 * sen(f + u * 5)) for u in np.linspace(0, 1, 9)], 1, '#a34873', '#f3bcc8', None)
        g = t_gordura(W, H, r); m = YY > s.gord; im[m] = g[m]; im[m & (YY < s.gord + 2)] = cor('#8d3f63')
        if fundo == 'osso':
            m = YY > s.fun; im[m] = cor('#e8b85a'); im[m & (YY < s.fun + 2)] = cor('#8a4a24'); im[m & (np.abs(YY - s.fun - 5) < 1) & (XX % 7 < 5)] = cor('#fff0a8')
            o = t_osso(W, H, r); m = YY > s.fun + 9; im[m] = o[m]; im[m & (YY < s.fun + 11)] = cor('#9c7a50'); e = t_esponja(W, H, r); m = YY > s.fun + 64 + 5 * np.sin(X / 23); im[m] = e[m]
        else:
            m = YY > s.fun; im[m] = cor('#d7dcec'); im[m & (YY < s.fun + 2)] = cor('#6f6a94'); o = t_musculo(W, H, r); m = YY > s.fun + 6; im[m] = o[m]; im[m & (YY < s.fun + 8)] = cor('#5c1230')
        if nervo:
            q = [(x, s.ny(x)) for x in range(-5, W + 6, 5)]; tubo(im, q, 6, '#7a5a10', '#f0c93a', '#fff2a0')
            for x0 in (80, 222): tubo(im, [(x0 + 5 * sen(y / 11), y) for y in range(int(s.epi[x0] + 14), int(s.ny(x0)), 4)], 2, '#7a5a10', '#f0c93a', None)
        for x0 in suor:
            y1 = sup + epi + derme - 34; tubo(im, [(x0 + 4 * sen(y / 5), y) for y in np.arange(s.sup[x0], y1, 2)], 4, '#2f5f8a', '#7fc0dc', '#d5f3fa')
            for a in (11, 6): cv2.ellipse(im, (x0, int(y1) + 8), (a, a - 2), 0, 0, 360, cor('#2f5f8a').tolist(), 6); cv2.ellipse(im, (x0, int(y1) + 8), (a, a - 2), 0, 0, 360, cor('#7fc0dc').tolist(), 3)
        s.sem_vaso = im.copy()
        if alcas:
            for x0 in range(48, W, 42):
                yt = s.epi[x0] + 8; b = s.vy(x0)
                q = [(x0 - 7, b)] + [(x0 - 7 + 2 * sen(y / 6), y) for y in np.arange(b - 10, yt + 6, -3)] + [(x0 - 3, yt), (x0 + 3, yt)] + [(x0 + 7 + 2 * sen(y / 6 + 2), y) for y in np.arange(yt + 6, b - 9, 3)] + [(x0 + 7, b)]
                tubo(im, q, 5, '#5c0d2a', '#c9304c', '#ff8d92')
        if vaso:
            q = [(x, s.vy(x)) for x in range(-6, W + 7, 4)]; tubo(im, q, esp_vaso + 6, '#4a0a22', '#e0697e', None); tubo(im, q, esp_vaso, '#7a1230', '#7d1230', None)
        cel, bas, cas = t_celulas(W, H, r), t_basais(W, H, r), t_casca(W, H, r); s.nu = im.copy()          # nu = sem epiderme
        e = (YY >= s.sup) & (YY < s.epi); im[e] = cel[e]; m = e & (YY > s.epi - 14); im[m] = bas[m]; im[e & (YY > s.epi - 2)] = cor('#ffd9ea')
        m = e & (YY < s.casca); im[m] = cas[m]; im[e & (YY < s.sup + 1.5)] = cor('#fff0cf'); im[e & (np.abs(YY - s.casca) < 1)] = cor('#a8683f')
        for x0 in suor: tubo(im, [(x0 + 4 * sen(y / 5), y) for y in np.arange(s.sup[x0], s.epi[x0] + 4, 2)], 4, '#2f5f8a', '#7fc0dc', '#d5f3fa')
        s.im = im


class Mapa:
    """estica o tecido por coluna. fontes/destinos: alturas (número ou vetor), de cima para baixo.
    Duas fontes iguais seguidas = espaço aberto (bolha, galo): vira uma máscara em .vao"""
    def __init__(s, im, fontes, destinos, ar=None):
        v = lambda f: np.broadcast_to(np.asarray(f, float), (W,))     # fonte (a, b): o trecho de cima termina em a e o de baixo começa em b
        s.F = [v(f[0] if isinstance(f, tuple) else f) for f in fontes]; s.G = [v(f[1] if isinstance(f, tuple) else f) for f in fontes]; s.D = [np.broadcast_to(np.asarray(d, float), (W,)) for d in destinos]
        o = (AR if ar is None else ar).copy(); s.vao = []
        for k in range(len(s.F) - 1):
            a, b, A, B = s.D[k], s.D[k + 1], s.G[k], s.F[k + 1]; m = (YY >= a) & (YY < b)
            if np.abs(B - A).max() < .01: s.vao.append(m); o[m] = 0; continue
            y = np.clip(A + (YY - a) / np.maximum(b - a, .01) * (B - A), 0, H - 1).astype(int); o[m] = im[y, XX][m]
        m = YY >= s.D[-1]; y = np.clip(YY - s.D[-1] + s.F[-1], 0, H - 1).astype(int); o[m] = im[y, XX][m]; s.im = o; s.surf = s.D[0]
    def y(s, x, y):
        i = int(min(W - 1, max(0, x)))
        if y <= s.F[0][i]: return y - s.F[0][i] + s.D[0][i]
        for k in range(len(s.F) - 2, -1, -1):
            A, B = s.G[k][i], s.F[k + 1][i]
            if A <= y < B and B - A > .01: return s.D[k][i] + (y - A) / (B - A) * (s.D[k + 1][i] - s.D[k][i])
        return y - s.F[-1][i] + s.D[-1][i]


def pintura(im, m, c, f):
    """tinge a área m com a cor c. f = 0..1 (número ou mapa, em degraus)."""
    c = cor(c) if isinstance(c, str) else c
    q = np.broadcast_to(np.round(np.asarray(f, float) * 8) / 8 if np.ndim(f) else f, m.shape)[..., None]; im[m] = (im * (1 - q) + c * q).clip(0, 255).astype(np.uint8)[m]


# ------------------------------------------------------------ elenco
HEM = [hemacia(a) for a in np.linspace(0, pi, 7)[:-1]]
def tinge(s, c, f): s = s.copy(); s[..., :3] = (s[..., :3] * (1 - f) + cor(c) * f * (.45 + s[..., :1] / 260.)).clip(0, 255); return s
HEM_SECA = [hemacia(a, .8) for a in np.linspace(0, pi, 7)[:-1]]; HEM_ROXA = [tinge(s, '#8a3aa0', .55) for s in HEM]; HEM_VERDE = [tinge(s, '#7a9a3a', .7) for s in HEM]
PLAQ = [estrela(r, 5, .55, '#8a5a1c', '#fff6c4', '#f5d98a', '#d9a94e', giro=g) for r in (4, 5) for g in (0, .5, 1.1)]
def _neutro(g):
    s = estrela(11, 7, .84, '#4a5a9a', '#f4f6ff', '#cfd8f8', '#a3b2e2', giro=g)
    for a, b in ((-3, -3), (3, -2), (0, 4)): cv2.circle(s, (12 + a, 12 + b), 3, cor('#6a2f9a').tolist() + [255], -1); s[12 + b - 1, 12 + a - 1, :3] = cor('#b07be0')
    return s
NEU = [_neutro(g) for g in np.linspace(0, .9, 6)]
MAC = [estrela(17, 5, .74, '#7a3a10', '#ffd9a0', '#f2a860', '#cc7a38', '#7a3f8f', g, .07) for g in np.linspace(0, 1.25, 6)]
FIBR = [estrela(10, 2, .3, '#1f5a5a', '#c8fff0', '#6fd6c0', '#3aa393', '#1f6f74', g, 0, .8) for g in (0, .3, -.3)]
def bacteria(g, claro='#d8ff8a', meio='#6fce3a', borda='#1d5a1c'):
    c, n = cos(g), sen(g)
    s = sprite_forma(17, 17, lambda x, y: ((np.abs(x * c + y * n) < 3.6) & (np.abs(-x * n + y * c) < 3.4) | (np.hypot(np.abs(x * c + y * n) - 3.6, -x * n + y * c) < 3.4), np.where((y < -1)[..., None], cor(claro), cor(meio))), borda)
    s[8, 6:8, :3] = cor(borda) // 2; s[8, 10:12, :3] = cor(borda) // 2; return s
BAC = [bacteria(g) for g in np.linspace(-.7, .7, 5)]
MASTO = [estrela(15, 9, .9, '#5a2a6e', '#f0c8ff', '#cf98e8', '#a86cc8', '#5a2a80', g) for g in np.linspace(0, .6, 6)]
OSTEO = [estrela(11, 6, .72, '#1c5a34', '#d2ffc4', '#86dc7e', '#4fb062', '#1f6a40', g) for g in np.linspace(0, .9, 6)]
FLO = estrela(5, 6, .25, '#5aa8d8', '#ffffff', '#ffffff', '#d8f4ff')
ESTR = [estrela(r, 5, .42, '#6a3a08', '#fff6b0', '#ffd23f', '#f09a24', giro=pi / 2) for r in (8, 6)]


def ator(im, t, spr, ks, vel=6, fase=0, treme=2.5):
    """personagem que anda pelas chaves [(t, (x, y))] e só existe entre a primeira e a última."""
    if not ks[0][0] <= t <= ks[-1][0]: return None
    x, y = chaves(t, ks); x += treme * sen(t * 2.1 + fase * 3); y += treme * .7 * cos(t * 1.7 + fase * 5); colar(im, spr[int(t * vel + fase * 2) % len(spr)], x, y); return x, y


def monte(rng, x0, x1, y0, y1, dx=8.2, dy=6.2):
    """células empacotadas numa caixa: (x, y, giro, ordem 0..1)."""
    q = []
    for j, y in enumerate(np.arange(y0, y1, dy)):
        for x in np.arange(x0, x1, dx): q.append((x + rng.uniform(-2.6, 2.6) + (dx / 2 if j % 2 else 0), y + rng.uniform(-2, 2), int(rng.integers(0, 6)), rng.uniform(0, 1)))
    return q


def encher(im, t, m, cels, spr, quanto=1., mexe=1., fundo=None, borda=None):
    """enche a máscara m com células, sem vazar para fora dela. quanto = fração já chegada."""
    if not m.any(): return
    c = im.copy()
    if fundo is not None: c[m] = cor(fundo) if isinstance(fundo, str) else fundo
    for x, y, g, f in cels:
        if f > quanto: continue
        X1, Y1 = x + sen(t * 2.3 + f * 20) * 1.3 * mexe, y + cos(t * 1.9 + f * 31) * 1.1 * mexe; a, b = int(X1), int(Y1)
        if 0 <= a < W and 0 <= b < H and m[b, a]: colar(c, spr[g % len(spr)], X1, Y1)
    im[m] = c[m]
    if borda:
        k = m.astype(np.uint8); im[m & (cv2.erode(k, np.ones((3, 3), np.uint8), borderValue=1) == 0)] = cor(borda)


def corrente(im, t, mapa, vy, n=32, vel=46, amp=5.5, spr=None, fora=None):
    """sangue correndo no vaso. fora = (x0, x1) sem células (vaso rompido)."""
    for k in range(n):
        x = (k * (W + 20) / n + t * vel + 3 * sen(k * 7)) % (W + 20) - 10
        if fora and fora[0] < x < fora[1]: continue
        y = vy(x) + amp * sen(k * 2.4 + t * .8); colar(im, (spr or HEM)[(k * 5) % 6], x, mapa.y(x, y) if mapa else y)


def dor(im, t, t0, t1, mapa, ny, x0, vel=175):
    """impulsos vermelhos correndo no nervo a partir de x0, para os dois lados."""
    if not t0 < t < t1: return
    for lado in (-1, 1):
        for k in range(3):
            x = x0 + lado * vel * (((t - t0) * 1.5 + k / 3) % 1)
            for q in range(7):
                a = int(x - lado * q * 2)
                if 0 <= a < W - 1: b = int(mapa.y(a, ny(a)) if mapa else ny(a)); im[b - 3:b + 4, a:a + 2] = cor('#ffffff' if q < 3 else '#ff5a5a')


def rede(im, t, t0, fios, y0, y1, dur=1.3, fim=99.):
    """fibrina: fios (xa, ha, xb, hb, curva, ordem) entre as alturas y0(x) e y1(x)."""
    if t < t0 or t > fim: return
    for a, ha, b, hb, c, f in fios:
        u = rampa(t, t0 + f * dur, t0 + f * dur + .5); u *= 1 - linear(t, fim - .8 + f * .4, fim - .4 + f * .4)
        if u <= 0: continue
        i, j = int(a), int(b); ya, yb = mistura(y0[i] + 3, y1[i] - 2, ha), mistura(y0[j] + 3, y1[j] - 2, hb)
        if y1[i] - y0[i] < 6 or y1[j] - y0[j] < 6: continue
        tubo(im, [(mistura(a, b, w * u), mistura(ya, yb, w * u) + c * sen(w * u * pi)) for w in np.linspace(0, 1, 7)], 1, '#7c1c2c', '#ffeeb8', None)


class Renova:
    """pele que descola na altura C, enche de líquido e cresce de novo por baixo; no fim a velha solta (a partir de solta)."""
    def __init__(s, T, xc=165, meia=100, corte=20, sobe=46, solta=23.4, seca='#c98d58'):
        s.T, s.xc, s.sobe, s.solta, s.seca = T, xc, sobe, solta, seca; s.C = T.epi - corte
        p = np.clip((1 - np.abs(X - xc) / meia) * 3.2, 0, 1); s.P = p * p * (3 - 2 * p); s.G = np.clip(1 - ((X - xc) / meia) ** 2, 0, 1) ** .6
    def fazer(s, t, src, alto, novo, esmaga=0.):
        T, C, P = s.T, s.C, s.P; s.sai = linear(t, s.solta, s.solta + 1.4); Q = np.where(P > .02, P + (1 - P) * rampa(t, s.solta, s.solta + 1.3), 0)
        s.g = np.maximum(alto * s.G, 0.); s.n = novo * (C - T.sup) * Q; R = (C - T.sup) - novo * (C - T.sup - s.sobe) * Q; teto = R - esmaga * .8; s.fundo = C + esmaga * .4; topo = s.fundo - s.n - s.g - teto
        if s.sai > 0: topo = np.where(P > .02, s.fundo - s.n, topo); M = Mapa(src, [T.sup, (C, T.sup), C, T.epi, T.gord], [topo, np.where(P > .02, topo, s.fundo), s.fundo, T.epi, T.gord])
        else: M = Mapa(src, [T.sup, C, (C, T.sup), C, T.epi, T.gord], [topo, topo + teto, topo + teto + s.g, s.fundo, T.epi, T.gord])
        s.topo, s.tt, s.M = topo, topo + teto, M; pintura(M.im, (YY > s.fundo - s.n) & (YY < s.fundo) & (s.n > 2)[None], '#ffb3c4', .3 * (1 - rampa(t, s.solta - .4, s.solta + 2))); return M
    def seco(s, f):
        if f > 0 and s.sai <= 0: pintura(s.M.im, (YY < s.tt) & (YY >= s.topo) & (s.P > .15)[None], s.seca, f * .62)
    def liquido(s, im, t, cs=('#f2dc8e', '#fff0b8', '#dcb860', '#fffbe0')):
        if s.g.max() < .5 or not s.M.vao: return
        m = s.M.vao[0]; im[m] = cor(cs[0]); q = (YY - s.tt) / np.maximum(s.g, 1)[None]; im[m & (q < .3)] = cor(cs[1]); im[m & (q > .75)] = cor(cs[2]); im[m & (YY - s.tt < 1.6)] = cor(cs[3]); c = im.copy(); r = np.random.default_rng(1)
        for x, h, f, a in zip(r.uniform(66, 264, 50), r.uniform(0, 1, 50), r.uniform(0, 6, 50), r.integers(1, 4, 50)): i = int(x); cv2.circle(c, (int(x + 4 * sen(t + f)), int(s.tt[i] + s.g[i] * (.12 + .76 * ((h + t * .07) % 1)))), int(a), cor('#fff8d8').tolist(), 1)
        im[m] = c[m]
    def casca_voa(s, im, t):
        if not 0 < s.sai < 1: return
        T, C, P = s.T, s.C, s.P; b = C - (C - T.sup) * P; a = Mapa(T.im, [T.sup, C, (C, T.sup), C, T.epi, T.gord], [T.sup - s.sobe * P, b, b, C, T.epi, T.gord]); m = (YY >= a.D[0]) & (YY < a.D[1]) & (P > .02)[None]; pintura(a.im, m, s.seca, .62); por(im, girar((a.im, m), -34 * s.sai, 66, 200), 96 * s.sai, -230 * s.sai ** 2 - 14 * sen(s.sai * 3))


def fios(rng, n, x0, x1, vao=60): return [(a := rng.uniform(x0, x1), rng.uniform(0, 1), min(x1, max(x0, a + rng.uniform(-vao, vao))), rng.uniform(0, 1), rng.uniform(-8, 8), rng.uniform(0, 1)) for _ in range(n)]


def lascas(im, t, t0, n, x, y, cs, forca=1., dur=.8, dy=0, larg=30, seed=1):
    """pedacinhos voando para cima e caindo."""
    if not t0 < t < t0 + dur * 1.6: return
    r = np.random.default_rng(seed); q = cores(*cs)
    for k in range(n):
        a, vx, vy, f, s = r.uniform(-larg, larg), r.uniform(-110, 110) * forca, r.uniform(50, 170) * forca, r.uniform(0, dur * .5), int(r.integers(2, 5)); u = t - t0 - f
        if 0 < u < dur: p = (int(x + a + vx * u), int(y - vy * u + 230 * u * u + dy)); cv2.rectangle(im, p, (p[0] + s, p[1] + s - 1), q[k % len(q)].tolist(), -1)


# ------------------------------------------------------------ sprites grandes: (imagem, máscara)
def vazio(w, h): return np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
def carne(im, al, caps, pele='morena', k=5, extra=None, tons=None, borda=None, cortes=CORT):
    """membro feito de cápsulas; tons troca a pele por outra matéria (roupa, metal)."""
    m, l, d = volume(im.shape[1], im.shape[0], caps, k)
    if extra is not None: l = np.clip(l + extra, 0, 1)
    p, b = (tons, borda) if tons else PELES[pele]; pintar(im, m, l, p, cortes if not tons or len(tons) == 6 else list(np.linspace(.22, .88, len(tons) - 1)), b); al |= m; return m, l, d


def roupa(im, al, caps, yb, tons, borda, k=6):
    """calça/calção com barra reta em y = yb (as cápsulas devem passar de yb)."""
    h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]; i2, a2 = np.zeros_like(im), np.zeros_like(al); carne(i2, a2, caps, k=k, tons=tons, borda=borda); ba = yb + 2 * np.sin(xx / 9.); m = yy > ba - 9
    i2[m] = (i2[m] * .84).astype(np.uint8); i2[np.abs(yy - ba + 9) < 1] = cor(tons[-1]); i2[np.abs(yy - ba) < 1.6] = cor(borda); a2 &= yy < ba + 1; s = al & (yy >= ba) & (yy < ba + 7); im[s] = (im[s] * .7).astype(np.uint8); im[a2] = i2[a2]; al |= a2


def tornozelo(im, al, x, y, pele, r=10):
    """ossinho do tornozelo só com luz e sombra, sem contorno."""
    p = PELES[pele][0]; h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]; pintura(im, al & (np.hypot((xx - x) / r, (yy - y) / (r + 1.)) < 1), p[3], .6); cv2.ellipse(im, (x + 1, y + 1), (r + 1, r + 2), 0, 10, 150, cor(p[1]).tolist(), 2)


def curva(p, n=400):
    from scipy.interpolate import splev, splprep
    p = np.array(list(p) + [p[0]], float); k, _ = splprep(p.T, s=0, per=True, k=3); return np.stack(splev(np.linspace(0, 1, n), k), 1)


def forma(im, al, pts, tons, borda, R=30, suave=2., reta=False, extra=None):
    """contorno desenhado ponto a ponto com volume de almofada. Devolve (máscara, luz)."""
    m = np.zeros(al.shape, np.uint8); cv2.fillPoly(m, [np.round(np.array(pts, float) if reta else curva(pts)).astype(np.int32)], 1)
    g = cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_REPLICATE); d = np.clip(cv2.distanceTransform(g, cv2.DIST_L2, 5), 0, R); z = gaussian_filter(np.sqrt(d * (2 * R - d)), suave); gy, gx = np.gradient(z)
    l = np.clip((gx * .50 + gy * .62 + .60) / np.sqrt(gx * gx + gy * gy + 1), 0, 1)[40:-40, 40:-40]; m = m > 0
    if extra is not None: l = np.clip(l + extra, 0, 1)
    pintar(im, m, l, tons, CORT if len(tons) == 6 else list(np.linspace(.25, .88, len(tons) - 1)), borda); al |= m; return m, l


def por(im, s, x, y, alfa=1.):
    """cola (imagem, máscara) com o canto em (x, y)."""
    s, al = s; h, w = al.shape; x, y = int(round(x)), int(round(y)); a, b, c, d = max(0, x), max(0, y), min(im.shape[1], x + w), min(im.shape[0], y + h)
    if a < c and b < d:
        m = al[b - y:d - y, a - x:c - x]; p = s[b - y:d - y, a - x:c - x][m]; r = im[b:d, a:c]; r[m] = p if alfa >= 1 else (r[m] * (1 - alfa) + p * alfa).astype(np.uint8)


def girar(s, ang, px=None, py=None):
    im, al = s; h, w = al.shape; M = cv2.getRotationMatrix2D((w / 2 if px is None else px, h / 2 if py is None else py), ang, 1)
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_NEAREST), cv2.warpAffine(al.astype(np.uint8), M, (w, h), flags=cv2.INTER_NEAREST) > 0


def dedo(pele='morena', unha=True):
    """dedo apontando para baixo; a ponta fica em (100, 326)."""
    im, al = vazio(210, 330); carne(im, al, [(100, 296, 30, 112, 180, 33), (112, 180, 33, 146, -30, 40)], pele, 4)
    for y in (196, 203, 210): cv2.line(im, (84, y), (102, y - 2), cor(PELES[pele][0][1]).tolist(), 1)
    if unha: carne(im, al, [(128, 296, 7, 137, 250, 9)], k=3, tons=['#b9677a', '#e09aa2', '#f7c3bf', '#ffe6de'], borda='#6b2a34')
    return im, al


def pinca():
    """pinça vinda de cima; a ponta fecha em (60, 296)."""
    im, al = vazio(120, 300)
    for lado in (-1, 1):
        for esp, c in ((11, '#2b3346'), (7, '#aeb9cf'), (2, '#f4f8ff')):
            q = np.array([(60 + lado * 2, 292), (60 + lado * 10, 240), (60 + lado * 17, 150), (60 + lado * 12, -10)], np.int32); cv2.polylines(im, [q - ([1, 0] if esp == 2 else [0, 0])], False, cor(c).tolist(), esp)
    al |= im.any(2); return im, al


def curativo(im, surf, t, t0, t1, x0=50, x1=280, xc=165):
    """curativo de tecido que desce e gruda na superfície."""
    if not t0 < t < t1: return
    d = 300 * (1 - rampa(t, t0, t0 + .5)) + 320 * rampa(t, t1 - .5, t1); s = surf - 1 - d; esp = 11 + 9 * np.exp(-((X - xc) / 42.) ** 4); m = (YY < s) & (YY >= s - esp) & ((X > x0) & (X < x1))[None]
    im[m] = cor('#e8b07c'); im[m & (YY < s - esp + 3)] = cor('#ffd9ac'); im[m & ((XX // 4 + (YY - s).astype(int) // 4) % 4 == 0)] = cor('#c98a58'); im[m & (np.abs(XX - xc) < 42) & (YY > s - 7)] = cor('#f8fbff'); im[m & ((YY < s - esp + 1.2) | (YY > s - 1.2))] = cor('#6a3a20')


def agua(im, t, t0, t1, surf, prof=0., cor_agua='#49b6ee'):
    """enxurrada da esquerda para a direita por cima da superfície."""
    if not t0 < t < t1: return
    a, b = -40 + 420 * linear(t, t0, t0 + .45), -40 + 420 * linear(t, t1 - .5, t1); sup = surf - 30 + 6 * np.sin(X / 17 - t * 11) + 3 * np.sin(X / 6 - t * 17)
    m = (YY > sup) & (YY < surf + prof) & (XX < a + 8 * np.sin(YY / 6)) & (XX > b + 8 * np.sin(YY / 5)); im[m] = (im[m] * .38 + cor(cor_agua) * .62).astype(np.uint8)
    im[m & (YY < sup + 3)] = cor('#f0fcff'); im[m & ((YY - sup).astype(int) % 11 == 6) & (((XX - t * 260).astype(int) + YY * 3) % 46 < 20)] = cor('#d0f0ff')
    for k in range(40):
        x = (k * 37 + t * (120 + k % 5 * 30)) % 380 - 30; y = surf[int(np.clip(x, 0, W - 1))] - 12 - (k * 13) % 36 + 4 * sen(t * 7 + k); r = 2 + k % 4
        if b < x < a: cv2.circle(im, (int(x), int(y)), r, (255, 255, 255), 1)


GEL = t_pedras(W, 200, np.random.default_rng(3), 34, 27, ['#a8def5', '#c6ecfb', '#8accec', '#dff7ff'], '#4a94bf')
def gelo(im, surf, t, t0, t1, xc=165, meia=94):
    """bolsa de gelo no pano. Devolve quanto está frio (0..1)."""
    frio = rampa(t, t0 + .5, t0 + 1.2) * (1 - rampa(t, t1, t1 + .8))
    if t0 < t < t1:
        s = surf - 1 - 260 * (1 - rampa(t, t0, t0 + .5)) - 290 * rampa(t, t1 - .5, t1); p = 13 + 2 * np.sin(X / 7); m = (YY < s) & (YY >= s - p) & (np.abs(X - xc) < meia + 4)[None]
        im[m] = cor('#f4f7ff'); im[m & (((XX // 9) + ((YY - s).astype(int) // 5)) % 2 == 0)] = cor('#ff8a8f'); im[m & ((YY > s - 2) | (YY < s - p + 1.6))] = cor('#7a2a3a')
        q = s - p - 62 * np.sqrt(np.clip(1 - ((X - xc) / meia) ** 2, 0, 1)); m = (YY < s - p) & (YY >= q) & (np.abs(X - xc) < meia)[None]; im[m] = GEL[np.clip(YY - int(q.min()), 0, 199), XX][m]; im[m & (YY < q + 2)] = 255
    return frio


def esfria(im, surf, frio, t, xc=165):
    if frio <= 0: return
    f = np.clip(1 - (YY - surf) / 150, 0, 1) * np.exp(-((X - xc) / 100.) ** 2)[None] * frio * .5; pintura(im, YY >= surf, '#8fd8ff', f)
    for k in range(14): x = xc - 87 + (k * 47) % 178; colar(im, FLO, x + 4 * sen(t * 3 + k), surf[int(np.clip(x, 0, W - 1))] + 14 + ((t * 34 + k * 23) % 95)) if frio > .2 else None


# ------------------------------------------------------------ cenário de fora
def tempo(t): return t if t < 15 else t - DUR
def ret(im, x, y, w, h, c, claro=None, escuro=None):
    x, y, w, h = map(int, (x, y, w, h)); im[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = cor(c)
    if claro: im[max(0, y):max(0, y + 2), max(0, x):max(0, x + w)] = cor(claro)
    if escuro: im[max(0, y + h - 2):max(0, y + h), max(0, x):max(0, x + w)] = cor(escuro)


def degrade(im, y0, y1, cs):
    for y in range(max(0, y0), min(im.shape[0], y1)):
        f = (y - y0) / max(1, y1 - y0) * (len(cs) - 1); k = min(len(cs) - 2, int(f)); im[y] = cor(cs[k])
        if f - k > .72: im[y, (y % 2)::2] = cor(cs[k + 1])


def nuvem(im, x, y, r, c='#f6fbff'):
    for a, b, q in ((-r, 2, .7), (0, -r * .3, 1), (r, 1, .8)): cv2.circle(im, (int(x + a), int(y + b)), int(r * q), cor(c).tolist(), -1)
    cv2.rectangle(im, (int(x - r * 1.6), int(y + 2)), (int(x + r * 1.7), int(y + r * .75)), cor(c).tolist(), -1)


def impacto(im, te, t0, x, y, R=60, n=13, dur=.18, c='#fff3b0'):
    if not t0 < te < t0 + dur: return
    R = R + 330 * (te - t0)
    for k in range(n): g = 2 * pi * k / n + .2; cv2.line(im, (int(x + cos(g) * R * .55), int(y + sen(g) * R * .55)), (int(x + cos(g) * R), int(y + sen(g) * R)), cor(c).tolist(), 3)


def camera_fora(V, te):
    cx, cy, z = chaves(te, V.CAM_FORA); a, forca = getattr(V, 'BATE', (.3, 6)); f = math.exp(-(te - a) * 6) if te > a else 0
    o = (round(sen(te * 91) * forca * f), round(cos(te * 77) * forca * f)); x0, x1 = SW / 2 / z, FW - SW / 2 / z; y0, y1 = SH / 2 / z, FH - SH / 2 / z
    return (min(max(cx, x0), x1), min(max(cy, y0), y1), z), o


def tela_fora(V, t):
    te = tempo(t); im = V.cena(te); cam, o = camera_fora(V, te); q = camera(im, *cam, *o)
    if getattr(V, 'GRITO', None):
        a, b, s, x, y, c = V.GRITO
        if a < te < b: texto(q, x, y - 10 * rampa(te, a, a + .15), s, c, 16)
    if 1.2 < te < 2.45:
        p = V.ALVO(te) if callable(V.ALVO) else V.ALVO; x, y = na_tela(p[0], p[1], cam); u = rampa(te, 1.2, 1.5); r = getattr(V, 'MIRA', 54); mira(q, x, y, mistura(120, r, u) + 3 * sen(te * 14), '#7df3ff')
        if te > 1.45: w = largura(V.LESAO); texto(q, min(max(8, x - w / 2), 262 - w), y - r - 24 if y > 200 else y + r + 10, V.LESAO[:int((te - 1.45) * 26)], '#7df3ff')
    if -4 <= te < -2.4: relogio(q, '>>', V.DEPOIS)
    return q


def tela_corte(V, t):
    volta = 2.2 <= t < 2.95; tw = mistura(getattr(V, 'VOLTA', 7.0), 3.0, rampa(t, 2.35, 2.95)) if volta else t
    im, e = V.mundo(tw); cx, cy, z = chaves(t, V.CAM); o = (0, 0)
    for a, b, f in V.TREME:
        if a < t < b: k = f * (1 - .7 * linear(t, a, b)); o = (round(sen(t * 83) * k), round(cos(t * 97) * k))
    cam = (min(max(cx, SW / 2 / z), W - SW / 2 / z), min(max(cy, SH / 2 / z), H - SH / 2 / z), z); q = camera(im, *cam, *o)
    if volta:
        r = np.random.default_rng(int(t * 30))
        for _ in range(7): y = int(r.integers(0, 950)); hh = int(r.integers(4, 26)); q[y:y + hh] = np.roll(q[y:y + hh], int(r.integers(-60, 60)), 1)
        for _ in range(5): y = int(r.integers(0, 956)); q[y:y + 2, ::int(r.integers(2, 5))] = 235
        relogio(q, '<<', 'VOLTANDO')
    else:
        for ate, modo, s in V.RELOGIO:
            if t < ate: relogio(q, modo, s); break
    for a, b, nome, faz, lx, ly, p in V.ETIQ:
        if a <= t < b: x, y = p(e, t) if callable(p) else p; etiqueta(q, cam, t, a, b, nome, faz, lx, ly, x, y)
    a, b, s = V.AVISO
    if a < t < b and (t > a + .35 or int(t * 14) % 2):
        w = largura(s, 16); L = s.split('|'); w = max(largura(k, 16) for k in L); y0 = 330 - 26 * (len(L) - 1); p = q[y0 * 2 - 16:y0 * 2 + 68 + 72 * (len(L) - 1), 12:528]; p[:] = (p * .22 + np.array([40, 4, 10]) * .78).astype(np.uint8)
        for k, z2 in enumerate(L): texto(q, (SW - largura(z2, 16)) / 2, y0 + 36 * k, z2, '#ff4a4a', 16)
        for x0, ya, x1, yb in ((-13, -13, 13, 13), (-13, 13, 13, -13)): risco(q, 135 + x0, y0 - 32 + ya, 135 + x1, y0 - 32 + yb, '#ff4a4a', 5)
    for a in V.CLARAO:
        if a < t < a + .07: q[:] = 255 - q // 3
    return q


def quadro(V, t):
    t = t % DUR
    if t < 2.0 or t >= 26.2: q = tela_fora(V, t)
    elif t < 2.35 or t >= 25.95:
        u = rampa(t, 2.0, 2.35) if t < 3 else 1 - rampa(t, 25.95, 26.2); q = tela_fora(V, t if t < 3 else 26.0); c = tela_corte(V, max(t, 2.2) if t < 3 else 25.94)
        hx, hy = int(u * 290) + 4, int(u * 500) + 4; x0, x1, y0, y1 = max(0, 270 - hx), min(540, 270 + hx), max(0, 480 - hy), min(960, 480 + hy)
        q[y0:y1, x0:x1] = c[y0:y1, x0:x1]; cv2.rectangle(q, (x0, y0), (x1 - 1, y1 - 1), cor('#7df3ff').tolist(), 6)
    else: q = tela_corte(V, t)
    return np.repeat(np.repeat(q, 2, 0), 2, 1)
