import math, numpy as np, sys
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2), os.path.join(AQUI, '..', '..', 'planta', 'rosa')]
import computador
from kit import ramp, cl, lerp, ss, TAU, pulse
from wordgl import Engine, catmull, flying
from langs import font_for
D = 25.0
LANGS = [("Português", "Olá"), ("Inglês", "Hello"), ("Espanhol", "Hola"), ("Francês", "Bonjour"), ("Italiano", "Ciao"), ("Alemão", "Hallo"),
         ("Holandês", "Hoi"), ("Sueco", "Hej"), ("Norueguês", "Hei"), ("Finlandês", "Moi"), ("Islandês", "Halló"), ("Polonês", "Cześć"),
         ("Tcheco", "Ahoj"), ("Húngaro", "Szia"), ("Romeno", "Salut"), ("Russo", "Привет"), ("Ucraniano", "Привіт"), ("Búlgaro", "Здравей"),
         ("Sérvio", "Здраво"), ("Croata", "Bok"), ("Grego", "Γεια σου"), ("Turco", "Merhaba"), ("Árabe", "مرحبا"), ("Hebraico", "שלום"),
         ("Persa", "سلام"), ("Hindi", "नमस्ते"), ("Bengali", "নমস্কার"), ("Tâmil", "வணக்கம்"), ("Telugo", "నమస్కారం"), ("Japonês", "こんにちは"),
         ("Coreano", "안녕하세요"), ("Chinês", "你好"), ("Tailandês", "สวัสดี"), ("Vietnamita", "Xin chào"), ("Indonésio", "Halo"),
         ("Filipino", "Kumusta"), ("Suaíli", "Jambo"), ("Zulu", "Sawubona"), ("Xhosa", "Molo"), ("Amárico", "ሰላም"), ("Havaiano", "Aloha"),
         ("Maori", "Kia ora"), ("Samoano", "Talofa"), ("Irlandês", "Dia dhuit"), ("Galês", "Helo"), ("Estoniano", "Tere"), ("Letão", "Sveiki"),
         ("Lituano", "Labas"), ("Georgiano", "გამარჯობა"), ("Armênio", "Բարեւ"), ("Mongol", "Сайн байна уу"), ("Esperanto", "Saluton"),
         ("Latim", "Salve"), ("Catalão", "Hola"), ("Basco", "Kaixo"), ("Galego", "Ola")]
HERO = [([("Bonjour", 0), ("Ciao", 0), ("Hallo", 0)], 80), ([("Merhaba", 0), ("こんにちは", 0)], 82),
        ([("Olá", 1)], 200), ([("Hello", 1)], 165), ([("Привет", 0), ("नमस्ते", 0), ("你好", 0)], 84),
        ([("Hola", 0), ("Aloha", 0), ("안녕하세요", 0)], 78), ([("مرحبا", 0), ("Jambo", 0), ("Xin chào", 0)], 74)]
E = Engine('globo', LANGS, HERO); NL = len(LANGS)
G = [0.84 + 2.23 * k for k in range(11)]; END0 = 23.2
C = np.array([0, 2.45, 0]); RAD = 1.55
NU, NV = 64, 34
def sphere_pts(t):
    u = np.linspace(0, TAU, NU); v = np.linspace(0, math.pi, NV); U, V = np.meshgrid(u, v)
    P = np.stack([RAD * np.sin(V) * np.cos(U), RAD * np.cos(V), RAD * np.sin(V) * np.sin(U)], -1) + C
    UV = np.stack([U / TAU * 5.0 - t / D, V / math.pi * 2.4], -1)
    return P, UV, np.stack([np.zeros_like(U), np.zeros_like(U)], -1)
IDX_SP = Engine.grid_idx(NV, NU)
def ring_pts(k, t):
    tilt = [.42, -.62][k]; r0 = [2.25, 2.7][k]; w = .2
    u = np.linspace(0, TAU, 90); v = np.linspace(-1, 1, 4); U, V = np.meshgrid(u, v)
    rr = r0 + w * V
    x, z = rr * np.cos(U), rr * np.sin(U); y = np.zeros_like(U) + V * .02
    y2 = y * math.cos(tilt) - z * math.sin(tilt); z2 = y * math.sin(tilt) + z * math.cos(tilt)
    P = np.stack([x, y2, z2], -1) + C
    UV = np.stack([U / TAU * 9 * (1 if k else -1) + (t / D) * (2 if k else -2), V * .12 + .5 + k * .3], -1)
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
    P, _, _ = sphere_pts(0); TG.append(P[rng.integers(2, NV - 2), rng.integers(0, NU)])
sp_tgt = np.array(TG)
def globeA(t): return ramp(t, .9, 4.6) * (1 - ramp(t, END0, 24.5))
def ringA(k, t): return ramp(t, 5.3 + k * .8, 7.3 + k * .8) * (1 - ramp(t, END0, 24.3))
def hA(t): return ramp(t, 10.25, 10.95) * (1 - ramp(t, 13.35, 13.95))
def hiA(t): return ramp(t, 11.05, 11.55) * (1 - ramp(t, 13.25, 13.8))
# destaque: painel na frente do 2º andar
H0 = np.array([0, 2.75, 1.62]); HN = np.array([0, .15, 1.]); HN /= np.linalg.norm(HN)
HTU = np.cross([0, 1., 0], HN); HTU /= np.linalg.norm(HTU); HTV = np.cross(HN, HTU)
KEYS = [(0.0, (0, 2.5, 8.2), (0, 2.4, 0), 50), (3.07, (1.4, 2.8, 7.2), (0, 2.45, 0), 50), (5.30, (3.4, 3.6, 5.6), (0, 2.45, 0), 50),
        (7.53, (2.0, 5.6, 4.4), (0, 2.45, 0), 52), (9.76, (1.2, 3.0, 2.9), (0, 2.7, .6), 52),
        (10.75, tuple(H0 + HN * .98), tuple(H0 + HN * .05 + HTV * .03), 50), (13.25, tuple(H0 + HN * .8), tuple(H0 + HN * .05 + HTV * .03), 50),
        (14.22, (-1.0, 3.6, 3.2), (0, 2.5, 0), 54), (16.45, (-4.2, 3.0, 2.2), (0, 2.45, 0), 50), (18.68, (-3.6, 1.4, -3.4), (0, 2.45, 0), 50),
        (20.91, (2.6, 4.4, -4.0), (0, 2.45, 0), 50), (22.10, (.5, 2.7, 8.4), (0, 2.4, 0), 48), (23.14, (0, 2.6, 8.4), (0, 2.4, 0), 48)]
KT = np.array([k[0] for k in KEYS]); KP = np.array([k[1] for k in KEYS], float); KL = np.array([k[2] for k in KEYS], float); KF = np.array([k[3] for k in KEYS], float)
NPH = int(round(E.meta['n'] * (5.0 * 2.4 * .64 + 9 * .24 * 2), -2))
GREEN = np.array([.35, .8, 1.]); GOLD = np.array([1., .78, .35])
def fmt(n): return f'{int(n):,}'.replace(',', '.')
PH = [('voando', 0, G[1], (120, 200, 255)), ('globo', G[1], G[2], (90, 200, 255)), ('órbitas', G[2], G[4], (255, 200, 90)),
      ('mundo', G[4], G[9], (130, 230, 255)), ('frase', G[9], END0, (240, 236, 246)), ('recomeçando', END0, D, (120, 200, 255))]
CODE = [(0, '['), ] + [(0 if i < 30 else 1, '  {"idioma": "%s", "texto": "%s"},' % (a, b)) for i, (a, b) in enumerate(LANGS)] + [(1, ']'), (4, '// %d idiomas · %s frases · um mundo' % (NL, fmt(NPH)))]
S = dict(name='globo', file='globo.py', mode='raw', dur=D, phases=PH, code=CODE, lang='json', font_for=font_for, robot=False, big=False,
         tabs=['ola.json', 'globo.py', 'orbitas.py'], valcol=(130, 210, 255), accent=(90, 200, 255),
         caption=('pov: escrevi “Olá” %s vezes…' % fmt(NPH), 'em %d idiomas' % NL), info='OpenGL',
         counters=lambda t: [('frases', fmt(NPH * (1 - (1 - cl((t - .3) / 9.46)) ** 2.2) * (1 - ramp(t, END0, 24.85))), '/ ' + fmt(NPH)),
                             ('idiomas', str(int(round(NL * ramp(t, .3, 7.4) * (1 - ramp(t, END0, 24.85))))), f'/ {NL}')],
         extra_overlay=None,
         music=dict(root=59, mode='maj', bpm=107.6, inst='rhodes', inten=[1, 1, 2, 2, 1, 0], off=.84, mel1=True),
         sfx=[('whoosh', .2, 4.2, .8), ('sparkle', 1, 4, .5), ('sparkle', 7.6, 2.5, .8), ('whoosh', 9.6, 1.2), ('whoosh', 10.2, 1.2), ('bell', 11.05),
              ('whoosh', 13.35, 1.2), ('sparkle', 14.2, 2, 1), ('bell', 21.15), ('rise', 23.15, 1.8, .8)])
from PIL import ImageFont
F_Q = computador.abrir_fonte('/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf', 38)
def quote(d, t):
    qa = ramp(t, 21.2, 21.9) * (1 - ramp(t, 22.95, 23.4))
    if qa <= 0: return
    from kit import W, SCY, SCH
    for k, q in enumerate(['Tem muitos jeitos de dizer olá.', 'Todos querem dizer: que bom te ver.']):
        d.text(((W - F_Q.getlength(q)) / 2, SCY + SCH - 190 + k * 52), q, font=F_Q, fill=(230, 240, 255, int(255 * qa)))
S['extra_overlay'] = quote
BG = (6 / 255, 8 / 255, 12 / 255)
def draw(t, v):
    pos, tg, fov = catmull(KT, KP, t, D), catmull(KT, KL, t, D), float(catmull(KT, KF, t, D))
    M, R, U = E.mats(pos, tg, fov); E.begin(M, BG)
    ha = hA(t); dim = 1 - .6 * ha
    E.dots(STARS, np.tile([1, 1, 1, .5], (len(STARS), 1)), np.full(len(STARS), 30.))
    ga = globeA(t)
    if ga > 0:
        P, UV, SH = sphere_pts(t)
        rows = max(2, int(NV * ramp(t, .9, 4.4))) if t < 8 else NV
        E.surf(P[:rows], UV[:rows], SH[:rows], np.append(GREEN, ga * .62 * dim), Engine.grid_idx(rows, NU), rimk=0, fillk=.035)
        E.dots(C[None], np.array([[.3, .6, 1, ga * .5 * dim]]), np.array([5200.]))
    for k in range(2):
        ra = ringA(k, t)
        if ra <= 0: continue
        P, UV, SH = ring_pts(k, t)
        E.surf(P, UV, SH, np.append([GOLD, np.array([1, .5, .75])][k], ra * .9 * dim), IDX_R, rimk=0, fillk=.06)
    if ha > 0:
        a_ = np.linspace(-.55, .55, 26); b_ = np.linspace(-.4125, .4125, 20); A, B = np.meshgrid(a_, b_)
        P = H0 + A[..., None] * HTU + B[..., None] * HTV + (.05 + .22 * A ** 2)[..., None] * HN
        UV = np.stack([(A + .55) / 1.1, 1 - (B + .4125) / .825], -1); SH = np.zeros(UV.shape); IX = Engine.grid_idx(20, 26)
        hi = hiA(t); pu = 1 + .08 * math.sin(TAU * (t - 11.05) / 1.115)
        E.surf(P, UV, SH, np.array([.5, .8, 1., ha * .8]), IX, E.hB, rimk=0, fillk=0)
        E.surf(P, UV, SH, np.array([.45, .75, 1., ha * (1 - hi) * .9]), IX, E.hH, rimk=0, fillk=0)
        if hi > 0: E.surf(P, UV, SH, np.array([.85, .95, 1., hi * 2. * pu]), IX, E.hH, rimk=0, fillk=0)
    sd = flying(t, NSPR, sp_start, sp_tgt, sp_arr, sp_dur, sp_back, sp_h, sp_lang, sp_g, (GOLD, GREEN), E.RECTS)
    if sd is not None: E.sprites(sd, R, U)
    return E.finish(BG)
