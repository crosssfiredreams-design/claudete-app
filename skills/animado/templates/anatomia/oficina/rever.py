"""Quadros dos vídeos FINAIS (com-som.mp4), uma linha por vídeo: python3 rever.py 63 67 -> previa/rever-63.png"""
import sys
from pathlib import Path
import cv2, numpy as np
A = Path(__file__).resolve().parent; de, ate = int(sys.argv[1]), int(sys.argv[2]); L = []
T = [0, .7, 1.6, 3, 5, 7.5, 9, 12, 15, 18, 21, 24, 27, 29.5]
for v in sorted(A.glob('v*_*.py')):
    n, c = v.stem[1:].split('_')
    if not de <= int(n) <= ate: continue
    cap = cv2.VideoCapture(str(A / 'previa' / c / 'com-som.mp4')); q = []
    for t in T:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * 30)); ok, f = cap.read(); assert ok, (n, t)
        q.append(cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA))
    L += [np.hstack(q[:7]), np.hstack(q[7:])]
p = A / 'previa' / f'rever-{de}.png'; cv2.imwrite(str(p), np.vstack(L)); print(p)
