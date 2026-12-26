---
name: historia-no-mapa
description: "Faz vídeos longos (7 min ou mais, deitado 16:9) de história em geral (viagens e descobertas reais, achados de arqueólogos, deuses, mitos e criaturas lendárias): globo 3D com a rota sendo desenhada, mar e praia em 3D, estrada que se divide (\"e se?\"), retratos e mapas antigos livres, narração empolgada, legendas, música e efeitos. Também faz logo, banner, capa e descrição desse canal. Use em \"usa a skill história no mapa\", \"vídeo de descobrimento/travessia/explorador\", \"igual ao do Magalhães\", \"próximo vídeo do Lenda ou História\", \"vídeo do Zeus\", \"vídeo de mitologia\"."
---

# História no mapa

Vídeo longo que conta uma viagem real no mapa, etapa por etapa. Cada escolha importante vira uma estrada que se divide,
com o "e se tivesse ido pelo outro lado?". Feito com Remotion + three.js. O molde em `templates/projeto/` é o vídeo do
Fernão de Magalhães (7min45), **aprovado em 26/12/2026: "ficou muito bom, não precisa mexer em nada"**.

Fale em português simples. O usuário não lê inglês nem código.

## Regras fixas (pedidos do usuário)
- **Mínimo de 7 minutos**, deitado 16:9, 1920x1080. Mostrar em detalhe cada decisão e o que acontecia em cada etapa.
- **Voz empolgada**, de quem conta pra um amigo. Nunca sussurrada, suspense baixo ou "desanimada".
- **Só fatos reais**, conferidos na internet antes de gravar. Onde as fontes divergem, dizer isso no texto.
- **Imagens reais e livres** (domínio público ou CC0), com a fonte anotada. Nada de série, filme ou anime com dono.
- **PRÓXIMOS VÍDEOS: personagens mais realistas.** No Magalhães, as pessoas são bonecos simples, sem rosto. Do próximo em
  diante, quem é citado ou representado precisa ter rosto, proporção de gente e roupa de época. Mostre UM personagem pronto e espere
  o ok antes de produzir o vídeo inteiro. A função atual é `pessoa()` em `mar.ts`.
- ElevenLabs só para voz, música e efeitos, sem perguntar o custo antes; informe quanto gastou. Imagem e vídeo lá, nunca.
- Terminou: abrir o vídeo para ele assistir e esperar a opinião.

## Como a história é montada
1. **Gancho (25 s):** a contradição ("deu a primeira volta ao mundo... mas morreu no meio do caminho"), o placar do que se
   perde, uma promessa e a pergunta que só o final responde ("gênio ou teimoso?").
2. **O plano:** quem é, o que quer e por que valia o risco.
3. **Etapas da viagem**, cada uma com lugar, data, problema, decisão e consequência. De 5 a 6 decisões numeradas.
4. **Dois "e se?"** nos pontos em que a escolha mudaria tudo, sempre com o lado bom e o ruim.
5. **A volta ou o fim**, com um fato curioso forte (no Magalhães, o dia perdido no calendário).
6. **Veredito com opinião própria** e uma pergunta para comentar.

O que segura a atenção: um placar que vai mudando (5 navios sendo riscados), plantar um nome e cobrar depois ("Guarda esse
nome!" → Elcano), perguntas diretas ("O que você faria?"), frases curtas.
Tamanho: o roteiro de 9 partes do molde (1285 palavras) deu 7min45.

## Passo a passo
1. **Tema e fatos.** Escreva `longo/ROTEIRO.md` no mesmo formato do molde (`## N. Título`, texto, `---`, fontes). As fontes
   ficam depois do `---`: o script lê tudo que vem antes como fala. Mostre o roteiro e espere o ok.
2. **Copie o molde** para uma pasta nova dentro da pasta de trabalho e rode `npm install`. Nunca edite o molde.
3. **Voz:** uma gravação por parte, `longo/voz/p1.mp3`, `p2.mp3`... (veja "Voz"). Depois `python3 longo/voz_tempos.py`: transcreve,
   alinha com o roteiro, avisa diferenças e pausas longas, gera `voz.wav` e `palavras.json`. Precisa da skill ver-ouvir.
4. **Imagens:** `buscar_imagens.py` (lista) → `baixar_imagens.py` (baixa e escreve `FONTES.md`) → `folha_imgs.py` (mede e
   gera `imgs.json`). O Wikimedia bloqueia pedidos rápidos: mantenha as pausas.
5. **Plano:** refaça a lista `C` (cenas), os títulos, o placar e os impactos em `longo/plano.py`, com os tempos de
   `palavras.json`. Rode `python3 longo/plano.py`.
6. **Rota:** troque `ROTA` em `src/longo/globo.ts` (longitude, latitude). O `av` das cenas é a posição nessa lista.
7. **Fotos:** `python3 longo/exportar.py cenas 0 18` e assim por diante. Olhe TODAS as cenas e corrija antes de exportar.
8. **Som:** músicas em `longo/musica/`, trechos em `TR` no `som.py`, depois `python3 longo/som.py`.
9. **Final:** `npx tsc --noEmit -p .` → `python3 longo/refazer.py 1 2 3 4 5 6 7 8` (exporta e confere, uma parte por vez, ~2min30
   cada no Mac) → `python3 longo/exportar.py juntar` → `out/longo.mp4`.
10. **Capa, título e descrição**, com capítulos tirados de `partes` no `palavras.json`.

## Tipos de cena (`plano.py`)
| letra | cena | principais ajustes |
|---|---|---|
| `g` | globo com a rota | `cam`/`ate` = [longitude, latitude, distância, inclinação]; `av` = trecho da rota; `n` = navios; `rot` = nomes no mapa |
| `s` | mar, praia, canal, baía | `clima` (dia, tarde, noite, calmo, gelo, tropical, tempestade), `naus`, `gente`, `fogos`, `raios`, `terra` |
| `d` | estrada que se divide | `e` e `d` = textos das placas, `lado` e `em` = quem ganha e quando |
| `o` | objeto na mesa | cravo, moedas, barril, biscoito, carta, espada, calendário... (`objetos.ts`) |
| `r` | retrato antigo | `n` = imagem; `z` = mais perto |
| `i` | mapa ou gravura | `de` e `ate` = [centro x, centro y, largura vista] |

Ritmo do molde: 122 cenas, média de 3,6 s, a maior com 7,6 s; 106 títulos. Alternar 3D e imagem antiga.
Cores com sentido: amarelo = destaque, vermelho = perda ou perigo, verde = "e se?", azul claro = frio ou descoberta.

## Voz e música
- **Nassif** (`acdKA5HckGxoxxvy40dA`), `eleven_v4`, 1 versão por parte, com marcações de energia no texto. Antes de gravar tudo com uma
  voz nova, teste um trecho curto e mostre.
- Custo do molde: voz 4.078 créditos, três músicas 2.727. Nunca repita uma geração por engano: cobra de novo.
- Música: três climas (aventura, tensão, oceano) costurados. Voz ~13,5 dB acima do fundo; o `som.py` avisa cena com menos de 7 dB.
- Final em -14 LUFS.

## Erros que já aconteceram
- **Duas partes exportadas ao mesmo tempo** deram quadro preto e quadro repetido em mosaico. Exporte UMA por vez. O
  `Montagem` do `Longo.tsx` também espera a tela ficar pronta antes da foto: não tire isso.
- A busca do ffmpeg por tela preta **não pega** quadro embaralhado. Use `conferir.py`. Ele também marca clarões e relâmpagos
  planejados: compare com `impactos` e `raios` e olhe a foto antes de concluir.
- Nome do mapa cortado na borda: `globo.ts` já empurra para dentro. Nome atrás de título: use o 7º valor do `rot` para sumir antes.
- Pulo da câmera ao afastar do globo: resolvido em `mira()`.
- Frota cortada, título em cima de marcador, mato verde em lugar gelado, rótulos sobrepostos: só aparecem olhando as fotos.
- Afirmação bonita sem fonte: corte ou troque por algo que a fonte sustente.

## Capa, logo e banner
- **Capa:** número forte e poucas palavras ("5 NAVIOS / SÓ 1 / VOLTOU"), retrato à direita com luz quente atrás, algo visual
  que conte a perda (navios riscados). Tem de dar para ler com 168 px de largura. A frase precisa ser verdade.
- Retrato em gravura: `multiply` sobre um brilho dourado faz o papel claro sumir.
- **Banner:** 2560x1440; texto só no meio (1546x423), que é o que aparece no celular; abaixo de 6 MB.
- **Logo:** só símbolo, sem texto, conferida em círculo e com 32 px.


## Caderno
- **25/12/2026, piloto de 65 s:** gostou das cenas; narração "meio morta"; pediu 7 minutos ou mais e mais detalhes.
- **25/12/2026, teste de vozes:** escolheu a empolgada e rejeitou a de suspense, porque parecia sussurrada.
- **26/12/2026, vídeo longo:** aprovado sem mudanças. Para os próximos, personagens mais realistas.

## Lenda ou história: tema e cuidados
- Serve para história em geral: viagens, descobertas de arqueólogos, deuses, criaturas lendárias e crenças dos povos.
- Separar sempre três coisas: o que foi provado, no que o povo acreditava e o que ninguém sabe. Em mito, dizer "os gregos acreditavam que...", nunca contar como fato; respeitar religiões vivas.
- Fechar com a pergunta: lenda ou história?
- Capa: um rosto ou criatura grande, poucas palavras, sempre a mesma letra. Ouro = lenda, pedra azulada = história.
- Fotos de estátuas e peças: usar só domínio público ou CC0 e anotar a fonte. A obra ser antiga não basta, a licença da FOTO também conta.
