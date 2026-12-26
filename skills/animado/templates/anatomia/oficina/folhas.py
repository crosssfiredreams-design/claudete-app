"""Folhas de conferência de vários vídeos: python3 folhas.py 33 38  -> previa/<nome>/conf.png (18 instantes, inclusive a volta 26,4 a 29,9 s)"""
import subprocess
import sys
from pathlib import Path
A = Path(__file__).resolve().parent; de, ate = int(sys.argv[1]), int(sys.argv[2])
TS = sys.argv[3:] or '0 0.35 1.0 1.8 3.7 4.4 5.6 7.0 8.8 10.8 12.2 14.2 16.2 19.8 24.6 26.9 28.4 29.6'.split()
for v in sorted(A.glob('v*_*.py')):
    n, chave = v.stem[1:].split('_')
    if de <= int(n) <= ate:
        r = subprocess.run([sys.executable, str(A / 'render.py'), chave, 'folha', 'conf'] + TS, capture_output=True, text=True); print(n, r.stdout.strip(), r.stderr.strip().split('\n')[-4:] if r.returncode else '', flush=True)
