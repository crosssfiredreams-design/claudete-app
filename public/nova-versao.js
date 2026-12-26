// ---------- ✨ A tela se atualiza sozinha quando a Claudete muda (usa $, el, enviando, atual do app.js) ----------
// O ícone no celular não tem ⌘R. Aqui a página pergunta de vez em quando se a tela mudou; se ninguém está usando, recarrega sozinha,
// na mesma conversa. Se estiver no meio de algo, só mostra um botão. O texto que estava sendo escrito não se perde.
(() => {
  const RASCUNHO = 'rascunhoAoAtualizar', A_CADA = window.__versaoRapida || 20000, CONFIRMA = window.__versaoRapida || 5000;
  let minha = null, vista = null, mexeu = Date.now(), pilula = null, indo = false, relogio = null;
  const campo = $('#entrada');
  try { const r = JSON.parse(sessionStorage.getItem(RASCUNHO)); sessionStorage.removeItem(RASCUNHO); if (r && !campo.value) { campo.value = r; campo.dispatchEvent(new Event('input')); } } catch {}

  const perguntar = async () => { const r = await fetch('/api/vivo', { cache: 'no-store', signal: AbortSignal.timeout(6000) }); if (!r.ok) throw new Error(); return r.json(); };
  async function recarregar() {
    if (indo) return; indo = true; if (pilula) pilula.textContent = 'Atualizando…';
    for (let i = 0; i < 20; i++) { // a Claudete pode estar religando: só recarrega quando ela responde, para não cair numa página de erro
      try { await perguntar(); try { if (campo.value) sessionStorage.setItem(RASCUNHO, JSON.stringify(campo.value)); } catch {} return location.reload(); } catch { await new Promise((r) => setTimeout(r, 1000)); }
    }
    indo = false; if (pilula) pilula.textContent = '⚠️ O computador não respondeu. Tocar para tentar de novo';
  }
  const naMao = () => enviando || acompanhando || ouvindo || modoConversa || noPapo || falaAtual || anexos.length || !$('#papo').hidden || [...document.querySelectorAll('.painel')].some((p) => !p.hidden);
  function avisar() {
    if (pilula) return;
    pilula = el('button', 'novaVersao'); pilula.textContent = '✨ Tela nova. Tocar para atualizar'; pilula.onclick = recarregar;
    document.querySelector('main > header').after(pilula);
  }
  async function ver() {
    clearTimeout(relogio); let prazo = A_CADA;
    if (!document.hidden && !indo) try {
      const j = await perguntar();
      if (!minha) minha = j.tela;
      else if (j.tela === minha) vista = null;
      else if (j.ocupado) vista = null; // tem conversa rodando: pode ser um ajuste pela metade
      else if (vista !== j.tela) { vista = j.tela; prazo = CONFIRMA; } // confere de novo: a Claudete pode estar religando
      else if (!naMao() && !campo.value.trim() && Date.now() - mexeu > 15000) return recarregar();
      else avisar();
    } catch {} // sem ligação agora: tenta depois
    relogio = setTimeout(ver, prazo);
  }
  for (const t of ['pointerdown', 'keydown', 'wheel', 'touchmove']) addEventListener(t, () => (mexeu = Date.now()), { passive: true, capture: true });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { mexeu = 0; ver(); } }); // voltou para a Claudete: já pode trocar
  $('#atualizarTela').onclick = (e) => { e.currentTarget.textContent = '🔄 Atualizando…'; recarregar(); };
  ver();
})();
