"""Música chiptune (120 bpm, 15 compassos = 30 s) + efeitos 8-bit. Tudo dá a volta no fim, para o loop não estalar.
python3 som.py -> previa/som.wav e previa/com-som.mp4"""
import re
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 30; N = SR * DUR
AQUI = Path(__file__).resolve().parent; PREV = AQUI / 'previa'
rng = np.random.default_rng(5)
mus, efe = np.zeros((N, 2)), np.zeros((N, 2))


def por(bus, t, s, vol=1., pan=0.):
    i = (int(round(t * SR)) + np.arange(len(s))) % N                # dá a volta no fim
    np.add.at(bus, i, np.stack([s * vol * min(1, 1 - pan), s * vol * min(1, 1 + pan)], 1))


def env(n, a=.003, d=8., solta=.012):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t * d); k = min(n, int(solta * SR)); e[-k:] *= np.linspace(1, 0, k); return e


def fase(f, n): return np.cumsum(np.broadcast_to(f, n)) / SR
def quad(f, dur, duty=.5, d=6.): n = int(dur * SR); return np.where(fase(f, n) % 1 < duty, 1., -1.) * env(n, d=d)
def tri(f, dur, d=3.): n = int(dur * SR); p = fase(f, n) % 1; return np.round((4 * np.abs(p - .5) - 1) * 7) / 7 * env(n, d=d)
def chiado(dur, f0=8000, f1=None, d=10.):
    n = int(dur * SR); f = np.linspace(f0, f1 or f0, n); r = rng.uniform(-1, 1, n + 2); return r[np.floor(fase(f, n)).astype(int) % n] * env(n, d=d)
def filtro(s, f, tipo='low'): return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), s)
def desl(f0, f1, dur, duty=.5, d=4., curva=1.): n = int(dur * SR); return quad(f0 + (f1 - f0) * np.linspace(0, 1, n) ** curva, dur, duty, d)
def hz(m): return 440 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------ música: lá menor, com tensão no "dia 4" e virada para dó maior na cura
AC = {'Am': (45, (69, 72, 76)), 'F': (41, (69, 72, 77)), 'C': (48, (67, 72, 76)), 'G': (43, (67, 71, 74)), 'Dm': (50, (69, 74, 77)), 'E': (40, (68, 71, 76))}
SEQ = ['Am', None, 'Am', 'F', 'Am', 'G', 'F', 'G', 'Dm', 'E', 'Am', 'F', 'C', 'G', 'E']
MEL = {0: [(0, 76, 1), (1, 74, .5), (1.5, 72, .5), (2, 76, 1), (3, 81, 1)],
       3: [(0, 72, 1), (1, 74, .5), (1.5, 76, .5), (2, 77, 1), (3, 76, .5), (3.5, 74, .5)],
       4: [(0, 76, 1.5), (1.5, 72, .5), (2, 74, 1), (3, 72, 1)], 5: [(0, 71, 1), (1, 74, 1), (2, 79, 1.5), (3.5, 77, .5)],
       6: [(0, 76, 1), (1, 77, .5), (1.5, 76, .5), (2, 72, 2)], 7: [(0, 74, 1), (1, 76, .5), (1.5, 74, .5), (2, 71, 2)],
       10: [(0, 72, .5), (.5, 74, .5), (1, 76, 1), (2, 81, 1), (3, 79, 1)], 11: [(0, 77, 1), (1, 76, .5), (1.5, 74, .5), (2, 72, 1), (3, 74, 1)],
       12: [(0, 76, 1), (1, 79, 1), (2, 84, 1.5), (3.5, 83, .5)], 13: [(0, 79, 1), (1, 83, 1), (2, 86, 1), (3, 83, 1)],
       14: [(0, 80, .5), (.5, 83, .5), (1, 86, .5), (1.5, 88, .5), (2, 86, .5), (2.5, 83, .5), (3, 80, 1)]}
for c, ac in enumerate(SEQ):
    if ac is None: continue
    b, tr = AC[ac]; t0 = c * 2.; tenso = c in (8, 9); lento = c == 2
    for k in range(8):                                                # baixo e arpejo em colcheias / semicolcheias
        if not lento or k % 4 == 0: por(mus, t0 + k * .25, tri(hz(b + (12 if k % 4 == 3 else 0)), .23, 2.5), .42)
    for k in range(16):
        if lento and k % 2: continue
        m = tr[k % 3] + (12 if k % 8 > 5 else 0); por(mus, t0 + k * .125, quad(hz(m), .11, .125, 16), .075 if not tenso else .055, .35 if k % 2 else -.35)
    for q, m, d in MEL.get(c, []):
        s = quad(hz(m) * (1 + .004 * np.sin(2 * np.pi * 6 * np.arange(int(d * .48 * SR)) / SR)), d * .48, .25, 2.6); por(mus, t0 + q * .5, s, .12); por(mus, t0 + q * .5 + .1875, s, .035, .5)
    if not lento:
        for k in range(4):
            if k % 2 == 0 or tenso: por(mus, t0 + k * .5, filtro(desl(150, 45, .14, .5, 16, .4), 900), .5)
            if k % 2 and not tenso: por(mus, t0 + k * .5, chiado(.13, 9000, d=24), .16)
        for k in range(8): por(mus, t0 + k * .25 + (.125 if tenso else 0), chiado(.035, 22000, d=70), .06, .2)

# ------------------------------------------------------------ efeitos, nos mesmos tempos da imagem
por(efe, 0, desl(900, 260, .25, .25, 1.5), .13)                       # caindo
por(efe, .25, filtro(desl(190, 38, .45, .5, 7, .4), 700), 1.0); por(efe, .25, chiado(.3, 7000, 1200, 12), .55)
por(efe, .3, filtro(chiado(.75, 5200, 2200, 3), 5000), .38)           # arrastando
r = filtro(chiado(1.5, 2400, 3400, .6), 2300); k = np.linspace(-.7, .7, len(r))      # skate vazio passando da esquerda para a direita
for lado in (-1, 1): por(efe, .32, r * np.clip(.5 + lado * k / 1.4, 0, 1) * np.sin(np.linspace(0, np.pi, len(r))), .3, lado)
for k in range(3): por(efe, 1.2 + k * .1, quad(1500, .05, .5, 20), .13)
por(efe, 1.95, desl(400, 1900, .35, .25, 2), .16)                     # scanner
s = desl(300, 1500, .6, .125, .6); s = s * np.sign(np.sin(np.arange(len(s)) / SR * 2 * np.pi * 27)); por(efe, 2.35, s, .13); por(efe, 2.35, chiado(.6, 3000, 14000, 1), .16)
por(efe, 3.05, filtro(desl(60, 95, .65, .5, .5), 420), .3)            # asfalto descendo
por(efe, 3.65, filtro(desl(120, 34, .4, .5, 7), 600), .8)
for k in range(17): por(efe, 3.68 + k * .076, filtro(chiado(.085, 2400 + rng.uniform(-900, 1600), 1100, 14), 4200), .5, rng.uniform(-.4, .4))
por(efe, 5.0, desl(120, 420, .4, .25, 3), .1)
for k in range(24): t = 5.1 + 1.7 * k / 24; f = 260 + k * 11 + rng.uniform(-30, 30); por(efe, t, desl(f, f * 1.8, .06, .5, 25), .12, rng.uniform(-.6, .6))   # sangue borbulhando
for k in range(5): por(efe, 5.9 + k * .27, desl(620, 380, .09, .125, 9), .09, .4 * (-1) ** k)      # bactérias
n = int(1.95 * SR); w = filtro(rng.uniform(-1, 1, n), 3400) * np.interp(np.arange(n) / n, [0, .15, .75, 1], [0, 1, .8, 0]) * (1 + .35 * np.sin(np.arange(n) / SR * 2 * np.pi * 5)); por(efe, 7.55, np.round(w * 12) / 12, .42)
for k in range(20): f = rng.uniform(700, 1700); por(efe, 7.8 + k * .08, desl(f, f * 1.7, .045, .5, 30), .07, rng.uniform(-.7, .7))
for k in range(18): por(efe, 9.4 + k * .075, quad(hz(76 + [0, 3, 7, 12][k % 4]), .05, .25, 30), .085, rng.uniform(-.5, .5))       # plaquetas
for k in range(11): por(efe, 10.95 + k * .15, desl(1900, 700, .09, .125, 16), .07, rng.uniform(-.6, .6))                        # fios de fibrina
for k in range(9): por(efe, 12.5 + k * .2, filtro(chiado(.05, 3200, 900, 40), 3500), .32, rng.uniform(-.4, .4))                 # casca secando
for t in (14.6, 15.5): por(efe, t - .05, desl(500, 140, .12, .5, 10), .22); por(efe, t + .08, desl(180, 420, .1, .5, 12), .18)    # nhac
for k in range(4): por(efe, 16.4 + k * .125, quad(880 if k % 2 else 660, .1, .5, 5), .14)                                        # alarme
for k in range(9): por(efe, 16.9 + k * .055, filtro(chiado(.06, 4500 - k * 250, 1800, 18), 6000), .55)                           # rasgando
por(efe, 16.93, desl(880, 110, .6, .5, 2.5), .2); por(efe, 17.35, filtro(desl(160, 40, .4, .5, 7), 700), .8)
for k in range(16): t = 17.75 + 1.3 * k / 16; f = 240 + k * 14; por(efe, t, desl(f, f * 1.8, .06, .5, 25), .11, rng.uniform(-.6, .6))
for k in range(14): por(efe, 19.25 + k * .075, quad(hz(72 + k), .05, .25, 28), .085)
for k in range(12): por(efe, 21.3 + k * .27, quad(hz([72, 74, 76, 79, 81, 84][k % 6] + 12 * (k // 6)), .1, .5, 16), .06, .5 * (-1) ** k)
por(efe, 24.62, quad(hz(84), .1, .25, 10), .13); por(efe, 24.72, quad(hz(91), .3, .25, 7), .13)                                 # fechou
por(efe, 25.05, desl(700, 1300, .5, .125, 3), .09)
por(efe, 25.95, desl(1900, 400, .3, .25, 2), .14)
for k, m in enumerate((79, 83, 86, 91)): por(efe, 26.45 + k * .1, quad(hz(m), .16, .25, 9), .1)
r = filtro(chiado(1.75, 2300, 3600, .15), 2100); por(efe, 27.55, r * np.minimum(1, np.arange(len(r)) / SR / .7), .2)               # rodinhas
por(efe, 29.35, desl(500, 900, .65, .25, .8), .12)                                                                              # voo, emenda no 0

# música abaixa um pouco quando os efeitos batem; calcula em círculo
e = np.abs(efe).max(1); j = int(.12 * SR); c = np.cumsum(np.concatenate([e[-j:], e])); nivel = (c[j:] - c[:-j]) / j
mix = mus * (1 - .45 * np.clip(nivel / .25, 0, 1))[:, None] + efe
tudo = np.concatenate([mix] * 3); tudo = sosfilt(butter(2, 30, 'high', fs=SR, output='sos'), sosfilt(butter(1, 11000, fs=SR, output='sos'), tudo, axis=0), axis=0)
mix = tudo[N:2 * N]; mix = np.tanh(mix * 1.1 / np.percentile(np.abs(mix), 99.7)) * .7
print('emenda: salto', float(np.abs(mix[0] - mix[-1]).max()), ' salto normal (p99)', float(np.percentile(np.abs(np.diff(mix[:, 0])), 99)))


def medir(arq):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(arq), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])


def gravar(x): wavfile.write(PREV / 'som.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
for _ in range(4):                                                    # acerta em -14 LUFS, com teto macio
    gravar(mix); v, _p = medir(PREV / 'som.wav'); mix = np.tanh(mix * 10 ** ((-14 - v) / 20) / .84) * .84
gravar(mix)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(PREV / 'mudo.mp4'), '-i', str(PREV / 'som.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', '30', '-movflags', '+faststart', str(PREV / 'com-som.mp4')], check=True)
print('volume e pico no vídeo:', medir(PREV / 'com-som.mp4'))
for a in range(0, 30, 3): print(f'{a:2d}-{a + 3:2d}s nível', round(float(20 * np.log10(np.sqrt((mix[a * SR:(a + 3) * SR] ** 2).mean()) + 1e-9)), 1), 'dB')
