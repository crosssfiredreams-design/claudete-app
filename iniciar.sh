#!/bin/zsh
# Inicia o Estúdio em segundo plano (se ainda não estiver rodando) e abre no Safari.
# Uso: ./iniciar.sh            -> abre
#      ./iniciar.sh reiniciar  -> reinicia o servidor e abre
DIR="${0:A:h}"
source ~/.zshrc >/dev/null 2>&1          # chaves de API e PATH
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
URL="http://localhost:4545"
VIVO="http://127.0.0.1:4545/api/vivo"
LOG="$DIR/data/servidor.log"
mkdir -p "$DIR/data"

# programas que precisam existir no computador
FALTA=""
command -v node >/dev/null || FALTA+="• Node.js: baixe em nodejs.org (botão LTS) e instale\n\n"
[[ "$(command -v git)" != "/usr/bin/git" ]] || xcode-select -p >/dev/null 2>&1 || FALTA+="• Git: abra o Terminal, rode  xcode-select --install  e clique em Install (Instalar)\n\n"
command -v claude >/dev/null || FALTA+="• Claude Code: abra o Terminal e rode  curl -fsSL https://claude.ai/install.sh | bash\n\n"
if [[ -n "$FALTA" ]]; then
  osascript -e "display alert \"Para a Claudete funcionar, falta instalar:\" message \"${FALTA}Depois abra a Claudete de novo.\"" >/dev/null
  command -v node >/dev/null || exit 1
fi

if [[ "$1" == "reiniciar" ]]; then
  pkill -f "node vigia.mjs" 2>/dev/null; pkill -f "node --watch server.mjs" 2>/dev/null; sleep 1
fi

# abertura: o mascote se monta com blocos por cima da área de trabalho (com som).
# Pra desligar: crie o arquivo data/sem-abertura
ABERTURA=""
if [[ ! -e "$DIR/data/sem-abertura" ]]; then
  AB="$DIR/abertura-mac"
  if [[ -x "$AB/Abertura" ]]; then
    "$AB/Abertura" "$DIR/public/abertura/ver.html" "n=blocos&transparente&umavez" >/dev/null 2>&1 &
    ABERTURA=$!
  fi
fi

if ! curl -s -o /dev/null "$VIVO"; then
  cd "$DIR"
  # vigia.mjs: se um .mjs for editado, reinicia o servidor só quando nenhuma conversa estiver rodando
  ABRIR=0 nohup node vigia.mjs >"$LOG" 2>&1 &
  for i in {1..80}; do curl -s -o /dev/null "$VIVO" && break; sleep 0.25; done
fi

[[ -n "$ABERTURA" ]] && wait $ABERTURA 2>/dev/null   # deixa a animação terminar antes de abrir o Safari

if curl -s -o /dev/null "$VIVO"; then
  open -a Safari "$URL" 2>/dev/null || open "$URL"
else
  osascript -e "display alert \"A Claudete não iniciou\" message \"Veja o log em $LOG\""
fi
