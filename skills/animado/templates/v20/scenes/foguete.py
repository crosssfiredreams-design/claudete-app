import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU
D = 24.0
PH = [('Contagem', 0, 5, (255, 210, 90)), ('Decolagem', 5, 10.5, (255, 130, 60)), ('Espaço', 10.5, 15.5, (150, 170, 255)),
      ('Órbita', 15.5, 19.5, (120, 220, 255)), ('Pouso', 19.5, 24, (120, 240, 160))]
CODE = [(0, '# foguete.py: decola, orbita e volta'), (0, 'from pontos import Tela, Foguete'), (0, 'f = Foguete(estagios=2)'),
        (0, 'for n in range(5, 0, -1):'), (0, '    tela.contar(n)'),
        (1, 'f.motores(empuxo=7_600)  # kN'), (1, 'f.subir(g=3.2)'),
        (2, 'f.separar(estagio=1)'), (2, 'tela.terra(curvatura=True)'),
        (3, 'f.orbitar(altitude=400)  # km'), (3, 'f.girar(graus=90)'),
        (3, 'f.reentrar(); f.pernas()'), (3, 'f.pousar(base="plataforma")')]
def alt_km(t):
    if t < 5.3: return 0.
    if t < 10.5: return 0.9 * (t - 5.3) ** 2.6
    if t < 19.5: return lerp(66, 400, ramp(t, 10.5, 15.5))
    return 400 * (1 - ss((t - 19.5) / 3.9)) ** 2
def vel(t):
    if t < 5.3: return 0
    if t < 10.5: return 120 * (t - 5.3) ** 1.9
    if t < 19.5: return lerp(2700, 27600, ramp(t, 10.5, 15.5))
    return 27600 * (1 - ramp(t, 19.5, 23.4))
S = dict(name='foguete', file='foguete.py', mode='dots', dur=D, phases=PH, code=CODE, hide_last=False,
         caption=('pov: lancei um foguete', 'escrevendo só código'), info='262×255 pontos', accent=(255, 140, 60),
         bloom_thr=150, mood=lambda t: 'wow' if 5 < t < 10.5 else 'happy' if t < 19.5 else 'ok',
         counters=lambda t: [('altitude', f'{alt_km(t):,.0f} km'.replace(',', '.'), ''), ('velocidade', f'{vel(t):,.0f}'.replace(',', '.'), 'km/h')],
         info_lines={'Contagem': ('motores = "pronto"', 'plataforma de lançamento'), 'Decolagem': ('empuxo = 7.600 kN', 'saindo da atmosfera'),
                     'Espaço': ('estagio = 2', 'o primeiro estágio se solta'), 'Órbita': ('altitude = 400 km', 'dando a volta na Terra'),
                     'Pouso': ('pernas = "abertas"', 'voltando para a base')},
         music=dict(root=57, mode='min', bpm=100, inst='rhodes', inten=[1, 2, 1, 1, 2]),
         sfx=[('beat', .5), ('beat', 1.5), ('beat', 2.5), ('beat', 3.5), ('beat', 4.5), ('boom', 5.1, 2.5, 1.2), ('rumble', 5.2, 5.5, 1.2),
              ('pop', 12.0, 1, 1.5), ('whoosh', 19.3, 1.2), ('rumble', 20.5, 3, .7), ('boom', 23.3, 1.5, .5)],
         duck=[(7.5, 2.5, .35)])
rng = np.random.default_rng(5)
STARS = [(rng.uniform(0, 524), rng.uniform(-2000, 510), rng.uniform(.3, 1)) for _ in range(500)]
CLOUDS = [(rng.uniform(-60, 580), rng.uniform(-900, -300), rng.uniform(30, 80)) for _ in range(28)]
SM = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(.6, 1.4)) for _ in range(90)]
NUMS = ['5', '4', '3', '2', '1']
def rocket(c, x, y, s=1., ang=0., stage2_only=False, flame=0., legs=0., t=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    if flame > 0:
        for k, (w, L, col) in enumerate([(14, 70, (1, .5, .1)), (9, 50, (1, .8, .3)), (5, 30, (1, 1, .9))]):
            L2 = L * flame * (1 + .15 * math.sin(t * 50 + k))
            c.move_to(-w, 0 if stage2_only else 60); c.line_to(0, (0 if stage2_only else 60) + L2); c.line_to(w, 0 if stage2_only else 60); c.close_path()
            c.set_source_rgba(*col, .95); c.fill()
    if not stage2_only:
        c.set_source_rgb(.92, .93, .96); c.rectangle(-11, -10, 22, 70); c.fill()
        c.set_source_rgb(.15, .15, .2); c.rectangle(-11, 20, 22, 5); c.fill()
        for sd in (-1, 1):
            c.move_to(sd * 11, 40); c.line_to(sd * 22, 62); c.line_to(sd * 11, 58); c.close_path(); c.set_source_rgb(.8, .15, .15); c.fill()
        if legs > 0:
            c.set_source_rgb(.3, .3, .35); c.set_line_width(2.5)
            for sd in (-1, 1): c.move_to(sd * 9, 50); c.line_to(sd * (10 + 14 * legs), 60 + 6 * legs); c.stroke()
    c.set_source_rgb(.95, .96, 1); c.rectangle(-9, -60, 18, 50); c.fill()
    c.move_to(-9, -60); c.curve_to(-9, -80, 0, -92, 0, -92); c.curve_to(0, -92, 9, -80, 9, -60); c.close_path(); c.set_source_rgb(.85, .2, .2); c.fill()
    c.set_source_rgb(.2, .5, .9); c.arc(0, -40, 4, 0, TAU); c.fill()
    c.restore()
def pad(c, gy, t, smoke=0.):
    c.set_source_rgb(.06, .07, .1); c.rectangle(0, gy, 524, 200); c.fill()
    c.set_source_rgb(.12, .14, .2); c.rectangle(170, gy - 6, 184, 10); c.fill()
    c.set_source_rgb(.25, .25, .3); c.rectangle(310, gy - 190, 14, 190); c.fill()
    for k in range(10): c.move_to(310, gy - 19 * k); c.line_to(324, gy - 19 * (k + 1)); c.set_line_width(1.5); c.stroke()
    for k, y in enumerate((gy - 170, gy - 110)):
        a = .5 + .5 * math.sin(TAU * t + k)
        c.set_source_rgba(1, .2, .2, a); c.arc(317, y, 3, 0, TAU); c.fill()
    if smoke > 0:
        for dx, dy, s in SM:
            r = 30 + 40 * s * smoke
            c.set_source_rgba(.75, .72, .7, .25 * smoke); c.arc(262 + dx * 150 * smoke, gy - 10 - dy * 40, r, 0, TAU); c.fill()
def draw(t, v):
    surf, c = cairo_canvas()
    space = 10.5 <= t < 19.5
    if not space:
        cam = 0.
        raw = 9 * (t - 5.3) ** 2.4 if 5.3 <= t < 10.5 else 0.
        climb = min(raw, 175.)
        if 5.3 <= t < 10.5: cam = max(0., raw - 175.)
        if t >= 19.5: cam = 900 * (1 - ss((t - 19.5) / 3.9)) ** 1.6
        hi = cl(cam / 900)
        g = cairo.LinearGradient(0, 0, 0, 510)
        g.add_color_stop_rgb(0, lerp(.05, .0, hi), lerp(.07, .0, hi), lerp(.2, .03, hi))
        g.add_color_stop_rgb(1, lerp(.18, .02, hi), lerp(.16, .03, hi), lerp(.32, .1, hi))
        c.set_source(g); c.paint()
        for x, y, b in STARS:
            yy = y + cam * .3
            if 0 <= yy < 510: c.set_source_rgba(1, 1, 1, b * (.4 + .6 * hi)); c.rectangle(x, yy, 1.5, 1.5); c.fill()
        c.save(); c.translate(0, cam)
        for x, y, r in CLOUDS:
            c.set_source_rgba(.6, .62, .75, .35); c.save(); c.translate(x, y); c.scale(2.2, .6); c.arc(0, 0, r, 0, TAU); c.restore(); c.fill()
        gy = 430
        launch_sm = ramp(t, 5.0, 5.6) * (1 - ramp(t, 8, 10.5))
        land_sm = ramp(t, 22.6, 23.4) * (1 - ramp(t, 23.4, 23.95))
        pad(c, gy, t, max(launch_sm, land_sm))
        c.restore()
        if t < 10.5:
            flame = ramp(t, 4.9, 5.3)
            shake = (math.sin(t * 90) * 1.5 * flame) if t < 6.5 else 0
            rocket(c, 262 + shake, gy - 60 - climb, 1.2, 0, False, flame, 0, t)
        else:
            u = ss((t - 19.5) / 3.9)
            yy = lerp(-120, gy - 60, u) if t < 23.4 else gy - 60
            flame = (1 - ramp(t, 23.2, 23.45)) * ramp(t, 20.2, 20.8) * .8
            rocket(c, 262, yy, 1.2, 0, False, flame, ramp(t, 22.2, 22.9), t)
        if t < 5:   # contagem
            k = int(t - .5)
            if 0 <= k < 5 and t >= .5:
                fr = (t - .5) % 1; a = 1 - ramp(fr, .6, 1)
                c.select_font_face('DejaVu Sans', 0, 1); c.set_font_size(150 * (1 + .25 * (1 - ramp(fr, 0, .25))))
                xb, yb, ew, eh = c.text_extents(NUMS[k])[:4]; c.move_to(262 - ew / 2 - xb, 200 - eh / 2 - yb)
                c.set_source_rgba(1, .85, .3, a); c.show_text(NUMS[k])
    else:
        c.set_source_rgb(0, 0, .02); c.paint()
        for x, y, b in STARS:
            if 0 <= y < 510: c.set_source_rgba(1, 1, 1, b); c.rectangle((x - (t - 10.5) * 6) % 524, y, 1.5, 1.5); c.fill()
        orb = ramp(t, 15.5, 17)
        R = lerp(700, 900, orb); cyE = lerp(980, 1050, orb) - 60 * ramp(t, 10.5, 12)
        g = cairo.RadialGradient(262, cyE, R * .7, 262, cyE, R + 40)
        g.add_color_stop_rgba(0, .1, .3, .7, 1); g.add_color_stop_rgba(.93, .2, .5, .95, 1); g.add_color_stop_rgba(.97, .5, .8, 1, .9); g.add_color_stop_rgba(1, .3, .6, 1, 0)
        c.set_source(g); c.arc(262, cyE, R + 40, 0, TAU); c.fill()
        for k in range(14):   # nuvens/continentes passando
            a0 = (k * .47 + (t - 10.5) * .03) % 1.0
            px = 262 + (a0 - .5) * 900; py = cyE - R * math.cos((a0 - .5) * 1.3) + 25
            c.set_source_rgba(.9, .95, 1, .35); c.save(); c.translate(px, py); c.scale(3, .5); c.arc(0, 0, 12 + k % 3 * 5, 0, TAU); c.restore(); c.fill()
            c.set_source_rgba(.2, .55, .25, .5); c.save(); c.translate(px + 40, py + 15); c.scale(2.5, .5); c.arc(0, 0, 14, 0, TAU); c.restore(); c.fill()
        sun = ramp(t, 16, 18.5) * (1 - ramp(t, 19, 19.5))
        g = cairo.RadialGradient(60, cyE - R, 0, 60, cyE - R, 160); g.add_color_stop_rgba(0, 1, .9, .7, sun); g.add_color_stop_rgba(1, 1, .6, .3, 0)
        c.set_source(g); c.paint()
        ang = lerp(0, math.pi / 2, ramp(t, 15.6, 17.2))
        sep = ramp(t, 12, 14.5)
        if t < 15.5:
            rocket(c, 262 - 60 * sep * 0, 260 - 30 * sep, 1.2, ang, True, 1 - .4 * sep, 0, t)
            if t < 12:
                rocket(c, 262, 260 + 0, 1.2, 0, False, .9, 0, t)
            else:
                c.save(); c.translate(262 - 30 * sep, 330 + 160 * sep); c.rotate(-1.5 * sep)
                c.set_source_rgba(.92, .93, .96, 1 - sep * .6); c.rectangle(-11, -10, 22, 70); c.fill(); c.restore()
        else:
            x = 262 + 60 * math.sin(TAU * (t - 15.5) / 8)
            rocket(c, x, 230, 1.2, ang, True, .25, 0, t)
        fl = ramp(t, 19.1, 19.5)
        if fl > 0: c.set_source_rgba(1, 1, 1, fl); c.paint()
    if 19.5 <= t < 20: c.set_source_rgba(1, 1, 1, 1 - ramp(t, 19.5, 20)); c.paint()
    return surf_rgb(surf)
