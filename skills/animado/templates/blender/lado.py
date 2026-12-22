import subprocess, os
import os
ORIG = os.environ.get("ORIG_VIDEO", "")  # vídeo de referência para comparar (variável ORIG_VIDEO)
DEST = os.path.expanduser('~/Downloads/02 - Nao Mexe Com Motoboy (teste Blender)')
blend = DEST + '/NaoMexeComMotoboy_BLENDER.mp4'
lado = DEST + '/COMPARACAO_esq-original_dir-blender.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ORIG, '-i', blend, '-filter_complex', '[0:v]scale=1080:1920[a];[1:v]scale=1080:1920[b];[a][b]hstack[v]',
                '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', lado], check=True)
for p in (blend, lado):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
    print(os.path.basename(p), r, '%.1f MB' % (os.path.getsize(p) / 1e6))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '24', '-i', lado, '-vframes', '1', '-vf', 'scale=1080:960', os.path.join(os.path.abspath(os.environ.get('BLENDER_TESTE', 'blender-teste')), 'blender', 'amostra_lado.jpg')])
