import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Ilha', 0, 4, (120, 220, 170)), ('Tremor', 4, 8, (255, 180, 90)), ('Erupção', 8, 15, (255, 90, 40)),
      ('Lava no mar', 15, 19.5, (255, 140, 80)), ('Esfriando', 19.5, 24, (160, 170, 200))]
CODE = [(0, '# vulcao.py: uma erupção feita de pontos'), (0, 'from pontos import Tela, Vulcao, Mar'), (0, 'v = Vulcao(altura=1_700)'),
        (1, 'v.tremer(magnitude=4.2)'), (1, 'v.fumaca(densidade=.6)'),
        (2, 'v.erupcao(lava=1_200)  # °C'), (2, 'v.cinzas(raios=True)'), (2, 'v.jato(altura=600)'),
        (3, 'v.lava.descer(ate=Mar)'), (3, 'Mar.vapor(ferver=True)'),
        (3, 'v.lava.esfriar()  # vira rocha')]
def temp(t): return 1200 * pulse(t, 7.5, 21, 1.5, 2.5) + 25
def jato(t): return 600 * pulse(t, 8, 15.5, .8, 1.5) * (.85 + .15 * math.sin(TAU * t / 1.1))
S = dict(name='vulcao', file='vulcao.py', mode='dots', dur=D, phases=PH, code=CODE, hide_last=False,
         caption=('pov: programei um vulcão', 'e ele entrou em erupção'), info='262×255 pontos', accent=(255, 110, 50),
         bloom_thr=110, mood=lambda t: 'scared' if 4 < t < 15 else 'wow' if t < 19.5 else 'ok',
         counters=lambda t: [('lava', f'{temp(t):,.0f} °C'.replace(',', '.'), ''), ('jato', f'{jato(t):.0f} m', '')],
         info_lines={'Ilha': ('magnitude = 0', 'tudo calmo... por enquanto'), 'Tremor': ('magnitude = 4,2', 'o chão começa a tremer'),
                     'Erupção': ('lava = 1.200 °C', 'raios dentro da nuvem de cinzas'), 'Lava no mar': ('vapor = True', 'a lava encontra a água'),
                     'Esfriando': ('rocha = "basalto"', 'a lava vira pedra')},
         music=dict(root=52, mode='min', bpm=96, inst='piano', inten=[0, 1, 2, 2, 1]),
         sfx=[('rumble', 4, 4, 1.2), ('boom', 8, 2, 1.4), ('rumble', 8.2, 7, 1.0), ('thunder', 10.3, 2.5, .8), ('thunder', 12.6, 2.5, .7),
              ('splash', 15.5, 3, .8), ('wind', 15.5, 5, .8), ('wind', 19.5, 4.5, .5)], duck=[(9, 1.5, .3)])
rng = np.random.default_rng(9)
STARS = [(rng.uniform(0, 524), rng.uniform(0, 260), rng.uniform(.3, 1)) for _ in range(120)]
LAVA = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(.6, 1.2), rng.uniform(.5, 1.3)) for _ in range(420)]
ASH = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(20, 46)) for _ in range(70)]
FLOWS = [[(-.15 - k * .03 + rng.normal(0, .02), i / 20) for i in range(21)] for k in range(3)] + \
        [[(.15 + k * .035 + rng.normal(0, .02), i / 20) for i in range(21)] for k in range(3)]
CX, TOPY, BASEY, SEA = 262, 205, 390, 380
def cone_x(side, u): return CX + side * lerp(28, 230, u ** 1.15)
def draw(t, v):
    surf, c = cairo_canvas()
    er = pulse(t, 8, 16, .5, 2.0); glow = max(pulse(t, 4, 19.5, 2, 2), er)
    g = cairo.LinearGradient(0, 0, 0, 380)
    g.add_color_stop_rgb(0, .07, .05, .16); g.add_color_stop_rgb(1, lerp(.35, .55, glow), lerp(.2, .18, glow), lerp(.35, .2, glow))
    c.set_source(g); c.paint()
    for x, y, b in STARS: c.set_source_rgba(1, 1, 1, b * .7 * (1 - er * .7)); c.rectangle(x, y, 1.5, 1.5); c.fill()
    shake = (math.sin(t * 70) * 2.5 * pulse(t, 4, 15, 1, 1)) if 4 < t < 15 else 0
    c.save(); c.translate(shake, 0)
    # cinzas
    ash = pulse(t, 8.3, 21, 1.5, 3)
    for x0, dx, r in ASH:
        ph = (x0 + t * .08) % 1.0
        y = TOPY - 20 - ph * 230 * ash; x = CX + dx * (20 + ph * 190) + 40 * ph
        c.set_source_rgba(lerp(.55, .3, ph), lerp(.3, .28, ph), lerp(.22, .3, ph), ash * .85 * (1 - ph * .4)); c.arc(x, y, r * (.7 + 1.2 * ph), 0, TAU); c.fill()
    for tl in (10.3, 12.6):    # raios vulcânicos
        a = pulse(t, tl, tl + .35, .02, .2)
        if a > 0:
            c.set_source_rgba(.8, .85, 1, a); c.set_line_width(2.5); x, y = CX + 40, TOPY - 200
            c.move_to(x, y)
            for k in range(6): x += rng.uniform(-20, 20) if False else ((k * 37) % 29 - 14); y += 22; c.line_to(x, y)
            c.stroke()
    # mar
    g = cairo.LinearGradient(0, SEA, 0, 510); g.add_color_stop_rgb(0, .12, .12, .28); g.add_color_stop_rgb(1, .03, .04, .1)
    c.set_source(g); c.rectangle(-10, SEA, 544, 140); c.fill()
    for k in range(18):
        y = SEA + 8 + k * 7; a = .25 + .5 * glow
        c.set_source_rgba(1, .45, .2, a * (1 - k / 18)); c.rectangle(CX - 40 + 12 * math.sin(t * 2 + k), y, 80 - k * 2, 2); c.fill()
    # cone
    c.move_to(CX - 255, BASEY); c.line_to(CX - 28, TOPY); c.line_to(CX + 28, TOPY); c.line_to(CX + 255, BASEY); c.close_path()
    g = cairo.LinearGradient(0, TOPY, 0, BASEY); g.add_color_stop_rgb(0, .25, .2, .2); g.add_color_stop_rgb(1, .14, .2, .14)
    c.set_source(g); c.fill()
    c.set_source_rgba(.1, .32, .15, 1); c.move_to(CX - 255, BASEY); c.curve_to(CX - 180, 330, CX - 120, 340, CX - 60, 360); c.line_to(CX - 60, BASEY); c.close_path(); c.fill()
    c.move_to(CX + 255, BASEY); c.curve_to(CX + 190, 335, CX + 130, 345, CX + 70, 362); c.line_to(CX + 70, BASEY); c.close_path(); c.fill()
    for px in (60, 95, 430, 470):     # coqueiros
        c.set_source_rgb(.08, .1, .08); c.set_line_width(3); c.move_to(px, 392); c.line_to(px + 6, 350); c.stroke()
        for a in range(5):
            ang = -2.6 + a * .5 + .05 * math.sin(t * 2 + a)
            c.move_to(px + 6, 350); c.line_to(px + 6 + 26 * math.cos(ang), 350 + 26 * math.sin(ang) + 8); c.stroke()
    # brilho da cratera
    gg = cairo.RadialGradient(CX, TOPY, 0, CX, TOPY, 90); gg.add_color_stop_rgba(0, 1, .55, .2, glow); gg.add_color_stop_rgba(1, 1, .3, .1, 0)
    c.set_source(gg); c.arc(CX, TOPY, 90, 0, TAU); c.fill()
    # rios de lava descendo
    flow = ramp(t, 9.5, 15.5); cool = ramp(t, 19.5, 22.5); gone = ramp(t, 22.4, 23.7)
    for fl in FLOWS:
        n = int(len(fl) * flow)
        if n < 2: continue
        c.move_to(CX + fl[0][0] * 60, TOPY)
        for (dx, u) in fl[1:n]:
            side = 1 if dx > 0 else -1
            c.line_to(cone_x(side, u) - side * (1 - abs(dx)) * 40 * u + dx * 30, lerp(TOPY, BASEY + 6, u))
        col = (lerp(1, .18, cool), lerp(.45, .15, cool), lerp(.1, .15, cool))
        c.set_source_rgba(*col, 1 - gone); c.set_line_width(lerp(9, 5, cool)); c.stroke_preserve(); c.set_source_rgba(1, .9, .4, (1 - cool) * (1 - gone) * .8); c.set_line_width(3); c.stroke()
    # jato de lava
    for x0, dx, sp, sz in LAVA:
        ph = (x0 + t * .9 * sp) % 1.0
        a = er * (1 - ph)
        if a <= .02: continue
        h = jato(t) / 600 * 300 * sp
        x = CX + dx * 70 * ph * sp + shake; y = TOPY - h * (4 * ph * (1 - ph)) + 30 * ph * ph
        c.set_source_rgba(1, .45 + .5 * (1 - ph), .12, a); c.arc(x, y, 3.6 * sz, 0, TAU); c.fill()
    # vapor quando a lava chega ao mar
    st = pulse(t, 15, 21.5, 1, 2)
    for k in range(16):
        ph = (k / 16 + t * .12) % 1
        for sd in (-1, 1):
            c.set_source_rgba(.85, .85, .9, st * .35 * (1 - ph)); c.arc(CX + sd * (200 + k * 3), BASEY - ph * 140, 18 + ph * 30, 0, TAU); c.fill()
    # fumaça leve no tremor
    sm = pulse(t, 4, 9, 1, 1)
    for k in range(10):
        ph = (k / 10 + t * .15) % 1
        c.set_source_rgba(.5, .48, .5, sm * .4 * (1 - ph)); c.arc(CX + 15 * math.sin(k), TOPY - ph * 120, 10 + ph * 25, 0, TAU); c.fill()
    c.restore()
    return surf_rgb(surf)
