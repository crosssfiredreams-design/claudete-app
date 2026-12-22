"""Trilha chiptune + motor rotativo sintetizado + efeitos 8-bit, a partir de out/events.json"""
import json, math, tempfile
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.gettempdir()
import numpy as np
from scipy.signal import butter, sosfilt, lfilter
from scipy.io import wavfile

SR = 44100
OUTK = [(0, 0), (4.9, 4.9), (8.6, 6.4), (9.1, 6.9), (14.2, 12.0), (16.6, 13.3), (26.2, 22.9), (30.2, 25.85),
        (36.65, 32.3), (38.4, 33.6), (42.3, 35.0)]
DUR = OUTK[-1][0]; N = int(SR * DUR); t = np.arange(N) / SR
KO = np.array([a for a, b in OUTK]); KV = np.array([b for a, b in OUTK])
vis = np.interp(t, KO, KV)
def v2o(v): return float(np.interp(v, KV, KO))
rng = np.random.default_rng(7)
D = json.load(open(AQUI + '/out/events.json'))
EV, CURVE = D['events'], D['curve']
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def add(buf, start, sig, g=1.0):
    i = int(start * SR)
    if i < 0 or i >= len(buf): return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def sq(f, dur, duty=0.5, dec=6.0, att=0.004):
    tt = np.arange(int(dur * SR)) / SR
    ph = (f * tt) % 1
    s = np.where(ph < duty, 1.0, -1.0)
    return s * np.exp(-tt * dec) * np.clip(tt / att, 0, 1)

# curvas por amostra
ct = np.array([c[0] for c in CURVE]); crate = np.array([c[1] for c in CURVE]); crpm = np.array([c[2] for c in CURVE])
scn = [c[3] for c in CURVE]
fps = 30
rpm = np.interp(vis, ct, crpm)
mult = np.interp(vis, ct, crate) / 0.55
realtime = np.array([1.0 if (s == 'car' or m > 20) else 0.0 for s, m in zip(scn, crate / 0.55)])
rt = np.interp(vis, ct, realtime)
rt = lp(rt, 6, 1)
in_car = np.interp(vis, ct, np.array([1.0 if s == 'car' else 0.0 for s in scn]))

# ---------------- motor rotativo (2 rotores: 2 explosões por volta do eixo) ----------------
ffire = rpm / 60 * 2
ph = np.cumsum(ffire / SR)
jit = lp(rng.standard_normal(N), 8) * 0.9            # irregularidade do "braap"
wrap = np.diff(np.floor(ph), prepend=0) > 0
exc = np.zeros(N); idx = np.where(wrap)[0]
amp = 1 + 0.35 * jit[idx] + 0.25 * rng.standard_normal(len(idx))
exc[idx] = amp
# pulso -> ressonâncias do escapamento
body = lfilter([1], [1, -1.80 * math.cos(2 * math.pi * 95 / SR), 0.81], exc)
reso = bp(exc, 160, 600, 2) * 6 + bp(exc, 700, 1800, 2) * 2.0
saw = 2 * (ph % 1) - 1
tone = lp(saw, 900) * 0.25 + lp(np.sign(np.sin(2 * np.pi * ph * 0.5)), 400) * 0.12
noise = bp(rng.standard_normal(N), 300, 3000) * (0.4 + 0.6 * np.exp(-((ph % 1) * 6)))
engine = body * 0.05 + reso * 0.22 + tone + noise * 0.18
engine = lp(engine, 4500)
engine /= np.percentile(np.abs(engine), 99.5)
load = np.clip((rpm - 1000) / 7000, 0, 1)
engine *= (0.35 + 0.65 * load) * rt
# turbo assobiando (sobe com a rotação nas partes em tempo real)
tphase = np.cumsum((1800 + 7000 * load ** 1.6) / SR)
turbo = np.sin(2 * np.pi * tphase) * load ** 2 * rt * 0.05 + bp(rng.standard_normal(N), 4000, 9000) * load ** 2 * rt * 0.015

# zumbido grave em câmera lenta
slow = 1 - rt
drone = (lp(rng.standard_normal(N), 70, 2) * 5 + np.sin(2 * np.pi * 41 * t) * 0.35 + np.sin(2 * np.pi * 61.5 * t) * 0.12)
drone *= slow * 0.16

# ---------------- trilha chiptune (137,14 bpm = 80 tempos em 35 s, fecha o loop) ----------------
music = np.zeros(N)
BEAT = DUR / 96; STEP = BEAT / 4
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (55, [55, 59, 62]), (52, [52, 55, 59])]   # Am F G Em
lead_pat = [0, 2, 1, 2, 0, 2, 1, 2, 0, 2, 1, 2, 0, 1, 2, 1]
mel = {0: [76, 0, 74, 72, 0, 74, 76, 79], 1: [77, 0, 76, 74, 0, 72, 69, 72], 2: [74, 0, 71, 74, 0, 79, 78, 74], 3: [71, 0, 74, 76, 0, 79, 76, 74]}
for bar in range(24):
    root, ch = prog[bar % 4]
    for s in range(16):
        st = bar * 4 * BEAT + s * STEP
        n = ch[lead_pat[s]] + 12
        add(music, st, sq(midi(n), STEP * 0.95, 0.25, 14), 0.045)        # arpejo
        if s % 4 == 0:
            add(music, st, sq(midi(root - 12), BEAT * 0.9, 0.5, 3), 0.07)  # baixo
        if s % 2 == 1:
            add(music, st, sq(midi(root - 12 + 7), STEP * 0.9, 0.5, 9), 0.035)
    if bar >= 2:
        for k, n in enumerate(mel[bar % 4]):
            if n: add(music, bar * 4 * BEAT + k * BEAT / 2, sq(midi(n), BEAT * 0.45, 0.125, 4), 0.04)
    for b in range(4):   # bateria 8-bit
        st = bar * 4 * BEAT + b * BEAT
        kt = np.arange(int(0.18 * SR)) / SR
        kick = np.sin(2 * np.pi * np.cumsum(55 + 140 * np.exp(-kt * 40)) / SR) * np.exp(-kt * 14)
        if b in (0, 2): add(music, st, kick, 0.22)
        if b in (1, 3):
            sn = rng.standard_normal(int(0.12 * SR)) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30)
            add(music, st, bp(sn, 800, 5000), 0.10)
        for h in (0, 0.5):
            hh = hp(rng.standard_normal(int(0.03 * SR)), 7000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 120)
            add(music, st + h * BEAT, hh, 0.05)
music = lp(music, 9000)
# música mais alta na câmera lenta, mais baixa sob o motor
music *= (0.55 + 0.45 * slow)

# ---------------- efeitos ----------------
sfx = np.zeros(N)
def pum(g):
    n = int(0.55 * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-tt * 18)) / SR) * np.exp(-tt * 6)
    crack = lp(rng.standard_normal(n), 1500) * np.exp(-tt * 22)
    bit = np.round(lp(rng.standard_normal(n), 900) * 4) / 4 * np.exp(-tt * 10)    # crocância 8-bit
    return (sub * 1.0 + crack * 0.6 + bit * 0.25) * g
def whoosh():
    n = int(0.6 * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    for k in range(6):
        a, b = int(k * n / 6), int((k + 1) * n / 6)
        f = 400 + 3000 * (k / 6)
        out[a:b] = bp(x, f, f * 2.2)[a:b]
    return out * np.sin(np.pi * tt / 0.6) ** 2
for (et, kind, val) in [(v2o(e[0]), e[1], e[2]) for e in EV]:
    if kind == 'pum':
        g = 0.9 if val < 1.2 else 0.65 if val < 3 else 0.45
        add(sfx, et, pum(g), 0.55)
    elif kind == 'key':
        add(sfx, et, sq(rng.choice([1320, 1480, 1560]), 0.028, 0.5, 60), 0.035)
    elif kind == 'x2':
        for k, n in enumerate([72, 76, 79, 84]):
            add(sfx, et + k * 0.045, sq(midi(n), 0.06, 0.25, 20), 0.06)
        add(sfx, et, whoosh(), 0.25)
    elif kind == 'blip':
        add(sfx, et, sq(midi(84), 0.05, 0.5, 30), 0.05); add(sfx, et + 0.05, sq(midi(91), 0.07, 0.5, 30), 0.05)
    elif kind == 'whoosh':
        add(sfx, et - 0.2, whoosh(), 0.45)
    elif kind == 'shift':
        n = int(0.45 * SR); tt = np.arange(n) / SR
        pssh = hp(rng.standard_normal(n), 2500) * np.exp(-tt * 7) * np.clip(tt / 0.01, 0, 1)
        add(sfx, et, pssh, 0.10)
        add(sfx, et, sq(180, 0.03, 0.5, 80), 0.08)
    elif kind == 'title':
        for n in (69, 72, 76, 81):
            add(sfx, et, sq(midi(n), 0.35, 0.25, 5), 0.03)

# vento e asfalto nas cenas do carro andando
car_s = lp(in_car, 4, 1)
wn = rng.standard_normal(N)
gust = 0.7 + 0.3 * np.sin(2 * np.pi * 0.37 * t) + 0.15 * np.sin(2 * np.pi * 1.9 * t)
lamp = 0.75 + 0.25 * np.cos(2 * np.pi * (4.2 / 0.65) * t)    # luminárias passando
wind = (bp(wn, 250, 1800) * 0.7 + hp(wn, 3000) * 0.15) * gust * lamp
tyre = lp(rng.standard_normal(N), 160, 2) * 2.0
mix_amb = (wind * 0.11 + tyre * 0.06) * car_s
# ---- gravação real do RX-7 (CC BY 3.0, Taz Ringer via Wikimedia Commons) nas partes em tempo real ----
_sr, rec = wavfile.read(AQUI + '/assets/rx7_real.wav'); rec = rec.astype(float) / 32768
rec = hp(rec, 30)
real = np.zeros(N); cover = np.zeros(N)
SEGS = [  # (início no vídeo, fim no vídeo, início na gravação)
    (0.0, 2.45, 71.3),     # carro arrancando
    (2.45, 4.85, 90.2),    # zoom no capô, ainda acelerando
    (4.85, 8.75, 125.5),   # motor a 8.000 rpm: braap
    (22.6, 26.05, 112.5),  # 1X de novo: aceleradas
    (32.25, 36.7, 159.0),  # pé no fundo com trocas de marcha
    (36.7, 42.3, 146.3),   # volta para o carro
]
fd = int(0.07 * SR)
for a, b, src in SEGS:
    i, j = int(a * SR), int(b * SR); k = int(src * SR)
    seg = rec[k:k + (j - i)].copy()
    seg /= np.sqrt(np.mean(seg ** 2)) + 1e-9
    env = np.ones(len(seg)); env[:fd] = np.linspace(0, 1, fd); env[-fd:] = np.linspace(1, 0, fd)
    if a == 0.0: env[:fd] = 1
    if b == DUR: env[-fd:] = 1
    real[i:j] += seg * env; cover[i:j] = np.maximum(cover[i:j], env)
cover = lp(cover, 20, 1)
_s2, nar = wavfile.read(AQUI + '/assets/narr.wav'); nar = nar.astype(float) / 32768
voice = np.zeros(N)
LINES = [  # (início no vídeo, início na fala, fim na fala, velocidade)
    (0.15, 0.10, 2.40, 1.0), (2.50, 2.56, 5.28, 1.0), (4.85, 5.40, 9.85, 1.15), (8.70, 10.03, 15.80, 1.0),
    (14.30, 15.88, 18.40, 1.1), (16.55, 18.66, 21.68, 1.0), (22.30, 21.88, 24.72, 1.0), (26.20, 24.98, 28.88, 1.0),
    (30.30, 28.92, 31.15, 1.0), (32.45, 31.30, 32.88, 1.0), (38.56, 33.05, 36.80, 1.0)]
import subprocess, os
for k, (at, a, b, sp) in enumerate(LINES):
    seg = nar[int(a * SR):int(b * SR)]
    if sp != 1.0:
        wavfile.write(TMP + '/l.wav', SR, (seg * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', TMP + '/l.wav', '-af', f'atempo={sp}', TMP + '/l2.wav'])
        seg = wavfile.read(TMP + '/l2.wav')[1].astype(float) / 32768
    f = int(0.02 * SR); seg = seg.copy(); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    add(voice, at, seg)
voice = hp(voice, 80)
voice /= np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) + 1e-9
act = lp((np.abs(voice) > 0.02).astype(float), 3, 1); act = np.clip(act * 3, 0, 1)
duck = 1 - 0.70 * act          # ~ -8 dB embaixo da voz
mix = engine * 0.42 * (1 - cover) + real * 0.16 + turbo * (1 - 0.6 * cover) + drone + music * (1 - 0.35 * cover) + sfx + mix_amb * 0.6
rest_ = mix * duck; voice_ = voice * 0.22
np.save(TMP + '/rest.npy', rest_); np.save(TMP + '/voice.npy', voice_)
mix = rest_ + voice_
mix = lp(hp(mix, 25), 15000)
mix /= np.max(np.abs(mix)) / 0.9
r = int(0.01 * SR); mix[:r] *= np.linspace(0, 1, r); mix[-r:] *= np.linspace(1, 0, r)
st = np.stack([mix, mix], 1); d = int(0.011 * SR); st[d:, 1] = mix[d:] * 0.82 + mix[:-d] * 0.18
wavfile.write(AQUI + '/out/audio_narr.wav', SR, (st * 32767).astype(np.int16))
print('ok')
