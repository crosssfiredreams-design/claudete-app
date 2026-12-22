import math, numpy as np, sys
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2), os.path.join(AQUI, '..', '..', 'planta', 'rosa')]
import computador
from kit import ramp, cl, lerp, ss, TAU, pulse
from wordgl import Engine, catmull, flying
from langs import font_for
D = 25.0
LANGS = [("Português", "Mãe"), ("Inglês", "Mom"), ("Espanhol", "Mamá"), ("Francês", "Maman"), ("Italiano", "Mamma"), ("Alemão", "Mama"),
         ("Holandês", "Mama"), ("Sueco", "Mamma"), ("Dinamarquês", "Mor"), ("Finlandês", "Äiti"), ("Polonês", "Mama"), ("Tcheco", "Máma"),
         ("Húngaro", "Anya"), ("Romeno", "Mamă"), ("Russo", "Мама"), ("Ucraniano", "Мама"), ("Grego", "Μαμά"), ("Turco", "Anne"),
         ("Árabe", "ماما"), ("Hebraico", "אמא"), ("Persa", "مادر"), ("Hindi", "माँ"), ("Bengali", "মা"), ("Tâmil", "அம்மா"), ("Telugo", "అమ్మ"),
         ("Japonês", "お母さん"), ("Coreano", "엄마"), ("Chinês", "妈妈"), ("Tailandês", "แม่"), ("Vietnamita", "Mẹ"), ("Indonésio", "Ibu"),
         ("Filipino", "Nanay"), ("Suaíli", "Mama"), ("Zulu", "Umama"), ("Iorubá", "Màmá"), ("Amárico", "እናት"), ("Havaiano", "Makuahine"),
         ("Maori", "Whaea"), ("Irlandês", "Mamaí"), ("Galês", "Mam"), ("Estoniano", "Ema"), ("Letão", "Māte"), ("Lituano", "Mama"),
         ("Georgiano", "დედა"), ("Armênio", "Մայրիկ"), ("Esperanto", "Panjo"), ("Catalão", "Mare"), ("Basco", "Ama"), ("Croata", "Mama"),
         ("Albanês", "Nëna"), ("Cazaque", "Ана"), ("Mongol", "Ээж"), ("Islandês", "Mamma"), ("Galego", "Nai")]
HERO = [([("Maman", 0), ("Mamma", 0), ("Mama", 0)], 86), ([("Mamá", 0), ("お母さん", 0)], 82),
        ([("Mãe", 1)], 210), ([("Mom", 1)], 170), ([("Мама", 0), ("माँ", 0), ("妈妈", 0)], 86),
        ([("엄마", 0), ("Anne", 0), ("Ibu", 0)], 80), ([("ماما", 0), ("Mẹ", 0), ("Nanay", 0)], 76)]
E = Engine('coracaow', LANGS, HERO); NL = len(LANGS)
G = [0.84 + 2.23 * k for k in range(11)]; END0 = 23.2
C = np.array([0, 2.6, 0]); SC = 1.65; ZD = .85
NU, NV = 72, 26
def beat(t):
    ph = (t / (D / 22)) % 1
    return math.exp(-ph * 9) + .5 * math.exp(-max(0, ph - .2) * 12) * (ph > .2)
def heart_pts(t):
    u = np.linspace(0, TAU, NU); v = np.linspace(-math.pi / 2 * .98, math.pi / 2 * .98, NV); U, V = np.meshgrid(u, v)
    hx = 16 * np.sin(U) ** 3 / 16; hy = (13 * np.cos(U) - 5 * np.cos(2 * U) - 2 * np.cos(3 * U) - np.cos(4 * U)) / 16
    s = SC * (1 + .045 * beat(t)) * np.cos(V) ** .55
    P = np.stack([hx * s, hy * s, np.sin(V) * ZD * (1 + .045 * beat(t))], -1) + C
    UV = np.stack([U / TAU * 6.0, V / math.pi * 2.2 + .5], -1)
    return P, UV, np.zeros(U.shape + (2,))
IDX_H = Engine.grid_idx(NV, NU)
def ring_pts(k, t):
    tilt = .35; r0 = 2.55; w = .17
    u = np.linspace(0, TAU, 90); v = np.linspace(-1, 1, 4); U, V = np.meshgrid(u, v)
    rr = r0 + w * V; x, z = rr * np.cos(U), rr * np.sin(U) * .55; y = np.zeros_like(U)
    y2 = y * math.cos(tilt) - z * math.sin(tilt); z2 = y * math.sin(tilt) + z * math.cos(tilt)
    P = np.stack([x, y2 + .15, z2], -1) + C
    UV = np.stack([U / TAU * 9 + (t / D) * 2, V * .12 + .5], -1)
    return P, UV, np.stack([V, np.zeros_like(U)], -1)
IDX_R = Engine.grid_idx(4, 90)
rng = np.random.default_rng(5)
STARS = np.c_[rng.uniform(-9, 9, 400), rng.uniform(-4, 9, 400), rng.uniform(-9, -3, 400)]
NSPR = 900
sp_lang = rng.integers(0, NL, NSPR); sp_g = rng.random(NSPR) < .25
sp_start = np.c_[rng.uniform(-3.4, 3.4, NSPR), rng.uniform(.2, 5.2, NSPR), rng.uniform(-2.5, 2.8, NSPR)]
sp_h = rng.uniform(.07, .17, NSPR); sp_arr = rng.uniform(.8, 4.8, NSPR); sp_dur = np.minimum(rng.uniform(1.2, 2., NSPR), sp_arr - .3)
sp_back = rng.uniform(END0, 23.85, NSPR)
TG = []
for i in range(NSPR):
    P, _, _ = heart_pts(0); TG.append(P[rng.integers(1, NV - 1), rng.integers(0, NU)])
sp_tgt = np.array(TG)
def heartA(t): return ramp(t, .9, 4.6) * (1 - ramp(t, END0, 24.5))
def ringA(k, t): return ramp(t, 5.3, 7.3) * (1 - ramp(t, END0, 24.3))
def hA(t): return ramp(t, 10.25, 10.95) * (1 - ramp(t, 13.35, 13.95))
def hiA(t): return ramp(t, 11.05, 11.55) * (1 - ramp(t, 13.25, 13.8))
# destaque: painel na frente do 2º andar
H0 = np.array([0, 2.75, .74]); HN = np.array([0, .1, 1.]); HN /= np.linalg.norm(HN)
HTU = np.cross([0, 1., 0], HN); HTU /= np.linalg.norm(HTU); HTV = np.cross(HN, HTU)
KEYS = [(0.0, (0, 2.5, 8.2), (0, 2.4, 0), 50), (3.07, (1.4, 2.8, 7.2), (0, 2.45, 0), 50), (5.30, (3.4, 3.6, 5.6), (0, 2.45, 0), 50),
        (7.53, (2.0, 5.6, 4.4), (0, 2.45, 0), 52), (9.76, (1.2, 3.0, 2.9), (0, 2.7, .6), 52),
        (10.75, tuple(H0 + HN * .98), tuple(H0 + HN * .05 + HTV * .03), 50), (13.25, tuple(H0 + HN * .8), tuple(H0 + HN * .05 + HTV * .03), 50),
        (14.22, (-1.0, 3.6, 3.4), (0, 2.5, 0), 54), (16.45, (-3.0, 3.2, 4.8), (0, 2.5, 0), 50), (18.68, (1.2, 4.2, 5.4), (0, 2.5, 0), 50),
        (20.91, (3.2, 2.2, 4.6), (0, 2.5, 0), 50), (22.10, (.5, 2.7, 8.4), (0, 2.4, 0), 48), (23.14, (0, 2.6, 8.4), (0, 2.4, 0), 48)]
KT = np.array([k[0] for k in KEYS]); KP = np.array([k[1] for k in KEYS], float); KL = np.array([k[2] for k in KEYS], float); KF = np.array([k[3] for k in KEYS], float)
NPH = int(round(E.meta['n'] * (6.0 * 2.2 * .55 + 9 * .24), -2))
GREEN = np.array([1., .4, .62]); GOLD = np.array([1., .72, .8])
def fmt(n): return f'{int(n):,}'.replace(',', '.')
PH = [('voando', 0, G[1], (255, 150, 190)), ('coração', G[1], G[3], (255, 90, 140)), ('batendo', G[3], G[9], (255, 120, 170)),
      ('frase', G[9], END0, (240, 236, 246)), ('recomeçando', END0, D, (255, 150, 190))]
CODE = [(0, '['), ] + [(0 if i < 30 else 1, '  {"idioma": "%s", "texto": "%s"},' % (a, b)) for i, (a, b) in enumerate(LANGS)] + [(1, ']'), (4, '// %d idiomas · %s frases · um coração' % (NL, fmt(NPH)))]
S = dict(name='coracaow', file='coracao.py', mode='raw', dur=D, phases=PH, code=CODE, lang='json', font_for=font_for, robot=False, big=False,
         tabs=['mae.json', 'coracao.py', 'batida.py'], valcol=(255, 150, 190), accent=(255, 100, 160),
         caption=('pov: escrevi “Mãe” %s vezes…' % fmt(NPH), 'em %d idiomas' % NL), info='OpenGL',
         counters=lambda t: [('frases', fmt(NPH * (1 - (1 - cl((t - .3) / 9.46)) ** 2.2) * (1 - ramp(t, END0, 24.85))), '/ ' + fmt(NPH)),
                             ('idiomas', str(int(round(NL * ramp(t, .3, 7.4) * (1 - ramp(t, END0, 24.85))))), f'/ {NL}')],
         extra_overlay=None,
         music=dict(root=57, mode='maj', bpm=107.6, inst='piano', inten=[1, 1, 2, 2, 1, 0], off=.84, mel1=True),
         sfx=[('heart', 5.3 + k * D / 22, 1, .5) for k in range(14)] + [('whoosh', .2, 4.2, .8), ('sparkle', 1, 4, .5), ('sparkle', 7.6, 2.5, .8), ('whoosh', 9.6, 1.2), ('whoosh', 10.2, 1.2), ('bell', 11.05),
              ('whoosh', 13.35, 1.2), ('sparkle', 14.2, 2, 1), ('bell', 21.15), ('rise', 23.15, 1.8, .8)])
from PIL import ImageFont
F_Q = computador.abrir_fonte('/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf', 38)
def quote(d, t):
    qa = ramp(t, 21.2, 21.9) * (1 - ramp(t, 22.95, 23.4))
    if qa <= 0: return
    from kit import W, SCY, SCH
    for k, q in enumerate(['Em qualquer idioma,', 'é a primeira palavra do coração.']):
        d.text(((W - F_Q.getlength(q)) / 2, SCY + SCH - 190 + k * 52), q, font=F_Q, fill=(255, 225, 235, int(255 * qa)))
S['extra_overlay'] = quote
BG = (6 / 255, 8 / 255, 12 / 255)
def draw(t, v):
    pos, tg, fov = catmull(KT, KP, t, D), catmull(KT, KL, t, D), float(catmull(KT, KF, t, D))
    M, R, U = E.mats(pos, tg, fov); E.begin(M, BG)
    ha = hA(t); dim = 1 - .6 * ha
    E.dots(STARS, np.tile([1, 1, 1, .5], (len(STARS), 1)), np.full(len(STARS), 30.))
    ga = heartA(t)
    if ga > 0:
        P, UV, SH = heart_pts(t)
        E.surf(P, UV, SH, np.append(GREEN, ga * .6 * dim), IDX_H, rimk=0, fillk=.03)
        E.dots(C[None] + [0, .2, 0], np.array([[1, .3, .55, ga * .45 * dim * (.7 + .3 * beat(t))]]), np.array([6000.]))
    ra = ringA(0, t)
    if ra > 0:
        P, UV, SH = ring_pts(0, t); E.surf(P, UV, SH, np.append(GOLD, ra * .85 * dim), IDX_R, rimk=0, fillk=.06)
    if ha > 0:
        a_ = np.linspace(-.55, .55, 26); b_ = np.linspace(-.4125, .4125, 20); A, B = np.meshgrid(a_, b_)
        P = H0 + A[..., None] * HTU + B[..., None] * HTV + (.05 + .22 * A ** 2)[..., None] * HN
        UV = np.stack([(A + .55) / 1.1, 1 - (B + .4125) / .825], -1); SH = np.zeros(UV.shape); IX = Engine.grid_idx(20, 26)
        hi = hiA(t); pu = 1 + .08 * math.sin(TAU * (t - 11.05) / 1.115)
        E.surf(P, UV, SH, np.array([1., .5, .7, ha * .8]), IX, E.hB, rimk=0, fillk=0)
        E.surf(P, UV, SH, np.array([1., .45, .65, ha * (1 - hi) * .9]), IX, E.hH, rimk=0, fillk=0)
        if hi > 0: E.surf(P, UV, SH, np.array([1., .85, .9, hi * 2. * pu]), IX, E.hH, rimk=0, fillk=0)
    sd = flying(t, NSPR, sp_start, sp_tgt, sp_arr, sp_dur, sp_back, sp_h, sp_lang, sp_g, (GOLD, GREEN), E.RECTS)
    if sd is not None: E.sprites(sd, R, U)
    return E.finish(BG)
