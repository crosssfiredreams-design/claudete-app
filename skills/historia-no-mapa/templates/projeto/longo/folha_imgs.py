"""Mede as imagens, grava as proporções em src/longo/imgs.json e monta uma folha para conferir."""
import glob, json, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fs = sorted(glob.glob(f"{R}/public/longo/*.jpg") + glob.glob(f"{R}/public/longo/*.png")) + sorted(glob.glob(f"{R}/public/img/*.jpg"))
d, ent, fil = {}, [], []
for i, f in enumerate(fs):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(",").split(",")[:2])
    n = os.path.basename(f).rsplit(".", 1)[0]
    d[n] = {"src": os.path.relpath(f, f"{R}/public"), "r": round(h / w, 4)}
    print(n, w, h)
    ent += ["-i", f]; fil.append(f"[{i}]scale=380:380:force_original_aspect_ratio=decrease,pad=380:380,setsar=1,format=yuv420p[v{i}]")
json.dump(d, open(f"{R}/src/longo/imgs.json", "w"), indent=1)
lay = "|".join(f"{(i % 5) * 380}_{(i // 5) * 380}" for i in range(len(fs)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fil) + ";" + "".join(f"[v{i}]" for i in range(len(fs))) + f"xstack=inputs={len(fs)}:layout={lay}:fill=black", "-frames:v", "1", f"{R}/out/imgs.jpg"], check=True)
