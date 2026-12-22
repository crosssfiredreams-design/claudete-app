import math, numpy as np, sys
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2), os.path.join(AQUI, '..', '..', 'planta', 'rosa')]
import computador
from kit import ramp, cl, lerp, ss, TAU, pulse
from wordgl import Engine, catmull, flying
from langs import font_for
D = 25.0
LANGS = [("Português", "Obrigado"), ("Inglês", "Thank you"), ("Espanhol", "Gracias"), ("Francês", "Merci"), ("Italiano", "Grazie"),
         ("Alemão", "Danke"), ("Holandês", "Dank je"), ("Sueco", "Tack"), ("Norueguês", "Takk"), ("Dinamarquês", "Tak"), ("Finlandês", "Kiitos"),
         ("Polonês", "Dziękuję"), ("Tcheco", "Děkuji"), ("Eslovaco", "Ďakujem"), ("Húngaro", "Köszönöm"), ("Romeno", "Mulțumesc"),
         ("Russo", "Спасибо"), ("Ucraniano", "Дякую"), ("Búlgaro", "Благодаря"), ("Sérvio", "Хвала"), ("Croata", "Hvala"), ("Grego", "Ευχαριστώ"),
         ("Turco", "Teşekkürler"), ("Árabe", "شكرا"), ("Hebraico", "תודה"), ("Persa", "ممنون"), ("Hindi", "धन्यवाद"), ("Bengali", "ধন্যবাদ"),
         ("Tâmil", "நன்றி"), ("Japonês", "ありがとう"), ("Coreano", "감사합니다"), ("Chinês", "谢谢"), ("Tailandês", "ขอบคุณ"), ("Vietnamita", "Cảm ơn"),
         ("Indonésio", "Terima kasih"), ("Filipino", "Salamat"), ("Suaíli", "Asante"), ("Zulu", "Ngiyabonga"), ("Xhosa", "Enkosi"),
         ("Amárico", "አመሰግናለሁ"), ("Havaiano", "Mahalo"), ("Irlandês", "Go raibh maith agat"), ("Galês", "Diolch"), ("Estoniano", "Aitäh"),
         ("Letão", "Paldies"), ("Lituano", "Ačiū"), ("Georgiano", "მადლობა"), ("Armênio", "Շնորհակալություն"), ("Esperanto", "Dankon"),
         ("Catalão", "Gràcies"), ("Basco", "Eskerrik asko"), ("Galego", "Grazas"), ("Islandês", "Takk fyrir"), ("Maltês", "Grazzi")]
HERO = [([("Merci", 0), ("Grazie", 0), ("Danke", 0)], 84), ([("Gracias", 0), ("ありがとう", 0)], 82),
        ([("Obrigado", 1)], 190), ([("Thank you", 1)], 160), ([("Спасибо", 0), ("谢谢", 0), ("Asante", 0)], 84),
        ([("Kiitos", 0), ("Mahalo", 0), ("감사합니다", 0)], 78), ([("شكرا", 0), ("Teşekkürler", 0), ("Salamat", 0)], 74)]
E = Engine('girassolw', LANGS, HERO); NL = len(LANGS)
G = [0.84 + 2.23 * k for k in range(11)]; END0 = 23.2
C = np.array([0, 3.2, 0]); FN = np.array([0, .26, 1.]); FN /= np.linalg.norm(FN)
EX = np.cross([0, 1., 0], FN); EX /= np.linalg.norm(EX); EY = np.cross(FN, EX)
NU, NV = 13, 16
def petal_pts(i, ring, t, op):
    n = 20; a = (i + .5 * ring) / n * TAU + .02 * math.sin(TAU * t / 5 + i)
    U, V = np.meshgrid(np.linspace(-1, 1, NU), np.linspace(0, 1, NV))
    L = (1.25 - .12 * ring) * lerp(.35, 1, op); W = .2
    r = .62 + V * L; hw = W * np.sin(np.pi * np.clip(V * .92 + .06, 0, 1)) ** .7
    lift = lerp(.9, .08 + .05 * ring, op)
    d = np.cos(a) * EX + np.sin(a) * EY; tng = -np.sin(a) * EX + np.cos(a) * EY
    P = C + r[..., None] * d * math.cos(lift) + (r * math.sin(lift) + .08 * (U * hw) ** 2 / W)[..., None] * FN + (U * hw)[..., None] * tng
    UV = np.stack([(U + 1) * .35 + i * .13, V * 1.2 + ring * .5], -1)
    return P, UV, np.stack([U, V], -1)
IDX_P = Engine.grid_idx(NV, NU)
def disc_pts(t):
    U, V = np.meshgrid(np.linspace(0, TAU, 60), np.linspace(0, 1, 12))
    r = .64 * V; dome = .14 * (1 - V ** 2)
    P = C + (r * np.cos(U))[..., None] * EX + (r * np.sin(U))[..., None] * EY + dome[..., None] * FN
    UV = np.stack([.5 + r * np.cos(U) * 1.4, .5 + r * np.sin(U) * 1.4], -1)
    return P, UV, np.zeros(UV.shape)
IDX_D = Engine.grid_idx(12, 60)
def stem_pts():
    U, V = np.meshgrid(np.linspace(0, TAU, 12), np.linspace(0, 1, 30))
    x = .08 * np.sin(V * 2.5); y = V * 2.55; P = np.stack([x + .06 * np.cos(U), y, -.3 * V + .06 * np.sin(U)], -1)
    return P, np.stack([U / TAU * .3, V * 3.5], -1), np.zeros(U.shape + (2,))
IDX_ST = Engine.grid_idx(30, 12)
def leaf_pts(k):
    U, V = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 14))
    sd = 1 if k == 0 else -1; by = [1.1, 1.7][k]; L = .95
    hw = .3 * np.sin(np.pi * V) ** .8
    P = np.stack([sd * (.06 + V * L * .9), by + V * .35 - .35 * V ** 2 + .12 * np.abs(U) * hw, -.14 * by + U * hw], -1)
    return P, np.stack([(U + 1) * .3 + k, V * 1.1], -1), np.stack([U, V], -1)
IDX_L = Engine.grid_idx(14, 11)
rng = np.random.default_rng(5)
STARS = np.c_[rng.uniform(-9, 9, 400), rng.uniform(-4, 9, 400), rng.uniform(-9, -3, 400)]
NSPR = 900
sp_lang = rng.integers(0, NL, NSPR); sp_g = rng.random(NSPR) < .25
sp_start = np.c_[rng.uniform(-3.4, 3.4, NSPR), rng.uniform(.2, 5.2, NSPR), rng.uniform(-2.5, 2.8, NSPR)]
sp_h = rng.uniform(.07, .17, NSPR); sp_arr = rng.uniform(.8, 4.8, NSPR); sp_dur = np.minimum(rng.uniform(1.2, 2., NSPR), sp_arr - .3)
sp_back = rng.uniform(END0, 23.85, NSPR)
TG = []
for i in range(NSPR):
    if sp_g[i]:
        P, _, _ = stem_pts(); TG.append(P[rng.integers(0, 30), rng.integers(0, 12)])
    else:
        P, _, _ = petal_pts(int(rng.integers(0, 20)), int(rng.integers(0, 2)), 0, 0.); TG.append(P[rng.integers(2, NV), rng.integers(0, NU)])
sp_tgt = np.array(TG)
def headA(t): return ramp(t, .9, 4.4) * (1 - ramp(t, END0, 24.5))
def stemA(t): return ramp(t, 1.5, 5.0) * (1 - ramp(t, END0, 24.5))
def openA(t): return ramp(t, 5.3, 9.6) * (1 - ramp(t, END0 + .2, 24.8))
def hA(t): return ramp(t, 10.25, 10.95) * (1 - ramp(t, 13.35, 13.95))
def hiA(t): return ramp(t, 11.05, 11.55) * (1 - ramp(t, 13.25, 13.8))
# destaque: painel na frente do 2º andar
H0 = C + EX * .95 + EY * .55 + FN * .22; HN = FN.copy(); HN /= np.linalg.norm(HN)
HTU = np.cross([0, 1., 0], HN); HTU /= np.linalg.norm(HTU); HTV = np.cross(HN, HTU)
KEYS = [(0.0, (0, 2.4, 7.8), (0, 2.3, 0), 50), (3.07, (1.0, 2.6, 6.8), (0, 2.45, 0), 50), (5.30, (1.8, 3.4, 5.6), (0, 2.9, 0), 48),
        (7.53, (.4, 4.0, 4.6), (0, 3.2, 0), 48), (9.76, (-1.4, 3.6, 2.6), (0, 3.25, .3), 52),
        (10.75, tuple(H0 + HN * .98), tuple(H0 + HN * .05 + HTV * .03), 50), (13.25, tuple(H0 + HN * .8), tuple(H0 + HN * .05 + HTV * .03), 50),
        (14.22, (.2, 3.4, 1.4), (0, 3.25, 0), 58), (16.45, (2.6, 2.6, 3.6), (0, 2.8, 0), 50), (18.68, (-2.8, 3.8, 3.6), (0, 2.8, 0), 48),
        (20.91, (-3.4, 2.6, 1.6), (0, 2.6, 0), 48), (22.10, (-.4, 2.8, 8.0), (0, 2.5, 0), 46), (23.14, (0, 2.6, 8.2), (0, 2.4, 0), 46)]
KT = np.array([k[0] for k in KEYS]); KP = np.array([k[1] for k in KEYS], float); KL = np.array([k[2] for k in KEYS], float); KF = np.array([k[3] for k in KEYS], float)
NPH = int(round(E.meta['n'] * (40 * .7 * 1.2 * .5 + 1.4 + 1.2 + 1.3), -2))
GREEN = np.array([.32, 1., .5]); GOLD = np.array([1., .8, .2])
def fmt(n): return f'{int(n):,}'.replace(',', '.')
PH = [('botão', 0, G[1], (255, 210, 80)), ('caule', G[1], G[2], (90, 230, 140)), ('flor', G[2], G[9], (255, 200, 60)),
      ('frase', G[9], END0, (240, 236, 246)), ('recomeçando', END0, D, (255, 210, 80))]
CODE = [(0, '['), ] + [(0 if i < 30 else 1, '  {"idioma": "%s", "texto": "%s"},' % (a, b)) for i, (a, b) in enumerate(LANGS)] + [(1, ']'), (4, '// %d idiomas · %s frases · um girassol' % (NL, fmt(NPH)))]
S = dict(name='girassolw', file='girassol.py', mode='raw', dur=D, phases=PH, code=CODE, lang='json', font_for=font_for, robot=False, big=False,
         tabs=['obrigado.json', 'girassol.py', 'petalas.py'], valcol=(255, 210, 90), accent=(255, 200, 60),
         caption=('pov: escrevi “Obrigado” %s vezes…' % fmt(NPH), 'em %d idiomas' % NL), info='OpenGL',
         counters=lambda t: [('frases', fmt(NPH * (1 - (1 - cl((t - .3) / 9.46)) ** 2.2) * (1 - ramp(t, END0, 24.85))), '/ ' + fmt(NPH)),
                             ('idiomas', str(int(round(NL * ramp(t, .3, 7.4) * (1 - ramp(t, END0, 24.85))))), f'/ {NL}')],
         extra_overlay=None,
         music=dict(root=60, mode='maj', bpm=107.6, inst='pluck', inten=[1, 1, 2, 2, 1, 0], off=.84, mel1=True),
         sfx=[('whoosh', .2, 4.2, .8), ('sparkle', 1, 4, .5), ('sparkle', 7.6, 2.5, .8), ('whoosh', 9.6, 1.2), ('whoosh', 10.2, 1.2), ('bell', 11.05),
              ('whoosh', 13.35, 1.2), ('sparkle', 14.2, 2, 1), ('bell', 21.15), ('rise', 23.15, 1.8, .8)])
from PIL import ImageFont
F_Q = computador.abrir_fonte('/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf', 38)
def quote(d, t):
    qa = ramp(t, 21.2, 21.9) * (1 - ramp(t, 22.95, 23.4))
    if qa <= 0: return
    from kit import W, SCY, SCH
    for k, q in enumerate(['Gratidão tem muitos nomes.', 'E todos florescem.']):
        d.text(((W - F_Q.getlength(q)) / 2, SCY + SCH - 190 + k * 52), q, font=F_Q, fill=(255, 240, 210, int(255 * qa)))
S['extra_overlay'] = quote
BG = (6 / 255, 8 / 255, 12 / 255)
def draw(t, v):
    pos, tg, fov = catmull(KT, KP, t, D), catmull(KT, KL, t, D), float(catmull(KT, KF, t, D))
    M, R, U = E.mats(pos, tg, fov); E.begin(M, BG)
    ha = hA(t); dim = 1 - .6 * ha
    E.dots(STARS, np.tile([1, 1, 1, .4], (len(STARS), 1)), np.full(len(STARS), 30.))
    sa = stemA(t)
    if sa > 0:
        P, UV, SH = stem_pts(); n = max(2, int(30 * ramp(t, 1.5, 4.6))) if t < 8 else 30
        E.surf(P[:n], UV[:n], SH[:n], np.append(GREEN, sa * 1.0 * dim), Engine.grid_idx(n, 12), rimk=0, fillk=.05)
        for k in range(2):
            la = sa * ramp(t, 2.6 + k * .6, 4.6 + k * .4) if t < 8 else sa
            if la > 0:
                P, UV, SH = leaf_pts(k); E.surf(P, UV, SH, np.append(GREEN, la * .85 * dim), IDX_L, rimk=.5, fillk=.04)
    hd = headA(t); op = openA(t)
    if hd > 0:
        for ring in (1, 0):
            for i in range(20):
                P, UV, SH = petal_pts(i, ring, t, op)
                E.surf(P, UV, SH, np.append(GOLD * (1 - .12 * ring), hd * .55 * dim), IDX_P, rimk=.55, fillk=.025, basek=1.)
        P, UV, SH = disc_pts(t)
        E.surf(P, UV, SH, np.array([1., .5, .15, hd * .85 * dim]), IDX_D, rimk=0, fillk=.05)
    if ha > 0:
        a_ = np.linspace(-.55, .55, 26); b_ = np.linspace(-.4125, .4125, 20); A, B = np.meshgrid(a_, b_)
        P = H0 + A[..., None] * HTU + B[..., None] * HTV + (.05 + .22 * A ** 2)[..., None] * HN
        UV = np.stack([(A + .55) / 1.1, 1 - (B + .4125) / .825], -1); SH = np.zeros(UV.shape); IX = Engine.grid_idx(20, 26)
        hi = hiA(t); pu = 1 + .08 * math.sin(TAU * (t - 11.05) / 1.115)
        E.surf(P, UV, SH, np.array([1., .75, .3, ha * .8]), IX, E.hB, rimk=0, fillk=0)
        E.surf(P, UV, SH, np.array([1., .7, .25, ha * (1 - hi) * .9]), IX, E.hH, rimk=0, fillk=0)
        if hi > 0: E.surf(P, UV, SH, np.array([1., .95, .7, hi * 2. * pu]), IX, E.hH, rimk=0, fillk=0)
    sd = flying(t, NSPR, sp_start, sp_tgt, sp_arr, sp_dur, sp_back, sp_h, sp_lang, sp_g, (GOLD, GREEN), E.RECTS)
    if sd is not None: E.sprites(sd, R, U)
    return E.finish(BG)
