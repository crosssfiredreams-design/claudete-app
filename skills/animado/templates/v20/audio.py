# Trilha original + efeitos (buffer circular: o som emenda no loop)
import sys, math, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def make(name):
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit
    m, v = kit.load(name); S = m.S; D = S['dur']; N = int(SR * D); t = np.arange(N) / SR
    rng = np.random.default_rng(abs(hash(name)) % 2 ** 32)
    def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
    def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
    def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
    def clp(x, f): return lp(np.concatenate([x, x, x]), f)[N:2 * N]
    def add(buf, start, sig, g=1.0):
        i = int(round(start * SR)) % N
        for k in range(0, len(sig), N):
            seg = sig[k:k + N] * g; j = (i + k) % N; n1 = min(len(seg), N - j); buf[j:j + n1] += seg[:n1]
            if n1 < len(seg): buf[:len(seg) - n1] += seg[n1:]
    def env_t(d): return np.arange(int(d * SR)) / SR
    # ---- instrumentos ----
    def piano(f, d=2.0, vel=1.):
        tt = env_t(d)
        s = sum(a * np.sin(TAU * f * h * (1 + .0004 * h * h) * tt) * np.exp(-tt * (1.1 + h * .9)) for h, a in [(1, 1), (2, .5), (3, .25), (4, .12)])
        return (s + .3 * np.sin(TAU * f * tt) * np.exp(-tt * .4)) * (1 - np.exp(-tt * 600)) * vel
    def rhodes(f, d=2.0, vel=1.):
        tt = env_t(d)
        return (np.sin(TAU * f * tt) + .3 * np.sin(TAU * 2 * f * tt) * np.exp(-tt * 4)) * np.exp(-tt * 1.3) * (1 - np.exp(-tt * 200)) * (1 + .1 * np.sin(TAU * 4.5 * tt)) * vel
    def pluck(f, d=1.4, vel=1.):
        tt = env_t(d)
        return sum(a * np.sin(TAU * f * h * tt) * np.exp(-tt * (3 + h * 2.5)) for h, a in [(1, 1), (2, .45), (3, .22), (4, .1)]) * (1 - np.exp(-tt * 900)) * vel
    def chip(f, d=.5, vel=1.):
        tt = env_t(d + .15); ph = np.cumsum(np.full(len(tt), f)) / SR
        sq = np.where((ph % 1) < .25, 1., -1.)
        e = np.clip(tt / .005, 0, 1) * np.where(tt < d, np.exp(-tt * 1.5), np.exp(-d * 1.5) * np.exp(-(tt - d) * 25))
        return lp(sq * e, 3500) * .6 * vel
    def pad(freqs, d):
        tt = env_t(d)
        s = sum(np.sin(TAU * f * tt + rng.uniform(0, 6)) + .5 * np.sin(TAU * f * 1.004 * tt) for f in freqs)
        return lp(s * np.clip(tt / 1.0, 0, 1) * np.clip((d - tt) / 1.0, 0, 1), 1600)
    TAU = 2 * math.pi
    M = S['music']; INST = {'piano': piano, 'rhodes': rhodes, 'pluck': pluck, 'chip': chip}[M.get('inst', 'piano')]
    bars = max(4, round(D * M.get('bpm', 96) / 240)); BAR = D / bars; BEAT = BAR / 4
    root = M.get('root', 57); minor = M.get('mode', 'maj') == 'min'
    prog = ([[0, 3, 7, 10], [-4, 0, 3, 7], [3, 7, 10, 14], [-2, 2, 5, 9]] if minor else
            [[0, 4, 7, 11], [7, 11, 14, 17], [9, 12, 16, 19], [5, 9, 12, 16]])
    if M.get('prog') == 'b': prog = prog[::-1] if not minor else [[0, 3, 7, 10], [5, 8, 12, 15], [-2, 2, 5, 9], [-4, 0, 3, 7]]
    scale = [0, 3, 5, 7, 10, 12, 15, 17] if minor else [0, 2, 4, 7, 9, 12, 14, 16]
    ph = S['phases']; inten = M.get('inten', [1] * len(ph))
    def lvl(tt):
        for (nm, a, b, c), lv in zip(ph, inten):
            if a <= tt < b: return lv
        return inten[-1]
    music = np.zeros(N); off = M.get('off', 0.)
    for b in range(bars):
        t0 = off + b * BAR; ch = prog[b % 4]; L = lvl(t0 + .01)
        add(music, t0, pad([midi(root + n) for n in ch[1:]], BAR + 1.0), .03)
        if L >= 1:
            add(music, t0, INST(midi(root - 12 + ch[0]), BAR + .5, .9), .07)
            pat = [1, 2, 3, 2, 1, 3, 2, 3]
            for k in range(8): add(music, t0 + k * BEAT / 2, INST(midi(root + 12 + ch[pat[k]]), 1.2, .6 if k % 2 else .75), .045)
        if L >= 2 and M.get('drums', True):
            for k in range(4):
                bt = t0 + k * BEAT
                if k in (0, 2):
                    tt = env_t(.33); f = 46 + 75 * np.exp(-tt * 28)
                    add(music, bt, np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt * 9), .4)
                if k in (1, 3):
                    n = int(.25 * SR); tt = env_t(.25)
                    add(music, bt, bp(rng.standard_normal(n), 1000, 6000) * np.exp(-tt * 16), .12)
                n = int(.05 * SR); add(music, bt + BEAT / 2, hp(rng.standard_normal(n), 8000) * np.exp(-env_t(.05) * 80), .035)
            tt = env_t(BAR); add(music, t0, np.sin(TAU * midi(root - 24 + ch[0]) * tt) * np.exp(-tt * .7) * (1 - np.exp(-tt * 150)), .18)
        if L >= 2 or (L >= 1 and M.get('mel1')):
            for k in range(4):
                if rng.random() < .65:
                    nn = root + 12 + scale[rng.integers(0, len(scale))]
                    add(music, t0 + k * BEAT + (BEAT / 2 if rng.random() < .3 else 0), INST(midi(nn), BEAT * 1.6 + .8, .8), .07)
    music = clp(music, M.get('lp', 9000))
    # ---- efeitos ----
    sfx = np.zeros(N)
    def tick(t0, g):
        n = int(.025 * SR); tt = env_t(.025)
        add(sfx, t0, bp(rng.standard_normal(n), 2000, 7000) * np.exp(-tt * 280) + np.sin(TAU * rng.uniform(1000, 1500) * tt) * np.exp(-tt * 400) * .3, g)
    last = -1
    for c in v.click_times():
        if c - last > .035: tick(c, .05); last = c
    for k in range(60): tick(v.ERASE[0] + (v.ERASE[1] - v.ERASE[0]) * k / 60, .03)
    for i, (nm, a, b, c) in enumerate(ph[1:], 1):
        nn = root + 24 + scale[(i * 2) % len(scale)]
        add(sfx, a - .03, pluck(midi(nn), 2.0, .6) + pluck(midi(nn + 7), 2.0, .4), .045)
    def noise(d, a, b): return bp(rng.standard_normal(int(d * SR)), a, b)
    for ev in S.get('sfx', []):
        k, t0 = ev[0], ev[1]; d = ev[2] if len(ev) > 2 else 1.; g = ev[3] if len(ev) > 3 else 1.
        tt = env_t(d); u = tt / d
        if k == 'whoosh': add(sfx, t0, noise(d, 400, 4000) * np.sin(np.pi * u) ** 2, .12 * g)
        elif k == 'rise': add(sfx, t0, noise(d, 300, 6000) * u ** 2 * np.clip((1 - u) / .05, 0, 1), .12 * g)
        elif k == 'boom':
            f = 40 + 60 * np.exp(-tt * 8)
            add(sfx, t0, (np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt * 3) + lp(rng.standard_normal(len(tt)), 300) * np.exp(-tt * 4) * 2), .35 * g)
        elif k == 'rumble': add(sfx, t0, lp(rng.standard_normal(len(tt)), 140, 4) * np.sin(np.pi * u) * 3, .35 * g)
        elif k == 'wind': add(sfx, t0, noise(d, 300, 1800) * (.6 + .4 * np.sin(TAU * .35 * tt)) * np.sin(np.pi * u) ** 2, .09 * g)
        elif k == 'rain': add(sfx, t0, hp(rng.standard_normal(len(tt)), 2500) * np.sin(np.pi * u) ** .5, .05 * g)
        elif k == 'fire':
            base = lp(rng.standard_normal(len(tt)), 600) * .6
            cr = np.zeros(len(tt)); idx = rng.integers(0, len(tt), int(d * 30)); cr[idx] = rng.uniform(-1, 1, len(idx))
            add(sfx, t0, (base + hp(cr, 2000) * 3) * np.sin(np.pi * u) ** .3, .08 * g)
        elif k == 'sparkle':
            for j in range(int(d * 6)): add(sfx, t0 + rng.uniform(0, d), pluck(midi(root + 36 + scale[rng.integers(0, 8)]), .8, .3), .03 * g)
        elif k == 'pop':
            add(sfx, t0, np.sin(TAU * (300 + 900 * np.exp(-tt[:4800] * 40)) * tt[:4800]) * np.exp(-tt[:4800] * 30), .12 * g)
        elif k == 'bell': add(sfx, t0, piano(midi(root + 31), 2.5, .5) + piano(midi(root + 36), 2.5, .4), .06 * g)
        elif k == 'beat':
            f = 50 + 40 * np.exp(-tt[:9600] * 30)
            add(sfx, t0, np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt[:9600] * 14), .5 * g)
        elif k == 'thunder':
            add(sfx, t0, (hp(rng.standard_normal(len(tt)), 1500) * np.exp(-tt * 12) * 2 + lp(rng.standard_normal(len(tt)), 120, 4) * np.exp(-tt * 1.2) * 4), .25 * g)
        elif k == 'splash': add(sfx, t0, noise(d, 800, 7000) * np.exp(-tt * 5), .2 * g)
        elif k == 'engine':
            f0 = ev[4] if len(ev) > 4 else 60
            ph_ = np.cumsum(f0 * (1 + .3 * np.sin(TAU * .2 * tt))) / SR
            add(sfx, t0, lp(np.sign(np.sin(TAU * ph_)) * .5 + rng.standard_normal(len(tt)) * .2, 500) * np.sin(np.pi * u) ** .5, .12 * g)
        elif k == 'bubble':
            for j in range(int(d * 5)):
                tb = rng.uniform(0, d); fb = rng.uniform(400, 1200); tq = env_t(.06)
                add(sfx, t0 + tb, np.sin(TAU * fb * (1 + 3 * tq) * tq) * np.exp(-tq * 60), .05 * g)
        elif k == 'heart':
            for off2, gg in ((0, 1), (.16, .7)):
                tq = env_t(.2); f = 45 + 30 * np.exp(-tq * 25)
                add(sfx, t0 + off2, np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tq * 18), .5 * g * gg)
    duck = np.ones(N)
    for dk in S.get('duck', []): duck *= 1 - dk[2] * np.exp(-((t - dk[0]) / dk[1]) ** 2)
    def fin(x):
        x = clp(x, 15000); x /= np.max(np.abs(x)) / .9
        return np.stack([x, np.roll(x, int(.011 * SR)) * .18 + x * .82], 1)
    os.makedirs(kit.ROOT + f'out/{name}', exist_ok=True)
    wavfile.write(kit.ROOT + f'out/{name}/audio.wav', SR, (fin(music * duck + sfx * M.get('sfxg', 1.)) * 32767).astype(np.int16))

if __name__ == '__main__':
    make(sys.argv[1])
