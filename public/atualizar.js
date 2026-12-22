// ---------- 🔄 Atualizações (usa $, el, esc, api do app.js e o visual dos painéis) ----------
// Mestre (este Mac): 📤 Enviar atualização. Cliente (app instalado): 🔄 Procurar / Atualizar / ↩️ Voltar.
(() => {
  const p = el('div', 'painel'); p.hidden = true;
  p.innerHTML = `<div class="caixaPainel"><header><h2>🔄 Atualizações da Claudete</h2>
    <button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div id="atuCorpo" class="listaSkills">Conferindo…</div></div>`;
  document.body.append(p);
  const fechar = () => (p.hidden = true);
  p.querySelector('.fecharPainel').onclick = fechar;
  p.onclick = (e) => { if (e.target === p) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });

  const post = async (url, corpo) => {
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo || {}) });
    const j = await r.json().catch(() => ({})); return { ok: r.ok, ...j };
  };
  const listaNovidades = (itens) => itens.map((h) => `<div class="atuVersao"><b>Versão ${esc(h.versao)}</b> <small>${esc(h.data || '')}</small>
    <ul>${(h.novidades || []).map((n) => `<li>${esc(n)}</li>`).join('')}</ul></div>`).join('');

  // depois de atualizar/voltar o servidor reinicia: espera ele voltar e recarrega a página
  async function esperarVoltar(saida) {
    saida.textContent = '⏳ Reiniciando a Claudete…';
    await new Promise((r) => setTimeout(r, 2500));
    for (let i = 0; i < 60; i++) {
      try { const r = await fetch('/api/info', { cache: 'no-store' }); if (r.ok) { saida.textContent = '✅ Pronto! Recarregando…'; return setTimeout(() => location.reload(), 800); } } catch {}
      await new Promise((r) => setTimeout(r, 1000));
    }
    saida.textContent = '⚠️ A Claudete está demorando pra voltar. Feche e abra de novo.';
  }

  async function carregar() {
    const box = $('#atuCorpo'); box.textContent = 'Conferindo…';
    let j; try { j = await api('/api/atualizar'); } catch { box.textContent = '⚠️ Não consegui ler a versão.'; return; }
    box.innerHTML = '';
    if (j.desfeita) {
      const d = el('div', 'skill');
      d.innerHTML = `<div class="topo"><b>↩️ Voltei sozinha para a versão ${esc(j.desfeita.voltouPara || '')}</b></div>
        <p class="desc" style="-webkit-line-clamp:unset">A versão <b>${esc(j.desfeita.versaoRuim || '')}</b> não ligou direito (${esc(j.desfeita.motivo || '')}), então voltei para a que funcionava. Nada foi perdido.</p>
        <div class="acoesLogin"><button class="chip">Entendi</button></div>`;
      d.querySelector('button').onclick = async () => { await post('/api/atualizar/ok'); carregar(); };
      box.append(d);
    }
    const topo = el('div', 'skill');
    topo.innerHTML = `<div class="topo"><b>📦 Versão ${esc(j.versao)}</b><span class="info">${j.papel === 'mestre' ? 'este Mac é o MESTRE (onde a Claudete é feita)' : 'app instalado'}</span></div>`;
    box.append(topo);
    if (j.papel === 'mestre') montarMestre(box, j); else montarCliente(box, j);
    const hist = [{ versao: j.versao, data: j.data, novidades: j.novidades }, ...(j.historico || [])].filter((h) => h.novidades?.length);
    if (hist.length) { const h = el('div', 'skill'); h.innerHTML = `<div class="topo"><b>📜 O que mudou em cada versão</b></div>${listaNovidades(hist)}`; box.append(h); }
    box.append(el('p', 'avisoConta', 'A atualização só troca o PROGRAMA. Chaves de API, token do Claude, conversas e ajustes de cada computador ficam como estão.'));
  }

  function montarMestre(box, j) {
    const c = el('div', 'skill');
    c.innerHTML = `<div class="topo"><b>📤 Enviar atualização</b><span class="info">${j.rascunho?.novidades?.length ? `🆕 ${j.rascunho.novidades.length} novidade(s) para enviar` : j.mudancasLocais ? 'tem mudança ainda sem anotação' : 'nada novo para enviar'}</span></div>
      <p class="desc" style="-webkit-line-clamp:unset">Manda a Claudete deste Mac para o GitHub privado. Os apps instalados (Windows/outro Mac) recebem quando clicarem em <b>🔄 Atualizar</b>. Antes de enviar eu confiro se o código não tem erro e se não tem nenhuma chave no meio.</p>
      <div class="acoesLogin"><label>Tamanho da mudança:
        <select id="atuTipo"><option value="pequena">pequena (ajuste/correção)</option><option value="media">média (coisa nova)</option><option value="grande">grande (mudou muito)</option></select></label></div>
      <textarea id="atuNovidades" rows="4" placeholder="O que mudou? (uma novidade por linha — é o que aparece no app instalado)" style="width:100%;box-sizing:border-box"></textarea>
      <div class="acoesLogin"><button class="chip on" id="atuEnviar">📤 Enviar atualização</button><span class="resLogin" id="atuRes"></span></div>`;
    box.append(c);
    // ✍️ o Claude já deixa o tamanho e as novidades prontos (atualizar.mjs anotar); dá pra mudar antes de enviar
    const linhas = j.rascunho?.novidades || [];
    if (linhas.length) {
      const t = c.querySelector('#atuNovidades');
      c.querySelector('#atuTipo').value = j.rascunho.tipo;
      t.value = linhas.join('\n'); t.rows = Math.min(12, Math.max(4, linhas.length + 2));
      t.before(el('p', 'avisoConta', '✍️ Já deixei preenchido com o que mudou. Confira, mude se quiser e clique em Enviar.'));
    }
    const b = c.querySelector('#atuEnviar'), res = c.querySelector('#atuRes');
    b.onclick = async () => {
      b.disabled = true; res.textContent = '⏳ Conferindo e enviando…';
      const r = await post('/api/atualizar/enviar', { tipo: c.querySelector('#atuTipo').value, novidades: c.querySelector('#atuNovidades').value });
      b.disabled = false;
      if (r.ok) { res.textContent = `✅ Versão ${r.versao} enviada!`; c.querySelector('#atuNovidades').value = ''; setTimeout(carregar, 1500); }
      else res.innerHTML = '⚠️ ' + esc(r.erro || 'Não enviou') + (r.detalhes ? `<br><small>${r.detalhes.map(esc).join('<br>')}</small>` : '');
    };
  }

  function montarCliente(box, j) {
    const c = el('div', 'skill');
    c.innerHTML = `<div class="topo"><b>🔄 Atualizar</b><span class="info" id="atuInfo">procurando versão nova…</span></div>
      <div id="atuNovas"></div>
      <div class="acoesLogin"><button class="chip" id="atuProcurar">🔎 Procurar de novo</button>
        <button class="chip on" id="atuAplicar" hidden>⬇️ Atualizar agora</button><span class="resLogin" id="atuRes"></span></div>`;
    box.append(c);
    const info = c.querySelector('#atuInfo'), res = c.querySelector('#atuRes'), bApl = c.querySelector('#atuAplicar');
    async function procurar() {
      info.textContent = 'procurando versão nova…'; bApl.hidden = true; c.querySelector('#atuNovas').innerHTML = '';
      const r = await post('/api/atualizar/procurar');
      if (!r.ok) { info.textContent = '⚠️ ' + (r.erro || 'não consegui procurar'); return; }
      marcarBotao(r);
      if (!r.temNova) { info.textContent = '✅ Você já está na versão mais nova'; return; }
      info.textContent = `🆕 Tem versão nova: ${r.nova}`;
      c.querySelector('#atuNovas').innerHTML = listaNovidades(r.novidades || []);
      bApl.hidden = false;
    }
    c.querySelector('#atuProcurar').onclick = procurar;
    bApl.onclick = async () => {
      bApl.disabled = true; res.textContent = '⏳ Baixando e instalando…';
      const r = await post('/api/atualizar/aplicar');
      bApl.disabled = false;
      if (r.ok && r.reiniciar) return esperarVoltar(res);
      res.textContent = r.ok ? '✅ Já estava atualizada.' : '⚠️ ' + (r.erro || 'Não atualizou');
    };
    procurar();

    if (j.voltarPara) {
      const v = el('div', 'skill');
      v.innerHTML = `<div class="topo"><b>↩️ Voltar para a versão anterior</b><span class="info">volta para a ${esc(j.voltarPara)}</span></div>
        <p class="desc" style="-webkit-line-clamp:unset">Use se a versão nova ficou com algum problema. Se a versão nova nem ligar, eu volto sozinha.</p>
        <div class="acoesLogin"><button class="chip">↩️ Voltar</button><span class="resLogin"></span></div>`;
      const bv = v.querySelector('button'), rv = v.querySelector('.resLogin');
      bv.onclick = async () => {
        if (!confirm('Voltar para a versão anterior da Claudete?')) return;
        bv.disabled = true; rv.textContent = '⏳ Voltando…';
        const r = await post('/api/atualizar/voltar');
        bv.disabled = false;
        if (r.ok && r.reiniciar) return esperarVoltar(rv);
        rv.textContent = '⚠️ ' + (r.erro || 'Não voltou');
      };
      box.append(v);
    }
  }

  function marcarBotao(r) {
    const b = $('#abrirAtualizar'); if (!b) return;
    b.innerHTML = `🔄 Atualizar${r?.temNova ? ' <span class="usoMini" style="color:#2f9e44">nova!</span>' : ''}`;
  }

  $('#abrirAtualizar').onclick = () => { p.hidden = false; carregar(); };
  // app instalado: procura versão nova sozinho ao abrir e 1x a cada 6 h (só avisa no botão, não instala sem você clicar)
  api('/api/atualizar').then((j) => {
    if (j.desfeita) { p.hidden = false; carregar(); }
    if (j.papel === 'mestre') { $('#abrirAtualizar').innerHTML = '📤 Atualização'; return; }
    const ver = () => post('/api/atualizar/procurar').then((r) => r.ok && marcarBotao(r)).catch(() => {});
    setTimeout(ver, 6000); setInterval(ver, 6 * 3600e3);
  }).catch(() => {});
})();
