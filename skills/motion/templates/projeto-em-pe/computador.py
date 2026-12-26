# O que muda de um computador para outro (Mac, Windows, Linux) nos moldes em Python.
# Os moldes acham este arquivo na própria pasta ou nas de cima. Ao copiar um molde para a pasta de um vídeo, copie junto.
#   fonte(caminho)   -> a fonte pedida, ou a equivalente que existir neste computador ('#n' = índice dentro do .ttc)
#   contexto_gl()    -> placa de vídeo (moderngl)
#   CHROME, BLENDER  -> programas
# Importar este arquivo também faz o "import cairocffi" funcionar (Mac: Homebrew; Windows: pip install pycairo).
import os, sys, glob, shutil

WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
CASA = os.path.expanduser('~')
_PROGRAMAS = [p for p in (os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)'), os.environ.get('LOCALAPPDATA')) if p]


def _achar(*padroes):
    for p in padroes:
        a = sorted(glob.glob(p))
        if a: return a[-1]
    return None


CHROME = os.environ.get('CHROME') or (_achar(*[os.path.join(p, 'Google', 'Chrome', 'Application', 'chrome.exe') for p in _PROGRAMAS]) if WIN
          else _achar('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if MAC else shutil.which('google-chrome'))
BLENDER = os.environ.get('BLENDER') or shutil.which('blender') or (
    _achar(*[os.path.join(p, 'Blender Foundation', 'Blender*', 'blender.exe') for p in _PROGRAMAS]) if WIN
    else _achar('/Applications/Blender.app/Contents/MacOS/Blender'))

# ---------- fontes ----------
_PASTAS = ([os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'), os.path.join(os.environ.get('LOCALAPPDATA', CASA), 'Microsoft', 'Windows', 'Fonts')] if WIN
           else [CASA + '/Library/Fonts', '/Library/Fonts', '/System/Library/Fonts', '/System/Library/Fonts/Supplemental'] if MAC
           else ['/usr/share/fonts', CASA + '/.fonts'])
# sem a fonte instalada: a que já vem no sistema (Windows, Mac)
_RESERVA = [
    ('DejaVuSansMono-Bold', 'consolab.ttf', 'Menlo.ttc#1'), ('DejaVuSansMono', 'consola.ttf', 'Menlo.ttc#0'),
    ('Inter-Bold', 'segoeuib.ttf', 'HelveticaNeue.ttc#1'), ('Inter-Medium', 'seguisb.ttf', 'HelveticaNeue.ttc#10'),
    ('Inter-Regular', 'segoeui.ttf', 'HelveticaNeue.ttc#0'),
    ('NotoSerif-Italic', 'georgiai.ttf', 'Georgia Italic.ttf'), ('NotoSerif', 'georgia.ttf', 'Georgia.ttf'),
    ('NotoSansCJK', 'msyh.ttc#0', 'Arial Unicode.ttf'), ('NotoSansArabic', 'segoeui.ttf', 'Arial Unicode.ttf'),
    ('NotoSansHebrew', 'segoeui.ttf', 'Arial Unicode.ttf'), ('NotoSansThai', 'LeelawUI.ttf', 'Arial Unicode.ttf'),
    ('NotoSansLao', 'LeelawUI.ttf', 'Lao Sangam MN.ttf'), ('NotoSansKhmer', 'LeelawUI.ttf', 'Khmer Sangam MN.ttf'),
    ('NotoSansMyanmar', 'mmrtext.ttf', 'Myanmar Sangam MN.ttc#0'), ('NotoSansEthiopic', 'ebrima.ttf', 'KefaIII.ttf'),
    ('NotoSansGeorgian', 'segoeui.ttf', 'Arial Unicode.ttf'), ('NotoSansArmenian', 'segoeui.ttf', 'Arial Unicode.ttf'),
    ('NotoSans-', 'segoeui.ttf', 'Arial Unicode.ttf'), ('NotoSans', 'Nirmala.*', 'Arial Unicode.ttf'),  # as da Índia
    ('PressStart', 'consolab.ttf', 'Menlo.ttc#1'),
]


def _nas_pastas(nome):
    nome, _, i = nome.partition('#')
    for p in _PASTAS:
        a = glob.glob(os.path.join(p, '**', nome), recursive=True)
        if a: return a[0] + ('#' + i if i else '')
    return None


def fonte(caminho):
    if os.path.exists(caminho.split('#')[0]): return caminho
    nome = caminho.replace('\\', '/').rsplit('/', 1)[-1]
    achada = _nas_pastas(nome)
    if achada: return achada
    for comeco, win, mac in _RESERVA:
        if nome.startswith(comeco):
            achada = _nas_pastas(win if WIN else mac)
            if achada: return achada
    achada = _nas_pastas('segoeui.ttf' if WIN else 'Arial Unicode.ttf' if MAC else 'DejaVuSans.ttf')
    if not achada: raise FileNotFoundError('não achei a fonte ' + nome + ' neste computador')
    return achada


def abrir_fonte(caminho, tamanho):
    """ImageFont.truetype que entende '#n' e a fonte equivalente deste computador."""
    from PIL import ImageFont
    p, _, i = fonte(caminho).partition('#')
    try: return ImageFont.truetype(p, tamanho, index=int(i or 0), layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype(p, tamanho, index=int(i or 0))


# ---------- placa de vídeo ----------
def contexto_gl():
    import moderngl
    if WIN or MAC: return moderngl.create_standalone_context(require=330)
    return moderngl.create_standalone_context(backend='egl')


# ---------- cairo ----------
def _cairo():
    if WIN:
        try: import cairocffi  # noqa: F401 (só funciona se a DLL do cairo estiver instalada)
        except Exception:
            try:
                import cairo  # pycairo: já traz o cairo dentro e tem os mesmos comandos
                sys.modules['cairocffi'] = cairo
            except ImportError: pass
    elif MAC:
        lib = _achar('/usr/local/lib/libcairo.2.dylib', '/opt/homebrew/lib/libcairo.2.dylib')
        try: import cffi
        except ImportError: return
        original = cffi.FFI.dlopen
        def dlopen(self, nome, *a, **k):
            if lib and isinstance(nome, str) and 'cairo' in nome and not nome.startswith('/'): nome = lib
            return original(self, nome, *a, **k)
        cffi.FFI.dlopen = dlopen


_cairo()
