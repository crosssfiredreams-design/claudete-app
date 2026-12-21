# Importe este módulo antes de "import cairocffi" no Mac: aponta o cairo para a biblioteca do Homebrew.
import os, cffi
_LIB = next((p for p in ('/opt/homebrew/lib/libcairo.2.dylib', '/usr/local/lib/libcairo.2.dylib') if os.path.exists(p)), None)
_orig = cffi.FFI.dlopen
def _dlopen(self, name, *a, **k):
    if _LIB and isinstance(name, str) and 'cairo' in name and not name.startswith('/'):
        name = _LIB
    return _orig(self, name, *a, **k)
cffi.FFI.dlopen = _dlopen
