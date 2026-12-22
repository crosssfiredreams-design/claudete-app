import subprocess, os
import os
ORIG = os.environ.get("ORIG_VIDEO", "")  # vídeo de referência para comparar (variável ORIG_VIDEO)
D = os.path.join(os.path.abspath(os.environ.get('BLENDER_TESTE', 'blender-teste')), 'orig_q')
os.makedirs(D, exist_ok=True)
for f in [45, 130, 250, 300, 390, 470, 560, 630, 670, 720, 760, 800, 900, 950]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.4f' % (f / 30 + 0.001), '-i', ORIG, '-vf', 'scale=540:960', '-vframes', '1', os.path.join(D, '%04d.png' % f)])
print(sorted(os.listdir(D)))
