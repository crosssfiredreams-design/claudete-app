import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Mar calmo', 0, 4, (120, 200, 255)), ('Velas', 4, 8.5, (255, 240, 220)), ('Golfinhos', 8.5, 14, (120, 230, 255)),
      ('Pôr do sol', 14, 19.5, (255, 150, 80)), ('Lua', 19.5, 24, (190, 200, 255))]
CODE = [(0, '# veleiro.py: um passeio feito de pontos'), (0, 'from pontos import Tela, Mar, Barco'), (0, 'mar = Mar(ondas=3)'),
        (1, 'barco = Barco("veleiro")'), (1, 'barco.velas(abrir=True, vento=12)'),
        (2, 'for i in range(3):'), (2, '    mar.golfinho(salto=i * .7)'),
        (3, 'tela.sol.descer(cor="#ff7a3d")'), (3, 'mar.reflexo(brilho=.8)')]
S = dict(name='veleiro', file='veleiro.py', mode='dots', dur=D, phases=PH, code=CODE, hide_last=False,
         caption=('pov: velejei no pôr do sol', 'que eu mesmo programei'), info='262×255 pontos', accent=(255, 160, 90),
         bloom_thr=185, bloom_k=.9, mood=lambda t: 'wow' if 8.5 < t < 14 else 'happy',
         counters=lambda t: [('vento', f'{12 * ramp(t, 4, 7) * (1 - .4 * ramp(t, 19.5, 22)) * (1 - ramp(t, 21.8, 23.8)):.0f} nós', ''), ('golfinhos', str(min(3, max(0, int((t - 8.5) / 1.2) + 1))) if 8.5 < t < 19.5 else '0', '')],
         info_lines={'Mar calmo': ('ondas = 3', 'só o barco e o horizonte'), 'Velas': ('vento = 12 nós', 'as velas se abrem'),
                     'Golfinhos': ('saltos = 3', 'eles acompanham o barco'), 'Pôr do sol': ('sol = 18:20', 'o mar vira dourado'),
                     'Lua': ('loop', 'a lua nasce no mar')},
         music=dict(root=57, mode='maj', bpm=88, inst='pluck', inten=[0, 1, 2, 2, 1], mel1=True),
         sfx=[('wind', 0, 8, .6), ('whoosh', 4.5, 1.5, .6), ('splash', 9.4, 1.2), ('splash', 10.6, 1.2), ('splash', 11.8, 1.2), ('wind', 14, 9, .5)])
rng = np.random.default_rng(51)
STARS = [(rng.uniform(0, 524), rng.uniform(0, 250), rng.uniform(.3, 1)) for _ in range(140)]
HZ = 270
def sky(t):
    K = [(0, (.25, .5, .85), (.75, .85, .95)), (8, (.25, .5, .85), (.8, .87, .95)), (14, (.3, .35, .7), (1, .75, .5)),
         (18, (.35, .15, .4), (1, .45, .25)), (21, (.03, .04, .12), (.1, .12, .28)), (23, (.06, .1, .25), (.35, .5, .75)), (24, (.25, .5, .85), (.75, .85, .95))]
    for (a, ta, ba), (b, tb, bb) in zip(K, K[1:]):
        if a <= t <= b:
            u = ss((t - a) / (b - a)); return [lerp(x, y, u) for x, y in zip(ta, tb)], [lerp(x, y, u) for x, y in zip(ba, bb)]
    return K[0][1], K[0][2]
def draw(t, v):
    surf, c = cairo_canvas(); top, bot = sky(t)
    g = cairo.LinearGradient(0, 0, 0, HZ); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.rectangle(0, 0, 524, HZ); c.fill()
    night = pulse(t, 19.5, 24, 1.5, 1.5)
    for x, y, b in STARS: c.set_source_rgba(1, 1, 1, night * b); c.rectangle(x, y, 1.5, 1.5); c.fill()
    su = ramp(t, 10, 19) if t < 21 else 1 - ramp(t, 22, 24); sx, sy = lerp(330, 300, su), lerp(80, HZ + 10, su)
    sun_a = (1 - ramp(t, 18.5, 20)) if t < 21 else ramp(t, 22, 23)
    for r, a in ((70, .15), (40, .3), (24, 1)):
        c.set_source_rgba(1, lerp(.95, .55, su), lerp(.75, .3, su), a * sun_a); c.arc(sx, sy, r, 0, TAU); c.fill()
    mo = pulse(t, 19.8, 24.0, 1.5, .7)
    if mo > 0: c.set_source_rgba(.95, .95, .88, mo); c.arc(150, lerp(HZ + 10, 120, ramp(t, 19.8, 22.5)), 20, 0, TAU); c.fill()
    for k in range(4):   # nuvens
        x = (k * 150 + t * 700 / D) % 700 - 90; y = 60 + k * 28
        c.set_source_rgba(*[lerp(1, q, .4) for q in bot], .45); c.save(); c.translate(x, y); c.scale(3, .5); c.arc(0, 0, 20, 0, TAU); c.restore(); c.fill()
    # mar
    g = cairo.LinearGradient(0, HZ, 0, 510); g.add_color_stop_rgb(0, *[q * .7 for q in bot]); g.add_color_stop_rgb(1, *[q * .35 for q in top])
    c.set_source(g); c.rectangle(0, HZ, 524, 300); c.fill()
    for k in range(40):  # brilhos do reflexo
        y = HZ + 4 + k * 6; w = 20 + k * 4
        rx = (sx if (t < 19.5 or t > 22) else 150)
        a = (.6 * sun_a + .5 * mo) * (1 - k / 40)
        c.set_source_rgba(1, .9, .7, a); c.rectangle(rx - w / 2 + 10 * math.sin(TAU * t / 2 + k), y, w * (.4 + .3 * math.sin(k * 1.7 + TAU * t / 3)), 2); c.fill()
    for k in range(10):  # ondas
        y = HZ + 20 + k * k * 2.3
        c.set_source_rgba(1, 1, 1, .12); c.set_line_width(1)
        c.move_to(0, y)
        for x in range(0, 540, 12): c.line_to(x, y + 2 * math.sin(x / 20 + TAU * t / 3 + k))
        c.stroke()
    # barco
    bx, by = 250 + 10 * math.sin(TAU * t / 12), 345 + 3 * math.sin(TAU * t / 3)
    tilt = .05 * math.sin(TAU * t / 3)
    c.save(); c.translate(bx, by); c.rotate(tilt)
    c.move_to(-70, 0); c.line_to(70, 0); c.line_to(52, 22); c.line_to(-55, 22); c.close_path(); c.set_source_rgb(.55, .2, .15); c.fill()
    c.set_source_rgb(.92, .9, .85); c.rectangle(-70, -2, 140, 5); c.fill()
    c.set_source_rgb(.3, .2, .15); c.rectangle(-2, -150, 4, 150); c.fill()
    sail = ramp(t, 4.3, 6.5) * (1 - ramp(t, 21.8, 23.8))
    if sail > 0:
        bil = .1 * math.sin(TAU * t / 2) * sail
        c.move_to(4, -145); c.curve_to(50 + 30 * sail, -100, 55 + 25 * sail + 8 * bil * 10, -40, 6, -12); c.close_path()
        c.set_source_rgb(*[lerp(1, q, .25) for q in bot]); c.fill()
        c.move_to(-4, -130); c.curve_to(-40 * sail, -90, -48 * sail, -40, -6, -12); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgba(1, 1, 1, .3); c.rectangle(bx - 80, by + 22, 160, 2); c.fill()
    # golfinhos
    for i in range(3):
        t0 = 9.0 + i * 1.2
        for rep in range(2):
            ts = t0 + rep * 3.6
            u = (t - ts) / 1.3
            if 0 <= u <= 1:
                x = lerp(330 + i * 35, 440 + i * 35, u); y = 365 - 95 * 4 * u * (1 - u)
                ang = lerp(-1.0, 1.1, u)
                c.save(); c.translate(x, y); c.rotate(ang)
                c.move_to(-22, 0); c.curve_to(-10, -10, 15, -9, 24, 0); c.curve_to(14, 6, -10, 7, -22, 0); c.close_path()
                c.set_source_rgb(.35, .45, .6); c.fill()
                c.move_to(-2, -7); c.line_to(4, -16); c.line_to(8, -7); c.close_path(); c.fill()
                c.move_to(-22, 0); c.line_to(-30, -7); c.line_to(-29, 6); c.close_path(); c.fill()
                c.restore()
            if -.1 < u < .25 or .85 < u < 1.2:
                xs = 330 + i * 35 if u < .5 else 440 + i * 35
                a = 1 - abs((u if u < .5 else u - 1) / .2)
                for k in range(8):
                    c.set_source_rgba(1, 1, 1, max(0, a) * .8); c.arc(xs + (k - 4) * 3, 368 - 8 * math.sin(k / 8 * math.pi) * max(0, a), 1.6, 0, TAU); c.fill()
    return surf_rgb(surf)
