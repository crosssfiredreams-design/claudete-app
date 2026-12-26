"""Trilha e efeitos feitos por código, nos mesmos tempos do vídeo (src/tempo.json). Uso: python3 som.py"""
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

AQUI = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(AQUI, "src", "tempo.json"), encoding="utf-8"))
SR = 48000
N = int(T["total"] * SR)
mix = np.zeros((N, 2))
rng = np.random.default_rng(7)
tt = lambda d: np.arange(int(d * SR)) / SR


def filtro(x, tipo, f):
    return sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x)


def por(x, em, vol=1.0, pan=0.0):
    i = int(em * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, N - i)]
    mix[i:i + len(x), 0] += x * vol * (1 - max(0, pan))
    mix[i:i + len(x), 1] += x * vol * (1 + min(0, pan))


def impacto():
    t = tt(2.2)
    grave = np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.4)
    estalo = filtro(rng.normal(size=len(t)), "low", 2600) * np.exp(-t * 22)
    return np.tanh(1.6 * grave + 0.8 * estalo)


def vento(sobe, desce):
    t = tt(sobe + desce)
    e = np.where(t < sobe, (t / sobe) ** 2.5, np.exp(-(t - sobe) * 5 / desce))
    r = rng.normal(size=len(t))
    return (filtro(r, "band", [300, 1400]) + 0.7 * filtro(r, "band", [1800, 6500]) * e) * e


# base: acorde grave que muda por cena + pulso
c = T["cenas"]
ACORDES = [(55, 82.4, 110, 130.8), (43.7, 87.3, 130.8, 164.8), (49, 98, 146.8, 174.6), (55, 110, 164.8, 196), (55, 110, 138.6, 164.8, 220)]
for i, (a, b) in enumerate(c.values()):
    notas = ACORDES[-1] if i == len(c) - 1 else ACORDES[i % 4]
    t = tt(b - a + 0.6)
    env = np.minimum(1, t / 0.5) * np.minimum(1, (t[-1] - t) / 0.6)
    s = sum(np.sin(2 * np.pi * f * d * t + k) / (h * (1 + i * 0.3)) for i, f in enumerate(notas) for h in (1, 2, 3) for k, d in ((0, h), (1, h * 1.004)))
    por(filtro(s, "low", 900) * env, a, 0.045)
passo = 0.3
for i in range(int(list(c.values())[-1][0] / passo)):
    t = tt(0.25)
    f = [110, 110, 164.8, 110, 130.8, 110, 196, 164.8][i % 8]
    por(filtro(np.sign(np.sin(2 * np.pi * f * t)), "low", 1100) * np.exp(-t * 16), i * passo, 0.05 + 0.05 * i * passo / 18, 0.35 * (-1) ** i)
    if i % 2 == 0:
        t = tt(0.3)
        por(np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 40)))) * np.exp(-t * 11), i * passo, 0.3)
    por(filtro(rng.normal(size=int(0.05 * SR)), "high", 7000) * np.exp(-tt(0.05) * 90), i * passo + 0.15, 0.05)

for x in T["impactos"]:
    por(vento(0.45, 0.2), x - 0.45, 0.1)
    por(impacto(), x, 0.5)
for x in T["queima"]:
    por(vento(0.35, 0.7), x - 0.35, 0.33)
    est = rng.normal(size=int(0.9 * SR)) * (rng.random(int(0.9 * SR)) > 0.9985) * 5
    por(filtro(est, "band", [900, 7000]), x - 0.3, 0.6)
for x in T["pixel"]:
    for k in range(10):
        t = tt(0.05)
        por(np.sign(np.sin(2 * np.pi * (300 + 1500 * rng.random()) * t)) * np.exp(-t * 60), x - 0.28 + k * 0.055, 0.07, rng.uniform(-0.6, 0.6))
for x in T["arrasto"]:
    por(vento(0.25, 0.35), x - 0.25, 0.42)
for x in T["linhas"]:
    for k in range(44):
        t = tt(0.03)
        cl = filtro(rng.normal(size=len(t)), "band", [1500, 5200]) * np.exp(-t * 190)
        por(cl, x + k * 0.016 + rng.uniform(0, 0.008), 0.3 * (1 - k / 60), rng.uniform(-0.5, 0.5))
for x in T["bipes"]:  # radar
    t = tt(0.7)
    por(np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 7) * np.minimum(1, t / 0.004), x, 0.13, 0.2)
for k in range(5):  # um alarme curto para cada míssil
    t = tt(0.16)
    por(np.sign(np.sin(2 * np.pi * 620 * t)) * np.exp(-t * 14), T["impactos"][1] + k * 0.22, 0.07, -0.3 + k * 0.15)
por(vento(1.3, 0.1), T["impactos"][-1] - 1.3, 0.2)

# eco de sala, volume e saída suave
eco = np.zeros_like(mix)
for d, g in ((0.031, .3), (0.047, .26), (0.083, .2), (0.131, .16), (0.21, .11), (0.33, .07)):
    k = int(d * SR)
    eco[k:] += mix[:-k, ::-1] * g
mix = mix + eco * 0.7
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * 0.85) * 0.85
# narração: a música abaixa sozinha enquanto ele fala
VOZ = os.path.join(AQUI, "voz", "voz.mp3")
if os.path.exists(VOZ):
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", VOZ, "-af", "highpass=f=65,acompressor=threshold=-20dB:ratio=3:attack=8:release=140",
                            "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    fala = np.zeros(N)
    b = np.frombuffer(bruto, np.float32)[: N - int(T["voz"] * SR)]
    fala[int(T["voz"] * SR):][: len(b)] = b / np.abs(b).max() * 0.8
    env = sosfilt(butter(1, 3.0, "low", fs=SR, output="sos"), (np.abs(fala) > 0.02).astype(float))
    env = np.clip(np.roll(env, -int(0.07 * SR)) * 1.3, 0, 1)
    mix *= (0.62 * (1 - 0.77 * env))[:, None]
    rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    falando = env > 0.8
    print("voz acima da música em", round(rms(fala[falando]) - rms(mix[falando].mean(1)), 1), "dB")
    sala = np.zeros_like(mix)
    for d, g, c in ((0.043, .10, 0), (0.061, .10, 1), (0.119, .06, 1), (0.151, .06, 0), (0.27, .035, 0), (0.31, .035, 1)):
        k = int(d * SR)
        sala[k:, c] += fala[:-k] * g
    mix = mix + fala[:, None] + sala
else:
    print("sem voz/voz.mp3: saiu só com música e efeitos")
mix *= 0.9 / max(0.9, np.abs(mix).max())
fim = int(0.9 * SR)
mix[-fim:] *= np.linspace(1, 0, fim)[:, None] ** 1.5
os.makedirs(os.path.join(AQUI, "public"), exist_ok=True)
wavfile.write(os.path.join(AQUI, "public", "mix.wav"), SR, (mix * 32767).astype(np.int16))
print("som pronto", round(N / SR, 2), "s")
