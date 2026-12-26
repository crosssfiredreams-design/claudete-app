---
name: motion
description: "Cria vídeos de motion cinematográfico estilo trailer: texto dinâmico palavra por palavra sincronizado com a narração, cenas 3D (gráfico com rastro de luz, jornais voando, painel de aeroporto, globo de pontos, palco com luz), transições de filme queimando, pixels e borrão, trilha e efeitos feitos por código. Use em \"usa a skill motion\", \"faz um motion\", \"abertura de podcast\", \"trailer de episódio\", \"vídeo com motion dinâmico\", ou quando o usuário mandar referência nova desse estilo para a skill aprender."
---

# motion

Vídeo curto de motion, com cara de trailer de documentário: uma voz grave conta a ideia e cada palavra entra na tela
junto com a fala, por cima de cenas 3D escuras e brilhantes. Feito com Remotion + three.js, sem gastar crédito na
imagem. O modelo em `templates/projeto/` é a amostra que o usuário **aprovou em 22/12/2026** ("ficou bom").

Fale sempre em português simples. O usuário não lê inglês nem código.

## O que ele faz e o que ainda não faz
- **Pronto e testado:** em pé 9:16 (1080x1920, modelo `projeto-em-pe`) e deitado 16:9 (1920x1080, modelo `projeto`), 30
  quadros por segundo, 24-29 s, com narração, música e efeitos.
- **Vídeo longo (7 min ou mais):** use a skill **historia-no-mapa**, que nasceu deste motor e já tem molde aprovado de 7min45.
- **Ainda não testado, avise antes de prometer:** Windows em PC de verdade.
- **Precisa de material ou crédito:** pessoa falando com o texto ATRÁS dela (precisa da gravação e de recorte da
  pessoa) e cenas realistas de época (imagem por IA ou banco de imagens, animada por cima).

## Passo a passo
1. **PRIMEIRO, SEMPRE, pergunte o formato** (regra do usuário, 23/12/2026): "Em qual formato vamos fazer: em pé (9:16, para
   Shorts, Reels e TikTok) ou deitado (16:9, para YouTube)?" Espere a resposta antes de criar pasta, roteiro final, voz ou
   qualquer coisa que gaste crédito. Não presuma pelo vídeo anterior. Se o próprio pedido já disser o formato, só confirme
   em uma linha junto com as outras perguntas. Na mesma mensagem, pergunte o que faltar: tema, para que serve, duração.
   Vídeo novo = tema e cenas novas, não a mesma coisa adaptada.
2. **Roteiro falado:** 5 blocos curtos, um por cena. Estrutura que funcionou: pergunta com virada ("E se o segredo não
   for X, mas Y?") → autoridade ou número → lista do que vem → afirmação forte → revelação do nome.
   Texto próprio sempre: a referência ensina o estilo, nunca se copia frase, marca ou cena dela.
3. **Copie o modelo** `templates/projeto-em-pe/` (em pé) ou `templates/projeto/` (deitado) para uma pasta nova do vídeo. Nunca edite o modelo para fazer um vídeo.
4. **Voz primeiro, imagem depois:** é a voz que dita todos os tempos (veja "Voz").
5. **Tempos:** meça cada palavra e preencha `src/tempo.json` e `src/roteiro.ts` (veja "Sincronia").
6. **Cenas:** adapte `src/cenas.ts` ao tema (veja "Cenas").
7. **Confira:** `npx tsc --noEmit` e `python3 exportar.py fotos`; abra `out/folha.jpg` com o Read e use a lista
   "Conferência". Corrija e repita.
8. **Prévia:** mostre ao usuário antes do final (Remotion Studio, ou o arquivo aberto na tela) e espere o ok dele.
9. **Final:** `python3 exportar.py` → `out/video.mp4`. Mudou só o som? `python3 exportar.py som` (segundos).
10. **Aprenda:** o que ele aprovar ou reprovar entra no "Caderno" no fim deste arquivo.

## Arquivos do modelo
| arquivo | o que tem |
|---|---|
| `src/tempo.json` | duração, início/fim das cenas, transições, impactos e linhas do painel. Vídeo e som leem daqui |
| `src/roteiro.ts` | texto na tela, com o segundo de cada palavra |
| `src/cenas.ts` | as cenas 3D (5 no deitado, 6 no em pé) |
| `src/motor.ts` | foco de lente, brilho, cor, granulado, pixels, borrão |
| `src/Video.tsx` | junta tudo: texto, filme queimando, poeira de película, som |
| `som.py` | trilha e efeitos por código; se existir `voz/voz.mp3`, mistura e abaixa a música sozinho |
| `exportar.py` | fotos de conferência, final e troca só do som |

Precisa de Node, ffmpeg, Google Chrome e Python com numpy e scipy.

## Voz
- **Aprovada:** ElevenLabs **Nassif - Documentary, History & Thriller** (`acdKA5HckGxoxxvy40dA`), `eleven_v4`, 1 versão
  só, com indicações como `[intriguing, cinematic]`, `[powerful]`, `[confident]`, `[intense]`, `[dramatic, slow]`.
  Números por extenso, reticências para pausa, MAIÚSCULA na palavra forte. ~290 caracteres = 187 créditos e ~21 s.
- Gasta crédito: diga antes e informe quanto gastou depois. Nunca gere de novo só para tentar.
- Baixe pelo `preview_url` de `creative_get_generations` e salve como `voz/voz.mp3`.
- O usuário achou a ElevenLabs melhor que voz local para este estilo. Se ela estiver fora do ar, avise e ofereça a local.
- Sem narração o vídeo ficou fraco para ele ("faltou uma narração"). O padrão é **com voz**.

## Sincronia
1. Rode `ver.py` da skill ver-ouvir no mp3 (`--idioma pt`) → `palavras.json`, com o início de cada palavra.
2. Rode também `ffmpeg -i voz/voz.mp3 -af silencedetect=noise=-38dB:d=0.15 -f null -`. O transcritor erra até ~0,7 s logo
   depois de uma pausa: nesses casos vale o **fim do silêncio** (`silence_end`) como começo da palavra.
3. Some o atraso de entrada (`"voz": 0.5` no `tempo.json`) a todos os tempos.
4. A palavra entra 0,05 s ANTES da fala (`v()` já faz isso). O bloco sai (`ate`) antes de o próximo entrar.
5. A troca de cena cai no meio da pausa entre as frases. `queima`, `pixel` e `arrasto` = o segundo exato da troca.
6. `impactos` = as palavras gigantes. Os dois primeiros mudam a cor da cena 1 e o último acende o palco.
7. `linhas` do painel começa ~0,15 s antes da fala, porque as letras levam ~0,5 s girando.
8. Deixe ~2 s depois da última palavra para o som morrer.

## Estilo visual
- **Texto em dois pesos:** ligação em serifada inclinada pequena (Instrument Serif, 88-104 px) e palavra-chave em
  condensada gigante (Anton esticada 1,22x na altura, 215-300 px). Uma palavra-chave por frase.
- **Entrada:** borrada, desfaz em 0,5-0,65 s, com brilho e separação vermelho/azul que somem rápido. **Saída:** borra e
  apaga, ou cresce para cima da câmera (`voa`). O bloco cresce ~2% por segundo: nada fica parado.
- **Cor com significado:** azul = controle, vermelho = perigo ou erro, creme envelhecido = passado, laranja = conexão. A
  cor se espalha pela cena na hora da palavra.
- **Fundo escuro** com um halo de cor, foco de lente, granulado, cantos escuros, poeira e risco de película.
- **Ritmo:** 5 cenas em 24 s (3,5 a 7 s cada), sempre com câmera andando. Na referência, plano médio de 1,9 s, com uma
  rajada de ~11 imagens em 2 s perto do fim: bom recurso ainda não usado no modelo.
- **Transições variadas,** cada uma com som próprio: filme queimando, pixels, borrão lateral.

## Cenas
| nome em `cenas.ts` | serve para | como adaptar |
|---|---|---|
| `mercado` | gancho com virada | campo de candles e rastro de luz que se estilhaça; troque as peças por prédios, notas, cubos |
| `papeis` | tempo, autoridade, números | lista de anos e manchetes em `jornal()`; pode virar foto, carta, print |
| `painel` | lista de assuntos | `LINHAS` (até 19 letras por linha); o cartão com gráfico entra na 3ª linha |
| `globo` | alcance, mundo, conexão | cidades em `cid` e ligações em `pares` |
| `palco` | revelação do nome | só trocar o texto |

- Cena nova = função que devolve `{ scene, camera, update({ t, dur }) }`. Registre em `CENAS` (`Video.tsx`) e em `cenas` no
  `tempo.json`. Tudo depende só de `t`; para sorteio use `rnd(n)`, nunca `Math.random()`, senão o vídeo treme.
- Tirou uma cena? Tire também de `CENAS` e confira quem usa `T.cenas.<nome>`, `T.impactos[n]` e `T.linhas`.

### Cenas do modelo em pé (`projeto-em-pe`)
| nome | serve para | como adaptar |
|---|---|---|
| `tunel` | gancho, suspense, chegada | corredor de luzes com silhueta na porta; fica vermelho no 1º impacto |
| `globo` | ameaça, viagem, envio | satélite passando e arcos saindo de `bases`; a cor se espalha a partir de `alvo` |
| `radar` | decisão, espera, busca | tela desenhada em canvas, oficial de costas, mesa com luzinhas; vermelho no 3º impacto |
| `alerta` | virada de errado para certo | parede de luzes que vira do vermelho para o azul em onda, no 4º impacto |
| `sol` | calma, explicação | sol atrás das nuvens com o satélite na frente; clareia no 5º impacto |
| `palco` | revelação de uma pessoa | silhueta debaixo da luz; clareia no 6º impacto |

- Peças prontas para reaproveitar: `homem(material)` (oficial de casaco e quepe) e `satelite()`.
- `Ano` em `Video.tsx`: ano correndo para trás (`ANO_INI`, `ANO_FIM`, `ANO_SAI`). `bipes` no `tempo.json`: som de radar. O
  `som.py` em pé toca também 5 alarmes curtos no 2º impacto; tire se o tema não pedir.
- Texto em pé: largura máxima 900 px (a palavra grande encolhe sozinha), blocos entre `top` 165 e ~1500, uma palavra
  gigante por linha, empilhadas com ~1,2x o tamanho da letra de distância.

### Cenas extras deitadas (`templates/cenas-extras/internet-deitado/`)
Arquivos do vídeo "A primeira mensagem da internet". São peças para copiar, não um projeto completo; junte com
`templates/projeto/`: cidade de prédios acesos com o sinal passando, painel com rede crescendo e, em `Video.tsx`, `Login`
(palavra que perde letras: as erradas ficam vermelhas e caem).

### Recursos vistos na referência, ainda por construir
- Pessoa colorida com o fundo em preto e branco e o nome gigante atrás dela, encoberto pela cabeça e pelo microfone.
- Ano contando ATRÁS dos objetos da cena (a contagem já existe, mas na frente de tudo).
- Foto de época com fumaça, luz e câmera entrando devagar; texto "escrito" no caderno; cubos subindo como cidade.

## Som
- Tudo por código: grave contínuo que muda de acorde por cena, pulso que cresce, vento antes do impacto, estalo do filme,
  bipes dos pixels e cliques do painel.
- Voz ~12 dB acima da música enquanto fala (8 dB ficou pouco). Final em -14 LUFS, pico -1,5.
- Confira passando o vídeo final pelo `ver.py`: todas as palavras têm de ser entendidas. Isso não substitui o ouvido do
  usuário; peça a opinião dele. Nunca toque som sozinho em teste automático.

## Conferência (erros que já aconteceram)
- Luz estourada: brilho forte demais apaga a cena. Mantenha `brilho` em 0,3-0,55 e as cores de luz até ~2,8.
- Peças da frente tapando o rastro ou o texto: abaixe as fileiras da frente.
- Acento de maiúscula (É, Ó) batendo na linha de cima: suba a linha fina uns 60 px.
- Cartão ou texto cortado na borda: confira no começo, no meio e no fim da cena, porque a câmera anda.
- Chão ou fundo com linha dura: suavize a borda.
- Palavra gigante tapando o que ela descreve ("MÍSSEIS" em cima dos mísseis): desça a cena ou suba o texto.
- Silhueta sumindo: fundo atrás dela precisa ser mais claro, mas sem estourar; use material preto liso, sem luz.
- Texto branco em cima de luz branca: tire a luz ou mude a posição.

## Render
- Use o Chrome instalado: o navegador que o Remotion baixa já veio incompleto e quebrou (`icudtl.dat not found`). O
  `exportar.py` já cuida disso.
- `--gl=angle`, `--concurrency=2` por processo, no máximo dois processos juntos.
- Projeto pesado (`node_modules`, `out`) é descartável depois de guardar o vídeo e o código.

## Referências novas
Quando o usuário mandar outra referência: assista com a skill ver-ouvir (folhas e depois `--trecho` nas transições),
anote o que é NOVO em relação a este arquivo, monte uma amostra curta do recurso, mostre, e só depois do ok dele guarde
no modelo e aqui. Uma referência por linha no caderno, com o que ela ensinou.

## Caderno
- **22/12/2026, referência 1** (abertura de podcast sobre mercado financeiro, 77 s, 41 planos): ensinou o texto em dois
  pesos, a cor com significado, as três transições, o painel, o globo e o palco.
- **23/12/2026, vídeo deitado** "A primeira mensagem da internet" (26 s): ele não queria deitado nem adaptação do mesmo
  vídeo. Ficou a regra: perguntar sempre o formato antes, e vídeo novo é tema e cenas novas.
- **23/12/2026, primeiro em pé** "O homem que duvidou" (29 s, 6 cenas, ~330 letras de fala = 224 créditos): ele respondeu
  "blz" e mandou salvar na skill. Fato histórico: confira na internet antes de gerar a voz e deixe fora o que as fontes contam diferente.
- **22/12/2026, aprovado:** amostra de 24 s com 5 cenas, voz Nassif e música por código.
- **26/12/2026, lição do vídeo longo:** exportar dois processos ao mesmo tempo gerou quadros pretos e embaralhados. Em vídeo com muitas
  cenas 3D, exporte uma parte por vez e passe o `conferir.py` da skill historia-no-mapa.
