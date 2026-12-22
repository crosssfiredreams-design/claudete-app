// ---------- 📴 Ferramentas para usar sem internet (usa $, el, esc e verFerramentas do app.js; quem baixa é o offline.mjs) ----------
// Aparece em 3 lugares: na tela da primeira vez (pasta.js), em ⚙️ Configurações (painel) e numa barrinha na lateral enquanto baixa.
const OFFLINE = (() => {
  const EXPLICA = 'Com elas, a Claudete continua funcionando quando a internet cair: conversa, fala, escuta e lê imagens.';
  const gb = (b) => (b / 1e9).toFixed(1).replace('.', ',') + ' GB';
  const barra = $('#offlineBarra');
  let s = null, relogio = null, tela = null, pedindo = '';
  const pct = () => Math.min(99, Math.floor((s.feito / s.total) * 100));

  async function ver() {
    clearTimeout(relogio);
    const antes = s;
    try { const r = await fetch('/api/offline', { cache: 'no-store' }); if (r.ok) s = await r.json(); } catch {}
    if (s) { desenhar(); if (antes && (antes.pronto !== s.pronto || antes.baixando !== s.baixando)) verFerramentas().catch(() => {}); } // a voz e o modelo novos entram na hora
    if (s?.baixando) relogio = setTimeout(ver, 1500);
    return s;
  }
  async function pedir(acao) {
    pedindo = acao; desenhar();
    try { await fetch('/api/offline/' + acao, { method: 'POST' }); if (acao === 'pausar') await new Promise((r) => setTimeout(r, 600)); } catch {}
    pedindo = ''; await ver();
  }
  function botao(texto, acao, forte, pergunta) {
    const b = el('button', 'chip' + (forte ? ' on' : ''), texto); b.disabled = !!pedindo; b.dataset.acao = acao;
    b.onclick = () => { if (!pergunta || confirm(pergunta)) pedir(acao); };
    return b;
  }
  const medidor = () => `<div class="barraUso"><i style="width:${pct()}%;background:var(--laranja)"></i></div>`;

  function desenhar() {
    barra.hidden = !(s.baixando || s.erro);
    barra.innerHTML = s.erro ? '⚠️ As ferramentas sem internet não foram baixadas. Clique para ver.' : `<span>📴 ${esc(s.texto)}</span><b>${pct()}%</b>${medidor()}`;
    if (!tela?.isConnected) return;
    const apagar = (t) => botao(t, 'apagar', false, 'Apagar as ferramentas offline? Suas conversas e arquivos não são apagados. Dá para baixar de novo depois.');
    const partes = [];
    if (!s.suporta) partes.push(el('p', '', 'Ainda não existe para este tipo de computador.'));
    else if (s.pronto) partes.push(el('p', '', '<b>✅ Tudo pronto.</b> Se a internet cair, a Claudete continua sozinha.'), apagar('🗑️ Apagar e liberar espaço'));
    else if (s.baixando) partes.push(el('p', '', `<b>${esc(s.texto)}</b><br>${gb(s.feito)} de ${gb(s.total)}. Pode continuar usando a Claudete.`), el('div', '', medidor()), botao('⏸ Pausar', 'pausar'));
    else if (s.jaTem && !s.parcial) partes.push(el('p', '', '<b>✅ Este computador já tem as ferramentas.</b> Não precisa baixar nada.'));
    else {
      partes.push(el('p', '', EXPLICA));
      if (s.erro) partes.push(el('p', '', '⚠️ ' + esc(s.erro)));
      if (s.parcial) partes.push(el('p', '', `O download parou no meio. Faltam até ${gb(s.falta)}.`), botao('▶️ Continuar', 'baixar', true), apagar('🗑️ Apagar o que baixou'));
      else partes.push(botao(`⬇️ Baixar agora (${gb(s.total)})`, 'baixar', true));
    }
    tela.replaceChildren(...partes);
  }
  barra.onclick = () => dispatchEvent(new CustomEvent('claudete:abrirConfig', { detail: 'offline' }));
  ver();
  return { EXPLICA, gb, ver, painel() { tela = el('div', 'offlinePainel', 'Conferindo…'); setTimeout(ver); return tela; } };
})();
