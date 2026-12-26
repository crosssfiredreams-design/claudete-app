"""Gera vários vídeos completos em fila, um por vez: python3 lote.py 13 32"""
import subprocess
import sys
from pathlib import Path
A = Path(__file__).resolve().parent; de, ate = int(sys.argv[1]), int(sys.argv[2]); ruins = []
for v in sorted(A.glob('v*_*.py')):
    n, chave = v.stem[1:].split('_')
    if de <= int(n) <= ate:
        r = subprocess.run([sys.executable, str(A / 'render.py'), chave, 'tudo'], capture_output=True, text=True); print(n, r.stdout.strip().replace('\n', ' | '), flush=True)
        if r.returncode: ruins.append(chave); print('   ERRO', r.stderr[-600:], flush=True)
print('FIM. com erro:', ruins or 'nenhum')
