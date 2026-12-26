"""Música chiptune + efeitos 8-bit por lista. Tudo dá a volta no fim (loop) e sai em -14 LUFS.
MUSICA = dict(seed, tom, bpm 112/120/128); SONS = [(tempo, nome, volume, dur ou None)]."""
import re
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 30; N = SR * DUR
rng = np.random.default_rng(5)


def por(bus, t, s, vol=1., pan=0.):
    i = (int(round(t * SR)) + np.arange(len(s))) % N; np.add.at(bus, i, np.stack([s * vol * min(1, 1 - pan), s * vol * min(1, 1 + pan)], 1))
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


# ------------------------------------------------------------ música
AC = {'Am': (45, (69, 72, 76)), 'F': (41, (69, 72, 77)), 'C': (48, (67, 72, 76)), 'G': (43, (67, 71, 74)), 'Dm': (50, (69, 74, 77)), 'E': (40, (68, 71, 76)), 'Em': (40, (67, 71, 76))}
INI = [['Am', 'F', 'C', 'G'], ['Am', 'G', 'F', 'G'], ['Dm', 'Am', 'F', 'G'], ['Am', 'Em', 'F', 'G'], ['Am', 'C', 'G', 'F']]
CURA = [['C', 'G', 'Am', 'F'], ['F', 'G', 'C', 'Am'], ['C', 'F', 'Am', 'G']]
RITMO = [[1, .5, .5, 1, 1], [.5, .5, 1, .5, .5, 1], [1.5, .5, 1, 1], [.5, .5, .5, .5, 1, 1], [1, 1, .5, .5, 1], [.75, .75, .5, 1, 1]]
def musica(M, aviso):
    r = np.random.default_rng(M['seed']); mus = np.zeros((N, 2)); bpm = M.get('bpm', 120); nc = round(30 * bpm / 240); L = 30 / nc; b8 = L / 8; tom = M.get('tom', 0)
    ini, cura = INI[r.integers(len(INI))], CURA[r.integers(len(CURA))]; duty = float(r.choice([.125, .25, .5])); arp = [int(k) for k in r.permutation([0, 1, 2])]; motivos = [RITMO[k] for k in r.choice(len(RITMO), 2, replace=False)]
    contorno = [r.integers(-1, 2, 8) for _ in range(2)]; esc = [0, 2, 3, 5, 7, 8, 10]; notas = [57 + 12 * o + e for o in range(3) for e in esc]; ant = 76
    for c in range(nc):
        t0 = c * L; tenso = aviso[0] - .6 < t0 < aviso[1] - .3; lento = 3.0 < t0 + L / 2 < 5.2; fim = t0 > aviso[1]
        ac = ('Dm' if c % 2 else 'E') if tenso else (cura if fim else ini)[c % 4]
        if c == nc - 1: ac = 'E'
        b, tr = AC[ac]; b += tom; tr = [k + tom for k in tr]
        for k in range(8):
            if not lento or k % 4 == 0: por(mus, t0 + k * b8, tri(hz(b + (12 if k % 4 == 3 else 0)), b8 * .92, 2.5), .42)
        for k in range(16):
            if not (lento and k % 2): m = tr[arp[k % 3]] + (12 if k % 8 > 5 else 0); por(mus, t0 + k * b8 / 2, quad(hz(m), b8 * .45, .125, 16), .055 if tenso else .072, .35 if k % 2 else -.35)
        if not lento and not (c % 4 == 3 and not fim and not tenso):
            q = 0
            for j, d in enumerate(motivos[c % 2]):                      # nota forte = nota do acorde; o resto anda por grau, perto da anterior
                if j % 2 == 0: cand = [k + o for k in AC[ac][1] for o in (0, 12)]; m = min(cand, key=lambda k: abs(k - ant - 2 * contorno[c % 2][j % 8]) + (2 if k > 86 else 0))
                else: i = int(np.argmin([abs(k - ant) for k in notas])); m = notas[min(len(notas) - 1, max(0, i + (contorno[c % 2][j % 8] or 1)))]
                ant = m; n = int(d * L / 4 * .95 * SR); s = quad(hz(m + tom) * (1 + .004 * np.sin(2 * np.pi * 6 * np.arange(n) / SR)), n / SR, duty, 2.6); s = s[:n]
                por(mus, t0 + q * L / 4, s, .115 if duty < .5 else .085); por(mus, t0 + q * L / 4 + b8 * .75, s, .032, .5); q += d
        if not lento:
            for k in range(4):
                if k % 2 == 0 or tenso: por(mus, t0 + k * L / 4, filtro(desl(150, 45, .14, .5, 16, .4), 900), .5)
                if k % 2 and not tenso: por(mus, t0 + k * L / 4, chiado(.13, 9000, d=24), .16)
            for k in range(8): por(mus, t0 + k * b8 + (b8 / 2 if tenso else 0), chiado(.035, 22000, d=70), .06, .2)
    return mus


# ------------------------------------------------------------ efeitos
def efeito(bus, t, nome, v=1., dur=None):
    P = lambda dt, s, vol, pan=0.: por(bus, t + dt, s, vol * v, pan); al = lambda a: float(rng.uniform(-a, a))
    if nome == 'impacto': P(0, filtro(desl(190, 38, .45, .5, 7, .4), 700), 1.); P(0, chiado(.3, 7000, 1200, 12), .5)
    elif nome == 'toc': P(0, filtro(desl(420, 90, .12, .5, 18, .4), 1800), .8); P(0, chiado(.06, 9000, 3000, 40), .35)
    elif nome == 'metal':
        for f in (1870, 2630, 3410): P(0, quad(f, .5, .5, 9), .07)
        P(0, chiado(.05, 16000, d=50), .3)
    elif nome == 'cai': P(0, desl(900, 240, dur or .3, .25, 1.5), .13)
    elif nome == 'sobe': P(0, desl(400, 1500, dur or .35, .25, 2), .13)
    elif nome == 'swish': P(0, filtro(chiado(dur or .3, 3000, 12000, 6), 7000), .3)
    elif nome == 'ai': P(0, desl(700, 1250, .12, .25, 4), .14); P(.12, desl(1250, 500, .3, .25, 4), .14)
    elif nome == 'crava': P(0, filtro(desl(120, 34, .4, .5, 7), 600), .8); P(0, chiado(.18, 5000, 900, 16), .4)
    elif nome == 'raspa':
        for k in range(int((dur or 1) / .076)): P(k * .076, filtro(chiado(.085, 2400 + al(1200), 1100, 14), 4200), .45, al(.4))
    elif nome == 'bolhas':
        n = int((dur or 1.5) * 14)
        for k in range(n): f = 260 + k * 220 / n + al(30); P((dur or 1.5) * k / n, desl(f, f * 1.8, .06, .5, 25), .12, al(.6))
    elif nome == 'plaq':
        for k in range(int((dur or 1.3) / .075)): P(k * .075, quad(hz(76 + [0, 3, 7, 12][k % 4]), .05, .25, 30), .085, al(.5))
    elif nome == 'fios':
        for k in range(int((dur or 1.6) / .15)): P(k * .15, desl(1900, 700, .09, .125, 16), .07, al(.6))
    elif nome == 'nhac': P(0, desl(500, 140, .12, .5, 10), .22); P(.13, desl(180, 420, .1, .5, 12), .18)
    elif nome == 'bacteria':
        for k in range(5): P(k * .22, desl(620, 380, .09, .125, 9), .1, .4 * (-1) ** k)
    elif nome == 'alarme':
        for k in range(4): P(k * .125, quad(880 if k % 2 else 660, .1, .5, 5), .14)
    elif nome == 'erro': P(0, desl(880, 110, .6, .5, 2.5), .2); P(.4, filtro(desl(160, 40, .4, .5, 7), 700), .8)
    elif nome == 'rasga':
        for k in range(int((dur or .5) / .055)): P(k * .055, filtro(chiado(.06, 4500 - k * 200, 1800, 18), 6000), .5)
    elif nome == 'agua':
        d = dur or 1.8; n = int(d * SR); q = np.arange(n) / n; w = filtro(rng.uniform(-1, 1, n), 3400) * np.interp(q, [0, .15, .75, 1], [0, 1, .8, 0]) * (1 + .35 * np.sin(q * d * 31)); P(0, np.round(w * 12) / 12, .4)
        for k in range(int(d * 9)): f = rng.uniform(700, 1700); P(.2 + k * .1, desl(f, f * 1.7, .045, .5, 30), .06, al(.7))
    elif nome == 'chia':                                               # fritando
        d = dur or 1.; n = int(d * SR); q = np.arange(n) / n; P(0, filtro(filtro(rng.uniform(-1, 1, n), 9000), 2500, 'high') * np.interp(q, [0, .05, .6, 1], [0, 1, .6, 0]) * (1 + .5 * np.sign(np.sin(q * d * 160))), .3)
    elif nome == 'gelo':
        for k in range(7): P(k * .07, quad(hz(96 - k * 2), .09, .125, 14), .06, al(.5))
    elif nome == 'mola': P(0, desl(300, 900, .09, .25, 5), .13); P(.09, desl(900, 420, .13, .25, 6), .13)
    elif nome == 'estica': P(0, desl(180, 520, dur or .6, .125, 1), .1)
    elif nome == 'tique':
        for k in range(int((dur or 1.) / .16)): P(k * .16, quad(1800 if k % 2 else 1400, .02, .5, 60), .08)
    elif nome == 'cresce':
        n = int((dur or 2.5) / .27)
        for k in range(n): P(k * .27, quad(hz([72, 74, 76, 79, 81, 84][k % 6] + 12 * (k // 6 % 2)), .1, .5, 16), .06, .5 * (-1) ** k)
    elif nome == 'pronto': P(0, quad(hz(84), .1, .25, 10), .13); P(.1, quad(hz(91), .3, .25, 7), .13)
    elif nome == 'zum':
        d = dur or 1.; n = int(d * SR); q = np.arange(n) / SR; f = 640 + 45 * np.sin(q * 23) + 60 * np.sin(q * 5); P(0, filtro(np.where(fase(f, n) % 1 < .3, 1., -1.), 3200) * np.interp(q / d, [0, .2, .8, 1], [0, 1, 1, 0]), .085)
    elif nome == 'broca':
        d = dur or 1.; n = int(d * SR); q = np.arange(n) / SR; P(0, np.where(fase(1500 + 500 * np.minimum(1, q * 5) + 60 * np.sin(q * 90), n) % 1 < .25, 1., -1.) * np.interp(q / d, [0, .1, .9, 1], [0, 1, 1, 0]), .05)
    elif nome == 'choque':
        for k in range(int((dur or .7) / .05)): P(k * .05, desl(1200 + al(900), 300, .045, .5, 20), .12, al(.7))
    elif nome == 'crac': P(0, chiado(.05, 14000, 4000, 30), .8); P(.03, filtro(desl(260, 50, .3, .5, 9, .4), 1200), .9); P(.07, chiado(.12, 6000, 1500, 25), .5)
    else: raise ValueError(nome)


def medir(arq):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(arq), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])


def fazer(V, pr):
    efe = np.zeros((N, 2)); mus = musica(V.MUSICA, V.AVISO)
    for k in range(3): por(efe, 1.2 + k * .1, quad(1500, .05, .5, 20), .13)
    por(efe, 1.95, desl(400, 1900, .35, .25, 2), .16); s = desl(300, 1500, .6, .125, .6); s = s * np.sign(np.sin(np.arange(len(s)) / SR * 2 * np.pi * 27)); por(efe, 2.35, s, .13); por(efe, 2.35, chiado(.6, 3000, 14000, 1), .16)
    por(efe, 25.95, desl(1900, 400, .3, .25, 2), .14)
    for k, m in enumerate((79, 83, 86, 91)): por(efe, 26.45 + k * .1, quad(hz(m), .16, .25, 9), .1)
    efeito(efe, V.AVISO[0], 'alarme')
    for x in V.SONS: efeito(efe, *x)
    e = np.abs(efe).max(1); j = int(.12 * SR); c = np.cumsum(np.concatenate([e[-j:], e])); nivel = (c[j:] - c[:-j]) / j
    mix = mus * (1 - .45 * np.clip(nivel / .25, 0, 1))[:, None] + efe; tudo = np.concatenate([mix] * 3)
    tudo = sosfilt(butter(2, 30, 'high', fs=SR, output='sos'), sosfilt(butter(1, 11000, fs=SR, output='sos'), tudo, axis=0), axis=0); mix = tudo[N:2 * N]; mix = np.tanh(mix * 1.1 / np.percentile(np.abs(mix), 99.7)) * .7
    g = lambda x: wavfile.write(pr / 'som.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    for _ in range(4): g(mix); v, _p = medir(pr / 'som.wav'); mix = np.tanh(mix * 10 ** ((-14 - v) / 20) / .84) * .84
    g(mix); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(pr / 'mudo.mp4'), '-i', str(pr / 'som.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', '30', '-movflags', '+faststart', str(pr / 'com-som.mp4')], check=True)
    niv = [round(float(20 * np.log10(np.sqrt((mix[a * SR:(a + 3) * SR] ** 2).mean()) + 1e-9)), 1) for a in range(0, 30, 3)]
    print('volume/pico', medir(pr / 'com-som.mp4'), '| salto na emenda', round(float(np.abs(mix[0] - mix[-1]).max()), 3), '| nível a cada 3 s', niv)
