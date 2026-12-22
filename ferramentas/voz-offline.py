# Falar (Kokoro) e ouvir (Whisper) sem internet. Quem liga é o offline.mjs: python voz-offline.py <pasta das ferramentas> <porta>
# GET /            -> {"ok": true}
# POST /falar      {"texto": "...", "voz": "pf_dora", "vel": 1.0} -> audio/wav
# POST /preparar   carrega o modelo de ouvir, para a primeira frase não demorar
# POST /ouvir      o áudio cru (wav, mp3, ogg, opus, flac) -> {"texto": "..."}
import io, json, os, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PASTA, PORTA = sys.argv[1], int(sys.argv[2])
if os.name == 'nt': # Windows recém-instalado pode não ter estas bibliotecas da Microsoft: usa as que vêm no motor (Ollama)
    import ctypes, glob
    for d in ('vcruntime140.dll', 'vcruntime140_1.dll', 'msvcp140.dll', 'msvcp140_1.dll'):
        for c in [d] + sorted(glob.glob(os.path.join(glob.escape(PASTA), 'motor', '**', d), recursive=True)):
            try: ctypes.WinDLL(c); break
            except OSError: pass
VOZES = ('pf_dora', 'pm_alex', 'pm_santa')
# cada modelo só é carregado quando for usado pela primeira vez
modelos, travas = {}, {'falar': threading.Lock(), 'ouvir': threading.Lock()}

def voz():
    if 'falar' not in modelos:
        from kokoro_onnx import Kokoro
        modelos['falar'] = Kokoro(os.path.join(PASTA, 'voz', 'kokoro-v1.0.onnx'), os.path.join(PASTA, 'voz', 'voices-v1.0.bin'))
    return modelos['falar']

def ouvido():
    if 'ouvir' not in modelos:
        from pywhispercpp.model import Model
        modelos['ouvir'] = Model(os.path.join(PASTA, 'ouvir', 'ggml-large-v3-turbo-q5_0.bin'), n_threads=max(2, min(8, (os.cpu_count() or 4) // 2)),
                                 print_progress=False, print_realtime=False)
    return modelos['ouvir']

def falar(b):
    import soundfile as sf
    nome = b.get('voz') if b.get('voz') in VOZES else 'pf_dora'
    with travas['falar']: audio, taxa = voz().create(str(b.get('texto', ''))[:3000], voice=nome, speed=float(b.get('vel') or 1), lang='pt-br')
    wav = io.BytesIO(); sf.write(wav, audio, taxa, format='WAV'); return wav.getvalue()

# com silêncio ou barulho, este modelo às vezes "escuta" créditos de legenda que ninguém falou
INVENTADO = re.compile(r'amara\.org|^a cidade no brasil\W*$|legendas? (pela|por|em)\b|transcri[cç][aã]o e legendas|^\W*(m[uú]sica|aplausos|sil[eê]ncio)?\W*$', re.I)

DICA = 'Ditado em português do Brasil. Comandos: apaga, desfaz, pode enviar, enviar, troca uma palavra por outra.'
# comandos ditos sozinhos que este modelo costuma escrever quase certo
QUASE = [(re.compile(r'^\W*t?apagas?\W*$', re.I), 'Apaga'), (re.compile(r'^\W*pode enviar-se\W*$', re.I), 'Pode enviar')]

def ouvir(dados):
    import numpy as np, soundfile as sf
    audio, taxa = sf.read(io.BytesIO(dados), dtype='float32', always_2d=True); audio = audio.mean(axis=1)
    if taxa != 16000: audio = np.interp(np.arange(0, len(audio), taxa / 16000), np.arange(len(audio)), audio).astype('float32')
    if len(audio) < 4800 or float(np.sqrt(np.mean(audio ** 2))) < 0.0015: return ''
    # ventilador, chiado e zumbido têm força constante; fala sobe e desce o tempo todo
    n = len(audio) // 480; forca = np.sqrt(np.mean(audio[:n * 480].reshape(n, 480) ** 2, axis=1))
    if np.percentile(forca, 95) < 2 * np.percentile(forca, 10): return ''
    curto = len(audio) < 16000 * 13 # frase de ditado: olha só metade da janela de 30 s, bem mais rápido em computador simples
    audio = np.concatenate([audio, np.zeros(8000, 'float32')])
    with travas['ouvir']: partes = ouvido().transcribe(audio, language='pt', translate=False, no_context=True, audio_ctx=768 if curto else 0, initial_prompt=DICA if curto else '')
    texto = ' '.join(t for t in (p.text.strip() for p in partes) if t and not INVENTADO.search(t))
    return next((certo for r, certo in QUASE if r.match(texto)), texto)

class Atende(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def responder(self, codigo, tipo, dados):
        self.send_response(codigo); self.send_header('Content-Type', tipo); self.send_header('Content-Length', str(len(dados))); self.end_headers(); self.wfile.write(dados)
    def do_GET(self): self.responder(200, 'application/json', b'{"ok": true}')
    def do_POST(self):
        try:
            corpo = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            if self.path == '/falar': return self.responder(200, 'audio/wav', falar(json.loads(corpo or b'{}')))
            if self.path == '/preparar':
                with travas['ouvir']: ouvido()
                return self.responder(200, 'application/json', b'{"ok": true}')
            if self.path == '/ouvir': return self.responder(200, 'application/json', json.dumps({'texto': ouvir(corpo)}).encode())
            self.responder(404, 'text/plain', b'')
        except Exception as e: self.responder(500, 'text/plain; charset=utf-8', str(e).encode())

ThreadingHTTPServer(('127.0.0.1', PORTA), Atende).serve_forever()
