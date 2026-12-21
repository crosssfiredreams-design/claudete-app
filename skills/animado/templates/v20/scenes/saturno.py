import math, numpy as np
from kit import ramp, cl, lerp, ss, TAU, pulse
D = 24.0
PH = [('Poeira', 0, 4, (200, 180, 150)), ('Planeta', 4, 9, (255, 200, 120)), ('Anéis', 9, 14, (240, 220, 170)),
      ('Luas', 14, 19.5, (170, 200, 255)), ('Recomeçando', 19.5, 24, (200, 180, 150))]
CODE = [(0, '# saturno.py: um planeta feito de letras'), (0, 'from letras import Tela, Planeta, Anel, Lua'), (0, 'poeira = tela.nuvem(graos=5_000)'),
        (1, 's = Planeta(raio=58_232)  # km'), (1, 's.faixas(cores=["#e8c98a", "#b8925a"])'),
        (2, 's.aneis(raio_ext=2.3, inclinacao=26.7)'), (2, 's.sombra(sol=Vec(-1, .4, .6))'),
        (3, 'for nome in ["Titã", "Reia", "Jápeto"]:'), (3, '    s.lua(nome).orbitar()')]
S = dict(name='saturno', file='saturno.py', mode='ascii', dur=D, phases=PH, code=CODE,
         caption=('pov: montei Saturno', 'letra por letra'), info='116×63 caracteres', accent=(240, 200, 130),
         mood=lambda t: 'wow' if 9 < t < 19.5 else 'happy',
         counters=lambda t: [('luas', str(int(3 * ramp(t, 14, 16.5) * (1 - ramp(t, 19.5, 21)) + .5)), '/ 3'), ('inclinação', f'{lerp(12, 26.7, ramp(t, 9, 12)) if t < 19.5 else lerp(26.7, 12, ramp(t, 19.5, 23)):.1f}°', '')],
         info_lines={'Poeira': ('graos = 5.000', 'uma nuvem girando'), 'Planeta': ('raio = 58.232 km', 'as faixas de nuvens'),
                     'Anéis': ('inclinacao = 26,7°', 'gelo e rocha em órbita'), 'Luas': ('luas = 146', 'Titã, Reia e Jápeto'),
                     'Recomeçando': ('loop', 'de volta à poeira')},
         music=dict(root=53, mode='min', bpm=78, inst='rhodes', inten=[0, 1, 2, 2, 0], mel1=True, lp=6000),
         sfx=[('rise', 3, 1.5, .6), ('sparkle', 4.2, 2, .6), ('whoosh', 9, 2, .6), ('sparkle', 14.2, 3, .6), ('rise', 21, 2, .5)])
rows, cols = 63, 116
yy, xx = np.mgrid[0:rows, 0:cols]
X = (xx - 58) / 58 * 1.036 * 1.6; Y = -(yy - 31) / 31 * 1.6
rng = np.random.default_rng(71)
STAR = rng.random((rows, cols))
DUST = np.c_[rng.uniform(0, TAU, 900), rng.uniform(.3, 2.6, 900)]
L = np.array([-1, .45, .7]); L /= np.linalg.norm(L)
def draw(t, v):
    form = ramp(t, 3, 6.5) * (1 - ramp(t, 20, 23.2))
    rings = ramp(t, 9, 11.5) * (1 - ramp(t, 19.5, 21.5))
    tilt = math.radians(lerp(12, 26.7, ramp(t, 9, 12)) if t < 19.5 else lerp(26.7, 12, ramp(t, 19.5, 23)))
    R = .7 * form
    lum = np.zeros((rows, cols)); col = np.zeros((rows, cols, 3)); col[:] = (120, 130, 170)
    st = (STAR > .985) * (.25 + .25 * np.sin(TAU * t / 3 + STAR * 50))
    lum = np.maximum(lum, st)
    # poeira girando
    dustA = 1 - form * .85
    if dustA > .02:
        a = DUST[:, 0] + TAU * t / D * np.round(4 / DUST[:, 1]); r = DUST[:, 1] * lerp(1, .3, form)
        px = (r * np.cos(a)) / 1.6 * 58 / 1.036 + 58; py = -(r * np.sin(a) * .35) / 1.6 * 31 + 31
        ok = (px >= 0) & (px < cols) & (py >= 0) & (py < rows)
        lum[py[ok].astype(int), px[ok].astype(int)] = .45 * dustA; col[py[ok].astype(int), px[ok].astype(int)] = (220, 190, 150)
    ct, sn = math.cos(tilt), math.sin(tilt)
    # anéis: plano inclinado; ponto (X,Y) -> coordenadas no plano
    def ring_layer(front):
        yr = Y / max(math.sin(tilt) * .95, .18)
        rr = np.sqrt(X ** 2 + yr ** 2)
        band = (rr > R * 1.32) & (rr < R * 2.2)
        gap = np.abs(rr - R * 1.95) < R * .05
        sel = band & ~gap & ((Y < 0) if front else (Y >= 0))
        val = (.45 + .35 * np.sin(rr / R * 18)) * rings
        return sel, val
    if R > .01:
        sb, vb = ring_layer(False)
        lum[sb] = np.maximum(lum[sb], vb[sb]); col[sb] = (220, 200, 160)
        d2 = X ** 2 + Y ** 2; inside = d2 < R * R
        z = np.sqrt(np.maximum(0, R * R - d2)) / max(R, 1e-3)
        nx, ny = X / max(R, 1e-3), Y / max(R, 1e-3)
        sh = np.clip(nx * L[0] + ny * L[1] + z * L[2], 0, 1)
        lat = ny * ct - 0 * sn
        bands = .5 + .5 * np.sin(lat * 14 + np.sin(nx * 3 + TAU * t / 24 * 2) * .6)
        lp = (.38 + .62 * sh) * (.78 + .22 * bands)
        lum[inside] = lp[inside]
        cc = np.stack([lerp(170, 240, bands), lerp(130, 200, bands), lerp(80, 130, bands)], -1)
        col[inside] = cc[inside]
        sf, vf = ring_layer(True)
        sf = sf & ~(inside & (Y > 0))
        shadow = inside & (np.abs(Y + .05 * R) < R * .08) & (rings > .1)
        lum[shadow] *= .35
        lum[sf] = np.maximum(lum[sf], vf[sf]); col[sf] = (235, 215, 170)
    # luas
    mo = ramp(t, 14, 16.5) * (1 - ramp(t, 19.5, 21))
    for i, (rad, per, sz) in enumerate([(1.55, 8, .09), (1.25, 6, .06), (1.85, 12, .07)]):
        if mo <= 0: break
        a = TAU * t / per + i * 2
        mx, my = rad * math.cos(a), rad * math.sin(a) * math.sin(tilt)
        behind = math.sin(a) > 0 and (mx * mx + my * my) < R * R
        if behind: continue
        dm = (X - mx) ** 2 + (Y - my) ** 2 < (sz * mo) ** 2
        lum[dm] = .8; col[dm] = (200, 210, 235)
    return v.ascii(np.clip(lum, 0, 1), col)
