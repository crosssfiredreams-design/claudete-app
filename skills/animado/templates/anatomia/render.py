"""python3 render.py folha t1 t2 ...  -> previa/folha.png
python3 render.py loop               -> diferença entre o último quadro + 1 e o primeiro
python3 render.py video              -> previa/mudo.mp4 (vários processos)"""
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
import fora
import corte
from kit import *

FPS, DUR = 30, 30
AQUI = Path(__file__).resolve().parent; PREV = AQUI / 'previa'


def quadro(t):
    t = t % DUR
    if t < 2.0 or t >= 26.2: q = fora.tela(t)
    elif t < 2.35 or t >= 25.95:                                 # janela do scanner abre / fecha
        u = rampa(t, 2.0, 2.35) if t < 3 else 1 - rampa(t, 25.95, 26.2)
        q = fora.tela(t if t < 3 else 26.0); c = corte.tela(max(t, 2.2) if t < 3 else 25.94)
        cy = 480; hx, hy = int(u * 290) + 4, int(u * 500) + 4
        x0, x1, y0, y1 = max(0, 270 - hx), min(540, 270 + hx), max(0, cy - hy), min(960, cy + hy)
        q[y0:y1, x0:x1] = c[y0:y1, x0:x1]; cv2.rectangle(q, (x0, y0), (x1 - 1, y1 - 1), cor('#7df3ff').tolist(), 6)
    else: q = corte.tela(t)
    return np.repeat(np.repeat(q, 2, 0), 2, 1)


def pedaco(a):
    i0, i1, arq = a
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', arq], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(quadro(i / FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(arq)
    return arq


if __name__ == '__main__':
    PREV.mkdir(exist_ok=True); modo = sys.argv[1]
    if modo == 'folha':
        ts = [float(x) for x in sys.argv[3:]]; col = min(6, len(ts)); qs = []
        for t in ts:
            q = quadro(t)[::2, ::2].copy(); cv2.putText(q, f'{t:.2f}', (430, 945), 0, .8, (255, 255, 0), 2); qs.append(q)
        while len(qs) % col: qs.append(np.zeros_like(qs[0]))
        f = np.concatenate([np.concatenate(qs[i:i + col], 1) for i in range(0, len(qs), col)])
        cv2.imwrite(str(PREV / (sys.argv[2] + '.png')), f[..., ::-1]); print('ok', f.shape)
    elif modo == 'loop':
        a, b, z = (quadro(i / FPS).astype(int) for i in (0, 1, 899)); print('0 x 1:', np.abs(a - b).mean(), ' 899 x 0:', np.abs(z - a).mean())
    elif modo == 'video':
        n = 6; cortes = [round(i * 900 / 12) for i in range(13)]
        with ProcessPoolExecutor(n) as ex: arqs = list(ex.map(pedaco, [(cortes[i], cortes[i + 1], str(PREV / f'p{i:02d}.mp4')) for i in range(12)]))
        (PREV / 'lista.txt').write_text(''.join(f"file '{Path(a).name}'\n" for a in arqs))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(PREV / 'lista.txt'), '-c', 'copy', str(PREV / 'mudo.mp4')], check=True); print('ok')
