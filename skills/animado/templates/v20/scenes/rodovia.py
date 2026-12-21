import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Ligando', 0, 3.5, (255, 90, 200)), ('Acelerando', 3.5, 8, (255, 140, 80)), ('Cruzeiro', 8, 13, (120, 200, 255)),
      ('Turbo', 13, 17, (255, 230, 90)), ('Freando', 17, 20, (255, 90, 200))]
CODE = [(0, '# rodovia.py: anos 80 feitos de pontos'), (0, 'from pontos import Tela, Carro, Neon'), (0, 'carro = Carro("retro", farois=True)'),
        (1, 'tela.grade(cor="#ff3fd0", fuga=.42)'), (1, 'carro.acelerar(ate=120)'),
        (2, 'tela.sol(listras=7)'), (2, 'tela.coqueiros(lado="ambos")'),
        (3, 'carro.turbo(ate=260)  # km/h'), (3, 'carro.freiar(ate=0)')]
def speed(t): return 120 * ramp(t, 3.5, 8) + 40 * ramp(t, 8, 12) + 100 * ramp(t, 13, 15) - 260 * ramp(t, 16.6, 19.6)
_T = np.linspace(0, D, 4001); _F = np.concatenate([[0], np.cumsum([speed(x) for x in _T[1:]]) * (D / 4000)])
K = round(_F[-1] / 250) * 250 / _F[-1]
def odo(t): return float(np.interp(t, _T, _F)) * K
S = dict(name='rodovia', file='rodovia.py', mode='dots', dur=D, phases=PH, code=CODE, hide_last=False,
         caption=('pov: programei uma rodovia', 'dos anos 80 só com pontinhos'), info='262×255 pontos', accent=(255, 80, 200),
         bloom_thr=120, bloom_k=1.1, mood=lambda t: 'wow' if 13 < t < 17 else 'happy' if t > 3.5 else 'ok',
         counters=lambda t: [('velocidade', f'{max(0, speed(t)):.0f}', 'km/h'), ('marcha', str(min(5, 1 + int(max(0, speed(t)) / 55))) if speed(t) > 1 else 'N', '')],
         info_lines={'Ligando': ('motor = "ligado"', 'faróis acesos'), 'Acelerando': ('marcha = 3', 'a grade começa a correr'),
                     'Cruzeiro': ('vel = 160 km/h', 'sol de neon no horizonte'), 'Turbo': ('turbo = True', 'fogo no escapamento'),
                     'Freando': ('vel = 0', 'de volta ao começo')},
         music=dict(root=50, mode='min', bpm=110, inst='chip', inten=[1, 2, 2, 2, 1], lp=7000),
         sfx=[('engine', 3.5, 13.5, 1, 55), ('rise', 12.6, 1.6, .8), ('boom', 13.1, 1, .5), ('whoosh', 13.5, 2), ('whoosh', 15, 1.5), ('fall', 17, 2)])
rng = np.random.default_rng(4)
STARS = [(rng.uniform(0, 524), rng.uniform(0, 200), rng.uniform(.3, 1)) for _ in range(90)]
HZ = 215
def draw(t, v):
    surf, c = cairo_canvas(); sp = max(0, speed(t)); o = odo(t)
    g = cairo.LinearGradient(0, 0, 0, HZ); g.add_color_stop_rgb(0, .05, .02, .12); g.add_color_stop_rgb(.6, .3, .05, .35); g.add_color_stop_rgb(1, .95, .3, .45)
    c.set_source(g); c.rectangle(0, 0, 524, HZ); c.fill()
    for x, y, b in STARS: c.set_source_rgba(1, .9, 1, b * .8); c.rectangle(x, y, 1.5, 1.5); c.fill()
    # sol listrado
    lit = 1.0
    g = cairo.LinearGradient(0, 70, 0, HZ); g.add_color_stop_rgb(0, 1, .9, .3); g.add_color_stop_rgb(1, 1, .25, .55)
    c.save(); c.arc(262, HZ - 5, 95, math.pi, TAU); c.clip()
    c.set_source(g); c.paint_with_alpha(.4 + .6 * lit)
    for k in range(7):
        y = HZ - 60 + k * 9 + (o * .02 % 9 if sp > 0 else 0)
        c.set_source_rgb(.3 + .65 * (y / HZ) * 0, .05, .3); c.set_source_rgba(.35, .04, .32, 1); c.rectangle(150, y, 230, 2 + k * .6); c.fill()
    c.restore()
    # montanhas wireframe
    for side in (-1, 1):
        c.move_to(262 + side * 60, HZ)
        pts = [(262 + side * (60 + i * 26), HZ - (abs(math.sin(i * 1.7)) * 45 + 10) * (1 if i < 8 else 0)) for i in range(10)]
        for x, y in pts: c.line_to(x, y)
        c.line_to(262 + side * 320, HZ); c.close_path(); c.set_source_rgb(.12, .02, .18); c.fill_preserve()
        c.set_source_rgba(.9, .3, 1, .7); c.set_line_width(1.2); c.stroke()
    # cidade
    for k in range(26):
        x = 120 + k * 11; h = 8 + (k * 37 % 23)
        c.set_source_rgb(.08, .02, .14); c.rectangle(x, HZ - h, 9, h); c.fill()
        if (k * 7) % 3 == 0: c.set_source_rgba(1, .9, .4, .7); c.rectangle(x + 3, HZ - h + 3, 2, 2); c.fill()
    # chão + grade
    c.set_source_rgb(.04, .0, .08); c.rectangle(0, HZ, 524, 300); c.fill()
    c.set_source_rgba(1, .25, .85, .85); c.set_line_width(1.3)
    for k in range(-14, 15):
        c.move_to(262 + k * 6, HZ); c.line_to(262 + k * 70, 510); c.stroke()
    ph = (o * .02) % 1
    for k in range(14):
        y = HZ + (510 - HZ) * ((k + ph) / 13) ** 2.2
        c.move_to(0, y); c.line_to(524, y); c.stroke()
    # estrada + faixas
    c.move_to(240, HZ); c.line_to(284, HZ); c.line_to(420, 510); c.line_to(104, 510); c.close_path(); c.set_source_rgba(.05, .0, .1, .95); c.fill()
    for k in range(12):
        u = ((k - (o * .02) % 1) / 12)
        if u <= 0: continue
        y0 = HZ + (510 - HZ) * u ** 2; y1 = HZ + (510 - HZ) * (u + .035) ** 2
        w0, w1 = 1 + 6 * u ** 2, 1 + 6 * (u + .035) ** 2
        c.move_to(262 - w0, y0); c.line_to(262 + w0, y0); c.line_to(262 + w1, y1); c.line_to(262 - w1, y1); c.close_path()
        c.set_source_rgb(1, .85, .3); c.fill()
    # coqueiros passando
    for side in (-1, 1):
        for k in range(4):
            u = ((k / 4 + o * .004 + (.12 if side > 0 else 0)) % 1)
            sc = .15 + 2.2 * u ** 2; x = 262 + side * (40 + 330 * u ** 2); y = HZ + (510 - HZ) * u ** 2
            c.set_source_rgb(.06, .0, .1); c.set_line_width(3 * sc); c.move_to(x, y); c.line_to(x + side * 5 * sc, y - 70 * sc); c.stroke()
            for a in range(6):
                ang = -math.pi / 2 + (a - 2.5) * .55
                c.move_to(x + side * 5 * sc, y - 70 * sc); c.curve_to(x + side * 5 * sc + 20 * sc * math.cos(ang), y - 80 * sc,
                                                                     x + 34 * sc * math.cos(ang), y - 60 * sc + 14 * sc * abs(math.cos(ang)),
                                                                     x + 40 * sc * math.cos(ang), y - 50 * sc); c.stroke()
    # carro (visto de trás)
    cx, cy = 262 + 6 * math.sin(TAU * t / 5) * ramp(t, 4, 6) * (1 - ramp(t, 17, 19)), 420
    bob = math.sin(t * 25) * .8 * cl(sp / 100)
    c.save(); c.translate(cx, cy + bob)
    c.set_source_rgba(0, 0, 0, .5); c.save(); c.scale(3, .4); c.arc(0, 52, 30, 0, TAU); c.restore(); c.fill()
    c.set_source_rgb(.12, .1, .16); c.rectangle(-78, 18, 22, 28); c.rectangle(56, 18, 22, 28); c.fill()
    c.move_to(-82, 30); c.line_to(-76, -5); c.line_to(-48, -32); c.line_to(48, -32); c.line_to(76, -5); c.line_to(82, 30); c.close_path()
    c.set_source_rgb(.85, .12, .35); c.fill()
    c.move_to(-44, -28); c.line_to(44, -28); c.line_to(64, -6); c.line_to(-64, -6); c.close_path(); c.set_source_rgb(.1, .15, .3); c.fill()
    c.set_source_rgb(.15, .03, .08); c.rectangle(-82, 4, 164, 18); c.fill()
    brake = max(ramp(t, 16.6, 17.2) * (1 - ramp(t, 19.4, 19.9)), .0)
    tl = (.4 + .6 * ramp(t, .5, 1.5) * (1 - ramp(t, 19.3, 19.95))) * (1 + 1.2 * brake)
    for sd in (-1, 1):
        c.set_source_rgb(min(1, tl), .1 * tl, .2 * tl); c.rectangle(sd * 42 - 24, 8, 48, 9); c.fill()
    c.set_source_rgb(.9, .9, .95); c.rectangle(-16, 10, 32, 7); c.fill()
    turbo = pulse(t, 13, 16.8, .3, .5)
    for sd in (-1, 1):
        c.set_source_rgb(.3, .3, .35); c.arc(sd * 30, 26, 4, 0, TAU); c.fill()
        if turbo > 0:
            L = 22 * turbo * (1 + .3 * math.sin(t * 60 + sd))
            c.move_to(sd * 30 - 4, 27); c.line_to(sd * 30, 27 + L); c.line_to(sd * 30 + 4, 27); c.close_path(); c.set_source_rgba(.4, .7, 1, turbo); c.fill()
    c.restore()
    # linhas de velocidade no turbo
    for k in range(18):
        a = turbo * .6
        if a <= 0: break
        y = 230 + (k * 53) % 260; x = ((k * 97 + t * 900) % 600) - 40
        c.set_source_rgba(1, 1, 1, a * .5); c.rectangle(x if k % 2 else 524 - x, y, 40, 1.5); c.fill()
    return surf_rgb(surf)
