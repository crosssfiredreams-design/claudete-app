---
name: ver-ouvir
description: Faz o Claude VER e OUVIR referências — vídeo (cortes, quadros, quadro a quadro de um trecho), áudio (transcrição com tempo de cada palavra, pausas, volume, espectrograma) e imagens (uma, várias ou pasta) — de arquivo local ou link (YouTube, Instagram, TikTok…). Use sempre que o usuário mandar um vídeo, áudio, imagem ou link como referência, pedir para "assistir", "ouvir", "analisar os frames", "pegar o estilo", ou quando outra skill precisar estudar uma referência.
---

# ver-ouvir

Eu (Claude) leio imagens nativamente com o `Read`. Vídeo e áudio eu NÃO consigo abrir direto — então o
`ver.py` converte tudo em coisas legíveis: folhas de quadros, espectrograma e transcrição com tempo.

Script: `scripts/ver.py`, na pasta desta skill (use o caminho completo). No Windows rode com `python` em vez de `python3`.
Saída padrão: `analises/<nome>/RELATORIO.md`, na pasta de trabalho

## Fluxo (sempre nesta ordem)

1. **Rodar** `python3 <script> "<arquivo|pasta|URL>"` (pode demorar em vídeo longo — rode em background se > 3 min).
2. **Ler o `RELATORIO.md`** primeiro: duração, cortes, mapa de tempos de cada folha, transcrição, linha do tempo
   plano × fala, e a lista "Abrir com Read".
3. **Abrir as imagens da lista com `Read`**, na ordem. Cada folha é uma grade 4x3 (esquerda→direita,
   cima→baixo); o tempo de cada posição está no relatório. `*` marca o 1º quadro depois de um corte.
4. **Zoom onde importa**: se uma transição, animação de texto, zoom ou efeito chamou atenção, rode de novo com
   `--trecho A-B` (ex.: `--trecho 3.2-4.4`) para ver **todos os frames** daquele trecho no fps original.
   Não faça quadro a quadro do vídeo inteiro — é caro e não acrescenta: varra em 1 s, depois mergulhe nos trechos.
5. **Ouvir**: transcrição + `palavras.json` (tempo de cada palavra) mostram ritmo da fala e onde cai cada corte.
   O espectrograma mostra o que não é fala: riscos verticais = batidas/cliques/SFX, manchas largas = whoosh/ruído,
   linhas horizontais = notas/música, faixa escura = silêncio. Use para mapear trilha e efeitos sonoros.
6. **Registrar o aprendizado**: escreva o que vale reaproveitar (ritmo de cortes, duração média de plano,
   estilo de legenda, paleta, tipo de transição, estrutura do gancho, SFX em cada corte…) no lugar certo —
   na skill que vai usar a referência ou no caderno de aprendizados dela. Não deixe só no chat.

## Opções úteis

| opção | para quê |
|---|---|
| `--trecho 3.2-4.5` | todos os frames do trecho (análise de motion/transição) |
| `--fps 60` | fps do `--trecho` (padrão: o do vídeo) |
| `--cada 0.5` | amostra mais densa no vídeo todo (padrão 1 s; `0` = só cortes) |
| `--corte 0.2` | detecta mais cortes (vídeo com cortes suaves); `0.45` = menos |
| `--idioma pt` | força o idioma da transcrição (padrão auto) |
| `--sem-fala` | pula a transcrição (só visual + som) |
| `--saida DIR` | outra pasta de saída |

- **Imagem/pasta de imagens**: reduz para ≤1568 px (tamanho ideal de leitura) e, se forem mais de 6, gera folhas.
- **Link**: baixa com `yt-dlp` para `analises/<nome>/fonte/` (inclui `fonte.info.json` com legenda, curtidas etc.).
  Instagram/TikTok privados ou com login podem falhar — aí peça o arquivo ao usuário.
- **Vários vídeos de referência**: rode um por vez (ou em paralelo em background) e compare os RELATORIOs lado a lado
  — números como cortes/min e plano médio viram regra objetiva para a skill.

## Instalação (uma vez)

- **Mac:** `brew install ffmpeg whisper-cpp yt-dlp`.
- **Windows:** `winget install Gyan.FFmpeg` e `winget install yt-dlp.yt-dlp`; o whisper vem no `--instalar`.
- Se faltar um programa, o script diz qual e como instalar.
- Modelo do whisper (os dois sistemas): `python3 <script> --instalar` (~550 MB em `ferramentas/modelos/`).
- O ffmpeg do Homebrew não tem `drawtext`: o tempo dos quadros fica no relatório, não escrito na imagem.
