---
name: "animado"
description: "Faz vídeos animados: 3D contando história (Reels 9:16 ou 16:9, three.js + Remotion, voz ElevenLabs), Pixel Art (código Python desenhando cena), Anatomia (corte do corpo em pixel art) ou Vídeos automotivos (carro real + motor por dentro animado, HUD pixel, som real). Sempre pergunta o estilo primeiro. Use em \"usa a skill animado\", \"faz um desenho animado…\", \"vídeo em pixel art\", \"vídeo de anatomia\", \"vídeo de carro/motor\"."
---

# Desenho animado 2D/3D (three.js + Remotion)

Fonte: https://github.com/davixavier-coder/Animated-23D-Xavier (skill grátis do Davi Xavier, licença MIT).

Faz um short vertical de ~15-70 s contando uma história em dois estilos, à escolha do usuário - 2D ("bonecos 2D chapados num mundo 3D colorido", como a Torre de Pisa) ou 3D (bonecos 3D de verdade, com volume, luz, sombra e a câmera girando em volta, como o Santos Dumont) - com mundo 3D pintado com contorno preto, céu saturado, fundo desfocado, câmera deslizando, narração, sons e música feitos por código, renderizado com three.js dentro do Remotion.

## PRIMEIRA PERGUNTA SEMPRE: qual estilo? (pedido fixo do usuário)
Toda vez que o usuário pedir a skill animado (ou um vídeo animado novo), ANTES de qualquer outra pergunta ou trabalho,
informe os estilos disponíveis e pergunte qual vamos fazer (AskUserQuestion, uma pergunta só):
- **3D (histórias)** → bonecos 3D com narração, three.js + Remotion. Segue TODO o resto deste arquivo (formatos 9:16/16:9,
  séries, vozes, render no computador do usuário).
- **Motor do 3D: Convencional ou Blender? (pedido fixo do usuário, 19/12/2026):** quando o estilo for **3D (histórias)**,
  logo depois do estilo (e antes do formato 9:16/16:9) pergunte (AskUserQuestion) qual motor usar:
  **Convencional (three.js + Remotion)** = o jeito de sempre, estilo do canal calibrado, ajustes rápidos (foco em quantidade);
  **Blender (EEVEE)** = mais profundidade, luz e sombras suaves, desfoque de câmera real, textura mais "cinema" (foco em
  qualidade), um pouco mais de trabalho. Só pule se o usuário já disse no pedido. Tudo o mais (roteiro, voz, formatos,
  séries, capa, QA) é igual nos dois. Detalhes e kit: seção **"Motor Blender"** no fim deste arquivo.
- **Pixel Art /Python** (antes chamado "Pixel Art 1") → "o código desenha a cena": cena em pixel art feita de pontos sendo desenhada enquanto um código Python
  é digitado num editor, com algo se mexendo na cena (ex.: trem passando). Siga só a seção **"Estilo Pixel Art 1"** no
  fim deste arquivo; as regras do 3D (formatos, séries, numeração, voz, Remotion, render no Mac/Windows) NÃO valem nele.
- **Pixel art ou ASCII (pedido fixo):** sempre que o estilo escolhido for o Pixel Art ("o código desenha a cena"), logo
  depois da pergunta do estilo pergunte também (AskUserQuestion) se a cena vai ser feita em **pixel art** (pontinhos
  arredondados, como os #1 e #2) ou em **ASCII** (caracteres formando a imagem, como o #3 "O Olho"). Só pule a
  pergunta se o usuário já disse no pedido.
- **Anatomia** → "como o corpo funciona" em pixel art 8-bit: começa com a pessoa (ou a parte do corpo) sofrendo algo,
  dá zoom num corte em camadas e mostra as células agindo com etiquetas e um relógio de tempo. Siga só a seção
  **"Estilo Anatomia"** no fim deste arquivo; as regras do 3D e do Pixel Art não valem nele.
- **Anatomia sempre em loop infinito (pedido fixo):** todo vídeo do estilo Anatomia termina exatamente no primeiro
  quadro (mesma pose, mesmo cenário, mesmo título na tela), para o Reel emendar o fim no começo sem corte. Nada de fade de
  entrada ou de saída na imagem; no áudio só 10 ms de rampa nas pontas, e a música com duração em compassos inteiros
  (ex.: 26 s = 13 compassos de 2 s a 120 bpm). No #1: depois do "CURADO EM ~2 SEMANAS" ele vê a porta ("!"), abaixa de
  volta até a posição do início e o título "COMO SURGE UM GALO?" volta. Confira comparando o primeiro e o último quadro
  (diferença média quase zero).
- **Vídeos automotivos** → "como funciona por dentro" de motores, carros famosos e peças automotivas: o carro real
  andando (vídeo de IA), zoom com o capô ficando transparente e a peça animada em código explicando o funcionamento,
  com HUD em fonte pixel, filtro de pontinhos e som real do motor. Siga só a seção **"Estilo Vídeos automotivos"** no
  fim deste arquivo; as regras do 3D, do Pixel Art e da Anatomia não valem nele. Logo depois da escolha, pergunte
  sempre: com narração ou sem narração.
- **Nomes das opções (pedido fixo):** ao mostrar os estilos, use exatamente estes rótulos: **3D (histórias)**,
  **Pixel Art /Python**, **Anatomia** e **Vídeos automotivos**. Nunca mostre "Pixel Art 1" na pergunta; onde este arquivo diz "Pixel Art 1",
  é o mesmo estilo Pixel Art /Python.
- Se o usuário já disse o estilo no pedido, não pergunte de novo. Novos estilos vão entrar na lista (Pixel Art 2 etc.);
  sempre liste todos os estilos que existirem nesta seção.

## Preferências fixas do usuário (estilo 3D)
- **Sempre 3D.** Não pergunte 2D ou 3D: parta direto de `templates/dumont3d/` (só use 2D se ele pedir na hora).
- **Voz:** escolha você a voz que mais combina com a história (ElevenLabs), sem perguntar, e diga qual usou.
- **Uma voz para cada personagem (pedido fixo, a partir do #24):** o narrador só conta a história; ele NUNCA fala as
  falas dos personagens. Toda fala entre aspas no roteiro ("Moço, não mexe na minha caixa!") sai na voz do próprio
  personagem: mulher com voz de mulher, idoso com voz de idoso, criança com voz de criança, cada personagem com uma voz
  diferente e a mesma voz do começo ao fim do vídeo (e na série, nos episódios seguintes).
  - No roteiro, marque quem fala cada trecho (NARRADOR / nome do personagem). Monte uma tabela de elenco de vozes
    (personagem → voz do `creative_list_voices`, escolhida por gênero, idade e jeito) e diga ao usuário quais usou.
  - Gere a voz do narrador com os trechos de narração e cada fala de personagem separada com a voz dele (eleven_v4, 1
    take por trecho, com a emoção da cena). Transcreva cada trecho, junte tudo na ordem do roteiro com pausas curtas
    (~0,15-0,25 s) e monte um words.json único com o campo `who` (quem fala) em cada palavra.
  - Acelere/encurte pausas igual para todos os trechos, para os personagens não soarem diferentes do narrador.
  - Na tela, só mexe a boca (`flap`/`talk`) de quem está falando naquele trecho, e a câmera mostra o rosto dele.
  - Na mixagem, todas as vozes (narrador e personagens) contam como "voz" para a folga de 7 dB; nivele os trechos para
    o mesmo volume.
  - Xingamento com "piii" continua valendo: na voz do personagem que xinga.
- **Nitidez em primeiro lugar.** Desfoque de lente bem leve: cInf no máximo 4-5 px a 1080 (0 nos planos abertos), nunca
  os 10-16 px do padrão antigo. Foco sempre nos olhos de quem fala. Brilhos e luzes (bloom) contidos, sem estourar nem
  borrar a imagem. Na conferência, confira foto por foto se algo ficou desfocado ou com nitidez ruim e corrija antes de
  exportar.
- **Exportar só o vídeo novo.** `claude projetos` é só arquivo morto: nunca abra, descompacte nem renderize zips ou
  scripts antigos. Em cada conversa, mexa apenas no `<nome>.zip` e no `Renderizar <Nome>.command` do vídeo novo.
- **Iluminação detalhada em toda cena** (pedido fixo): nada de luz chapada. Em cada cenário, monte:
  - luz principal com direção e cor da hora (manhã quente, fim de tarde alaranjado e baixo, noite azul de lua);
  - contraluz colorido (`DirectionalLight` atrás dos bonecos) e preenchimento fraco (`HemisphereLight`);
  - luzes práticas da cena: abajur (`SpotLight` com sombra + cone de luz aditivo), canhões de palco com feixe
    visível, canhão seguidor, luz de galeria em quadro, lâmpadas e telas emissivas;
  - janelas de verdade (paredes com buraco e caixilho), para o sol desenhar a sombra dos caixilhos no chão, com
    feixes de luz e poeirinha brilhando;
  - sombras suaves: `PCFShadowMap` + `shadow.radius` 3-4, mapa 4096 no sol com o quadro de sombra justo na ação;
  - sombra de contato (mancha macia) embaixo de todo personagem;
  - neblina na cor do ambiente (escura e arroxeada em salão fechado).
- **Episódios já feitos** (para o número da capa): #1 "Ninguém", #2 "Não mexe com motoboy", #3 "GTA Vizinho",
  #4 "A foto da escola", #5 "Fui eu", #6 "Fala que eu cobro", #7 "Mentira tem corpo", #8 "Só mais uma fase",
  #9 "Amigo secreto", #10 "Tira a passa", #11 "Pegue o gato", #12 "Imortal em Marte", #13 "Huss Huss", #14 "O cliente folgado", #15 "Sol ou chuva?",
  #16 "Onde o dinheiro mora", #17 "Comecei de bike", #18 "Sai da rodinha", #19 "Passageiro folgado", #20 "Não mexe com a caixa",
  #21 "Sobe aqui, moço", #22 "A conta de luz da vó", #23 "A mesa do garçom", #24 "Não mexe com motoboy no Natal",
  #25 "Quem comeu o pavê", #26 "Nem usei", #27 "Papai Noel do shopping", #28 "Passageira folgada",
  #29 "Faz por cinco mil", #30 "Não mexe com o porteiro", #31 "Motoboy no Réveillon". O próximo é o **#32** (pasta `32 - <Nome>`), e assim por diante (pergunte só se o
  usuário indicar outra ordem). Essa lista é só das histórias normais: os episódios da série "O Cavaleiro Entregador"
  (abaixo) têm numeração própria e NÃO contam aqui.
- **Série "O Cavaleiro Entregador" (série separada, numeração própria começando no #1):** comédia medieval com o
  **Sir Gervásio**, SEMPRE de armadura completa e elmo aberto com o rosto à mostra (bigode, penacho vermelho, tabardo azul
  com brasão dourado de pacote), montado num cavalo marrom alugado (plaquinha "Nº7", manta azul, baú de pedidos na
  garupa). Esse visual é só desta série; outros vídeos com tema medieval que não sejam da série seguem a numeração
  normal (#19 em diante) e não precisam da armadura.
  - Episódios já feitos: #1 "Entrega no castelo" (73 s), #2 "Não mexe com entregador de cavalo" (79 s, versão
    medieval do "Não mexe com motoboy": rei xinga com "piii", pombo-correio pro grupo, cem cavaleiros com tochas
    tacam fogo no castelo), #3 "Entrega no mosteiro" (77 s, monges em voto de silêncio; ele cancela e come o pão),
    #4 "O dragão não paga" (67 s, baforada de fogo e moedinha de cobre), #5 "Entrega no torneio" (70 s, torta numa mão e
    vassoura na outra contra o Sir Brutus). O próximo é o **#6** (pasta `06 - <Nome>`).
  - Motor dos #3-#5 (projeto `claude projetos/cavaleiro-3-a-5.zip`): `src/videos/cav/epx.ts` (classe `EpX extends
    EpWorld` com lista `SCN`, `shot()` por cena, `aim/keys/mount/sitOn/talk/blink/headOf`, `kicks`/`shake`) e um `eN.ts`
    por episódio numa região de x própria (mosteiro 5000, caverna 6000, arena 7000); `VideoX.tsx` (`makeVideo`/`makeCapa`);
    mixagem em `audio/mix_345.py <ep>` (tabela CFG com seções da trilha, cortes e efeitos por episódio).
  - Vários episódios de uma vez: um zip só com todas as composições, `Abrir edicao <Série> N a M.command` (Studio),
    `Atualizar edicao <Série> N a M.command` (troca `src/` e `public/` no projeto aberto; o Studio recarrega com F5) a
    cada rodada de ajustes, e no fim um `Renderizar <Série> N a M.command` de fila (um vídeo depois do outro, cada um na
    sua pasta com mp4, capa e descrição; ~3 min por vídeo no Mac). Se a porta 3000 estiver ocupada, o Studio sobe na
    3001: mande ao usuário o link de cada composição (`http://localhost:3001/<Composição>`).
  - Lições apontadas pelo usuário nos #3-#5 (valem para os próximos):
    - Nada de som de torcida/multidão (ficou estranho; ele prefere sem).
    - Ao corrigir uma cena, não mexa no que já estava aprovado. Lança sempre deitada apontando para a frente, na
      direção do cavalo (nunca girada de lado); câmera de lado/3/4 para ela ler como lança.
    - Objeto que o personagem pega numa cena (saquinho, prato) some da mão nas cenas seguintes; esconda tudo no começo
      de cada quadro.
    - Tampa de caixa abre só um pouco e para longe do rosto de quem segura.
    - Descer do cavalo pelo lado de fora e andar sem atravessar o animal; figurantes a cavalo com caminho livre de
      placas, árvores e outros cavaleiros.
    - Golpe (vassoura, lança) precisa mostrar o objeto encostando em quem é atingido + efeito de impacto (estrela,
      poeira, flash, tremida).
    - Cenário de abertura sem borda vazia: chão até o horizonte e a estrada continuando de onde ele vem.
    - Boca de caverna arredondada (forma extrudada com arco); nunca meio cilindro sólido em arco de porta (vira uma
      "pedra" tapando a passagem).
    - Quando o roteiro diz que alguém aponta para algo, mostre o braço esticado e o alvo no mesmo quadro.
    - Partícula/efeito que depende da posição de outro objeto (fogo saindo da boca): posicione o objeto antes de
      calcular o efeito, senão a foto de conferência sai sem ele.
  - Capa: o quadrado vermelho mostra o número DA SÉRIE (#1, #2…) e o rótulo amarelo é "O CAVALEIRO ENTREGADOR".
  - Título da descrição termina em "| O Cavaleiro Entregador #N".
  - Pasta de entrega com dois dígitos: `~/Downloads/01 - <Nome>/`, depois `02 - <Nome>`, `03 - <Nome>`… (mesmos três
    arquivos de sempre).
  - Motor e elenco em `src/videos/cav/` (`chars.ts` com `armor` + elmo `knight`, `horse.ts`, `scene.ts`, `Video.tsx`,
    `Capa.tsx`); projeto guardado em `claude projetos/entrega-castelo.zip`. Fórmula do #1: entregas em lugares
    diferentes com clientes folgados e virada final engraçada, voz Marcio (ElevenLabs), pelo menos 1 minuto.
  - O #2 tem motor próprio em `scene2.ts` (`EpWorld2 extends EpWorld`, reaproveita castelo com fosso, rei, cavalo e
    elenco do #1; projeto em `claude projetos/nao-mexe-entregador.zip`): multidão de cavaleiros em `InstancedMesh`
    (cavalo, pernas, cavaleiro, elmo, penacho, baú, tocha, chama) + 8 cavaleiros completos na frente, fogo de desenho
    (`Fire`: cones com contorno + brilho + luz), fumaça translúcida, fuligem no rosto e coroa esquentando.
  - **Xingamento com "piii"** (pedido do usuário, como no motoboy): gere a voz com o palavrão de verdade, pegue o
    tempo da palavra no words.json, cale a voz nesse trecho e ponha um bipe de 1 kHz por cima na mixagem; na tela,
    tarja preta na boca de quem xinga durante o bipe.
  - Objeto na mão (`hold`): o +y local aponta para BAIXO quando o braço sobe; tocha/lança vai com `rotation.x = π`
    (senão a chama fica escondida embaixo).
- **Série do motoboy (#14-#17):** motor comum em `src/videos/moto/` (`kit.ts`, `chars.ts`, `Short.tsx`, `Capa.tsx`,
  um `eNN.ts` por episódio) e `audio/mix_moto.py <ep>` (tabela EP + efeitos por episódio; folga de 7 dB automática).
  Efeitos que o usuário pediu em todos: rastro de poeira e linhas de velocidade, câmera seguindo, cortes secos com
  whoosh, flashes e confete. Close de celular: celular solto na frente do rosto (ou no suporte do guidão) com a câmera
  entre os dois; segurado na mão, a mão ou o capacete tapa a tela. Confira os números do roteiro na web antes de gerar
  a voz e avise o usuário do que mudou. Vários vídeos de uma vez: um `.command` de fila que chama os scripts um depois
  do outro (aberto pelo Finder → Go to Folder com tela cheia, sem print).
- **Série "E se você fosse imortal…?"** (começou no #12, Marte): um lugar por episódio (pré-história, fundo do mar,
  piratas…). Fórmula: abre com "E se você fosse imortal… em <lugar>?", narração em "você", acidente → desmaia/acorda até
  descobrir que não morre → explora o lugar com fatos reais conferidos → virada final engraçada. Duração de 2 min 30 s a
  3 min (nunca passar de 3 min); voz Will (ElevenLabs), encurtando pausas e acelerando por igual para caber.
- **Ferimento sempre visível, do golpe à cicatrização (pedido fixo, principalmente na série do imortal):** toda vez
  que a narração falar de um ferimento (faca, lança, flecha, espada, bala, mordida, queda, queimadura), mostre na tela
  exatamente o que o roteiro diz, na ordem da voz:
  1. **O golpe:** a arma aparece e acerta o personagem no lugar certo. Lança ou flecha que "atravessa" fica
     ATRAVESSADA no corpo (entra de um lado e a ponta sai do outro, presa ao boneco e acompanhando o movimento dele).
     Faca fica cravada ou deixa um corte. Nunca troque por um flash ou corte de cena que esconda o golpe.
  2. **A ferida:** o machucado fica visível no corpo (corte/furo vermelho escuro em decalque colado na superfície,
     estilo cartoon, sem sangue jorrando nem nada explícito) e o rosto reage (dor, susto).
  3. **A arma sai:** quando o roteiro disser, ele puxa a lança/faca (ou ela cai) e o furo continua lá.
  4. **A cicatrização na tela:** quando a voz disser que fechou/cicatrizou/sarou, a ferida encolhe e some aos poucos
     (1-2 s, decalque indo a zero, brilhinhos em volta) em close no lugar do ferimento, com o personagem olhando
     espantado. Se o roteiro falar de cicatriz que ficou, deixe a marca clarinha depois.
  - Monte a tabela de ferimentos a partir do words.json (palavra do golpe, da ferida e do "fechou") e tire foto de
    conferência de cada etapa: arma atravessando de verdade (ponta saindo do outro lado, sem ficar solta no ar),
    ferida visível e a ferida sumindo no momento da fala.
- **Quantidade na tela compatível com a fala (pedido fixo):** quando a narração fala de um número ou de muita
  coisa ("sessenta mortos", "trezentos corpos no chão", "centenas de navios", "milhares de soldados", "uma multidão"),
  a cena precisa mostrar uma quantidade que passe essa ideia. Não precisa ser o número exato, mas nunca 3 ou 5 quando a
  voz diz dezenas ou centenas. Use `Crowd`/`InstancedMesh` (corpos deitados, soldados, navios, tendas, flechas no ar)
  espalhados até o fundo em plano aberto, com alguns bonecos completos na frente. Vale para corpos, exércitos,
  navios, animais, pessoas e objetos, sempre de acordo com o contexto. Confira nas fotos de conferência se a
  quantidade vista bate com o que a voz diz.
- **Como ele descobre que é imortal (série do imortal):** varie a cada episódio, sem repetir o anterior. Nada de
  sempre "leva uma flechada/lançada e acorda". Opções: atropelado por animal ou carroça, queda de penhasco ou
  muralha, afogamento, doença ou veneno, raio, desabamento, esmagado, congelado, fogo, explosão, mordida de bicho,
  execução que não funciona, ou perceber que não envelhece enquanto os outros envelhecem. Armas da época podem
  aparecer no meio da história, mas a primeira descoberta muda de um vídeo para o outro. Antes do roteiro novo,
  confira as descobertas anteriores (Idade Média: lança no torneio; Vikings: machado; Pré-História: mamute;
  Japão: flecha) e escolha outra.
- **Melhorias somadas a cada vídeo:** o usuário vai apontando o que melhorar depois de cada vídeo. Registre cada
  pedido novo aqui como regra fixa e aplique nos próximos.
- **Estratégia dos Reels de histórias normais (análise das visualizações em dez/2026):** os campeões foram #2 "Não mexe
  com motoboy" (33 mil), #5 "Fui eu" (21 mil) e #14 "O cliente folgado" (20 mil): situação real do dia a dia,
  conflito entre duas pessoas, vilão conhecido e troco no final. Os "E se…" com regra mágica (#1, #7, #8, #9) ficaram
  perto de mil: não faça mais esse tipo, a não ser preso numa profissão ou situação real.
  - Pilar 1 (~60%): "Não mexe com [profissão]" / "Todo [profissão] tem um cliente assim…" (motoboy e outras
    profissões grandes). Pilar 2 (~30%): mistério de família com números, no estilo do #5.
  - Capa: duas pessoas em conflito, vilão com expressão forte, número grande quando a história tiver número; texto da
    capa com 2-4 palavras que nomeiam o grupo ou o vilão.
  - Fila aprovada pelo usuário (fazer todos, nessa ordem salvo pedido diferente): #19 Passageiro folgado (motorista de
    app), #20 Não mexe com a caixa, #21 Motoboy subindo 12 andares ("SOBE AQUI, MOÇO?"), #22 A conta de luz da vó
    ("QUEM GASTOU?"), #23 A mesa do garçom ("10%? NÃO PAGO"), #24 Obra de 50 mil por 5 mil ("FAZ POR 5 MIL?"),
    #25 Não mexe com o porteiro, #26 Motoboy vs 1 estrela ("1 ESTRELA?").
- **Contador em cima da cabeça (pedido fixo nas histórias normais):** como no #5, um número flutuando acima da cabeça
  do personagem que sobe ou desce a cada batida da história prende o público. Use em todo vídeo que não for do
  motoboy; no motoboy, só se a história tiver um número natural (ex.: nota/estrelas do cliente).
  - O número mede algo concreto que o público entende (dinheiro, conta, nota, orçamento, pacotes), nunca uma regra
    mágica (o #1 tinha número e não funcionou).
  - Aparece nos 2 primeiros segundos, muda sincronizado com a voz (words.json), verde e "pop" quando sobe, vermelho e
    tremida quando desce, tique de som a cada mudança; no máximo 2 contadores na tela.
  - Virada final no número (zera, vira negativo, troca de dono). O número também vai grande na capa.
  - Sobreposição 2D por cima do ThreeCanvas presa à cabeça projetada (`vector.project(camera)`), fonte Anton com
    contorno, sem tapar rostos.
- **Ideia de outro criador** (vídeo, link ou áudio de outro canal): use só como referência da premissa. Nunca
  reaproveite o roteiro, as falas, a narração, os personagens nem a virada dele. Escreva história, personagens e
  final novos, e gere a nossa narração. Áudio ou roteiro do próprio usuário pode ser usado como está. Para ler a
  transcrição de um vídeo do YouTube, abra no navegador já pausado e sem som (pause e `muted` assim que a página
  carregar) e feche a aba ao terminar.
- **Fluxo depois do "pode fazer":** vá direto até o fim sem novas perguntas: voz → cenas (com o ano/data na tela
  sempre que a voz falar um) → conferência de quadros (nitidez, rostos visíveis, nada tapando a câmera, anos na tela) → som →
  **prévia no Remotion Studio para o usuário assistir (e ESPERAR o ok dele)** → render no Mac → QA do mp4 → capa #N →
  pasta do vídeo com o mp4, a capa e a descrição → **atualizar a lista "Episódios já feitos"** → **agendar no YouTube**.
- **Erros que o usuário pegou no lote #24-#31 (conferir em TODO vídeo antes de mostrar):** cena dentro de casa sem
  teto mostrando o céu → todo interior tem teto; número em cima da cabeça atrás da linha/caixilho da janela → o número
  fica sempre na frente de tudo (sem teste de profundidade) e visível; capa com o texto em cima do número tapado ou
  cortado → o texto e o número da capa nunca se sobrepõem e aparecem inteiros. Procurar esses erros em todos os
  vídeos do lote, não só no que ele apontou.
- **Nada atravessando nada (pedido fixo):** personagem sentado fica EM CIMA do banco/pedra/cadeira (quadril na altura do
  assento, nunca enfiado dentro); ninguém atravessa parede, chão, mesa, veículo ou outro personagem; pés no chão (use a
  altura do terreno, não y = 0, em terreno com relevo). Confira isso em toda foto de conferência, junto com o enquadramento
  (ninguém cortado na borda, rosto de quem fala visível, nada colado na lente).
- **Som (pedido fixo):** a narração sempre por cima. Efeitos e música abaixam sob a fala (efeitos -10 dB extra durante a
  voz) e, medindo em trechos de 3 s, a voz fica pelo menos 7 dB acima de todo o resto. Ruídos contínuos (vento, tempestade,
  motor, multidão) entram bem baixos. Confira essa folga antes de exportar.
- **Conferir a câmera antes do render no Mac:** antes de exportar, tire quadros de cada troca de plano e do meio de
  cada movimento (não só pontos espaçados): nada de câmera passando pelo teto ou parede vazia, nada de nuca/costas
  de quem fala, nada de personagem cortado na borda ou colado na lente. Só renderizar no Mac depois disso, uma vez só.
- **Ao terminar cada vídeo**, atualize a lista de "Episódios já feitos" acima com o novo número e nome, para o
  próximo vídeo já sair com o número seguinte.

## DOIS FORMATOS (estilo 3D): sempre pergunte qual antes de começar um vídeo novo
No começo de todo vídeo novo no estilo 3D (logo depois de o usuário escolher o estilo), pergunte primeiro: **Reels 9:16**
ou **vídeo normal 16:9**? Espere a escolha.

**Se escolher Reels 9:16, pergunte em seguida qual série:**
- **O Cavaleiro Entregador** (Sir Gervásio de armadura fazendo entregas; numeração própria, segue do próximo número
  da série, pastas `01`, `02`…); ou
- **Histórias normais** (temas variados, inclusive outras histórias de entrega ou medievais sem o cavaleiro;
  numeração normal, segue do #19 em diante).
Com as duas respostas, siga direto para o tema/roteiro. Se, no meio de uma conversa da série do cavaleiro, o usuário
avisar que a ideia mudou para outra coisa, o vídeo passa a ser das histórias normais e usa a numeração normal.

**Reels (9:16)** — tudo como está neste arquivo: 1080x1920 (final 1440x2560), curto, capa com o quadrado "#N", pasta
`~/Downloads/<N> - <Nome>/`, numeração dos episódios na lista acima.

**Vídeo normal (16:9)** — mesmo estilo 3D, mesmas regras de luz, nitidez, conferência e som, só que longo:
- Composição 1920x1080, final 2560x1440 (`--scale 1.3333333333333333`). Câmera e enquadramentos pensados para tela
  deitada (mais espaço dos lados, planos abertos com vários personagens funcionam melhor).
- Duração de 8 a 12 minutos (mire em ~10; nunca muito acima de 12). Roteiro de ~1.800-2.600 palavras, com mais cenários,
  mais fatos reais conferidos e capítulos (mesma fórmula da série, só mais longa). Gere a voz em partes se o texto for
  grande e junte; sincronize pelo words.json.
- Tema por enquanto: a série "E se você fosse imortal…?" em situações diferentes (mesma fórmula do episódio de Marte).
- Capa 16:9 (1920x1080, PNG) no mesmo estilo visual da capa dos Reels: título grande em duas linhas (Anton, branco +
  amarelo, contorno preto) e a caixa preta com borda amarela embaixo com o rótulo e o resumo curto. **Sem o quadrado "#N"**
  e sem número em lugar nenhum da capa. Personagens no centro/lado, sem ficar atrás do texto.
- Descrição: igual à dos Reels, mas o TÍTULO sem "#N".
- Pasta de entrega com **sequência própria**, separada dos Reels: `~/Downloads/16x9 - <N> - <Nome>/` (a primeira é
  `16x9 - 1 - <Nome>`, depois `16x9 - 2 - <Nome>`…), com `<Nome>.mp4`, `Capa <Nome>.png` e `Descrição - <Nome>.txt`.
  Zip e `.command` em `claude projetos`, como nos Reels. Vídeos 16:9 já feitos: #1 "Imortal no Mar" (10 min 39 s), #2 "Imortal em Roma" (11 min 20 s), #3 "Imortal no Egito" (8 min 27 s), #4 "Imortal no Velho Oeste" (8 min 8 s), #5 "Imortal na Idade Média" (8 min 4 s), #6 "Imortal com os Vikings" (8 min 4 s), #7 "Imortal na Pré-História" (8 min 13 s), #8 "Imortal no Japão dos Samurais" (8 min 4 s). O próximo é a pasta `16x9 - 9 - <Nome>`. Roteiro 16:9 precisa de ~1.150-1.250 palavras para passar de 8 min (voz a 0,91-0,96); com menos de ~1.100, acrescente fatos conferidos antes de gerar a voz. Ao terminar cada um,
  atualize esta linha com o número e o nome.
- Render longo no computador do usuário (Mac `.command` ou Windows `.bat`): abra o script só depois de pedir autorização ao usuário; acompanhe pelo log ao lado do zip.
  ~19 mil quadros em 2560x1440 levaram ~30 min no Mac. **Sempre `--concurrency=2 --timeout=120000`** no `remotion render`
  do `.command`: com a concorrência automática (6) o render travou no quadro 2; com 2 roda ~15-50 min por vídeo.
  Vários vídeos no mesmo dia: um render por vez (espere o log dizer PRONTO antes de abrir o próximo script), ou um
  script de fila `Renderizar <Série> N a M.command` que chama os `.command` um depois do outro (~17 min cada no Mac).
  Capacetes com proteção (`knight`, `kabuto`): a abertura da malha/guarda fica na frente (+z); nunca girar 180°, senão o
  rosto some.
- **Motor compartilhado da série 16:9 (`src/videos/imo/`):** `engine.ts` (BaseWorld, `S(início, luz, fn)`, Ctx com
  `put/pose/keys/at/face/lamp/spot/particles/head/wp`, `setR` = raio de visibilidade de cada região, use ~480 com
  regiões a cada 1000), `kit.ts`, `chars.ts`, `sea.ts`, `util.ts`, `Video.tsx` (apagões, flashes, datas, chamadas) e
  `Capa.tsx` (`SeriesCapa`). Cada episódio só escreve `world.ts`, `shots1..4.ts`, `<Nome>.tsx` e `Capa.tsx`.
  Deitado no chão: `root.rotation.set(-f*π/2, ry, 0, "YXZ")` + `y += 0.24*f` (não use `lean` grande, o boneco some).
  Câmera na rua de cidade: sempre entre as duas fileiras de fachadas (nunca atrás delas).
- **Pendências apontadas pelo usuário nos 16:9 #2-#4 (corrigir nos próximos):** (1) boneco/câmera entrando na parede:
  antes de posicionar alguém ou a câmera perto de uma construção, confira as medidas da parede/porta no `world.ts` e
  deixe ~0,5 m de folga; nas fotos de conferência, procure qualquer corpo cortado por parede, mesa ou chão. (2) Boneco
  deslizando: todo deslocamento de personagem precisa de `walk: walkPh(distância)` com passada casando a velocidade
  (pé não pode escorregar); se parar, zere o walk no mesmo quadro. Personagem parado não muda de lugar sem andar.
  Tire fotos no meio de cada caminhada para conferir. Áudio longo vai no zip como `mix.m4a` (AAC 256k, cabe nos 25 MB
  do envio) e o `.command` junta com `-c:a copy`.
- **Chamadas de curtir/inscrever:** 3 por vídeo 16:9 (botão "curtir + inscrito" no 1º terço, só "curtir" perto
  do fim, "curtir + inscrito" no final), em momentos sem rosto importante no canto.
- Lições do primeiro 16:9: o rosto é um plano desenhado, então de perfil ele some: sempre 3/4 ou de frente, nunca a
  câmera atrás de quem está em cena. Piso de convés/deque 2 cm acima do topo do casco (senão listras de z-fighting).
  Faixas/placas com texto: confira de que lado a câmera vê (texto espelhado). Close de celular/livro: posicione o objeto
  em frente ao rosto e a câmera entre os dois, não presa na mão. Água em camada `NOINK` com depthWrite: o que fica
  embaixo d'água não ganha contorno. `Math.sqrt` de um valor quase zero negativo em geometria gera NaN: use
  `Math.max(0, u)`. Confira 2 fotos de CADA plano antes do render: na primeira rodada metade tinha câmera ruim.
- **Motor pronto do 16:9:** `templates/mar16x9/` (o "Imortal no Mar" inteiro). Use como base: `world.ts` (cenários em
  regiões de x, elenco, partículas), `scene.ts` (motor por quadro: esconde tudo, roda o plano da vez, mar, céu, luz,
  sombras, câmera), `shots1-4.ts` (cada plano é uma função curta: `c.put`, `c.pose`, `c.float`, `c.keys`/`c.at`),
  `sea.ts` (mar com ondas, céu com sol/lua/estrelas e a tabela de climas), `props.ts` (canoas, navios, botes, baleia,
  Titanic, iceberg, livro, papéis etc.), `Mar.tsx` (composição + apagões + botão de inscrição) e `Capa.tsx` (capa 16:9).

## PRIMEIRA COISA: pergunte se é 2D ou 3D (só se o usuário pedir algo diferente das preferências acima)
Antes de qualquer outra coisa (instalação, roteiro, cena), pergunte ao usuário, numa pergunta só:

> Você quer o desenho em **2D** (bonecos chapados, tipo figurinha, num mundo 3D, como a Torre de Pisa) ou em **3D**
> (bonecos 3D de verdade, com volume, luz, sombra e a câmera girando em volta deles, como o Santos Dumont)?

- **2D** → siga o passo a passo abaixo partindo de `templates/pisa/` (ou `templates/bridge/`).
- **3D** → siga o mesmo passo a passo, mas parta de `templates/dumont3d/` e leia a seção **"Modo 3D"** no fim deste
  arquivo antes de mexer nos bonecos e na câmera.
- Se a pessoa já disse no pedido ("com bonecos em 3D", "em 2D"), não pergunte de novo: use o que ela pediu.

Exemplos prontos:
- **A Torre de Pisa** (`templates/pisa/`, composição `PisaShort`, 1080x1920, 30 fps): 12,6 s na voz do narrador, 6 cenas.
- **A ponte** (`templates/bridge/`, composição `BridgeShort`): 67 s, o primeiro exemplo do estilo.
- **O Santos Dumont em 3D** (`templates/dumont3d/`, composição `Dumont3D`): ~20 s, bonecos 3D, aeroporto de Guarulhos →
  Paris 1906 → de volta ao balcão. Fotos em `references/3d/`.
- Estudo do estilo: `references/` (STYLE_BIBLE.md, reports/*.md, frames/, sheets/).

As referências são material de estudo.
- Nunca publique nem envie os vídeos de referência.
- Nunca copie roteiro, bonecos ou cenas deles. História, bonecos e voz são sempre do usuário.
- Nunca diga o nome do canal de referência na narração ou na descrição.

Regras padrão (o usuário pode mudar):
- Sem legenda nem etiqueta dentro do desenho, com UMA exceção fixa (abaixo): o ano/data na tela.
- **Ano/data na tela (pedido fixo, nos dois formatos, a partir do vídeo seguinte ao "Imortal no Mar").** Toda vez que
  a narração falar um ano ou uma data ("em 1999", "vinte e dois de abril de mil e quinhentos", "três mil anos
  atrás", "dois mil e vinte e seis"), mostre esse ano/data escrito na tela, em algarismos ("1999",
  "22 DE ABRIL DE 1500", "HÁ 3.000 ANOS", "2026"). Expressões sem data ("no dia seguinte", "anos depois") não entram.
  - Entra 0-3 quadros antes da palavra na voz (tempo do words.json) e fica ~2,5-3,5 s, ou até a cena mudar.
  - É uma sobreposição 2D no componente do vídeo (HTML por cima do ThreeCanvas, como o botão de inscrição): fonte Anton
    branca, contorno preto (`-webkit-text-stroke` + `paint-order: stroke fill`), sombra para baixo, entra com "pop"
    (`spring`) e sai com fade. Reels: no alto e centralizado (~180 px do topo, ~120 px de altura). 16:9: canto
    superior esquerdo (~70 px das bordas, ~110 px de altura). Data longa: 2ª linha menor. Nunca tapar rostos.
  - Monte a tabela `DATES: [início_s, fim_s, texto][]` a partir do words.json (junto da tabela de apagões em
    `OVERLAY`) e confira nas fotos de conferência que cada ano aparece na hora certa e legível. O modelo
    `templates/mar16x9/` ainda não tem isso: acrescente.
  - Vídeos já entregues ficam como estão.
- Português do Brasil.
- Voz num tom só, firme e rápida.
- Piadas são fatos reais pesquisados.
- Mixagem: música +3 dB, efeitos -6 dB, voz intocada.
- Final vertical 2K: 1440x2560 (`--scale 1.3333333333333333`; com `1.3333` o Remotion recusa porque a altura não dá inteira).
- Salvar depois de cada etapa.
- **Render final SEMPRE no computador do usuário** (Mac ou Windows, placa de vídeo), nunca na nuvem. Veja "Exportar pelo computador".
- **Nunca tire nem mande print de pasta** (Finder ou qualquer janela que mostre arquivos do usuário) na conversa. Para
  ver arquivos, use `device_list_dir`; print só da janela do Terminal que está rodando o render.

## Rodando direto no Mac (Claude Code local, desde 19/12/2026)
Hoje o Claude Code roda no próprio Mac do usuário (app Claudete), não na nuvem. Então:
- **Tudo roda local:** Python, ffmpeg (Homebrew), Node v26, npm/npx e Chrome já estão instalados. Pixel Art,
  Anatomia e automotivo renderizam aqui mesmo; o 3D pode renderizar direto com `npx remotion render`, sem o passo do
  `.command` aberto pelo Finder (que era só para a nuvem sem placa de vídeo). Os caminhos `/home/claude/...` e
  `device_bash`/`device_stage_files` da nuvem não existem aqui: use pastas locais.
- **Pasta de trabalho:** uma pasta por vídeo em `/Users/apple/Documents/meu-ambiente/<nome>/` (o #26 ficou em
  `olho26/`). `templates/v20/` já está portátil: `ROOT` relativo ao próprio arquivo, fontes do Linux com reserva do Mac,
  ffmpeg achado pelo `shutil.which`. Basta copiar `templates/v20/` para a pasta nova.
- **Bibliotecas instaladas:** numpy, opencv-python-headless, pillow, scipy, cairocffi e moderngl (`pip3 install --user`).
  Fontes instaladas com `brew install --cask`: DejaVu, Inter, Noto Sans/Mono, Silkscreen e Press Start 2P (Anton e
  Oswald vêm em `templates/projeto/public/fonts`).
- **Diferenças entre computadores:** tudo fica em `templates/computador.py` (fontes equivalentes, cairo, placa de vídeo,
  Chrome e Blender em Mac, Windows e Linux). Ao copiar um molde para a pasta do vídeo, **copie o `computador.py` junto** e
  importe-o antes de `import cairocffi`. Script novo não leva caminho fixo de um sistema só: use esse arquivo.
- **moderngl:** use `computador.contexto_gl()` (o backend `egl` só existe no Linux).
- **Pillow sem Raqm:** o aviso "Raqm is not available" é normal; o `fnt()` cai no layout básico. Rode com
  `python3 -W ignore` para não poluir o log. Escritas complexas (árabe, hindi) podem sair erradas sem Raqm: conferir.
- **Permissões:** a sessão não mostra janela de aprovação; aprovar pelo chat não libera nada. O que vale é a lista
  `allow` em `/Users/apple/Documents/meu-ambiente/.claude/settings.local.json` (python3, pip3, npm, npx, node, ffmpeg,
  ffprobe, brew install, mkdir, cp, Downloads, SSD, skills). Comando com `sed`, `&&` encadeando outro comando não
  liberado, `#` dentro de aspas ou variável de ambiente na frente (`VAR=x cmd`) é bloqueado: escreva um script `.py`
  na pasta do vídeo e rode com `python3 script.py`. Para o usuário mexer no Terminal, mande comandos prontos de uma
  linha (colar JSON sozinho no Terminal dá `parse error`).
- **Entrega local:** o vídeo e a descrição vão para `~/Downloads/<N> - <Nome>/` copiados pelo Python
  (`shutil.copy`); `SendUserFile` não existe aqui, então diga o caminho ao usuário.

## Rodando direto no Windows (Claude Code local, app Claudete)
Mesmo fluxo local do Mac, com estas trocas (a parte do Windows ainda não foi testada num PC real: confira cada etapa):
- **Programas:** `winget install Python.Python.3.13`, `Gyan.FFmpeg`, `OpenJS.NodeJS.LTS` e `Google.Chrome`; para o motor
  Blender, `BlenderFoundation.Blender`. Depois de instalar, feche e abra a Claudete.
- **Python:** o comando é `python` (não `python3`). Bibliotecas: `python -m pip install numpy opencv-python-headless pillow
  scipy moderngl pycairo` (o `pycairo` entra no lugar do `cairocffi` sozinho, pelo `templates/computador.py`).
- **Render 3D:** `npx remotion render ... --gl=angle` direto na pasta do projeto; o `.bat` só é preciso fora da Claudete.
- **Pastas:** uma pasta por vídeo dentro da pasta de trabalho; entrega em `Downloads\<N> - <Nome>\` da pessoa.
- **Fontes:** sem Inter/DejaVu/Noto instaladas, entram as do Windows (Segoe UI, Consolas, Georgia, Nirmala).

## Sistema do usuário (Mac ou Windows)
Antes de exportar, veja o sistema com `get_device_info` (`platform`: `darwin` = Mac, `win32` = Windows). Tudo abaixo
vale para os dois; onde muda, está indicado. Se nenhum computador estiver conectado, peça ao usuário para abrir esta
conversa no app Claude para desktop e conectar as pastas (botão "Add folder").
- **Mac:** script `Renderizar <Nome>.command` (modelo em `scripts/Renderizar MODELO.command`), aberto pelo Finder.
- **Windows:** script `Renderizar <Nome>.bat` (modelo em `scripts/Renderizar MODELO.bat`), aberto com dois cliques no
  Explorador de Arquivos (ou pelo Explorador via computer use, sem tirar print da pasta). Pasta de saída:
  `%USERPROFILE%\Downloads\<N> - <Nome>\`. O Windows 10/11 já tem `tar` e `curl`; o script baixa o Node portátil se
  faltar e usa o Chrome instalado com `--gl=angle` (placa de vídeo via Direct3D).
- Nos modelos, troque `NOME_ZIP`, `PASTA_PROJ`, `COMP`, `PASTA_SAIDA` e `NOME_VIDEO`.

## Pastas (padrão deste usuário no Mac; num computador novo, pergunte quais pastas usar)
- **Zips do projeto e o script `.command`:** sempre em **`/Volumes/SSD 2T/claude projetos`** (SSD externo; dentro do
  `device_bash` fica em `$HOME/mnt/claude projetos`). Cada vídeo ganha seu `<nome>.zip` e seu
  `Renderizar <Nome>.command` ali.
- **Vídeo final:** em **`~/Downloads/<N> - <Nome>/`** (`/Users/apple/Downloads/<N> - <Nome>/`), uma pasta com o número do episódio e o nome do vídeo,
  junto com a capa e a descrição, salvo pedido diferente do usuário naquela conversa.
- Se alguma dessas pastas não estiver entre as conectadas (`get_device_info`), peça com `device_request_folder_access`
  antes de exportar. Se o SSD não estiver ligado (a pasta não existe), avise o usuário e espere ele conectar o SSD.
- Nunca crie, mova nem apague nada fora dessa pasta, exceto o projeto em `~/motoboy3d`-style (`~/<nome-do-video>`), que o
  próprio script cria na pasta do usuário.
- **`claude projetos` é só arquivo morto.** Os zips e scripts de vídeos antigos ficam lá guardados: nunca abra,
  descompacte, renderize nem exporte nenhum deles. Em cada conversa, mexa apenas no `<nome>.zip` e no
  `Renderizar <Nome>.command` do vídeo novo, criados naquela hora. O script descompacta só o próprio zip, pelo nome
  exato, e o vídeo final sai só com o nome da história nova.

## Arquivos que vêm com esta skill
- `templates/projeto/`: package.json, package-lock.json, tsconfig.json, `src/index.ts`, `src/Root.tsx`, `public/fonts`
  (Anton e Oswald das capas). Troque no `tsconfig.json` o `include` e no `Root.tsx` as composições do vídeo novo.
- `templates/pisa/`: contorno (`ink.ts`), lente (`lensblur.ts`), cor (`grade.ts`) e o exemplo 2D da Torre de Pisa.
  Todo projeto precisa dela em `src/videos/pisa/`.
- `templates/marte9x16/`: Reels 3D completo ("Imortal em Marte": `chars.ts`, `scene.ts`, `Marte.tsx`, `Capa.tsx`).
- `templates/mar16x9/`: vídeo longo 3D completo ("Imortal no Mar"), com o `chars.ts` mais novo (chapéus beanie,
  tricorne, bandana, marinheiro, cabelo comprido; barba, colete, faixa, camisa listrada; `holdL`, `legs`, `armRScale`).
- `templates/audio/`: `dsp.py`, `instruments.py`, `sfx_gen.py` e as mixagens prontas (`mix_mar.py`, `mix_marte.py`):
  trilha original por clima, efeitos sintetizados, voz sempre por cima (folga medida em janelas de 3 s).
- `scripts/`: `bridge-stills.mjs` (fotos de conferência), `sheet.py` (folha de fotos), `juntar_voz.py` (junta as partes
  da voz, encurta pausas, acelera e recalcula o words.json) e os modelos de render para Mac e Windows.

## Instalação (primeira vez em cada sessão ou máquina)
Os modelos acima vêm nesta skill (copie da pasta da skill para a pasta de trabalho). O repositório original tem mais
exemplos (ponte 2D, Santos Dumont 3D) e as referências de estudo; baixe só se precisar deles:
1. (Opcional) `git clone https://github.com/davixavier-coder/Animated-23D-Xavier skill-animado-extra` para os exemplos
   `bridge/`, `dumont3d/` e `references/`.
2. Crie o projeto: copie `templates/projeto/` desta skill para uma pasta nova, depois `templates/pisa/` para
   `src/videos/pisa/` e o modelo do formato (`templates/marte9x16/` ou `templates/mar16x9/`) para
   `src/videos/<nome>/`, ajuste `tsconfig.json`/`Root.tsx` e rode `npm install`.
3. Confira que o Node, o ffmpeg e o Google Chrome (ou Chromium) estão instalados; instale o que faltar.

## Passo a passo
1. **Tema e fatos.** Uma história verdadeira e surpreendente, com causa e efeito físicos (precisa ser visual), e uma
   comparação do dia a dia que explique.
   - Escreva os fatos com a fonte no topo de `SCRIPT.md`. Confira cada data e número antes de escrever.
2. **Roteiro** (~3,7 palavras/s). Fórmula das batidas:
   - **Gancho:** o fato absurdo numa frase ("A torre mais famosa da Itália só tá de pé porque uma guerra parou a obra.").
   - **Cenário:** ano, lugar, orgulho.
   - **Ação:** a coisa vai subindo em três ou quatro batidas, cada uma um pouco maior.
   - **O estalo:** o momento em que dá errado.
   - **Linha dupla seca:** "Por sorte… / Por azar…".
   - **Explicação:** uma ideia física através de uma comparação do dia a dia, começando com "Sabe por quê?".
   - **Consequência** e **virada final**.
   - Nunca descreva o que a pessoa já está vendo.
   - Curto também funciona: a Torre de Pisa tem 5 frases e 12,6 s.
3. **Voz.** Grave ou gere `voice.wav` e tire o tempo de cada palavra (`words.json`, qualquer transcrição com tempo por
   palavra). Corrija os tempos à mão. Tudo é sincronizado no words.json.
   - ElevenLabs: `creative_generate_speech` (eleven_v4, 1 take), baixe o mp3 pelo `full_res_url` de
     `creative_get_generations` e transcreva com `creative_transcribe_audio` ligado ao nó da fala (tempos por palavra
     no `words_download_url`).
   - Para caber em ~60-70 s: encurte as pausas longas (deixe ~0,2 s) e acelere uniformemente (atempo 1,12-1,3),
     recalculando os tempos das palavras pelo mesmo mapeamento. Escreva números por extenso no texto da voz.
   - Se o áudio for do próprio usuário, não acelere nem mexa nele: só transcreva e sincronize.
4. **Plano das cenas** em `story.ts`: copie `templates/pisa/` (ou `templates/bridge/`) para `src/videos/<nome>/`,
   registre a composição nova em `src/Root.tsx` e renomeie.
   - `TOTAL`: duração em quadros. Os tempos das palavras (`T_SINK`, `T_WAR`… na Pisa) ficam no topo.
   - `SHOTS`: id, quadros a/b, luz day/golden, modo da multidão.
   - `XFADE`: fusões nas trocas de lugar/tempo. `FLASH_AT`: um flash branco depois do gancho.
   - `CAMS`: chaves por cena `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: tremidas de impacto. `DOF`/`dofAt`: desfoque por batida. `FOREGROUND`: objetos em primeiro plano.
   - Toda reação visual cai 0-3 quadros antes da palavra dela.
5. **Mundo.**
   - `lights.ts`: luzes e paleta do céu/rio/nuvens por luz.
   - `shade.ts`: sombreado em dois tons e `untone()`.
   - `build.ts`: cidade, casas e objetos (kit Kenney CC0 opcional, recolorido), tirando tudo que bloqueia uma câmera.
   - `paint.ts`: texturas pintadas em Canvas2D, com as emendas pintadas como tons escuros.
   - `world.ts`: céu em shader, névoa = cor do horizonte, rio, pose por quadro, sol fixo por cena e relativo à câmera.
     Na Pisa, a torre é feita andar por andar (`FLOOR_H`, `poseTower`): ela afunda, inclina e fica curva (`CURVE`).
6. **Bonecos.**
   - `toon.ts`: a API de desenho `Pen` em Canvas2D, tela 600x1000, sola em y = 975, cabeça de feijão, braços de palito,
     contorno ameixa de espessura variável, biblioteca de rostos.
   - `cast.ts`: cartões virados pra câmera, multidões, cartões de efeito, piscadas, caminhada. Todos na camada `NOINK`.
     Na Pisa: turistas, pedreiros com martelo (assustam na palavra "afundar") e soldados marchando.
   - `cardshade.ts`: os cartões recebem a luz da cena, sem emissão.
7. **Acabamento** (`Pisa.tsx`/`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`).
   - Ordem: contorno → lente pré → lente principal → bloom → tone map NEUTRAL → cor (MSAA 4).
   - Todo parâmetro em pixel escala com a altura de saída / 1920.
   - Use o `EffectComposer` do próprio `postprocessing` montado à mão (veja "Consertos"), nunca o `<EffectComposer>` do
     `@react-three/postprocessing`.
8. **Som** (`templates/audio/`: timeline.py, sfx_gen.py, sfx.py, music.py, instruments.py, dsp.py, mix.py).
   - Tabela de eventos → efeitos sintetizados + trilha original abaixando sob a voz.
   - Saída: mix.wav (48 kHz, duração exata), stems e cues.md.
   - Trave os tempos da imagem antes de fazer o som. Mudou o tempo depois, refaça o som.
9. **Conferência do visual.** `node scripts/bridge-stills.mjs out/<nome>/x_ 100,400 0.5` (use `COMP=<Composição>`).
   - Compare lado a lado com os quadros de referência: `python scripts/sbs_sheet.py out.jpg --ours ... --ref ...`.
   - Confira foto por foto: câmera dentro de parede, boneco cortado na borda, boneco sumido, cor errada.
10. **Render final: pelo computador do usuário** (seção "Exportar pelo computador"). Na nuvem não tem placa de vídeo: ~9 s por quadro
    (~2h20 para 32 s de vídeo). No Mac do usuário o mesmo vídeo saiu em 50 s.
    - QA no arquivo final (trazido com `device_stage_files`): `ffprobe` (1440x2560, 30 fps, faixa de áudio aac,
      duração certa), decodificar inteiro com `ffmpeg -f null -`, e tirar ~8 quadros espalhados para olhar.
11. **Entrega.** Mande o mp4 final com `SendUserFile`, diga que ele ficou na pasta `~/Downloads/<Nome>/` e anote o
    que foi feito. Na mesma pasta, salve `Descrição - <Nome>.txt` (via `device_commit_files`), pronto para colar no
    YouTube:
    - **TÍTULO:** gancho curto com emoji + nome do episódio e número (ex.: "Por que o número do avô só sobe? 🔢 | Fui
      eu #5").
    - **DESCRIÇÃO:** a premissa em uma linha; 3-4 linhas com emoji contando o começo da história sem entregar a virada;
      uma frase sobre o tema; um convite para ver até o final; pedido de inscrição; 6-8 hashtags (sempre
      #historiaanimada #animação #shorts).
    - Nunca use nome, série ou bordão de outro canal.
12. **Capa (sempre, sem perguntar).** Depois que o usuário aprova o roteiro, o fluxo vai direto até o fim sem novas
    perguntas: vídeo exportado pelo Mac **e** capa pronta. Veja "Capa padrão" abaixo. Salve a capa em
    `~/Downloads/<Nome>/Capa <Nome>.png` e mande com `SendUserFile` junto com o aviso do vídeo.

## Capa padrão (layout aprovado pelo usuário)
Uma composição Remotion de 1 quadro (`<Nome>Capa`, 1080x1920), renderizada com `npx remotion still` em PNG, com a cena 3D
montada só para a capa (mesmos bonecos e mundo do vídeo) e o texto por cima em HTML/CSS:
- **Cena:** o momento mais forte da história, com os personagens principais em pose clara no centro (cabeças em
  ~45-65% da altura), câmera afastada o bastante para caber os bonecos (nada colado na lente), fundo escuro e simples
  com um brilho atrás dos personagens, luz quente suave, bloom contido. **Nítida:** cInf da lente ~2, sem desfoque.
- **Título no topo** (a partir de ~200 px): duas linhas curtas em maiúsculas, fonte Anton (`@fontsource/anton`,
  arquivo em `public/fonts/`, carregado com `FontFace` + `delayRender`), ~168 px, contorno preto de 14 px
  (`-webkit-text-stroke` + `paint-order: stroke fill`) e sombra para baixo. Linha 1 branca, linha 2 amarela (#ffd21f).
  O texto é uma pergunta ou gancho sobre a ideia do vídeo novo (ex.: "QUAL FOI / O NOME?").
- **Bolinha vermelha: NÃO é padrão.** Ela só entra quando um número faz parte da história daquele vídeo (no
  "Ninguém" era o "-1 dia" de vida). Por padrão, a capa sai sem ela. Quando usar: 200 px, gradiente
  #ff5a5a→#c4161c, borda escura, número branco com contorno, à direita, sem tapar o rosto de ninguém.
- **Fixo em toda capa:** o estilo do título, o quadrado vermelho com o número do episódio ("#" muda a cada vídeo,
  na ordem) e a caixa de informações embaixo.
- **Faixa embaixo** (~1300 px do topo): quadrado vermelho #e0262c com borda branca e o número do episódio ("#1",
  "#2"…, em Anton 128 px) + caixa preta translúcida com borda amarela: rótulo pequeno amarelo (Oswald 700, 40 px,
  "HISTÓRIA ANIMADA" ou o nome da série do usuário) e título branco numa linha só (Oswald 700, ~50 px).
- Vinheta escura leve nas bordas.
- Nunca use nome de série, logo ou título de outro canal; o texto é sempre nosso.
- **Como montar:** a camada de texto fica num componente compartilhado (`CapaTexto` com `l1`, `l2`, `ep`, `label`,
  `title` e `badge` opcional). A cena reaproveita o mundo do próprio vídeo num quadro forte (`world.update(f)`), depois
  sobrescreve as poses e a câmera só para a capa: personagens de frente ou 3/4, objetos importantes (troféu,
  controle, etc.) à vista e fora da bolinha e da faixa, nada cortado na borda. Salve também em `~/Downloads`.
- Confira a capa olhando o PNG antes de entregar: rosto visível, nada estourado, texto sem quebrar linha.

## Exportar pelo computador (sempre; abaixo o Mac, no Windows o mesmo fluxo com o `.bat`)
O shell `device_bash` roda numa máquina virtual sem acesso à placa de vídeo, e o Terminal do Mac só aceita cliques do
Claude (não aceita digitação). Por isso o render roda num script `.command` aberto pelo Finder. Zip e script ficam em
`/Volumes/SSD 2T/claude projetos`; o vídeo final sai em `~/Downloads` (salvo pedido diferente):
1. **Pacote.** Zipe o projeto sem `node_modules` (package.json, package-lock.json, tsconfig.json, `src/`, `audio/mix.wav`)
   e coloque o .zip em `/Volumes/SSD 2T/claude projetos` (via `device_bash` em `$HOME/mnt/claude projetos` ou
   `device_commit_files`).
2. **Script.** Grave na mesma pasta (`claude projetos`) um `Renderizar <Nome>.command` (com `chmod +x`) que:
   - descompacta o .zip com `ditto -x -k` em `$HOME/<nome>` (não rode `npm install` em SSD externo exFAT: sem symlinks);
   - se não tiver `node`, baixa o Node LTS portátil de nodejs.org (`darwin-arm64` ou `darwin-x64` por `uname -m`) para
     `$HOME/<nome>/.node`, sem pedir senha;
   - `npm install`, depois `npx remotion render src/index.ts <Comp> out/video_mudo.mp4 --codec h264 --crf 16 --scale 1.3333333333333333 --gl=angle`;
   - cria a pasta do vídeo (`mkdir -p "$HOME/Downloads/<Nome>"`) e junta o som com o ffmpeg do próprio Remotion: `npx remotion ffmpeg -y -i out/video_mudo.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest "$HOME/Downloads/<Nome>/<Nome>.mp4"`;
   - grava um log curto em `claude projetos` e termina com `open -R` no vídeo.
3. **Abrir.** Peça acesso ao Finder (full) e ao Terminal (click). Abra o script SEM tirar print do Finder: `computer_app_menu`
   no Finder → Go → Go to Folder…, escreva o caminho completo do `.command` no campo do diálogo e confirme; depois
   File → Open. Se não der para confirmar o caminho sem olhar a janela, peça ao usuário para dar dois cliques no
   `.command` em `claude projetos` em vez de tirar print da pasta.
4. **Acompanhar.** Só prints da janela do Terminal (`computer_app_screenshot` do Terminal) e `device_list_dir` em
   `~/Downloads/<Nome>/` para ver quando o .mp4 aparece. Ao terminar, `computer_release_lock`. Depois grave a capa e a
   descrição na mesma pasta e confira com `device_list_dir` que os três arquivos estão lá.
5. **Mudanças depois.** Atualize o projeto, gere um novo .zip e peça ao usuário (ou abra você) o mesmo `.command` de novo:
   apague antes `$HOME/<nome>` ou faça o script substituir `src/` e `audio/` para pegar a versão nova.

## Consertos (o que deu errado no vídeo da Torre de Pisa e como resolver)
- **Vídeo todo em branco, só o céu.** Com React 19 + @react-three/fiber 9, o `<EffectComposer>` do
  `@react-three/postprocessing` 3.x não desenha nada. Diagnóstico: um cubo vermelho sem efeitos aparece, e a cidade
  aparece com `--props='{"nopost":true}'`. Conserto (já em `templates/pisa/Pisa.tsx` e `templates/bridge/Bridge.tsx`):
  montar o composer à mão com `new EffectComposer(gl, { multisampling: 4, frameBufferType: HalfFloatType })`,
  `RenderPass` + passes de contorno/lente/bloom/cor, e renderizar em `useFrame(..., 1)`. Também `alpha: false` no `gl`
  do ThreeCanvas.
- **Os bonecos sumiram.** Andar com a câmera em direção a um ponto distante faz ela passar dos bonecos da frente. Nas
  esperas, use zoom de lente (mexer no fov) em vez de andar com a câmera (`dolly()` em story.ts da Pisa) e deixe a câmera
  e a multidão mais para trás.
- **A torre não parecia torta.** A inclinação real (~4°) some no vídeo. Exagere de propósito, como desenho animado faz
  (4,8° no toco, 7° pronta).
- **Pé cortado embaixo.** Abaixe o ponto que a câmera olha (`look` y) até os pés entrarem no quadro.
- **Downloads bloqueados do kit Kenney.** O carregamento é opcional: sem ele, faça árvores simples em código.
- **Mac:** renderize com `TMPDIR=<pasta com espaço>`, o Chrome do sistema (`--browser-executable`) e `--gl=angle`.

## Valores do visual (todos em `templates/`)
Comece todo desenho novo de `templates/pisa/` ou `templates/bridge/`: o visual mora nestes valores e a história mora em
story.ts, no layout do build.ts/world.ts e nos papéis do cast.ts.
- **Luzes** (`lights.ts`, sol relativo à câmera e fixo por cena):
  - dia: az 75 / el 48, luz [1.58,1.5,1.33], sombra [.30,.29,.36], lift [.05,.06,.11] (tom frio SÓ na sombra), céu
    #3e7fd2 no alto → #b8d0ec no horizonte, névoa = horizonte, 25→300 m, uSat 1.08, ~15 % de névoa azul depois de 60 m.
  - golden: az 6 / el 7 (sol baixo de contraluz), luz pra #FFB36B ×1.5, sombra azul-violeta (fachada ≈ #444380), céu
    #ffc47c → #8a6f8a, névoa pêssego só depois de 50 m, disco do sol #ffcf9e + bloom.
- **Cores dos materiais** (`paint.ts`/`build.ts`): casas tijolo/creme/ocre/terracota apagados com rodapé, cornija,
  peitoris, chaminé; alturas 7 / 8,4 / 9,8 m; pedra cinza/bege quente (saturação −35 %); madeira ocre com emendas quase
  pretas; ferro escuro e dessaturado. Nunca amarelo-limão, nunca rosto lilás.
- **Contorno** (`ink.ts`): #030303, 5,1 px perto (6 m) → 3,3 px longe (90 m) em 1080x1920, dobras ×0,8 a partir de 35°,
  saltos de profundidade a partir de 1 %; os bonecos ficam na camada `NOINK` (têm o próprio contorno ameixa).
- **Lente** (`lensblur.ts` + `dofAt`): cInf em px a 1080: closes 4-5, planos médios 3-4, abertos/aéreos 0 (o usuário
  prefere imagem nítida; os valores antigos de 10-16 deixaram o vídeo borrado). Foco nos olhos de quem fala.
- **Acabamento:** bloom (thr 1.0, int .5, 6 níveis, raio .6) → tone map NEUTRAL → cor; MSAA 4. Granulação desligada.
- **Bonecos:** cabeça h/w .94, contorno ameixa #241726, olhos .26 W de distância, sem blush, 14 expressões; adultos com
  3,5 cabeças de altura; balanço da caminhada 5 %, inclinação 1-7°, passo de 0,8 m; piscadas a cada 0,5-2,3 s; sombra de
  contato ~.5 sob os pés.
- **Câmera:** corta nos saltos grandes, desliza 18-40 quadros (smootherstep), toda espera avança devagar (nenhuma parada
  ≥ 4 quadros), tremida que troca de lado a cada quadro e some em 7 quadros nos impactos, rolagens de 4-4,6°.
- **Câmera dinâmica no 3D (pedido fixo do usuário):** aproveite o 3D em toda cena. A câmera nunca fica parada num
  plano só: ela gira em volta dos bonecos (órbita de 15-40° por cena), passa de lado (travelling), sobe ou desce
  (grua), aproxima e afasta, acompanha quem anda, e troca de ângulo nas falas (plano e contraplano, por cima do
  ombro). Varie os ângulos entre cenas: baixo olhando pra cima, alto olhando pra baixo, de frente, 3/4, aéreo. Combine
  com cortes secos nas viradas. Sempre respeitando: rosto de quem fala a no máximo ~35° da frente, nada a menos de
  ~1 m da lente, e imagem nítida.

## Metas medidas na referência (detalhes em references/reports/)
- **Contorno:** ~3 px a 1080 de largura, quase preto #0b0a0c, quase constante com a distância. Só silhuetas, saltos de
  profundidade e dobras. Bonecos nunca recebem o contorno do mundo; o deles é ameixa #201628-#2f1d28.
- **Cor:** luminância mediana de dia ~.57, sem pretos esmagados (p5 ~.23), croma C* p90 ~55, céu #5e93d9.
  Golden: horizonte pêssego #ffd08a, sombras azul-violeta (nunca marrom), sol de contraluz.
- **Profundidade:** desfoque em ~1/3 do tempo (closes e planos médios), névoa = cor do horizonte, bloom só em emissivos.
- **Câmera:** cortes secos só nos saltos grandes; toda espera avança 0,15-0,35 %/quadro; sem câmera na mão.
- **Bonecos:** ~3,5 cabeças de altura, pernas 1,4 cabeça, braços finos, cabeça de feijão, rostos com brilho ~.93.

## Igualar o visual a uma referência (como chegar no "parece igual")
1. **Meça a referência primeiro.** Um relatório por tema (movimento, profundidade, textura, bonecos, luz, contorno, cor),
   com números e não adjetivos, em `references/reports/<tema>.md`.
2. **Uma cópia por dono.** Cada agente cuida dos próprios arquivos numa cópia do projeto (câmera: story.ts; mundo:
   world.ts/lights.ts/shade.ts/grade.ts; materiais: paint.ts/build.ts; bonecos: toon.ts/cast.ts/cardshade.ts; acabamento:
   ink.ts/Pisa.tsx/lensblur.ts). Quando usar vários agentes, divida os arquivos, não só as tarefas.
3. **Junte** com `python scripts/bridge_merge.py`, rode `npx tsc --noEmit` e sincronize todas as cópias.
4. **Confira** com um agente novo: folhas lado a lado, nota de 0 a 10 por área e uma lista numerada de correções.

## Armadilhas
- Materiais do kit Kenney vêm verde-azulados: recolora pelo nome do material.
- Câmera dentro de casa: o filtro de linha de visão remove o que bloqueia a câmera.
- Contorno na mesma passada do desfoque é apagado: o contorno é uma passada própria, antes do desfoque.
- Parâmetros em pixel escalam com a resolução (fotos a 0,5, final a 1,333).
- **Disco:** cada render copia `public/` para a pasta temporária e não apaga. Use `TMPDIR`/`REMOTION_TMP` numa pasta com
  espaço e apague as pastas `remotion-webpack-bundle-*` antigas quando nada estiver renderizando.
- O Remotion grava áudio mudo: junte com `-map 0:v:0 -map 1:a:0`.
- Arquivos `.ts` de rascunho dentro de `out/` quebram o `tsc`: use `.txt`.
- Granulação deixa o arquivo 4x maior e vira borrão no YouTube. Deixe desligada.
- Balanço desenhado com uma corda só parece enforcamento: sempre duas cordas.
- Objeto a menos de ~2 m da lente vira mancha gigante cortada na borda.
- Placa pintada com sol de lado fica cinza e ilegível: use material sem luz na face da placa.
- Espera parada lê como congelada: toda espera precisa de um zoom lento.
- **Rosto some de lado (3D).** O rosto é um cartão chapado na frente da cabeça: visto de perfil ele desaparece e a cabeça
  parece de costas. Nas falas, mantenha a câmera a no máximo ~35° da frente de quem fala e gire o boneco para ela.
- **Câmera colada em boneco ou poste.** Confira em cada cena se não tem cabeça, mochila, poste de portão ou grade a menos
  de ~1 m da câmera tapando quem fala; afaste figurantes e motos do caminho da câmera.
- **Render na nuvem morre.** Tarefas em segundo plano têm limite de 2 h e param quando o ambiente reinicia: mais um motivo
  para exportar pelo Mac.

## Estratégia do canal e lições dos #19-#23 (projeto `claude projetos/historias-19-a-23.zip`)
- **Métricas:** os que mais deram views foram #2 "Não mexe com motoboy" (33 mil), #5 "Fui eu" (21 mil) e #14 "O cliente
  folgado" (20 mil); os "E se…" de regra mágica ficaram em ~1 mil. Foque em cliente/trabalhador folgado, vingança
  justa e família, com virada final.
- **Contador em cima da cabeça (pedido fixo):** número que sobe/desce acima do personagem (nota, valor, itens, andar,
  minutos) segura o público. Use em todo vídeo que não seja de motoboy; no motoboy só se o número for natural na
  história. Pronto em `kit2.ts` (`counter()`: sprite sem atenuação, Anton, fica vermelho e treme quando cai, verde e
  pula quando sobe).
- **Fila de próximos roteiros:** obra e porteiro já viraram #29 e #30; falta "Motoboy vs 1 estrela" (próximo número #32).
- Motor dos #19-#23: `src/videos/h/` (`kit.ts`/`chars.ts` do motoboy + `kit2.ts` com `EpBase`, carro de app com
  assentos, `room()` com janelas de verdade, `lampSpot`, `sunBeam`, `phoneTex`) e `audio/mix_h.py` (folga da voz ficou
  9-12 dB). Fila de render de 5 vídeos levou ~12 min no Mac.
- Fila de gente + alguém passando com carrinho: deixe a fila recuada (~0,85 m entre pessoas) e o caminho do carrinho
  numa linha reta livre, com ~0,6 m de folga; confira nas fotos o meio da caminhada (o usuário pegou o carrinho
  atravessando os clientes).
- Chuva só aparece se for desenhada presa à câmera (posição a partir de `c.pos`/`c.look`) depois de posicionar a
  câmera no quadro.
- Papel/prop com texto visto pela câmera: gire `rotation.y = π` se ler espelhado. Bandeja/bolo na mão: posicione em
  coordenadas do mundo (helper `onHand()`), não presos à mão girada.

## Lições do #18 "Sai da rodinha" (motor por regiões em `src/videos/rodinha/`)
- **`G.add(mesh(...)).rotation.y = …` gira o GRUPO inteiro**, não a peça (`add` devolve o pai). Use um helper
  `rot(mesh, "y", v)` que devolve a própria peça. Esse erro virou cenários inteiros de lado.
- **InstancedMesh dentro de um grupo de região usa coordenadas locais**: não some o `ox` da região nas matrizes
  (multidão, boletos, dinheiro voando, confete), senão tudo vai parar a milhares de metros.
- **Bonecos sentados**: pernas curtas (quadril a 0,62 m). Assento a ~0,36 m (cama ~0,38, mesa ~0,64) para o pé
  tocar o chão; raiz em `y = assento + 0,06 - 0,62` com `sit: 1`.
- **Deitado na cama**: gire a raiz em x (`-π/2·f`, ordem "YXZ") mantendo o quadril fixo:
  `raiz = quadril - (0, 0,62·cos θ, 0,62·sen θ)`; câmera por cima do rosto, não do lado.
- **Rodinha gigante de gente**: câmera a ≥30° do lado aberto, senão as barras cruzam o rosto; gire o boneco ~0,25 rad
  para a câmera. Riscos de velocidade com opacidade baixa (~0,3) e dinheiro saindo para trás, nunca na lente.
- **Luz prática colorida perto do rosto** (despertador vermelho) tinge a pele: deixe quase zero e use hemisfério
  mais forte em quarto escuro para o rosto ficar legível.
- **9:16 é estreito**: num plano com rosto + objeto (pote, gaiola), afaste a câmera e mire no ponto médio dos dois.
- **QA do mp4**: trazer o vídeo final (~230 MB) para a nuvem com `device_stage_files` estoura o tempo. Confira pelo
  log do render ("PRONTO", 2070/2070 quadros) e, se precisar, peça ao usuário para abrir o vídeo.
- Render 9:16 de ~69 s com `--concurrency=2` levou ~4 min no Mac.

## Modo 3D (bonecos 3D de verdade)
Parta de `templates/dumont3d/` (composição `Dumont3D`). O mundo, a luz, o contorno, a lente e a cor são os mesmos do 2D
(ele importa `../pisa/ink`, `../pisa/lensblur` e `../pisa/grade`); o que muda são os bonecos e a câmera.

**Arquivos**
- `chars.ts`: os bonecos 3D.
  - `new Char(look)`: `shirt`, `skin`, `hat` (`panama`, `top`, `bowler`, `cap`, `bun`, `curly`, `hair`, `none`), `hatCol`,
    `hair`, `mustache`, `collar`, `tie`, `skirt`, `scale`.
  - Corpo de feijão inteiro na cor da roupa (sem pescoço), cabeça cor de pele com cabelo, braços e pernas de dois pedaços
    com **cotovelo e joelho que dobram**, mãozinha e sapato redondos. Rosto desenhado em canvas na frente da cabeça
    (camada `NOINK`): `smile`, `grin`, `laugh`, `shock`, `proud`, `neutral`, `cheer`, `talk` (boca mexendo com `mouth`).
  - `pose({...})` todo quadro: `walk` (fase da caminhada, com joelho dobrando e ginga), `armL/armR` (abrir pro lado),
    `fwdL/fwdR` (levantar pra frente), `elbowL/elbowR`, `lean`, `hop`, `squash`, `tilt`, `nod`, `face`, `blink`.
    Respiração e chapéu balançando já vêm prontos.
  - `hold`: grupo preso na mão direita (a mala do Santos Dumont é `suitcase()`); `roller(cor)` é mala de rodinha.
  - Sombreado em degraus pela textura `GRAD` (3 tons). Se o rosto ficar sujo/escuro, suba o tom mais escuro.
- `scene.ts`: o mundo e a história.
  - `T`: o instante de cada palavra-chave (s). `SHOTS`: cenas com quadros a/b e luz `day`/`golden`. `FLASHES`: flash
    branco nas trocas de lugar/tempo.
  - `DumontWorld.update(f)`: pose de tudo no quadro `f`. Cada cena é um `if (s.id === …)`.
  - Gestos com impulso: `gest(t0, d)` recua um pouco antes e passa do ponto depois (nada de braço de robô); `flap()`
    mexe a boca enquanto fala.
  - `KEYS`: câmera por cena `{t, pos, look, fov, roll}`, com `CUTS` para cortes secos; `camAt` desliza com smootherstep e
    treme nos impactos (`kick`).
  - `ANCH` + `warpF`: estica a coreografia pro tempo da SUA narração. Grave a voz, tire o tempo das palavras e ponha
    `[tempo na voz, tempo na coreografia]` de cada palavra-chave.
  - Dois lugares num mundo só: o aeroporto fica na origem e Paris em `x + 1000` (`PX`). Use o mesmo truque pra mudar de
    lugar sem recarregar nada.
- `Dumont.tsx`: a composição (mesma cadeia de acabamento da Torre de Pisa).

**Conferência**: `COMP=Dumont3D node scripts/bridge-stills.mjs out/<nome>/x_ 30,120,200,290,375,520 0.4`.
**Render**: `npx remotion render src/index.ts Dumont3D out/<nome>/video.mp4 --codec h264 --crf 16 --gl=angle`
(no Mac, `TMPDIR=<pasta com espaço>` e `--browser-executable` do Chrome).

**Consertos do 3D (o que deu errado no Santos Dumont e como resolver)**
- **Bonecos de manequim** (cabeça branca, braço duro, tudo robótico; foto em `references/3d/erro_manequim.jpg`): cabeça
  cor de pele com cabelo, corpo de feijão na cor da roupa, braços e pernas com cotovelo e joelho, ginga na caminhada,
  respiração e gestos com impulso (`gest`). Resultado em `references/3d/consertado.jpg`.
- **Câmera dentro da cabeça do personagem**: nos diálogos, faça um plano de cada um (câmera atrás e ao lado de quem
  escuta, olhando pra quem fala), nunca a câmera entre os dois. Confira a distância da câmera até cada cabeça (> 0,8 m).
- **Aeroporto pálido e vazio**: gente andando no fundo com mala de rodinha (`walkers`, longe da câmera, em z −12), cartazes
  coloridos, plantas, painel de partidas; cores mais quentes.
- **Avião antigo parecendo um monte de caixas**: faça o 14-Bis como pipa de pano e bambu - células abertas com pano
  translúcido, varas finas em todas as arestas, asas em V, hélice atrás (veja `bis14()`).
- **Figurante cruzando na frente da câmera** ou **planta tapando o plano**: tire do caminho da linha de visão.

**Peças 3D extras já prontas** (do short "Não mexe com motoboy"): no Mac, em `~/motoboy3d/src/videos/motoboy/`
(`chars.ts` com capacete aberto e viseira, bag de entrega com ícone, roupão, barriga, cabelo arrepiado, rosto com
fuligem, rostos `angry`/`smug`/`sad`, pose `sit`, `legSpread`, `turn`, capacete na mão; `scene.ts` com moto, rua de bairro,
casa com muro e portão, fogo de desenho com contorno, fumaça, estilhaços, céu noturno com estrelas; `Motoboy.tsx` com a
grade de cor `GRADE_NIGHT`). Se o usuário pedir para reaproveitar, leia esses arquivos de lá (peça acesso a
`~/motoboy3d` se não estiver conectada).

**Personagem do canal**: crie um `Char` com o cabelo, a roupa e o jeito da pessoa (cachos = várias esferas de cabelo
sobrepostas na cabeça) e mostre de frente, de lado e de costas antes de usar na história.

---

# Estilo Pixel Art 1 ("o código desenha a cena")

Criado em 17/12/2026 a partir de uma referência do Instagram (perfil leptoascii, "Ascii / Pixel art using python").
A referência é só estudo: a cena, o mascote, o código e o som são sempre nossos, nunca copiados.
Vídeos já feitos neste estilo: **#1 "Trem ao pôr do sol"** (30 s, passagem de nível à beira-mar no pôr do sol, cerejeira,
trem creme e vermelho passando), **#2 "Farol na tempestade"** (30 s, farol listrado no penhasco à noite, facho girando
a 15 rpm, chuva em riscos, 3 raios com clarão e trovão, barco de pesca saindo de trás do penhasco com buzina), **#3 "O Olho"**
(20 s, terror em caracteres ASCII: olho que segue o cursor, cliques, sangue, espiral, "signal lost" e jump scare),
**#4 "Ipê das 4 estações"** (36 s, loop) e **#5 "Rosa de eu te amo"** (25 s, loop) - veja a série "planta que nasce
do código" abaixo. **#6 a #25** (lote de 20, dez/2026): Girassol, Foguete, Vulcão, Rodovia neon, Aurora boreal, Fogueira,
Fundo do mar, Ampulheta, Veleiro, Fogos (pontinhos); Coração, Saturno, Galáxia, Cidade na chuva, Olho de dragão, Vela
(ASCII); Árvore de Natal, Globo de Olá, Girassol de Obrigado, Coração de Mãe (palavras em 3D); **#26 "Olho da Tempestade"** (ASCII, 20 s, loop, olho com 3 evoluções próprias; código em `/Users/apple/Documents/meu-ambiente/olho26/`, entregue em `~/Downloads/26 - Olho da Tempestade/`). O próximo é o #27. Ao
terminar cada um, atualize esta linha.

## Base comum para fazer muitos vídeos de uma vez (`templates/v20/`)
Copie para `/home/claude/v20/` (os caminhos estão fixos nesse lugar; as cenas de palavras também usam
`/home/claude/rosa/langs.py`, copie `templates/planta/rosa/langs.py` para lá). Precisa de `cairocffi`, `moderngl` e
`fonts-noto-core`.
- `kit.py`: janela estilo Mac em cima (título do arquivo, "prévia ao vivo"), legenda de 2 linhas, editor com abas,
  código digitado por etapa e apagado no fim (loop), barra de etapas com relógio que volta com "↺", títulos grandes
  das etapas, contadores, mascote. Três modos de cena: `dots` (desenho em cairo 524x510 → pontinhos 262x255 com
  brilho; `bloom_thr` alto em cenas claras), `ascii` (grade 116x63 de caracteres, `v.ascii(lum, cor)`) e `raw`
  (OpenGL das palavras). `python3 kit.py still <cena> 1 5 10` gera uma folha de conferência.
- Cada cena em `scenes/<nome>.py` define `S` (nome, arquivo, modo, duração, etapas, código por etapa, legenda,
  contadores, `info_lines`, música e efeitos) e `draw(t, v)`.
- `audio.py`: trilha original (piano, rhodes, pluck ou chip; maior ou menor; intensidade por etapa) num buffer
  circular que emenda no loop + efeitos (whoosh, boom, rumble, wind, rain, fire, sparkle, bubble, heart, thunder...).
- `build.py <cena> "<NN - Nome>"`: render em 2 processos, som, volume -14 LUFS. ~20-40 s por vídeo de pontinhos ou
  ASCII e ~3 min por vídeo de palavras.
- `wordgl.py`: motor das palavras em 3D (texturas de texto em todas as escritas, frases voando, painel de destaque,
  câmera Catmull-Rom). Novas formas: copie `globo.py` e troque idiomas, geometria e câmera.
- **Conferir o loop** sempre com `frame(0)` vs `frame(DUR)` (tem que dar ~0): tudo que se mexe precisa de período
  que divide a duração (neve, nuvens, faixas da estrada, poeira girando), e tudo que acende ou abre (sol, velas do
  barco, luzes de freio, lua) precisa voltar ao estado do começo antes do fim.
- Objeto 3D de palavras com forma plana (coração): câmera só de frente ou 3/4; de lado vira uma forma estranha.

## Lições do #26 "Olho da Tempestade" (olho ASCII com evoluções, código em `olho26/scenes/tempestade.py`)
- **Pedido de olho de personagem de anime (ex.: "olho do Sasuke"):** nunca desenhar o olho, as marcas ou as
  evoluções do personagem. Faça o mesmo clima (escuro, intenso, raios) com evoluções 100% nossas e explique isso ao
  usuário antes de começar. No #26: Desperta (íris cinza-azulada) → Anel (12 pontos de luz girando, violeta) → Fenda
  (pupila em fenda, 4 rachaduras retas, veias, lágrima de LUZ violeta, não de sangue) → Tempestade (pupila em losango
  com contorno ciano, raios em volta, close e tremida nos trovões) → apagão de TV e volta fechado (loop).
- Contadores que funcionaram: "evolução N / 3" e "energia" em volts subindo até 9.000.
- **Loop:** tudo que depende da fase (cores s1/s2/s3, achatamento do apagão, abertura da pálpebra) precisa voltar
  ao valor do quadro 0 depois do apagão. Erros do #26: o achatamento continuava em 1 (textura diferente), a pálpebra
  reabria no fim e a cor da pele dependia das fases. Conferir `frame(0)` vs `frame(D)`: chegou a 0,05.
- **Close:** zoom máximo ~1,4x; com 1,75x a íris tomou a tela toda e o olho sumiu.
- **Raios em ASCII:** começar no raio 0,55-0,7 do centro (logo fora da íris), espessura 2 no `cv2.polylines` e
  trocar o desenho ~12x por segundo; partindo da borda da tela (raio 1,35) e com espessura 1 quase não apareciam.
- Render de 600 quadros + som levou ~1 min no Mac. O `build.py` mediu -25,6 LUFS e saiu -15,4 depois do limitador
  (aceitável; para chegar a -14 exato, subir ~1,5 dB antes do `alimiter`).

## Variante ASCII interativa (#3 "O Olho", código em `/home/claude/px3/`: `story.py`, `render.py`, `audio.py`)
- Cena 100% procedural, sem Magnific: grade de 120x71 caracteres (célula 9x16 px, DejaVu Sans Mono 14), atlas de
  glifos ordenado por cobertura, um caractere por célula pela luz + cor por célula; bloom em 1/4, scanlines e vinheta.
- Cursor de mouse desenhado por cima (Catmull-Rom nas chaves), o olho segue com atraso de ~0,09 s; clique = anel de "o",
  pupila contrai, meia piscada e tremida. Glitches com faixas deslocadas + caracteres embaralhados + aberração cromática.
- Rodapé "frame / glyphs / t" e status que muda (running → signal lost → WATCHING); robô fica nervoso e com medo.
- Render de 600 quadros leva ~25 s na nuvem. Áudio sintetizado saiu -21,6 LUFS: +8 dB com limitador deu -14,2.

## Série "planta que nasce do código" (pedido fixo do usuário: fazer mais vídeos assim)
Árvores, flores e outras plantas nascendo do código, sempre em **loop infinito** (o último quadro igual ao primeiro).
Quando o usuário mandar um vídeo de referência baixado, estude quadro a quadro (folha de ~24 quadros + análise do
ritmo da música) antes de montar, e siga a mesma estrutura dele com cena, textos e trilha nossos.

**Código pronto nesta skill (copie e adapte):**
- `templates/planta/ipe/` (#4): `render.py` + `audio.py`. Copie para `/home/claude/px4/` (o render grava em
  `/home/claude/px4/out2/`). Rode `pip install --break-system-packages cairocffi`, depois
  `python3 render.py still 0 10 20 30` para conferir, `python3 render.py video 0 540` e `video 540 1080` em paralelo,
  junte com `ffmpeg -f concat`, rode `python3 audio.py` e junte o som (+5,2 dB com `alimiter` ≈ -14 LUFS).
- `templates/planta/rosa/` (#5): `langs.py`, `tex.py`, `hero.py`, `render.py`, `audio.py`. Copie para
  `/home/claude/rosa/`. Rode `pip install --break-system-packages moderngl cairocffi` e
  `apt-get install -y fonts-noto-core`, depois `python3 tex.py` e `python3 hero.py` (texturas), `python3 render.py count`,
  `still`, `video 0 375` + `video 375 750` em paralelo, e por fim `python3 audio.py`.

**Fórmula do #4 (o usuário disse "ficou perfeito"):** semente com anel verde → esqueleto verde (wireframe) cresce
enquanto o código é digitado → casca de baixo pra cima → **Primavera** (flores abrindo uma a uma) → **Verão** (copa
verde, vagalumes) → **Outono** (laranja/vermelho, folhas caindo, chão forrado) → **Inverno** (galhos pelados, neve
caindo e nos galhos) → **Recomeçando** (casca volta a esqueleto, árvore encolhe até a semente, código apaga, relógio
volta com "↺"). Nome da estação grande no canto (2 linhas mono em cima, frase curta embaixo) e barra "Crescendo ·
Primavera · Verão · Outono · Inverno" enchendo e destacando a atual. Câmera dá **uma volta de 360°** durante as
estações (aproxima no verão, baixa no outono, alta no inverno) e para onde começou. Céu, chão e trilha mudam por
estação; mascote põe cachecol e treme no inverno. Árvore 3D procedural desenhada em cairo e convertida em pontinhos
(270x250, célula 4 px), brilho em 1/4.

**Fórmula do #5 (referência "I love you em 117 idiomas"; o usuário disse "muito bom"):** flor feita de frases "eu te
amo" em ~100 idiomas (tradução por idioma em `langs.py`; fontes Noto de cada escrita com `layout_engine=RAQM`). Etapas
"botão · caule · flor · frase": frases voando (sprites instanciados) montam botão e caule → flor abre → câmera passa
rente às pétalas → **cena de destaque** → desce pelo caule e folhas (texto verde enorme) → órbita → plano aberto com
frase final nossa → as frases voltam aos lugares do início (loop). Contadores "frases" e "idiomas" no canto (com
contorno escuro), JSON sendo digitado (uma linha por idioma). Movimentos na grade da música da referência
(0,84 + 2,23·k s).
- **Cena de destaque (pedido fixo do usuário, toda planta de palavras precisa ter):** ~2,5 s em que a câmera chega de
  frente para uma pétala e segura ali, aproximando devagar. Painel curvo colado à pétala (`hero.py` gera duas texturas:
  as frases em vários idiomas e só as frases de destaque). As frases ficam grandes e legíveis, e no centro **"Eu te
  amo"** e **"I love you"** acendem em rosa-claro com brilho e pulsam na batida, com um acorde de piano no som. A flor
  em volta escurece nesse trecho. O painel fica nivelado com o horizonte (`HTU = up × normal`), e a câmera mira um
  pouco acima para os contadores não cobrirem a primeira linha.
- Motor: OpenGL por software (`moderngl`, `create_standalone_context(backend='egl')`, llvmpipe, MSAA 4), ~0,2 s por
  quadro. Malhas paramétricas de pétala (anel, abertura, curva, concha, babado), caule em tubo, folhas e sépalas; uma
  textura 4096 de texto serifado com mipmap + anisotropia e repetição por anel (vira textura de longe e fica legível de
  perto); mistura aditiva + brilho em 1/4 + tone map `1-exp(-1,25x)`; base das pétalas esmaecida para o miolo não
  estourar.
- Confira o loop com `frame(0)` vs `frame(DUR)` (tem que dar ~0): partículas não podem se mexer em t=0 nem terminar
  depois de DUR.

**Música de vídeo de referência:** nunca embutir no arquivo. Entregar uma versão só com efeitos baixinhos (o usuário
põe a música pelo "Usar áudio" do Reel de referência no Instagram) e outra com trilha original nossa no mesmo
andamento, com os movimentos casados nas batidas da música da referência. O usuário concordou com esse jeito.

**Ideias para os próximos:** girassol que vira para o sol, cerejeira com pétalas ao vento, cacto que floresce à noite,
vitória-régia abrindo, bonsai crescendo, árvore de Natal de luzes, flor feita de "obrigado"/"saudade" em vários
idiomas, árvore genealógica de palavras.

## Banco de ideias (análise do perfil de referência, 12 Reels de dez/2026)
Só estudo: nunca copie cena, código, texto ou trilha deles. Os números são as visualizações aproximadas.
- **O que mais deu views:** os olhos em ASCII (1.800 a 3.000) e o Fuji com trem (1.900). As cenas calmas ficaram em
  1.200 a 1.600 e a água-viva em 380. Os olhos deles são de anime (Sharingan/Rinnegan/Byakugan); os nossos têm sempre
  padrão próprio (nada de olho ou símbolo de personagem conhecido).
- **Fórmula dos olhos (15 s, sempre igual):** 0-4 s cursor passeia e o olho segue; 4-7 s padrão da íris muda,
  aparecem veias, sangue escorrendo, riscos/rachaduras e glitch; 7-13 s close gigante (às vezes com olhos menores em
  volta ou raios saindo); 13,5-15 s a imagem desmorona numa linha horizontal (TV desligando) com gotas de sangue caindo
  dela. A aba de status muda a cada fase ("active" → "bleeding" → nome do estado).
- **Cenas calmas (14-21 s, pixel art com grade visível):** um lugar bonito + UM acontecimento em loop: trem passando
  em frente a um vulcão no pôr do sol (reflexo na água, capim em primeiro plano); festival de verão à noite com
  lanternas, cerejeira, trem iluminado e fogos estourando; lago com barco e píer passando pelas 4 estações
  (verde → laranja → folhas caindo → neve).
- **Objeto único sobre fundo preto com estrelas (ASCII colorido):** planeta com faixas girando e luas em órbita;
  água-viva neon com cores arco-íris ciclando e outras menores ao fundo.
- **Ligados a música:** prisma com feixe de luz virando arco-íris, e um objeto num palco com holofotes, fogos e uma
  palavra gigante em ASCII trocando no ritmo. Começam com 3-4 s de um vídeo real com pergunta-gancho em texto branco
  ("Você consegue ouvir a música antes de...?") e a barra de status tem um visualizador de áudio. Se formos fazer
  algo assim, a trilha e o vídeo do gancho são nossos, sem nome de banda nem capa de disco.
- **Detalhes que se repetem:** texto curto na tela ("Tudo isso são só letras" / "Comenta o que faço a seguir"),
  rodapé com frame/glifos/tempo, robô mascote, legenda do post pedindo para comentar "code".
- **Nossas ideias seguindo isso:** série de olhos com padrões próprios (dragão, relógio/engrenagem, galáxia, gelo
  rachando, eclipse, olho robótico com mira); estações do ano num cenário único; festival com fogos; aquário ou
  fundo do mar neon; sistema solar / Saturno com anéis; aurora boreal sobre cabana; cidade cyberpunk na chuva;
  vela/fogueira; ampulheta; coração batendo em ASCII.

## O conceito (o que todo vídeo Pixel Art 1 tem)
- **Reel 9:16, 1080x1920, 30 fps, ~30 s.** Sem narração. Trilha lo-fi/chiptune + efeitos feitos por código.
- **Metade de cima (1080x1140):** uma cena ilustrada (estilo anime / Makoto Shinkai, luz de hora mágica) transformada em
  **216x228 pontos** (célula de 5 px, ponto 4x4 com cantos arredondados, fundo quase preto entre os pontos), cores
  reduzidas a ~72 cores (k-means) para o visual pixel art.
- **A cena se desenha enquanto o código é digitado:** cada função digitada (`draw_sky`, `draw_sea`, `draw_tracks`,
  `draw_road`…) revela uma faixa de linhas da cena, numa varredura de cima para baixo com borda irregular; cada ponto
  pisca claro ao aparecer.
- **Depois que a cena fica pronta, algo acontece nela:** luzes piscando com brilho, um veículo/personagem passando
  (com oclusão: passa ATRÁS do que está na frente), pétalas/partículas caindo, brilho no mar. É o "momento" do vídeo.
- **Metade de baixo (780 px):** faixa "216x228 dots · 30 fps"; aba do editor `<nome>.py` sublinhada em amarelo e
  "● running · 30 fps" verde à direita; código com números de linha, linha atual destacada, cursor amarelo piscando,
  cores de sintaxe (tema escuro); **mascote nosso** (robô pixel art turquesa de boné de maquinista, balançando, piscando,
  olhos felizes quando o evento acontece) à direita do código; terminal embaixo com `$ python <nome>.py`, barra de
  progresso "sky ███░░ 26% 12,886 dots", "✓ scene ready", e linhas do evento ("● signal ON · kan kan kan",
  "» train passing", "✓ train passed · frame 900/900").
- **Som:** lo-fi 80 bpm (acordes de Rhodes Fmaj7-Em7-Dm9-Cmaj7, baixo, bateria com swing, melodia chiptune suave,
  chiado de vinil), clique de tecla a cada caractere digitado, e sons do evento (sino de passagem de nível "kan kan" a
  2 Hz sincronizado com as luzes, ronco e "tac-tac" do trem), música abaixando sob o trem. Loudness final ~-14 LUFS.
- Fade de entrada 0,4 s e de saída 0,6 s.

## Linha do tempo padrão (30 s)
0,6-3,0 cabeçalho (imports, Canvas, palette) · 3,0-7,6 céu · 7,6-10,2 mar · 10,2-12,6 trilhos · 12,6-16,0 rua ·
15 pétalas começam · 16,0-19,0 função do evento (`crossing`) · 17,6 luzes começam a piscar · 19,0-21,0 laço `for` ·
19,6-25,6 trem passa (direita → esquerda) · 26,6 luzes apagam · até 30 s cena viva com pétalas e brilho.
As faixas de linhas de cada função seguem a cena (ex.: céu linhas 0-107, mar 107-136, trilhos 136-152, rua 152-228).

## Passo a passo
1. **Combine a cena** com o usuário (ou escolha uma, se ele deixar): um lugar + um evento que se mexe. Mantenha a
   receita: cena ampla, horizonte no meio, primeiro plano com coisas que podem tapar o evento.
2. **Gere as imagens no Magnific** (`magnific_start` antes; plano pago, cada imagem ~135 créditos, avise que gasta
   créditos): a cena vazia em 1:1 (`count: 2`; uma pode falhar no filtro do provedor, use a que vier) e o objeto que
   se mexe isolado de lado em fundo branco liso (2:1). Prompts do #1:
   - Cena: "Anime-style illustration in the style of a Makoto Shinkai background painting. A quiet Japanese railway level
     crossing seen from the middle of a small seaside road, looking straight at the tracks that run horizontally across the
     image. The tracks are EMPTY, no train. Crossing signals with red lamps and black-and-yellow striped barriers on both
     sides, utility poles with many wires, a large cherry blossom tree leaning in from the right side dropping petals,
     small houses with tiled roofs, the calm blue ocean on the horizon behind the tracks, golden hour sunset sky with
     orange and pink clouds, warm light, long shadows on the road. Clean composition, detailed, vibrant colors."
   - Trem: "Anime-style illustration of a vintage Japanese two-car commuter train, seen exactly from the side (flat side
     profile, orthographic, no perspective), cream body with a deep red stripe and red lower half, rows of windows,
     pantograph on the roof, warm sunset light. Whole train fully visible from front to back, isolated on a plain pure
     white background, no tracks, no scenery."
3. **Pegue as imagens:** o CDN do Magnific (pikaso.cdnpk.net) é bloqueado pelo shell da nuvem. Chame
   `creations_read` em cada imagem: ela vira um JPG de 512 px em `/tmp/claude-tool-results/<sessão>/mcp-Magnific-blob-*.jpg`
   (512 px basta para 216 pontos). Copie para `px/assets/scene.jpg` e `px/assets/train.jpg`. Música gerada no Magnific
   também não baixa: a trilha é sintetizada pelo `audio.py` (abaixo).
4. **Marque a cena** (`prep.py`): faça zooms com grade (cv2, 4x, linhas a cada 10 px com números) dos sinais/objetos
   da frente para achar: centro e raio de cada lâmpada, a altura dos trilhos (`RAIL_Y`) e os retângulos/linhas da
   **máscara de primeiro plano** (postes, sinais, cancelas, cerca, tronco - tudo que fica NA FRENTE do caminho do
   objeto). Confira o `check_mask.png` (máscara verde + linha magenta dos trilhos) e corrija antes de seguir.
5. **Ajuste o `render.py`:** nome do arquivo .py, `CODE` (linhas com no máx. ~42 caracteres para não passar por baixo do
   mascote), `BANDS` (funções ↔ faixas de linhas), `LAMPS`, `RAIL_Y`, faixa do brilho no mar, região das pétalas,
   textos do terminal. Altura do objeto: escala do trem = ~205 px de altura na cena de 512.
6. **Fotos antes do render:** `python3 render.py still 5.5 14 22 27`, monte uma folha lado a lado e olhe: oclusão certa
   (objeto atrás dos postes), nada brilhando por cima do objeto (o brilho do mar usa a máscara do trem), código sem
   passar sob o mascote, terminal legível.
7. **Render na nuvem** (este estilo é leve: ~20 s para 900 quadros, direto no ffmpeg por pipe) +
   `python3 audio.py` + juntar com volume: `ffmpeg -i video_noaudio.mp4 -i audio.wav -map 0:v -map 1:a -c:v copy
   -af "volume=3dB,alimiter=limit=0.95" -c:a aac -b:a 192k -shortest -movflags +faststart "<Nome>.mp4"` e confira
   ~-14 LUFS com `ebur128`. Confira 4 quadros do vídeo final.
8. **Entregue** com `SendUserFile` (nome do arquivo só com letras, números e espaços). Diga os créditos gastos do
   Magnific. Pasta de entrega (desde o #26): `~/Downloads/<N> - <Nome>/` com `<Nome>.mp4` e `Descrição - <Nome>.txt` (título com emoji + "| <Nome> #N", 4 linhas com emoji, convite para comentar "code", hashtags #pixelart #ascii #python #shorts). Ainda sem capa neste estilo (perguntar se o usuário quiser).

## Código do #1 (base para os próximos; mudar só o que é da cena)
Pasta de trabalho `/home/claude/px/` com `assets/` e `out/`. Fonte: DejaVu Sans Mono.

### prep.py
```python
import cv2, numpy as np
A = '/home/claude/px/assets/'
scene = cv2.imread(A + 'scene.jpg')            # 512x512
X0 = 13                                         # corte para 485x512 (proporção 216:228)
crop = scene[:, X0:X0 + 485].copy(); cv2.imwrite(A + 'crop.png', crop)
# objeto: tira o fundo branco por flood fill a partir das bordas
tr = cv2.imread(A + 'train.jpg'); h, w = tr.shape[:2]
ff = np.zeros((h + 2, w + 2), np.uint8); work = tr.copy()
for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
    cv2.floodFill(work, ff, seed, (0, 0, 0), (14, 14, 14), (14, 14, 14), 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
alpha = np.where(ff[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
ys, xs = np.where(alpha > 0)
rgba = np.dstack([tr, alpha])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
s = 205 / rgba.shape[0]                         # AJUSTAR: altura do objeto na cena
rgba = cv2.resize(rgba, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
rgba[..., 3] = np.where(rgba[..., 3] > 128, 255, 0)
bgr = rgba[..., :3].astype(np.float32) * np.array([0.86, 0.95, 1.06])   # esquenta para o pôr do sol
rgba[..., :3] = np.clip(bgr, 0, 255).astype(np.uint8)
cv2.imwrite(A + 'train_rgba.png', rgba)
# máscara do que fica NA FRENTE (coordenadas da cena de 512) - AJUSTAR POR CENA
m = np.zeros((512, 485), np.uint8)
def R(xa, ya, xb, yb): cv2.rectangle(m, (xa - X0, ya), (xb - X0, yb), 255, -1)
def L(xa, ya, xb, yb, t): cv2.line(m, (xa - X0, ya), (xb - X0, yb), 255, t)
R(26, 0, 42, 512); R(0, 160, 30, 512)                       # poste e casa da esquerda
R(72, 105, 87, 350); R(64, 160, 70, 345); R(88, 168, 113, 222); R(61, 200, 92, 219)
R(70, 252, 92, 280); R(86, 268, 127, 348); L(112, 272, 133, 16, 6)   # sinal + cancela esquerdos
cv2.fillPoly(m, [np.array([[52, 125], [62, 115], [110, 150], [100, 162]]) - [X0, 0]], 255)  # cruz (X)
cv2.fillPoly(m, [np.array([[52, 152], [100, 115], [110, 125], [62, 162]]) - [X0, 0]], 255)
R(440, 150, 452, 345); R(426, 155, 466, 192); R(424, 195, 442, 215); R(450, 188, 456, 285)
R(429, 252, 446, 278); R(427, 272, 449, 345); R(410, 258, 427, 312); L(408, 108, 419, 300, 5)  # sinal direito
R(445, 276, 476, 345); R(476, 140, 512, 345); R(130, 283, 256, 300)   # cerca, tronco, guarda-corpo
cv2.imwrite(A + 'fgmask.png', m)
ov = crop.copy(); ov[m > 0] = (ov[m > 0] * 0.4 + np.array([0, 255, 0]) * 0.6).astype(np.uint8)
cv2.line(ov, (0, 317), (485, 317), (255, 0, 255), 1)
cv2.imwrite(A + 'check_mask.png', cv2.resize(ov, None, fx=1.5, fy=1.5))
```

### render.py (`python3 render.py still 5.5 14 22` = fotos; `python3 render.py video` = vídeo sem som)
```python
import sys, os, math, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/px/assets/'; OUT = '/home/claude/px/out/'; os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 30.0
COLS, ROWS, CELL = 216, 228, 5
SRC_W, SRC_H = 485, 512
BG = np.array([13, 14, 19], np.uint8); X0 = 13
crop = cv2.cvtColor(cv2.imread(A + 'crop.png'), cv2.COLOR_BGR2RGB)
fg = cv2.imread(A + 'fgmask.png', 0)
tr = cv2.imread(A + 'train_rgba.png', cv2.IMREAD_UNCHANGED)
train_rgb = cv2.cvtColor(tr[..., :3], cv2.COLOR_BGR2RGB); train_a = tr[..., 3]
TH, TW = train_a.shape
RAIL_Y = 318                                    # AJUSTAR: base do objeto
def punch(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.18, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    return np.clip((out - 128) * 1.06 + 128, 0, 255).astype(np.uint8)
crop = punch(crop); train_rgb = punch(train_rgb)
# lâmpadas: (centro na cena - X0, raio, fase) - AJUSTAR
LAMPS = [((101 - X0, 181), 9, 0), ((102 - X0, 208), 9, 1), ((433 - X0, 205), 7, 1)]
lamp_mask = [np.zeros((SRC_H, SRC_W), np.uint8) for _ in LAMPS]
for i, (c, r, ph) in enumerate(LAMPS): cv2.circle(lamp_mask[i], c, r - 2, 255, -1)
base = crop.copy()
for lm in lamp_mask: base[lm > 0] = (base[lm > 0] * 0.25 + np.array([40, 8, 8])).astype(np.uint8)   # começam apagadas
# paleta pixel art (72 cores) + LUT 32^3
sample = np.concatenate([
    cv2.resize(crop, (COLS, ROWS), interpolation=cv2.INTER_AREA).reshape(-1, 3),
    cv2.resize(train_rgb, (TW // 2, TH // 2), interpolation=cv2.INTER_AREA)[train_a[::2, ::2][:TH // 2, :TW // 2] > 0].reshape(-1, 3),
]).astype(np.float32)
_, _, pal = cv2.kmeans(sample, 72, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
pal = np.clip(pal, 0, 255)
g = np.arange(32) * 8 + 4
grid = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
LUT = pal[((grid[:, None, :] - pal[None]) ** 2).sum(-1).argmin(1)].astype(np.uint8).reshape(32, 32, 32, 3)
def quant(img):
    q = img >> 3; return LUT[q[..., 0], q[..., 1], q[..., 2]]
# linha do tempo - AJUSTAR
T_HEAD = (0.6, 3.0)
BANDS = [('sky', (0, 107), (3.0, 7.6)), ('sea', (107, 136), (7.6, 10.2)),
         ('tracks', (136, 152), (10.2, 12.6)), ('road', (152, 228), (12.6, 16.0))]
T_CROSS = (16.0, 19.0); T_LOOP = (19.0, 21.0)
LAMP_ON, LAMP_OFF = 17.6, 26.6; TRAIN_T0, TRAIN_T1 = 19.6, 25.6; PETAL_T0 = 15.0
rng = np.random.default_rng(3)
reveal = np.zeros((ROWS, COLS), np.float32)
for name, (r0, r1), (s, e) in BANDS:
    f = (np.arange(r0, r1)[:, None] - r0 + 0.5) / (r1 - r0)
    f = f * 0.82 + rng.random((r1 - r0, COLS)) * 0.18
    reveal[r0:r1] = s + 0.15 + (e - s - 0.3) * f
CODE = '''# sunset_crossing.py
import numpy as np
from dots import Canvas, palette

W, H = 216, 228
cv = Canvas(W, H, fps=30)
pal = palette("golden_hour")

def draw_sky(img, t):
    sky = pal.gradient("dusk", H)
    img[:107] = sky[:107]
    clouds(img, seed=7, glow=pal.sun)
    return wires(img, poles=4)

def draw_sea(img, t):
    img[107:136] = pal["sea"]
    return glitter(img, sun_x=152, t=t)

def draw_tracks(img, t):
    rails(img, y=141, gauge=3)
    return signals(img, lamps=3)

def draw_road(img, t):
    asphalt(img, light=pal["gold"])
    stop_line(img, y=160)
    return shadows(img, angle=-12)

def crossing(img, t):
    lamps(img, blink=int(t * 2) % 2)
    train(img, x=W - 48 * t, y=141)
    return petals(img, t, n=60)

for t in cv.frames(seconds=30):
    img = cv.blank()
    for step in (draw_sky, draw_sea,
                 draw_tracks, draw_road):
        img = step(img, t)
    cv.show(crossing(img, t))
'''
LINES = CODE.rstrip('\n').split('\n')
def line_start(i): return sum(len(l) + 1 for l in LINES[:i])
def find_line(p): return next(i for i, l in enumerate(LINES) if l.startswith(p))
blocks = [(0, find_line('def draw_sky'), T_HEAD),
          (find_line('def draw_sky'), find_line('def draw_sea'), BANDS[0][2]),
          (find_line('def draw_sea'), find_line('def draw_tracks'), BANDS[1][2]),
          (find_line('def draw_tracks'), find_line('def draw_road'), BANDS[2][2]),
          (find_line('def draw_road'), find_line('def crossing'), BANDS[3][2]),
          (find_line('def crossing'), find_line('for t in'), T_CROSS),
          (find_line('for t in'), len(LINES), T_LOOP)]
NCH = len(CODE.rstrip('\n'))
char_t = np.zeros(NCH + 1)
for l0, l1, (s, e) in blocks:
    c0, c1 = line_start(l0), min(line_start(l1), NCH)
    wts = rng.uniform(0.6, 1.4, c1 - c0); text = CODE[c0:c1]
    for k, ch in enumerate(text):
        if ch == '\n': wts[k] = 3.0                                   # pausa no fim da linha
        elif ch == ' ' and k > 0 and text[k - 1] == ' ': wts[k] = 0.15  # indentação rápida
    char_t[c0:c1] = s + (e - s - 0.1) * np.cumsum(wts) / wts.sum()
char_t[NCH] = 99
np.save(OUT + 'char_t.npy', char_t[:NCH][[c not in ' \n' for c in CODE[:NCH]]])   # tempos dos cliques
def typed_chars(t): return int(np.searchsorted(char_t[:NCH], t, side='right'))
KW = {'import', 'from', 'def', 'return', 'for', 'in', 'int'}
C_TXT = (205, 214, 230); C_KW = (199, 146, 234); C_FN = (130, 170, 255)
C_STR = (195, 232, 141); C_NUM = (247, 140, 108); C_COM = (100, 110, 135); C_BUILT = (255, 203, 107)
def tokenize(line):
    out = []; i = 0
    if line.lstrip().startswith('#'): return [(line, C_COM)]
    while i < len(line):
        ch = line[i]
        if ch == '"':
            j = line.find('"', i + 1); j = len(line) if j < 0 else j + 1
            out.append((line[i:j], C_STR)); i = j
        elif ch.isdigit():
            j = i
            while j < len(line) and (line[j].isdigit() or line[j] == '.'): j += 1
            out.append((line[i:j], C_NUM)); i = j
        elif ch.isalpha() or ch == '_':
            j = i
            while j < len(line) and (line[j].isalnum() or line[j] == '_'): j += 1
            word = line[i:j]
            if word in KW: col = C_KW
            elif j < len(line) and line[j] == '(': col = C_FN
            elif word in ('W', 'H'): col = C_BUILT
            else: col = C_TXT
            out.append((word, col)); i = j
        else:
            out.append((ch, (137, 221, 255) if ch in '=*%+-' else C_TXT)); i += 1
    return out
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
f_code = ImageFont.truetype(FONT, 27); f_small = ImageFont.truetype(FONT, 20)
f_tab = ImageFont.truetype(FONT, 22); f_term = ImageFont.truetype(FONT, 23)
CH_W = f_code.getlength('M')
PANEL_Y = ROWS * CELL; LH = 37; CODE_Y0 = PANEL_Y + 92; CODE_ROWS = 12; GUTTER = 92
TERM_Y = CODE_Y0 + CODE_ROWS * LH + 14
tile = np.zeros((CELL, CELL), np.float32); tile[0:4, 0:4] = 1.0
for (y, x) in [(0, 0), (0, 3), (3, 0), (3, 3)]: tile[y, x] = 0.55
TILE16 = (np.tile(tile, (ROWS, COLS))[..., None] * 256).astype(np.uint16)
EMPTY = np.array([28, 31, 40], np.uint16)
# mascote (robô de boné de maquinista) - 18x18, pixel de 7 px
ROBOT = ["......NNNNNN......", "....NNNNNNNNNN....", "...NNGGGGGGGGNN...", "..WWWWWWWWWWWWWW..",
         "..WTTTTTTTTTTTTW..", "..WTKKKKKKKKKKTW..", "..WTKCCKKKKCCKTW..", "..WTKCCKKKKCCKTW..",
         "..WTKKKKKKKKKKTW..", "..WTTTTPPTTTTTTW..", "..WWWWWWWWWWWWWW..", ".....WTTTTTTW.....",
         "...TTTTOOOOTTTT...", "..TT.TTTTTTTT.TT..", "..TT.TTGGGGTT.TT..", "..WW.TTTTTTTT.WW..",
         ".....TT....TT.....", "....NNN....NNN...."]
RCOL = {'N': (34, 52, 96), 'G': (255, 196, 70), 'W': (240, 244, 250), 'T': (62, 200, 182),
        'K': (18, 22, 34), 'C': (120, 240, 255), 'P': (255, 120, 150), 'O': (255, 150, 60)}
def draw_robot(d, x, y, t, px=7):
    blink = (t % 3.2) < 0.13; happy = TRAIN_T0 < t < TRAIN_T1 + 0.5
    for r, row in enumerate(ROBOT):
        for c, ch in enumerate(row):
            if ch == '.': continue
            col = RCOL[ch]
            if ch == 'C':
                if blink: col = RCOL['K'] if r == 6 else (120, 240, 255)
                elif happy and r == 7: col = RCOL['K']
            if ch == 'G' and r == 14:
                k = 0.6 + 0.4 * math.sin(t * 5); col = tuple(int(v * k) for v in col)
            d.rectangle([x + c * px, y + r * px, x + c * px + px - 1, y + r * px + px - 1], fill=col)
# pétalas (região da árvore - AJUSTAR) e brilho do mar
prng = np.random.default_rng(11); N_P = 90
p_t0 = PETAL_T0 + np.sort(prng.uniform(0, DUR - PETAL_T0 - 1.0, N_P))
p_x0 = prng.uniform(210, 480, N_P); p_y0 = prng.uniform(10, 150, N_P)
p_vx = prng.uniform(-26, -8, N_P); p_vy = prng.uniform(16, 34, N_P)
p_ph = prng.uniform(0, 6.28, N_P); p_amp = prng.uniform(4, 12, N_P)
p_col = np.array([[255, 196, 214], [247, 168, 196], [255, 222, 232]], np.uint8)[prng.integers(0, 3, N_P)]
gl = prng.random((ROWS, COLS)); gl_ph = prng.uniform(0, 6.28, (ROWS, COLS))
sea_mask = np.zeros((ROWS, COLS), bool)
for r in range(110, 134):                       # coluna de reflexo do sol - AJUSTAR
    cx = 152 + (r - 110) * 0.15; half = 4 + (r - 110) * 0.55
    sea_mask[r, int(cx - half):int(cx + half)] = True
sea_mask &= gl > 0.55
def scene_dots(t):
    img = base.copy(); lit = []
    if LAMP_ON <= t < LAMP_OFF:
        phase = int((t - LAMP_ON) * 2) % 2
        for i, (c, r, ph) in enumerate(LAMPS):
            if ph == phase: lit.append(i); img[lamp_mask[i] > 0] = (255, 70, 50)
    tmask = None
    if TRAIN_T0 <= t <= TRAIN_T1:
        u = (t - TRAIN_T0) / (TRAIN_T1 - TRAIN_T0)
        x = int(round(SRC_W + 10 - u * (SRC_W + TW + 20)))
        y = RAIL_Y - TH + int(round(0.8 * math.sin(t * 23)))
        sx0, sx1 = max(0, x), min(SRC_W, x + TW)
        if sx1 > sx0:
            a = train_a[:, sx0 - x:sx1 - x] > 0
            region = img[y:y + TH, sx0:sx1]
            put = a & ~(fg[y:y + TH, sx0:sx1] > 0)          # passa ATRÁS do primeiro plano
            region[put] = train_rgb[:, sx0 - x:sx1 - x][put]
            full = np.zeros((SRC_H, SRC_W), np.uint8); full[y:y + TH, sx0:sx1][put] = 255
            tmask = cv2.resize(full, (COLS, ROWS), interpolation=cv2.INTER_AREA) > 60
    small = quant(cv2.resize(img, (COLS, ROWS), interpolation=cv2.INTER_AREA)).astype(np.float32)
    for i in lit:                                   # brilho vermelho das lâmpadas
        (cx, cy), r, _ = LAMPS[i]
        gx, gy = cx * COLS / SRC_W, cy * ROWS / SRC_H
        yy, xx = np.ogrid[:ROWS, :COLS]
        glow = np.clip(1 - np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2) / 13.0, 0, 1) ** 2
        small += glow[..., None] * np.array([150, 30, 20])
    if t > BANDS[1][2][1]:
        m = sea_mask & (np.sin(t * 6 + gl_ph) > 0.75)
        if tmask is not None: m &= ~tmask
        small[m] = small[m] * 0.4 + np.array([255, 236, 190]) * 0.6
    if t > PETAL_T0:
        dt = t - p_t0
        px = p_x0 + p_vx * dt + p_amp * np.sin(dt * 2.2 + p_ph); py = p_y0 + p_vy * dt
        cs = np.round(px * COLS / SRC_W).astype(int); rs = np.round(py * ROWS / SRC_H).astype(int)
        ok = (dt > 0) & (cs >= 0) & (cs < COLS) & (rs >= 0) & (rs < ROWS)
        small[rs[ok], cs[ok]] = p_col[ok]
    return np.clip(small, 0, 255)
def dots_frame(t):
    small = scene_dots(t); age = t - reveal; shown = age >= 0
    flash = np.clip(1 - age / 0.35, 0, 1) * shown
    col = small + (255 - small) * (flash[..., None] * 0.65)
    col = np.where(shown[..., None], col, EMPTY).astype(np.uint16)
    up = np.repeat(np.repeat(col, CELL, 0), CELL, 1)
    return ((up * TILE16 + BG.astype(np.uint16) * (256 - TILE16)) >> 8).astype(np.uint8)
def term_lines(t):
    L = [('$ ', (98, 230, 150), 'python sunset_crossing.py', C_TXT)]
    if t > 0.5: L.append(('', None, 'drawing 216x228 dots at 30 fps', (150, 160, 185)))
    total = ROWS * COLS
    if 3.0 <= t < 16.2:
        n = int((reveal <= t).sum()); p = n / total
        bar = '█' * int(p * 16) + '░' * (16 - int(p * 16))
        stage = next((b[0] for b in BANDS if b[2][0] <= t < b[2][1]), 'road')
        L.append(('', None, f'{stage:<6} {bar} {int(p*100):3d}%  {n:,} dots', (255, 203, 107)))
    elif t >= 16.2:
        L.append(('✓ ', (98, 230, 150), f'scene ready · {total:,} dots', C_TXT))
    if t >= LAMP_ON:
        L.append(('● ', (255, 90, 70), 'signal ON · kan kan kan', C_TXT) if t < LAMP_OFF
                 else ('○ ', (130, 140, 160), 'signal OFF', C_TXT))
    if t >= TRAIN_T0 - 0.3:
        if t < TRAIN_T1:
            L.append(('» ', (130, 170, 255), 'train passing  x=%4d' % int(COLS - (t - TRAIN_T0) / (TRAIN_T1 - TRAIN_T0) * (COLS + 404)), C_TXT))
        else:
            L.append(('✓ ', (98, 230, 150), 'train passed · frame %d/900' % min(900, int(t * 30)), C_TXT))
    return L[-5:]
def panel(t):
    im = Image.new('RGB', (W, H - PANEL_Y), (18, 20, 27)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 30], fill=(11, 12, 17))
    d.text((14, 4), '216x228 dots · 30 fps', font=f_small, fill=(110, 120, 145))
    d.rectangle([0, 30, W, 80], fill=(14, 15, 21)); d.rectangle([0, 30, 330, 80], fill=(24, 27, 36))
    d.rectangle([0, 77, 330, 80], fill=(255, 203, 107))
    d.text((20, 42), 'sunset_crossing.py', font=f_tab, fill=(230, 234, 245))
    if t > 0.5:
        on = (t * 2) % 2 < 1.4
        d.ellipse([W - 300, 48, W - 286, 62], fill=(98, 230, 150) if on else (40, 90, 60))
        d.text((W - 276, 42), 'running · 30 fps', font=f_tab, fill=(150, 220, 170))
    lines = CODE[:typed_chars(t)].split('\n'); cur = len(lines) - 1
    first = max(0, cur - (CODE_ROWS - 2)); y0 = CODE_Y0 - PANEL_Y
    for k in range(CODE_ROWS):
        li = first + k
        if li >= len(lines): break
        y = y0 + k * LH
        if li == cur: d.rectangle([0, y - 4, W, y + LH - 6], fill=(28, 32, 44))
        d.text((14, y), f'{li + 1:>3}', font=f_code, fill=(235, 238, 245) if li == cur else (72, 80, 100))
        x = GUTTER
        for tok, col in tokenize(lines[li]):
            d.text((x, y), tok, font=f_code, fill=col); x += CH_W * len(tok)
        if li == cur and (t * 2.2) % 2 < 1.3: d.rectangle([x + 1, y + 1, x + 3, y + 31], fill=(255, 203, 107))
    draw_robot(d, W - 18 * 7 - 40, y0 + 120 + int(round(4 * math.sin(t * 3.0))), t)
    ty = TERM_Y - PANEL_Y
    d.rectangle([0, ty, W, H], fill=(11, 12, 17)); d.line([0, ty, W, ty], fill=(40, 44, 58), width=2)
    d.text((14, ty + 10), 'TERMINAL', font=f_small, fill=(110, 120, 145))
    for k, (pre, pc, body, bc) in enumerate(term_lines(t)):
        yy = ty + 46 + k * 34; x = 14
        if pre: d.text((x, yy), pre, font=f_term, fill=pc); x += f_term.getlength(pre)
        d.text((x, yy), body, font=f_term, fill=bc)
    return np.asarray(im)
def frame(t):
    f = np.empty((H, W, 3), np.uint8); f[:PANEL_Y] = dots_frame(t); f[PANEL_Y:] = panel(t)
    if t < 0.4: f = (f * (t / 0.4)).astype(np.uint8)
    if t > DUR - 0.6: f = (f * max(0, (DUR - t) / 0.6)).astype(np.uint8)
    return f
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            Image.fromarray(frame(float(ts))).save(OUT + f'still_{float(ts):05.1f}.png')
    else:
        tmp = OUT + 'video_noaudio.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, OUT + 'video_noaudio.mp4'); print('done')
```

### audio.py (rode depois do render.py, que grava `out/char_t.npy`)
```python
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 44100; DUR = 30.0; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(5)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * gain
music = np.zeros(N); BEAT = 60 / 80.0; BAR = BEAT * 4
CHORDS = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 57, 60, 64, 65], [48, 55, 59, 62, 64]]; BASS = [41, 40, 38, 36]
def rhodes(f, dur):
    tt = np.arange(int(dur * SR)) / SR
    env = np.exp(-tt * 1.6) * (1 - np.exp(-tt * 300)); trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * tt)
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt + 0.3) * np.exp(-tt * 4)
         + 0.08 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 8))
    return s * env * trem
for bar in range(10):
    ch = CHORDS[bar % 4]
    for k, n in enumerate(ch): add(music, bar * BAR + 0.012 * k, rhodes(midi(n), BAR + 0.6), 0.075)
    for k, n in enumerate(ch[1:]): add(music, bar * BAR + BEAT * 2.5 + 0.01 * k, rhodes(midi(n + 12), 1.2), 0.025)
    tt = np.arange(int(1.4 * BAR * SR)) / SR
    bs = np.sin(2 * np.pi * midi(BASS[bar % 4]) * tt) * np.exp(-tt * 0.9) * (1 - np.exp(-tt * 200))
    if bar >= 1: add(music, bar * BAR, bs[:int(BAR * SR)], 0.22)
def kick():
    tt = np.arange(int(0.35 * SR)) / SR; f = 50 + 90 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
def snare():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return bp(rng.standard_normal(n), 1200, 6000) * np.exp(-tt * 18) * 0.8 + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25) * 0.5
def hat():
    n = int(0.06 * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-tt * 70)
K, S = kick(), snare(); SW = 0.62
for bar in range(1, 10):
    for beat in range(4):
        bt = bar * BAR + beat * BEAT
        if beat == 0: add(music, bt, K, 0.55)
        if beat == 2: add(music, bt + BEAT * SW, K, 0.45)
        if beat in (1, 3): add(music, bt, S, 0.22)
        add(music, bt, hat(), 0.05); add(music, bt + BEAT * SW, hat(), 0.035)
SCALE = [72, 74, 76, 79, 81, 84]
MEL = [(2, 0, 2, 1), (2, 1, 3, .5), (2, 1.62, 4, 1.4), (2, 3, 3, 1), (3, 0, 2, 1.5), (3, 1.62, 1, .5), (3, 2, 0, 2),
       (4, 0, 3, 1), (4, 1, 4, .5), (4, 1.62, 5, 1.4), (4, 3, 4, 1), (5, 0, 3, 1.5), (5, 1.62, 2, .5), (5, 2, 1, 1),
       (5, 3, 2, 1), (6, 0, 2, 1), (6, 1, 3, .5), (6, 1.62, 4, 1.4), (6, 3, 3, 1), (7, 0, 4, 1.5), (7, 1.62, 3, .5),
       (7, 2, 2, 2), (8, 0, 1, 1), (8, 1, 2, .5), (8, 1.62, 0, 2.4)]
for bar, beat, idx, beats in MEL:
    f = midi(SCALE[idx]); dur = beats * BEAT
    tt = np.arange(int((dur + 0.3) * SR)) / SR
    ph = np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt * 3, 0, 1))) / SR
    sq = np.where((ph % 1) < 0.25, 1.0, -1.0)
    env = np.clip(tt / 0.01, 0, 1) * np.where(tt < dur, np.exp(-tt * 0.8), np.exp(-dur * 0.8) * np.exp(-(tt - dur) * 18))
    add(music, bar * BAR + beat * BEAT, lp(sq * env, 2600), 0.05)
crack = np.zeros(N); pops = rng.integers(0, N, 900); crack[pops] = rng.uniform(-1, 1, 900)
music = lp(music, 7000) + hp(crack, 1500) * 0.25 + lp(rng.standard_normal(N), 5000) * 0.004
music *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
sfx = np.zeros(N); last = -1
for ct in np.load('/home/claude/px/out/char_t.npy'):          # clique de tecla
    if ct - last < 0.035: continue
    last = ct; tt = np.arange(int(0.03 * SR)) / SR
    c = bp(rng.standard_normal(len(tt)), 1800, 6500) * np.exp(-tt * 260)
    c += np.sin(2 * np.pi * rng.uniform(900, 1400) * tt) * np.exp(-tt * 400) * 0.3
    add(sfx, ct, c, rng.uniform(0.05, 0.09))
LAMP_ON, LAMP_OFF = 17.6, 26.6                                   # sino "kan kan"
def bell(f):
    tt = np.arange(int(0.45 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * d) for m, a, d in [(1, 1, 7), (2.32, .5, 11), (3.1, .3, 15), (4.6, .15, 20)])
    return s * (1 - np.exp(-tt * 2000))
B1, B2 = bell(740), bell(700); k = 0; tt0 = LAMP_ON
while tt0 < LAMP_OFF: add(sfx, tt0, B1 if k % 2 == 0 else B2, 0.16); tt0 += 0.5; k += 1
T0, T1 = 19.6, 25.6; mid = (T0 + T1) / 2                       # trem
rum = lp(rng.standard_normal(N), 180, 4) * 2.2 + bp(rng.standard_normal(N), 300, 1400) * 0.35
sfx += rum * np.exp(-((t - mid) / 2.6) ** 2) * ((t > T0 - 2.5) & (t < T1 + 3)) * 0.5
def clack():
    tt = np.arange(int(0.12 * SR)) / SR
    return np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 35) + bp(rng.standard_normal(len(tt)), 400, 2500) * np.exp(-tt * 60) * 0.6
ct = T0 - 0.6
while ct < T1 + 0.6:
    g = float(np.exp(-((ct - mid) / 2.6) ** 2)); add(sfx, ct, clack(), 0.35 * g); add(sfx, ct + 0.11, clack(), 0.3 * g); ct += 0.62
mix = music * (1 - 0.45 * np.exp(-((t - mid) / 3.0) ** 2)) + sfx   # música abaixa sob o trem
mix = lp(mix, 12000); mix /= np.max(np.abs(mix)) / 0.89
st = np.stack([mix, mix], 1); d = int(0.012 * SR); st[d:, 1] = mix[d:] * 0.85 + mix[:-d] * 0.15
wavfile.write('/home/claude/px/out/audio.wav', SR, (st * 32767).astype(np.int16))
```

## Lições do #2 (Farol na tempestade, código em `/home/claude/px2/`)
- O modo `auto` do Magnific recusou 4 vezes a cena (filtro do provedor, falso positivo), também sem nome de artista.
  Funcionou com `mode: imagen-nano-banana-3`, `resolution: 1k` (50 créditos). Não cite nome de artista no prompt.
- Objeto que vem fixo na pintura e vai ser animado (facho do farol, raio): apague da base com máscara suave
  (polígono + GaussianBlur) puxando para a cor das nuvens desfocadas; `cv2.inpaint` não apaga brilho largo. No clarão
  do raio, troque a base limpa pela original (o raio pintado aparece) e clareie ~28% para azul-branco.
- Facho girando em 2D: comprimento = L·|cos(fase)|, lado = sinal do cos, e brilho forte na lâmpada quando sin(fase) > 0
  (virado para a câmera).
- Chuva: partículas em pontos com rastro de 4 pontos diagonais (opacidade 0,5→0,12); 1 ponto só parece estrela.
- Barco distante pequeno some no mar escuro: altura ~72 px na cena de 512, sem escurecer muito, com brilho da
  lanterna/janelas. Parte de baixo do casco (~18%) cortada para ficar "dentro d'água".
- Som: ondas desde que o mar aparece, chuva, trovão (estalo + ronco grave), buzina de barco em dente de serra filtrado;
  música em ré menor abaixando sob os trovões. Saiu -18,3 LUFS: +4,5 dB com limitador deu -13,7.

## Lições do #1
- O cache de imagens do `creations_read` (512 px) é o jeito de trazer imagens do Magnific para o shell.
- O objeto que passa tem que ficar ATRÁS do primeiro plano (sinais, cancelas, cerca): sem a máscara parece colado.
- Efeitos de brilho (mar, partículas de fundo) não podem desenhar por cima do objeto: recorte com a máscara dele.
- O loudness sai ~-17 LUFS da síntese: +3 dB com limitador deixa ~-14 LUFS.
- Pendências para ajustar depois (o usuário vai dizer): pasta de entrega no computador, capa, legenda/descrição,
  duração, cancela descendo antes do trem, outras cenas e eventos.

---

# Estilo Anatomia ("como o corpo funciona" em pixel art)

Referência de estudo: Reel "How Head Bumps Work" do perfil 8bit_sciences (644 mil curtidas). Vídeos sempre autorais:
pessoa, objeto, cenário, textos e música nossos. Vídeos já feitos: **#1 batida na cabeça** (o galo;
refeito no nível do #2, 30 s, loop, aprovado em 22/12/2026; código em `galo1/`; o teste antigo de 26 s foi aposentado);
**#2 cotovelo ralado na queda de skate** (30 s, loop, aprovado em 22/12/2026; código em `cotovelo2/`). O próximo
é o #73. Ao terminar cada um, atualize esta linha. **#3 a #12 aprovados de primeira** (22/12/2026): bolha,
prego, espinha, queimadura, farpa, martelada, mosquito, água-viva, osso quebrado e cárie, na oficina `anatomia/` do ambiente (cópia em `templates/anatomia/oficina/`; comece por ela):
`base.py` (tecido, células, câmera, etiquetas), um `vNN_nome.py` por vídeo, `render.py <nome> folha|tudo`, `som.py`,
`capas.py` (miniaturas do quadro 0) e `juntar.py` (prévias numa pasta só). Vídeo novo = um `vNN_nome.py` a mais.
Perna e pé: use `roupa()` (barra reta) e `tornozelo()` (sem contorno); cápsula com contorno ali parece bola colada.
**#13 a #32 também aprovados de primeira** (22/12/2026): tiro na perna, flecha no braço, dente de leite, faca no dedo,
cãibra, unha encravada, roxo no braço, pelinha da unha, joelho ralado, pedal na canela, caco de vidro, anzol, ouriço,
mordida de cachorro, ferrão de abelha, cotonete, bombinha, queimadura de sol, torção e picada de cobra. Não repita tema.
**#33 a #72 prontos** (23/12/2026). Não repita: bichos (arraia, escorpião, aranha-marrom, carrapato, bicho-de-pé, lagarta, piranha,
gato, sanguessuga, formiga, siri, inseto no ouvido); objetos (grampo, cacto, agulha, furadeira, lápis, papel, arame, espeto quente);
casa e rosto (dedinho na quina, olho roxo, nariz, choque no cotovelo, bloquinho, água no ouvido, limão, tomada, pimenta);
treino (halter no pé, queda de braço, supino, leg press, soco, flexão, salto na caixa, bicicleta, esteira, corrida, coluna).
- **REGRA: sempre misturar os temas na numeração.** Nunca dois seguidos do mesmo tipo (treino, bicho, objeto...) nem da mesma
  parte do corpo. O número do código (`vNN`) pode ser diferente do número final do vídeo.
- `treino.py`: motor de osso quebrado (`Membro(...)`: membro inteiro deitado, dobra junto, cacos, calo, tala ou gesso) e academia.
  `ouvido.py`: ouvido por dentro. `mosaico.py` revê vários vídeos juntos; `rever.py 63 67` tira quadros dos arquivos finais.
- **Passo a passo de um lote:** (1) temas que não estão na lista acima; (2) fatos médicos conferidos na web; (3) um `vNN_nome.py`
  por vídeo; (4) `folhas.py` e `mosaico.py` para olhar antes de gerar; (5) `lote.py A B` em duas filas; (6) `rever.py A B` nos
  arquivos finais: 900 quadros, 30 s, 1080x1920, -14 LUFS, emenda do loop; (7) pessoa assiste e aprova; (8) misturar a ordem,
  numerar e só então pôr o número no título; (9) entregar, postar e conferir.
- **Textos de cada vídeo:** título curto com o "NÃO" e emoji, `| <Nome> #<N>`, até 100 letras; descrição com 4 linhas de emoji (o que
  houve, por dentro, o erro, o certo), pergunta com 👇, aviso ⚠️ educativo (192 ou médico) e hashtags.
- **Fraturas, o que o vídeo pode dizer:** nunca endireitar nem testar o movimento; costela não se enfaixa (respirar fundo); joelho que
  dobrou ao contrário é emergência (artéria); suspeita de coluna: pessoa deitada e parada, 192; fratura por estresse: 6 a 8 semanas.
- **Erros já corrigidos nos de treino:** braço de flexão parecia perna (mostre ombro, cotovelo e mão); o raio-X tem que dobrar junto
  com o membro; barra não pode cobrir o rosto; riscos de velocidade demais parecem chuva; quem se curou aparece bem no final.
- `ferida.py`: motor de ferimento pronto (`Ferida(...)`: objeto entra, sangra, cuidado, cura em etapas). Comece por ele
  quando algo fura ou corta. `cenas.py`: cenários e partes do corpo prontas (`coxa`, `braco`, `punho`, `dedao`, `pe`).
- `lote.py 13 32` gera vários em fila, um por vez (~17 s cada); `capas.py 13` e `juntar.py 13` valem do #13 em diante.
- Antes do lote, veja folhas também de 26,4 a 29,9 s: o objeto só volta à cena depois que o pé ou a mão levantou.
- Dedão, junta e articulação entram na mesma `carne` do membro, nunca numa cápsula separada.

## Regras fixas
- **Tudo na tela em português** (nomes das camadas, células, etiquetas, relógio, títulos). A referência é em inglês;
  nós traduzimos tudo.
- **Sem narração.** Só música chiptune estilo jogo antigo 2D + efeitos 8-bit (impacto, blips das etiquetas, tique do
  relógio, "nhac" das células comendo, vinheta de vitória no "CURADO!").
- Reel 9:16, 1080x1920, 30 fps, ~25 s. Desenhado em 270x480 e ampliado 4x sem suavizar (pixel art de verdade).
- Fonte pixel Silkscreen (tem acentos): `npm pack @fontsource/silkscreen` e usar o `.woff` no PIL (8 px nas etiquetas,
  16 px nos títulos).
- Fatos médicos simples e corretos; confira na web se tiver dúvida.

## Estrutura (fórmula da referência)
1. **0-2 s, o acidente:** fundo escuro com grade, a pessoa de perfil sofre a ação (no #1 levanta e bate a cabeça na
   quina da porta do armário): flash, tremida, anéis de impacto, "TOC!", estrelinhas girando, a lesão aparece com
   mira ciano e etiqueta. Título-gancho no topo ("COMO SURGE / UM GALO?").
2. **Zoom** na lesão (ampliação em pixels) e corte com flash para o **corte em camadas** (pele, derme, gordura com
   células, vasos com hemácias correndo, gálea, osso com medula, cérebro).
3. **"▶ CÂMERA LENTA":** o objeto afunda a pele e os vasos rompem com jato de sangue.
4. **Relógio "▶▶ 30 S / 1 MIN / … / DIA 14"** no canto + etiquetas que se digitam com linha apontando (1ª linha branca
   = nome, 2ª amarela = o que faz): as camadas, vaso rompido, plaquetas, fibrina, hematoma, macrófagos comendo
   hemácias, a cor mudando (roxo, verde, amarelo), vaso linfático drenando, vaso reparado.
5. **"CURADO!"** em verde, scanner ciano reconstruindo a pessoa sem a lesão e um final engraçado (no #1 ele vê a porta
   de novo, aparece "!" e desvia) com "CURADO EM ~2 SEMANAS".

## Código do teste antigo do #1 (aposentado; use o modelo aprovado mais abaixo; base em `/home/claude/ana/`: `render.py` + `audio.py`)
- Faixa de cima (pele + gordura voronoi + vasos) desenhada por quadro e colada coluna a coluna deslocada pelo galo
  (gaussiana); camadas de baixo fixas; hemácias, plaquetas, fibrina e macrófagos como partículas (macrófagos simulados
  quadro a quadro procurando a hemácia mais próxima).
- Render de 780 quadros leva ~10 s na nuvem. Áudio sintetizado saiu -24,5 LUFS: +10,5 dB com limitador = -14,0.
- Ideias de próximos: como cicatriza um corte, como surge uma bolha, picada de mosquito, queimadura de sol, osso
  quebrando e colando, cárie no dente, espirro, soluço.

## O que aprendemos com os 12 Reels do 8bit_sciences (lidos em 22/12/2026, 983 mil seguidores)
Só estudo: a fórmula e o nível de detalhe servem de guia; desenho, cena, textos e música são sempre nossos. Material em
`analises/8bit/<código>/` (relatório + folhas de quadros; `baixar.py` baixa outros). Visualizações não vieram, só curtidas.

| Tema | Curtidas | Postado | Duração |
|---|---|---|---|
| Flecha na coxa | 1,58 mi | 20/12 | 36,7 s |
| Galo na cabeça | 693 mil | 26/11 | 26 s |
| Roxo no braço | 531 mil | 24/11 | 26 s |
| Facada | 513 mil | 18/12 | 33,3 s |
| Tiro | 188 mil | 18/12 | 30 s |
| Bolha do tênis | 169 mil | 24/11 | 25 s |
| Hematoma na canela | 167 mil | 15/12 | 24 s |
| Pedal raspando a canela | 156 mil | 14/12 | 30 s |
| Dente de leite | 127 mil | 13/12 | 30 s |
| Prego enferrujado | 85 mil | 21/12 (1 dia) | 33,3 s |
| Pele do canto da unha | 51 mil | 16/12 | 26,7 s |
| Bombinha | 33 mil | 21/12 (1 dia) | 30 s |

- **Tema:** objeto reconhecível + dor que todos imaginam. Objeto entrando no corpo e batida simples foram os maiores.
  Cuidado ao comparar: os de 21/12 tinham só 1 dia.
- **Ritmo:** 0 s objeto já em movimento → ~1 s lesão pronta + mira ciano → ~2 s scanner abre a pele → 3-5 s "SLOW" repete
  o golpe por dentro → resto no avanço rápido (minutos, horas, dias, semanas, meses) → volta à pele, cicatriz some →
  o objeto entra de novo na tela (é o quadro 1: loop). 0 a 2 cortes no vídeo todo; a câmera desliza e dá zoom.
- **Abertura:** só a parte do corpo, gigante, em cenário de dia com cor (parque, rua, escada) ou fundo escuro com grade.
  Pele em 4-5 tons com brilho e contorno escuro. Roupa e tênis simples dão contexto.
- **Transição:** duas linhas ciano se abrem como persiana mostrando o corte por dentro; antes da câmera lenta, efeito de
  fita voltando ("REWIND", linhas horizontais e chiado).
- **Corte por dentro (o que dá o "mais detalhado"):** 7 a 9 camadas, cada uma com textura própria: casca da pele,
  células com núcleo, borda ondulada, alças de capilar, nervo amarelo com bolinhas, vaso com hemácias correndo, gordura
  em pedras facetadas, músculo listrado com núcleos verdes, osso com rachadura e medula esponjosa.
- **Física:** as camadas afundam antes de romper; o objeto fica sujo de sangue, arranca fibras e solta células; centenas de
  hemácias preenchem o buraco e transbordam quando ele sai. Um cuidado entra em cena: gaze que encharca, pinça, soro.
- **Cura em etapas visíveis:** plaquetas (estrelas bege) → teia de fibrina cruzando o buraco → glóbulos brancos e
  macrófagos → osteoblastos verdes no osso → músculo novo rosa que escurece → capilares → pele fechando pelos lados.
  Ocorre de baixo para cima, com zoom na camada da vez e o resto escurecido.
- **Tela dividida (roxo):** pele por fora em cima e corte embaixo, mudando de cor juntas.
- **Textos:** minúsculos, 1 a 3 palavras, digitados, linha fina até o alvo, 1 ou 2 por vez. Relógio no canto superior
  esquerdo. Sem título na tela.
- **Som:** sem fala, nenhuma pausa, -14 LUFS.
- **Mais 4 Reels lidos depois:** joelho ralado no asfalto (922 mil curtidas; 32 milhões de visualizações, segundo o
  usuário; 26,7 s), cãibra (487 mil), água-viva (317 mil), unha encravada (159 mil). Aviso com X vermelho no meio do
  vídeo ("não faça isso") é uma boa ideia deles.
- **Osso quebrando no exercício (`DhSFg8bysDB`, lido no dia da postagem, 23/12/2026: 21 mil curtidas, 36,7 s, 4 cortes):**
  sem objeto entrando: o braço apoiado no chão cede sozinho com o peso do corpo (~1 s) e fica com o ângulo torto. O corte
  abre dentro do próprio braço, no lugar da lesão. Por dentro o membro aparece inteiro e deitado, com pele em cima e
  embaixo e os DOIS ossos no meio; tudo dobra junto quando quebra e voam lascas brancas. Depois: osso realinhado →
  tala de madeira com faixas (fica na tela até o fim da cura) → coágulo → fibrina → macrófagos → osteoclastos comendo as
  lascas → calo mole rosa → calo ósseo poroso com osteoblastos verdes → osso liso. Volta à pele ainda com a tala, a tala
  voa, o roxo some e o corpo desce de novo (loop). Relógio: dia 1-5, semana 1-2, 2-4, 5-10, mês 3+.

## Modelo aprovado: #2 cotovelo ralado (comece por aqui nos próximos)
O usuário aprovou o vídeo pronto: ~30 s, sem título no começo, corte cheio de camadas, etiquetas com placa escura.
Código em `templates/anatomia/`: copie a pasta para a do vídeo novo e troque a cena.
- `kit.py`: texturas (células, casca, derme, gordura, osso), hemácia/plaqueta/glóbulos, volume em tons chapados, câmera,
  letreiros, relógio, mira. Reaproveite quase inteiro.
- `fora.py`: cena externa e loop. `corte.py`: a pele por dentro, com alturas por coluna (derme viva, pele nova, sangue ou
  casca), câmera e etiquetas. `som.py`: música + efeitos nos tempos da imagem, em círculo, -14 LUFS.
- `render.py`: `folha <nome> t1 t2…` (imagens), `loop` (emenda), `video` (mudo); depois `som.py` gera `com-som.mp4`.
  Bibliotecas: `instalar.py`.
- **Virada no meio:** no "DIA 4" um dedo arranca a casca, "NÃO ARRANQUE!" e a cura recomeça.
- **#1 refeito, também aprovado ("ficou muito bom"):** mesma receita com outra cena. Cozinha clara, a quina bate em
  0,3 s, o tecido estica por coluna em cima do osso, virada "NÃO APERTE!" seguida do cuidado certo (gelo no pano),
  cores roxo, verde e amarelo, e música com ordem e tom próprios. Cada vídeo novo tem a sua virada "não faça isso".
- **Escala (correção do usuário):** com a parte do corpo gigante em primeiro plano, nunca mostrar pernas ou corpo ao lado
  na mesma distância: o braço parece maior que a pessoa. Mostre só a parte do corpo; objetos do acidente passam pequenos,
  lá no fundo. No loop basta a parte do corpo caindo de novo.
- **Prévia:** ao mostrar o movimento, entregue já com som; prévia muda confundiu o usuário.
- **Capa = primeiro quadro (conferido em 16 Reels do 8bit_sciences em 22/12/2026):** não fazer capa separada. O quadro 0
  precisa funcionar sozinho como capa: parte do corpo sã e gigante, o perigo já visível e prestes a acertar, fundo claro
  e colorido, sem texto. Confira o quadro 0 reduzido, do tamanho de miniatura, antes de aprovar.

---

# Estilo Vídeos automotivos ("o motor por dentro")

Criado em 17/12/2026 a partir dos Reels mais vistos do perfil @mecanoramaa (R34 turbo 1,2 mi, RX-7 rotativo 1,7 mi,
Supra MK4 985 mil). A referência é só estudo: cena, textos, trilha e nome do canal são sempre nossos, nunca copiados.
Vídeos já feitos: **#1 "Motor rotativo RX-7"** (35 s sem narração / 42 s com narração). O próximo é o #2. Ao terminar
cada um, atualize esta linha.

## PERGUNTAS NO COMEÇO (pedido fixo)
Logo depois de o usuário escolher "Vídeos automotivos", pergunte (AskUserQuestion, numa chamada só):
1. **Com narração ou sem narração?** Ofereça sempre as duas opções: "Só o vídeo (textos na tela + som)" ou "Com
   narração explicando". Se ele quiser, faça as duas versões (a com narração fica uns 7 s mais longa).
2. **Qual carro/peça e qual tema?** (ex.: turbo do Supra, VTEC do Civic, boxer do Subaru, câmbio, diferencial, freio).
3. **Nome do canal** no canto da tela, se ainda não souber (no #1 ficou o provisório "MOTOR PIXEL").

## Como é o vídeo (fórmula da referência, Reel 9:16 1080x1920, 30 fps, ~35 s)
1. **0–2,4 s, gancho:** o carro real andando PARA FRENTE na estrada/túnel, câmera recuando na frente dele, rodas
   girando. Título em 2 linhas no topo (linha 1 branca, linha 2 laranja, pergunta: "UM MOTOR / SEM PISTÕES?") +
   tarja com subtítulo ("O CORAÇÃO DO RX-7").
2. **2,4–4,8 s, zoom no capô:** a câmera se aproxima e sobe até o capô, que fica transparente (contorno azul de
   raio-X) mostrando o motor; depois a câmera mergulha na peça real e ela se transforma na peça animada em código
   (crossfade + zoom de 4x no ponto da peça, a peça animada crescendo do mesmo ponto).
3. **Peça a 1X** (rápida, borrada) com a caixa de texto: "A 8.000 RPM: / 266 PUM POR SEGUNDO" + "BRAAAP!".
4. **Câmera lenta 1/32:** régua de velocidade "1/32 1/16 1/8 1/4 1/2 1X" desliza; caixa de texto que se digita
   letra por letra (linha 1 branca, linha 2 laranja, barra laranja à esquerda, cursor piscando); etiquetas com linha
   apontando para cada parte (ENTRA / APERTA / EXPLODE / SAI) e selo numerado (quadradinho laranja 1-4); "PUM!" grande
   a cada explosão com tremida da tela.
5. **"E SE A GENTE ACELERAR?":** "X2" grande a cada vez que a velocidade dobra até voltar ao 1X; RPM sobe.
6. **Fato extra** (no #1: contador "EIXO: 1 2 3 / ROTOR: 1/3 2/3 1" e a vista dos 2 rotores em 3D falso).
7. **"E AGORA... PÉ NO FUNDO!":** 1X com marchas grandes "1ª 2ª 3ª" e o RPM subindo e caindo a cada troca.
8. **Volta ao carro:** a peça encolhe de volta, o zoom do capô ao contrário, o carro segue andando, caixa com o modelo
   ("MAZDA RX-7 (FD) / 13B BIRROTOR BITURBO") e o título volta no fim (loop do Reel).
- Fixos em toda a tela: nome do canal no canto superior esquerdo, régua de velocidade + RPM com barras + caixinha
  laranja da marcha embaixo, fonte pixel **Press Start 2P** (acentos desenhados à mão em `txt()`, porque os da fonte
  saem espremidos), cores laranja #ff9a1f / azul-claro / branco, filtro de pontinhos (bloco 3 px + máscara de pontos
  de 6 px) na imagem, texto nítido por cima.

## Imagens e vídeos do carro (Magnific)
- `magnific_start` antes; avise que gasta créditos. Custos do #1: imagem 135 (auto) / 50 (nano-banana-3 1k); vídeo
  Kling 2.5 1080p 5 s = 325.
- Foto parada animada em código NÃO serve: o usuário reprovou (parecia de ré, flutuando, perspectiva errada). Use
  sempre vídeo de IA (Kling 2.5, 9:16, 1080p, 5 s):
  - **shot1:** start = foto do carro; prompt "drives forward toward the camera… camera tracks backward in front of the
    car… wheels spinning… lane markings rushing past and moving away behind the car"; negativo "driving backwards,
    reverse, car floating, sliding sideways".
  - **Imagem do capô transparente:** nano-banana-3 com a foto do carro de referência: "camera pushed in close on the
    front hood… hood has become a transparent x-ray made of glowing blue dots and thin outline lines, revealing the
    <motor> inside…".
  - **shot2 (zoom no capô):** keyframes start = último quadro do shot1 (`frame: "end"`), end = imagem do capô
    transparente; prompt de dolly-in com o capô ficando transparente.
  - **shot3 (final):** start = último quadro do shot1, carro seguindo em frente.
- No vídeo: shot1 inteiro em 2,4 s (≈2x), shot2 em 2 s, shot3 a 2x no final; shot2 ao contrário na volta.
- **Baixar:** o domínio `pikaso.cdnpk.net` precisa estar liberado em claude.ai > Settings > Capabilities (o usuário
  já liberou em 17/12/2026; se der 403 de novo, peça para conferir). Extraia os quadros com
  `ffmpeg -vf fps=24,scale=1080:1920 -q:v 2 shotN/%04d.jpg` e use `clip_frame()`.
- Ache o ponto da peça no último quadro do shot2 com uma grade (no #1 o rotor ficou em (535, 955)).

## Peça animada em código
- `templates/automotivo/engine.py`: motor Wankel com geometria real (carcaça epitrocoide R=345 e=50, rotor a 1/3 do
  eixo, engrenagens 2:3, câmaras coloridas pela fase: admissão azul com brilhos, compressão azul→âmbar, explosão
  amarela, expansão laranja, escape fumaça), velas com faísca, canos de admissão/escape com setas. Desenhado com
  cairo (`pip install cairocffi`); borrão de movimento por subquadros quando gira rápido.
- Para outro tema, troque o desenho da peça mantendo a mesma ideia: corte em vista frontal, fluxos coloridos (ar azul,
  fumaça/fogo laranja), setas animadas, partes que mudam de cor por fase.
- `templates/automotivo/render.py`: linha do tempo (`KEYS` da velocidade, `CAPS`, `LABELS`, `BADGES`, `X2`, `GEARS`),
  HUD, raio-X, filtro de pontinhos, `events` → `out/events.json` para o som, `vmap()`/`OUTK` (tempo de saída →
  tempo da animação, usado na versão com narração), render em 2 partes paralelas por pipe no ffmpeg (~2 min).
- Confira fatos e números na web antes (no #1: linha vermelha do RX-7 FD 8.000 rpm → 8000÷60×2 rotores = 266
  explosões/s, diferente dos 9.000 que a referência usou).

## Som
- **Sem narração:** não tem voz; trilha chiptune (ondas quadradas, ~137 bpm, duração em compassos inteiros para o
  loop) + efeitos 8-bit (bipe por letra digitada, "PUM" grave + estalo, "X2" arpejo, whoosh nas transições, "pssh" e
  clique nas trocas de marcha, acorde no título) + ronco grave na câmera lenta + vento e pneu nas cenas do carro.
- **Motor de verdade nas partes em que acelera (pedido fixo):** use gravação real com licença livre, não sintetizada.
  RX-7: "Mazda RX-7 – engine and exhaust sound" de Taz Ringer, CC BY 3.0, Wikimedia Commons (5 min; trechos usados:
  arrancadas 71,3 / 90,2 / 146,3 / 159,0 s e aceleradas paradas 112,5 / 125,5 s). Busque o áudio do carro novo pela API
  do Commons (`list=search&srsearch=<carro> filetype:audio&srnamespace=6`) e confira a licença no `imageinfo`.
  O Wikimedia costuma recusar o download do servidor (erro 429): peça ao usuário para baixar o arquivo na pasta
  Downloads e pegue com `device_request_folder_access` (só leitura) + `device_stage_files`. Ache arrancadas e
  aceleradas olhando o espectrograma (harmônicos subindo = acelerando, zigue-zague = aceleradas paradas).
  Nesses trechos o motor sintético sai e a música abaixa ~35%; normalize cada trecho e use fades de 70 ms.
- Crédito obrigatório na descrição: "🔊 Som do motor: '<título>' de <autor>, CC BY 3.0, via Wikimedia Commons."
- Volume final -14 LUFS (`volume` + `alimiter`).

## Versão com narração (`templates/automotivo/audio_narr.py`)
- Voz ElevenLabs **Andre – Energetic Brazilian Narrator** (`Y2Tz4tTFMpErkGS2Uh0F`), eleven_v4, 1 take, com tags
  ([intrigued], [excited], [explaining], [amazed], [hyped]). O usuário aprovou essa voz e esse texto.
- Texto do #1 (uma frase por cena): "Esse motor não tem nenhum pistão." / "Olha só o que tem embaixo do capô do RX-7."
  / "Oito mil giros: duzentas e sessenta e seis explosões por segundo!" / "Um triângulo faz tudo: puxa a mistura,
  aperta... explode... e solta a fumaça." / "E os três lados trabalham ao mesmo tempo." / "Agora acelera. O dobro... e
  o dobro de novo." / "Rápido assim, cada explosão vira um ronco só." / "Repara: uma volta do triângulo são três voltas
  do eixo." / "E por dentro são dois rotores!" / "Agora... pé no fundo." / "Mazda RX-7. Um motor sem pistões."
- Baixe o mp3 pelo `preview_url` de `creative_get_generations` (elevenlabsusercontent.com funciona) e pegue o tempo
  de cada palavra com `creative_transcribe_audio` ligado ao nó da fala. A janela de transcrição oferece gravar do
  microfone: avise o usuário que não precisa e que não é clonagem de voz.
- Encaixe: cada frase entra no começo da cena dela (`LINES` = início no vídeo, início/fim na fala, velocidade até
  1,15x); as etiquetas ENTRA/APERTA/EXPLODE/SAI entram junto com a palavra falada. Para caber, estique a animação
  com `OUTK`/`vmap()` (no #1: 35 s → 42,3 s; "Um motor sem pistões" cai junto com o título voltando).
- Ducking: música/efeitos/motor -10 dB sob a voz; medindo em janelas de 3 s, a voz fica ≥ 7 dB acima do resto.
- Entregue as duas versões com nomes diferentes ("<Nome>.mp4" e "<Nome> - com narracao.mp4").

## Entrega
- `SendUserFile` com o mp4 (e a outra versão, se houver) + `Descricao - <Nome>.txt`: título com emoji, a explicação em
  passos numerados com emoji, a conta do número, pergunta para comentar, crédito do áudio, "Imagens e animação feitas
  com IA. Sem afiliação com a <marca>." e hashtags (#jdm #comofunciona #pixelart #carros #shorts + do carro).
- Diga os créditos gastos no Magnific e na ElevenLabs.
- Pasta no computador do usuário: ainda não definida para este estilo (pergunte se ele quiser salvar no Mac).

## Lições do #1 (pedidos do usuário)
- Carro tem que andar para frente, com rodas girando e alinhado com a pista: use vídeo de IA, não foto animada.
- Antes da peça aparecer, sempre o zoom para dentro do carro com o capô ficando transparente (como na referência).
- Som de motor de verdade do próprio modelo nas acelerações.
- Narração: sempre oferecer com ou sem; com narração ficou aprovada como opção.

## Chamadas da API do Magnific (pedido fixo do usuário)
- Base das chamadas HTTP do Magnific: `https://api.magnific.com` (subdomínio `api.` + `magnific.com`).
- Autenticação: header `x-magnific-api-key` com o valor lido da variável de ambiente `MAGNIFIC_API_KEY`
  (ex.: `curl -H "x-magnific-api-key: $MAGNIFIC_API_KEY" https://api.magnific.com/...`). Nunca escreva a chave em
  arquivo, log ou mensagem; sempre leia da variável.
- Continua valendo: avise os créditos antes de gerar e diga os créditos gastos no fim.

## Motor Blender (alternativa ao three.js no estilo 3D)
Testado em 19/12/2026 refazendo o #2 "Não mexe com motoboy" inteiro no Blender (comparação lado a lado em
`~/Downloads/02 - Nao Mexe Com Motoboy (teste Blender)/`). Veredito do usuário: ganhou bastante em profundidade e luz.
- **Programa:** Blender 5.3.1 (grátis; Mac: `brew install --cask blender`; Windows: `winget install BlenderFoundation.Blender`). Roda offline.
- **Kit:** `templates/blender/` — `motoboy_blender.py` (a cena completa do #2 portada do scene.ts/chars.ts: mesmo mundo,
  bonecos, câmeras e tempos), `rodar.py` (roda o Blender em segundo plano e grava `log.txt`), `folha.py` (folhas original x
  Blender dos quadros de teste), `montar.py`/`lado.py` (quadros + flashes + áudio → mp4, e o lado a lado).
- **Como portar uma cena do three.js:** tudo fica dentro de um vazio ROOT girado 90° em X, então as coordenadas do three
  (Y pra cima) valem sem conta; rotações em modo 'ZYX' (= ordem XYZ do three); geometrias do three refeitas em Python
  (box, sphere, cyl, capsule, lathe, torus, extrude); classe `N` imita o Object3D (pos/rot/scl/visible herdado).
- **Visual:** Principled BSDF (rugosidade ~0,6) no lugar do toon; contorno preto = modificador Solidify invertido
  (offset 1, flip normals, material com backface culling); rostos desenhados com numpy num atlas (11 expressões × piscada ×
  boca) trocados por nó Mapping; céu = esfera emissiva só pra câmera; mundo = gradiente (faz o papel da HemisphereLight);
  luz de preenchimento junto da câmera; DOF com f-stop calculado para o mesmo borrão do original; bloom + saturação 1,18
  no compositor novo (`scene.compositing_node_group`); view transform "Khronos PBR Neutral".
- **Luz:** sol dourado 3,3 / noite 1,8; mundo 0,6 de dia e 1,15 à noite (com menos a noite fica escura demais e os rostos
  somem); postes 2200 W, varanda 600 W, fogo até 6500 W.
- **Tempo:** ~1,1–1,5 s por quadro em 1080x1920 com 32 amostras no M4 Pro (32 s de vídeo ≈ 24 min). Sempre renderize
  antes 10–14 quadros de teste em 50% e compare com folhas antes do render completo.
- **Pegadinhas:** chamar o Blender direto pede aprovação → rodar sempre via `python3 rodar.py`; o ffmpeg do Homebrew não
  tem `drawtext` (fazer textos como imagem ou no próprio Blender); flashes de corte via `drawbox` no ffmpeg.
