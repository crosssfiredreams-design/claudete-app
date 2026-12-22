#!/bin/bash
# Teste da abertura da Claudete por cima da área de trabalho.
# Uso: testar.sh blocos|supernova
N="${1:-blocos}"
DIR="$(cd "$(dirname "$0")" && pwd)"
VER="$DIR/../public/abertura/ver.html"
LOG="$DIR/../../abertura-testes/registro-teste.txt"
exec > >(tee -a "$LOG") 2>&1
echo "$(date) abriu $N"
if [ ! -x "$DIR/Abertura" ] || [ "$DIR/abertura.swift" -nt "$DIR/Abertura" ]; then
  echo "Montando o programinha (só na primeira vez, leva até 1 minuto)..."
  if ! /usr/bin/swiftc -O "$DIR/abertura.swift" -o "$DIR/Abertura"; then
    echo "falhou ao montar"
    read -p "Aperte Enter pra fechar"
    exit 1
  fi
fi
echo "Olhe a tela!"
"$DIR/Abertura" "$VER" "n=$N&transparente&umavez"
echo "fim: $?"
