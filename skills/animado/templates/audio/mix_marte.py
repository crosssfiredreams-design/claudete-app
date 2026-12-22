# Mix do #12 "Imortal em Marte": narração (só ganho) + trilha original (abaixa sob a voz) + efeitos por cena.
import json, os
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from dsp import SR, ns, dbg, rng, st, place, read_wav, write_wav, integrated, lp, hp, bp, fades, pan, colored
from instruments import pluck, brush, glock, timpani, pad, triangle, m2f, snare
from sfx_gen import whoosh

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DUR = 5132 / 30; N = ns(DUR)
voice, sr = read_wav(os.path.join(ROOT, "voice.wav")); voice = st(voice)[:, :N]
voice = np.pad(voice, ((0, 0), (0, max(0, N - voice.shape[1]))))
words = json.load(open(os.path.join(ROOT, "words.json"), encoding="utf8"))
R = rng(12)
T = lambda d: np.arange(ns(d)) / SR

# ------------------------------------------------ trilha: pad espacial + pizzicato curioso (100 bpm), muda por trecho
music = np.zeros((2, N)); beat = 60 / 100; bar = 4 * beat
sections = [  # (início, fim, acorde raiz midi, clima)
    (0, 15.2, "space"), (15.2, 26.4, "tense"), (26.4, 38.0, "sad"), (38.0, 48.1, "light"), (48.1, 55.8, "sad"),
    (55.8, 79.2, "fun"), (79.2, 91.4, "night"), (91.4, 102.7, "fun"), (102.7, 122.5, "warm"), (122.5, 131.8, "tense"),
    (131.8, 155.8, "fun"), (155.8, 162.7, "fun"), (162.7, DUR, "sad"),
]
CH = {"space": [57, 60, 64, 67], "tense": [57, 60, 63, 66], "sad": [57, 60, 64, 65], "light": [60, 64, 67, 71], "fun": [62, 66, 69, 73], "night": [55, 59, 62, 66], "warm": [53, 57, 60, 64]}
for a, b, mood in sections:
    ch = CH[mood]
    place(music, st(pad([m2f(x) for x in ch], b - a + 0.8, 0.16 if mood != "tense" else 0.2, R, att=0.8, rel=1.0)), a)
    place(music, st(pad([m2f(ch[0] - 12)], b - a + 0.8, 0.12, R, att=0.8, rel=1.0)), a)
    t = a
    while t < b:
        if mood in ("fun", "light", "warm"):
            for i in range(8):
                tt = t + i * beat / 2
                if tt >= b: break
                m = ch[(i * 3) % 4] + (12 if i % 4 == 3 else 0)
                place(music, pan(pluck(m2f(m), 0.28, R, 0.4, 0.6), -0.3 + (i % 2) * 0.6), tt)
            place(music, pan(pluck(m2f(ch[0] - 12), 0.5, R, 0.5, 0.3), 0), t); place(music, pan(pluck(m2f(ch[2] - 12), 0.45, R, 0.5, 0.3), 0), t + 2 * beat)
            place(music, pan(brush(0.25, R), 0.2), t + beat); place(music, pan(brush(0.25, R), 0.2), t + 3 * beat)
        elif mood in ("space", "night", "sad"):
            for i, m in enumerate([ch[3] + 12, ch[2] + 12, ch[1] + 12]):
                if t + i * beat * 1.3 < b: place(music, pan(glock(m2f(m), 0.18, R), -0.2 + 0.2 * i), t + i * beat * 1.3)
        else:
            place(music, st(timpani(m2f(ch[0] - 24), 0.35, R, 1.4)), t)
            place(music, pan(pluck(m2f(ch[0]), 0.3, R, 0.3, 0.4), 0.2), t + beat); place(music, pan(pluck(m2f(ch[0] + 1), 0.3, R, 0.3, 0.4), -0.2), t + 2.5 * beat)
        t += bar
music = lp(music, 8000)
fade = np.ones(N); fade[:ns(0.5)] = np.linspace(0, 1, ns(0.5)); fade[-ns(1.5):] = np.linspace(1, 0, ns(1.5)); music *= fade
spans = []
for w in words:
    if spans and w["s"] - spans[-1][1] < 0.3: spans[-1][1] = w["e"]
    else: spans.append([w["s"], w["e"]])
duck = np.zeros(N)
for a, b in spans: duck[max(0, ns(a - 0.08)):ns(b + 0.12)] = 1
music *= dbg(-3.0 * uniform_filter1d(duck, ns(0.15)))

# ------------------------------------------------ efeitos
sfx = np.zeros((2, N))
def tone(f0, f1, d, amp=0.5, decay=0.2):
    t = T(d); f = np.geomspace(f0, f1, len(t)); return fades(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay) * amp, 0.002, 0.03)
def noise(d, lo, hi, env_tau=0.3, amp=0.5):
    t = T(d); return fades(bp(R.standard_normal(len(t)), lo, hi) * np.exp(-t / env_tau) * amp, 0.003, 0.05)
cuts = [2.85, 6.8, 8.75, 10.76, 12.56, 14.21, 15.22, 17.7, 20.3, 22.3, 25.5, 26.43, 28.8, 33.33, 36.73, 38.05, 40.65, 44.42, 48.08, 50.1, 51.65,
        55.83, 58.27, 59.3, 61.0, 67.5, 69.75, 72.1, 77.4, 79.15, 88.95, 91.38, 94.55, 97.6, 101.6, 102.72, 107.6, 108.77, 115.1, 117, 120.6,
        122.48, 124.3, 131.8, 136.27, 140.4, 143.38, 146.2, 149.5, 153.75, 155.8, 157.45, 158.85, 162.72, 164.7, 166.6]
for i, c in enumerate(cuts): place(sfx, pan(whoosh(0.3, R, peak=0.12, f_lo=500, f_hi=2600, tail=0.12), -0.4 if i % 2 else 0.4), c - 0.12, 0.3)
for c in (6.8, 38.05, 44.42, 155.8, 162.72): place(sfx, st(triangle(0.4, R, 1.0, 1760)), c, 0.5)
# nave passando (2.85-6.8)
place(sfx, st(lp(colored(ns(4.0), R, 1.0), 400) * np.hanning(ns(4.0)) * 0.25), 2.85)
# bandeira fincada / capacete tirado / pacote
place(sfx, st(noise(0.15, 200, 1500, 0.05, 0.8)), 7.3); place(sfx, st(tone(900, 1400, 0.25, 0.25, 0.1)), 9.2); place(sfx, st(noise(0.35, 2000, 7000, 0.1, 0.4)), 10.0)
# alarme + escotilha + ar saindo + puxão
for k in range(8): place(sfx, st(tone(880, 880, 0.22, 0.07, 0.5)), 10.9 + k * 0.5)
place(sfx, st(noise(0.4, 300, 3000, 0.1, 0.35)), 11.1)
place(sfx, st(hp(colored(ns(3.0), R, 0.0), 3000) * np.linspace(0.2, 1, ns(3.0)) * np.hanning(ns(3.0)) * 0.07), 12.2)
place(sfx, pan(whoosh(0.8, R, peak=0.25, f_lo=300, f_hi=2000, tail=0.4), 0.5), 14.2, 0.4)
# queda no chão, vento frio de Marte
place(sfx, st(lp(R.standard_normal(ns(0.3)), 300) * np.exp(-T(0.3) / 0.06)), 15.8, 1.0)
wind = lp(colored(ns(DUR), R, 1.4), 900); wenv = np.zeros(N)
for a, b in [(15.2, 38.0), (44.4, 48.1), (55.8, 79.2), (91.4, 122.5), (131.8, 155.8)]: wenv[ns(a):ns(b)] = 1
wenv = uniform_filter1d(wenv, ns(1.0)); sfx += st(wind * wenv * 0.05)
# bolhas da saliva
for k in range(14): place(sfx, st(tone(600 + R.uniform(0, 600), 1200, 0.06, 0.15, 0.03)), 23.2 + k * 0.18)
# desmaio
place(sfx, st(tone(500, 120, 0.8, 0.35, 0.5)), 25.5)
# acordar / apagar
for c, up in ((27.26, 1), (30.13, 0), (31.13, 1), (31.86, 0), (32.52, 1)): place(sfx, st(tone(300 if up else 500, 500 if up else 250, 0.18, 0.25, 0.1)), c)
# chaleira apitando
t_k = T(5.0); place(sfx, st(np.sin(2 * np.pi * (2100 + 30 * np.sin(2 * np.pi * 6 * t_k)) * t_k) * np.clip((t_k - 1.0) / 1.5, 0, 1) * 0.08), 39.0)
# faísca do rádio e ronco da barriga
for k in range(6): place(sfx, st(noise(0.08, 2000, 8000, 0.02, 0.6)), 49.25 + k * 0.17)
t_g = T(1.2); place(sfx, st(lp(R.standard_normal(len(t_g)), 160) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t_g)) * np.hanning(len(t_g)) * 1.2), 52.0)
place(sfx, st(lp(R.standard_normal(len(t_g)), 140) * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * t_g)) * np.hanning(len(t_g)) * 1.2), 54.6)
# pulos: queda, tombo, poeira, pulo gigante
place(sfx, st(tone(400, 900, 0.5, 0.25, 0.3)), 58.3); place(sfx, st(lp(R.standard_normal(ns(0.4)), 250) * np.exp(-T(0.4) / 0.08) * 1.2), 59.3, 1.0)
place(sfx, st(noise(0.6, 300, 2000, 0.2, 0.3)), 59.9)
place(sfx, st(tone(200, 700, 1.2, 0.3, 0.6)), 61.0)
# bolo sem chama: fósforo riscado que não acende
for c in (72.4, 73.5, 74.6): place(sfx, st(noise(0.25, 1500, 6000, 0.07, 0.6)), c)
# Fobos passando (whoosh grave) e caneta escrevendo
for c in (79.6, 82.2): place(sfx, pan(whoosh(1.6, R, peak=0.8, f_lo=150, f_hi=700, tail=0.6), 0), c, 0.6)
for k in range(10): place(sfx, st(noise(0.09, 2500, 7000, 0.05, 0.25)), 89.2 + k * 0.2)
# neve de gelo seco (cristais)
for k in range(12): place(sfx, pan(glock(m2f(96 + (k % 5)), 0.03, R, 0.4), (k % 3 - 1) * 0.5), 97.8 + k * 0.35)
# robô: motorzinho do mastro, esfregar painéis, risada, grilo no silêncio
place(sfx, st(noise(0.5, 800, 2000, 0.3, 0.2)), 107.7)
for k in range(8): place(sfx, st(noise(0.18, 1500, 5000, 0.08, 0.35)), 115.3 + k * 0.22)
for c in list(np.arange(119.0, 120.5, 0.5)) + list(np.arange(153.9, 155.7, 0.45)): place(sfx, st(tone(4300, 4300, 0.12, 0.06, 0.05) * (1 + np.sin(2 * np.pi * 60 * T(0.12)))), c)
# tempestade
storm = np.zeros(N); storm[ns(108.8):ns(115.1)] = 0.6; storm[ns(122.5):ns(131.8)] = 1
storm = uniform_filter1d(storm, ns(1.2)); sfx += st(lp(colored(ns(DUR), R, 0.8), 1100) * storm * 0.045)
# riscar pedra e pedras
for k in range(10): place(sfx, st(noise(0.12, 1000, 4000, 0.05, 0.3)), 132.1 + k * 0.4)
# resgate: foguete pousando
t_r = T(4.0); place(sfx, st(lp(colored(len(t_r), R, 0.5), 600) * np.clip(1 - (t_r - 3.0), 0, 1) * 0.3), 143.4)
# Terra: camera clicks e flashes
for k in range(12): place(sfx, st(noise(0.05, 3000, 9000, 0.01, 0.5)), 159.0 + k * 0.3 + (k % 3) * 0.07)
# porta e avalanche de boletos
place(sfx, st(tone(300, 220, 0.5, 0.2, 0.3)), 162.9)
t_p = T(3.0); place(sfx, st(bp(R.standard_normal(len(t_p)), 1500, 8000) * np.exp(-t_p / 1.2) * 0.15), 164.4)
place(sfx, st(timpani(m2f(31), 0.5, R, 2.0)), 166.6, 0.4)
sfx *= dbg(-8.0)
duck_s = uniform_filter1d(duck, ns(0.12))
sfx *= dbg(-10.0 * duck_s)

# ------------------------------------------------ níveis
Lv = integrated(voice); music *= dbg((Lv - 13.0) - integrated(music))
mix = voice + music + sfx
g = dbg(-15.0 - integrated(mix)); mix *= g
ceil = dbg(-1.3)
if np.max(np.abs(mix)) > ceil:
    env = np.maximum(1.0, uniform_filter1d(np.max(np.abs(mix), axis=0), ns(0.01)) / ceil)
    env = uniform_filter1d(maximum_filter1d(env, ns(0.02)), ns(0.02)); mix /= env[None, :]
write_wav(os.path.join(ROOT, "mix.wav"), np.clip(mix, -0.98, 0.98))
bed = (music + sfx) * g; vg = voice * g
worst = []
for a in np.arange(0, DUR - 3, 1.5):
    i0, i1 = ns(a), ns(a + 3)
    lv = integrated(vg[:, i0:i1]); lb = integrated(bed[:, i0:i1])
    if np.isfinite(lv) and lv > -40: worst.append((round(lv - lb, 1), round(a, 1)))
worst.sort(); print("menor folga voz-fundo (dB, s):", worst[:6]); print("tempestade:", [w for w in worst if 108 <= w[1] <= 132][:4])
print("voz LUFS", round(Lv, 1), "master dB", round(20 * np.log10(g), 1), "dur", mix.shape[1] / SR)
