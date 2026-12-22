#!/usr/bin/env python3
"""ver.py — transforma vídeo / áudio / imagem / link em material que o Claude consegue LER.

Uso:
  python3 ver.py <arquivo | pasta | URL> [opções]
  python3 ver.py --instalar            # baixa o modelo do whisper (1x só)

Opções:
  --saida DIR        pasta de saída (padrão: meu-ambiente/analises/<nome>)
  --corte 0.30       sensibilidade da detecção de cortes (menor = mais cortes)
  --cada 1.0         além dos cortes, 1 quadro a cada N segundos (0 = desliga)
  --trecho A-B       análise quadro a quadro só desse trecho (ex.: 3.2-4.5)
  --fps 30           fps do --trecho (padrão: fps original)
  --grade 4x3        colunas x linhas de cada folha de quadros
  --largura 1600     largura de cada folha (px)
  --idioma auto      idioma da transcrição (pt, en, es, auto)
  --sem-fala         não transcreve
Só usa ffmpeg/ffprobe/whisper-cli/yt-dlp + Python padrão.
"""
import json, os, re, shutil, subprocess, sys, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
AMBIENTE = Path(os.environ.get('AMBIENTE') or next(
    (p for p in AQUI.parents if (p / '.claude').is_dir() and p.name != '.claude'), AQUI.parent))
MODELOS = AMBIENTE / 'ferramentas' / 'modelos'
MODELO_URL = 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin'
WIN = sys.platform == 'win32'
WHISPER_WIN = AMBIENTE / 'ferramentas' / 'whisper'  # no Windows o --instalar baixa o whisper aqui
WHISPER_URL = 'https://github.com/ggml-org/whisper.cpp/releases/download/v1.9.2/whisper-bin-x64.zip'


def programa(nome):
    achado = shutil.which(nome)
    if achado: return achado
    if WIN:
        achado = next(WHISPER_WIN.rglob(nome + '.exe'), None) or next(  # instalado agora há pouco pelo winget
            (Path(os.environ.get('LOCALAPPDATA', '')) / 'Microsoft' / 'WinGet').rglob(nome + '.exe'), None)
        return str(achado) if achado else nome
    return '/opt/homebrew/bin/' + nome


FF = programa('ffmpeg')
FP = programa('ffprobe')
WH = programa('whisper-cli')
YT = programa('yt-dlp')
AUD = {'.mp3', '.wav', '.m4a', '.aac', '.ogg', '.opus', '.flac'}
IMG = {'.png', '.jpg', '.jpeg', '.webp', '.heic', '.bmp', '.tif', '.tiff'}


def rodar(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', **kw)
    except FileNotFoundError:
        nome = Path(cmd[0]).stem
        ajuda = ('rode: python ver.py --instalar' if nome == 'whisper-cli' else
                 'rode: winget install ' + ('yt-dlp.yt-dlp' if nome == 'yt-dlp' else 'Gyan.FFmpeg')) if WIN else (
                 'rode: brew install ' + {'whisper-cli': 'whisper-cpp', 'ffprobe': 'ffmpeg'}.get(nome, nome))
        sys.exit(f'falta o programa {nome} — {ajuda}')


def ts(s):
    s = max(0.0, s); m, r = divmod(s, 60)
    return f'{int(m):02d}:{r:05.2f}'


# ---------------------------------------------------------------- modelo
def modelo():
    if os.environ.get('WHISPER_MODEL') and Path(os.environ['WHISPER_MODEL']).exists():
        return Path(os.environ['WHISPER_MODEL'])
    achados = sorted(MODELOS.glob('ggml-*.bin'), key=lambda p: p.stat().st_size, reverse=True)
    return achados[0] if achados else None


def instalar():
    if WIN and not Path(WH).exists():
        import zipfile
        WHISPER_WIN.mkdir(parents=True, exist_ok=True)
        print('baixando o whisper para Windows…', flush=True)
        zip_ = WHISPER_WIN / 'whisper.zip'
        urllib.request.urlretrieve(WHISPER_URL, zip_)
        with zipfile.ZipFile(zip_) as z: z.extractall(WHISPER_WIN)
        zip_.unlink()
    MODELOS.mkdir(parents=True, exist_ok=True)
    destino = MODELOS / MODELO_URL.rsplit('/', 1)[1]
    if destino.exists() and destino.stat().st_size > 100e6:
        print('modelo já está em', destino); return
    print('baixando', MODELO_URL, '(~550 MB)…', flush=True)
    tmp = destino.with_suffix('.part')
    urllib.request.urlretrieve(MODELO_URL, tmp)
    tmp.rename(destino)
    print('ok:', destino)


# ---------------------------------------------------------------- entrada
def baixar(url, pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    r = rodar([YT, '-q', '--no-playlist', '-f', 'bv*[height<=1080]+ba/b', '--merge-output-format', 'mp4',
               '--write-info-json', '-o', str(pasta / 'fonte.%(ext)s'), url])
    arqs = [p for p in pasta.glob('fonte.*') if p.suffix != '.json']
    if r.returncode or not arqs:
        sys.exit(f'yt-dlp falhou: {r.stderr.strip()[-800:]}')
    return arqs[0]


def sondar(p):
    r = rodar([FP, '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', str(p)])
    d = json.loads(r.stdout or '{}')
    v = next((s for s in d.get('streams', []) if s['codec_type'] == 'video'
              and not s.get('disposition', {}).get('attached_pic')), None)
    a = next((s for s in d.get('streams', []) if s['codec_type'] == 'audio'), None)
    fps = 0.0
    if v:
        n, _, q = (v.get('avg_frame_rate') or v.get('r_frame_rate') or '0/1').partition('/')
        fps = float(n) / float(q) if float(q or 0) else 0.0
    return {'dur': float(d.get('format', {}).get('duration', 0) or 0), 'video': v, 'audio': a, 'fps': round(fps, 3),
            'w': v and v.get('width'), 'h': v and v.get('height')}


# ---------------------------------------------------------------- vídeo
def cortes(p, limiar):
    r = rodar([FF, '-hide_banner', '-i', str(p), '-an', '-vf', f"select='gt(scene,{limiar})',showinfo", '-f', 'null', '-'])
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]


def quadro(p, t, destino, larg=540):
    rodar([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(p), '-frames:v', '1',
           '-vf', f'scale={larg}:-2', '-q:v', '3', str(destino)])
    return destino.exists()


def folhas(imgs, pasta, prefixo, grade, largura):
    """Junta quadros [(tempo, arquivo)] em folhas CxL. Retorna [(arquivo, [(posição, tempo)])]."""
    c, l = map(int, grade.lower().split('x')); por = c * l
    pasta.mkdir(parents=True, exist_ok=True); saida = []
    for i in range(0, len(imgs), por):
        lote = imgs[i:i + por]
        tmp = pasta / f'_tmp_{prefixo}'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
        for j, (_, f) in enumerate(lote):
            shutil.copy(f, tmp / f'{j:03d}.jpg')
        n = i // por + 1
        nome = pasta / f'{prefixo}_{n:02d}.jpg'
        cel = largura // c
        linhas = -(-len(lote) // c)
        rodar([FF, '-v', 'error', '-y', '-framerate', '1', '-i', str(tmp / '%03d.jpg'),
               '-vf', f'scale={cel - 6}:-2,pad={cel}:ih+6:3:3:white,tile={c}x{linhas}:color=white',
               '-frames:v', '1', '-q:v', '3', str(nome)])
        shutil.rmtree(tmp, ignore_errors=True)
        if nome.exists():
            saida.append((nome, [(k + 1, t) for k, (t, _) in enumerate(lote)]))
    return saida


def trecho_denso(p, a, b, fps, pasta, grade, largura):
    tmp = pasta / '_denso'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    rodar([FF, '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', str(p), '-vf',
           f'fps={fps},scale=480:-2', '-q:v', '3', str(tmp / '%05d.jpg')])
    fs = sorted(tmp.glob('*.jpg'))
    r = folhas([(a + k / fps, f) for k, f in enumerate(fs)], pasta / 'quadro_a_quadro', f'trecho_{a:g}-{b:g}', grade, largura)
    shutil.rmtree(tmp, ignore_errors=True)
    return r


# ---------------------------------------------------------------- áudio
def audio_wav(p, pasta):
    w = pasta / 'audio_16k.wav'
    rodar([FF, '-v', 'error', '-y', '-i', str(p), '-vn', '-ac', '1', '-ar', '16000', str(w)])
    return w if w.exists() and w.stat().st_size > 1000 else None


def transcrever(wav, pasta, idioma):
    m = modelo()
    if not m:
        return None, 'modelo do whisper não instalado — rode: python3 ver.py --instalar'
    base = pasta / 'transcricao'
    r = rodar([WH, '-m', str(m), '-f', str(wav), '-l', idioma, '-t', str(min(8, os.cpu_count() or 4)),
               '-np', '-ojf', '-osrt', '-of', str(base)])
    js = base.with_suffix('.json')
    if r.returncode or not js.exists():
        r = rodar([WH, '-m', str(m), '-f', str(wav), '-l', idioma, '-np', '-oj', '-osrt', '-of', str(base)])
    if not js.exists():
        return None, f'whisper falhou: {r.stderr.strip()[-500:]}'
    d = json.loads(js.read_text(encoding='utf8', errors='ignore'))
    segs, palavras = [], []
    for s in d.get('transcription', []):
        a, b = s['offsets']['from'] / 1000, s['offsets']['to'] / 1000
        segs.append((a, b, s['text'].strip()))
        atual = None
        for tk in s.get('tokens', []):
            t = tk.get('text', '')
            if t.startswith('[_') or t.startswith('<|') or 'offsets' not in tk:
                continue
            ta, tb = tk['offsets']['from'] / 1000, tk['offsets']['to'] / 1000
            if atual is None or t.startswith(' '):
                if atual: palavras.append(atual)
                atual = [ta, tb, t.strip()]
            else:
                atual[1] = tb; atual[2] += t
        if atual: palavras.append(atual)
    # o whisper "alucina" frases-padrão quando só há música/ruído: descarta
    if segs and all(alucinacao(t) for _, _, t in segs):
        for x in (pasta / 'palavras.json', base.with_suffix('.srt')):
            x.unlink(missing_ok=True)
        return [], 'sem fala detectada (só música/efeitos) — a transcrição foi descartada'
    segs = [s for s in segs if not alucinacao(s[2])]
    if palavras:
        (pasta / 'palavras.json').write_text(json.dumps(
            [{'w': w, 's': round(a, 2), 'e': round(b, 2)} for a, b, w in palavras], ensure_ascii=False), encoding='utf8')
    return segs, None


ALUCINACOES = ('thank you', 'thanks for watching', 'obrigado', 'obrigada', 'tchau', 'legendas pela comunidade',
               'amara org', 'subtitles by', 'inscreva se', 'música', 'music', 'aplausos', 'applause', 'risos', 'silêncio',
               'you', 'bye', 'gracias', 'sous titres')


def alucinacao(t):
    limpo = re.sub(r'[\[\]()*♪.,!?¡¿…\-\s]+', ' ', t.lower()).strip()
    return not limpo or limpo in ALUCINACOES or (len(limpo) < 25 and any(limpo.startswith(a) for a in ALUCINACOES))


def silencios(wav):
    r = rodar([FF, '-hide_banner', '-i', str(wav), '-af', 'silencedetect=n=-35dB:d=0.35', '-f', 'null', '-'])
    ini = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r.stderr)]
    fim = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    return list(zip(ini, fim))


def volume(p):
    r = rodar([FF, '-hide_banner', '-i', str(p), '-vn', '-af', 'ebur128', '-f', 'null', '-'])
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); lra = re.findall(r'LRA:\s+([\d.]+) LU', r.stderr)
    return (i[-1] if i else '?'), (lra[-1] if lra else '?')


def imagens_som(p, pasta):
    esp, onda = pasta / 'espectrograma.png', pasta / 'forma_de_onda.png'
    rodar([FF, '-v', 'error', '-y', '-i', str(p), '-lavfi', 'showspectrumpic=s=1600x500:legend=1:scale=log', str(esp)])
    rodar([FF, '-v', 'error', '-y', '-i', str(p), '-filter_complex', 'showwavespic=s=1600x240:colors=0x2b6cb0',
           '-frames:v', '1', str(onda)])
    return [x for x in (esp, onda) if x.exists()]


# ---------------------------------------------------------------- principal
def analisar(fonte, o):
    url = re.match(r'https?://', str(fonte))
    bruto = re.sub(r'^https?://(www\.)?', '', str(fonte)) if url else Path(str(fonte).rstrip('/')).stem
    nome = re.sub(r'[^\w-]+', '_', bruto)[:60].strip('_') or 'midia'
    pasta = Path(o['saida']).expanduser() if o['saida'] else AMBIENTE / 'analises' / nome
    pasta.mkdir(parents=True, exist_ok=True)
    arq = baixar(str(fonte), pasta / 'fonte') if url else Path(fonte).expanduser().resolve()
    if not arq.exists():
        sys.exit(f'não achei: {arq}')
    rel = [f'# Análise: {fonte}', '', f'- arquivo: `{arq}`', f'- pasta da análise: `{pasta}`']
    ler = []  # o que o Claude deve abrir com Read

    # ---- imagem única ou pasta de imagens
    if arq.is_dir() or arq.suffix.lower() in IMG:
        fotos = sorted(x for x in (arq.iterdir() if arq.is_dir() else [arq]) if x.suffix.lower() in IMG)
        red = pasta / 'imagens'; red.mkdir(exist_ok=True); lista = []
        for k, f in enumerate(fotos):
            d = red / f'{k + 1:03d}.jpg'
            rodar([FF, '-v', 'error', '-y', '-i', str(f), '-vf', "scale='min(1568,iw)':-2", '-q:v', '3', str(d)])
            lista.append((k + 1, d if d.exists() else f, f))
        rel += ['', f'## Imagens ({len(lista)})'] + [f'- {k}. `{d}`  (original: {f.name})' for k, d, f in lista]
        if len(lista) > 6:
            fl = folhas([(k, d) for k, d, _ in lista], pasta / 'folhas', 'imagens', o['grade'], o['largura'])
            rel += ['', '### Folhas (visão geral)'] + [f'- `{f}` — imagens {m[0][1]}–{m[-1][1]}' for f, m in fl]
            ler += [str(f) for f, _ in fl]
        else:
            ler += [str(d) for _, d, _ in lista]
        return fim(pasta, rel, ler)

    info = sondar(arq)
    rel += [f'- duração: {info["dur"]:.2f}s',
            f'- vídeo: {info["w"]}x{info["h"]} @ {info["fps"]} fps' if info['video'] else '- vídeo: não',
            f'- áudio: {"sim" if info["audio"] else "não"}']

    # ---- vídeo
    planos = []
    if info['video'] and arq.suffix.lower() not in AUD:
        cs = cortes(arq, o['corte'])
        bordas = [0.0] + cs + [info['dur']]
        planos = [(bordas[i], bordas[i + 1]) for i in range(len(bordas) - 1) if bordas[i + 1] - bordas[i] > 0.04]
        rel += ['', '## Cortes / planos', f'- {len(planos)} planos, {len(cs)} cortes, plano médio '
                f'{info["dur"] / max(1, len(planos)):.2f}s, {len(cs) / max(info["dur"], 0.01) * 60:.1f} cortes/min']
        tempos = set()
        for a, b in planos:  # começo de cada plano (+ meio e fim se for longo)
            tempos.add(round(min(a + 0.08, (a + b) / 2), 2))
            if b - a > 2.5: tempos.update({round((a + b) / 2, 2), round(b - 0.15, 2)})
        if o['cada'] > 0:
            t = 0.0
            while t < info['dur']:
                tempos.add(round(t, 2)); t += o['cada']
        tempos = sorted(x for x in tempos if x < info['dur'] - 0.03)
        # junta tempos muito próximos (< 0,25s)
        filtrado = []
        for t in tempos:
            if not filtrado or t - filtrado[-1] >= 0.25: filtrado.append(t)
        tempos = filtrado
        if len(tempos) > 240:
            passo = len(tempos) / 240; tempos = [tempos[int(i * passo)] for i in range(240)]
        qd = pasta / 'quadros'; qd.mkdir(exist_ok=True); imgs = []
        for t in tempos:
            f = qd / f't{t:08.2f}.jpg'
            if f.exists() or quadro(arq, t, f): imgs.append((t, f))
        fl = folhas(imgs, pasta / 'folhas', 'folha', o['grade'], o['largura'])
        cortes_set = {round(min(a + 0.08, (a + b) / 2), 2) for a, b in planos}
        rel += ['', '## Folhas de quadros', 'Posição na grade: esquerda→direita, cima→baixo. `*` = primeiro quadro de um plano novo (logo após um corte).']
        for f, mapa in fl:
            rel.append(f'- `{f.name}`: ' + ', '.join(f'{p}={ts(t)}{"*" if t in cortes_set else ""}' for p, t in mapa))
        ler += [str(f) for f, _ in fl]
        if o['trecho']:
            a, b = map(float, o['trecho'].split('-'))
            fps = o['fps'] or info['fps'] or 30
            fl2 = trecho_denso(arq, a, b, fps, pasta, o['grade'], o['largura'])
            rel += ['', f'## Quadro a quadro {ts(a)}–{ts(b)} @ {fps:g} fps']
            for f, mapa in fl2:
                rel.append(f'- `{f.name}`: ' + ', '.join(f'{p}={ts(t)}' for p, t in mapa))
            ler += [str(f) for f, _ in fl2]

    # ---- som
    segs = []
    if info['audio']:
        wav = audio_wav(arq, pasta)
        if wav:
            lufs, lra = volume(arq)
            sil = silencios(wav)
            rel += ['', '## Som', f'- volume integrado: {lufs} LUFS · variação (LRA): {lra} LU',
                    f'- pausas ≥0,35s: {len(sil)}' + (': ' + ', '.join(f'{ts(a)}–{ts(b)}' for a, b in sil[:40]) if sil else '')]
            ims = imagens_som(arq, pasta)
            rel += [f'- `{x.name}` — espectrograma: batidas/SFX = riscos verticais, voz = faixa 100–4000 Hz, '
                    f'música/notas = linhas horizontais; forma de onda: picos e silêncios' for x in ims[:1]]
            ler += [str(x) for x in ims]
            if not o['sem_fala']:
                segs, erro = transcrever(wav, pasta, o['idioma'])
                if erro: rel += [f'- ⚠️ {erro}']; segs = segs or []

    if segs:
        rel += ['', '## Transcrição (com tempo)'] + [f'- [{ts(a)}–{ts(b)}] {t}' for a, b, t in segs]
        if (pasta / 'palavras.json').exists():
            rel += ['', f'- tempo de cada palavra: `{pasta / "palavras.json"}`']
    if planos:
        rel += ['', '## Linha do tempo (plano × fala)', '| # | início | fim | dur | fala nesse plano |', '|---|---|---|---|---|']
        for i, (a, b) in enumerate(planos, 1):
            fala = ' '.join(t for sa, sb, t in segs if sa < b and sb > a)[:160].replace('|', '/')
            rel.append(f'| {i} | {ts(a)} | {ts(b)} | {b - a:.2f}s | {fala} |')
    return fim(pasta, rel, ler)


def fim(pasta, rel, ler):
    rel += ['', '## Abrir com Read (nesta ordem)'] + [f'- `{x}`' for x in ler]
    r = pasta / 'RELATORIO.md'; r.write_text('\n'.join(rel) + '\n', encoding='utf8')
    print(f'RELATORIO: {r}\n{len(ler)} imagens para ler')
    return r


if __name__ == '__main__':
    for saida in (sys.stdout, sys.stderr): saida.reconfigure(encoding='utf8', errors='replace')
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        print(__doc__); sys.exit(0)
    if a[0] == '--instalar':
        instalar(); sys.exit(0)
    o = {'saida': None, 'corte': 0.30, 'cada': 1.0, 'trecho': None, 'fps': None, 'grade': '4x3',
         'largura': 1600, 'idioma': 'auto', 'sem_fala': False}
    fonte, i = None, 0
    while i < len(a):
        k = a[i]
        if k == '--sem-fala': o['sem_fala'] = True
        elif k.startswith('--'):
            chave = k[2:].replace('-', '_'); v = a[i + 1]; i += 1
            o[chave] = float(v) if chave in ('corte', 'cada', 'fps') else (int(v) if chave == 'largura' else v)
        else: fonte = k
        i += 1
    if not fonte: sys.exit('faltou o arquivo, pasta ou link')
    analisar(fonte, o)
