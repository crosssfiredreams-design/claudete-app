import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Superfície', 0, 4, (120, 200, 255)), ('Mergulho', 4, 9, (80, 150, 255)), ('Água-viva', 9, 15, (255, 120, 230)),
      ('Abismo', 15, 20, (120, 255, 230)), ('Subindo', 20, 24, (120, 200, 255))]
CODE = [(0, '# fundo_do_mar.py: mergulho em pontos'), (0, 'from pontos import Tela, Mar, AguaViva'), (0, 'mar = Mar(profundidade=1_000)'),
        (1, 'tela.camera.descer(ate=200)'), (1, 'mar.cardume(peixes=40)'),
        (2, 'av = AguaViva(cor="#ff6be6")'), (2, 'av.pulsar(bpm=40); av.brilhar()'),
        (3, 'tela.camera.descer(ate=1_000)'), (3, 'mar.bioluminescencia(pontos=300)')]
def depth(t): return 1000 * ss((t - 4) / 12) * (1 - ss((t - 20) / 3.6)) if t > 4 else 0.
S = dict(name='mar', file='fundo_do_mar.py', mode='dots', dur=D, phases=PH, code=CODE,
         caption=('pov: mergulhei no fundo do mar', 'dentro do código'), info='262×255 pontos', accent=(255, 110, 230),
         bloom_thr=175, bloom_k=1.0, mood=lambda t: 'wow' if 9 < t < 20 else 'happy',
         counters=lambda t: [('profundidade', f'{depth(t):,.0f} m'.replace(',', '.'), ''), ('luz', f'{100 * math.exp(-depth(t) / 120):.0f}%', '')],
         info_lines={'Superfície': ('mar = "calmo"', 'raios de sol na água'), 'Mergulho': ('prof = 200 m', 'um cardume passa'),
                     'Água-viva': ('pulso = 40 bpm', 'ela brilha no escuro'), 'Abismo': ('luz = 0%', 'bioluminescência'),
                     'Subindo': ('loop', 'de volta à luz')},
         music=dict(root=54, mode='min', bpm=76, inst='rhodes', inten=[0, 1, 2, 1, 0], mel1=True, lp=6000),
         sfx=[('splash', 3.8, 2), ('bubble', 4, 5, 1.2), ('bubble', 12, 6, .8), ('sparkle', 15.5, 4, .6), ('rise', 20, 3, .5)])
rng = np.random.default_rng(31)
BUB = [(rng.uniform(0, 524), rng.uniform(0, 1), int(rng.integers(1, 4)), rng.uniform(1, 3)) for _ in range(70)]
FISH = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 6)) for _ in range(40)]
BIO = [(rng.uniform(0, 524), rng.uniform(0, 510), rng.uniform(0, 6), rng.uniform(.5, 1)) for _ in range(260)]
JEL = [(150, 1.0, 0), (380, .55, 2), (90, .4, 4), (440, .35, 1)]
def jelly(c, x, y, s, t, ph, a):
    p = .5 + .5 * math.sin(TAU * t * 2 / 3 + ph)
    w = 46 * s * (1 + .12 * p); h = 34 * s * (1 - .08 * p)
    g = cairo.RadialGradient(x, y, 0, x, y, w * 1.2); g.add_color_stop_rgba(0, 1, .6, .95, .9 * a); g.add_color_stop_rgba(1, .6, .3, 1, .15 * a)
    c.move_to(x - w, y); c.curve_to(x - w, y - h * 1.3, x + w, y - h * 1.3, x + w, y)
    for k in range(6): c.line_to(x + w - (k + .5) * 2 * w / 6, y + 6 * s * (k % 2))
    c.close_path(); c.set_source(g); c.fill()
    for k in range(7):
        xx = x - w * .8 + k * w * 1.6 / 6
        c.move_to(xx, y)
        for j in range(1, 9): c.line_to(xx + 8 * s * math.sin(TAU * t / 2 + j * .6 + k + ph), y + j * 14 * s)
        c.set_source_rgba(1, .55, .95, .55 * a); c.set_line_width(1.6 * s); c.stroke()
def draw(t, v):
    surf, c = cairo_canvas(); dp = depth(t); k = math.exp(-dp / 160)
    g = cairo.LinearGradient(0, 0, 0, 510)
    g.add_color_stop_rgb(0, .1 * k + .01, .45 * k + .01, .75 * k + .04); g.add_color_stop_rgb(1, .02 * k, .15 * k + .01, .35 * k + .03)
    c.set_source(g); c.paint()
    surf_a = 1 - ramp(dp, 0, 120)
    if surf_a > 0:     # superfície e raios de sol
        c.set_source_rgba(.6, .85, 1, surf_a * .8)
        c.move_to(0, 40)
        for x in range(0, 540, 12): c.line_to(x, 40 + 5 * math.sin(x / 30 + TAU * t / 2))
        c.line_to(524, 0); c.line_to(0, 0); c.close_path(); c.fill()
        for kk in range(7):
            x = 40 + kk * 75 + 20 * math.sin(TAU * t / 6 + kk)
            g2 = cairo.LinearGradient(x, 40, x + 60, 510); g2.add_color_stop_rgba(0, .8, .95, 1, .25 * surf_a); g2.add_color_stop_rgba(1, .8, .95, 1, 0)
            c.move_to(x, 40); c.line_to(x + 20, 40); c.line_to(x + 90, 510); c.line_to(x + 50, 510); c.close_path(); c.set_source(g2); c.fill()
    # areia (só perto da superfície e no fundo)
    floor = ramp(dp, 850, 1000)
    if floor > 0:
        c.set_source_rgba(.12, .1, .2, floor); c.move_to(0, 470); c.curve_to(150, 450, 350, 480, 524, 460); c.line_to(524, 510); c.line_to(0, 510); c.fill()
    # cardume
    fsh = pulse(t, 5, 12, 1.5, 1.5)
    for fx, fy, ph in FISH:
        u = ((t - 5) / 7) % 1
        x = lerp(-80, 600, u) + fx * 60 + 6 * math.sin(TAU * t + ph); y = 250 + fy * 50 + 20 * math.sin(TAU * u + fx)
        c.set_source_rgba(.75, .85, .95, fsh * .9); c.save(); c.translate(x, y); c.scale(2.2, 1); c.arc(0, 0, 4, 0, TAU); c.restore(); c.fill()
        c.move_to(x - 9, y); c.line_to(x - 15, y - 4); c.line_to(x - 15, y + 4); c.close_path(); c.fill()
    # bioluminescência
    bio = ramp(dp, 500, 950)
    for x, y, ph, b in BIO:
        a = bio * b * (.5 + .5 * math.sin(TAU * t / 2 + ph * 3))
        if a > .05: c.set_source_rgba(.4, 1, .9, a); c.arc(x + 6 * math.sin(TAU * t / 8 + ph), y, 1.4, 0, TAU); c.fill()
    # águas-vivas
    ja = pulse(t, 8.5, 21, 1.5, 2)
    for i, (x, s, ph) in enumerate(JEL):
        if i > 0 and dp < 400: continue
        y = 300 - 60 * math.sin(TAU * t / 12 + ph) - 40 * (1 - ramp(t, 8.5, 11))
        jelly(c, x + 30 * math.sin(TAU * t / 8 + ph), y, s * 1.3, t, ph, ja * (1 if i == 0 else ramp(dp, 400, 800)))
    for x, y0, m, r in BUB:   # bolhas subindo
        y = 510 - ((y0 + t / D * m) % 1) * 560
        c.set_source_rgba(.8, .95, 1, .5); c.set_line_width(1); c.arc(x + 5 * math.sin(y / 30), y, r, 0, TAU); c.stroke()
    return surf_rgb(surf)
