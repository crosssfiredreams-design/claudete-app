import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Lenha', 0, 4, (200, 150, 100)), ('Faísca', 4, 6.5, (255, 220, 120)), ('Fogo', 6.5, 13, (255, 120, 40)),
      ('Brasa', 13, 17, (255, 80, 50)), ('Recomeçando', 17, 20, (200, 150, 100))]
CODE = [(0, '# fogueira.py: acampamento em pontos'), (0, 'from pontos import Tela, Lenha, Fogo'), (0, 'for i in range(5):'),
        (0, '    Lenha(angulo=i * 72).empilhar()'), (1, 'fogo = Fogo(faisca=True)'),
        (2, 'fogo.chamas(altura=1.2, cor="#ff7a1f")'), (2, 'fogo.faiscas(por_segundo=40)'), (2, 'tela.estrelas(200)'),
        (3, 'fogo.virar_brasa(tempo=4)')]
S = dict(name='fogueira', file='fogueira.py', mode='dots', dur=D, phases=PH, code=CODE,
         caption=('pov: acendi uma fogueira', 'só com código'), info='262×255 pontos', accent=(255, 130, 50),
         bloom_thr=100, bloom_k=1.2, mood=lambda t: 'happy' if 6.5 < t < 17 else 'ok',
         counters=lambda t: [('chama', f'{900 * pulse(t, 5, 17, 2, 3) + 20:.0f} °C', '')],
         info_lines={'Lenha': ('lenha = 5', 'montando a fogueira'), 'Faísca': ('faisca = True', 'a primeira chama'),
                     'Fogo': ('chamas = 1,2 m', 'faíscas subindo até as estrelas'), 'Brasa': ('brasa = 600 °C', 'o fogo vai baixando'),
                     'Recomeçando': ('loop', 'lenha nova')},
         music=dict(root=55, mode='maj', bpm=84, inst='pluck', inten=[0, 1, 2, 1, 0], mel1=True),
         sfx=[('pop', 4.2, 1, 1.2), ('fire', 4.5, 13, 1.2), ('wind', 0, 5, .4), ('sparkle', 8, 3, .4)])
rng = np.random.default_rng(21)
STARS = [(rng.uniform(0, 524), rng.uniform(0, 300), rng.uniform(.2, 1), rng.uniform(0, 6)) for _ in range(220)]
SPARK = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(.6, 1.4)) for _ in range(120)]
TREES = [(x, rng.uniform(.8, 1.4)) for x in range(-10, 540, 34)]
def draw(t, v):
    surf, c = cairo_canvas()
    fire = pulse(t, 4.4, 17.2, 1.2, 4); ember = pulse(t, 12.5, 19.2, 1, 1.5)
    g = cairo.LinearGradient(0, 0, 0, 400); g.add_color_stop_rgb(0, .02, .02, .08); g.add_color_stop_rgb(1, .08 + .12 * fire, .06 + .05 * fire, .12)
    c.set_source(g); c.paint()
    for x, y, b, p in STARS: c.set_source_rgba(1, 1, .9, b * (.5 + .5 * math.sin(TAU * t / 2.5 + p))); c.rectangle(x, y, 1.5, 1.5); c.fill()
    c.set_source_rgba(.95, .95, .85, .9); c.arc(90, 80, 16, 0, TAU); c.fill()
    for x, s in TREES:
        c.set_source_rgb(.03, .05, .05)
        for k in range(4):
            w = (22 - k * 5) * s; y = 330 - k * 22 * s
            c.move_to(x - w, y); c.line_to(x, y - 34 * s); c.line_to(x + w, y); c.close_path(); c.fill()
    c.set_source_rgb(.07, .06, .06); c.rectangle(0, 330, 524, 200); c.fill()
    gl = cairo.RadialGradient(262, 400, 0, 262, 400, 260); gl.add_color_stop_rgba(0, 1, .55, .2, .45 * fire + .2 * ember); gl.add_color_stop_rgba(1, 1, .4, .1, 0)
    c.set_source(gl); c.paint()
    # barraca
    c.move_to(60, 400); c.line_to(130, 300); c.line_to(200, 400); c.close_path(); c.set_source_rgb(.25 + .3 * fire, .18 + .12 * fire, .12); c.fill()
    c.move_to(110, 400); c.line_to(130, 340); c.line_to(150, 400); c.close_path(); c.set_source_rgb(.08, .05, .04); c.fill()
    # pedras e lenha
    for k in range(9):
        a = k / 9 * TAU; c.set_source_rgb(.3, .28, .27); c.save(); c.translate(262 + 52 * math.cos(a), 418 + 12 * math.sin(a)); c.scale(1.5, 1); c.arc(0, 0, 9, 0, TAU); c.restore(); c.fill()
    for i in range(5):
        a = ramp(t, .4 + i * .6, 1.0 + i * .6) * (1 - ramp(t, 17.5, 19.5))
        if a <= 0: continue
        ang = i * TAU / 5 + .3
        c.save(); c.translate(262, 412); c.rotate(math.cos(ang) * .9); c.translate(0, -18 * a)
        c.set_source_rgba(lerp(.4, .12, ember), lerp(.25, .08, ember), .12, a); c.rectangle(-5, -32, 10, 52); c.fill()
        if ember > 0: c.set_source_rgba(1, .35, .1, ember * (.5 + .5 * math.sin(TAU * t * 1.5 + i))); c.rectangle(-3, -20, 6, 30); c.fill()
        c.restore()
    # chamas
    if fire > 0:
        for k in range(26):
            ph = (k / 26 + t * 1.5) % 1
            x = 262 + 26 * math.sin(k * 2.3 + TAU * t) * (1 - ph); y = 405 - ph * 150 * fire
            r = (22 - 16 * ph) * fire
            col = (1, lerp(.85, .25, ph), lerp(.4, .05, ph))
            c.set_source_rgba(*col, (1 - ph) * .9); c.arc(x, y, r, 0, TAU); c.fill()
        c.set_source_rgba(1, .95, .7, fire); c.save(); c.translate(262, 392); c.scale(1, 1.6); c.arc(0, 0, 12 * fire, 0, TAU); c.restore(); c.fill()
    for x0, dx, sp in SPARK:
        ph = (x0 + t * .5 * round(sp * 2) / 2) % 1
        a = fire * (1 - ph)
        if a < .05: continue
        x = 262 + dx * 40 + 50 * ph * dx + 12 * math.sin(TAU * ph * 3 + dx * 5); y = 390 - ph * 340
        c.set_source_rgba(1, .7, .3, a); c.arc(x, y, 1.6, 0, TAU); c.fill()
    for k in range(10):   # fumaça
        ph = (k / 10 + t / 4) % 1; a = (.2 * fire + .35 * ember) * (1 - ph)
        c.set_source_rgba(.55, .5, .5, a); c.arc(262 + 40 * ph + 10 * math.sin(TAU * ph * 2), 330 - ph * 200, 8 + 25 * ph, 0, TAU); c.fill()
    return surf_rgb(surf)
