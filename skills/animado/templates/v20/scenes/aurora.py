import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Noite', 0, 4, (140, 170, 255)), ('Aurora', 4, 10, (90, 255, 170)), ('Dança', 10, 15.5, (190, 120, 255)),
      ('Estrela cadente', 15.5, 19.5, (255, 240, 180)), ('Recomeçando', 19.5, 24, (140, 170, 255))]
CODE = [(0, '# aurora.py: luzes do norte em pontos'), (0, 'from pontos import Tela, Neve, Cabana'), (0, 'tela.ceu(estrelas=300)'),
        (0, 'Cabana(lareira=True).fumaca()'),
        (1, 'aurora = tela.aurora(cor="#5bffb0")'), (1, 'aurora.cortinas(n=3, altura=.6)'),
        (2, 'aurora.dancar(vento=.8)'), (2, 'aurora.cor(topo="#b77bff")'),
        (3, 'tela.estrela_cadente(angulo=-28)'), (3, 'tela.pedido = "?"  # faça um')]
S = dict(name='aurora', file='aurora.py', mode='dots', dur=D, phases=PH, code=CODE,
         caption=('pov: escrevi uma aurora boreal', 'linha por linha'), info='262×255 pontos', accent=(90, 255, 170),
         bloom_thr=95, bloom_k=1.15, mood=lambda t: 'wow' if 15.5 < t < 19.5 else 'cold' if t < 4 else 'happy',
         counters=lambda t: [('temperatura', f'{-18 - 6 * pulse(t, 4, 19.5, 3, 3):.0f} °C', '')],
         info_lines={'Noite': ('lat = 69°N', 'uma cabana na neve'), 'Aurora': ('vento_solar = 450 km/s', 'o céu começa a brilhar'),
                     'Dança': ('altitude = 100 km', 'as cortinas de luz se mexem'), 'Estrela cadente': ('pedido = "?"', 'faz um pedido!'),
                     'Recomeçando': ('loop', 'a noite continua')},
         music=dict(root=59, mode='min', bpm=80, inst='rhodes', inten=[0, 1, 2, 1, 0], mel1=True),
         sfx=[('wind', 0, 6, .6), ('sparkle', 4.5, 3, .7), ('wind', 10, 6, .5), ('rise', 15.4, 1.2, .5), ('sparkle', 16.4, 2, 1), ('wind', 19, 5, .6)])
rng = np.random.default_rng(12)
STARS = [(rng.uniform(0, 524), rng.uniform(0, 330), rng.uniform(.2, 1), rng.uniform(0, 6)) for _ in range(260)]
FLAKES = [(rng.uniform(0, 524), rng.uniform(0, 510), int(rng.integers(1, 3))) for _ in range(90)]
TREES = sorted([(rng.uniform(0, 524), rng.uniform(372, 420), rng.uniform(.6, 1.3)) for _ in range(26)], key=lambda x: x[1])
def draw(t, v):
    surf, c = cairo_canvas()
    au = pulse(t, 4, 20.5, 2.5, 3); dance = 1 + 1.4 * pulse(t, 10, 16, 1.5, 2)
    g = cairo.LinearGradient(0, 0, 0, 380); g.add_color_stop_rgb(0, .01, .02, .07); g.add_color_stop_rgb(1, .04 + .03 * au, .08 + .08 * au, .16 + .03 * au)
    c.set_source(g); c.paint()
    for x, y, b, p in STARS:
        c.set_source_rgba(1, 1, 1, b * (.5 + .5 * math.sin(TAU * t / 3 + p))); c.rectangle(x, y, 1.5, 1.5); c.fill()
    # cortinas da aurora: colunas verticais com intensidade por faixa
    if au > 0:
        for band, (yb, amp, hue, sp) in enumerate([(250, 50, 0, .8), (200, 40, 1, -.6), (290, 35, 2, .5)]):
            for x in range(0, 528, 4):
                ph = TAU * t / 24 * 3
                y0 = yb + amp * math.sin(x / (80 + band * 30) + ph * sp * dance + band) + 15 * math.sin(x / 23 + ph * 2 * sp)
                inten = au * (.5 + .5 * math.sin(x / 37 + ph * dance * 1.5 + band * 2)) ** 2
                if inten < .03: continue
                h = 90 + 60 * math.sin(x / 50 + band + ph)
                g = cairo.LinearGradient(0, y0 - h, 0, y0)
                top = [(.75, .45, 1.), (.4, .6, 1.), (1, .45, .8)][hue]
                g.add_color_stop_rgba(0, *top, 0); g.add_color_stop_rgba(.55, .35, 1, .65, inten * .55); g.add_color_stop_rgba(1, .5, 1, .75, inten * .9)
                c.set_source(g); c.rectangle(x, y0 - h, 4, h + 3); c.fill()
    # estrela cadente
    sh = pulse(t, 16, 17.6, .05, .6)
    if sh > 0:
        u = ramp(t, 16, 17.2); x = lerp(470, 140, u); y = lerp(40, 190, u)
        g = cairo.LinearGradient(x, y, x + 90, y - 40); g.add_color_stop_rgba(0, 1, 1, .9, sh); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.set_line_width(2.5); c.move_to(x, y); c.line_to(x + 90, y - 40); c.stroke()
        c.set_source_rgba(1, 1, .95, sh); c.arc(x, y, 3, 0, TAU); c.fill()
    # montanhas
    for k, (yb, col) in enumerate([(330, (.08, .1, .18)), (360, (.12, .15, .24))]):
        c.move_to(0, 510)
        for x in range(0, 540, 20): c.line_to(x, yb - 40 * abs(math.sin(x / (90 + k * 40) + k)) - 15 * math.sin(x / 17))
        c.line_to(524, 510); c.close_path(); c.set_source_rgb(*col); c.fill()
    # neve com reflexo da aurora
    c.move_to(0, 400); c.curve_to(150, 385, 360, 410, 524, 392); c.line_to(524, 510); c.line_to(0, 510); c.close_path()
    g = cairo.LinearGradient(0, 390, 0, 510); g.add_color_stop_rgb(0, .55 + .1 * au, .65 + .25 * au, .8 + .05 * au); g.add_color_stop_rgb(1, .25, .3, .45)
    c.set_source(g); c.fill()
    for x, y, s in TREES:
        c.set_source_rgb(.04, .08, .08)
        for k in range(3):
            w = (14 - k * 4) * s; yy = y - k * 12 * s
            c.move_to(x - w, yy); c.line_to(x, yy - 18 * s); c.line_to(x + w, yy); c.close_path(); c.fill()
    # cabana
    hx, hy = 330, 420
    c.set_source_rgb(.25, .14, .09); c.rectangle(hx - 40, hy - 36, 80, 36); c.fill()
    c.move_to(hx - 50, hy - 34); c.line_to(hx, hy - 70); c.line_to(hx + 50, hy - 34); c.close_path(); c.set_source_rgb(.85, .9, 1); c.fill()
    c.set_source_rgb(.2, .12, .08); c.rectangle(hx + 18, hy - 78, 10, 24); c.fill()
    fl = .8 + .2 * math.sin(TAU * t * 1.5)
    c.set_source_rgb(1 * fl, .7 * fl, .3 * fl); c.rectangle(hx - 28, hy - 26, 16, 13); c.fill(); c.rectangle(hx + 10, hy - 26, 16, 13); c.fill()
    g = cairo.RadialGradient(hx, hy - 15, 0, hx, hy - 15, 90); g.add_color_stop_rgba(0, 1, .7, .3, .35); g.add_color_stop_rgba(1, 1, .6, .2, 0)
    c.set_source(g); c.arc(hx, hy - 15, 90, 0, TAU); c.fill()
    for k in range(12):   # fumaça da chaminé
        ph = (k / 12 + t / 6) % 1
        c.set_source_rgba(.7, .75, .85, .35 * (1 - ph)); c.arc(hx + 23 + 30 * ph + 6 * math.sin(TAU * ph * 2), hy - 82 - ph * 110, 5 + 12 * ph, 0, TAU); c.fill()
    for x, y, s in FLAKES:
        yy = (y + t * 510 / D * s) % 510; xx = x + 8 * math.sin(TAU * t / 6 + y)
        c.set_source_rgba(1, 1, 1, .7); c.arc(xx, yy, 1.1 + .4 * s, 0, TAU); c.fill()
    return surf_rgb(surf)
