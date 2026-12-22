import os
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(AQUI + '/out', exist_ok=True)
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000; DUR = 25.0; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(21)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def clp(x, f): return lp(np.concatenate([x, x, x]), f)[N:2 * N]
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
def add(buf, start, sig, g=1.0):
    i = int(round(start * SR)) % N
    for k in range(0, len(sig), N):
        seg = sig[k:k + N] * g; j = (i + k) % N
        n1 = min(len(seg), N - j); buf[j:j + n1] += seg[:n1]
        if n1 < len(seg): buf[:len(seg) - n1] += seg[n1:]
def piano(f, dur=2.5, vel=1.):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * tt) * np.exp(-tt * (1.1 + h * .9)) for h, a in [(1, 1), (2, .5), (3, .25), (4, .12), (5, .06)])
    s += .3 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * .35)
    return s * (1 - np.exp(-tt * 600)) * vel
def pad(freqs, dur):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) + .5 * np.sin(2 * np.pi * f * 1.004 * tt) for f in freqs)
    return lp(s * np.clip(tt / 1.0, 0, 1) * np.clip((dur - tt) / 1.0, 0, 1), 1500)
BAR = DUR / 11; BEAT = BAR / 4; OFF = 0.84
# Lá maior: F#m - D - A - E
CH = [[42, 54, 57, 61], [38, 54, 57, 62], [45, 52, 57, 61], [40, 52, 56, 59]]
music = np.zeros(N)
PAD = [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
ARP = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0]
BEAT_ = [0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0]
for b in range(11):
    t0 = OFF + b * BAR; ch = CH[b % 4]
    add(music, t0, piano(midi(ch[0] - 12), BAR + 1, .9) + piano(midi(ch[0]), BAR + 1, .5), .09)
    if PAD[b]: add(music, t0, pad([midi(n) for n in ch[1:]], BAR + 1.2), .028)
    if ARP[b]:
        pat = [1, 2, 3, 2, 1, 3, 2, 3]
        for k in range(8):
            add(music, t0 + k * BEAT / 2, piano(midi(ch[pat[k]] + 12), 1.6, .55 if k % 2 else .7), .05)
    if BEAT_[b]:
        for k in range(4):
            bt = t0 + k * BEAT
            if k in (0, 2):
                tt = np.arange(int(.35 * SR)) / SR; f = 45 + 70 * np.exp(-tt * 28)
                add(music, bt, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9), .38)
            if k in (1, 3):
                n = int(.3 * SR); tt = np.arange(n) / SR
                add(music, bt, bp(rng.standard_normal(n), 900, 5000) * np.exp(-tt * 14), .10)
            n = int(.05 * SR); tt = np.arange(n) / SR
            add(music, bt + BEAT / 2, hp(rng.standard_normal(n), 8000) * np.exp(-tt * 80), .03)
SC = [69, 71, 73, 76, 78, 81, 83, 85]
MEL = [(1, 0, 4, 1.5), (1, 1.5, 3, .5), (1, 2, 2, 2), (2, 0, 3, 1), (2, 1, 4, 1), (2, 2, 5, 2),
       (3, 0, 4, 1.5), (3, 1.5, 3, .5), (3, 2, 1, 2), (4, 0, 2, 1), (4, 1, 3, 1), (4, 2, 4, 1), (4, 3, 6, 1),
       (5, 0, 7, 2), (5, 2, 6, 1), (5, 3, 5, 1), (6, 0, 4, 2), (6, 2, 3, 2), (7, 0, 5, 1.5), (7, 1.5, 4, .5),
       (7, 2, 3, 2), (8, 0, 4, 1), (8, 1, 2, 1), (8, 2, 1, 2), (9, 0, 2, 3), (10, 0, 0, 4)]
for b, bt, i, d in MEL:
    add(music, OFF + b * BAR + bt * BEAT, piano(midi(SC[i]), d * BEAT + 1.5, .8), .085)
music = clp(music, 9000)
# ---------- efeitos ----------
sfx = np.zeros(N)
def tick(t0, g):
    n = int(.025 * SR); tt = np.arange(n) / SR
    add(sfx, t0, bp(rng.standard_normal(n), 2000, 7000) * np.exp(-tt * 280) + np.sin(2 * np.pi * rng.uniform(1000, 1500) * tt) * np.exp(-tt * 400) * .3, g)
for k in range(150): tick(.35 + 7.1 * k / 150 + rng.uniform(0, .02), .045)
for k in range(40): tick(21.0 + 1.5 * k / 40, .045)
for k in range(60): tick(23.2 + 1.6 * k / 60, .03)
def whoosh(t0, dur, a, b, g, rev=False):
    n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
    env = np.sin(np.pi * u) ** 2 if not rev else u ** 2 * np.clip((1 - u) / .06, 0, 1)
    nz = bp(rng.standard_normal(n), a, b) * env
    add(sfx, t0, nz, g)
whoosh(.2, 4.2, 500, 4000, .10)                    # palavras voando
for k in range(26):                                 # brilhinhos chegando
    add(sfx, rng.uniform(.8, 4.4), piano(midi(SC[rng.integers(3, 8)] + 12), .8, .3), .03)
n = int(4 * SR); tt = np.arange(n) / SR              # flor abrindo: subida grave
add(sfx, 5.3, lp(rng.standard_normal(n), 220, 4) * np.sin(np.pi * tt / 4) * 1.2 + np.sin(2 * np.pi * 55 * tt) * np.sin(np.pi * tt / 4) * .3, .18)
for t0 in (9.6, 10.2, 13.35, 14.1, 16.3):            # mergulhos da câmera
    whoosh(t0, 1.2, 300, 3500, .12)
add(sfx, 21.15, piano(midi(88), 3, .4) + piano(midi(93), 3, .3), .05)
for k_, nn in enumerate((81, 85, 88, 93)):          # frases acendendo no destaque
    add(sfx, 11.05 + k_ * .07, piano(midi(nn), 2.8, .5), .06)
n = int(2.4 * SR); tt = np.arange(n) / SR
add(sfx, 10.95, hp(rng.standard_normal(n), 5000) * np.sin(np.pi * tt / 2.4) ** 2, .03)
whoosh(23.15, 1.8, 600, 6000, .12, rev=True)        # rebobinando
duck = 1 - .4 * np.exp(-((t - 24.0) / .8) ** 2)
def finish(x, path):
    x = clp(x, 15000); x /= np.max(np.abs(x)) / .9
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .18 + x * .82], 1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
finish(music * duck + sfx, AQUI + '/out/audio_musica.wav')
finish(sfx, AQUI + '/out/audio_efeitos.wav')
print('ok')
