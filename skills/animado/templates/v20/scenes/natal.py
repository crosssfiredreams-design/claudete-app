import math, numpy as np, sys
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2), os.path.join(AQUI, '..', '..', 'planta', 'rosa')]
import computador
from kit import ramp, cl, lerp, ss, TAU, pulse
from wordgl import Engine, catmull, flying
from langs import font_for
D = 25.0
LANGS = [("Português", "Feliz Natal"), ("Inglês", "Merry Christmas"), ("Espanhol", "Feliz Navidad"), ("Francês", "Joyeux Noël"),
         ("Italiano", "Buon Natale"), ("Alemão", "Frohe Weihnachten"), ("Holandês", "Vrolijk kerstfeest"), ("Sueco", "God jul"),
         ("Norueguês", "God jul"), ("Dinamarquês", "Glædelig jul"), ("Finlandês", "Hyvää joulua"), ("Islandês", "Gleðileg jól"),
         ("Polonês", "Wesołych Świąt"), ("Tcheco", "Veselé Vánoce"), ("Eslovaco", "Veselé Vianoce"), ("Húngaro", "Boldog karácsonyt"),
         ("Romeno", "Crăciun fericit"), ("Russo", "С Рождеством"), ("Ucraniano", "З Різдвом"), ("Búlgaro", "Весела Коледа"),
         ("Sérvio", "Срећан Божић"), ("Croata", "Sretan Božić"), ("Esloveno", "Vesel božič"), ("Grego", "Καλά Χριστούγεννα"),
         ("Turco", "Mutlu Noeller"), ("Lituano", "Linksmų Kalėdų"), ("Letão", "Priecīgus Ziemassvētkus"), ("Estoniano", "Häid jõule"),
         ("Irlandês", "Nollaig Shona"), ("Galês", "Nadolig Llawen"), ("Catalão", "Bon Nadal"), ("Basco", "Eguberri on"),
         ("Galego", "Bo Nadal"), ("Esperanto", "Gojan Kristnaskon"), ("Japonês", "メリークリスマス"), ("Coreano", "메리 크리스마스"),
         ("Chinês", "圣诞快乐"), ("Árabe", "عيد ميلاد مجيد"), ("Hebraico", "חג מולד שמח"), ("Filipino", "Maligayang Pasko"),
         ("Indonésio", "Selamat Natal"), ("Vietnamita", "Giáng sinh vui vẻ"), ("Suaíli", "Krismasi Njema"), ("Africâner", "Geseënde Kersfees"),
         ("Havaiano", "Mele Kalikimaka"), ("Maltês", "Il-Milied it-Tajjeb"), ("Albanês", "Gëzuar Krishtlindjet"), ("Tailandês", "สุขสันต์วันคริสต์มาส"),
         ("Persa", "کریسمس مبارک"), ("Malaio", "Selamat Hari Natal"), ("Luxemburguês", "Schéi Chrëschtdeeg"), ("Macedônio", "Среќен Божиќ"),
         ("Bielorrusso", "З Калядамі"), ("Amárico", "መልካም ገና")]
HERO = [([("Joyeux Noël", 0), ("God jul", 0), ("Buon Natale", 0)], 76), ([("Frohe Weihnachten", 0), ("Bon Nadal", 0)], 80),
        ([("Feliz Natal", 1)], 190), ([("Merry Christmas", 1)], 150), ([("С Рождеством", 0), ("圣诞快乐", 0)], 86),
        ([("Feliz Navidad", 0), ("Mele Kalikimaka", 0)], 78), ([("메리 크리스마스", 0), ("Wesołych Świąt", 0)], 74)]
E = Engine('natal', LANGS, HERO); NL = len(LANGS)
G = [0.84 + 2.23 * k for k in range(11)]; END0 = 23.2
TIERS = [(0.45, 1.35, 1.45), (1.15, 2.05, 1.18), (1.85, 2.75, .92), (2.55, 3.45, .66), (3.2, 4.15, .4)]  # (y baixo, y topo, raio)
NU, NV = 48, 14
def tier_pts(k, t):
    yb, yt, R = TIERS[k]
    u = np.linspace(0, TAU, NU); v = np.linspace(0, 1, NV); U, V = np.meshgrid(u, v)
    rr = R * V * (1 + .07 * np.sin(9 * U + k) * V ** 2) * (1 + .01 * math.sin(TAU * t / 5 + k))
    y = yt - (yt - yb) * V - .06 * np.sin(9 * U + k) * V ** 3
    P = np.stack([rr * np.cos(U), y, rr * np.sin(U)], -1)
    UV = np.stack([U / TAU * 3.2 * R, V * 1.0 + k * .37], -1)
    SH = np.stack([np.zeros_like(U), V], -1)
    return P, UV, SH
IDX_T = Engine.grid_idx(NV, NU)
def star_pts(t):
    u = np.linspace(0, TAU, 41); v = np.linspace(0, 1, 6); U, V = np.meshgrid(u, v)
    r = .32 * (1 - .55 * (np.cos(5 * U) * -.5 + .5)) * V
    a = U + TAU * t / 25 * 2; cy = 4.35
    P = np.stack([r * np.sin(U), cy + r * np.cos(U), np.zeros_like(U)], -1)
    ca, sa = math.cos(a[0, 0]), math.sin(a[0, 0])
    P2 = P.copy(); P2[..., 0] = P[..., 0] * math.cos(TAU * t / 12.5); P2[..., 2] = P[..., 0] * math.sin(TAU * t / 12.5)
    return P2, np.stack([U / TAU, V * .2], -1), np.stack([np.zeros_like(U), V], -1)
IDX_S = Engine.grid_idx(6, 41)
rng = np.random.default_rng(5)
ORN = []
for k, (yb, yt, R) in enumerate(TIERS):
    for j in range(9 - k):
        a = rng.uniform(0, TAU); vv = rng.uniform(.7, .95)
        ORN.append([R * vv * math.cos(a), yt - (yt - yb) * vv, R * vv * math.sin(a), *[(1, .25, .3), (1, .8, .3), (.4, .6, 1)][j % 3]])
ORN = np.array(ORN)
LIGHTS = np.array([[(.12 + 1.35 * s) * math.cos(s * TAU * 5), 4.1 - 3.6 * s, (.12 + 1.35 * s) * math.sin(s * TAU * 5)] for s in np.linspace(0, 1, 140)])
SNOW = np.c_[rng.uniform(-5, 5, 300), rng.uniform(0, 7, 300), rng.uniform(-5, 4, 300), rng.integers(1, 3, 300)]
NSPR = 900
sp_lang = rng.integers(0, NL, NSPR); sp_g = rng.random(NSPR) < .25
sp_start = np.c_[rng.uniform(-3.4, 3.4, NSPR), rng.uniform(.2, 5.2, NSPR), rng.uniform(-2.5, 2.8, NSPR)]
sp_h = rng.uniform(.07, .17, NSPR); sp_arr = rng.uniform(.8, 4.8, NSPR); sp_dur = np.minimum(rng.uniform(1.2, 2., NSPR), sp_arr - .3)
sp_back = rng.uniform(END0, 23.85, NSPR)
TG = []
for i in range(NSPR):
    k = rng.integers(0, 5); P, _, _ = tier_pts(k, 0); TG.append(P[rng.integers(2, NV), rng.integers(0, NU)])
sp_tgt = np.array(TG)
def treeA(t): return ramp(t, 1.2, 5.0) * (1 - ramp(t, END0, 24.5))
def tierA(k, t): return ramp(t, 1.0 + k * .7, 2.6 + k * .7) * (1 - ramp(t, END0, 24.5))
def ornA(t): return ramp(t, 7.53, 9.5) * (1 - ramp(t, END0, 24.3))
def starA(t): return ramp(t, 14.22, 15.0) * (1 - ramp(t, END0, 24.0))
def hA(t): return ramp(t, 10.25, 10.95) * (1 - ramp(t, 13.35, 13.95))
def hiA(t): return ramp(t, 11.05, 11.55) * (1 - ramp(t, 13.25, 13.8))
# destaque: painel na frente do 2º andar
H0 = np.array([0, 1.75, 1.08]); HN = np.array([0, .25, 1.]); HN /= np.linalg.norm(HN)
HTU = np.cross([0, 1., 0], HN); HTU /= np.linalg.norm(HTU); HTV = np.cross(HN, HTU)
KEYS = [(0.0, (0, 2.4, 7.8), (0, 2.3, 0), 50), (3.07, (1.2, 2.6, 6.8), (0, 2.4, 0), 50), (5.30, (2.6, 3.5, 4.8), (0, 2.5, 0), 48),
        (7.53, (1.6, 5.4, 3.2), (0, 2.8, 0), 50), (9.76, (.9, 2.4, 3.0), (0, 2.0, .4), 52),
        (10.75, tuple(H0 + HN * .98), tuple(H0 + HN * .05 + HTV * .03), 50), (13.25, tuple(H0 + HN * .8), tuple(H0 + HN * .05 + HTV * .03), 50),
        (14.22, (.5, 4.7, 1.4), (0, 4.3, 0), 52), (16.45, (-1.6, 4.6, 2.6), (0, 3.9, 0), 50), (18.68, (-3.6, 3.2, 2.6), (0, 2.5, 0), 48),
        (20.91, (-2.2, 2.2, -3.8), (0, 2.4, 0), 48), (22.10, (-.5, 2.8, 8.2), (0, 2.4, 0), 46), (23.14, (0, 2.6, 8.4), (0, 2.35, 0), 46)]
KT = np.array([k[0] for k in KEYS]); KP = np.array([k[1] for k in KEYS], float); KL = np.array([k[2] for k in KEYS], float); KF = np.array([k[3] for k in KEYS], float)
NPH = int(round(E.meta['n'] * sum(3.2 * R * 1.0 for _, _, R in TIERS) * .9, -2))
GREEN = np.array([.30, 1., .55]); GOLD = np.array([1., .82, .32])
def fmt(n): return f'{int(n):,}'.replace(',', '.')
PH = [('voando', 0, G[1], (255, 210, 120)), ('árvore', G[1], G[3], (90, 230, 150)), ('enfeites', G[3], G[6], (255, 90, 110)),
      ('estrela', G[6], G[9], (255, 220, 90)), ('frase', G[9], END0, (240, 236, 246)), ('recomeçando', END0, D, (255, 210, 120))]
CODE = [(0, '['), ] + [(0 if i < 30 else 1, '  {"idioma": "%s", "texto": "%s"},' % (a, b)) for i, (a, b) in enumerate(LANGS)] + [(1, ']'), (4, '// %d idiomas · %s frases · uma árvore' % (NL, fmt(NPH)))]
S = dict(name='natal', file='natal.py', mode='raw', dur=D, phases=PH, code=CODE, lang='json', font_for=font_for, robot=False, big=False,
         tabs=['natal.json', 'arvore.py', 'neve.py'], valcol=(120, 240, 150), accent=(90, 230, 150),
         caption=('pov: escrevi “Feliz Natal” %s vezes…' % fmt(NPH), 'em %d idiomas' % NL), info='OpenGL',
         counters=lambda t: [('frases', fmt(NPH * (1 - (1 - cl((t - .3) / 9.46)) ** 2.2) * (1 - ramp(t, END0, 24.85))), '/ ' + fmt(NPH)),
                             ('idiomas', str(int(round(NL * ramp(t, .3, 7.4) * (1 - ramp(t, END0, 24.85))))), f'/ {NL}')],
         extra_overlay=None,
         music=dict(root=62, mode='maj', bpm=107.6, inst='piano', inten=[1, 1, 2, 2, 1, 0], off=.84, mel1=True),
         sfx=[('whoosh', .2, 4.2, .8), ('sparkle', 1, 4, .5), ('sparkle', 7.6, 2.5, .8), ('whoosh', 9.6, 1.2), ('whoosh', 10.2, 1.2), ('bell', 11.05),
              ('whoosh', 13.35, 1.2), ('sparkle', 14.2, 2, 1), ('bell', 14.22), ('bell', 21.15), ('rise', 23.15, 1.8, .8)])
from PIL import ImageFont
F_Q = computador.abrir_fonte('/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf', 38)
def quote(d, t):
    qa = ramp(t, 21.2, 21.9) * (1 - ramp(t, 22.95, 23.4))
    if qa <= 0: return
    from kit import W, SCY, SCH
    for k, q in enumerate(['Cada idioma tem o seu jeito de dizer.', 'O Natal é o mesmo em todos.']):
        d.text(((W - F_Q.getlength(q)) / 2, SCY + SCH - 190 + k * 52), q, font=F_Q, fill=(235, 245, 235, int(255 * qa)))
S['extra_overlay'] = quote
BG = (6 / 255, 8 / 255, 12 / 255)
def draw(t, v):
    pos, tg, fov = catmull(KT, KP, t, D), catmull(KT, KL, t, D), float(catmull(KT, KF, t, D))
    M, R, U = E.mats(pos, tg, fov); E.begin(M, BG)
    ha = hA(t); dim = 1 - .6 * ha
    tr = treeA(t)
    if tr > 0:   # tronco
        u = np.linspace(0, TAU, 16); vv = np.linspace(0, 1, 4); Uu, Vv = np.meshgrid(u, vv)
        P = np.stack([.14 * np.cos(Uu), .48 * Vv, .14 * np.sin(Uu)], -1)
        E.surf(P, np.stack([Uu / TAU * .4, Vv * .3], -1), np.zeros(P.shape[:2] + (2,)), np.array([1, .55, .3, tr * .8 * dim]), Engine.grid_idx(4, 16), rimk=0)
    for k in range(5):
        a = tierA(k, t)
        if a <= 0: continue
        P, UV, SH = tier_pts(k, t)
        E.surf(P, UV, SH, np.append(GREEN * (.8 + .06 * k), a * .6 * dim), IDX_T, rimk=.6, fillk=.02)
    oa = ornA(t)
    if oa > 0:
        tw = .75 + .25 * np.sin(TAU * t * 1.2 + np.arange(len(ORN)))
        E.dots(ORN[:, :3], np.c_[ORN[:, 3:], oa * tw * dim], np.full(len(ORN), 160.))
        ch = (np.arange(len(LIGHTS)) / 6 - t * 2) % 1
        E.dots(LIGHTS, np.c_[np.tile([1, .9, .6], (len(LIGHTS), 1)), oa * (.35 + .65 * (ch < .3)) * dim], np.full(len(LIGHTS), 70.))
    sa = starA(t)
    if sa > 0:
        P, UV, SH = star_pts(t); s = 1 + .35 * (1 - ramp(t, 14.22, 15.2))
        P = (P - [0, 4.35, 0]) * s + [0, 4.35, 0]
        E.surf(P, UV, SH, np.append(GOLD * 1.4, sa), IDX_S, rimk=0, fillk=.35)
        E.dots(np.array([[0, 4.35, 0]]), np.array([[1, .85, .4, sa]]), np.array([900.]))
    sn = SNOW.copy(); sn[:, 1] = (SNOW[:, 1] - t / D * 7 * SNOW[:, 3]) % 7
    sn[:, 0] += .15 * np.sin(TAU * t / D * 3 + SNOW[:, 2])
    E.dots(sn[:, :3], np.tile([.9, .95, 1, .55], (len(sn), 1)), np.full(len(sn), 45.))
    if ha > 0:
        a_ = np.linspace(-.55, .55, 26); b_ = np.linspace(-.4125, .4125, 20); A, B = np.meshgrid(a_, b_)
        P = H0 + A[..., None] * HTU + B[..., None] * HTV + (.05 + .22 * A ** 2)[..., None] * HN
        UV = np.stack([(A + .55) / 1.1, 1 - (B + .4125) / .825], -1); SH = np.zeros(UV.shape); IX = Engine.grid_idx(20, 26)
        hi = hiA(t); pu = 1 + .08 * math.sin(TAU * (t - 11.05) / 1.115)
        E.surf(P, UV, SH, np.array([.55, 1., .7, ha * .8]), IX, E.hB, rimk=0, fillk=0)
        E.surf(P, UV, SH, np.array([.5, 1., .65, ha * (1 - hi) * .9]), IX, E.hH, rimk=0, fillk=0)
        if hi > 0: E.surf(P, UV, SH, np.array([1., .95, .75, hi * 2. * pu]), IX, E.hH, rimk=0, fillk=0)
    sd = flying(t, NSPR, sp_start, sp_tgt, sp_arr, sp_dur, sp_back, sp_h, sp_lang, sp_g, (GOLD, GREEN), E.RECTS)
    if sd is not None: E.sprites(sd, R, U)
    return E.finish(BG)
