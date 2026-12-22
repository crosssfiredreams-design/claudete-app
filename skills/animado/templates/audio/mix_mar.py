# Mix do 16:9 "E se você fosse imortal… no mar?": voz (só ganho) + trilha original (abaixa sob a voz) + efeitos (-8 dB,
# e mais -10 dB sob a fala). A voz fica sempre por cima (folga medida em janelas de 3 s).
import json, os
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from dsp import SR, ns, dbg, rng, st, place, read_wav, write_wav, integrated, lp, hp, bp, fades, pan, colored
from instruments import pluck, brush, glock, timpani, pad, triangle, m2f, vibes
from sfx_gen import whoosh, splash_big, water_bed, wood_crack, bubbles, babble, hurrah, applause, bird_chirps, creak, timber_tear, clink, breeze

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DUR = 639.0; N = ns(DUR)
voice, sr = read_wav(os.path.join(ROOT, "voice48.wav")); voice = st(voice)[:, :N]
voice = np.pad(voice, ((0, 0), (0, max(0, N - voice.shape[1]))))
words = json.load(open(os.path.join(ROOT, "words.json"), encoding="utf8"))
R = rng(16)
T = lambda d: np.arange(ns(d)) / SR

# ------------------------------------------------ trilha
music = np.zeros((2, N)); beat = 60 / 96; bar = 4 * beat
sec = [(0, 14.4, "warm"), (14.4, 29.9, "tense"), (29.9, 60, "sad"), (60, 76, "light"), (76, 107.8, "warm"), (107.8, 117.7, "fun"),
       (117.7, 130.2, "sad"), (130.2, 171, "light"), (171, 206.6, "warm"), (206.6, 244.5, "sad"), (244.5, 289.6, "fun"), (289.6, 311.8, "tense"),
       (311.8, 340.6, "warm"), (340.6, 349.7, "tense"), (349.7, 371.9, "sad"), (371.9, 390, "warm"), (390, 407.6, "sad"), (407.6, 423.9, "tense"),
       (423.9, 444.6, "fun"), (444.6, 467, "night"), (467, 484.3, "warm"), (484.3, 494.1, "night"), (494.1, 511.9, "light"), (511.9, 540.3, "tense"),
       (540.3, 544.2, "warm"), (544.2, 553.5, "night"), (553.5, 580, "warm"), (580, 590.2, "sad"), (590.2, 603.6, "fun"), (603.6, 617.3, "night"), (617.3, DUR, "warm")]
CH = {"tense": [57, 60, 63, 66], "sad": [57, 60, 64, 65], "light": [60, 64, 67, 71], "fun": [62, 66, 69, 73], "night": [55, 59, 62, 66], "warm": [53, 57, 60, 64]}
for a, b, mood in sec:
    ch = CH[mood]
    place(music, st(pad([m2f(x) for x in ch], b - a + 0.8, 0.16 if mood != "tense" else 0.2, R, att=0.8, rel=1.0)), a)
    place(music, st(pad([m2f(ch[0] - 12)], b - a + 0.8, 0.12, R, att=0.8, rel=1.0)), a)
    t = a
    while t < b:
        if mood in ("fun", "light", "warm"):
            for i in range(8):
                tt_ = t + i * beat / 2
                if tt_ >= b: break
                m = ch[(i * 3) % 4] + (12 if i % 4 == 3 else 0)
                place(music, pan(pluck(m2f(m), 0.26 if mood != "warm" else 0.2, R, 0.4, 0.6), -0.3 + (i % 2) * 0.6), tt_)
            place(music, pan(pluck(m2f(ch[0] - 12), 0.5, R, 0.5, 0.3), 0), t); place(music, pan(pluck(m2f(ch[2] - 12), 0.45, R, 0.5, 0.3), 0), t + 2 * beat)
            if mood == "fun": place(music, pan(brush(0.25, R), 0.2), t + beat); place(music, pan(brush(0.25, R), 0.2), t + 3 * beat)
        elif mood in ("night", "sad"):
            for i, m in enumerate([ch[3] + 12, ch[2] + 12, ch[1] + 12]):
                if t + i * beat * 1.3 < b: place(music, pan(glock(m2f(m), 0.16, R), -0.2 + 0.2 * i), t + i * beat * 1.3)
        else:
            place(music, st(timpani(m2f(ch[0] - 24), 0.35, R, 1.4)), t)
            place(music, pan(pluck(m2f(ch[0]), 0.3, R, 0.3, 0.4), 0.2), t + beat); place(music, pan(pluck(m2f(ch[0] + 1), 0.3, R, 0.3, 0.4), -0.2), t + 2.5 * beat)
        t += bar
music = lp(music, 8000)
fade = np.ones(N); fade[:ns(0.6)] = np.linspace(0, 1, ns(0.6)); fade[-ns(2.0):] = np.linspace(1, 0, ns(2.0)); music *= fade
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
def env_of(segs, smooth=1.0):
    e = np.zeros(N)
    for a, b, g in segs: e[ns(a):ns(b)] = g
    return uniform_filter1d(e, ns(smooth))
# mar (superfície): cama de ondas em quase todo o vídeo
sea_segs = [(0, 20.9, 1), (60, 76.3, 0.6), (92.9, 130.2, 0.8), (130.2, 183.2, 1), (196.2, 241.6, 0.9), (244.5, 255.4, 1), (267.1, 304.7, 1), (308.1, 311.8, 0.7),
            (311.8, 365.7, 0.7), (371.9, 390, 0.4), (407.6, 410.5, 0.8), (413.6, 444.6, 1), (469.1, 474.9, 1), (494.1, 511.9, 0.8), (515.9, 527.9, 0.8),
            (540.3, 549.6, 0.8), (553.5, 603.6, 0.8), (603.6, DUR, 1)]
bed = water_bed(60.0, R, close=0.5, slosh_rate=0.5)
bedL = np.tile(bed, (1, int(np.ceil(N / bed.shape[1]))))[:, :N]
sfx += bedL * env_of(sea_segs, 1.2)[None, :] * 0.16
# vento/tempestade
storm = lp(colored(N, R, 0.9), 1200)
sfx += st(storm * env_of([(14.4, 21, 1), (111.7, 116.3, 1), (469.1, 474.9, 1.2)], 0.8) * 0.03)
sfx += st(lp(colored(N, R, 1.4), 900) * env_of([(444.6, 484.3, 1)], 1.5) * 0.05)
# debaixo d'água: ronco abafado
under = lp(colored(N, R, 1.8), 260)
sfx += st(under * env_of([(20.9, 60, 1), (304.7, 308.1, 1), (484.3, 490.9, 1), (512, 515.9, 1), (528, 540.3, 1), (549.65, 553.5, 1)], 0.6) * 0.18)
place(sfx, st(bubbles(8.0, R, 25, 300, 2000) * 0.25), 21.0); place(sfx, st(bubbles(2.5, R, 40, 300, 2200) * 0.14), 27.2); place(sfx, st(bubbles(1.2, R, 30, 300, 2000) * 0.3), 35.8)
# onda / mastro / canoa virando
place(sfx, st(splash_big(R) * 0.22), 17.6); place(sfx, st(wood_crack(R) * 0.3), 17.7); place(sfx, st(splash_big(R) * 0.35), 19.5)
# apagões
for c0, up in ((29.3, 0), (30.4, 1), (37.0, 0), (38.1, 1), (38.9, 0), (39.8, 1)): place(sfx, st(tone(320 if up else 520, 520 if up else 240, 0.2, 0.18, 0.12)), c0)
# corda arrebentando
place(sfx, st(noise(0.25, 300, 2500, 0.06, 0.6)), 55.3)
# fogueira estalando
for a, b in ((87.1, 92.9), (117.7, 121.4)):
    k = a
    while k < b: place(sfx, st(noise(0.04, 1500, 6000, 0.01, 0.35 * R.uniform(0.3, 1))), k); k += R.uniform(0.08, 0.3)
# aves
for a, d in ((97.8, 3.2), (564.4, 2.4), (617.3, 3.3)): place(sfx, st(bird_chirps(d, R, 0.6)) * 0.25, a)
# multidão: vila comemora / riso / cais 1976 / Taiti / 2026
for a, d, n in ((107.8, 3.5, 8), (116.6, 1.2, 4), (553.6, 6.0, 10), (572.3, 7.0, 14), (590.3, 5.5, 12)):
    for i in range(n): place(sfx, pan(hurrah(R, R.uniform(160, 300), R.uniform(0.9, 1.3)) * 0.07, R.uniform(-0.8, 0.8)), a + R.uniform(0, d))
place(sfx, applause(6.0, R, 30, None) * 0.08, 573.5)
# caneta riscando
for a, b in ((183.2, 187.9), (192.9, 196.2), (255.4, 261.5), (365.7, 370.7), (621.4, 627.2)):
    k = a
    while k < b: place(sfx, st(noise(0.08, 2500, 7000, 0.04, 0.18)), k); k += R.uniform(0.12, 0.25)
# "terra!": sino do navio
for k in range(3): place(sfx, st(glock(m2f(76), 0.25, R, 1.2)), 177.4 + k * 0.35)
# rato
for c0 in (216.6, 217.5): place(sfx, st(tone(3200, 4200, 0.12, 0.12, 0.05)), c0)
# canhões, braço sumindo, moedas, contrato rasgando
for c0 in (267.4, 268.5, 269.75, 276.2, 277.1): place(sfx, st(lp(R.standard_normal(ns(0.9)), 400) * np.exp(-T(0.9) / 0.15) * 1.2), c0)
for c0 in (269.75, 277.1): place(sfx, pan(whoosh(0.4, R, peak=0.3, f_lo=600, f_hi=3000, tail=0.15), 0.3), c0, 0.5)
for c0 in (271.8, 278.5):
    for k in range(9): place(sfx, pan(clink(R) * 0.4, R.uniform(-0.3, 0.3)), c0 + k * 0.05 + R.uniform(0, 0.03))
place(sfx, st(noise(0.6, 1500, 6000, 0.25, 0.5)), 281.2)
# braço crescendo (glissando)
place(sfx, st(tone(300, 900, 1.2, 0.15, 0.8)), 274.0)
# pavios chiando (Barba Negra)
k = 289.6
while k < 299.7: place(sfx, st(noise(0.05, 3000, 8000, 0.02, 0.12)), k); k += R.uniform(0.05, 0.15)
# jogado no mar
place(sfx, st(splash_big(R) * 0.28), 302.5)
# sacudindo a água
for k in range(10): place(sfx, st(noise(0.06, 800, 4000, 0.03, 0.25)), 310.3 + k * 0.1)
# sinos do casamento
for k in range(4): place(sfx, st(glock(m2f(72 - (k % 2) * 5), 0.12, R, 2.0)), 326.5 + k * 0.32)
place(sfx, pan(whoosh(0.5, R, peak=0.2, f_lo=400, f_hi=2000, tail=0.2), 0), 331.5, 0.4)
# baleia: ronco, pancadas, naufrágio
place(sfx, st(lp(colored(ns(4.2), R, 1.5), 120) * np.hanning(ns(4.2)) * 0.3), 340.6)
for c0 in (344.85, 345.98): place(sfx, st(timpani(m2f(26), 0.4, R, 1.6)), c0); place(sfx, st(wood_crack(R) * 0.3), c0 + 0.02)
place(sfx, st(creak(2.4, R) * 0.5), 347.3)
# caldeiras
sfx += st(lp(colored(N, R, 1.0), 500) * env_of([(410.5, 413.6, 1)], 0.3) * 0.12)
for k in range(3): place(sfx, st(noise(0.3, 400, 3000, 0.1, 0.3)), 410.8 + k * 1.0)
# iceberg raspando
place(sfx, st(creak(3.0, R, 60, 90) * 0.5), 414.4)
# gelo esmagando
place(sfx, st(creak(3.5, R) * 0.6), 462.6); place(sfx, st(timber_tear(R, 1.0) * 0.5), 465.0)
# sonar no fundo
for c0 in (484.6, 487.6, 512.3, 514.6, 528.4, 530.4): place(sfx, st(tone(1400, 1400, 1.2, 0.06, 0.5)), c0)
place(sfx, st(lp(R.standard_normal(ns(1.2)), 700) * np.exp(-T(1.2) / 0.25) * 0.6), 531.0); place(sfx, st(wood_crack(R) * 0.25), 531.0)
# notebook / celular
place(sfx, st(noise(0.03, 2000, 6000, 0.01, 0.4)), 491.2)
place(sfx, st(tone(900, 500, 0.25, 0.15, 0.1)), 599.25); place(sfx, st(tone(700, 1100, 0.2, 0.12, 0.1)), 603.9)
# transições de época (whoosh leve)
for c0 in (130.2, 171.0, 244.5, 289.6, 311.8, 407.6, 444.6, 484.3, 494.1, 553.5, 590.2):
    place(sfx, pan(whoosh(0.4, R, peak=0.12, f_lo=500, f_hi=2600, tail=0.15), 0.3), c0 - 0.15, 0.3)
for c0 in (171.0, 311.8, 444.6, 553.5): place(sfx, st(triangle(0.3, R, 1.0, 1760)), c0, 0.4)
sfx *= dbg(-8.0)
sfx *= dbg(-10.0 * uniform_filter1d(duck, ns(0.12)))

# ------------------------------------------------ níveis
Lv = integrated(voice); music *= dbg((Lv - 13.0) - integrated(music))
mix = voice + music + sfx
g = dbg(-15.0 - integrated(mix)); mix *= g
ceil = dbg(-1.3)
if np.max(np.abs(mix)) > ceil:
    env = np.maximum(1.0, uniform_filter1d(np.max(np.abs(mix), axis=0), ns(0.01)) / ceil)
    env = uniform_filter1d(maximum_filter1d(env, ns(0.02)), ns(0.02)); mix /= env[None, :]
write_wav(os.path.join(ROOT, "mix.wav"), np.clip(mix, -0.98, 0.98))
bedm = (music + sfx) * g; vg = voice * g
worst = []
for a in np.arange(0, DUR - 3, 1.5):
    i0, i1 = ns(a), ns(a + 3)
    lv = integrated(vg[:, i0:i1]); lb = integrated(bedm[:, i0:i1])
    if np.isfinite(lv) and lv > -40: worst.append((round(lv - lb, 1), round(a, 1)))
worst.sort(); print("menor folga voz-fundo (dB, s):", worst[:8])
print("voz LUFS", round(Lv, 1), "master dB", round(20 * np.log10(g), 1), "dur", mix.shape[1] / SR)
