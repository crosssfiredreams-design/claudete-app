"""Põe as prévias com som numa pasta só, já com número e nome (atalhos do mesmo arquivo: não ocupa espaço a mais)."""
import os, re, sys
from pathlib import Path
A = Path(__file__).parent; D = A / (f'previas para aprovar - do {sys.argv[1]} em diante' if len(sys.argv) > 1 else 'previas para aprovar'); D.mkdir(exist_ok=True)
DE = int(sys.argv[1]) if len(sys.argv) > 1 else 3
for v in sorted(A.glob('v*_*.py')):
    if int(v.stem[1:].split('_')[0]) < DE: continue
    n, chave = v.stem[1:].split('_'); nome = re.search(r"NOME, LESAO, DEPOIS = '([^']+)'", v.read_text(encoding='utf-8')).group(1)
    o, d = A / 'previa' / chave / 'com-som.mp4', D / f'{int(n):02d} - {nome}.mp4'
    d.unlink(missing_ok=True); os.link(o, d); print(d.name, round(d.stat().st_size / 1e6, 1), 'MB')
