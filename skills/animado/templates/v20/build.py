# python3 build.py <cena> "<Nome final>"  -> out/<cena>/<Nome final>.mp4 (render em 2 partes, som, volume -14 LUFS)
import sys, subprocess, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, audio
FF = kit.FFMPEG
name, title = sys.argv[1], sys.argv[2]
m, v = kit.load(name); n = int(round(m.S['dur'] * kit.FPS)); out = kit.ROOT + f'out/{name}/'
os.makedirs(out, exist_ok=True)
h = n // 2
ps = [subprocess.Popen([sys.executable, HERE + '/kit.py', 'part', name, str(a), str(b)]) for a, b in ((0, h), (h, n))]
audio.make(name)
for p in ps: p.wait()
open(out + 'list.txt', 'w').write(f"file 'part_0.mp4'\nfile 'part_{h}.mp4'\n")
subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + 'list.txt', '-c', 'copy', out + 'mudo.mp4'], check=True)
r = subprocess.run([FF, '-nostats', '-i', out + 'audio.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); gain = -14.0 - lufs
subprocess.run([FF, '-v', 'error', '-y', '-i', out + 'mudo.mp4', '-i', out + 'audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', f'volume={gain:.1f}dB,alimiter=limit=0.95', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                out + title + '.mp4'], check=True)
for f in os.listdir(out):
    if f.startswith('part_'): os.remove(out + f)
print('PRONTO', title, f'{lufs:.1f} LUFS -> -14')
