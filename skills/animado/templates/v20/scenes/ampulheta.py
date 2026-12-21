import math, numpy as np, cairocffi as cairo
from kit import cairo_canvas, surf_rgb, ramp, cl, lerp, ss, TAU, pulse
D = 20.0
PH = [('Pronta', 0, 2.5, (230, 190, 120)), ('Areia caindo', 2.5, 14.5, (255, 200, 110)), ('Últimos grãos', 14.5, 17.5, (255, 150, 80)),
      ('Virando', 17.5, 20, (230, 190, 120))]
CODE = [(0, '# ampulheta.py: o tempo em pontos'), (0, 'from pontos import Tela, Vidro, Areia'), (0, 'vidro = Vidro(forma="ampulheta")'),
        (1, 'areia = Areia(graos=48_000)'), (1, 'areia.cair(funil=.06, g=9.8)'), (1, 'areia.monte(angulo=34)  # graus'),
        (2, 'while areia.em_cima > 0:'), (2, '    tela.tempo -= 1')]
def frac(t): return ramp(t, 2.6, 17.2)
S = dict(name='ampulheta', file='ampulheta.py', mode='dots', dur=D, phases=PH, code=CODE, hide_last=False,
         caption=('pov: programei uma ampulheta', 'grão por grão'), info='262×255 pontos', accent=(255, 190, 100),
         bloom_thr=215, bloom_k=.7, mood=lambda t: 'happy' if t < 17.5 else 'wow',
         counters=lambda t: [('tempo', f'00:{max(0, 15 - int(15 * frac(t))):02d}', ''), ('grãos', f'{int(48000 * frac(t)):,}'.replace(',', '.'), '/ 48.000')],
         info_lines={'Pronta': ('graos = 48.000', 'toda a areia em cima'), 'Areia caindo': ('angulo = 34°', 'o monte cresce embaixo'),
                     'Últimos grãos': ('em_cima = 0', 'quase acabando'), 'Virando': ('loop', 'vira e começa de novo')},
         music=dict(root=60, mode='maj', bpm=90, inst='piano', inten=[0, 1, 2, 0], mel1=True),
         sfx=[('rain', 2.6, 14.6, .35), ('bell', 17.3, 1), ('whoosh', 17.8, 1.6, .8), ('pop', 19.4, 1, .6)])
rng = np.random.default_rng(41)
DUST = [(rng.uniform(0, 524), rng.uniform(0, 510), rng.uniform(0, 6)) for _ in range(70)]
GR = [(rng.uniform(0, 1), rng.uniform(-1, 1)) for _ in range(90)]
CX, CY, HW, HH = 262, 255, 95, 165
def glass_w(y):   # meia-largura do vidro na altura y (relativo ao centro, -HH..HH)
    u = abs(y) / HH
    return 7 + (HW - 7) * math.sin(min(1, u) * math.pi / 2) ** 1.6
def draw(t, v):
    surf, c = cairo_canvas()
    g = cairo.RadialGradient(330, 120, 20, 330, 120, 520); g.add_color_stop_rgb(0, .32, .22, .13); g.add_color_stop_rgb(1, .05, .04, .05)
    c.set_source(g); c.paint()
    c.set_source_rgb(.18, .11, .07); c.rectangle(0, 430, 524, 100); c.fill()
    for x, y, p in DUST:
        c.set_source_rgba(1, .85, .6, .25 + .25 * math.sin(TAU * t / 4 + p)); c.arc(x + 10 * math.sin(TAU * t / 10 + p), y, 1.2, 0, TAU); c.fill()
    rot = math.pi * ss((t - 17.8) / 1.8) if t > 17.8 else 0.
    f = frac(t) if t < 17.8 else 1.0
    c.save(); c.translate(CX, CY); c.rotate(rot)
    # areia de cima (some de cima para baixo, afunda no meio)
    top_h = (HH - 12) * (1 - f) ** .9
    if top_h > 1:
        c.move_to(-glass_w(-6), -6)
        for y in np.linspace(-6, -6 - top_h, 20): c.line_to(-glass_w(y) + 3, y)
        dip = 22 * min(1, f * 4) * (1 - f)
        c.line_to(0, -6 - top_h + dip)
        for y in np.linspace(-6 - top_h, -6, 20): c.line_to(glass_w(y) - 3, y)
        c.close_path(); c.set_source_rgb(.95, .72, .38); c.fill()
    # monte de baixo
    bh = (HH - 14) * f ** .9
    if bh > 1:
        c.move_to(-glass_w(HH - 10) + 3, HH - 8)
        base_w = glass_w(HH - 10) - 3
        fill = ramp(f, .88, 1.0); top = HH - 8 - bh
        for y in np.linspace(HH - 8, top, 16):
            u = (HH - 8 - y) / max(bh, 1); side = lerp(.55, 1, fill)
            if u <= side: c.line_to(-(glass_w(y) - 3), y)
        c.line_to(0, top)
        for y in np.linspace(top, HH - 8, 16):
            u = (HH - 8 - y) / max(bh, 1); side = lerp(.55, 1, fill)
            if u <= side: c.line_to(glass_w(y) - 3, y)
        c.close_path(); c.set_source_rgb(.93, .68, .34); c.fill()
    # filete
    if 2.6 < t < 17.3:
        c.set_source_rgb(.98, .78, .45); c.rectangle(-1.6, 0, 3.2, HH - 8 - bh); c.fill()
        for ph0, dx in GR:
            ph = (ph0 + t * 2.2) % 1; y = ph * (HH - 8 - bh)
            c.set_source_rgba(1, .85, .55, .9); c.arc(dx * 2.5, y, 1.1, 0, TAU); c.fill()
        for k in range(10):
            a = TAU * k / 10 + t * 3; c.set_source_rgba(1, .8, .5, .7); c.arc(8 * math.cos(a), HH - 8 - bh + 2 * math.sin(a), 1, 0, TAU); c.fill()
    # vidro
    c.set_line_width(2.4); c.set_source_rgba(.85, .92, 1, .65)
    for sd in (-1, 1):
        c.move_to(sd * glass_w(-HH), -HH)
        for y in np.linspace(-HH, HH, 60): c.line_to(sd * glass_w(y), y)
        c.stroke()
    c.set_source_rgba(1, 1, 1, .25); c.set_line_width(4)
    c.move_to(-glass_w(-HH * .8) + 10, -HH * .8)
    for y in np.linspace(-HH * .8, -30, 20): c.line_to(-glass_w(y) + 10, y)
    c.stroke()
    # moldura de madeira
    for sd in (-1, 1):
        c.set_source_rgb(.35, .2, .1); c.rectangle(-HW - 22, sd * HH - (14 if sd < 0 else 0), 2 * HW + 44, 14); c.fill()
        c.set_source_rgb(.5, .3, .15); c.rectangle(-HW - 22, sd * HH - (14 if sd < 0 else 0), 2 * HW + 44, 3); c.fill()
    for sx in (-HW - 14, HW + 10):
        c.set_source_rgb(.3, .18, .09); c.rectangle(sx, -HH, 6, 2 * HH); c.fill()
    c.restore()
    c.set_source_rgba(0, 0, 0, .4); c.save(); c.translate(CX, CY + HH + 16); c.scale(4, .5); c.arc(0, 0, 32, 0, TAU); c.restore(); c.fill()
    return surf_rgb(surf)
