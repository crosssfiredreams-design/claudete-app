"""Exporta o vídeo longo. Uso:
  python3 exportar.py cenas [n0 n1]  -> uma foto do meio de cada cena em out/longo/folha_*.jpg
  python3 exportar.py parte N        -> renderiza a parte N de 8 (out/longo/pN.mp4); pode repetir só uma
  python3 exportar.py juntar         -> junta as 8 partes com o som em out/longo.mp4"""
import json, math, os, shutil, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, R)
from computador import CHROME
P = json.load(open("src/longo/plano.json", encoding="utf-8")); TOTAL = round(P["total"] * 30); NPX = shutil.which("npx"); D = "out/longo"; NP = 8
os.makedirs(D, exist_ok=True); PAC = f"{D}/pacote"
q = lambda s: round(s * 30)
nav = ["--chrome-mode=chrome-for-testing", f"--browser-executable={CHROME}"] if CHROME else []
def pacote():
    novo = max(os.path.getmtime(os.path.join(a, f)) for a, _, fs in os.walk("src") for f in fs)
    if not os.path.exists(f"{PAC}/index.html") or os.path.getmtime(f"{PAC}/index.html") < novo:
        subprocess.run([NPX, "remotion", "bundle", "src/index.ts", f"--out-dir={PAC}", "--log=error"], check=True)
modo = sys.argv[1]
if modo == "cenas":
    pacote(); a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(P["planos"]))
    js = f"""const {{selectComposition,renderStill,openBrowser}}=require('@remotion/renderer');(async()=>{{const u=process.argv[2],qs=JSON.parse(process.argv[3]),o={{gl:'angle'}};
const x={{browserExecutable:{json.dumps(CHROME or None)},chromeMode:{json.dumps('chrome-for-testing' if CHROME else 'headless-shell')}}};
const br=await openBrowser('chrome',{{...x,chromiumOptions:o}});const c=await selectComposition({{serveUrl:u,id:'Longo',puppeteerInstance:br,chromiumOptions:o,...x}});let k=0;
await Promise.all([0,1].map(async()=>{{while(k<qs.length){{const [i,f]=qs[k++];await renderStill({{composition:c,serveUrl:u,frame:f,output:process.argv[4]+'/c'+String(i).padStart(3,'0')+'.jpg',imageFormat:'jpeg',scale:.5,puppeteerInstance:br,chromiumOptions:o,timeoutInMilliseconds:120000,...x}})}}}}));await br.close({{silent:true}}).catch(()=>0);process.exit(0)}})().catch(e=>{{console.error(e);process.exit(1)}})"""
    open(f"{D}/foto.cjs", "w").write(js)
    fr = [[i, q(p["a"] + (p["b"] - p["a"]) * .72)] for i, p in enumerate(P["planos"][a:b], a)]
    subprocess.run([shutil.which("node"), f"{D}/foto.cjs", os.path.abspath(PAC), json.dumps(fr), os.path.abspath(D)], check=True)
    ent, fil = [], []
    for k, (i, _) in enumerate(fr): ent += ["-i", f"{D}/c{i:03d}.jpg"]; fil.append(f"[{k}]scale=640:-1,drawbox=0:0:1:1,setsar=1[v{k}]")
    lay = "|".join(f"{(k % 3) * 640}_{(k // 3) * 360}" for k in range(len(fr)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fil) + ";" + "".join(f"[v{k}]" for k in range(len(fr))) + f"xstack=inputs={len(fr)}:layout={lay}:fill=black", "-frames:v", "1", f"{D}/folha_{a:03d}.jpg"], check=True)
    print("confira", f"{D}/folha_{a:03d}.jpg")
cortes = [0] + [min((q(p["a"]) for p in P["planos"]), key=lambda f: abs(f - TOTAL * k / NP)) for k in range(1, NP)] + [TOTAL]
if modo == "parte":
    pacote(); n = int(sys.argv[2]); f = f"{D}/p{n}.mp4"
    subprocess.run([NPX, "remotion", "render", PAC, "Longo", f, "--muted", "--codec=h264", "--crf=17", "--concurrency=2", "--timeout=120000", "--gl=angle", "--log=error", f"--frames={cortes[n-1]}-{cortes[n]-1}", *nav], check=True)
    print("ok parte", n, cortes[n] - cortes[n - 1], "quadros")
if modo == "juntar":
    open(f"{D}/lista.txt", "w").write("".join(f"file 'p{n}.mp4'\n" for n in range(1, NP + 1)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{D}/lista.txt", "-i", "public/longo/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "out/longo.mp4"], check=True)
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames,duration", "-of", "csv", "out/longo.mp4"], capture_output=True, text=True).stdout, "esperado", TOTAL)
