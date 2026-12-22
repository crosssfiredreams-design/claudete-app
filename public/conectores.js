// ---------- atalho: Conectores (MCP) — usa $, el, esc, api do app.js e o visual do painel de skills ----------
(() => {
  const painel = el('div', 'painel'); painel.hidden = true;
  painel.innerHTML = `<div class="caixaPainel">
    <header><h2>🔌 Conectores</h2><input id="buscaCon" placeholder="Buscar (ex.: gmail, canva, 3d, pdf, youtube…)  — Enter busca também no catálogo oficial">
      <button id="testarCon" class="chip" title="Verifica quais conectores estão funcionando">🩺 Testar</button><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div class="secoes">
      <button data-secao="conta"><span class="ic">☁️</span><span><b>Minhas contas</b><small>Google, Canva, Notion… entra com login</small></span><em></em></button>
      <button data-secao="gratis"><span class="ic">💻</span><span><b>Grátis no computador</b><small>instala com um clique, sem custo</small></span><em></em></button>
      <button data-secao="pago"><span class="ic">💰</span><span><b>Pagos / créditos</b><small>separados para você decidir</small></span><em></em></button>
    </div>
    <div id="listaCon" class="listaSkills">Carregando…</div>
  </div>`;
  document.body.append(painel);

  let lista = [], busca = [], buscando = false, status = {}, contaUrl = 'https://claude.ai/settings/connectors';
  let secao = localStorage.getItem('claudete-con-aba') || 'gratis';
  const secaoDe = (c) => (c.preco === 'creditos' || c.preco === 'pago' ? 'pago' : c.tipo === 'conta' ? 'conta' : 'gratis');
  const PRECO = { gratis: ['grátis', 'gratis'], creditos: ['usa créditos', 'creditos'], pago: ['pago', 'pago'], '?': ['ver preço', 'talvez'] };
  const TIPO = { conta: 'login no site', local: 'roda no computador', chave: 'pede chave', remoto: 'na internet' };

  function trocarAba(n, limpar = true) {
    secao = n; localStorage.setItem('claudete-con-aba', n); if (limpar) { busca = []; $('#buscaCon').value = ''; }
    painel.querySelectorAll('.secoes button').forEach((b) => b.classList.toggle('ativa', b.dataset.secao === n));
    desenhar();
  }
  painel.querySelectorAll('.secoes button').forEach((b) => (b.onclick = () => trocarAba(b.dataset.secao)));

  function cartao(c) {
    const d = el('div', 'skill con' + (c.instalado ? ' ligado' : ''));
    const [precoTxt, precoCls] = PRECO[c.preco] || PRECO['?'];
    const st = status[c.conta || c.id];
    const estado = c.instalado ? (c.tipo === 'conta' ? '✅ conectado' : '✅ instalado') : '';
    d.innerHTML = `<div class="topo"><span class="icCon">${c.ic || '🧩'}</span><b>${esc(c.nome)}</b>
        <span class="tag preco ${precoCls}">${precoTxt}</span><span class="tag">${esc(c.cat || '')}</span><span class="tag">${TIPO[c.tipo] || ''}</span>
        <span class="info">${estado}${st ? ` · <span title="${esc(st)}">${/✓|connected/i.test(st) ? '🟢 funcionando' : /auth/i.test(st) ? '🟡 falta login' : '🔴 ' + esc(st.slice(0, 40))}</span>` : ''}</span></div>
      <p class="desc" title="Clique para ler tudo">${esc(c.desc || '')}</p>
      <div class="chavesCon" hidden></div>
      <div class="botoes"></div>`;
    d.querySelector('.desc').onclick = (e) => e.currentTarget.classList.toggle('aberta');
    const bt = d.querySelector('.botoes');
    const botao = (txt, cls, fn) => { const b = el('button', cls, txt); b.onclick = fn; bt.append(b); return b; };
    if (c.tipo === 'conta') {
      botao(c.instalado ? '⚙️ Gerenciar no claude.ai' : '🔗 Conectar minha conta', c.instalado ? '' : 'usar', () => {
        window.open(contaUrl, '_blank');
        avisar(`No site que abriu: procure "${c.conta}" → Connect → faça login. Depois volte aqui e clique em 🩺 Testar.`);
      });
    } else if (!c.instalado) {
      botao('⬇ Instalar', 'usar', () => (c.chaves?.length ? pedirChaves(d, c) : instalar(c, {}, d)));
    } else {
      if (c.chaves?.length) botao('🔑 Trocar chave', '', () => pedirChaves(d, c));
      botao('🗑 Remover', 'apagar', async () => {
        if (!confirm(`Remover o conector "${c.nome}"?\n\nDá para instalar de novo a qualquer hora.`)) return;
        const j = await api('/api/conectores/remover', { method: 'POST', body: { id: c.id } });
        if (j.erro) return alert('Não consegui remover: ' + j.erro);
        await carregar();
      });
    }
    if (c.link) { const a = el('a', '', '↗ página'); a.href = c.link; a.target = '_blank'; bt.append(a); }
    return d;
  }
  function pedirChaves(d, c) {
    const box = d.querySelector('.chavesCon'); box.hidden = false; box.innerHTML = '';
    for (const k of c.chaves) {
      const l = el('label', '', `<span>${esc(k.rotulo || k.nome)} ${k.link ? `<a href="${esc(k.link)}" target="_blank">(pegar aqui ↗)</a>` : ''}</span>`);
      const i = el('input'); i.type = 'password'; i.name = k.nome; i.placeholder = k.nome; i.autocomplete = 'off'; l.append(i); box.append(l);
    }
    const ok = el('button', 'usar', 'Salvar e instalar'); box.append(ok);
    box.querySelector('input')?.focus();
    ok.onclick = () => { const v = {}; box.querySelectorAll('input').forEach((i) => (v[i.name] = i.value.trim())); instalar(c, v, d); };
  }
  async function instalar(c, valores, d) {
    const b = d.querySelector('.botoes'); b.innerHTML = '<span class="info">⏳ Instalando…</span>';
    const j = await api('/api/conectores/instalar', { method: 'POST', body: { id: c.id, item: c.origem ? c : undefined, valores } }).catch((e) => ({ erro: e.message }));
    if (j.erro) { alert('Não consegui instalar: ' + j.erro); return desenhar(); }
    avisar(`✅ "${c.nome}" instalado. Já vale na próxima mensagem — peça algo que use ele!`);
    await carregar();
  }
  function avisar(t) { const a = painel.querySelector('.avisoCon'); if (a) a.remove(); const p = el('p', 'avisoConta avisoCon', esc(t)); $('#listaCon').prepend(p); }

  function desenhar() {
    const q = $('#buscaCon').value.toLowerCase().trim(), box = $('#listaCon'); box.innerHTML = '';
    for (const b of painel.querySelectorAll('.secoes button')) b.querySelector('em').textContent = lista.filter((c) => secaoDe(c) === b.dataset.secao).length;
    const casa = (c) => !q || (c.nome + ' ' + c.desc + ' ' + c.cat + ' ' + (c.conta || '')).toLowerCase().includes(q);
    const daqui = q ? lista.filter(casa) : lista.filter((c) => secaoDe(c) === secao);
    if (!q && secao === 'conta') box.append(el('p', 'avisoConta', 'Estes se conectam pelo site do Claude (você faz login uma vez na conta do Google, Canva…) e passam a funcionar aqui sozinhos. Nada é instalado no computador.'));
    if (!q && secao === 'pago') box.append(el('p', 'avisoConta', 'Funcionam, mas gastam créditos ou precisam de plano pago. Ficam separados para você usar só quando valer a pena.'));
    // instalados primeiro, mantendo a ordem de importância do catálogo
    const ordenados = [...daqui.filter((c) => c.instalado), ...daqui.filter((c) => !c.instalado)];
    if (q) box.append(el('div', 'grupoSkill', ordenados.length ? 'Na lista da Claudete' : 'Nada na lista da Claudete'));
    for (const c of ordenados) box.append(cartao(c));
    if (q) {
      box.append(el('div', 'grupoSkill', 'Catálogo oficial de MCP' + (buscando ? ' — buscando…' : busca.length ? ` — ${busca.length} encontrados` : ' — aperte Enter para buscar')));
      if (busca.length) box.append(el('p', 'avisoConta', 'Estes são da comunidade: confira a página antes de instalar. Os que pedem chave podem ser pagos.'));
      for (const c of busca) box.append(cartao(c));
    }
  }
  async function buscarOficial() {
    const q = $('#buscaCon').value.trim(); if (!q) return;
    buscando = true; busca = []; desenhar();
    const j = await api('/api/conectores/buscar?q=' + encodeURIComponent(q)).catch((e) => ({ erro: e.message }));
    buscando = false; busca = j.lista || [];
    desenhar(); if (j.erro) avisar('Catálogo oficial: ' + j.erro);
  }
  async function carregar() {
    try {
      const j = await api('/api/conectores');
      if (!j.lista) throw new Error(j.erro || 'resposta inválida');
      lista = j.lista; contaUrl = j.contaUrl || contaUrl;
      busca = busca.map((c) => ({ ...c, instalado: lista.some((x) => x.id === c.id && x.instalado) }));
      trocarAba(secao, false);
    } catch (e) {
      $('#listaCon').innerHTML = `<p class="nada">Não consegui listar os conectores (${esc(e.message)}).<br>Espere alguns segundos (o servidor reinicia sozinho) e abra de novo.</p>`;
    }
  }
  $('#testarCon').onclick = async () => {
    const b = $('#testarCon'); b.disabled = true; b.textContent = '⏳ Testando (até 1 min)…';
    const j = await api('/api/conectores/testar', { method: 'POST' }).catch(() => ({}));
    status = j.status || {}; b.disabled = false; b.textContent = '🩺 Testar';
    desenhar(); if (!j.status) avisar('Não consegui testar agora.');
  };
  const abrirCon = () => { painel.hidden = false; $('#buscaCon').value = ''; busca = []; $('#buscaCon').focus(); carregar(); };
  const fechar = () => (painel.hidden = true);
  $('#abrirConectores').onclick = abrirCon;
  $('#buscaCon').oninput = () => { busca = []; desenhar(); };
  $('#buscaCon').onkeydown = (e) => { if (e.key === 'Enter') buscarOficial(); };
  painel.querySelector('.fecharPainel').onclick = fechar;
  painel.onclick = (e) => { if (e.target === painel) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !painel.hidden) fechar(); });
})();
