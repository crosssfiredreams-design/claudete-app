"""Junta o quadro 0 de todos os vídeos em miniatura (como aparecem na grade do canal) e confere duração/tamanho/som."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
A = Path(__file__).parent; ims = []
DE = int(sys.argv[1]) if len(sys.argv) > 1 else 3
for v in sorted(A.glob('v*_*.py')):
    if int(v.stem[1:3]) < DE: continue
    n = v.stem.split('_')[1]; f = A / 'previa' / n / 'com-som.mp4'
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames:format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.split()
    print(v.stem, r); c = cv2.VideoCapture(str(f)); ok, q = c.read(); ims.append(cv2.resize(q, (270, 480), interpolation=cv2.INTER_AREA))
cv2.imwrite(str(A / 'previa' / 'capas.png'), np.vstack([np.hstack(ims[i:i + 5]) for i in range(0, len(ims), 5)]))
