# Base comum dos vídeos "o código desenha a cena" (pontinhos, ASCII e palavras em 3D)
import sys, os, math, subprocess, importlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/'
W, H, FPS = 1080, 1920, 30
SCX, SCY, SCW, SCH = 16, 104, 1048, 1020
BG = (7, 8, 12)
import shutil
FFMPEG = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
sys.path[:0] = [ROOT, os.path.join(ROOT, '..')]
import computador  # fontes, cairo e placa de vídeo em cada sistema

def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ramp(t, a, b): return ss((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def pulse(t, a, b, fi=.3, fo=.3): return ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b))
TAU = 2 * math.pi

# ---------- fontes ----------
def _pick(*ps):
    for p in ps:
        if os.path.exists(p.split('#')[0]): return p
    return computador.fonte(ps[0])  # Windows: acha a equivalente
# Linux, Mac ou Windows: usa a primeira fonte que existir; '#n' = índice dentro do .ttc
F_INTER_B = _pick('/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/System/Library/Fonts/HelveticaNeue.ttc#1')
F_INTER_M = _pick('/usr/share/fonts/opentype/inter/Inter-Medium.otf', '/System/Library/Fonts/HelveticaNeue.ttc#10')
F_INTER_R = _pick('/usr/share/fonts/opentype/inter/Inter-Regular.otf', '/System/Library/Fonts/HelveticaNeue.ttc#0')
F_MONO = _pick('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', '/System/Library/Fonts/Menlo.ttc#0')
F_MONO_B = _pick('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', '/System/Library/Fonts/Menlo.ttc#1')
def fnt(p, s):
    path, _, idx = p.partition('#'); idx = int(idx or 0)
    try: return ImageFont.truetype(path, s, index=idx, layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype(path, s, index=idx)
f_tab = fnt(F_INTER_M, 22); f_lab = fnt(F_INTER_M, 19); f_num = fnt(F_INTER_B, 50); f_den = fnt(F_INTER_R, 22)
f_cap = fnt(F_INTER_B, 44); f_ph = fnt(F_INTER_M, 20); f_ms = fnt(F_MONO, 19); f_code = fnt(F_MONO, 24)
f_big = fnt(F_INTER_B, 66); f_info = fnt(F_MONO, 19); f_sub = fnt(F_INTER_M, 22); f_huge = fnt(F_INTER_B, 220)
CH_W = f_code.getlength('M')

# ---------- mascote ----------
ROBOT = ["......NNNNNN......", "....NNNNNNNNNN....", "...NNGGGGGGGGNN...", "..WWWWWWWWWWWWWW..",
         "..WTTTTTTTTTTTTW..", "..WTKKKKKKKKKKTW..", "..WTKCCKKKKCCKTW..", "..WTKCCKKKKCCKTW..",
         "..WTKKKKKKKKKKTW..", "..WTTTTPPTTTTTTW..", "..WWWWWWWWWWWWWW..", ".....WTTTTTTW.....",
         "...TTTTOOOOTTTT...", "..TT.TTTTTTTT.TT..", "..TT.TTGGGGTT.TT..", "..WW.TTTTTTTT.WW..",
         ".....TT....TT.....", "....NNN....NNN...."]
RCOL = {'N': (34, 52, 96), 'G': (255, 196, 70), 'W': (240, 244, 250), 'T': (62, 200, 182),
        'K': (18, 22, 34), 'C': (120, 240, 255), 'P': (255, 120, 150), 'O': (255, 150, 60)}
def draw_robot(d, x, y, t, mood='ok', px=6):
    blink = ((t + 1.0) % 4.0) < .13
    for r, row in enumerate(ROBOT):
        for c_, ch in enumerate(row):
            if ch == '.': continue
            col = RCOL[ch]
            if ch == 'C':
                if blink: col = RCOL['K'] if r == 6 else (120, 240, 255)
                elif mood == 'happy' and r == 7: col = RCOL['K']
                elif mood == 'wow': col = (255, 255, 255)
                elif mood == 'scared' and r == 6: col = RCOL['K']
            if ch == 'G' and r == 14:
                k = .6 + .4 * math.sin(TAU * t / 1.25); col = tuple(int(v * k) for v in col)
            dx = int(round(1.5 * math.sin(TAU * t * 6))) if mood in ('cold', 'scared') else 0
            d.rectangle([x + dx + c_ * px, y + r * px, x + dx + c_ * px + px - 1, y + r * px + px - 1], fill=col)

# ---------- sintaxe ----------
KW = {'import', 'from', 'def', 'return', 'for', 'in', 'if', 'else', 'True', 'False', 'while', 'with', 'as', 'not', 'and', 'or'}
C_TXT = (205, 214, 230); C_KW = (199, 146, 234); C_FN = (130, 170, 255)
C_STR = (195, 232, 141); C_NUM = (247, 140, 108); C_COM = (100, 110, 135); C_CLS = (255, 203, 107)
def tok_py(line):
    out = []; i = 0
    while i < len(line):
        ch = line[i]
        if ch == '#': out.append((line[i:], C_COM)); break
        if ch == '"':
            j = line.find('"', i + 1); j = len(line) if j < 0 else j + 1
            out.append((line[i:j], C_STR)); i = j
        elif ch.isdigit() or (ch == '.' and i + 1 < len(line) and line[i + 1].isdigit()):
            j = i + 1
            while j < len(line) and (line[j].isdigit() or line[j] in '._'): j += 1
            out.append((line[i:j], C_NUM)); i = j
        elif ch.isalpha() or ch == '_':
            j = i
            while j < len(line) and (line[j].isalnum() or line[j] == '_'): j += 1
            w = line[i:j]
            col = C_KW if w in KW else C_CLS if w[:1].isupper() else C_FN if j < len(line) and line[j] == '(' else C_TXT
            out.append((w, col)); i = j
        else:
            out.append((ch, (137, 221, 255) if ch in '=*+-<>%' else C_TXT)); i += 1
    return out
C_P = (150, 158, 180); C_KEY = (130, 170, 255); C_LANG = (247, 160, 108)
def tok_json(line, valcol):
    if line.startswith('//'): return [(line, C_COM)]
    out = []; i = 0; q = 0
    while i < len(line):
        if line[i] == '"':
            j = line.find('"', i + 1); j = len(line) if j < 0 else j + 1
            q += 1; out.append((line[i:j], C_KEY if q in (1, 3) else C_LANG if q == 2 else valcol)); i = j
        else:
            j = i
            while j < len(line) and line[j] != '"': j += 1
            out.append((line[i:j], C_P)); i = j
    return out
_sf = {}
def draw_mixed(d, x, y, txt, col, font_for=None):
    simple = all(ord(c) < 0x0370 or 0x1E00 <= ord(c) <= 0x1EFF or ord(c) in (0x02BB, 0x2019) for c in txt)
    if simple or font_for is None:
        d.text((x, y), txt, font=f_code, fill=col); return x + f_code.getlength(txt)
    q1 = '"' if txt.endswith('"') and len(txt) > 1 else ''
    q0, body = txt[:1], txt[1:len(txt) - len(q1)]
    d.text((x, y), q0, font=f_code, fill=col); x += f_code.getlength(q0)
    k = (font_for(body), 23)
    if k not in _sf: _sf[k] = fnt(*k)
    f = _sf[k]; d.text((x, y - 3), body, font=f, fill=col); x += f.getlength(body)
    if q1: d.text((x, y), q1, font=f_code, fill=col); x += f_code.getlength(q1)
    return x

def win(d, box, fill=(12, 13, 18)):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 18, fill=fill, outline=(34, 36, 48), width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 22 + i * 30, y0 + 18, x0 + 38 + i * 30, y0 + 34], fill=col)

# ---------- vídeo ----------
class Video:
    """S: dict com name, file, mode ('dots'|'ascii'|'raw'), dur, phases [(nome, t0, t1, rgb)], code [(fase, linha)],
    caption (l1, l2), accent, info, big (títulos grandes), counters(t), mood(t), lang ('py'|'json'), font_for."""
    def __init__(self, S, draw):
        self.S = S; self.draw = draw; self.D = S['dur']
        self.accent = S.get('accent', (255, 200, 61))
        self.build_code(); self.build_base()
        if S['mode'] == 'dots': self.init_dots()
        if S['mode'] == 'ascii': self.init_ascii()

    # código digitado por fase
    def build_code(self):
        S = self.S; ph = S['phases']; lines = S['code']
        self.LINES = [l for _, l in lines]
        txt = '\n'.join(self.LINES); self.NCH = len(txt); self.CODE = txt
        rng = np.random.default_rng(7); ct = np.zeros(self.NCH)
        pos = 0; groups = {}
        for i, (p, l) in enumerate(lines): groups.setdefault(p, []).append(i)
        starts = [sum(len(l) + 1 for l in self.LINES[:i]) for i in range(len(self.LINES))]
        for p, idx in groups.items():
            a, b = ph[p][1], ph[p][2]
            c0 = starts[idx[0]]; c1 = starts[idx[-1]] + len(self.LINES[idx[-1]]) + (1 if idx[-1] < len(lines) - 1 else 0)
            c1 = min(c1, self.NCH)
            n = c1 - c0
            dur = min((b - a) * .75, max(.5, n * .045))
            s0 = a + .15
            wts = rng.uniform(.6, 1.4, n); seg = txt[c0:c1]
            for k, ch in enumerate(seg):
                if ch == '\n': wts[k] = 3.
                elif ch == ' ' and k and seg[k - 1] == ' ': wts[k] = .15
            ct[c0:c1] = s0 + dur * np.cumsum(wts) / wts.sum()
        self.char_t = ct
        self.ERASE = (ph[-1][1] + .2, ph[-1][2] - .35)
    def typed(self, t):
        if t >= self.ERASE[0]: return int(self.NCH * (1 - ramp(t, *self.ERASE)))
        return int(np.searchsorted(self.char_t, t, side='right'))
    def click_times(self):
        m = np.array([c not in ' \n' for c in self.CODE])
        return self.char_t[m]

    def build_base(self):
        S = self.S
        im = Image.new('RGB', (W, H), (6, 6, 9)); d = ImageDraw.Draw(im)
        win(d, (14, 44, W - 14, SCY + SCH + 22))
        t_ = S['file'] + '  ·  prévia ao vivo'
        d.text(((W - f_tab.getlength(t_)) / 2, 56), t_, font=f_tab, fill=(150, 152, 172))
        d.text((W - 40 - f_ms.getlength(S['info']), 60), S['info'], font=f_ms, fill=(80, 82, 100))
        l1, l2 = S['caption']
        d.text(((W - f_cap.getlength(l1)) / 2, 1162), l1, font=f_cap, fill=(242, 242, 248))
        d.text(((W - f_cap.getlength(l2)) / 2, 1214), l2, font=f_cap, fill=(242, 242, 248))
        self.ED_Y = 1286
        win(d, (14, self.ED_Y, W - 14, 1900))
        d.rectangle([16, self.ED_Y + 48, W - 16, self.ED_Y + 94], fill=(15, 16, 22))
        x = 16
        for i, name in enumerate(S.get('tabs', [S['file']])):
            w = f_tab.getlength(name) + 48
            if i == 0:
                d.rectangle([x, self.ED_Y + 48, x + w, self.ED_Y + 94], fill=(26, 27, 36))
                d.rectangle([x, self.ED_Y + 91, x + w, self.ED_Y + 94], fill=self.accent)
            d.text((x + 24, self.ED_Y + 58), name, font=f_tab, fill=(232, 232, 242) if i == 0 else (110, 110, 130)); x += w
        d.line([16, 1858, W - 16, 1858], fill=(32, 32, 44), width=2)
        self.BASE = np.asarray(im).copy()

    # ----- pontinhos -----
    def init_dots(self, cell=4):
        self.cell = cell; self.cols, self.rows = SCW // cell, SCH // cell
        tile = np.zeros((cell, cell), np.float32); tile[:cell - 1, :cell - 1] = 1
        for (y, x) in [(0, 0), (0, cell - 2), (cell - 2, 0), (cell - 2, cell - 2)]: tile[y, x] = .6
        self.TILE = (np.tile(tile, (self.rows, self.cols))[..., None] * 256).astype(np.uint16)
    def dots(self, big):
        small = cv2.resize(big, (self.cols, self.rows), interpolation=cv2.INTER_AREA)
        up = np.repeat(np.repeat(np.maximum(small.astype(np.uint16), np.array([16, 17, 23], np.uint16)), self.cell, 0), self.cell, 1)
        img = ((up * self.TILE + np.array(BG, np.uint16) * (256 - self.TILE)) >> 8).astype(np.uint8)
        return self.bloom(img, small, thr=self.S.get('bloom_thr', 90), k=self.S.get('bloom_k', 1.))
    def bloom(self, img, small, thr=90, k=1.0):
        lum = small.max(2).astype(np.float32)
        bright = small.astype(np.float32) * np.clip((lum - thr) / 120, 0, 1)[..., None]
        s = max(1, small.shape[1] / 262)
        gl = cv2.GaussianBlur(bright, (0, 0), 5 * s) * 1.0 * k + cv2.GaussianBlur(bright, (0, 0), 14 * s) * .7 * k
        gl = cv2.resize(gl, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
        return cv2.add(img, np.clip(gl, 0, 255).astype(np.uint8))

    # ----- ASCII -----
    def init_ascii(self):
        self.cw, self.chh = 9, 16; self.acols, self.arows = 116, 63
        chars = " .'`^,:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
        f = fnt(F_MONO_B, 15)
        gl = []
        for ch in chars:
            im = Image.new('L', (self.cw, self.chh), 0); ImageDraw.Draw(im).text((0, -1), ch, font=f, fill=255)
            gl.append(np.asarray(im, np.float32) / 255)
        cov = np.array([g.mean() for g in gl]); o = np.argsort(cov)
        self.GLY = np.array(gl)[o]; self.GLN = len(chars)
    def ascii(self, lum, col, extra=None):
        """lum (63,116) 0..1 -> caractere; col (63,116,3) 0..255. extra: (máscara, índice fixo)"""
        idx = np.clip((lum * (self.GLN - 1)).astype(int), 0, self.GLN - 1)
        if extra is not None: idx = np.where(extra[0], extra[1], idx)
        g = self.GLY[idx]                                       # r,c,16,9
        img = (g[..., None] * (col[:, :, None, None, :] / 255.)).transpose(0, 2, 1, 3, 4).reshape(self.arows * 16, self.acols * 9, 3)
        out = np.zeros((SCH, SCW, 3), np.float32); out[:] = np.array(BG) / 255
        oy, ox = (SCH - self.arows * 16) // 2, (SCW - self.acols * 9) // 2
        out[oy:oy + self.arows * 16, ox:ox + self.acols * 9] = np.maximum(img, np.array(BG) / 255)
        img8 = (np.clip(out, 0, 1) * 255).astype(np.uint8)
        small = cv2.resize(img8, (SCW // 4, SCH // 4), interpolation=cv2.INTER_AREA)
        return self.bloom(img8, small, thr=70, k=1.2)

    # ----- interface -----
    def overlay(self, im, t):
        S = self.S; d = ImageDraw.Draw(im, 'RGBA'); ph = S['phases']; D = self.D
        last0 = ph[-1][1]
        # títulos grandes das fases
        if S.get('big', True):
            for i, (name, a, b, col) in enumerate(ph):
                al = ramp(t, a - .1, a + .4) * (1 - ramp(t, b - .4, b + .1))
                if i == 0: al = ramp(t, .2, .6) * (1 - ramp(t, b - .4, b + .1))
                if i == len(ph) - 1: al = ramp(t, a - .1, a + .4) * (1 - ramp(t, b - .6, b - .2))
                if al <= 0: continue
                A = int(255 * al); y0 = SCY + 26 + int(14 * (1 - al))
                info = S.get('info_lines', {}).get(name, ('', ''))
                if callable(info): info = info(t)
                d.text((40, y0), info[0], font=f_info, fill=(130, 136, 160, A), stroke_width=2, stroke_fill=(6, 6, 9, A))
                d.text((38, y0 + 26), name, font=f_big, fill=(*col, A), stroke_width=4, stroke_fill=(6, 6, 9, A))
                d.text((42, y0 + 102), info[1], font=f_sub, fill=(210, 214, 228, A), stroke_width=3, stroke_fill=(6, 6, 9, A))
        # contadores (canto direito, ou esquerdo se sem títulos)
        cnt = S.get('counters')
        if cnt:
            items = cnt(t); right = S.get('big', True)
            y0 = SCY + 24
            for lab, val, tot in items:
                if right:
                    wv = f_num.getlength(val) + (f_den.getlength(tot) + 10 if tot else 0)
                    x0 = W - 44 - max(wv, f_lab.getlength(lab))
                else: x0 = 40
                d.text((x0, y0), lab, font=f_lab, fill=(170, 170, 188), stroke_width=3, stroke_fill=(6, 6, 9))
                d.text((x0, y0 + 22), val, font=f_num, fill=(250, 250, 252), stroke_width=4, stroke_fill=(6, 6, 9))
                if tot: d.text((x0 + f_num.getlength(val) + 10, y0 + 46), tot, font=f_den, fill=(150, 150, 168), stroke_width=3, stroke_fill=(6, 6, 9))
                y0 += 92
        if S.get('extra_overlay'): S['extra_overlay'](d, t)
        # barra de etapas
        y = SCY + SCH - 48
        d.rectangle([16, y, W - 16, y + 48], fill=(9, 9, 13, 235))
        prog = cl(t / last0) if t < last0 else 1 - ramp(t, last0, ph[-1][2] - .2)
        d.rectangle([16, y, 16 + (W - 32) * prog, y + 3], fill=self.accent)
        xx = 32
        names = ph[:-1] if S.get('hide_last', True) else ph
        cur = next((p for p in ph if p[1] <= t < p[2]), None)
        for name, a, b, col in names:
            on = cur is not None and cur[0] == name
            done = (t >= a and prog > .01) and t < last0
            cc = col if (on or done) else (58, 58, 72)
            d.ellipse([xx, y + 18, xx + 12, y + 30], fill=cc)
            if on: d.ellipse([xx - 4, y + 14, xx + 16, y + 34], outline=(*col, 150), width=2)
            d.text((xx + 20, y + 12), name, font=f_ph, fill=(240, 240, 246) if on else (180, 180, 196) if done else (88, 88, 104))
            xx += 44 + f_ph.getlength(name)
        secs = t if t < last0 else last0 * (1 - ramp(t, last0, ph[-1][2] - .2))
        lab = ('↺ ' if last0 <= t < ph[-1][2] - .2 else '') + '00:%02d' % int(secs)
        d.text((W - 40 - f_ms.getlength(lab), y + 14), lab, font=f_ms, fill=(120, 120, 140))
        # editor
        n = self.typed(t); lines = self.CODE[:n].split('\n'); cur_l = len(lines) - 1
        rowsv = 12; LH = 36; CY = self.ED_Y + 112
        first = max(0, cur_l - (rowsv - 2))
        js = S.get('lang') == 'json'
        for k in range(rowsv):
            li = first + k
            if li >= len(lines): break
            yy = CY + k * LH
            if li == cur_l: d.rectangle([16, yy - 4, W - 16, yy + LH - 6], fill=(24, 26, 36))
            d.text((24, yy), f'{li + 1:>3}', font=f_code, fill=(232, 232, 242) if li == cur_l else (70, 72, 92))
            x = 86
            toks = tok_json(lines[li], S.get('valcol', (255, 150, 195))) if js else tok_py(lines[li])
            for tok, col in toks: x = draw_mixed(d, x, yy, tok, col, S.get('font_for'))
            if li == cur_l and (t * 2.2) % 2 < 1.3: d.rectangle([x + 2, yy + 1, x + 4, yy + 28], fill=self.accent)
        if S.get('robot', True):
            mood = S['mood'](t) if S.get('mood') else 'ok'
            draw_robot(d, W - 18 * 6 - 44, CY + 220 + int(round(4 * math.sin(TAU * t / 2.5))), t, mood)
        d.ellipse([34, 1872, 46, 1884], fill=(98, 230, 150) if (t * 2) % 2 < 1.4 else (40, 90, 60))
        d.text((56, 1866), f"ao vivo    {'JSON' if js else 'Python'}    UTF-8    Ln {cur_l + 1}", font=f_lab, fill=(110, 110, 130))

    def frame(self, t):
        arr = self.BASE.copy()
        sc = self.draw(t, self)
        if self.S['mode'] == 'dots': sc = self.dots(sc)
        arr[SCY:SCY + SCH, SCX:SCX + SCW] = sc
        im = Image.fromarray(arr); self.overlay(im, t)
        return np.asarray(im.convert('RGB'))

# ---------- cairo helper (cena em 2x dos pontinhos) ----------
def cairo_canvas(w=524, h=510):
    import cairocffi as cairo
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); return surf, cairo.Context(surf)
def surf_rgb(surf, w=524, h=510):
    arr = np.frombuffer(surf.get_data(), np.uint8).reshape(h, surf.get_stride() // 4, 4)[:, :w, 2::-1]
    return np.ascontiguousarray(arr)

# ---------- execução ----------
def load(name):
    sys.path.insert(0, ROOT + 'scenes'); m = importlib.import_module(name)
    return m, Video(m.S, m.draw)
def render_part(name, a, b):
    m, v = load(name); out = ROOT + f'out/{name}/'; os.makedirs(out, exist_ok=True)
    p = subprocess.Popen([FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                          '-pix_fmt', 'yuv420p', out + f'part_{a}.mp4'], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(v.frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == 'still':
        m, v = load(name); out = ROOT + f'out/{name}/'; os.makedirs(out, exist_ok=True)
        ts = [float(x) for x in sys.argv[3:]]
        ims = [Image.fromarray(v.frame(t)) for t in ts]
        sh = Image.new('RGB', (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im.resize((270, 480)), (i * 270, 0))
        sh.save(out + 'sheet.png')
    elif cmd == 'part':
        render_part(name, int(sys.argv[3]), int(sys.argv[4]))
