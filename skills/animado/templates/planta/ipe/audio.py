import os
AQUI = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000; DUR = 36.0; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(9)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
def add(buf, start, sig, g=1.0):          # soma "dando a volta" (loop sem emenda)
    i = int(round(start * SR)) % N
    for k in range(0, len(sig), N):
        seg = sig[k:k + N] * g; j = (i + k) % N
        n1 = min(len(seg), N - j); buf[j:j + n1] += seg[:n1]
        if n1 < len(seg): buf[:len(seg) - n1] += seg[n1:]
def clp(x, f): return lp(np.concatenate([x, x, x]), f)[N:2 * N]
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT   # 15 compassos = 36 s
NB = 15
music = np.zeros(N)
def pluck(f, dur=1.6, bright=1.0):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (3 + h * 2.5)) for h, a in [(1, 1), (2, .45 * bright), (3, .22 * bright), (4, .1 * bright)])
    return s * (1 - np.exp(-tt * 900))
def rhodes(f, dur):
    tt = np.arange(int(dur * SR)) / SR
    env = np.exp(-tt * 1.2) * (1 - np.exp(-tt * 200))
    return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 4)) * env * (1 + .1 * np.sin(2 * np.pi * 4.5 * tt))
def pad(freqs, dur):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) + .5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in freqs)
    env = np.clip(tt / .8, 0, 1) * np.clip((dur - tt) / .8, 0, 1)
    return lp(s * env, 1800)
# D maior pentatônico: Dmaj9 - Bm7 - Gmaj7 - A(add9)
CH = [[50, 57, 61, 64, 66], [47, 54, 57, 62, 66], [43, 50, 54, 59, 62], [45, 52, 57, 59, 64]]
BASS = [38, 35, 31, 33]
#        cresc  cresc  cresc  prim   prim   prim   ver    ver    out    out    out    inv    inv    inv    volta
ARP  = [0,     1,     1,     1,     1,     1,     1,     1,     1,     1,     0,     0,     0,     0,     0]
BEAT_ = [0,    0,     0,     1,     1,     1,     1,     1,     1,     1,     0,     0,     0,     0,     0]
FULL = [0,     0,     1,     1,     1,     1,     1,     1,     1,     1,     1,     1,     1,     0,     0]
PENT = [74, 76, 78, 81, 83, 86, 88]
for b in range(NB):
    ch = CH[b % 4]; t0 = b * BAR
    add(music, t0, pad([midi(n) for n in ch[1:]], BAR + 1.0), .035)
    if FULL[b]:
        for k, n in enumerate(ch[1:]): add(music, t0 + .01 * k, rhodes(midi(n), BAR), .05)
        tt = np.arange(int(BAR * SR)) / SR
        add(music, t0, np.sin(2 * np.pi * midi(BASS[b % 4]) * tt) * np.exp(-tt * .8) * (1 - np.exp(-tt * 150)), .2)
        add(music, t0 + BEAT * 2.5, np.sin(2 * np.pi * midi(BASS[b % 4] + 7) * tt[:int(BEAT * 1.5 * SR)]) * np.exp(-tt[:int(BEAT * 1.5 * SR)] * 2), .12)
    if ARP[b]:
        pat = [0, 2, 1, 3, 2, 4, 3, 1]
        for k in range(8):
            n = ch[1:][pat[k] % 4] + 12
            add(music, t0 + k * BEAT / 2, pluck(midi(n), 1.2, .8), .07 if k % 2 == 0 else .05)
    if BEAT_[b]:
        for k in range(4):
            bt = t0 + k * BEAT
            if k in (0, 2):
                tt = np.arange(int(.3 * SR)) / SR; f = 48 + 80 * np.exp(-tt * 30)
                add(music, bt, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10), .45)
            if k in (1, 3):
                n = int(.2 * SR); tt = np.arange(n) / SR
                add(music, bt, bp(rng.standard_normal(n), 1500, 7000) * np.exp(-tt * 22), .16)
            for h in (0, .62):
                n = int(.05 * SR); tt = np.arange(n) / SR
                add(music, bt + h * BEAT, hp(rng.standard_normal(n), 8000) * np.exp(-tt * 80), .045)
PH = [(0, 3, 1.5), (1.5, 4, .5), (2, 5, 2), (4, 4, 1), (5, 3, 1), (6, 2, 2), (8, 1, 1.5), (9.5, 2, .5), (10, 3, 1),
      (11, 5, 1), (12, 6, 2), (14, 5, 1), (15, 4, 1)]
MEL = []
for b0 in (3, 7):                       # primavera e verão
    for bt, i, d in PH: MEL.append((b0 + bt // 4, bt % 4, i, d))
for bt, i, d in [(0, 4, 2), (2, 3, 1), (3, 1, 1), (4, 2, 3), (8, 1, 2), (10, 0, 1), (11, 1, 1), (12, 2, 4)]:
    MEL.append((8 + bt // 4, bt % 4, i, d))   # outono, mais triste
for bt, i, d in [(0, 6, 3), (4, 5, 3), (8, 4, 3), (12, 2, 4)]:
    MEL.append((11 + bt // 4, bt % 4, i, d))  # inverno: sininhos espaçados
for b, bt, i, d in MEL:
    add(music, b * BAR + bt * BEAT, pluck(midi(PENT[i]), d * BEAT + 1.2, 1.2), .09)
win_k = np.exp(-((t - 28.5) / 3.5) ** 2)
music = clp(music, 9000) * (1 - .25 * win_k) + clp(music, 1800) * .25 * win_k
# ---------- efeitos ----------
sfx = np.zeros(N)
last = -1
for ct in np.load(AQUI + '/out2/char_t.npy'):
    if ct - last < .035: continue
    last = ct; n = int(.03 * SR); tt = np.arange(n) / SR
    c = bp(rng.standard_normal(n), 1800, 6500) * np.exp(-tt * 260) + np.sin(2 * np.pi * rng.uniform(900, 1400) * tt) * np.exp(-tt * 400) * .3
    add(sfx, ct, c, rng.uniform(.05, .085))
for k in range(90):
    tt0 = 31.8 + 3.1 * k / 90; n = int(.02 * SR); tt = np.arange(n) / SR
    add(sfx, tt0, bp(rng.standard_normal(n), 2500, 7000) * np.exp(-tt * 300), .04)
def shimmer(t0, t1, f0, f1, g):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; u = tt / (t1 - t0)
    fr = f0 + (f1 - f0) * u
    s_ = np.sin(2 * np.pi * np.cumsum(fr) / SR) * .3 + np.sin(2 * np.pi * np.cumsum(fr * 1.5) / SR) * .15
    s_ = s_ * (.5 + .5 * np.sin(2 * np.pi * 9 * tt)) + bp(rng.standard_normal(n), 3000, 9000) * .25
    add(sfx, t0, s_ * np.sin(np.pi * u) ** 1.5, g)
def noise_bed(t0, dur, a, b, g, wob=.4):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = bp(rng.standard_normal(n), a, b) * (.6 + .4 * np.sin(2 * np.pi * wob * tt))
    add(sfx, t0, w * np.sin(np.pi * tt / dur) ** 2, g)
shimmer(.5, 5.0, 300, 900, .05)
n = int(2.3 * SR); tt = np.arange(n) / SR
add(sfx, 5.0, lp(rng.standard_normal(n), 160, 4) * np.sin(np.pi * tt / 2.3) * 1.4, .25)
fl = np.sort(np.load(AQUI + '/out2/fl_in.npy'))
for ft in fl[::max(1, len(fl) // 46)]:
    add(sfx, ft, pluck(midi(PENT[rng.integers(2, 7)] + 12), .9, .4), .035)
for k in range(40):                                  # grilos no verão
    tt0 = 13.8 + k * .14 + rng.uniform(0, .05); n = int(.06 * SR); tt = np.arange(n) / SR
    if rng.random() < .55:
        add(sfx, tt0, np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 60 * tt) > 0) * np.exp(-tt * 30), .012)
for k in range(60):
    tt0 = 14.0 + rng.uniform(0, 5); n = int(.05 * SR); tt = np.arange(n) / SR
    add(sfx, tt0, np.sin(2 * np.pi * 4500 * tt) * (np.sin(2 * np.pi * 55 * tt) > 0) * np.exp(-tt * 40), .01)
noise_bed(19.5, 6.5, 300, 2000, .10)                 # vento de outono
fo = np.sort(np.load(AQUI + '/out2/fl_out.npy'))
for ft in fo[::max(1, len(fo) // 60)]:               # folhas secas estalando
    n = int(.04 * SR); tt = np.arange(n) / SR
    add(sfx, ft, bp(rng.standard_normal(n), 2000, 8000) * np.exp(-tt * 120), .03)
noise_bed(25.3, 6.8, 600, 3500, .07, .25)            # vento frio
for k in range(18):                                  # brilhos de neve
    add(sfx, 25.8 + rng.uniform(0, 5.5), pluck(midi(PENT[rng.integers(3, 7)] + 24), 1.2, .2), .018)
for ts_, nn in [(7.5, 81), (13.5, 83), (19.5, 78), (25.5, 86)]:   # sino de troca de estação
    add(sfx, ts_ - .05, pluck(midi(nn), 2.2, .5) + pluck(midi(nn + 7), 2.2, .3) * .6, .07)
n = int(3.1 * SR); tt = np.arange(n) / SR; u = tt / 3.1
add(sfx, 31.8, bp(rng.standard_normal(n), 600, 5000) * u ** 2 * np.clip((1 - u) / .05, 0, 1), .12)
shimmer(33.0, 35.1, 900, 300, .05)
add(sfx, 35.35, pluck(midi(86), 2.5, .5) + pluck(midi(93), 2.5, .3) * .6, .07)
# ducking da música sob o rebobinar
duck = 1 - .45 * np.exp(-((t - 33.5) / 1.4) ** 2)
mix = music * duck + sfx
mix = clp(mix, 14000)
mix /= np.max(np.abs(mix)) / .9
st = np.stack([mix, mix], 1); d = int(.011 * SR)
st[:, 1] = np.roll(mix, d) * .18 + mix * .82          # estéreo com volta (sem emenda)
wavfile.write(AQUI + '/out2/audio.wav', SR, (st * 32767).astype(np.int16))
print('ok')
