import math, numpy as np
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU
D = 24.0
PH = [('Semente', 0, 4.5, (150, 230, 120)), ('Broto', 4.5, 8, (120, 220, 110)), ('Flor', 8, 14, (255, 205, 50)),
      ('Pôr do sol', 14, 18.5, (255, 140, 60)), ('Noite', 18.5, 22, (140, 170, 255)), ('Recomeçando', 22, 24, (150, 230, 120))]
CODE = [(0, '# girassol.py: segue o sol o dia todo'), (0, 'from pontos import Tela, Sol, Planta'),
        (0, 'tela = Tela(262, 255)'), (0, 'sol = Sol(nasce=6, poe=18)'),
        (1, 'planta = Planta("girassol")'), (1, 'planta.caule(altura=1.6)'), (1, 'planta.folhas(4)'),
        (2, 'planta.abrir(petalas=21)'), (2, 'planta.miolo(sementes=377)'), (2, 'planta.olhar_para(sol)'),
        (3, 'sol.descer(cor="#ff8a3d")'), (3, 'planta.seguir(sol, atraso=.2)'),
        (4, 'tela.estrelas(180)'), (4, 'tela.vagalumes(25)'), (4, 'planta.dormir()'),
        (5, 'tela.loop(dias=1)')]
S = dict(name='girassol', file='girassol.py', mode='dots', dur=D, phases=PH, code=CODE,
         caption=('pov: um girassol nasce do código', 'e segue o sol o dia inteiro'), info='262×255 pontos',
         accent=(255, 200, 50), bloom_thr=215, bloom_k=.8, mood=lambda t: 'happy' if 8 < t < 18 else 'ok',
         info_lines={'Semente': ('sol = 06:00', 'plantando a semente'), 'Broto': ('sol = 09:00', 'o caule sobe'),
                     'Flor': ('sol = 12:00', 'abre virado para o sol'), 'Pôr do sol': ('sol = 18:00', 'vira junto com o sol'),
                     'Noite': ('sol = 00:00', 'dorme e espera o dia'), 'Recomeçando': ('loop', 'de volta à semente')},
         music=dict(root=62, mode='maj', bpm=92, inst='pluck', inten=[0, 1, 2, 2, 1, 0]),
         sfx=[('sparkle', 8.2, 2.5), ('wind', 14, 4), ('sparkle', 19, 2.5, .6), ('rise', 22.2, 1.6, .7)])
rng = np.random.default_rng(3)
FAR = [(rng.uniform(0, 524), rng.uniform(330, 380), rng.uniform(.5, 1)) for _ in range(60)]
STARS = [(rng.uniform(0, 524), rng.uniform(0, 300), rng.uniform(.3, 1)) for _ in range(140)]
FLY = [(rng.uniform(60, 460), rng.uniform(180, 420), rng.uniform(0, 6.28)) for _ in range(26)]
SEEDS = [(i, math.sqrt(i) / math.sqrt(377), i * 2.39996) for i in range(377)]
def sky(t):
    keys = [(0, (.28, .32, .55), (.95, .62, .52)), (4, (.25, .55, .90), (.72, .86, .98)), (12, (.18, .50, .92), (.70, .86, 1.)),
            (16.5, (.32, .25, .55), (1., .55, .30)), (19.5, (.03, .04, .12), (.08, .10, .25)), (21.5, (.03, .04, .12), (.08, .10, .25)),
            (24, (.28, .32, .55), (.95, .62, .52))]
    for (a, ta, ba), (b, tb, bb) in zip(keys, keys[1:]):
        if a <= t <= b:
            u = ss((t - a) / (b - a)); return [lerp(x, y, u) for x, y in zip(ta, tb)], [lerp(x, y, u) for x, y in zip(ba, bb)]
    return keys[0][1], keys[0][2]
def sun_pos(t):
    u = (t - 1.0) / 17.0
    return 40 + 440 * u, 330 - 260 * math.sin(math.pi * cl(u))
def draw(t, v):
    surf, c = cairo_canvas(); top, bot = sky(t)
    import cairocffi as cairo
    g = cairo.LinearGradient(0, 0, 0, 380); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
    night = ramp(t, 17.5, 19.5) * (1 - ramp(t, 22, 23.8))
    for x, y, b in STARS:
        c.set_source_rgba(1, 1, .9, night * b * (.6 + .4 * math.sin(TAU * t / 2 + x))); c.rectangle(x, y, 1.6, 1.6); c.fill()
    if night > 0:   # lua
        c.set_source_rgba(.95, .95, .85, night); c.arc(400, 90, 18, 0, TAU); c.fill()
        c.set_source_rgba(*bot, night); c.arc(409, 85, 16, 0, TAU); c.fill()
    sx, sy = sun_pos(t); day = 1 - night
    if 0.5 < t < 19:
        for r, a in ((60, .12), (38, .22), (22, 1)):
            c.set_source_rgba(1, .85 - .3 * ramp(t, 14, 18), .45, a * day); c.arc(sx, sy, r, 0, TAU); c.fill()
    # zoom da câmera na flor
    z = 1 + .35 * ramp(t, 8.5, 11) * (1 - ramp(t, 16, 18.5)); cx, cy = 262, 250
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy - 30 * (z - 1))
    # morros
    for k, (yb, col) in enumerate([(360, (.18, .42, .20)), (395, (.13, .34, .16))]):
        c.move_to(0, 510)
        for x in range(0, 530, 10): c.line_to(x, yb + 14 * math.sin(x / 60 + k * 2))
        c.line_to(524, 510); c.close_path(); dk = lerp(1, .25, night)
        c.set_source_rgb(*[q * dk for q in col]); c.fill()
    far = ramp(t, 8.5, 11) * (1 - ramp(t, 22, 23.5))
    for x, y, s in FAR:
        c.set_source_rgba(1, .8, .2, far * s * lerp(1, .3, night)); c.arc(x, y, 2.2 * s, 0, TAU); c.fill()
    # planta
    gx, gy = 262, 440
    h = 230 * ramp(t, 4.6, 8.0) * (1 - ramp(t, 22.2, 23.6))
    seed_a = ramp(t, .4, 1.5) * (1 - ramp(t, 4.5, 5.5)) + ramp(t, 23.2, 23.8)
    c.set_source_rgba(.45, .32, .2, seed_a); c.save(); c.translate(gx, gy - 4); c.scale(1.6, 1); c.arc(0, 0, 4, 0, TAU); c.restore(); c.fill()
    c.set_source_rgb(.36, .25, .16); c.save(); c.translate(gx, gy + 6); c.scale(3, .5); c.arc(0, 0, 12, 0, TAU); c.restore(); c.fill()
    droop = ramp(t, 18.5, 20) * (1 - ramp(t, 22, 23))
    if h > 2:
        sway = 4 * math.sin(TAU * t / 6)
        tx, ty = gx + sway * h / 230 + 10 * droop, gy - h
        c.set_line_cap(1); c.set_source_rgb(.25, .55, .22); c.set_line_width(6 * (h / 230) ** .5 + 2)
        c.move_to(gx, gy); c.curve_to(gx, gy - h * .4, tx - 6, ty + h * .3, tx, ty); c.stroke()
        for k, (fr, sd) in enumerate([(.3, -1), (.45, 1), (.62, -1), (.75, 1)]):
            la = ramp(t, 5.5 + k * .5, 6.3 + k * .5) * (1 - ramp(t, 22, 22.8))
            if la <= 0: continue
            lx, ly = lerp(gx, tx, fr), lerp(gy, ty, fr); L = 42 * la * (1 - .2 * k / 3)
            c.save(); c.translate(lx, ly); c.rotate(sd * (.5 + .1 * math.sin(TAU * t / 5 + k))); c.scale(sd, 1)
            c.move_to(0, 0); c.curve_to(L * .4, -L * .35, L * .9, -L * .2, L, 0); c.curve_to(L * .7, L * .18, L * .3, L * .15, 0, 0)
            c.set_source_rgb(.22, .58, .24); c.fill_preserve(); c.set_source_rgb(.12, .35, .14); c.set_line_width(1); c.stroke(); c.restore()
        # cabeça: olha para o sol
        look = cl((sx - tx) / 260, -1, 1) if t < 19 else 0
        ang = look * .45 + droop * 1.0
        bud = ramp(t, 6.5, 8.0); op = ramp(t, 8.2, 10.5) * (1 - ramp(t, 18.6, 20.0) * .65) * (1 - ramp(t, 21.6, 22.4))
        R = 18 + 26 * op
        c.save(); c.translate(tx, ty); c.rotate(ang); c.scale(1 - .35 * abs(look), 1)
        if bud > 0:
            for i in range(21):   # pétalas
                a = i * TAU / 21 + .1 * math.sin(TAU * t / 4)
                L = (14 + 34 * op) * bud
                c.save(); c.rotate(a); c.move_to(R * .8, 0)
                c.curve_to(R * .8 + L * .4, -7, R * .8 + L * .8, -5, R * .8 + L, 0); c.curve_to(R * .8 + L * .8, 5, R * .8 + L * .4, 7, R * .8, 0)
                k2 = .85 + .15 * (i % 3) / 2
                c.set_source_rgb(1 * k2 * lerp(1, .55, night), .78 * k2 * lerp(1, .5, night), .1); c.fill(); c.restore()
            c.set_source_rgb(.30, .18, .08); c.arc(0, 0, R * bud, 0, TAU); c.fill()
            for i, r, a in SEEDS:
                if i % 2: continue
                c.set_source_rgba(.55, .35, .12, op); c.arc(r * R * .95 * math.cos(a), r * R * .95 * math.sin(a), 1.3, 0, TAU); c.fill()
        c.restore()
        # abelhas de dia / vagalumes à noite
        bee = ramp(t, 10, 11) * (1 - ramp(t, 16, 17))
        for k in range(3):
            bx = tx + 60 * math.cos(TAU * t / 3 + k * 2.1); by = ty - 10 + 25 * math.sin(TAU * t / 1.5 + k)
            c.set_source_rgba(1, .85, .1, bee); c.arc(bx, by, 3, 0, TAU); c.fill()
            c.set_source_rgba(.1, .1, .1, bee); c.rectangle(bx - 1, by - 3, 2, 6); c.fill()
    c.restore()
    for x, y, p in FLY:
        a = night * (.5 + .5 * math.sin(TAU * t * .9 + p * 3))
        c.set_source_rgba(.85, 1, .4, a); c.arc(x + 12 * math.sin(TAU * t / 5 + p), y + 8 * math.cos(TAU * t / 4 + p), 2.4, 0, TAU); c.fill()
    return surf_rgb(surf)
