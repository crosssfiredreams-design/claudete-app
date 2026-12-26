// Traduz para português as mensagens de erro que chegam em inglês
// (do Safari, do Claude Code, da internet). O usuário não lê inglês.
(() => {
  const regras = [
    [/object can ?not be found|load failed|failed to fetch|networkerror|network connection was lost|the network connection/i,
      'A conexão com a Claudete caiu. O trabalho continua no computador; a conversa se atualiza sozinha.'],
    [/usage limit|rate.?limit|429|limit reached|out of extra usage/i,
      'Limite de uso da assinatura atingido. Espere o limite renovar (veja a aba 📊 Uso) e tente de novo.'],
    [/overloaded|529/i, 'Os servidores do Claude estão sobrecarregados agora. Tente de novo em alguns minutos.'],
    [/prompt is too long|context.*(length|window)|too many tokens/i,
      'A conversa ficou grande demais. Abra uma conversa nova para continuar.'],
    [/credit balance|insufficient.*credit|billing/i, 'Sem créditos na conta. Confira a assinatura ou os créditos.'],
    [/invalid api key|authentication|unauthori[sz]ed|401|not logged in|please run \/login|oauth token/i,
      'O login do Claude expirou. Abra 🔐 Login na barra da esquerda e entre de novo.'],
    [/timed? ?out|timeout|ETIMEDOUT/i, 'Demorou demais para responder (tempo esgotado). Tente de novo.'],
    [/ECONNREFUSED|ECONNRESET|ENOTFOUND|EAI_AGAIN|connection error|socket hang up|fetch failed/i,
      'Sem conexão com a internet ou com o serviço. Confira a internet e tente de novo.'],
    [/aborted|abort/i, 'Interrompido.'],
    [/not ?found|404/i, 'Não encontrado.'],
    [/permission denied|EACCES|EPERM|not permitted/i, 'Sem permissão para acessar isso no computador.'],
    [/no such file|ENOENT/i, 'Arquivo não encontrado.'],
    [/internal server error|500|api error/i, 'Erro no servidor do Claude. Tente de novo.'],
    [/NotAllowedError|request is not allowed by the user agent|play\(\) failed|user didn't interact/i, 'O navegador bloqueou o som. Clique na página e tente de novo.'],
  ];
  // parece inglês? (palavras comuns em inglês e nenhuma acentuação/palavra típica do português)
  const pareceIngles = (s) => /[a-z]{3,}/i.test(s)
    && !/[áéíóúãõçâêôà]|\b(não|erro|está|conexão|arquivo|de|do|da|para|com|sem|um|uma|os|as|que)\b|\w(ado|ido|ada|ida)\b/i.test(s);

  window.ptErro = function ptErro(msg) {
    const s = String(msg ?? '').trim();
    if (!s || !pareceIngles(s)) return s;
    for (const [re, pt] of regras) if (re.test(s)) return pt;
    return 'Deu um erro (a mensagem original veio em inglês: "' + s.slice(0, 160) + '").';
  };
})();
