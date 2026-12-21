# "Não mexe com motoboy" refeito no Blender (EEVEE), a partir do scene.ts/chars.ts do original (three.js).
# Mesma história, mesmas câmeras e tempos. Tudo é montado no "mundo do three" (Y pra cima) dentro de um
# vazio ROOT girado 90° em X, então as contas do original valem igual.
# uso: Blender -b --factory-startup --python motoboy_blender.py -- <saida> <quadros|teste|a-b> [pct] [amostras]
import bpy, bmesh, math, sys, os, time
import numpy as np
from mathutils import Vector, Matrix

PI = math.pi
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
FR = argv[1] if len(argv) > 1 else 'teste'
PCT = int(argv[2]) if len(argv) > 2 else 100
SAMPLES = int(argv[3]) if len(argv) > 3 else 32
os.makedirs(OUT, exist_ok=True)

FPS = 30
T = dict(n1=0.15, n1e=2.65, m1=3.0, m1e=5.4, c1=5.7, codigo=5.78, naoVou=6.56, some=8.3, vagab=9.06, vagabE=9.78,
         antes=9.96, arreb=10.3, arrebE=11.06, c1e=11.26, n2=11.5, so=13.08, n2e=14.3, night=14.6, n3=14.8, n3e=16.55,
         n4=16.9, um=17.48, dez=18.75, trinta=19.82, n4e=20.27, shout=20.6, motoboy=21.8, shoutE=22.6, boom=22.9,
         c2=25.7, c2e=30.4, m2=30.45, m2e=31.6, slam=13.3)
TOTAL = round(32.3 * FPS)
def F(s): return int(math.floor(s * FPS + 0.5))
SHOTS = [(1, 0, F(3.0), 'golden'), (2, F(3.0), F(5.7), 'golden'), (3, F(5.7), F(11.3), 'golden'),
         (4, F(11.3), F(T['night']), 'golden'), (5, F(T['night']), F(16.85), 'night'), (6, F(16.85), F(20.55), 'night'),
         (7, F(20.55), F(T['boom']), 'night'), (8, F(T['boom']), F(T['c2']), 'night'), (9, F(T['c2']), TOTAL + 999, 'night')]
def shotAt(f):
    for s in SHOTS:
        if s[1] <= f < s[2]: return s
    return SHOTS[-1]
FLASHES = [F(T['night']), F(T['boom'])]

def clamp01(x): return max(0.0, min(1.0, x))
def sm(x): u = clamp01(x); return u * u * u * (u * (6 * u - 15) + 10)
def eo(x): return 1 - (1 - clamp01(x)) ** 3
def lerp(a, b, u): return a + (b - a) * u
def V(x, y, z): return Vector((x, y, z))
def fract(x): return x - math.floor(x)
def hsh(i): return fract(math.sin(i * 127.1 + 311.7) * 43758.5453)
def jround(x): return math.floor(x + 0.5)
def frange(a, b, st, incl=True):
    out = []; x = a
    while (x <= b if incl else x < b): out.append(x); x += st
    return out

# ------------------------------------------------------------------ cena
bpy.ops.wm.read_homefile(use_empty=True)
SC = bpy.context.scene
COLL = SC.collection
SC.render.engine = 'BLENDER_EEVEE'
SC.render.resolution_x, SC.render.resolution_y = 1080, 1920
SC.render.resolution_percentage = PCT
SC.render.fps = FPS
SC.render.image_settings.file_format = 'PNG'
SC.render.image_settings.color_mode = 'RGB'
ee = SC.eevee
def tryset(obj, attr, val):
    try: setattr(obj, attr, val); return True
    except Exception as e: print('  (sem', attr, ':', e, ')'); return False
tryset(ee, 'taa_render_samples', SAMPLES)
tryset(ee, 'use_raytracing', True)
tryset(ee, 'use_shadows', True)
tryset(ee, 'shadow_ray_count', 2)
tryset(ee, 'shadow_step_count', 8)
tryset(ee, 'use_fast_gi', True)
tryset(ee, 'bokeh_max_size', 60)
for vt in ('Khronos PBR Neutral', 'AgX', 'Standard'):
    if tryset(SC.view_settings, 'view_transform', vt): print('view transform:', vt); break
tryset(SC.view_settings, 'look', 'None')

# ------------------------------------------------------------------ cores
def s2l(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexs(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def col(c):
    if isinstance(c, str): return tuple(s2l(x) for x in hexs(c))
    return tuple(c)

# ------------------------------------------------------------------ desenho 2D (numpy) p/ rostos e texturas
class Canvas:
    def __init__(self, W, H, s=1.0):
        self.W, self.H, self.s = W, H, s
        self.P = np.zeros((H, W, 3), np.float32); self.A = np.zeros((H, W), np.float32)
    def _sub(self, x0, y0, x1, y1):
        s = self.s
        i0 = max(0, int(math.floor(y0 * s)) - 2); i1 = min(self.H, int(math.ceil(y1 * s)) + 2)
        j0 = max(0, int(math.floor(x0 * s)) - 2); j1 = min(self.W, int(math.ceil(x1 * s)) + 2)
        if i1 <= i0 or j1 <= j0: return None
        X, Y = np.meshgrid((np.arange(j0, j1) + 0.5) / s, (np.arange(i0, i1) + 0.5) / s)
        return slice(i0, i1), slice(j0, j1), X.astype(np.float32), Y.astype(np.float32)
    def paint(self, si, sj, cov, rgb, alpha=1.0):
        a = (cov * alpha).astype(np.float32)
        c = np.array(rgb, np.float32)
        self.P[si, sj] = self.P[si, sj] * (1 - a[..., None]) + c * a[..., None]
        self.A[si, sj] = self.A[si, sj] * (1 - a) + a
    def _segdist(self, X, Y, pts, closed):
        d = np.full(X.shape, 1e9, np.float32); n = len(pts)
        m = n if closed else n - 1
        if n == 1: return np.sqrt((X - pts[0][0]) ** 2 + (Y - pts[0][1]) ** 2)
        for k in range(m):
            ax, ay = pts[k]; bx, by = pts[(k + 1) % n]
            dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
            t = np.zeros_like(X) if L < 1e-12 else np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
            ex = X - ax - t * dx; ey = Y - ay - t * dy
            d = np.minimum(d, np.sqrt(ex * ex + ey * ey))
        return d
    def fill(self, pts, rgb, alpha=1.0):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        sub = self._sub(min(xs), min(ys), max(xs), max(ys))
        if not sub: return
        si, sj, X, Y = sub
        inside = np.zeros(X.shape, bool); n = len(pts)
        for k in range(n):
            x1, y1 = pts[k]; x2, y2 = pts[(k + 1) % n]
            if y1 == y2: continue
            cond = (y1 > Y) != (y2 > Y)
            xint = (x2 - x1) * (Y - y1) / (y2 - y1) + x1
            inside ^= cond & (X < xint)
        d = self._segdist(X, Y, pts, True)
        cov = np.clip(0.5 + np.where(inside, d, -d) * self.s, 0, 1)
        self.paint(si, sj, cov, rgb, alpha)
    def stroke(self, pts, w, rgb, alpha=1.0):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        sub = self._sub(min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w)
        if not sub: return
        si, sj, X, Y = sub
        d = self._segdist(X, Y, pts, False)
        self.paint(si, sj, np.clip(0.5 + (w / 2 - d) * self.s, 0, 1), rgb, alpha)
    def radial(self, cx, cy, r, rgb, a):
        sub = self._sub(cx - r, cy - r, cx + r, cy + r)
        if not sub: return
        si, sj, X, Y = sub
        d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        self.paint(si, sj, np.clip(0.5 + (r - d) * self.s, 0, 1) * np.clip(1 - d / r, 0, 1), rgb, a)
    def rect(self, x, y, w, h, rgb, alpha=1.0):
        s = self.s
        i0, i1 = max(0, int(round(y * s))), min(self.H, int(round((y + h) * s)))
        j0, j1 = max(0, int(round(x * s))), min(self.W, int(round((x + w) * s)))
        if i1 > i0 and j1 > j0:
            self.paint(slice(i0, i1), slice(j0, j1), np.ones((i1 - i0, j1 - j0), np.float32), rgb, alpha)
    def rgba(self):
        A = self.A[..., None]
        C = np.where(A > 1e-6, self.P / np.maximum(A, 1e-6), 0)
        return np.concatenate([C, A], axis=2)

def ell(cx, cy, rx, ry, a0=0.0, a1=2 * PI, n=56):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]
def quad(p0, c, p1, n=28):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in np.linspace(0, 1, n)]
def cubic(p0, c1, c2, p1, n=28):
    return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * p1[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * p1[1]) for t in np.linspace(0, 1, n)]

def to_image(name, rgba, repeat=True):
    H, W = rgba.shape[:2]
    img = bpy.data.images.new(name, W, H, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).astype(np.float32).ravel())
    img.update(); img.pack()
    return img

INKC = hexs('#241726'); WHITE = (1.0, 1.0, 1.0); PINK = hexs('#e05a62')
FACES = ['smile', 'grin', 'laugh', 'shock', 'proud', 'neutral', 'cheer', 'talk', 'angry', 'smug', 'sad']
def draw_face(cv, expr, mustache, blink, mouth, soot):
    if soot:
        for x, y, r, a in [[150, 300, 70, 0.55], [350, 250, 60, 0.5], [250, 420, 55, 0.45], [200, 150, 50, 0.4], [380, 380, 45, 0.5], [110, 220, 40, 0.45]]:
            cv.radial(x, y, r, (30 / 255, 24 / 255, 28 / 255), a)
    lw = 17
    shut = blink >= 1 or expr in ('laugh', 'cheer')
    def eye(x, y, rx, ry):
        if shut: cv.stroke(quad((x - rx - 4, y + 6), (x, y - ry), (x + rx + 4, y + 6)), lw, INKC); return
        ryy = ry * 0.45 if blink > 0 else ry
        cv.fill(ell(x, y, rx, ryy), INKC)
        cv.fill(ell(x + rx * 0.3, y - ryy * 0.35, rx * 0.34, rx * 0.34), WHITE)
    big = expr == 'shock'; ey = 232
    if expr == 'smug':
        for x in (190, 322):
            cv.fill(ell(x, ey + 8, 24, 20, 0, PI), INKC); cv.stroke([(x - 32, ey + 4), (x + 30, ey + 2)], lw, INKC)
    elif expr == 'angry':
        eye(190, ey + 6, 24, 24); eye(322, ey + 6, 24, 24)
    elif expr == 'proud':
        for x in (190, 322):
            cv.fill(ell(x, ey + 8, 24, 22, 0, PI), INKC); cv.stroke([(x - 30, ey + 2), (x + 30, ey + 2)], lw, INKC)
    else:
        eye(190, ey, 32 if big else 24, 46 if big else 34); eye(322, ey, 32 if big else 24, 46 if big else 34)
    def bro(x1, y1, x2, y2, w=20): cv.stroke([(x1, y1), (x2, y2)], w, INKC)
    if big: bro(152, 138, 222, 124); bro(290, 124, 360, 138)
    elif expr == 'angry': bro(146, 150, 230, 196, 26); bro(282, 196, 366, 150, 26)
    elif expr == 'smug': bro(156, 176, 222, 172); bro(290, 150, 358, 140)
    elif expr == 'sad': bro(156, 176, 224, 148); bro(288, 148, 356, 176)
    elif expr == 'proud': bro(156, 182, 222, 174); bro(290, 164, 358, 152)
    elif expr in ('laugh', 'cheer'): bro(156, 162, 222, 150); bro(290, 150, 356, 162)
    else: bro(156, 172, 222, 166); bro(290, 166, 356, 172)
    lw = 16; my = 352
    op = mouth if expr in ('talk', 'angry', 'sad', 'smug') else 0
    if expr == 'shock': cv.fill(ell(256, my + 12, 30, 44), INKC)
    elif expr in ('laugh', 'cheer'):
        cv.fill(quad((188, my - 16), (256, my + 118), (324, my - 16)), INKC)
        cv.fill(ell(256, my + 44, 32, 18), PINK)
    elif expr == 'angry' and op > 0:
        cv.fill([(190, my - 14), (322, my - 14), (300, my + 30 + 60 * op), (212, my + 30 + 60 * op)], INKC)
        cv.fill([(204, my - 8), (308, my - 8), (308, my + 8), (204, my + 8)], WHITE)
        cv.fill(ell(256, my + 22 + 48 * op, 34, 12), PINK)
    elif expr == 'angry': cv.stroke(quad((206, my + 16), (256, my - 22), (306, my + 16)), lw, INKC)
    elif op > 0:
        cv.fill(ell(256, my + 6, 34, 10 + 30 * op), INKC); cv.fill(ell(256, my + 10 + 12 * op, 20, 6 + 10 * op), PINK)
    elif expr == 'proud': cv.stroke(quad((212, my + 2), (270, my + 34), (316, my - 18)), lw, INKC)
    elif expr == 'smug': cv.stroke(quad((206, my + 4), (270, my + 20), (318, my - 22)), lw, INKC)
    elif expr == 'sad': cv.stroke(quad((214, my + 18), (256, my - 14), (298, my + 18)), lw, INKC)
    elif expr == 'neutral': cv.stroke([(226, my + 6), (288, my + 6)], lw, INKC)
    else: cv.stroke(quad((200, my - 10), (256, my + 64 if expr == 'grin' else my + 44), (312, my - 10)), lw, INKC)
    if mustache:
        pts = cubic((256, my - 42), (224, my - 66), (180, my - 50), (160, my - 16))
        pts += cubic((160, my - 16), (192, my - 26), (226, my - 22), (256, my - 30))[1:]
        pts += cubic((256, my - 30), (286, my - 22), (320, my - 26), (352, my - 16))[1:]
        pts += cubic((352, my - 16), (332, my - 50), (288, my - 66), (256, my - 42))[1:]
        cv.fill(pts, INKC)

CELL = 320; COLS = 12; ROWS = 11
def face_atlas(mustache, soot):
    t0 = time.time()
    atlas = np.zeros((ROWS * CELL, COLS * CELL, 4), np.float32)  # linha 0 = embaixo (ordem do Blender)
    for fi, ex in enumerate(FACES):
        for bi, bl in enumerate((0, 0.5, 1)):
            for mi in range(4):
                k = (fi * 3 + bi) * 4 + mi
                cv = Canvas(CELL, CELL, CELL / 512)
                draw_face(cv, ex, mustache, bl, mi / 3, soot)
                r, c = k // COLS, k % COLS
                atlas[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = cv.rgba()[::-1]
    img = bpy.data.images.new('rostos_%d%d' % (mustache, soot), COLS * CELL, ROWS * CELL, alpha=True)
    img.pixels.foreach_set(atlas.ravel()); img.update(); img.pack()
    print('atlas de rostos', mustache, soot, '%.1fs' % (time.time() - t0))
    return img
def face_cell(expr, blink, mouth):
    fi = FACES.index(expr); bi = 0 if blink <= 0 else (1 if blink < 1 else 2)
    mi = int(jround((mouth or 0) * 3)); mi = max(0, min(3, mi))
    k = (fi * 3 + bi) * 4 + mi
    return (k % COLS) / COLS, (k // COLS) / ROWS

# ------------------------------------------------------------------ materiais
MATS = {}
def _newmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')
def _bsdf(nt, rough=0.6):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    for nm, v in (('Specular IOR Level', 0.3),):
        if nm in b.inputs: b.inputs[nm].default_value = v
    return b
def toon(c, rough=0.6):
    key = 'toon' + str(c) + str(rough)
    if key in MATS: return MATS[key]
    m, nt, out = _newmat(key)
    b = _bsdf(nt, rough); b.inputs['Base Color'].default_value = (*col(c), 1)
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (*col(c), 1)
    MATS[key] = m; return m
def tex_mat(name, img, rep=(1, 1)):
    m, nt, out = _newmat(name)
    b = _bsdf(nt)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = img; it.extension = 'REPEAT'
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], it.inputs['Vector'])
    nt.links.new(it.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m
def _emis_val(c):
    c = col(c); s = max(1.0, max(c)); return (*(x / s for x in c), 1), s
def basic(key, c):
    if key in MATS: return MATS[key]
    m, nt, out = _newmat(key)
    e = nt.nodes.new('ShaderNodeEmission'); e.name = 'E'
    e.inputs['Color'].default_value, e.inputs['Strength'].default_value = _emis_val(c)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    MATS[key] = m; return m
def set_basic(m, c):
    e = m.node_tree.nodes['E']; e.inputs['Color'].default_value, e.inputs['Strength'].default_value = _emis_val(c)
def blended(m):
    for a, v in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try: setattr(m, a, v)
        except Exception: pass
def additive(key, c, opacity):
    m, nt, out = _newmat(key)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*col(c), 1); e.inputs['Strength'].default_value = opacity * 3
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs['Surface'])
    blended(m); return m
def image_basic(key, img):
    m, nt, out = _newmat(key)
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = img
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(it.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m
def face_mat(key, atlas):
    m, nt, out = _newmat(key)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'MAP'
    mp.inputs['Scale'].default_value = (1 / COLS, 1 / ROWS, 1)
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = atlas; it.extension = 'CLIP'; it.interpolation = 'Cubic'
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    L = nt.links.new
    L(tc.outputs['UV'], mp.inputs['Vector']); L(mp.outputs[0], it.inputs['Vector'])
    L(it.outputs['Color'], e.inputs['Color']); L(it.outputs['Alpha'], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    blended(m); return m
OUTLINE = basic('contorno', '#1c1220')
OUTLINE.use_backface_culling = True

# ------------------------------------------------------------------ geometrias (convenção do three: Y pra cima)
class Geo:
    def __init__(self, key, verts, faces, uvs, midx, closed=False):
        self.key, self.verts, self.faces, self.uvs, self.midx, self.closed = key, verts, faces, uvs, midx, closed
        self.size = max(max(v[i] for v in verts) - min(v[i] for v in verts) for i in range(3)) if verts else 1
    def xf(self, M, tag):
        vs = [tuple(M @ Vector(v)) for v in self.verts]
        return Geo(self.key + tag, vs, self.faces, self.uvs, self.midx, self.closed)
    def translate(self, x, y, z): return self.xf(Matrix.Translation((x, y, z)), '|t%.4f,%.4f,%.4f' % (x, y, z))
    def rotX(self, a): return self.xf(Matrix.Rotation(a, 4, 'X'), '|rx%.4f' % a)
    def scale(self, x, y, z): return self.xf(Matrix.Diagonal((x, y, z, 1)), '|s%.4f,%.4f,%.4f' % (x, y, z))
GEO = {}
def memo(fn):
    def w(*a):
        k = (fn.__name__,) + a
        if k not in GEO: GEO[k] = fn(*a)
        return GEO[k]
    return w
def _grid_faces(rows, cols, idx, uvgrid):
    faces, uvs = [], []
    for y in range(rows):
        for x in range(cols):
            a, b, c, d = idx[y][x + 1], idx[y][x], idx[y + 1][x], idx[y + 1][x + 1]
            faces.append((a, b, c, d)); uvs.append([uvgrid[y][x + 1], uvgrid[y][x], uvgrid[y + 1][x], uvgrid[y + 1][x + 1]])
    return faces, uvs
@memo
def sphere(r, ws=32, hs=16, ps=0.0, pl=2 * PI, ts=0.0, tl=PI):
    verts, idx, uvg = [], [], []
    for iy in range(hs + 1):
        v = iy / hs; row, urow = [], []
        for ix in range(ws + 1):
            u = ix / ws
            verts.append((-r * math.cos(ps + u * pl) * math.sin(ts + v * tl), r * math.cos(ts + v * tl), r * math.sin(ps + u * pl) * math.sin(ts + v * tl)))
            row.append(len(verts) - 1); urow.append((u, 1 - v))
        idx.append(row); uvg.append(urow)
    faces, uvs = _grid_faces(hs, ws, idx, uvg)
    return Geo('sph%s' % ((r, ws, hs, ps, pl, ts, tl),), verts, faces, uvs, [0] * len(faces), closed=(pl >= 2 * PI - 1e-6 and tl >= PI - 1e-6))
@memo
def cyl(rt, rb, h, rs=16, hs=1, openE=False, ts=0.0, tl=2 * PI):
    verts, idx, uvg = [], [], []
    for y in range(hs + 1):
        v = y / hs; rad = v * (rb - rt) + rt; row, urow = [], []
        for x in range(rs + 1):
            u = x / rs; th = u * tl + ts
            verts.append((rad * math.sin(th), -v * h + h / 2, rad * math.cos(th))); row.append(len(verts) - 1); urow.append((u, 1 - v))
        idx.append(row); uvg.append(urow)
    faces, uvs = [], []
    for x in range(rs):
        for y in range(hs):
            a, b, c, d = idx[y][x], idx[y + 1][x], idx[y + 1][x + 1], idx[y][x + 1]
            faces.append((a, b, c, d)); uvs.append([uvg[y][x], uvg[y + 1][x], uvg[y + 1][x + 1], uvg[y][x + 1]])
    if not openE:
        for top in (True, False):
            rad = rt if top else rb
            if rad <= 0: continue
            yy = h / 2 if top else -h / 2
            ring = []
            for x in range(rs + 1):
                th = x / rs * tl + ts; verts.append((rad * math.sin(th), yy, rad * math.cos(th))); ring.append(len(verts) - 1)
            verts.append((0, yy, 0)); c = len(verts) - 1
            for x in range(rs):
                faces.append((ring[x], ring[x + 1], c) if top else (ring[x + 1], ring[x], c)); uvs.append([(0, 0), (1, 0), (0.5, 1)])
    return Geo('cyl%s' % ((rt, rb, h, rs, hs, openE, ts, tl),), verts, faces, uvs, [0] * len(faces), closed=not openE)
def cone(r, h, rs=16, hs=1, openE=False, ts=0.0, tl=2 * PI): return cyl(0, r, h, rs, hs, openE, ts, tl)
@memo
def lathe(pts, segs=12, ps=0.0, pl=2 * PI):
    n = len(pts); verts, faces, uvs = [], [], []
    for i in range(segs + 1):
        phi = ps + i / segs * pl
        for (px, py) in pts: verts.append((px * math.sin(phi), py, px * math.cos(phi)))
    for i in range(segs):
        for j in range(n - 1):
            base = j + i * n; a, b, c, d = base, base + n, base + n + 1, base + 1
            faces.append((a, b, c, d)); uvs.append([(i / segs, j / (n - 1)), ((i + 1) / segs, j / (n - 1)), ((i + 1) / segs, (j + 1) / (n - 1)), (i / segs, (j + 1) / (n - 1))])
    return Geo('lat%s' % ((pts, segs, ps, pl),), verts, faces, uvs, [0] * len(faces), closed=True)
@memo
def capsule(r, ln, cs=4, rs=10):
    pts = []
    for i in range(cs + 1):
        a = -PI / 2 + i / cs * PI / 2; pts.append((r * math.cos(a), -ln / 2 + r * math.sin(a)))
    for i in range(cs + 1):
        a = i / cs * PI / 2; pts.append((r * math.cos(a), ln / 2 + r * math.sin(a)))
    pts[0] = (0.0, pts[0][1]); pts[-1] = (0.0, pts[-1][1])
    return lathe(tuple(pts), rs)
@memo
def torus(R, tube, rseg=12, tseg=48, arc=2 * PI):
    verts, faces, uvs = [], [], []
    for j in range(rseg + 1):
        for i in range(tseg + 1):
            u = i / tseg * arc; v = j / rseg * 2 * PI
            verts.append(((R + tube * math.cos(v)) * math.cos(u), (R + tube * math.cos(v)) * math.sin(u), tube * math.sin(v)))
    for j in range(1, rseg + 1):
        for i in range(1, tseg + 1):
            a = (tseg + 1) * j + i - 1; b = (tseg + 1) * (j - 1) + i - 1; c = (tseg + 1) * (j - 1) + i; d = (tseg + 1) * j + i
            faces.append((a, b, c, d)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    return Geo('tor%s' % ((R, tube, rseg, tseg, arc),), verts, faces, uvs, [0] * len(faces), closed=True)
@memo
def plane(w, h):
    verts = [(-w / 2, h / 2, 0), (w / 2, h / 2, 0), (-w / 2, -h / 2, 0), (w / 2, -h / 2, 0)]
    return Geo('pl%s' % ((w, h),), verts, [(0, 2, 3, 1)], [[(0, 1), (0, 0), (1, 0), (1, 1)]], [0])
@memo
def box(w, h, d):
    hx, hy, hz = w / 2, h / 2, d / 2
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    spec = [(X, -Z, Y), (-X, Z, Y), (Y, X, -Z), (-Y, X, Z), (Z, X, Y), (-Z, -X, Y)]
    verts, vid, faces, uvs, midx = [], {}, [], [], []
    def vtx(p):
        k = (round(p.x, 6), round(p.y, 6), round(p.z, 6))
        if k not in vid: vid[k] = len(verts); verts.append(k)
        return vid[k]
    half = Vector((hx, hy, hz))
    for mi, (n, U, Vv) in enumerate(spec):
        sz = lambda a: abs(a.x) * hx + abs(a.y) * hy + abs(a.z) * hz
        cn, cu, cv = n * sz(n), U * sz(U), Vv * sz(Vv)
        q = [vtx(cn - cu - cv), vtx(cn + cu - cv), vtx(cn + cu + cv), vtx(cn - cu + cv)]
        faces.append(tuple(q)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)]); midx.append(mi)
    return Geo('box%s' % ((w, h, d),), verts, faces, uvs, midx, closed=True)
@memo
def extrude_tri(shape, depth):
    pts = list(shape)
    verts = [(x, y, 0) for x, y in pts] + [(x, y, depth) for x, y in pts]
    n = len(pts); faces, uvs, midx = [], [], []
    faces.append(tuple(range(n - 1, -1, -1))); uvs.append([(pts[i][0], pts[i][1]) for i in range(n - 1, -1, -1)]); midx.append(0)
    faces.append(tuple(range(n, 2 * n))); uvs.append([(x, y) for x, y in pts]); midx.append(0)
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i)); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)]); midx.append(1)
    return Geo('ext%s' % ((shape, depth),), verts, faces, uvs, midx, closed=True)
@memo
def tri(a, b, c):
    return Geo('tri%s' % ((a, b, c),), [a, b, c], [(0, 1, 2)], [[(0, 0), (1, 0), (0, 1)]], [0])

MESHES = {}
def mesh_data(geo, mats, outline):
    key = (geo.key, tuple(m.name for m in mats), outline)
    if key in MESHES: return MESHES[key]
    me = bpy.data.meshes.new('m%d' % len(MESHES))
    me.from_pydata(geo.verts, [], geo.faces)
    uvl = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.material_index = min(geo.midx[p.index], len(mats) - 1)
        for k, li in enumerate(p.loop_indices): uvl.data[li].uv = geo.uvs[p.index][k]
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    try: bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
    except Exception: pass
    if geo.closed: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if outline: me.materials.append(OUTLINE)
    try:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(48))
    except Exception:
        for p in me.polygons: p.use_smooth = True
    MESHES[key] = me; return me

# ------------------------------------------------------------------ nós (igual ao Object3D do three)
class N:
    __slots__ = ('ob', 'pos', 'rot', 'scl', 'visible', 'parent', 'children', 'name', 'geo', 'noink', 'tags')
    def __init__(self, ob, name):
        self.ob = ob; ob.rotation_mode = 'ZYX'
        self.pos = V(0, 0, 0); self.rot = V(0, 0, 0); self.scl = V(1, 1, 1)
        self.visible = True; self.parent = None; self.children = []; self.name = name; self.geo = None; self.noink = True; self.tags = {}
    def add(self, *ks):
        for k in ks:
            if k.parent is not None and k in k.parent.children: k.parent.children.remove(k)
            k.parent = self; self.children.append(k); k.ob.parent = self.ob
        return self
    def find(self, name):
        if self.name == name: return self
        for c in self.children:
            r = c.find(name)
            if r: return r
        return None
def group(name='g'):
    ob = bpy.data.objects.new(name, None); COLL.objects.link(ob); ob.empty_display_size = 0.05
    return N(ob, name)
def mesh(geo, mats, pos=(0, 0, 0), cast=False, noink=False, name='m'):
    if not isinstance(mats, (list, tuple)): mats = [mats]
    me = mesh_data(geo, list(mats), not noink)
    ob = bpy.data.objects.new(name, me); COLL.objects.link(ob)
    n = N(ob, name); n.pos = V(*pos); n.geo = geo; n.noink = noink
    try: ob.visible_shadow = cast
    except Exception: pass
    if not noink:
        md = ob.modifiers.new('contorno', 'SOLIDIFY')
        md.thickness = max(0.0035, min(0.045, 0.011 * geo.size))
        md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False; md.material_offset = 32
        try: md.use_even_offset = True
        except Exception: pass
    return n
def set_mats(n, mats):
    if not isinstance(mats, (list, tuple)): mats = [mats]
    n.ob.data = mesh_data(n.geo, list(mats), not n.noink)
def sync(n, vis=True):
    v = vis and n.visible
    ob = n.ob
    if ob.hide_render == v: ob.hide_render = not v
    if v:
        ob.location = n.pos; ob.rotation_euler = n.rot; ob.scale = n.scl
    for c in n.children: sync(c, v)

ROOT = group('ROOT'); ROOT.rot = V(PI / 2, 0, 0)
def look_rot(pos, target, up=V(0, 1, 0)):
    z = (pos - target).normalized(); x = up.cross(z)
    if x.length < 1e-6: x = V(1, 0, 0)
    x.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()

# ------------------------------------------------------------------ personagens
LIMB = '#241726'
BEAN = lathe(tuple((x, y) for x, y in [[0.0, 0.0], [0.13, 0.015], [0.2, 0.08], [0.225, 0.2], [0.22, 0.34], [0.2, 0.46], [0.165, 0.56], [0.1, 0.62], [0.0, 0.645]]), 40).scale(1, 1, 0.82)
DRESS = lathe(tuple((x, y) for x, y in [[0.0, 0.0], [0.33, 0.01], [0.3, 0.2], [0.24, 0.4], [0.19, 0.56], [0.12, 0.64], [0.0, 0.66]]), 40)
def seg(ln, r): return capsule(r, ln, 4, 10).translate(0, -ln / 2, 0)
GH = dict(head=sphere(0.3, 40, 28), upperArm=seg(0.22, 0.026), lowerArm=seg(0.22, 0.026), thigh=seg(0.27, 0.03), shin=seg(0.27, 0.03),
          hand=sphere(0.058, 16, 12), shoe=sphere(0.085, 18, 12), face=plane(0.52, 0.52))
ATLAS = {}
def atlas_for(mustache, soot):
    k = (bool(mustache), bool(soot))
    if k not in ATLAS: ATLAS[k] = face_atlas(*k)
    return ATLAS[k]
PACKTEX = {}
def pack_mat(c):
    if c in PACKTEX: return PACKTEX[c]
    cv = Canvas(256, 256, 1); cv.rect(0, 0, 256, 256, hexs(c))
    cv.stroke(ell(128, 128, 70, 70), 14, WHITE)
    for seg_ in ([(104, 88), (104, 168)], [(90, 88), (90, 118)], [(118, 88), (118, 118)], [(90, 118), (118, 118)], [(156, 130), (156, 168)]):
        cv.stroke(seg_, 14, WHITE)
    cv.stroke(ell(156, 108, 14, 22), 14, WHITE)
    PACKTEX[c] = tex_mat('bag' + c, to_image('bag' + c, cv.rgba()))
    return PACKTEX[c]

class Limb:
    def __init__(self, parent, ga, gb, la, lb, mat):
        self.root, self.mid, self.tip = group('ombro'), group('cotovelo'), group('ponta')
        self.root.add(mesh(ga, mat, cast=True)); self.mid.pos.y = -la; self.root.add(self.mid)
        self.mid.add(mesh(gb, mat, cast=True)); self.tip.pos.y = -lb; self.mid.add(self.tip)
        parent.add(self.root)

NCHAR = [0]
class Char:
    def __init__(self, look):
        self.look = look
        NCHAR[0] += 1
        self.root, self.hips, self.body, self.head, self.hat = group('boneco'), group('quadril'), group('corpo'), group('cabeca'), group('chapeu')
        self.hold, self.holdL, self.helmet = group('mao'), group('maoE'), group('capacete')
        skin = look.get('skin', '#ffe0bf')
        def add(n, parent): parent.add(n); return n
        def M(g, m, **kw): return mesh(g, m, cast=True, **kw)
        add(M(DRESS if (look.get('skirt') or look.get('robe')) else BEAN, toon(look['shirt'])), self.body)
        if look.get('belly'): b = look['belly']; self.body.scl = V(1 + b, 1, 1 + b)
        if look.get('robe'):
            belt = add(M(torus(0.235, 0.028, 8, 32), toon('#f4efe4')), self.body)
            belt.rot = V(PI / 2, 0, 0); belt.pos = V(0, 0.3, 0); belt.scl = V(1, 0.9, 1)
            for s in (-1, 1):
                lap = add(M(box(0.05, 0.32, 0.03), toon('#f4efe4')), self.body); lap.pos = V(0.06 * s, 0.5, 0.16); lap.rot = V(-0.3, 0, -0.45 * s)
        if look.get('backpack'):
            bp = group('bag'); c = look['backpack']
            mats = [toon(c)] * 5 + [pack_mat(c)]
            bx = M(box(0.5, 0.5, 0.38), mats); bx.rot = V(0, PI, 0); bp.add(bx)
            lid = add(M(box(0.52, 0.04, 0.4), toon('#2a2730')), bp); lid.pos.y = 0.2
            for s in (-1, 1):
                st = add(M(box(0.05, 0.42, 0.03), toon('#2a2730')), bp); st.pos = V(0.13 * s, 0.02, 0.2)
            bp.pos = V(0, 0.36, -0.36); self.body.add(bp)
        self.body.pos.y = 0.6; self.hips.add(self.body)
        hd = add(M(GH['head'], toon(skin)), self.head); hd.scl = V(1, 0.95, 0.94)
        self.faceMat = face_mat('rosto%d' % NCHAR[0], atlas_for(look.get('mustache'), look.get('soot')))
        face = mesh(GH['face'], self.faceMat, pos=(0, -0.015, 0.288), noink=True, name='rosto'); self.head.add(face)
        face.ob.visible_shadow = False
        hair = look.get('hair', '#3a2418')
        def cap(c, theta, tilt=-0.2):
            m = add(M(sphere(0.31, 40, 20, 0.0, 2 * PI, 0.0, theta), toon(c)), self.head); m.pos.y = 0.04; m.rot.x = tilt; return m
        hat = look.get('hat')
        if hat and hat != 'none' and hat != 'cap': cap(hair, PI * 0.42, -0.28)
        # (o motoboy só usa "hair")
        cap(hair, PI * 0.4, -0.22)
        fr = add(M(sphere(0.11, 14, 10), toon(hair)), self.head); fr.pos = V(0.1, 0.22, 0.2); fr.scl = V(1.6, 0.55, 0.8)
        self.head.add(self.hat)
        if look.get('spiky'):
            for i in range(9):
                a = i / 9 * PI * 2
                sp = add(M(cone(0.06, 0.26, 6), toon(look.get('hair', '#2a2018'))), self.head)
                sp.pos = V(math.cos(a) * 0.17, 0.3, math.sin(a) * 0.17 - 0.03); sp.rot = V(math.sin(a) * 0.7, 0, -math.cos(a) * 0.7)
        if look.get('helmet'):
            H = self.helmet; hc = look['helmet']
            add(M(sphere(0.355, 40, 24, PI / 2 + 0.95, PI * 2 - 1.9, 0.0, PI * 0.72), toon(hc, 0.35)), H)
            tp = add(M(sphere(0.357, 40, 16, 0.0, 2 * PI, 0.0, PI * 0.3), toon(hc, 0.35)), H); tp.rot.x = 0.15
            vi = add(M(sphere(0.372, 32, 12, PI / 2 - 0.98, 1.96, 0.16 * PI, 0.2 * PI), toon(look.get('visor', '#2b3446'), 0.15), noink=True), H); vi.rot.x = -0.05
            H.pos.y = 0.04; self.head.add(H)
        self.head.pos.y = 0.6 + 0.62 + 0.24; self.hips.add(self.head)
        lm = toon(LIMB)
        self.armL = Limb(self.hips, GH['upperArm'], GH['lowerArm'], 0.22, 0.22, lm)
        self.armR = Limb(self.hips, GH['upperArm'], GH['lowerArm'], 0.22, 0.22, lm)
        for a, s in ((self.armL, -1), (self.armR, 1)):
            a.root.pos = V(0.19 * s, 1.1, 0)
            hn = add(M(GH['hand'], toon(skin)), a.tip); hn.pos.y = -0.02
        self.hold.pos.y = -0.04; self.armR.tip.add(self.hold)
        self.holdL.pos.y = -0.04; self.armL.tip.add(self.holdL)
        self.legL = Limb(self.hips, GH['thigh'], GH['shin'], 0.27, 0.27, lm)
        self.legR = Limb(self.hips, GH['thigh'], GH['shin'], 0.27, 0.27, lm)
        for l, s in ((self.legL, -1), (self.legR, 1)):
            l.root.pos = V(0.085 * s, 0.62, 0)
            sh = add(M(GH['shoe'], toon('#1d1820')), l.tip); sh.pos = V(0, -0.03, 0.05); sh.scl = V(1, 0.6, 1.55)
        self.root.add(self.hips)
        sc = look.get('scale', 1); self.root.scl = V(sc, sc, sc)

    def pose(self, t=0, walk=None, stride=1, armL=None, armR=None, fwdL=None, fwdR=None, elbowL=None, elbowR=None, lean=0, hop=0,
             squash=0, tilt=0, nod=0, face='smile', blink=0, mouth=0, sit=0, legSpread=0, turn=0, helmetInHand=False):
        w, st = walk, stride
        ph = 0 if w is None else w * PI * 2
        swing = 0 if w is None else math.sin(ph) * 0.5 * st
        def knee(s): return 0.04 if w is None else max(0, math.sin(ph + s * PI / 2 + PI / 2)) * 0.75 * st + 0.05
        lL, lR = self.legL, self.legR
        lL.root.rot.x = -swing; lL.mid.rot.x = knee(-1)
        lR.root.rot.x = swing; lR.mid.rot.x = knee(1)
        if sit > 0:
            lL.root.rot.x -= 1.5 * sit; lR.root.rot.x -= 1.5 * sit; lL.mid.rot.x += 1.55 * sit; lR.mid.rot.x += 1.55 * sit
        lL.root.rot.z = -legSpread; lR.root.rot.z = legSpread
        bob = math.sin(t * 2.4) * 0.006 if w is None else abs(math.cos(ph)) * 0.05 * st
        self.hips.pos.y = bob + hop
        self.hips.rot.z = math.sin(t * 1.3) * 0.015 if w is None else math.sin(ph) * 0.06 * st
        self.hips.rot.y = 0 if w is None else math.sin(ph) * 0.08 * st
        if hop > 0.001:
            lL.root.rot.x -= 0.4; lR.root.rot.x -= 0.4; lL.mid.rot.x += 0.8; lR.mid.rot.x += 0.8
        br = 1 + math.sin(t * 2.4) * 0.012
        self.body.scl = V(1 + squash * 0.5, br * (1 - squash), 1 + squash * 0.5)
        self.hips.rot.x = -lean
        aw = swing * 0.9
        self.armL.root.rot = V(-(fwdL or 0) + aw, 0, -(0.18 if armL is None else armL))
        self.armR.root.rot = V(-(fwdR or 0) - aw, 0, 0.18 if armR is None else armR)
        self.armL.mid.rot.x = -(0.25 if elbowL is None else elbowL) - (0 if w is None else max(0, -math.sin(ph)) * 0.4)
        self.armR.mid.rot.x = -(0.25 if elbowR is None else elbowR) - (0 if w is None else max(0, math.sin(ph)) * 0.4)
        self.head.rot.z = tilt + math.sin(t * 1.7 + 1) * 0.02
        self.head.rot.y = turn
        self.head.rot.x = nod + (0 if w is None else math.cos(ph * 2) * 0.03)
        u, v = face_cell(face, blink, jround(mouth * 3) / 3)
        self.faceMat.node_tree.nodes['MAP'].inputs['Location'].default_value = (u, v, 0)
        if self.look.get('helmet'):
            if helmetInHand and self.helmet.parent is not self.holdL:
                self.holdL.add(self.helmet); self.helmet.pos = V(0, -0.3, 0.08); self.helmet.rot = V(0.3, 0, 0.2)
            if not helmetInHand and self.helmet.parent is not self.head:
                self.head.add(self.helmet); self.helmet.pos = V(0, 0.04, 0); self.helmet.rot = V(0, 0, 0)

# ------------------------------------------------------------------ props
def addm(g, geo, mat, p, r=(0, 0, 0), noink=False):
    m = mesh(geo, mat, pos=p, cast=True, noink=noink); m.rot = V(*r); g.add(m); return m
def moto(c):
    g = group('moto')
    dark, grey, chrome = toon('#1d1a22'), toon('#6b6f78', 0.4), toon('#b9bec8', 0.2)
    for z in (0.72, -0.68):
        w = group('wf' if z > 0 else 'wr')
        w.add(mesh(torus(0.27, 0.075, 10, 28), dark, cast=True))
        rim = mesh(cyl(0.2, 0.2, 0.05, 20), chrome); rim.rot.x = PI / 2; w.add(rim)
        hub = mesh(cyl(0.06, 0.06, 0.14, 12), grey); hub.rot.x = PI / 2; w.add(hub)
        w.rot.y = PI / 2; w.pos = V(0, 0.33, z); g.add(w)
    addm(g, box(0.3, 0.32, 0.46), grey, (0, 0.5, 0.02))
    tk = addm(g, capsule(0.16, 0.3, 6, 16), toon(c, 0.3), (0, 0.86, 0.24), (PI / 2 + 0.15, 0, 0)); tk.scl = V(1.15, 1, 0.9)
    addm(g, box(0.28, 0.1, 0.62), dark, (0, 0.86, -0.27), (0.06, 0, 0))
    addm(g, box(0.2, 0.08, 0.42), toon(c, 0.3), (0, 0.78, -0.62), (0.2, 0, 0))
    addm(g, box(0.36, 0.42, 0.18), toon(c, 0.3), (0, 1.0, 0.6), (-0.35, 0, 0))
    addm(g, cyl(0.035, 0.035, 0.78, 8), grey, (0, 0.68, 0.66), (-0.32, 0, 0))
    addm(g, cyl(0.022, 0.022, 0.72, 8), dark, (0, 1.17, 0.5), (0, 0, PI / 2))
    addm(g, cyl(0.045, 0.06, 0.55, 10), chrome, (0.2, 0.42, -0.38), (PI / 2 - 0.2, 0, 0))
    addm(g, box(0.06, 0.32, 0.2), toon(c, 0.3), (0, 0.6, 0.72), (-0.3, 0, 0))
    for s in (-1, 1): addm(g, sphere(0.04, 8, 6), chrome, (0.3 * s, 1.32, 0.46))
    hd = mesh(sphere(0.085, 14, 10), basic('farol', (1.6, 1.5, 1.2)), pos=(0, 1.0, 0.71), noink=True, name='head'); g.add(hd)
    tl = mesh(box(0.12, 0.05, 0.04), basic('lanterna', (1.8, 0.15, 0.1)), pos=(0, 0.84, -0.84), noink=True); g.add(tl)
    bm = mesh(cone(1.5, 7, 20, 1, True).translate(0, -3.5, 0).rotX(-PI / 2), BEAM, pos=(0, 1.0, 0.75), noink=True, name='beam')
    bm.rot.x = 0.1; bm.ob.visible_shadow = False; g.add(bm)
    return g
BEAM = additive('facho', '#ffe6a8', 0.09)
def paperBag():
    g = group('saco')
    addm(g, box(0.26, 0.3, 0.16), toon('#c9965a'), (0, -0.2, 0))
    addm(g, box(0.27, 0.05, 0.17), toon('#a87a44'), (0, -0.04, 0))
    addm(g, box(0.08, 0.08, 0.01), toon('#d8322f'), (0, -0.08, 0.086), noink=True)
    return g
def phone(lit=True):
    g = group('cel')
    addm(g, box(0.08, 0.16, 0.015), toon('#1d1a22', 0.3), (0, 0, 0))
    sc = mesh(plane(0.068, 0.14), basic('tela', (1.1, 1.3, 1.6)), pos=(0, 0, 0.009), noink=True); g.add(sc)
    g.pos.y = -0.06; return g
def cup():
    g = group('copo')
    addm(g, cyl(0.06, 0.05, 0.16, 14), toon('#e2453c'), (0, -0.04, 0))
    addm(g, cyl(0.062, 0.062, 0.02, 14), toon('#f4f2ee'), (0, 0.05, 0))
    addm(g, cyl(0.008, 0.008, 0.16, 6), toon('#f2c14e'), (0.02, 0.12, 0), (0, 0, -0.2), noink=True)
    return g
def sofa():
    g = group('sofa'); m, m2 = toon('#a8434a', 0.8), toon('#c55a5f', 0.8)
    addm(g, box(1.8, 0.4, 0.85), m, (0, 0.35, 0)); addm(g, box(1.8, 0.6, 0.22), m, (0, 0.75, -0.32))
    for s in (-1, 1): addm(g, box(0.2, 0.55, 0.85), m, (0.9 * s, 0.5, 0))
    for s in (-1, 1): addm(g, box(0.8, 0.14, 0.62), m2, (0.42 * s, 0.6, 0.08))
    for s in (-1, 1):
        for z in (-1, 1): addm(g, cyl(0.04, 0.03, 0.15, 8), toon('#3a2418'), (0.8 * s, 0.08, 0.35 * z))
    return g
DROP = lathe(tuple((math.sin(i / 16 * PI) ** 0.8 * (1 - i / 16) ** 0.6 * 0.55, i / 16 * 1.6) for i in range(17)), 18)
FIRE_O, FIRE_M, FIRE_C = basic('fogo1', (2.2, 0.75, 0.18)), basic('fogo2', (2.4, 1.5, 0.3)), basic('fogo3', (2.6, 2.3, 1.2))
def flame(s, seed, t0):
    g = group('chama'); parts = []
    o = mesh(DROP, FIRE_O)
    m = mesh(DROP, FIRE_M); m.scl = V(0.68, 0.68, 0.68); m.pos = V(0, 0.02, 0.12)
    c = mesh(DROP, FIRE_C, noink=True); c.scl = V(0.38, 0.38, 0.38); c.pos = V(0, 0.02, 0.26)
    xs = []
    for k in range(2):
        x = mesh(DROP, FIRE_O); x.scl = V(0.55, 0.55, 0.55); x.pos = V((1 if k else -1) * 0.38, 0, -0.05); xs.append(x); g.add(x)
    g.add(o, m, c); parts = [o, m, c] + xs
    for p in parts: p.ob.visible_shadow = False
    g.scl = V(s, s, s)
    return dict(g=g, parts=parts, base=s, seed=seed, t0=t0)
PUFF = toon('#3b3640', 0.9)

# ------------------------------------------------------------------ céu, mundo, luzes
SKY = {'golden': ('#6a5a9c', '#ffc98a'), 'night': ('#070b22', '#28305e')}
def sky_material():
    m, nt, out = _newmat('ceu'); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L(tc.outputs['Object'], nrm.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(nrm.outputs[0], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; mu.inputs[1].default_value = 1.6; L(sp.outputs['Y'], mu.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.7; L(mu.outputs[0], pw.inputs[0])
    top = nt.nodes.new('ShaderNodeRGB'); top.name = 'TOP'; hor = nt.nodes.new('ShaderNodeRGB'); hor.name = 'HOR'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    ins = [s for s in mx.inputs if s.type == 'RGBA']
    L(pw.outputs[0], mx.inputs[0]); L(hor.outputs[0], ins[0]); L(top.outputs[0], ins[1])
    res = [s for s in mx.outputs if s.type == 'RGBA'][0]
    # estrelas
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 160; L(nrm.outputs[0], sc.inputs[0])
    fl = nt.nodes.new('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; L(sc.outputs[0], fl.inputs[0])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L(fl.outputs[0], wn.inputs['Vector'])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.9965; L(wn.outputs['Value'], gt.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = 0.08; mr.inputs['From Max'].default_value = 0.4
    L(sp.outputs['Y'], mr.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(gt.outputs[0], m1.inputs[0]); L(mr.outputs[0], m1.inputs[1])
    st = nt.nodes.new('ShaderNodeValue'); st.name = 'STARS'
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(st.outputs[0], m2.inputs[1])
    ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L(res, ad.inputs[0]); L(m2.outputs[0], ad.inputs[1])
    e = nt.nodes.new('ShaderNodeEmission'); L(ad.outputs[0], e.inputs['Color']); L(e.outputs[0], out.inputs['Surface'])
    return m
SKYMAT = sky_material()
WORLD = bpy.data.worlds.new('mundo'); SC.world = WORLD; WORLD.use_nodes = True
def world_nodes():
    nt = WORLD.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); bg.name = 'BG'
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1; L(sp.outputs['Z'], mr.inputs['Value'])
    sky = nt.nodes.new('ShaderNodeRGB'); sky.name = 'SKY'; gr = nt.nodes.new('ShaderNodeRGB'); gr.name = 'GROUND'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ins = [s for s in mx.inputs if s.type == 'RGBA']
    L(mr.outputs[0], mx.inputs[0]); L(gr.outputs[0], ins[0]); L(sky.outputs[0], ins[1])
    L([s for s in mx.outputs if s.type == 'RGBA'][0], bg.inputs['Color']); L(bg.outputs[0], out.inputs['Surface'])
world_nodes()

def light(kind, name, energy=0, color='#ffffff', radius=0.1):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = col(color)
    if kind == 'SUN': ld.angle = math.radians(1.2)
    else: ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); COLL.objects.link(ob)
    return N(ob, name)

# ------------------------------------------------------------------ elenco
HERO = dict(shirt='#d8322f', skin='#c99067', hat='hair', hair='#1d1612', helmet='#d8322f', backpack='#e23b33', scale=1.0)
CLIENT = dict(shirt='#7fb0d8', skin='#ffd9b8', hat='hair', hair='#6a4a32', mustache=True, robe=True, belly=0.28, scale=1.02)
BURNT = dict(shirt='#56606c', skin='#b39482', hat='hair', hair='#1d1612', mustache=True, robe=True, belly=0.28, scale=1.02, soot=True, spiky=True)
JACK = ['#2a2730', '#e2453c', '#f08a2c', '#2f9a5f', '#3f6fb5', '#1d1820', '#c8323f', '#f2c14e', '#7a4ab0']
HELM = ['#1d1820', '#f2f2f2', '#e2453c', '#f2c14e', '#3f6fb5', '#2f9a5f', '#f08a2c']
PACK = ['#e23b33', '#f08a2c', '#2f9a5f', '#1d1820', '#e23b33', '#3f6fb5', '#e23b33']
SKIN = ['#c99067', '#8a5a3c', '#f1c7a0', '#a8714a', '#e9b98e', '#6e4630', '#ffe0bf']
MOTOC = ['#d8322f', '#1d1820', '#f2f2f2', '#3f6fb5', '#e2453c', '#2f9a5f', '#f2c14e', '#2a2f3a']

class World:
    def __init__(self):
        R = ROOT; t0 = time.time()
        self.sky = mesh(sphere(700, 32, 16), SKYMAT, noink=True, name='ceu')
        for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission', 'visible_volume_scatter'):
            try: setattr(self.sky.ob, a, False)
            except Exception: pass
        R.add(self.sky)
        self.sun = light('SUN', 'sol', 3.3, '#fff3e0'); R.add(self.sun)
        self.fireLight = light('POINT', 'fogoLuz', 0, '#ff8a3a', 0.8); R.add(self.fireLight)
        self.porch = light('POINT', 'varanda', 0, '#ffc77a', 0.15); R.add(self.porch)
        self.fill = light('POINT', 'preenchimento', 0, '#ffe2c4', 1.2); R.add(self.fill)
        self.fill.ob.data.use_shadow = False
        self.lamps = []
        # chão
        cv = Canvas(512, 512, 1); cv.rect(0, 0, 512, 512, hexs('#5d6068'))
        for i in range(1400):
            if i % 2: cv.rect((i * 137) % 512, (i * 271) % 512, 3, 3, (30 / 255, 30 / 255, 38 / 255), 0.18)
            else: cv.rect((i * 137) % 512, (i * 271) % 512, 3, 3, (160 / 255, 160 / 255, 170 / 255), 0.12)
        cv.stroke([(40, 300), (120, 280), (170, 320)], 3, (30 / 255, 30 / 255, 38 / 255), 0.35)
        asphalt = tex_mat('asfalto', to_image('asfalto', cv.rgba()), (24, 3))
        R.add(mesh(plane(200, 8.2).rotX(-PI / 2), asphalt, pos=(0, 0, 6.4), noink=True))
        for x in frange(-60, 60, 4): R.add(mesh(box(2, 0.01, 0.14), toon('#f2c14e'), pos=(x, 0.006, 6.4), noink=True))
        cv = Canvas(256, 256, 1); cv.rect(0, 0, 256, 256, hexs('#c9c3b6'))
        for i in range(0, 257, 64):
            cv.stroke([(i, 0), (i, 256)], 3, (80 / 255, 70 / 255, 60 / 255), 0.3); cv.stroke([(0, i), (256, i)], 3, (80 / 255, 70 / 255, 60 / 255), 0.3)
        walk = tex_mat('calcada', to_image('calcada', cv.rgba()), (80, 1))
        for z, d in ((1.0, 2.4), (11.75, 2.7)):
            R.add(mesh(box(200, 0.15, d), [toon('#b9b2a4'), toon('#b9b2a4'), walk, toon('#b9b2a4'), toon('#a9a294'), toon('#a9a294')], pos=(0, 0.075, z), noink=True))
        grass = toon('#7aa04e', 0.9)
        R.add(mesh(plane(220, 120).rotX(-PI / 2), grass, pos=(0, -0.01, -60), noink=True))
        R.add(mesh(plane(220, 120).rotX(-PI / 2), grass, pos=(0, -0.01, 72), noink=True))
        # casa do cliente
        cv = Canvas(512, 256, 1); cv.rect(0, 0, 512, 256, hexs('#f0d7a6'))
        for i in range(300):
            cv.fill(ell((i * 97) % 512, (i * 53) % 256, 6 + (i % 5), 6 + (i % 5), n=20), (170 / 255, 130 / 255, 80 / 255), 0.07)
        cv.rect(0, 226, 512, 30, hexs('#c98f5c'))
        wm = tex_mat('parede', to_image('parede', cv.rgba()))
        house = group('casa')
        house.add(mesh(box(10, 3.4, 8), wm, pos=(0, 1.7, -10), cast=True))
        cv = Canvas(256, 256, 1); cv.rect(0, 0, 256, 256, hexs('#b9533a'))
        for y in range(0, 256, 32): cv.stroke([(0, y), (256, y)], 4, (90 / 255, 30 / 255, 20 / 255), 0.45)
        roofT = tex_mat('telha', to_image('telha', cv.rgba()), (2, 2))
        house.add(mesh(extrude_tri(((-5.7, 0), (0, 2.3), (5.7, 0)), 9.0).translate(0, 0, -4.5), [roofT, toon('#a04530')], pos=(0, 3.4, -10), cast=True))
        self.door = group('porta')
        self.door.add(mesh(box(1.0, 2.15, 0.08), toon('#8a5a33'), pos=(0.5, 1.075, 0), cast=True),
                      mesh(sphere(0.045, 10, 8), toon('#e0c060', 0.3), pos=(0.88, 1.05, 0.06)))
        self.door.pos = V(-0.5, 0, -5.96); house.add(self.door)
        house.add(mesh(box(1.2, 0.12, 0.14), toon('#f4efe4'), pos=(0, 2.22, -5.95)))
        self.winLit = basic('janelaAcesa', '#ffd08a')
        house.add(mesh(plane(1.0, 2.15), self.winLit, pos=(0, 1.075, -6.3), noink=True))
        self.glassDay = toon('#9cc4e0', 0.15)
        self.glass = []
        for x in (-3, 3):
            house.add(mesh(box(1.9, 1.4, 0.1), toon('#f4efe4'), pos=(x, 1.75, -5.97)))
            gl = mesh(plane(1.6, 1.12), self.glassDay, pos=(x, 1.75, -5.9)); self.glass.append(gl); house.add(gl)
            house.add(mesh(box(0.06, 1.12, 0.05), toon('#f4efe4'), pos=(x, 1.75, -5.88)))
            house.add(mesh(box(2.1, 0.1, 0.25), toon('#f4efe4'), pos=(x, 1.0, -5.85)))
            house.add(mesh(plane(1.6, 1.12), self.winLit, pos=(x, 1.75, -6.2), noink=True))
        house.add(mesh(box(3.2, 0.12, 1.3), toon('#b9b2a4'), pos=(0, 0.06, -5.35)))
        R.add(house)
        R.add(mesh(plane(12, 5.6).rotX(-PI / 2), toon('#d2cbbb'), pos=(0, 0.005, -3.1), noink=True))
        wallM, barM = toon('#e7cfa0'), toon('#2c2f36', 0.4)
        for x0, x1 in ((-6, -1.05), (1.05, 6)):
            w = x1 - x0; cx = (x0 + x1) / 2
            R.add(mesh(box(w, 0.7, 0.25), wallM, pos=(cx, 0.35, -0.3), cast=True))
            R.add(mesh(box(w, 0.06, 0.06), barM, pos=(cx, 1.85, -0.3)))
            for x in frange(x0 + 0.1, x1, 0.22, incl=False): R.add(mesh(box(0.035, 1.15, 0.035), barM, pos=(x, 1.27, -0.3), cast=True, noink=True))
        for x in (-1.05, 1.05, -6, 6): R.add(mesh(box(0.3, 2.0, 0.3), wallM, pos=(x, 1.0, -0.3), cast=True))
        for x in (-6, 6): R.add(mesh(box(0.25, 0.7, 5.6), wallM, pos=(x, 0.35, -3.1)))
        self.gate = group('portao')
        self.gate.add(mesh(box(2.0, 0.06, 0.05), barM, pos=(0, 0.1, 0)), mesh(box(2.0, 0.06, 0.05), barM, pos=(0, 1.8, 0)))
        for x in frange(-0.95, 0.96, 0.19): self.gate.add(mesh(box(0.035, 1.75, 0.035), barM, pos=(x, 0.95, 0), cast=True, noink=True))
        plate = mesh(plane(0.5, 0.26), basic('placa', '#f2c14e'), pos=(0, 1.3, 0.03), noink=True); self.gate.add(plate)
        fnt = None
        for fp in ('/System/Library/Fonts/Supplemental/Arial Black.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
            if os.path.exists(fp): fnt = bpy.data.fonts.load(fp); break
        for txt, y in (('CUIDADO', 1.3 + 0.026 - 0.024), ('CÃO BRAVO', 1.3 - 0.07 - 0.0)):
            cu = bpy.data.curves.new('txt', 'FONT'); cu.body = txt; cu.size = 0.062; cu.align_x = 'CENTER'
            if fnt: cu.font = fnt
            cu.materials.append(basic('tinta', '#1d1a22'))
            ob = bpy.data.objects.new('txt', cu); COLL.objects.link(ob)
            n = N(ob, 'txt'); n.pos = V(0, y, 0.034); self.gate.add(n)
        self.gate.pos = V(2.05, 0, -0.12); R.add(self.gate)
        R.add(mesh(box(0.35, 0.28, 0.2), toon('#2f5fa8'), pos=(-1.6, 1.15, -0.1)))
        for x, z in ((-4.5, -4.8), (4.6, -4.8)):
            R.add(mesh(cyl(0.35, 0.28, 0.55, 14), toon('#c0583a'), pos=(x, 0.27, z), cast=True))
            R.add(mesh(sphere(0.6, 14, 10), toon('#3f8f45', 0.8), pos=(x, 0.95, z), cast=True))
        # vizinhança
        self.nbGlass = []
        houseCols = ['#9ad0c2', '#f2b8a0', '#c7d98a', '#f6d58a', '#b8c4f0', '#f0a7b8', '#e8e2d6']
        roofCols = ['#8a3d2e', '#5a5f6a', '#b9533a', '#6a4a3a']
        def nb(x, z, face, i):
            g = group('vizinho'); w = 7 + (i % 3); h = 3 + (i % 2) * 2.8; d = 7
            g.add(mesh(box(w, h, d), toon(houseCols[i % len(houseCols)]), pos=(0, h / 2, 0), cast=True))
            g.add(mesh(extrude_tri(((-w / 2 - 0.4, 0), (0, 1.6), (w / 2 + 0.4, 0)), d + 0.6).translate(0, 0, -(d + 0.6) / 2), toon(roofCols[i % len(roofCols)]), pos=(0, h, 0), cast=True))
            for fy in ((1.5, 4.3) if h > 5 else (1.5,)):
                for wx in (-w / 4, w / 4):
                    g.add(mesh(box(1.3, 1.0, 0.08), toon('#f4efe4'), pos=(wx, fy, d / 2 + 0.01)))
                    gl = mesh(plane(1.1, 0.8), self.glassDay, pos=(wx, fy, d / 2 + 0.06), noink=True); g.add(gl); self.nbGlass.append(gl)
            g.add(mesh(box(w + 0.4, 1.5, 0.2), toon('#e8e2d6'), pos=(0, 0.75, d / 2 + 3.0)))
            g.pos = V(x, 0, z); g.rot.y = face; R.add(g)
        k = 0
        for x in (-26, -14, 14, 26, 38, -38): nb(x, -10, 0, k); k += 1
        for x in (-30, -18, -6, 6, 18, 30): nb(x, 20.5, PI, k); k += 1
        self.lampHeads = []; self.lampMat = basic('poste', '#e8e0c8')
        for x, z in ((-8, 0.3), (10, 0.3), (-2, 12.6), (22, 12.6)):
            R.add(mesh(cyl(0.08, 0.11, 6, 10), toon('#6b6f78', 0.4), pos=(x, 3, z), cast=True))
            R.add(mesh(box(0.08, 0.08, 1.4), toon('#6b6f78', 0.4), pos=(x, 5.9, z + (0.7 if z < 5 else -0.7))))
            hp = (x, 5.8, z + (1.35 if z < 5 else -1.35))
            hd = mesh(sphere(0.2, 12, 8), self.lampMat, pos=hp, noink=True); hd.ob.visible_shadow = False
            R.add(hd); self.lampHeads.append(hd)
            if len(self.lamps) < 2:
                Lp = light('POINT', 'poste', 0, '#ffc06a', 0.25); Lp.pos = V(hp[0], hp[1] - 0.3, hp[2]); self.lamps.append(Lp); R.add(Lp)
        for x, z, s in ((-11, 1.0, 1.0), (7.5, 1.0, 0.9), (-24, 1.0, 1.1), (16, 12.0, 1.0), (-14, 12.0, 1.1), (30, 1.0, 1.0)):
            R.add(mesh(cyl(0.15 * s, 0.22 * s, 2.4 * s, 8), toon('#6b4a32', 0.9), pos=(x, 1.2 * s, z), cast=True))
            R.add(mesh(sphere(1.5 * s, 16, 12), toon('#4f9a3c', 0.85), pos=(x, 3.2 * s, z), cast=True))
            R.add(mesh(sphere(1.0 * s, 14, 10), toon('#5fae46', 0.85), pos=(x + 0.8 * s, 3.7 * s, z + 0.3), cast=True))
        car = group('carro')
        car.add(mesh(box(4.0, 0.7, 1.8), toon('#3f6fb5', 0.25), pos=(0, 0.6, 0), cast=True), mesh(box(2.2, 0.6, 1.6), toon('#3f6fb5', 0.25), pos=(-0.2, 1.2, 0), cast=True))
        car.add(mesh(box(2.0, 0.46, 1.62), toon('#2b3446', 0.1), pos=(-0.2, 1.22, 0)))
        for x in (-1.3, 1.3):
            for z in (-0.85, 0.85):
                w = mesh(cyl(0.33, 0.33, 0.22, 16), toon('#1d1a22'), pos=(x, 0.33, z)); w.rot.x = PI / 2; car.add(w)
        car.pos = V(-9, 0, 9.3); R.add(car)
        print('cenário: %.1fs' % (time.time() - t0)); t0 = time.time()
        # elenco
        self.hero, self.client, self.burnt = Char(HERO), Char(CLIENT), Char(BURNT)
        R.add(self.hero.root, self.client.root, self.burnt.root)
        self.heroMoto = moto('#d8322f'); R.add(self.heroMoto)
        self.bagL = paperBag(); self.hero.holdL.add(self.bagL)
        self.bagR = paperBag(); self.hero.hold.add(self.bagR)
        self.bagWorld = paperBag(); R.add(self.bagWorld)
        self.bagClient = paperBag(); self.burnt.holdL.add(self.bagClient)
        self.heroPhone = phone(); self.hero.hold.add(self.heroPhone); self.heroPhone.rot = V(-0.4, 0, 0)
        self.clientPhone = phone(); self.burnt.hold.add(self.clientPhone); self.clientPhone.rot = V(-0.2, PI, 0)
        self.soda = cup(); self.client.hold.add(self.soda)
        slots = []
        for z in (3.5, 5.2, 6.9, 8.6):
            for x in frange(-11, 12.5, 1.55): slots.append((x, z))
        near = lambda x, z: abs(x - 2.6) < 1.4 and z < 4.5
        free = sorted([s for s in slots if not near(*s)], key=lambda a: abs(a[0] - 0.8) + (a[1] - 3) * 1.2)
        standPts = [V(-2.9 + i * 1.1 + (1.2 if i >= 3 else 0), 0.15, 1.75 + (i % 2) * 0.3) for i in range(6)]
        standPts += [V(-3.4 + i * 1.12, 0, 3.15 + (i % 2) * 0.35) for i in range(7)]
        self.riders = []
        for i in range(23):
            look = dict(shirt=JACK[i % len(JACK)], skin=SKIN[(i * 3) % len(SKIN)], hat='hair', hair='#1d1612', helmet=HELM[(i * 5) % len(HELM)],
                        backpack=PACK[(i * 2) % len(PACK)], scale=0.95 + hsh(i) * 0.1)
            c = Char(look); m = moto(MOTOC[(i * 3 + 1) % len(MOTOC)])
            sx, sz = free[i]; d = 1 if i % 2 else -1
            ta = T['um'] - 0.05 if i == 0 else (T['dez'] - 0.25 + (i - 1) * 0.09 if i < 10 else T['trinta'] - 0.2 + (i - 10) * 0.05)
            self.riders.append(dict(c=c, m=m, slot=V(sx, 0, sz), dir=d, ta=ta, stand=standPts[i] if i < len(standPts) else None))
            R.add(c.root, m)
        self.shards = []
        shardM = toon('#bfe0f4', 0.05)
        for i in range(16):
            s = mesh(tri((0, 0, 0), (0.18, 0.05, 0), (0.06, 0.2, 0)), shardM, pos=(0, -10, 0), noink=True); self.shards.append(s); R.add(s)
        self.couch = sofa(); R.add(self.couch)
        spots = [(-3, 2.2, -5.7, 1.0, 0.1), (3, 2.2, -5.7, 1.0, 0.35), (-3.6, 4.2, -7.5, 1.4, 0.25), (0, 5.4, -9.0, 1.8, 0.15), (3.4, 4.3, -7.6, 1.4, 0.4),
                 (-1.8, 4.9, -8.3, 1.2, 0.5), (1.9, 4.9, -8.4, 1.3, 0.3), (0, 2.0, -5.8, 0.9, 0.9), (-4.6, 3.6, -6.4, 1.0, 0.6), (4.6, 3.6, -6.4, 1.0, 0.7),
                 (-1, 5.2, -11, 1.5, 0.45), (1.5, 5.0, -12, 1.4, 0.55)]
        self.flames = []
        for i, (x, y, z, s, d) in enumerate(spots):
            fl = flame(s, i, d); fl['g'].pos = V(x, y, z); self.flames.append(fl); R.add(fl['g'])
        self.puffs = []
        for i in range(12):
            p = mesh(sphere(1, 14, 10), PUFF, noink=False); p.ob.visible_shadow = False; self.puffs.append(p); R.add(p)
        self.buttPuffs = []
        for i in range(6):
            p = mesh(sphere(1, 12, 8), PUFF); self.buttPuffs.append(p); R.add(p)
        self.NB_LIT = basic('vizinhoAceso', (1.3, 1.0, 0.55))
        print('elenco: %.1fs, objetos: %d' % (time.time() - t0, len(bpy.data.objects)))

    def update(self, f, camN):
        t = f / FPS; s = shotAt(f); sid = s[0]; light_ = s[3]
        c = camAt(f)
        R = look_rot(c['pos'], c['look']) @ Matrix.Rotation(c['roll'], 3, 'Z')
        camN.pos = c['pos'].copy(); camN.rot = Vector(R.to_euler('ZYX'))
        camN.ob.data.lens = 32.0 / math.tan(math.radians(c['fov']) / 2)
        night = light_ == 'night'
        top, hor = SKY[light_]
        SKYMAT.node_tree.nodes['TOP'].outputs[0].default_value = (*col(top), 1)
        SKYMAT.node_tree.nodes['HOR'].outputs[0].default_value = (*col(hor), 1)
        SKYMAT.node_tree.nodes['STARS'].outputs[0].default_value = 1.0 if night else 0.0
        self.sky.pos = c['pos'].copy()
        # luz de preenchimento junto da câmera (como um rebatedor no set)
        self.fill.pos = c['pos'] + V(0, 0.6, 0)
        self.fill.ob.data.energy = (180 if night else 60) * (c['pos'] - c['look']).length / 3.0
        fire = fireAmt(t)
        wn = WORLD.node_tree.nodes
        wn['SKY'].outputs[0].default_value = (*col('#6f86c8' if night else '#ffd9b0'), 1)
        wn['GROUND'].outputs[0].default_value = (*col('#2a2238' if night else '#7a5a7a'), 1)
        wn['BG'].inputs['Strength'].default_value = 1.15 if night else 0.6
        sd = self.sun.ob.data
        sd.color = col('#a9bcff' if night else '#ffb36b'); sd.energy = 1.8 if night else 3.3
        sunDir = (V(-0.5, 0.75, 0.45) if night else V(-0.35, 0.3, -0.88)).normalized()
        self.sun.rot = Vector(look_rot(sunDir, V(0, 0, 0)).to_euler('ZYX'))
        for Lp in self.lamps: Lp.ob.data.energy = 2200 if night else 0
        set_basic(self.lampMat, (2.2, 1.7, 1.0) if night else '#e8e0c8')
        self.porch.pos = V(0, 2.5, -5.2); self.porch.ob.data.energy = 600 if (night and fire < 0.3) else 0
        flick = 0.8 + 0.2 * math.sin(t * 23) * math.sin(t * 7.3 + 1)
        self.fireLight.pos = V(0, 3.2, -3.5); self.fireLight.ob.data.energy = fire * 6500 * flick
        set_basic(self.winLit, ((2.4, 1.1, 0.35) if fire > 0.05 else (1.5, 1.15, 0.6)) if night else '#3a3040')
        for g in self.nbGlass: set_mats(g, self.NB_LIT if night else self.glassDay)
        self.glass[0].visible = not (t >= T['boom'] + 0.4); self.glass[1].visible = not (t >= T['boom'] + 0.6)
        for g in self.glass: set_mats(g, self.winLit if night else self.glassDay)

        def blink(i):
            k = (jround(f) + i * 37) % 71
            return 0.5 if k in (0, 3) else (1 if k in (1, 2) else 0)
        def back(x):
            u = clamp01(x); c1 = 1.9; c3 = c1 + 1
            return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
        def gest(t0, d=0.32):
            if t < t0 - 0.14: return 0
            if t < t0: return -0.22 * sm((t - (t0 - 0.14)) / 0.14)
            return back((t - t0) / d)
        def flap(a, b): return 0.35 + 0.65 * abs(math.sin(t * 15)) if a <= t < b else 0
        H, C, B = self.hero, self.client, self.burnt
        def faceTo(ch, x, z): return math.atan2(x - ch.root.pos.x, z - ch.root.pos.z)
        def l2w(g, v):  # localToWorld para grupos só com rotação em Y
            a = g.rot.y; return V(g.pos.x + v.x * math.cos(a) + v.z * math.sin(a), g.pos.y + v.y, g.pos.z - v.x * math.sin(a) + v.z * math.cos(a))

        H.root.visible = True
        C.root.visible = sid <= 7 or (sid == 8 and t < T['boom'] + 1.4)
        B.root.visible = sid >= 8 and not (sid == 8 and t < T['boom'] + 1.4)
        for b in (self.bagL, self.bagR, self.bagWorld, self.bagClient, self.heroPhone, self.soda): b.visible = False
        self.clientPhone.visible = sid == 9
        self.heroMoto.pos = V(2.6, 0, 3.5); self.heroMoto.rot = V(0, -PI / 2, 0)
        self.gate.pos = V(2.05, 0, -0.12); self.gate.rot = V(0, 0, 0)
        self.door.rot = V(0, -1.5, 0)
        self.couch.pos = V(3, 0.6, -9.5); self.couch.rot = V(0, 0, 0); self.couch.visible = False
        for sh in self.shards: sh.visible = False
        for p in self.buttPuffs: p.visible = False
        for r in self.riders: r['c'].root.visible = False; r['m'].visible = False
        def setLights(m, on):
            b = m.find('beam')
            if b: b.visible = night and on
        setLights(self.heroMoto, False)

        if sid >= 6:
            for i, r in enumerate(self.riders):
                arrive = eo((t - (r['ta'] - 1.1)) / 1.1) if sid == 6 else 1
                on = sid > 6 or t >= r['ta'] - 1.1
                m, ch = r['m'], r['c']
                m.visible = on; setLights(m, True)
                x = r['slot'].x + r['dir'] * 34 * (1 - arrive)
                m.pos = V(x, 0, r['slot'].z); m.rot = V(0, -r['dir'] * PI / 2 + (0 if arrive < 1 else (hsh(i) - 0.5) * 0.5), 0)
                for wn_ in ('wf', 'wr'):
                    w = m.find(wn_); w.rot.x = -t * 18 * (1 - arrive)
                if sid == 9 and (r['slot'].x < 6 or r['stand'] is not None) and i >= 4:
                    m.visible = False; ch.root.visible = False; continue
                if sid == 9 and i < 4: m.visible = False
                standing = sid >= 7 and r['stand'] is not None
                ch.root.visible = on
                if not standing:
                    ch.root.pos = l2w(m, V(0, 0.3, -0.05)); ch.root.rot = V(0, m.rot.y, 0)
                    cheer = abs(math.sin(t * 7 + i)) if sid >= 7 else 0
                    ch.pose(t=t + i, sit=1, legSpread=0.28, lean=-0.32, fwdL=2.6 if (sid >= 7 and i % 3 == 0) else 1.3, fwdR=1.3,
                            elbowL=0.5 + cheer * 0.4 if (sid >= 7 and i % 3 == 0) else 0.45, elbowR=0.45, armL=0.1, armR=0.1,
                            face='laugh' if sid >= 8 else ('angry' if sid == 7 else 'neutral'), mouth=flap(T['shout'], T['shoutE']) if sid == 7 else 0, blink=blink(i + 5))
                else:
                    p = V([-4.7, -3.9, 0.1, 0.9][i], 0.15, [0.7, 1.05, 0.75, 1.1][i]) if sid == 9 else r['stand']
                    ch.root.pos = p.copy()
                    ch.root.rot = V(0, faceTo(ch, -2.2, 2.2) + (hsh(i + 3) - 0.5) * 0.6 if sid == 9 else PI + (p.x * -0.06), 0)
                    ph = t * 6.5 + i * 0.7; pump = max(0, math.sin(ph))
                    if sid == 7:
                        shouting = T['shout'] - 0.1 <= t < T['shoutE'] + 0.1
                        ch.pose(t=t + i, face='angry', mouth=flap(T['shout'], T['shoutE']) if shouting else 0, blink=blink(i + 5),
                                fwdR=2.7 + pump * 0.25 if shouting else 0.4, elbowR=0.6 + pump * 0.6 if shouting else 0.3,
                                fwdL=0.3 if i % 2 else 2.5 + pump * 0.2, elbowL=0.3 if i % 2 else 0.7, lean=-0.08, hop=pump * 0.04 if shouting else 0, helmetInHand=False)
                    else:
                        lk = abs(math.sin(t * 10 + i))
                        ch.pose(t=t + i, face=('cheer' if i % 2 else 'laugh') if sid == 8 else 'laugh', blink=blink(i + 5),
                                armL=2.4 + math.sin(t * 9 + i) * 0.3 if sid == 8 else 0.3, armR=2.4 + math.cos(t * 9 + i) * 0.3 if sid == 8 else 0.4,
                                elbowL=0.4, elbowR=0.4, hop=lk * 0.07, squash=(lk - 0.5) * 0.1, lean=0.18 if sid == 9 else 0, nod=-0.15 if sid == 9 else 0,
                                fwdR=1.1 if (sid == 9 and i % 2) else 0)

        if sid == 1:
            u = eo(t / 2.5)
            self.heroMoto.pos = V(lerp(32, 2.6, u), 0, 3.5)
            for wn_ in ('wf', 'wr'): self.heroMoto.find(wn_).rot.x = -t * 20 * (1 - u * 0.95)
            H.root.pos = l2w(self.heroMoto, V(0, 0.3, -0.05)); H.root.rot = V(0, self.heroMoto.rot.y, 0)
            foot = clamp01((t - 2.45) / 0.3)
            H.pose(t=t, sit=1, legSpread=0.28 + foot * 0.35, lean=-0.32 + foot * 0.2, fwdL=1.3, fwdR=1.3, elbowL=0.45, elbowR=0.45, armL=0.1, armR=0.1, face='smile', blink=blink(1), turn=foot * 0.9)
            C.root.pos = V(-0.1, 0, -1.4); C.root.rot = V(0, 0.3, 0)
            C.pose(t=t, face='smug', blink=blink(2), fwdL=1.25, fwdR=1.25, elbowL=1.9, elbowR=1.9, armL=-0.35, armR=-0.35)
        elif sid in (2, 3, 4):
            H.root.pos = V(0.9, 0.15, 1.05); H.root.rot = V(0, -PI + 0.42 if sid == 2 else PI - 0.35, 0)
            C.root.pos = V(-0.1, 0, -1.0); C.root.rot = V(0, 0.25, 0)
            if sid == 2:
                self.bagL.visible = True; self.heroPhone.visible = True
                wave = gest(T['m1'] + 0.05, 0.3) * (1 if t < T['m1'] + 0.8 else max(0, 1 - (t - T['m1'] - 0.8) / 0.3))
                H.pose(t=t, face='talk' if T['m1'] <= t < T['m1e'] else 'smile', mouth=flap(T['m1'], T['m1'] + 0.82) or flap(T['m1'] + 1.08, T['m1e']), blink=blink(1),
                       fwdL=0.6, elbowL=1.0, fwdR=0.9 + wave * 0.6, elbowR=1.5 - wave * 0.3, armR=0.2 + wave * 0.5, tilt=0.06)
                C.pose(t=t, face='smug', blink=blink(2), fwdL=1.25, fwdR=1.25, elbowL=1.9, elbowR=1.9, armL=-0.35, armR=-0.35, lean=0.08)
            elif sid == 3:
                self.bagL.visible = True; self.heroPhone.visible = True
                H.pose(t=t, face='shock' if t > T['vagab'] else 'neutral', blink=blink(1), fwdL=0.6, elbowL=1.0, fwdR=0.7, elbowR=1.4,
                       lean=0.12 if t > T['vagab'] else 0, squash=0.08 if T['vagab'] < t < T['vagab'] + 0.25 else 0)
                ang = t >= T['some'] - 0.1
                wag = T['naoVou'] <= t < T['some'] - 0.15
                pt = gest(T['some'] - 0.05, 0.3) * (1 if t < T['antes'] - 0.1 else 0)
                fists = t >= T['antes'] - 0.1
                shake = math.sin(t * 22) * 0.18 if fists else 0
                k1, k2 = gest(T['vagab'], 0.25), gest(T['arreb'], 0.25)
                if not wag and not ang:
                    C.pose(t=t, blink=blink(2), face='smug', mouth=flap(T['codigo'], T['codigo'] + 0.5), fwdL=1.25, fwdR=1.25, elbowL=1.9, elbowR=1.9, armL=-0.35, armR=-0.35, lean=0.12, tilt=-0.08)
                elif wag:
                    C.pose(t=t, blink=blink(2), face='smug', mouth=flap(T['naoVou'], T['naoVou'] + 1.42), fwdL=1.25, elbowL=1.9, armL=-0.35, fwdR=1.5, elbowR=1.2,
                           armR=0.15 + math.sin(t * 16) * 0.22, tilt=math.sin(t * 8) * 0.06, lean=0.06)
                elif not fists:
                    C.pose(t=t, blink=blink(2), face='angry', mouth=flap(T['some'], T['vagabE']), fwdR=1.2 + pt * 0.5, armR=0.7, elbowR=0.15, fwdL=0.3, elbowL=0.6,
                           lean=-0.1 - k1 * 0.08, hop=0.05 if (k1 > 0 and t < T['vagab'] + 0.25) else 0, squash=-k1 * 0.05)
                else:
                    C.pose(t=t, blink=blink(2), face='angry', mouth=flap(T['antes'], T['arrebE']), fwdR=1.6 + shake, fwdL=1.6 - shake, elbowL=1.7, elbowR=1.7, armL=0.3, armR=0.3,
                           lean=-0.14 - k2 * 0.06, hop=abs(shake) * 0.15)
            else:
                tw = clamp01((t - 11.45) / 1.6)
                C.root.pos = V(lerp(-0.1, 0.1, tw), 0, lerp(-1.0, -5.6, tw)); C.root.rot = V(0, PI if tw > 0 else 0.25, 0)
                C.pose(t=t, walk=t * 1.9 if 0 < tw < 1 else None, face='smug', blink=blink(2), fwdL=0.2, fwdR=0.2, nod=-0.05)
                C.root.visible = tw < 0.98
                self.door.rot.y = -1.5 if t < T['slam'] else -1.5 * (1 - eo((t - T['slam']) / 0.12))
                off = gest(11.55, 0.35)
                inHand = t >= 11.8; rec = t >= T['so'] - 0.15
                self.bagWorld.visible = True; self.bagWorld.pos = V(1.45, 0.15, 1.2); self.bagWorld.rot = V(0, 0.4, 0)
                self.heroPhone.visible = rec
                H.root.rot.y = lerp(PI - 0.35, 1.95, sm((t - 12.3) / 1.1))
                H.pose(t=t, face='angry' if rec else 'neutral', mouth=flap(T['so'] + 0.1, T['n2e'] + 0.1) * 0.6 if rec else 0, blink=0 if 12.0 < t < 13.0 else blink(1), helmetInHand=inHand,
                       fwdL=0.35 if inHand else 2.6 * off, elbowL=0.5 if inHand else 1.6 * off, armL=0.15 if inHand else 0.3,
                       fwdR=1.65 if rec else 0.2, elbowR=2.35 if rec else 0.3, armR=-0.15 if rec else 0.18, nod=0.12 if rec else 0.02, lean=-0.03)
        elif sid == 5:
            self.door.rot.y = -1.5
            C.root.pos = V(0.05, 0.12, -5.5); C.root.rot = V(0, 0.05, 0)
            self.soda.visible = True
            sip = 15.0 < t < 15.9; hear = clamp01((t - 16.05) / 0.25)
            C.pose(t=t, face='shock' if hear > 0.5 else 'smug', blink=blink(2), fwdR=1.95 if sip else 1.2, elbowR=2.3 if sip else 1.5, armR=-0.25 if sip else 0.0, fwdL=0.2, turn=hear * 0.8, tilt=hear * 0.1, lean=0.05)
            H.root.visible = False
        elif sid == 6:
            C.root.pos = V(-2.3, 0, -1.3); C.root.rot = V(0, 0.55, 0)
            k = 1 if t >= T['trinta'] else 0
            C.pose(t=t, face='shock', blink=blink(2), lean=0.08 + k * 0.08, fwdL=0.3 + k * 0.8, elbowL=1.2, armL=0.4, fwdR=0.2,
                   hop=0.06 if T['trinta'] < t < T['trinta'] + 0.25 else 0, squash=0.06 if T['um'] < t < T['um'] + 0.2 else 0)
            H.root.visible = False
        elif sid == 7:
            H.root.pos = V(0.15, 0.15, 1.3); H.root.rot = V(0, PI, 0)
            pump = max(0, math.sin(t * 6.5)); shouting = t >= T['shout'] - 0.1
            H.pose(t=t, face='angry', mouth=flap(T['shout'], T['shoutE']), blink=blink(1), fwdR=2.75 + pump * 0.2 if shouting else 0.5, elbowR=0.5 + pump * 0.5 if shouting else 0.3, fwdL=0.35, helmetInHand=True, lean=-0.08)
            C.root.pos = V(0.2, 0, -3.6); C.root.rot = V(0, 0, 0)
            C.pose(t=t, face='shock', blink=0, lean=0.15, squash=0.05, fwdL=1.4, fwdR=1.4, elbowL=2.2, elbowR=2.2, armL=-0.2, armR=-0.2)
        elif sid == 8:
            H.root.pos = V(1.3, 0.15, 1.4); H.root.rot = V(0, PI + 0.2, 0)
            lk = abs(math.sin(t * 9))
            H.pose(t=t, face='cheer', blink=blink(1), armL=2.4 + math.sin(t * 8) * 0.3, armR=2.4 + math.cos(t * 8) * 0.3, elbowL=0.4, elbowR=0.4, hop=lk * 0.08, helmetInHand=True)
            gu = clamp01((t - T['boom']) / 0.6)
            if t >= T['boom']:
                self.gate.pos = V(lerp(0, -0.5, gu), math.sin(gu * PI) * 2.2, lerp(-0.12, -3.6, gu))
                self.gate.rot = V(-gu * PI * 0.5, gu * 0.6, gu * 0.3)
            else: self.gate.pos = V(0, 0, -0.12)
            for i, sh in enumerate(self.shards):
                w = 0 if i < 8 else 1; t0 = T['boom'] + 0.4 + w * 0.2; tt = t - t0
                if tt < 0: continue
                sh.visible = True
                vx = (hsh(i) - 0.5) * 4; vy = 2 + hsh(i + 9) * 3; vz = 2.5 + hsh(i + 4) * 3
                y = max(0.02, 1.75 + vy * tt - 4.9 * tt * tt)
                sh.pos = V((3 if w else -3) + vx * tt, y, -5.8 + vz * min(tt, 1.2)); sh.rot = V(tt * 9 + i, tt * 7, i)
            cu = clamp01((t - (T['boom'] + 0.6)) / 0.8)
            if t >= T['boom'] + 0.6:
                self.couch.visible = True
                self.couch.pos = V(lerp(3, 3.6, cu), 1.4 + math.sin(cu * PI) * 2.6 - cu * 1.4, lerp(-6.2, -2.4, cu))
                self.couch.rot = V(cu * PI * 1.2, cu * 0.8, cu * 0.4)
                if cu >= 1: self.couch.rot = V(0, 0.8, 0)
            ru = clamp01((t - (T['boom'] + 1.3)) / 1.4)
            if t < T['boom'] + 1.4:
                C.root.pos = V(0, 0, -6.6); C.root.visible = False
            else:
                B.root.pos = V(lerp(0, -3.4, ru), 0, lerp(-5.6, 1.2, ru)); B.root.rot = V(0, faceTo(B, -3.4, 1.2), 0)
                B.pose(t=t, walk=t * 3.2, stride=1.4, face='shock', blink=0, armL=2.5 + math.sin(t * 20) * 0.4, armR=2.5 + math.cos(t * 20) * 0.4, elbowL=0.4, elbowR=0.4,
                       lean=-0.25, hop=abs(math.sin(t * 10)) * 0.12)
                for i, p in enumerate(self.buttPuffs):
                    tt = (t * 2 + i / 6) % 1; p.visible = True
                    bp = B.root.pos; a = B.root.rot.y; bk = V(-math.sin(a), 0, -math.cos(a))
                    p.pos = V(bp.x + bk.x * (0.3 + tt * 1.2), 0.7 + tt * 1.0, bp.z + bk.z * (0.3 + tt * 1.2))
                    sc = 0.12 + tt * 0.25; p.scl = V(sc, sc, sc)
        elif sid == 9:
            self.gate.pos = V(-0.5, 0.05, -3.6); self.gate.rot = V(-PI * 0.5, 0.6, 0.3)
            self.couch.visible = True; self.couch.pos = V(3.6, 0.6, -2.4); self.couch.rot = V(0, 0.8, 0)
            self.door.rot.y = -1.5
            B.root.pos = V(-2.5, -0.42, 2.05); B.root.rot = V(0, 0.7, 0)
            give = t >= T['m2'] + 0.15
            self.clientPhone.visible = not give; self.bagClient.visible = give
            showP = gest(T['c2'] + 0.3, 0.4)
            B.pose(t=t, sit=1, legSpread=0.15, face='sad', mouth=flap(T['c2'] + 0.05, T['c2e'] - 0.2) * 0.7, blink=blink(2), fwdR=0.6 if give else 0.9 + showP * 0.6,
                   elbowR=0.8 if give else 1.3, armR=0.15, fwdL=1.0 if give else 0.6, elbowL=1.2, armL=0.1, nod=0.12, tilt=0.08, lean=-0.05)
            H.root.pos = V(-0.8, 0, 3.0); H.root.rot = V(0, faceTo(H, -2.5, 2.05), 0)
            hand = gest(T['m2'] + 0.05, 0.35)
            self.bagR.visible = not give
            thumbs = t >= T['m2'] + 0.5
            H.pose(t=t, face='grin' if t >= T['m2e'] else ('talk' if t >= T['m2'] else 'proud'), mouth=flap(T['m2'], T['m2e']), blink=blink(1), helmetInHand=True,
                   fwdR=(1.7 if thumbs else 1.2 * hand) if give else 0.3, elbowR=1.9 if thumbs else 0.3, armR=0.35 if thumbs else 0.2, fwdL=0.35, elbowL=0.4, lean=0.04, nod=0.08)
        for i, fl in enumerate(self.flames):
            a = clamp01((fire - fl['t0'] * 0.5) / 0.5) * (0.75 if sid == 9 else 1)
            fl['g'].visible = a > 0.02
            w = 1 + 0.22 * math.sin(t * 13 + i * 2.1) + 0.12 * math.sin(t * 29 + i)
            b = fl['base']
            fl['g'].scl = V(max(1e-3, b * a * (1 + 0.08 * math.sin(t * 17 + i))), max(1e-3, b * a * w), max(1e-3, b * a))
            fl['g'].rot = V(0, t * 0.8 + i, math.sin(t * 9 + i) * 0.1)
            fl['parts'][3].pos.y = 0.05 * math.sin(t * 21 + i); fl['parts'][4].pos.y = 0.05 * math.cos(t * 19 + i)
        for i, p in enumerate(self.puffs):
            on = fire > 0.2; p.visible = on
            if not on: continue
            tt = (t * 0.35 + i / 12) % 1
            p.pos = V(math.sin(i * 2.3) * 3 + tt * 2.2, 5.2 + tt * 9, -8.5 + math.cos(i * 1.7) * 2)
            sc = (0.8 + tt * 2.2) * clamp01(fire * 1.5); p.scl = V(sc, sc, sc)
        return c

def fireAmt(t): return 0 if t < T['boom'] + 0.15 else clamp01((t - T['boom'] - 0.15) / 1.1)

KEYS = {
    1: [(0.0, (-5.0, 0.7, 9.4), (10, 1.0, 3.6), 38, 0), (1.7, (-2.6, 0.85, 9.6), (3.6, 1.05, 3.4), 38, 0), (3.0, (6.6, 1.45, 8.6), (1.4, 1.2, 1.6), 40, 0)],
    2: [(3.0, (-1.85, 1.78, -2.45), (0.85, 1.5, 1.05), 36, 0), (5.7, (-1.6, 1.74, -2.1), (0.85, 1.55, 1.05), 31, 0)],
    3: [(5.7, (-1.7, 0.95, 1.4), (-0.1, 1.6, -1.0), 38, 0.03), (8.3, (-0.6, 0.85, 1.9), (-0.1, 1.62, -1.0), 34, 0), (11.3, (0.35, 0.9, 2.15), (-0.1, 1.6, -1.0), 30, -0.05)],
    4: [(11.3, (-0.5, 1.55, 3.6), (0.6, 1.4, -1.5), 38, 0), (12.5, (1.9, 1.45, 3.4), (0.9, 1.5, 0.6), 36, 0), (13.6, (3.2, 1.42, 1.6), (0.9, 1.6, 1.05), 34, 0), (14.6, (2.75, 1.5, 0.4), (0.9, 1.62, 1.05), 30, 0.04)],
    5: [(14.6, (1.3, 1.5, -1.6), (0.05, 1.55, -5.5), 40, 0), (16.85, (0.75, 1.55, -2.9), (0.05, 1.6, -5.5), 33, 0)],
    6: [(16.85, (-1.0, 1.85, -3.3), (2.5, 1.0, 5.0), 48, 0), (19.6, (-1.2, 1.95, -3.5), (2.2, 1.0, 5.0), 48, 0), (20.55, (-3.8, 6.2, -5.8), (2.0, 0.6, 5.0), 54, 0)],
    7: [(20.55, (-2.3, 0.75, -0.05), (0.0, 1.8, 2.6), 50, 0.05), (22.9, (2.3, 0.75, -0.05), (0.0, 1.8, 2.6), 48, -0.05)],
    8: [(22.9, (-10, 3.4, 12.5), (0, 2.4, -5.5), 48, 0), (24.2, (-3.5, 4.2, 14.5), (0, 2.2, -4.5), 48, 0), (25.7, (6.5, 3.6, 13.0), (-0.5, 2.0, -3.5), 46, 0)],
    9: [(25.7, (-0.9, 0.85, 5.8), (-2.1, 0.85, 2.3), 40, 0), (30.3, (-3.0, 0.9, 6.3), (-2.1, 0.85, 2.3), 36, 0), (30.33, (-3.3, 1.75, 1.2), (-0.8, 1.6, 3.0), 34, 0), (32.3, (-3.1, 1.72, 1.45), (-0.8, 1.62, 3.0), 28, 0)],
}
CUTS = {30.33}
KICKS = [T['vagab'], T['arreb'], T['slam'], T['um'], T['motoboy'], T['boom'], T['boom'] + 0.6]
def camAt(f):
    t = f / FPS; s = shotAt(f); ks = KEYS[s[0]]
    i = 0
    while i < len(ks) - 1 and t >= ks[i + 1][0]: i += 1
    a = ks[i]; b = ks[min(i + 1, len(ks) - 1)]
    u = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0
    if b[0] in CUTS: u = 0
    w = sm(u)
    L = lambda x, y: V(lerp(x[0], y[0], w), lerp(x[1], y[1], w), lerp(x[2], y[2], w))
    kick = 0
    for k in KICKS:
        d = t - k
        if 0 <= d < 0.23: kick += (1 - d / 0.23) * (0.09 if k == T['boom'] else 0.035) * (1 if jround(d * FPS) % 2 else -1)
    pos = L(a[1], b[1]); pos.x += kick; pos.y += kick * 0.5
    return dict(pos=pos, look=L(a[2], b[2]), fov=lerp(a[3], b[3], w), roll=lerp(a[4], b[4], w))
def focusAt(f, W):
    s = shotAt(f)[0]; t = f / FPS
    head = lambda c: c.root.pos + V(0, 1.55, 0)
    if s == 1: return W.heroMoto.pos + V(0, 1.2, 0)
    if s in (2, 4): return head(W.hero)
    if s in (3, 5): return head(W.client)
    if s == 6: return V(3, 1, 4.5) if t < T['trinta'] else V(1.5, 1, 6)
    if s == 7: return V(0.15, 1.7, 1.0)
    if s == 8: return V(0, 2, -4)
    if s == 9: return head(W.hero) if t >= 30.33 else V(-2.0, 1.0, 2.5)
    return V(0, 1.5, 0)

# ------------------------------------------------------------------ pós (brilho)
def setup_bloom():
    try:
        ng = bpy.data.node_groups.new('pos', 'CompositorNodeTree')
        SC.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers')
        gl = ng.nodes.new('CompositorNodeGlare')
        try: gl.glare_type = 'BLOOM'
        except Exception:
            for s in gl.inputs:
                if s.name == 'Type': s.default_value = 'Bloom'
        for nm, v in (('Threshold', 1.0), ('Strength', 0.55), ('Size', 0.6)):
            if nm in gl.inputs:
                try: gl.inputs[nm].default_value = v
                except Exception as e: print('glare', nm, e)
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = ng.nodes.new('NodeGroupOutput')
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        last = gl.outputs['Image']
        try:
            hs = ng.nodes.new('CompositorNodeHueSat')
            if 'Saturation' in hs.inputs: hs.inputs['Saturation'].default_value = 1.18
            ng.links.new(last, hs.inputs['Image']); last = hs.outputs['Image']
        except Exception as e: print('saturação indisponível:', e)
        ng.links.new(last, out.inputs[0])
        print('bloom: ok (compositor novo)')
    except Exception as e:
        print('bloom indisponível:', e)
setup_bloom()

# ------------------------------------------------------------------ monta e renderiza
t0 = time.time()
W = World()
camd = bpy.data.cameras.new('cam'); camd.sensor_fit = 'VERTICAL'; camd.sensor_width = 36; camd.sensor_height = 64
camd.clip_start = 0.15; camd.clip_end = 1500; camd.dof.use_dof = True
camob = bpy.data.objects.new('cam', camd); COLL.objects.link(camob); SC.camera = camob
CAM = N(camob, 'cam'); ROOT.add(CAM)
print('montagem total: %.1fs' % (time.time() - t0))

if FR == 'teste': frames = [45, 130, 250, 300, 390, 470, 560, 630, 670, 720, 760, 800, 900, 950]
elif '-' in FR: a, b = FR.split('-'); frames = list(range(int(a), int(b) + 1))
else: frames = [int(x) for x in FR.split(',')]
frames = [f for f in frames if f < TOTAL]
for f in frames:
    path = os.path.join(OUT, '%04d.png' % f)
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    tf = time.time()
    W.update(f, CAM)
    sync(ROOT)
    # foco e abertura (mesmo desfoque do original: cInf = tamanho do borrão no infinito, em px)
    s = shotAt(f)[0]; t = f / FPS
    fwd = (focusAt(f, W) - CAM.pos)
    R3 = Euler_ = None
    dirv = (look_rot(camAt(f)['pos'], camAt(f)['look']) @ Vector((0, 0, -1)))
    dist = max(0.3, fwd.dot(dirv))
    cInf = 3 if s == 8 else ((4 if t > T['trinta'] else 9) if s == 6 else (8 if s == 1 else 13))
    fl = camd.lens; sd = dist * 1000
    N_ = fl * fl / (max(sd - fl, 1) * cInf * 64 / 1920)
    camd.dof.focus_distance = dist; camd.dof.aperture_fstop = max(1.0, N_)
    SC.frame_set(f)
    SC.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('quadro %d ok %.2fs' % (f, time.time() - tf), flush=True)
print('FIM %.1fs' % (time.time() - t0))
