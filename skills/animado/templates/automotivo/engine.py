"""Motor rotativo Wankel desenhado com cairo (geometria real: carcaça epitrocoide,
rotor gira a 1/3 do eixo excêntrico, engrenagem 2:3)."""
import math
import numpy as np
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1)]
import computador
import cairocffi as cairo

R, E = 345.0, 50.0      # raio do rotor (centro -> ápice) e excentricidade
BULGE = 38.0            # quanto o flanco do rotor estufa
TAU = 2 * math.pi


def phase_of(theta_deg):
    """fase da câmara pelo ângulo médio do flanco (0=baixo, 90=direita/portas, 180=topo, 270=esquerda/velas)"""
    a = theta_deg % 360
    if 90 <= a < 180: return 'intake', (a - 90) / 90
    if 180 <= a < 268: return 'comp', (a - 180) / 88
    if 268 <= a < 300: return 'burn', (a - 268) / 32
    if a >= 300 or a < 30:
        return 'exp', ((a - 300) % 360) / 90
    return 'exh', (a - 30) / 60


def mix(c1, c2, k):
    return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))


def chamber_color(theta_deg):
    ph, k = phase_of(theta_deg)
    k = max(0.0, min(1.0, k))
    if ph == 'intake':   # ar + gasolina entrando: azul com brilho
        return mix((0.20, 0.30, 0.40), (0.33, 0.50, 0.66), k), 'mist'
    if ph == 'comp':     # mistura apertada: azul -> âmbar
        return mix((0.33, 0.48, 0.60), (0.80, 0.48, 0.16), k ** 1.4), 'dense'
    if ph == 'burn':     # explosão
        return mix((1.0, 0.92, 0.55), (0.98, 0.58, 0.12), k), 'fire'
    if ph == 'exp':      # gás quente empurrando
        return mix((0.95, 0.52, 0.12), (0.52, 0.22, 0.10), k), 'fire'
    return mix((0.45, 0.24, 0.14), (0.20, 0.17, 0.16), k), 'smoke'   # escape: fumaça


class Engine:
    def __init__(self, W=1080, H=1920):
        self.W, self.H = W, H
        rng = np.random.default_rng(4)
        self.sparks = rng.random((260, 2))          # pontinhos dentro das câmaras
        self.holes = None

    # ---------- geometria local (u = eixo maior, v = menor) ----------
    @staticmethod
    def housing_pt(th):
        return (E * math.cos(3 * th) + R * math.cos(th), E * math.sin(3 * th) + R * math.sin(th))

    def to_screen(self, u, v, cx, cy, s):
        return cx + v * s, cy + u * s

    def rotor_geom(self, phi):
        beta = phi / 3
        C = (E * math.cos(phi), E * math.sin(phi))
        apex = [(C[0] + R * math.cos(beta + k * TAU / 3), C[1] + R * math.sin(beta + k * TAU / 3)) for k in range(3)]
        return C, beta, apex

    def flank(self, A, B, C, n=24):
        mx, my = (A[0] + B[0]) / 2 - C[0], (A[1] + B[1]) / 2 - C[1]
        L = math.hypot(mx, my); nx, ny = mx / L, my / L
        pts = []
        for i in range(n + 1):
            s = i / n
            b = BULGE * 4 * s * (1 - s)
            pts.append((A[0] + (B[0] - A[0]) * s + nx * b, A[1] + (B[1] - A[1]) * s + ny * b))
        return pts

    # ---------- desenho ----------
    def draw(self, ctx, phi, cx, cy, s, dim=1.0, fast=0.0, t=0.0, slab=0.0):
        """desenha o motor inteiro. dim escurece (rotor de trás). slab = espessura 3D."""
        C, beta, apex = self.rotor_geom(phi)
        P = lambda u, v: self.to_screen(u, v, cx, cy, s)

        # bloco da carcaça (retângulo arredondado) + espessura
        hw, hh, rr = 440 * s, 545 * s, 150 * s
        def block(dx, dy):
            ctx.new_path()
            x0, y0, x1, y1 = cx - hw + dx, cy - hh + dy, cx + hw + dx, cy + hh + dy
            ctx.arc(x1 - rr, y0 + rr, rr, -math.pi / 2, 0); ctx.arc(x1 - rr, y1 - rr, rr, 0, math.pi / 2)
            ctx.arc(x0 + rr, y1 - rr, rr, math.pi / 2, math.pi); ctx.arc(x0 + rr, y0 + rr, rr, math.pi, 1.5 * math.pi)
            ctx.close_path()
        if slab > 0:
            for k in range(int(slab), 0, -3):
                block(k * 0.8, -k * 0.6)
                g = 0.20 * dim + 0.04 * (k / slab)
                ctx.set_source_rgb(g, g * 1.03, g * 1.08); ctx.fill()
        block(0, 0)
        lg = cairo.LinearGradient(cx - hw, cy - hh, cx + hw, cy + hh)
        lg.add_color_stop_rgb(0, .58 * dim, .60 * dim, .63 * dim)
        lg.add_color_stop_rgb(.45, .38 * dim, .40 * dim, .43 * dim)
        lg.add_color_stop_rgb(1, .24 * dim, .25 * dim, .28 * dim)
        ctx.set_source(lg); ctx.fill_preserve()
        ctx.set_source_rgba(0, 0, 0, .7); ctx.set_line_width(4 * s); ctx.stroke()

        # furos da camisa d'água em volta da cavidade
        for i in range(36):
            th = i / 36 * TAU
            u, v = self.housing_pt(th)
            L = math.hypot(u, v)
            k = (L + 62) / L
            x, y = P(u * k, v * k)
            ctx.arc(x, y, 11 * s, 0, TAU); ctx.set_source_rgba(.07, .07, .08, .9 * dim); ctx.fill()
            ctx.arc(x - 2 * s, y - 2 * s, 11 * s, 0, TAU); ctx.set_source_rgba(1, 1, 1, .10 * dim)
            ctx.set_line_width(2 * s); ctx.stroke()
        # parafusos nos cantos
        for (bx, by) in [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1.02), (0, 1.02)]:
            x, y = cx + bx * (hw - 55 * s), cy + by * (hh - 50 * s)
            ctx.arc(x, y, 17 * s, 0, TAU); ctx.set_source_rgb(.15 * dim, .15 * dim, .17 * dim); ctx.fill()
            ctx.arc(x, y, 9 * s, 0, TAU); ctx.set_source_rgb(.55 * dim, .56 * dim, .6 * dim); ctx.fill()

        # cavidade (fundo escuro)
        ctx.new_path()
        for i in range(181):
            x, y = P(*self.housing_pt(i / 180 * TAU))
            ctx.line_to(x, y)
        ctx.close_path()
        ctx.set_source_rgb(.06, .065, .075); ctx.fill_preserve()
        ctx.set_source_rgba(.75, .78, .82, .8 * dim); ctx.set_line_width(7 * s); ctx.stroke()

        # câmaras
        for k in range(3):
            A, B = apex[k], apex[(k + 1) % 3]
            th0 = beta + k * TAU / 3
            thm = math.degrees(th0 + TAU / 6) % 360
            col, kind = chamber_color(thm)
            ctx.new_path()
            for i in range(41):
                x, y = P(*self.housing_pt(th0 + i / 40 * TAU / 3))
                ctx.line_to(x, y)
            for (u, v) in reversed(self.flank(A, B, C)):
                x, y = P(u, v); ctx.line_to(x, y)
            ctx.close_path()
            path = ctx.copy_path()
            mx, my = P(*self.housing_pt(th0 + TAU / 6))
            rg = cairo.RadialGradient(mx, my, 10, mx, my, 330 * s)
            rg.add_color_stop_rgb(0, *(min(1, c * 1.25 * dim) for c in col))
            rg.add_color_stop_rgb(1, *(c * 0.7 * dim for c in col))
            ctx.set_source(rg); ctx.fill()
            # partículas (névoa / brasas / fumaça)
            ctx.save(); ctx.append_path(path); ctx.clip()
            x0, y0 = cx - 400 * s, cy - 420 * s
            pc = {'mist': (.8, .92, 1, .55), 'dense': (1, .85, .55, .5), 'fire': (1, .95, .6, .7), 'smoke': (.55, .5, .48, .45)}[kind]
            drift = t * (0.08 if kind != 'smoke' else 0.04)
            for j, (a, b) in enumerate(self.sparks):
                px = x0 + ((a + drift * (0.5 + (j % 7) / 7)) % 1) * 800 * s
                py = y0 + ((b + 0.6 * drift * ((j % 5) / 5 - .4)) % 1) * 840 * s
                tw = 0.5 + 0.5 * math.sin(t * 7 + j)
                ctx.rectangle(px, py, 4 * s + 2, 4 * s + 2)
                ctx.set_source_rgba(pc[0], pc[1], pc[2], pc[3] * tw * dim); ctx.fill()
            ctx.restore()
            ctx.append_path(path)
            ctx.set_source_rgba(0, 0, 0, .35); ctx.set_line_width(2 * s); ctx.stroke()

        # rotor
        ctx.new_path()
        for k in range(3):
            pts = self.flank(apex[k], apex[(k + 1) % 3], C)
            for (u, v) in pts:
                x, y = P(u, v); ctx.line_to(x, y)
        ctx.close_path()
        ccx, ccy = P(*C)
        rg = cairo.RadialGradient(ccx - 80 * s, ccy - 120 * s, 20 * s, ccx, ccy, 340 * s)
        rg.add_color_stop_rgb(0, .86 * dim, .87 * dim, .89 * dim)
        rg.add_color_stop_rgb(.6, .60 * dim, .62 * dim, .65 * dim)
        rg.add_color_stop_rgb(1, .40 * dim, .41 * dim, .44 * dim)
        ctx.set_source(rg); ctx.fill_preserve()
        ctx.set_source_rgba(.1, .1, .12, .9); ctx.set_line_width(5 * s); ctx.stroke()
        # bolsões de combustão nas faces
        for k in range(3):
            A, B = apex[k], apex[(k + 1) % 3]
            mu, mv = (A[0] + B[0]) / 2 * 0.82 + C[0] * 0.18, (A[1] + B[1]) / 2 * 0.82 + C[1] * 0.18
            x, y = P(mu, mv)
            ang = math.atan2((B[0] - A[0]), (B[1] - A[1]))
            ctx.save(); ctx.translate(x, y); ctx.rotate(-ang + math.pi / 2); ctx.scale(1, .32)
            ctx.arc(0, 0, 70 * s, 0, TAU); ctx.restore()
            ctx.set_source_rgba(.25, .25, .28, .55 * dim); ctx.fill()
        # vedações dos ápices
        for (u, v) in apex:
            x, y = P(u, v)
            ctx.arc(x, y, 9 * s, 0, TAU); ctx.set_source_rgb(.95 * dim, .82 * dim, .4 * dim); ctx.fill()
        # engrenagem interna do rotor (raio 3e) e fixa (2e)
        rI, rF = 3 * E * s, 2 * E * s
        ctx.arc(ccx, ccy, rI + 22 * s, 0, TAU); ctx.set_source_rgb(.48 * dim, .49 * dim, .52 * dim); ctx.fill()
        ctx.arc(ccx, ccy, rI + 22 * s, 0, TAU); ctx.set_source_rgba(0, 0, 0, .5); ctx.set_line_width(3 * s); ctx.stroke()
        ctx.arc(ccx, ccy, rI + 4 * s, 0, TAU); ctx.set_source_rgb(.16, .16, .18); ctx.fill()
        n_i = 30
        for i in range(n_i):
            a = beta + i / n_i * TAU
            ax, ay = P(C[0] + math.cos(a) * 3 * E, C[1] + math.sin(a) * 3 * E)
            ctx.arc(ax, ay, 6 * s, 0, TAU); ctx.set_source_rgb(.62 * dim, .63 * dim, .66 * dim); ctx.fill()
        X0, Y0 = P(0, 0)
        n_f = 20
        ctx.arc(X0, Y0, rF - 3 * s, 0, TAU); ctx.set_source_rgb(.70 * dim, .71 * dim, .74 * dim); ctx.fill()
        for i in range(n_f):
            a = i / n_f * TAU
            ax, ay = X0 + math.cos(a) * rF, Y0 + math.sin(a) * rF
            ctx.arc(ax, ay, 6 * s, 0, TAU); ctx.set_source_rgb(.70 * dim, .71 * dim, .74 * dim); ctx.fill()
        # excêntrico do eixo (gira com phi) + marca
        ctx.arc(ccx, ccy, (E + 34) * s, 0, TAU); ctx.set_source_rgb(.33 * dim, .34 * dim, .37 * dim); ctx.fill()
        ctx.arc(ccx, ccy, (E + 34) * s, 0, TAU); ctx.set_source_rgba(0, 0, 0, .6); ctx.set_line_width(3 * s); ctx.stroke()
        ctx.arc(X0, Y0, 30 * s, 0, TAU); ctx.set_source_rgb(.85 * dim, .86 * dim, .9 * dim); ctx.fill()
        mx, my = P(math.cos(phi) * (E + 30), math.sin(phi) * (E + 30))
        ctx.move_to(X0, Y0); ctx.line_to(mx, my)
        ctx.set_source_rgb(1 * dim, .62 * dim, .15 * dim); ctx.set_line_width(9 * s); ctx.stroke()
        ctx.arc(X0, Y0, 10 * s, 0, TAU); ctx.set_source_rgb(.2, .2, .22); ctx.fill()
        return C, beta, apex

    def ports(self, ctx, cx, cy, s, t, intake_on, exh_glow, dim=1.0):
        """canos: admissão (azul, direita alto), escape (cobre, direita baixo)."""
        P = lambda u, v: self.to_screen(u, v, cx, cy, s)
        # escape: sai da carcaça embaixo à direita e desce
        ex, ey = P(150, R - E + 60)
        ctx.new_path()
        ctx.move_to(ex - 10 * s, ey); ctx.curve_to(ex + 120 * s, ey, ex + 150 * s, ey + 120 * s, ex + 150 * s, ey + 420 * s)
        ctx.set_line_width(64 * s)
        g = cairo.LinearGradient(ex, ey, ex + 180 * s, ey)
        h = exh_glow
        g.add_color_stop_rgb(0, (.55 + .4 * h) * dim, (.30 + .15 * h) * dim, .16 * dim)
        g.add_color_stop_rgb(.5, (.85 + .15 * h) * dim, (.52 + .2 * h) * dim, (.30) * dim)
        g.add_color_stop_rgb(1, .45 * dim, .24 * dim, .12 * dim)
        ctx.set_source(g); ctx.stroke_preserve()
        ctx.set_source_rgba(0, 0, 0, .5); ctx.set_line_width(4 * s); ctx.stroke()
        # admissão: entra pela direita alto
        ix, iy = P(-150, R - E + 60)
        ctx.new_path()
        ctx.move_to(ix - 10 * s, iy); ctx.curve_to(ix + 120 * s, iy, ix + 150 * s, iy - 100 * s, ix + 150 * s, iy - 360 * s)
        ctx.set_line_width(64 * s)
        g = cairo.LinearGradient(ix, iy, ix + 180 * s, iy)
        g.add_color_stop_rgb(0, .45 * dim, .47 * dim, .52 * dim)
        g.add_color_stop_rgb(.5, .78 * dim, .80 * dim, .85 * dim)
        g.add_color_stop_rgb(1, .40 * dim, .42 * dim, .46 * dim)
        ctx.set_source(g); ctx.stroke_preserve()
        ctx.set_source_rgba(0, 0, 0, .5); ctx.set_line_width(4 * s); ctx.stroke()
        # boca do funil no topo
        fx, fy = ix + 150 * s, iy - 360 * s
        ctx.move_to(fx - 52 * s, fy - 40 * s); ctx.line_to(fx + 52 * s, fy - 40 * s); ctx.line_to(fx + 34 * s, fy + 10 * s); ctx.line_to(fx - 34 * s, fy + 10 * s)
        ctx.close_path(); ctx.set_source_rgb(.7 * dim, .72 * dim, .76 * dim); ctx.fill()
        # setas de fluxo
        for i in range(3):
            k = ((t * 1.2 + i / 3) % 1)
            if intake_on > 0:
                ax, ay = fx, fy + 30 * s + k * 300 * s
                self.chev(ctx, ax, ay, 26 * s, 'down', (.55, .85, 1, .85 * intake_on))
            if exh_glow > 0.05:
                ax, ay = ex + 150 * s, ey + 120 * s + k * 280 * s
                self.chev(ctx, ax, ay, 26 * s, 'down', (1, .7, .3, .85 * min(1, exh_glow)))

    @staticmethod
    def chev(ctx, x, y, w, d, rgba):
        ctx.new_path()
        if d == 'down':
            ctx.move_to(x - w, y - w * .5); ctx.line_to(x, y + w * .5); ctx.line_to(x + w, y - w * .5)
        ctx.set_source_rgba(*rgba); ctx.set_line_width(w * .45); ctx.stroke()

    def plugs(self, ctx, cx, cy, s, spark, dim=1.0):
        P = lambda u, v: self.to_screen(u, v, cx, cy, s)
        for du in (-70, 70):
            x, y = P(du, -(R - E) - 18)
            ctx.rectangle(x - 150 * s, y - 13 * s, 150 * s, 26 * s); ctx.set_source_rgb(.82 * dim, .8 * dim, .72 * dim); ctx.fill()
            ctx.rectangle(x - 210 * s, y - 20 * s, 64 * s, 40 * s); ctx.set_source_rgb(.25 * dim, .25 * dim, .27 * dim); ctx.fill()
            ctx.rectangle(x - 40 * s, y - 17 * s, 40 * s, 34 * s); ctx.set_source_rgb(.55 * dim, .56 * dim, .6 * dim); ctx.fill()
            if spark > 0:
                rg = cairo.RadialGradient(x + 14 * s, y, 1, x + 14 * s, y, 150 * s * spark + 10)
                rg.add_color_stop_rgba(0, 1, 1, .9, spark)
                rg.add_color_stop_rgba(.3, 1, .8, .3, .6 * spark)
                rg.add_color_stop_rgba(1, 1, .5, .1, 0)
                ctx.arc(x + 14 * s, y, 150 * s * spark + 10, 0, TAU); ctx.set_source(rg); ctx.fill()
