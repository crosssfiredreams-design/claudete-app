"""Refaz as partes pedidas, uma por vez, e confere cada uma: python3 refazer.py 3 4 5"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
for n in sys.argv[1:]:
    for s, a in (("exportar.py", ["parte", n]), ("conferir.py", [n])):
        subprocess.run([sys.executable, os.path.join(D, s), *a], check=True); sys.stdout.flush()
