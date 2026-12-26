"""python3 render.py <video> folha <nome> t1 t2 ...  -> previa/<video>/<nome>.png
python3 render.py <video> tudo      -> vídeo mudo + som + conferência da emenda -> previa/<video>/com-som.mp4"""
import importlib
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import base


def achar(n): return importlib.import_module(next(p.stem for p in sorted(AQUI.glob('v*_*.py')) if n in p.stem))


def pedaco(a):
    nome, i0, i1, arq = a; V = achar(nome); cv2.setNumThreads(1)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-threads', '2', '-pix_fmt', 'yuv420p', arq], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(base.quadro(V, i / 30).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(arq)
    return arq


def um(a): V = achar(a[0]); q = base.quadro(V, a[1])[::2, ::2].copy(); cv2.putText(q, f'{a[1]:.2f}', (430, 945), 0, .8, (255, 255, 0), 2); return q


if __name__ == '__main__':
    nome, modo = sys.argv[1:3]; pr = AQUI / 'previa' / nome; pr.mkdir(parents=True, exist_ok=True); t0 = time.time()
    if modo == 'folha':
        ts = [float(x) for x in sys.argv[4:]]; col = min(6, len(ts))
        with ProcessPoolExecutor(5) as ex: qs = list(ex.map(um, [(nome, t) for t in ts]))
        while len(qs) % col: qs.append(np.zeros_like(qs[0]))
        f = np.concatenate([np.concatenate(qs[i:i + col], 1) for i in range(0, len(qs), col)]); f = cv2.resize(f, None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(pr / (sys.argv[3] + '.png')), f[..., ::-1])
    else:
        c = [round(i * 900 / 18) for i in range(19)]
        with ProcessPoolExecutor(6) as ex: arqs = list(ex.map(pedaco, [(nome, c[i], c[i + 1], str(pr / f'p{i:02d}.mp4')) for i in range(18)]))
        (pr / 'lista.txt').write_text(''.join(f"file '{Path(a).name}'\n" for a in arqs)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(pr / 'lista.txt'), '-c', 'copy', str(pr / 'mudo.mp4')], check=True)
        for a in arqs: Path(a).unlink()
        V = achar(nome); a, b, z = (base.quadro(V, i / 30).astype(int) for i in (0, 1, 899)); print('emenda: 0 x 1', round(np.abs(a - b).mean(), 2), '| 899 x 0', round(np.abs(z - a).mean(), 2))
        import som; som.fazer(V, pr)
    print(nome, 'ok', round(time.time() - t0, 1), 's')
