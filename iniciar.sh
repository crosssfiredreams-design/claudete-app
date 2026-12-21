#!/bin/zsh
# Inicia o Estúdio em segundo plano (se ainda não estiver rodando) e abre no Safari.
# Uso: ./iniciar.sh            -> abre
#      ./iniciar.sh reiniciar  -> reinicia o servidor e abre
DIR="${0:A:h}"
source ~/.zshrc >/dev/null 2>&1          # chaves de API e PATH
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
URL="http://localhost:4545"
LOG="$DIR/data/servidor.log"
mkdir -p "$DIR/data"

if [[ "$1" == "reiniciar" ]]; then
  pkill -f "node vigia.mjs" 2>/dev/null; pkill -f "node --watch server.mjs" 2>/dev/null; sleep 1
fi

if ! curl -s -o /dev/null "$URL/api/info"; then
  cd "$DIR"
  # vigia.mjs: se um .mjs for editado, reinicia o servidor só quando nenhuma conversa estiver rodando
  ABRIR=0 nohup node vigia.mjs >"$LOG" 2>&1 &
  for i in {1..40}; do curl -s -o /dev/null "$URL/api/info" && break; sleep 0.25; done
fi

if curl -s -o /dev/null "$URL/api/info"; then
  open -a Safari "$URL" 2>/dev/null || open "$URL"
else
  osascript -e "display alert \"A Claudete não iniciou\" message \"Veja o log em $LOG\""
fi
