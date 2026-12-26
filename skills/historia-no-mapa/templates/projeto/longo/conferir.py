"""Procura quadros defeituosos numa parte: python3 conferir.py N
1) piscada: 1 a 3 quadros bem diferentes dos vizinhos, que são parecidos entre si
2) salto: mudança brusca de imagem fora das trocas de cena planejadas"""
import json, os, subprocess, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
P = json.load(open("src/longo/plano.json", encoding="utf-8")); q = lambda s: round(s * 30); T = q(P["total"])
ini = [0] + [min((q(p["a"]) for p in P["planos"]), key=lambda f: abs(f - T * k / 8)) for k in range(1, 8)] + [T]
n = int(sys.argv[1]); W, H = 128, 72
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"out/longo/p{n}.mp4", "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
esp = ini[n] - ini[n - 1]; F = len(v); cortes = {q(p["a"]) - ini[n - 1] for p in P["planos"]}
bl = v.reshape(F, 9, 8, 16, 8).mean((2, 4))  # blocos de 8x8
dif = lambda a, b: np.abs(bl[a] - bl[b])
ach = []
for f in range(1, F):
    for k in (1, 2, 3):
        if f + k >= F: break
        lados = np.minimum(dif(f, f - 1), dif(f + k - 1, f + k)); fora = dif(f - 1, f + k)
        ruim = (lados > 22) & (fora < lados * 0.3)
        if ruim.sum() >= 4: ach.append((f, k, int(ruim.sum()))); break
sal = [(f, round(float(dif(f, f - 1).mean()), 1)) for f in range(1, F) if dif(f, f - 1).mean() > 14 and f not in cortes]
print(f"parte {n}: {F} quadros (esperado {esp})", "OK" if F == esp else "ERRADO", "| piscadas:", ach or "nenhuma", "| saltos fora de corte:", sal or "nenhum")
