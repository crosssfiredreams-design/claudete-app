"""Refaz a folha de vários vídeos nos instantes pedidos e empilha tudo numa imagem: python3 mosaico.py 63,64,72 0 0.35 8.8 -> previa/mosaico.png"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
A = Path(__file__).resolve().parent; vs = [next(A.glob(f'v{int(n):02d}_*.py')).stem.split('_')[1] for n in sys.argv[1].split(',')]
def um(c):
    r = subprocess.run([sys.executable, str(A / 'render.py'), c, 'folha', 'mos'] + sys.argv[2:], capture_output=True, text=True)
    if r.returncode: print(c, 'ERRO', r.stderr[-500:]); return None
    return cv2.imread(str(A / 'previa' / c / 'mos.png'))
with ThreadPoolExecutor(2) as ex: q = [i for i in ex.map(um, vs) if i is not None]
w = max(i.shape[1] for i in q); q = [np.pad(i, ((0, 0), (0, w - i.shape[1]), (0, 0))) for i in q]; f = np.vstack(q); k = min(1, 3400 / f.shape[0])
cv2.imwrite(str(A / 'previa' / 'mosaico.png'), cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)); print('ok', vs)
