// ---------- atalhos: 📊 Uso e 🔑 APIs (usam $, el, esc, api do app.js e o visual dos painéis) ----------
(() => {
  function novoPainel(html) {
    const p = el('div', 'painel'); p.hidden = true; p.innerHTML = `<div class="caixaPainel">${html}</div>`; document.body.append(p);
    const fechar = () => (p.hidden = true);
    p.querySelector('.fecharPainel').onclick = fechar;
    p.onclick = (e) => { if (e.target === p) fechar(); };
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });
    return p;
  }
  const quando = (iso) => {
    if (!iso) return '';
    const d = new Date(iso), ms = d - Date.now(), h = Math.round(ms / 36e5);
    const falta = ms < 36e5 ? `em ${Math.max(1, Math.round(ms / 6e4))} min` : h < 48 ? `em ${h} h` : `em ${Math.round(h / 24)} dias`;
    return `renova ${falta} — ${d.toLocaleDateString('pt-BR', { weekday: 'short', day: '2-digit', month: '2-digit' })} às ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`;
  };
  const cor = (pct) => (pct >= 90 ? '#d64545' : pct >= 70 ? '#e0a030' : 'var(--laranja)');

  // ================= 📊 USO =================
  const pUso = novoPainel(`<header><h2>📊 Uso da assinatura</h2><span id="usoPlano" class="tag"></span><span id="usoHora" class="usoHora"></span>
    <button id="usoAtualizar" class="chip">↻ Atualizar</button><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div id="usoCorpo" class="listaSkills">Carregando…</div>`);
  let timerUso = null, ultimoUso = null;
  async function carregarUso() {
    const j = await api('/api/uso').catch((e) => ({ erro: e.message }));
    ultimoUso = j; marcarBotao(j);
    if (pUso.hidden) return;
    $('#usoPlano').textContent = j.plano ? 'Plano ' + j.plano : '';
    $('#usoHora').textContent = 'atualizado ' + new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const box = $('#usoCorpo'); box.innerHTML = '';
    if (j.erro) box.append(el('p', 'avisoConta', esc(j.erro)));
    for (const l of j.limites || []) {
      const pct = Math.max(0, Math.min(100, l.pct || 0));
      const d = el('div', 'skill usoLinha');
      d.innerHTML = `<div class="topo"><b>${esc(l.rotulo)}</b><span class="info usoPct" style="color:${cor(pct)}">${pct.toFixed(pct < 10 ? 1 : 0)}%</span></div>
        <div class="barraUso"><i style="width:${pct}%;background:${cor(pct)}"></i></div>
        <p class="desc">${l.id === 'extra' ? `usado ${l.usado ?? '?'} de ${l.limite ?? '?'}` : esc(quando(l.renova))}</p>`;
      box.append(d);
    }
    if (j.semSessao) box.append(el('p', 'avisoConta', '⏱️ Sessão de 5 horas: nenhuma aberta agora — ela começa a contar na próxima mensagem e zera 5 h depois.'));
    if (j.limites?.length) box.append(el('p', 'avisoConta', 'Estes são os mesmos números de claude.ai → Settings → Usage, somando tudo o que usa a sua conta (site, app do celular, Claude Code e a Claudete). Atualiza sozinho a cada 30 s enquanto esta janela está aberta.'));
    const c = j.claudete;
    if (c) {
      const d = el('div', 'skill');
      d.innerHTML = `<div class="topo"><b>✳︎ Só a Claudete</b></div>
        <p class="desc" style="-webkit-line-clamp:unset">Hoje: <b>${c.hoje.msgs}</b> respostas · equivalente a US$ ${c.hoje.custo.toFixed(2)} &nbsp;|&nbsp; Últimos 7 dias: <b>${c.semana.msgs}</b> respostas · equivalente a US$ ${c.semana.custo.toFixed(2)}<br>
        <small>O valor em dólar é só referência (quanto custaria pela API). Na assinatura você não paga por mensagem — o que conta é a % acima.</small></p>`;
      box.append(d);
    }
  }
  function marcarBotao(j) {
    const b = $('#abrirUso'); if (!b) return;
    const sem = j?.limites?.find((l) => l.id === 'seven_day'), ses = j?.limites?.find((l) => l.id === 'five_hour');
    const maior = [sem, ses].filter(Boolean).sort((a, b) => b.pct - a.pct)[0];
    b.innerHTML = `📊 Uso${sem ? ` <span class="usoMini" style="color:${cor(maior.pct)}">${Math.round(sem.pct)}% semana${ses ? ` · ${Math.round(ses.pct)}% sessão` : ''}</span>` : ''}`;
  }
  $('#abrirUso').onclick = () => { pUso.hidden = false; carregarUso(); clearInterval(timerUso); timerUso = setInterval(() => (pUso.hidden ? clearInterval(timerUso) : carregarUso()), 30000); };
  $('#usoAtualizar').onclick = carregarUso;
  // o botão da lateral mostra a % e se atualiza sozinho (a cada 5 min, e logo depois de cada resposta)
  carregarUso(); setInterval(carregarUso, 300000);
  window.addEventListener('claudete:resposta', () => setTimeout(carregarUso, 3000));

  // ================= 🔑 APIs =================
  const pCh = novoPainel(`<header><h2>🔑 APIs e chaves</h2><span class="usoHora">ficam só neste computador</span><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div id="chCorpo" class="listaSkills">Carregando…</div>`);
  async function carregarChaves(aviso) {
    const j = await api('/api/chaves').catch((e) => ({ erro: e.message }));
    const box = $('#chCorpo'); box.innerHTML = '';
    if (aviso) box.append(el('p', 'avisoConta avisoCon', esc(aviso)));
    if (j.erro) return box.append(el('p', 'nada', 'Não consegui listar (' + esc(j.erro) + '). Espere alguns segundos e abra de novo.'));
    box.append(el('p', 'avisoConta', 'Cole aqui as chaves dos serviços que você usa. Elas ficam guardadas só neste computador (fora da pasta da Claudete) e nunca vão junto quando a Claudete virar app — cada pessoa coloca as suas. Ao salvar, eu testo se a chave funciona.'));
    const grupos = [['Conectadas', (c) => c.tem], ['Disponíveis', (c) => !c.tem]];
    for (const [titulo, filtro] of grupos) {
      const itens = j.lista.filter(filtro); if (!itens.length) continue;
      box.append(el('div', 'grupoSkill', titulo));
      for (const c of itens) box.append(cartaoChave(c));
    }
    box.append(el('div', 'grupoSkill', 'Outro serviço'));
    box.append(cartaoChave({ outraNova: true, nome: 'Adicionar outra chave', ic: '➕', uso: 'qualquer serviço: dê um nome (ex.: RUNWAY_API_KEY) e cole a chave' }));
  }
  function cartaoChave(c) {
    const d = el('div', 'skill con' + (c.tem ? ' ligado' : ''));
    d.innerHTML = `<div class="topo"><span class="icCon">${c.ic}</span><b>${esc(c.nome)}</b>${c.gratis ? '<span class="tag preco gratis">tem cota grátis</span>' : ''}
        ${c.env && !c.outraNova ? `<span class="tag">${esc(c.env)}</span>` : ''}
        <span class="info">${c.tem ? `✅ ${esc(c.mascara)}${c.origem === 'zshrc' ? (NO_WINDOWS ? ' · vem do Windows' : ' · vem do ~/.zshrc') : ''}` : ''}</span></div>
      <p class="desc">${esc(c.uso || '')}</p><p class="desc resultado" hidden></p>
      <div class="chavesCon" hidden></div><div class="botoes"></div>`;
    const bt = d.querySelector('.botoes'), res = d.querySelector('.resultado');
    const botao = (t, cls, fn) => { const b = el('button', cls, t); b.onclick = fn; bt.append(b); return b; };
    const mostrar = (t, ok) => { res.hidden = false; res.textContent = t; res.style.color = ok ? '#2f8a4c' : '#c03a3a'; };
    botao(c.outraNova ? '➕ Adicionar' : c.tem ? '✏️ Trocar chave' : '🔗 Conectar', c.tem ? '' : 'usar', () => {
      const box = d.querySelector('.chavesCon'); box.hidden = false;
      box.innerHTML = `${c.outraNova ? '<label><span>Nome da variável</span><input name="env" placeholder="EX.: RUNWAY_API_KEY" autocomplete="off"></label>' : ''}
        <label><span>Cole a chave ${c.link ? `<a href="${esc(c.link)}" target="_blank">(pegar a chave aqui ↗)</a>` : ''}</span><input name="valor" type="password" autocomplete="off" placeholder="cole aqui"></label>`;
      const ok = el('button', '', 'Salvar e testar'); box.append(ok);
      box.querySelector('input').focus();
      const salvar = async (forcar) => {
        const env = c.outraNova ? box.querySelector('[name=env]').value.trim().toUpperCase() : c.env;
        ok.disabled = true; ok.textContent = '⏳ Testando…';
        const j = await api('/api/chaves/salvar', { method: 'POST', body: { env, valor: box.querySelector('[name=valor]').value, forcar } }).catch((e) => ({ erro: e.message }));
        ok.disabled = false; ok.textContent = 'Salvar e testar';
        if (j.erro) {
          if (j.podeForcar && confirm(j.erro + '\n\nSalvar mesmo assim?')) return salvar(true);
          return mostrar('❌ ' + j.erro, false);
        }
        dispatchEvent(new Event('claudete:chaves'));
        carregarChaves(`✅ ${c.outraNova ? env : c.nome} conectado${j.teste?.info ? ' — ' + j.teste.info : ''}. Já vale na próxima mensagem.`);
      };
      ok.onclick = () => salvar(false);
      box.querySelectorAll('input').forEach((i) => (i.onkeydown = (e) => e.key === 'Enter' && salvar(false)));
    });
    if (c.tem && c.testavel) botao('🩺 Testar', '', async (e) => {
      e.target.disabled = true; const j = await api('/api/chaves/testar', { method: 'POST', body: { env: c.env } }).catch((x) => ({ ok: false, info: x.message }));
      e.target.disabled = false; mostrar((j.ok ? '🟢 ' : '🔴 ') + (j.info || j.erro), j.ok);
    });
    if (c.tem) botao('🗑 Remover', 'apagar', async () => {
      if (!confirm(`Remover a chave de ${c.nome}?\nO que usa ela para de funcionar até você colocar de novo.`)) return;
      const j = await api('/api/chaves/remover', { method: 'POST', body: { env: c.env } });
      if (j.erro) return mostrar('ℹ️ ' + j.erro, false);
      dispatchEvent(new Event('claudete:chaves')); carregarChaves('Chave removida.');
    });
    if (c.link && !c.outraNova) { const a = el('a', '', '↗ site'); a.href = c.link; a.target = '_blank'; bt.append(a); }
    return d;
  }
  $('#abrirChaves').onclick = () => { pCh.hidden = false; carregarChaves(); };
})();
