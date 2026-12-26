"""Instala as bibliotecas do estilo Anatomia. Uso: python3 instalar.py
O Python 3.15 do Homebrew pega a expat antiga do macOS e o pip quebra; aqui ele usa a do Homebrew só nesta execução."""
import os
import subprocess
import sys
from pathlib import Path

env = dict(os.environ)
expat = Path('/opt/homebrew/opt/expat/lib')
if expat.is_dir():
    env['DYLD_LIBRARY_PATH'] = str(expat)
extra = ['--break-system-packages'] if sys.platform == 'darwin' else []
r = subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', *extra, '--only-binary', ':all:',
                    'numpy', 'opencv-python-headless', 'pillow', 'scipy'], env=env)
sys.exit(r.returncode)
