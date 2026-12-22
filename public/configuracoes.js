// ---------- ⚙️ Configurações: ajustes da Claudete (usa $, el, pref e guardar do app.js, TEMA do tema.js, AVISO do aviso.js e o visual dos painéis) ----------
// Para criar outro grupo (fundo…), acrescente um item em GRUPOS. A abertura animada NÃO tem opção de desligar (pedido do dono).
(() => {
  const TEMAS = [
    { id: 'claro', nome: 'Claro', info: 'Fundo branco' },
    { id: 'escuro', nome: 'Escuro', info: 'Fundo preto' },
    { id: 'auto', nome: 'Automático', info: 'Igual ao computador' },
  ];
  function grupoTema() {
    const g = el('div', 'temas'); g.setAttribute('role', 'radiogroup'); g.setAttribute('aria-label', 'Tema');
    for (const t of TEMAS) {
      const b = el('button', 'tema', `<span class="amostra ${t.id}"><i></i><i></i><i></i></span><b>${t.nome}</b><small>${t.info}</small>`);
      b.dataset.id = t.id; b.setAttribute('role', 'radio');
      b.onclick = () => { TEMA.definir(t.id); marcar(); };
      g.append(b);
    }
    const marcar = () => g.querySelectorAll('.tema').forEach((b) => b.setAttribute('aria-checked', b.dataset.id === TEMA.escolha));
    marcar();
    return g;
  }

  // linha com nome, explicação e o controle à direita
  function linha(id, nome, info, controle) {
    const l = el('div', 'ajuste', `<div><b>${nome}</b><small>${info}</small></div>`); l.dataset.ajuste = id;
    l.append(controle); return l;
  }
  // botões lado a lado: escolhe um. itens = [[id, nome, falta], …]; falta = por que não dá para escolher agora
  function escolher(id, nome, info, itens, valor, mudar) {
    const g = el('div', 'escolha'); g.setAttribute('role', 'radiogroup'); g.setAttribute('aria-label', nome);
    const marcar = () => g.querySelectorAll('button').forEach((b) => b.setAttribute('aria-checked', b.dataset.id === valor()));
    for (const [i, n, falta] of itens) {
      const b = el('button', '', n); b.dataset.id = i; if (falta) { b.disabled = true; b.title = falta; } b.setAttribute('role', 'radio');
      b.onclick = () => { mudar(i); marcar(); };
      g.append(b);
    }
    marcar();
    return linha(id, nome, info, g);
  }
  function ligaDesliga(id, nome, info, valor, mudar) {
    const b = el('button', 'liga', '<i></i>'); b.setAttribute('role', 'switch'); b.setAttribute('aria-label', nome);
    const marcar = () => b.setAttribute('aria-checked', !!valor());
    b.onclick = () => { mudar(!valor()); marcar(); };
    marcar();
    return linha(id, nome, info, b);
  }
  const salvar = (k, v) => { pref[k] = v; guardar(); };
  const juntar = (...ls) => { const d = el('div', 'ajustes'); d.append(...ls); return d; };

  function grupoAjuda() {
    const b = el('button', 'chip on', '📋 Copiar relatório');
    b.onclick = async () => {
      b.disabled = true; b.textContent = '⏳ Juntando…'; let certo = false, texto = '';
      try {
        texto = (await api('/api/relatorio')).texto;
        try { await navigator.clipboard.writeText(texto); certo = true; } catch { // o Safari pode recusar depois da espera
          const a = el('textarea'); a.value = texto; document.body.append(a); a.select(); certo = document.execCommand('copy'); a.remove();
        }
      } catch {}
      b.disabled = false; b.textContent = certo ? '✅ Copiado! Agora cole na conversa' : texto ? '📋 Clique de novo para copiar' : '⚠️ Não consegui. Tente de novo';
      setTimeout(() => (b.textContent = '📋 Copiar relatório'), 5000);
    };
    return juntar(linha('relatorio', 'Relatório de problema', 'Copia as informações que ajudam a achar o defeito. Não leva chaves, conversas nem e-mail', b));
  }

  const GRUPOS = [
    { id: 'tema', icone: '🎨', nome: 'Tema', titulo: 'Tema', info: 'As cores da Claudete', montar: grupoTema },
    { id: 'letra', icone: '🔠', nome: 'Letra', titulo: 'Letra', info: 'O tamanho do texto das conversas', montar: () => juntar(
      escolher('letra', 'Tamanho da letra', 'Muda na hora, é só escolher', [['pequena', 'Pequena'], ['normal', 'Normal'], ['grande', 'Grande']], () => TEMA.letra, TEMA.definirLetra)) },
    { id: 'aviso', icone: '🔔', nome: 'Aviso', titulo: 'Aviso quando terminar', info: 'Quando a resposta demora ou você está em outra janela', montar: () => juntar(
      escolher('som', 'Som', 'Clique para ouvir', [['sino', 'Sino'], ['bolhas', 'Bolhas'], ['suave', 'Suave'], ['nenhum', 'Nenhum']], () => AVISO.som, (v) => { salvar('avisoSom', v); AVISO.tocar(v); }),
      ligaDesliga('fala', 'Falar “Terminei!”', 'Avisa falando, além do som', () => pref.avisoFala, (v) => { salvar('avisoFala', v); if (v) AVISO.dizer(); }),
      escolher('vozAviso', 'Voz', info.elevenlabs ? 'Se o ElevenLabs falhar, a voz grátis entra sozinha' : 'Voz grátis. Para usar o ElevenLabs, conecte em 🔑 APIs',
        [['eleven', 'ElevenLabs', !info.elevenlabs && 'Conecte o ElevenLabs em 🔑 APIs'], ...(info.vozLocal ? [['local', 'Offline']] : []), ['mac', 'Computador']], () => AVISO.voz, (v) => { salvar('avisoVoz', v); AVISO.dizer(); })) },
    { id: 'ditado', icone: '🎤', nome: 'Ditado', titulo: 'Ditado', info: 'Quando você fala em vez de digitar', montar: () => juntar(
      escolher('pausa', 'Pausa que vira vírgula', 'Curta coloca mais vírgulas, longa coloca menos', [['curta', 'Curta'], ['media', 'Média'], ['longa', 'Longa']], () => pref.pausaVirgula || 'media', (v) => salvar('pausaVirgula', v)),
      ligaDesliga('correcao', 'Corrigir ao enviar', 'Arruma acentos e palavras do que você falou (uns 2 segundos)', () => !pref.semCorrecao, (v) => salvar('semCorrecao', !v))) },
    { id: 'offline', icone: '📴', nome: 'Sem internet', titulo: 'Sem internet', info: 'Ferramentas para continuar usando a Claudete quando a internet cair', montar: () => OFFLINE.painel() },
    { id: 'ajuda', icone: '🩺', nome: 'Ajuda', titulo: 'Ajuda', info: 'Quando alguma coisa não funcionar', montar: grupoAjuda },
  ];

  const p = el('div', 'painel configTela'); p.hidden = true;
  p.innerHTML = `<div class="caixaPainel"><header><h2>⚙️ Configurações</h2><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div class="configCorpo"><nav class="configAbas" role="tablist" aria-label="Configurações"></nav><section class="configConteudo" role="tabpanel"></section></div></div>`;
  document.body.append(p);
  const fechar = () => (p.hidden = true);
  p.querySelector('.fecharPainel').onclick = fechar;
  p.onclick = (e) => { if (e.target === p) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });

  // nomes pequenos à esquerda; o grupo escolhido abre grande à direita
  const abas = p.querySelector('.configAbas'), conteudo = p.querySelector('.configConteudo');
  let aberta = GRUPOS[0].id; // reabrir volta para a última aba usada
  function mostrar(id) {
    aberta = id; const g = GRUPOS.find((x) => x.id === id);
    abas.querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', x.dataset.aba === id));
    conteudo.replaceChildren(el('h3', '', g.titulo), el('p', '', g.info), g.montar()); conteudo.scrollTop = 0;
  }
  for (const g of GRUPOS) {
    const x = el('button', '', `<span>${g.icone}</span>${g.nome}`); x.dataset.aba = g.id; x.setAttribute('role', 'tab');
    x.onclick = () => mostrar(g.id); abas.append(x);
  }

  addEventListener('claudete:ferramentas', () => { if (!p.hidden) mostrar(aberta); }); // conectou ou tirou uma chave

  const b = el('button', '', '⚙️ Configurações'); b.id = 'abrirConfig'; b.title = 'Ajustes da Claudete: tema, letra, aviso, ditado e uso sem internet';
  document.querySelector('.atalhos').append(b); // sempre o último da lateral
  const abrir = (id = aberta) => { mostrar(id); p.hidden = false; };
  b.onclick = () => abrir();
  addEventListener('claudete:abrirConfig', (e) => abrir(e.detail));
})();
