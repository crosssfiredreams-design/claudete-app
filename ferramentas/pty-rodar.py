#!/usr/bin/env python3
"""Roda um comando dentro de um terminal "de mentira" (pty), pra programas que exigem Terminal.
Uso: python3 pty-rodar.py <comando> [args...]
- o que o programa escreve sai no stdout deste script
- o que chega no stdin deste script é digitado no programa
- terminal largo (500 colunas) pra nada quebrar de linha
"""
import fcntl, os, select, struct, subprocess, sys, termios

mestre, escravo = os.openpty()
fcntl.ioctl(escravo, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 500, 0, 0))
proc = subprocess.Popen(sys.argv[1:], stdin=escravo, stdout=escravo, stderr=escravo,
                        start_new_session=True, close_fds=True)
os.close(escravo)

# se este ajudante for fechado (cancelar / tempo esgotado), fecha o programa junto: nada fica rodando escondido
import signal
def fechar_tudo(*_):
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except Exception:
        pass
    sys.exit(1)
for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
    signal.signal(s, fechar_tudo)

entrada_aberta = True
while True:
    leitores = [mestre] + ([sys.stdin.fileno()] if entrada_aberta else [])
    try:
        prontos, _, _ = select.select(leitores, [], [], 0.5)
    except InterruptedError:
        continue
    if mestre in prontos:
        try:
            dados = os.read(mestre, 4096)
        except OSError:
            dados = b""
        if not dados:
            break
        sys.stdout.buffer.write(dados); sys.stdout.buffer.flush()
    if entrada_aberta and sys.stdin.fileno() in prontos:
        d = os.read(sys.stdin.fileno(), 1024)
        if d:
            os.write(mestre, d)
        else:
            entrada_aberta = False
    if proc.poll() is not None and mestre not in prontos:
        break
sys.exit(proc.wait())
