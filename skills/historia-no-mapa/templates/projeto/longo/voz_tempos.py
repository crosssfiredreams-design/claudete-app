"""Transcreve cada parte, alinha com o texto do roteiro e junta tudo em voz/voz.mp3 + palavras.json.
Uso: python3 voz_tempos.py"""
import difflib, json, os, re, subprocess, sys, unicodedata
P = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(P))
sys.path[:0] = [f"{RAIZ}/skills/ver-ouvir/scripts", f"{RAIZ}/.claude/skills/ver-ouvir/scripts"]
import ver
from pathlib import Path
VAO, INI = 0.55, 0.4

def limpa(x):
    x = unicodedata.normalize("NFD", x.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in x if unicodedata.category(c) != "Mn")).replace("para", "pra")

txt = open(f"{P}/ROTEIRO.md", encoding="utf-8").read().split("\n---")[0]
partes = [re.sub(r"\*\*", "", p.split("\n", 1)[1]) for p in txt.split("\n## ")[1:]]
todas, t0, durs = [], INI, []
for n, p in enumerate(partes, 1):
    mp3, pasta = f"{P}/voz/p{n}.mp3", Path(f"{P}/voz/a{n}")
    pasta.mkdir(exist_ok=True)
    if not (pasta / "palavras.json").exists():
        w = ver.audio_wav(mp3, pasta)
        _, erro = ver.transcrever(w, pasta, "pt")
        if erro: sys.exit(erro)
    ouvi = json.load(open(pasta / "palavras.json", encoding="utf-8"))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout)
    certo = p.split(); A = [limpa(x) for x in certo]; B = [limpa(x["w"]) for x in ouvi]
    tempos = [None] * len(certo)
    for op, a, b, c, d in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(b - a): tempos[a + k] = [ouvi[c + k]["s"], ouvi[c + k]["e"]]
        else:
            print(f"parte {n} [{op}] roteiro: {' '.join(certo[a:b])!r}  ouvido: {' '.join(x['w'] for x in ouvi[c:d])!r}")
            if b > a:
                s = ouvi[c]["s"] if d > c else (ouvi[c - 1]["e"] if c else 0)
                e = ouvi[d - 1]["e"] if d > c else (ouvi[c]["s"] if c < len(ouvi) else dur)
                tam = [len(x) + 1 for x in certo[a:b]]; tot = sum(tam); ac = 0
                for k, q in enumerate(tam):
                    tempos[a + k] = [s + (e - s) * ac / tot, s + (e - s) * (ac + q) / tot]; ac += q
    for x, (s, e) in zip(certo, tempos): todas.append({"w": x, "s": round(s + t0, 2), "e": round(e + t0, 2), "p": n})
    durs.append([round(t0, 2), round(t0 + dur, 2)]); t0 += dur + VAO
json.dump({"total": round(t0 - VAO + 1.6, 2), "partes": durs, "palavras": todas}, open(f"{P}/voz/palavras.json", "w", encoding="utf-8"), ensure_ascii=False)
# junta com um respiro curto entre as partes
ent, fil = [], []
for n in range(1, len(partes) + 1):
    ent += ["-i", f"{P}/voz/p{n}.mp3"]
    fil.append(f"[{n-1}:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-17:TP=-2:LRA=9,aresample=48000,apad=pad_dur={VAO}[a{n}]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fil) + ";" + "".join(f"[a{n}]" for n in range(1, len(partes) + 1)) + f"concat=n={len(partes)}:v=0:a=1", f"{P}/voz/voz.wav"], check=True)
print("total", round(t0, 1), durs)
sil = [(round(b["s"] - a["e"], 2), a["w"], b["w"]) for a, b in zip(todas, todas[1:]) if a["p"] == b["p"] and b["s"] - a["e"] > .6]
print("pausas longas:", sil)
