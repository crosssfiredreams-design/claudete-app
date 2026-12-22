import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, *['..'] * 1), os.path.join(AQUI, *['..'] * 2)]
import computador
import json, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
from langs import LANGS, font_for
random.seed(5)
_fc = {}
def F(text, size, serif=False):
    k = (font_for(text, serif), size)
    if k not in _fc: _fc[k] = computador.abrir_fonte(k[0], size)
    return _fc[k]
PH = [t for _, t in LANGS]

def text_sheet(Wd, Ht, sizes, weights, serif=False, seed=0, bright=(150, 255)):
    rnd = random.Random(seed)
    im = Image.new('L', (Wd, Ht), 0); d = ImageDraw.Draw(im); count = 0
    y = -8
    while y < Ht:
        s = rnd.choices(sizes, weights)[0]
        x = rnd.uniform(-s * 3, 0)
        while x < Wd:
            p = rnd.choice(PH); f = F(p, s, serif)
            w = f.getlength(p)
            d.text((x, y), p, font=f, fill=rnd.randint(*bright))
            if 0 <= x and x + w <= Wd and y >= 0 and y + s <= Ht: count += 1
            x += w + s * rnd.uniform(.6, 1.2)
        y += s * rnd.uniform(1.05, 1.3)
    return im, count

if __name__ == '__main__':
    S = Image.new('L', (4096, 4096), 0); counts = {}
    a, counts['petA'] = text_sheet(2048, 2048, [18, 22, 26, 32, 40], [3, 4, 4, 2, 1], seed=1)
    b, counts['petB'] = text_sheet(2048, 2048, [20, 24, 30, 36, 48], [3, 4, 3, 2, 1], seed=2)
    g, counts['green'] = text_sheet(2048, 2048, [22, 28, 34, 44, 60], [2, 3, 3, 2, 1], seed=3)
    S.paste(a, (0, 0)); S.paste(b, (2048, 0)); S.paste(g, (0, 2048))
    # atlas de frases (sprites voando): 2 colunas x 53 linhas
    rects = []; atl = Image.new('L', (2048, 2048), 0); d = ImageDraw.Draw(atl)
    for i, p in enumerate(PH):
        col, row = i // 53, i % 53
        f = F(p, 27); x0, y0 = col * 1024 + 6, row * 38 + 3
        d.text((x0, y0), p, font=f, fill=255)
        w = min(1010, f.getlength(p) + 4)
        rects.append([(2048 + x0) / 4096, (2048 + y0) / 4096, w / 4096, 36 / 4096])
    S.paste(atl, (2048, 2048))
    S.save(AQUI + '/texS.png')
    B, counts['big'] = text_sheet(4096, 4096, [56, 72, 96, 130, 170], [3, 3, 3, 2, 1], serif=True, seed=4, bright=(170, 255))
    B.save(AQUI + '/texB.png')
    json.dump({'rects': rects, 'counts': counts}, open(AQUI + '/tex.json', 'w'))
    print(counts)
