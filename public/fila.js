// ---------- ⏳ fila do chat: mensagens mandadas enquanto a Claudete ainda trabalha nele (usa o app.js; quem manda é o fila.mjs) ----------
// Só aparece acima da caixa de escrever, no chat em que a mensagem foi mandada, e some quando ela sai.
const FILA = (() => {
  const box = $('#filaAqui'); let lista = [], relogio = null;
  const pedir = async (t, acao) => { if (acao === 'tirar') lista = lista.filter((x) => x.id !== t.id); await api(`/api/fila/${t.id}/${acao}`, { method: 'POST' }).catch(() => {}); await ver(); };
  function desenhar() {
    box.replaceChildren(...lista.filter((t) => t.conv === atual?.id).map((t) => {
      const d = el('span', 'anexo', t.retomar ? (t.parada ? '📡 Um trabalho parou no meio. Continuar?' : '📡 Continuo quando a internet voltar') : `${t.parada ? '⚠️ Não foi enviada:' : '⏳'} ${esc(t.titulo.slice(0, 70))}`), bt = (s, dica, acao) => { const b = el('button', '', s); b.title = dica; b.onclick = () => pedir(t, acao); d.append(b); };
      if (t.parada) bt('↑', t.retomar ? 'Continuar' : 'Enviar agora', 'agora'); bt('✕', t.retomar ? 'Não continuar' : 'Tirar da fila', 'tirar'); return d;
    }));
  }
  async function ver() {
    clearTimeout(relogio);
    try {
      const j = await api('/api/fila'); if (!Array.isArray(j.fila)) throw 0; const antes = lista; lista = j.fila; desenhar();
      for (const conv of new Set(antes.filter((t) => !lista.some((x) => x.id === t.id)).map((t) => t.conv))) { // saiu da fila: começou
        if ($('#statusVoz').textContent.startsWith('⏳ Está na fila')) status('');
        if (atual?.id === conv) { carregarLista(); if (!enviando && !noPapo) abrir(conv); } else { mandadas.set(conv, Date.now()); carregarLista(); } // em outro chat: a lista avisa quando terminar
      }
    } catch {}
    relogio = setTimeout(ver, lista.some((t) => !t.parada) ? 2500 : 30000);
  }
  async function criar(texto, conv) {
    const r = await api('/api/fila', { method: 'POST', body: { conv, texto, modo: $('#modo').value, modelo: $('#modelo').value } }).catch(() => ({ erro: 'sem ligação com o computador' }));
    if (!r.erro) await ver(); return r;
  }
  addEventListener('claudete:resposta', ver); // a internet pode ter caído no meio desta resposta
  addEventListener('claudete:chat', desenhar); // trocou de chat: a fila mostrada é a dele
  document.addEventListener('visibilitychange', () => { if (!document.hidden) ver(); });
  setTimeout(ver, 300);
  return { criar };
})();
