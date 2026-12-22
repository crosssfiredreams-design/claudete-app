# roda o Blender em segundo plano: python3 rodar.py <saida> <quadros> [pct] [amostras]
import subprocess, sys, os, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.join(AQUI, '..')]
import computador
B = computador.BLENDER
if not B: sys.exit('Blender não instalado (Mac: brew install --cask blender; Windows: winget install BlenderFoundation.Blender)')
out, fr = sys.argv[1], sys.argv[2]
pct = sys.argv[3] if len(sys.argv) > 3 else '100'
amo = sys.argv[4] if len(sys.argv) > 4 else '32'
os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, 'log.txt'), 'a', encoding='utf8')
t0 = time.time()
p = subprocess.Popen([B, '-b', '--factory-startup', '--python', os.path.join(AQUI, 'motoboy_blender.py'), '--', out, fr, pct, amo],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace')
for line in p.stdout:
    if any(k in line for k in ('quadro', 'Error', 'error', 'Traceback', 'File "', 'sem ', 'atlas', 'cenário', 'elenco', 'montagem', 'FIM', 'bloom', 'view', 'glare', '  ')):
        log.write(line); log.flush()
p.wait()
log.write('saiu %d em %.0fs\n' % (p.returncode, time.time() - t0)); log.close()
print('saiu', p.returncode, '%.0fs' % (time.time() - t0))
