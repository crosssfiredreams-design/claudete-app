"""Som do vídeo longo: três músicas costuradas, ambiente (mar, vento, fogo, trovão), batidas nos títulos e a voz.
Uso: python3 som.py  -> public/longo/mix.wav"""
import json, os, re, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
P = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(P)
D = json.load(open(f"{R}/src/longo/plano.json", encoding="utf-8")); SR = 48000; N = int(D["total"] * SR); rng = np.random.default_rng(3)
IDS = {"aventura": "Wpby6ERwfB2kIBebyxfP", "tensao": "8WaEDXcsJXJDLwFmcZrn", "oceano": "ZW5k1Jv9AMUgzdJpUmKy"}
if len(sys.argv) > 1:  # baixa as músicas pelo registro da conversa
    s = open(sys.argv[1], encoding="utf-8").read(); os.makedirs(f"{P}/musica", exist_ok=True)
    for n, i in IDS.items():
        m = re.search(r"https://elevenlabsusercontent\.com/[^\"\\ ]*?/" + i + r"/content\.mp3\?[^\"\\ ]+", s)
        if m and not os.path.exists(f"{P}/musica/{n}.mp3"): subprocess.run(["curl", "-sSf", "-o", f"{P}/musica/{n}.mp3", m.group(0)], check=True)
def ler(f, ch, af="anull"):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, ch).astype(np.float64)
tt = lambda d: np.arange(int(d * SR)) / SR
fil = lambda x, t, f: sosfilt(butter(2, f, t, fs=SR, output="sos"), x)
fx = np.zeros((N, 2)); mus = np.zeros((N, 2))
def por(x, em, vol=1.0, pan=0.0):
    i = int(em * SR)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]; fx[i:i + len(x), 0] += x * vol * (1 - max(0, pan)); fx[i:i + len(x), 1] += x * vol * (1 + min(0, pan))
# música: trecho, começo, fim, volume
TR = [("aventura", 0, 112.6, 1), ("tensao", 112.6, 166.6, 1.05), ("aventura", 166.6, 186.6, .9), ("tensao", 186.6, 190.0, 1.1), ("aventura", 190.0, 241.1, 1), ("oceano", 241.1, 276.0, .95), ("oceano", 276.0, 292.4, .6), ("aventura", 292.4, 303.9, 1),
      ("tensao", 303.9, 344.3, 1.05), ("oceano", 344.3, 364.4, .7), ("tensao", 364.4, 380.8, 1.05), ("aventura", 380.8, D["total"], 1)]
M = {n: ler(f"{P}/musica/{n}.mp3", 2, "loudnorm=I=-18:TP=-2") for n in IDS}; pos = {n: 0 for n in IDS}; X = int(.9 * SR)
for n, m in M.items(): print(n, round(len(m) / SR, 1), "s")
for n, a, b, v in TR:
    i, f = max(0, int(a * SR) - X // 2), min(N, int(b * SR) + X // 2); q = f - i; m = M[n]; fimm = len(m) - 4 * SR; out = np.zeros((q, 2)); k = 0; p = pos[n] if pos[n] < fimm - 5 * SR else 0
    while k < q:  # repete com emenda suave antes do final da música
        g = min(q - k, fimm - p); x = m[p:p + g].copy(); r = min(X, g)
        if k: x[:r] *= np.linspace(0, 1, r)[:, None] ** .5
        out[k:k + g] += x; k += g; p += g
        if k < q:
            c = min(X, q - k); out[k:k + c] += m[p:p + c] * np.linspace(1, 0, c)[:, None] ** .5; p = 0
    pos[n] = p; e = np.ones(q)
    if a > 0: e[:X] = np.linspace(0, 1, X) ** .5
    if b < D["total"]: e[-X:] = np.linspace(1, 0, X) ** .5
    mus[i:f] += out * e[:, None] * v
def vento(so, de):
    t = tt(so + de); e = np.where(t < so, (t / so) ** 2.5, np.exp(-(t - so) * 5 / de)); r = rng.normal(size=len(t)); return (fil(r, "band", [300, 1400]) + .7 * fil(r, "band", [1800, 6500]) * e) * e
def impacto():
    t = tt(1.8); return np.tanh(1.6 * np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.6) + .8 * fil(rng.normal(size=len(t)), "low", 2600) * np.exp(-t * 22))
for i, p in enumerate(D["planos"]):
    a, b, d = p["a"], p["b"], p["d"]; dur = b - a
    if i: por(vento(.22, .3), a - .22, .055 if p["t"] in "ri" else .09, rng.uniform(-.3, .3))
    if p["t"] == "s":
        t = tt(dur + .3); e = np.minimum(1, np.minimum(t, t[-1] - t) / .15); c = d["clima"]; forte = {"tempestade": 3, "gelo": 1.1, "calmo": .5, "noite": .8}.get(c, 1)
        por(fil(rng.normal(size=len(t)), "band", [220, 1700]) * e * (.6 + .4 * np.sin(2 * np.pi * .3 * t + i)), a, .035 * forte)
        if c in ("gelo", "tempestade"): por(fil(rng.normal(size=len(t)), "band", [500, 900]) * e * (.55 + .45 * np.sin(2 * np.pi * .21 * t + 1)), a, .05 * (2 if c == "tempestade" else 1), .2)
        if d.get("fogos") or any(n.get("fogo") is not None for n in d.get("naus", [])): por((fil(rng.normal(size=len(t)) * (rng.random(len(t)) > .9988) * 6, "band", [900, 6000]) + .25 * fil(rng.normal(size=len(t)), "low", 400)) * e, a, .28)
        for r in d.get("raios", []):
            t = tt(2.4); por(np.tanh(3 * fil(rng.normal(size=len(t)), "low", 260) * np.exp(-t * 2)) * np.minimum(1, t / .02), a + r, .3, rng.uniform(-.4, .4))
    if p["t"] == "o": t = tt(.25); por(np.sin(2 * np.pi * (90 * t + 3 * (1 - np.exp(-t * 60)))) * np.exp(-t * 18), a + .02, .22)
    if p["t"] == "d":
        for k, f in enumerate((587, 880)): t = tt(.7); por(np.sin(2 * np.pi * f * t) * np.exp(-t * 6), a + .1 + k * .11, .045)
for x in D["impactos"]: por(vento(.4, .15), x - .4, .07); por(impacto(), x, .27)
eco = np.zeros_like(fx)
for dl, g in ((.037, .28), (.061, .22), (.113, .16), (.19, .1)): k = int(dl * SR); eco[k:] += fx[:-k, ::-1] * g
fx += eco * .6
# voz na frente; música e efeitos abaixam sozinhos
v = ler(f"{P}/voz/voz.wav", 1, "highpass=f=70,acompressor=threshold=-21dB:ratio=2.6:attack=6:release=120,equalizer=f=3400:t=q:w=1:g=1.8")[:, 0]
fala = np.zeros(N); i0 = int(D["partes"][0][0] * SR); v = v[:N - i0]; fala[i0:i0 + len(v)] = v / np.percentile(np.abs(v), 99.95) * .72; fala = np.clip(fala, -.95, .95)
env = sosfilt(butter(1, 2.5, "low", fs=SR, output="sos"), (np.abs(fala) > .02).astype(float)); env = np.clip(np.roll(env, -int(.08 * SR)) * 1.35, 0, 1)
fundo = mus * (.85 * (1 - .6 * env))[:, None] + fx * (1.25 * (1 - .35 * env))[:, None]
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); f = env > .8
print("voz acima do fundo:", round(rms(fala[f]) - rms(fundo[f].mean(1)), 1), "dB")
for a, b, n in [(p["a"], p["b"], k) for k, p in enumerate(D["planos"])]:
    s = slice(int(a * SR), int(b * SR)); g = env[s] > .8
    if g.sum() > SR and rms(fala[s][g]) - rms(fundo[s][g].mean(1)) < 7: print("  atenção: fundo alto na cena", n, a, round(rms(fala[s][g]) - rms(fundo[s][g].mean(1)), 1))
mix = fundo + fala[:, None]; mix = np.tanh(mix * .95) / np.tanh(.95); mix *= .93 / max(.93, np.abs(mix).max()); z = int(.7 * SR); mix[-z:] *= np.linspace(1, 0, z)[:, None]
wavfile.write(f"{R}/public/longo/mix.wav", SR, (mix * 32767).astype(np.int16)); print("som pronto", round(N / SR, 2))
