#!/bin/zsh
# para o vigia (ele desliga o servidor junto); a 2ª linha pega um servidor antigo sem vigia
pkill -f "node vigia.mjs" && echo "Claudete parada." || echo "Não estava rodando."
pkill -f "node --watch server.mjs" 2>/dev/null; pkill -f "node server.mjs" 2>/dev/null; true
