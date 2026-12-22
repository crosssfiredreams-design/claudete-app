# Junta as partes da voz (ElevenLabs) numa faixa só, encurta pausas longas e (opcional) acelera um pouco,
# recalculando o tempo de cada palavra. Uso:
#   python juntar_voz.py trans_raw.json p1.mp3 p2.mp3 ... [--tempo 1.06]
# trans_raw.json = resultado do creative_get_flow_run_status das transcrições (lista "transcripts", na ordem das partes).
# Saída: voice48.wav (48 kHz, 24 bits) e words.json [{w, s, e}] na pasta atual. Precisa de ffmpeg, numpy, soundfile.
import json, subprocess, sys
import numpy as np, soundfile as sf
args = sys.argv[1:]; tempo = 1.0
if "--tempo" in args: i = args.index("--tempo"); tempo = float(args[i + 1]); del args[i:i + 2]
trans, parts = args[0], args[1:]
SR = 48000; d = json.load(open(trans, encoding="utf8")); out = []; W = []; cur = 0.0
for pi, (tr, mp3) in enumerate(zip(d["transcripts"], parts)):
    wav = f"_p{pi}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav)
    ws = [w for w in tr["words"] if w.get("type", "word") == "word"]
    pieces = []; s0 = max(0, ws[0]["start"] - 0.12)
    for i in range(len(ws) - 1):
        e, n = ws[i]["end"], ws[i + 1]["start"]; g = n - e
        tgt = 0.62 if g > 0.9 else 0.42 if g > 0.5 else None
        if tgt: pieces.append((s0, e + tgt / 2)); s0 = n - tgt / 2
    pieces.append((s0, min(len(a) / SR, ws[-1]["end"] + 0.25)))
    def mp(t):
        acc = 0
        for x, y in pieces:
            if t <= y: return acc + max(0, t - x)
            acc += y - x
        return acc
    for w in ws: W.append({"w": w["text"], "s": round(cur + mp(w["start"]), 3), "e": round(cur + mp(w["end"]), 3)})
    f = int(0.006 * SR)
    for x, y in pieces:
        seg = a[int(x * SR):int(y * SR)].copy(); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        out.append(seg); cur += len(seg) / SR
    out.append(np.zeros(int(0.75 * SR))); cur += 0.75
sf.write("_voice.wav", np.concatenate(out), SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_voice.wav", "-af", f"atempo={tempo}", "-ar", str(SR), "-c:a", "pcm_s24le", "voice48.wav"], check=True)
for w in W: w["s"] = round(w["s"] / tempo, 3); w["e"] = round(w["e"] / tempo, 3)
json.dump(W, open("words.json", "w", encoding="utf8"), ensure_ascii=False)
print("duração:", sf.info("voice48.wav").duration, "s  palavras:", len(W))
