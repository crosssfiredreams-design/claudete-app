# Manual de login da Claudete (o cérebro offline lê este arquivo)

A Claudete tem DOIS logins do Claude, ambos da mesma assinatura (sem cobrança extra):

1. **Login normal (principal):** o login da conta feito no computador (pelo navegador). É sempre o primeiro a ser usado.
2. **Login reserva (token de 1 ano):** um código que começa com `sk-ant-oat01-`, guardado no cofre do sistema (Mac: Keychain; Windows: arquivo trancado pelo próprio Windows).
   Só entra quando o login normal falha. Vale cerca de 1 ano, e para de valer na hora se for cancelado (revogado) na conta.

## O jeito mais fácil: aba 🔐 Login da Claudete
Na barra da esquerda tem o botão **🔐 Login** (o cadeado; o 🔑 APIs é outra coisa). Lá aparece se cada login está funcionando, e tem botões que fazem tudo:
- **"Entrar de novo (login normal)"**: abre o Terminal já com o Claude aberto e pede o login.
- **"✨ Gerar e salvar sozinho"** (o mais fácil): abre o navegador, você só clica em **Authorize**, e a Claudete pega o código, testa e salva sozinha. **No Windows** falta um passo: na janela preta, selecione o código com o mouse e aperte Ctrl+C. O token antigo só é trocado se o novo funcionar.
- **"Gerar token novo (manual)"**: abre o Terminal com o comando que cria o token reserva (aí precisa copiar e colar o código).
- **Campo "Colar o token reserva"** + botão **Salvar e testar**: guarda o token no cofre e confere se funciona.

## Passo a passo — LOGIN NORMAL caiu
Sinais: "Invalid API key", "Please run /login", "Not logged in", "OAuth token has expired", "401", "authentication_error".
1. Abra o **Terminal** (Mac: aperte ⌘ + espaço, digite **Terminal** e aperte Enter · Windows: abra o menu Iniciar, digite **PowerShell** e aperte Enter).
2. Digite este comando e aperte Enter:
   `claude`
3. Quando o Claude abrir, digite e aperte Enter:
   `/login`
4. Escolha a opção da **assinatura** (em inglês: "Claude account with subscription"). NÃO escolha "Anthropic Console" (essa cobra por uso).
5. O navegador abre: entre na conta e clique em **Authorize** (Autorizar).
6. Volte pro Terminal. Quando aparecer "Login successful", digite `/exit` e aperte Enter.
7. Volte pra Claudete e mande uma mensagem pra testar.

## Passo a passo — gerar TOKEN RESERVA novo (vencido ou cancelado)
Sinais: na aba 🔐 Login o reserva aparece "não funciona", ou o aviso "o login reserva também não funcionou".
1. Abra o **Terminal** (no Windows: **PowerShell**).
2. Digite e aperte Enter:
   `claude setup-token`
3. O navegador abre: entre na conta e clique em **Authorize**.
4. O Terminal mostra um código longo que começa com `sk-ant-oat01-`. Selecione e copie (Mac: ⌘ + C · Windows: Ctrl + C).
5. Na Claudete, abra **🔐 Login**, cole no campo **"Colar o token reserva"** e clique em **Salvar e testar**.
   (Só no Mac, se preferir pelo Terminal: `security add-generic-password -U -a claudete -s claudete-windows-claude-token -w COLE_O_TOKEN_AQUI`)
6. NUNCA mande esse código em chat, print ou e-mail: quem tiver ele usa a sua conta.

## Outros problemas que parecem login mas NÃO são
- "usage limit" / "limit reached" / "rate limit": acabou o limite de 5 horas ou da semana. Os dois logins são da MESMA conta, então o reserva não ajuda: é esperar renovar (veja a aba 📊 Uso).
- "529" / "overloaded" / "503": o Claude está sobrecarregado ou fora do ar. Esperar uns minutos.
- "ENOTFOUND" / "network" / "fetch failed": sem internet. Conferir o Wi-Fi.
- "command not found: claude": o Claude Code sumiu do computador. Mac, no Terminal: `curl -fsSL https://claude.ai/install.sh | bash` · Windows, no PowerShell: `irm https://claude.ai/install.ps1 | iex` — e depois fechar e abrir o Terminal.
- "Ollama não está rodando" (o cérebro offline): baixe as ferramentas em ⚙️ Configurações → Sem internet. Quem já tem o programa Ollama no computador só precisa abrir ele.
