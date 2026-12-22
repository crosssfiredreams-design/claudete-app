# junta original (esq) x blender (dir) dos quadros de teste em folhas de 4 pares
import subprocess, os, sys
B = sys.argv[1]
O = os.path.join(os.path.abspath(os.environ.get('BLENDER_TESTE', 'blender-teste')), 'orig_q')
fs = sorted(f for f in os.listdir(B) if f.endswith('.png') and os.path.exists(os.path.join(O, f)))
for k in range(0, len(fs), 4):
    grp = fs[k:k + 4]
    args, flt = [], []
    for i, f in enumerate(grp):
        args += ['-i', os.path.join(O, f), '-i', os.path.join(B, f)]
        flt.append('[%d:v]scale=360:640[o%d];[%d:v]scale=360:640[b%d];[o%d][b%d]hstack[p%d]' % (2 * i, i, 2 * i + 1, i, i, i, i))
    n = len(grp)
    flt.append(''.join('[p%d]' % i for i in range(n)) + ('hstack=inputs=%d' % n if n > 1 else 'null') + '[out]')
    out = os.path.join(B, 'folha_%d.jpg' % (k // 4))
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args + ['-filter_complex', ';'.join(flt), '-map', '[out]', '-q:v', '3', out])
    print(out, grp)
