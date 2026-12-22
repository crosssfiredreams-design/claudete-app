# junta os quadros do Blender + flashes + áudio, e faz o lado a lado com o original
import subprocess, os
AQUI = os.path.abspath(os.environ.get('BLENDER_TESTE', 'blender-teste'))
Q = AQUI + '/blender/final'
WAV = AQUI + '/original/motoboy3d/audio/mix.wav'
import os
ORIG = os.environ.get("ORIG_VIDEO", "")  # vídeo de referência para comparar (variável ORIG_VIDEO)
DEST = os.path.expanduser('~/Downloads/02 - Nao Mexe Com Motoboy (teste Blender)')
os.makedirs(DEST, exist_ok=True)
FPS = 30
F = lambda s: int(s * FPS + 0.5)
flashes = [(F(14.6), 'white'), (F(22.9), '0xffd9a0')]
draws = []
for f0, c in flashes:
    for k, a in enumerate([1, 0.7, 0.4, 0.15]):
        draws.append("drawbox=x=0:y=0:w=iw:h=ih:color=%s@%.2f:t=fill:enable='eq(n,%d)'" % (c, a, f0 + k))
blend = DEST + '/NaoMexeComMotoboy_BLENDER.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', Q + '/%04d.png', '-i', WAV,
                '-vf', ','.join(draws), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', blend], check=True)
lado = DEST + '/COMPARACAO_original_x_blender.mp4'
fc = ("[0:v]scale=1080:1920,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial Bold.ttf:text='ORIGINAL (three.js)':x=(w-tw)/2:y=60:fontsize=54:fontcolor=white:borderw=4[a];"
      "[1:v]scale=1080:1920,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial Bold.ttf:text='BLENDER (EEVEE)':x=(w-tw)/2:y=60:fontsize=54:fontcolor=white:borderw=4[b];"
      "[a][b]hstack[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ORIG, '-i', blend, '-filter_complex', fc, '-map', '[v]', '-map', '0:a',
                '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', lado], check=True)
for p in (blend, lado):
    print(p, '%.1f MB' % (os.path.getsize(p) / 1e6))
