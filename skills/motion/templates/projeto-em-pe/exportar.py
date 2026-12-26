"""Exporta o vídeo. Uso:
  python3 exportar.py fotos   -> render rápido e out/folha.jpg (2 fotos por segundo) para conferir
  python3 exportar.py         -> final em Full HD com som (out/video.mp4)
  python3 exportar.py som     -> troca só o som do final, sem renderizar a imagem de novo"""
import json, math, os, shutil, subprocess, sys
P = os.path.dirname(os.path.abspath(__file__)); os.chdir(P); sys.path.insert(0, P)
from computador import CHROME
T = json.load(open("src/tempo.json", encoding="utf-8")); TOTAL = round(T["total"] * 30)
MODO = sys.argv[1] if len(sys.argv) > 1 else "final"
NPX = shutil.which("npx") or sys.exit("falta o Node.js (npx)")
os.makedirs("out", exist_ok=True)
if not os.path.isdir("node_modules"):
    subprocess.run([shutil.which("npm"), "install", "--no-audit", "--no-fund"], check=True)

def render(saida, *extra):
    cmd = [NPX, "remotion", "render", "src/index.ts", "Motion", saida, "--muted", "--codec=h264", "--concurrency=2",
           "--timeout=120000", "--gl=angle", "--log=error", *extra]
    if CHROME: cmd += ["--chrome-mode=chrome-for-testing", f"--browser-executable={CHROME}"]
    return subprocess.Popen(cmd)

def folha(video, filtro):
    n = math.ceil(T["total"] * 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"{filtro}scale=200:-1,tile=12x{math.ceil(n / 12)}", "-frames:v", "1", "out/folha.jpg"], check=True)
    print("confira out/folha.jpg")

subprocess.run([sys.executable, "som.py"], check=True)
if MODO == "fotos":
    if render("out/fotos.mp4", "--every-nth-frame=15", "--scale=0.5").wait(): sys.exit("falhou o render")
    folha("out/fotos.mp4", ""); sys.exit()
if MODO == "final":
    # duas partes ao mesmo tempo, cortadas na troca de cena mais perto do meio
    corte = min((round(a * 30) for a, _ in list(T["cenas"].values())[1:]), key=lambda f: abs(f - TOTAL / 2), default=TOTAL // 2)
    ps = [render("out/p1.mp4", f"--frames=0-{corte - 1}", "--crf=16"), render("out/p2.mp4", f"--frames={corte}-{TOTAL - 1}", "--crf=16")]
    if any([p.wait() for p in ps]): sys.exit("falhou o render")
    open("out/lista.txt", "w").write("file 'p1.mp4'\nfile 'p2.mp4'\n")
F = "out/video.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "out/lista.txt", "-i", "public/mix.wav", "-map", "0:v", "-map", "1:a",
    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", F], check=True)
subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,nb_read_frames,duration", "-of", "csv", F])
folha(F, "fps=2,")
print("PRONTO", os.path.abspath(F))
