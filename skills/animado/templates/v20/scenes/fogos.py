import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Lanternas', 0, 4.5, (255, 170, 90)), ('Primeiro', 4.5, 8.5, (255, 120, 160)), ('Show', 8.5, 15.5, (170, 140, 255)),
      ('Grand finale', 15.5, 20, (255, 230, 120)), ('Recomeçando', 20, 24, (255, 170, 90))]
CODE = [(0, '# fogos.py: festival de verão em pontos'), (0, 'from pontos import Tela, Lago, Fogos'), (0, 'lago = Lago(reflexo=True)'),
        (0, 'tela.lanternas(n=14, cor="#ffb35c")'),
        (1, 'f = Fogos(cores=["#ff5ca8", "#ffd23d"])'), (1, 'f.lancar(1)'),
        (2, 'for i in range(12):'), (2, '    f.lancar(tipo=["peonia", "salgueiro"][i % 2])'),
        (3, 'f.finale(rajada=24)  # tudo junto')]
rng = np.random.default_rng(61)
SH = []
for i, ts in enumerate([5.0, 9.0, 9.9, 10.8, 11.6, 12.4, 13.2, 14.0, 14.8] + list(np.linspace(15.8, 19.2, 14))):
    SH.append(dict(t=ts, x=rng.uniform(110, 414), y=rng.uniform(70, 190), col=[(1, .35, .65), (1, .82, .25), (.55, .5, 1), (.35, 1, .7), (1, .5, .25)][i % 5],
                   kind=i % 2, n=int(rng.integers(60, 90)), r=rng.uniform(85, 130)))
S = dict(name='fogos', file='fogos.py', mode='dots', dur=D, phases=PH, code=CODE,
         caption=('pov: programei um show', 'de fogos de artifício'), info='262×255 pontos', accent=(255, 110, 170),
         bloom_thr=70, bloom_k=1.5, mood=lambda t: 'wow' if 8.5 < t < 20 else 'happy',
         counters=lambda t: [('fogos', str(sum(1 for s in SH if t >= s['t'] + 1.0) if t < 22.6 else 0), f'/ {len(SH)}')],
         info_lines={'Lanternas': ('lanternas = 14', 'noite de festival no lago'), 'Primeiro': ('f.lancar(1)', 'o primeiro sobe...'),
                     'Show': ('tipo = "peonia"', 'cores refletindo no lago'), 'Grand finale': ('rajada = 24', 'tudo de uma vez!'),
                     'Recomeçando': ('loop', 'a fumaça some')},
         music=dict(root=60, mode='maj', bpm=104, inst='pluck', inten=[0, 1, 2, 2, 0], mel1=True),
         sfx=[(('boom', s['t'] + 1.0, 1.5, .5)) for s in SH] + [('rise', s['t'], 1.0, .25) for s in SH] + [('sparkle', s['t'] + 1.2, 1.2, .3) for s in SH[::3]])
STARS = [(rng.uniform(0, 524), rng.uniform(0, 260), rng.uniform(.2, .8)) for _ in range(120)]
HZ = 330
def shell(c, s, t, refl=False):
    u = t - s['t']
    if u < 0 or u > 3.4: return
    x0, y0 = s['x'], s['y']
    if u < 1.0:   # subindo
        yy = lerp(HZ, y0, ss(u)); a = 1
        if refl: yy = 2 * HZ - yy; a = .35
        c.set_source_rgba(1, .9, .6, a); c.arc(x0, yy, 2, 0, TAU); c.fill(); return
    v = u - 1.0; fade = 1 - cl(v / 2.4)
    for k in range(s['n']):
        a = k / s['n'] * TAU
        r = s['r'] * (1 - math.exp(-v * 3)) * (.55 + .45 * ((k * .618) % 1)); drop = 30 * v * v if s['kind'] == 0 else 55 * v * v
        x = x0 + r * math.cos(a); y = y0 + r * math.sin(a) + drop
        if refl: y = 2 * HZ - y
        if refl and y < HZ: continue
        col = s['col'] if k % 3 else (1, 1, .9)
        al = fade * (.5 if refl else 1)
        for j, (ff, rr) in enumerate(((1., 3.0), (.86, 2.2), (.72, 1.6))):
            xj = x0 + r * ff * math.cos(a); yj = y0 + r * ff * math.sin(a) + drop * ff
            if refl: yj = 2 * HZ - yj
            c.set_source_rgba(*col, al * (1 - j * .3)); c.arc(xj, yj, rr * (.7 if refl else 1), 0, TAU); c.fill()
        if s['kind'] == 1 and not refl:
            c.set_source_rgba(*col, al * .4); c.arc(x - (r * .15) * math.cos(a), y - 8, 1.4, 0, TAU); c.fill()
def draw(t, v):
    surf, c = cairo_canvas()
    g = cairo.LinearGradient(0, 0, 0, HZ); g.add_color_stop_rgb(0, .02, .02, .08); g.add_color_stop_rgb(1, .12, .07, .2); c.set_source(g); c.paint()
    flash = sum(math.exp(-max(0, t - s['t'] - 1.0) * 6) * (t > s['t'] + 1.0) for s in SH) * (1 if t < 21 else 0)
    c.set_source_rgba(.5, .3, .6, min(.35, flash * .12)); c.paint()
    for x, y, b in STARS: c.set_source_rgba(1, 1, 1, b * .7); c.rectangle(x, y, 1.5, 1.5); c.fill()
    smoke = pulse(t, 9, 23, 3, 2.5)
    for k in range(9):
        c.set_source_rgba(.4, .35, .45, smoke * .18); c.save(); c.translate(60 + k * 55 + 20 * math.sin(TAU * t / 12 + k), 150 + 30 * math.sin(k)); c.scale(2.5, 1); c.arc(0, 0, 30, 0, TAU); c.restore(); c.fill()
    for s in SH: shell(c, s, t)
    # morros e cidade
    c.move_to(0, HZ)
    for x in range(0, 540, 20): c.line_to(x, HZ - 30 - 25 * abs(math.sin(x / 90)))
    c.line_to(524, HZ); c.close_path(); c.set_source_rgb(.05, .04, .08); c.fill()
    for k in range(30):
        x = 10 + k * 17; h = 10 + (k * 29 % 30)
        c.set_source_rgb(.06, .05, .1); c.rectangle(x, HZ - h, 13, h); c.fill()
        c.set_source_rgba(1, .8, .4, .6); c.rectangle(x + 4, HZ - h + 4, 2, 2); c.fill()
    # lago e reflexos
    c.set_source_rgb(.03, .03, .08); c.rectangle(0, HZ, 524, 200); c.fill()
    c.save(); c.rectangle(0, HZ, 524, 200); c.clip()
    for s in SH: shell(c, s, t, True)
    c.restore()
    for k in range(25):
        y = HZ + 5 + k * 7
        c.set_source_rgba(.6, .5, .8, .08); c.rectangle(0, y + 1.5 * math.sin(TAU * t / 2 + k), 524, 1); c.fill()
    # lanternas no fio + cerejeira
    c.set_source_rgba(.2, .15, .2, 1); c.set_line_width(1.2); c.move_to(0, 400); c.curve_to(150, 430, 370, 430, 524, 395); c.stroke()
    for k in range(14):
        u = (k + .5) / 14; x = u * 524; y = 400 + 30 * math.sin(math.pi * u) - 5 * u
        on = ramp(t, .3 + k * .25, .6 + k * .25) if t < 20 else 1 - 0 * ramp(t, 22, 23)
        g2 = cairo.RadialGradient(x, y + 10, 0, x, y + 10, 22); g2.add_color_stop_rgba(0, 1, .65, .3, .6 * on); g2.add_color_stop_rgba(1, 1, .5, .2, 0)
        c.set_source(g2); c.arc(x, y + 10, 22, 0, TAU); c.fill()
        c.set_source_rgba(lerp(.4, 1, on), lerp(.15, .55, on), lerp(.1, .25, on), 1); c.save(); c.translate(x, y + 10); c.scale(.8, 1); c.arc(0, 0, 8, 0, TAU); c.restore(); c.fill()
    c.set_source_rgb(.08, .05, .06); c.set_line_width(7); c.move_to(470, 510); c.curve_to(480, 470, 500, 440, 524, 420); c.stroke()
    for k in range(60):
        a = k * 2.4; r = 40 * math.sqrt(k / 60)
        c.set_source_rgba(1, .6, .78, .85); c.arc(505 + r * math.cos(a), 430 + r * math.sin(a) * .7, 4, 0, TAU); c.fill()
    for k in range(14):
        ph = (k / 14 + t / 6) % 1
        c.set_source_rgba(1, .7, .85, .8); c.arc(500 - ph * 300 + 20 * math.sin(TAU * ph * 2 + k), 430 + ph * 80, 1.8, 0, TAU); c.fill()
    return surf_rgb(surf)
