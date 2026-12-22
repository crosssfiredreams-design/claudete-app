// ---------- 🔑 Login: login normal + login reserva (usa $, el, esc, api do app.js e o visual dos painéis) ----------
(() => {
  const p = el('div', 'painel'); p.hidden = true;
  p.innerHTML = `<div class="caixaPainel"><header><h2>🔐 Login do Claude</h2>
    <button id="loginAtualizar" class="chip">↻ Conferir de novo</button><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div id="loginCorpo" class="listaSkills">Conferindo…</div></div>`;
  document.body.append(p);
  const fechar = () => (p.hidden = true);
  p.querySelector('.fecharPainel').onclick = fechar;
  p.onclick = (e) => { if (e.target === p) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });

  const bolinha = (ok) => (ok === true ? '🟢' : ok === false ? '🔴' : '🟡');
  const cmd = (t) => `<code class="cmdLogin" title="Clique para copiar">${esc(t)}</code>`;

  async function abrirTerminal(qual, botao) {
    botao.disabled = true;
    const r = await fetch('/api/login/abrir', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ qual }) });
    const j = await r.json().catch(() => ({}));
    botao.disabled = false;
    botao.nextElementSibling.textContent = r.ok ? '✅ Terminal aberto — siga as instruções que aparecem lá.' : '⚠️ ' + (j.erro || 'Não abriu');
  }

  // ✨ token reserva automático: o servidor roda o gerador escondido, pega o código, testa e salva
  let timerAuto = null;
  async function tokenAutomatico(botao, saida) {
    const fim = (txt) => { clearInterval(timerAuto); botao.disabled = false; botao.textContent = '✨ Gerar e salvar sozinho'; saida.innerHTML = txt; };
    botao.disabled = true; botao.textContent = '⏳ Gerando…';
    const pedir = (method) => fetch('/api/login/auto', { method }).then((x) => x.json()).catch((e) => ({ fase: 'erro', info: e.message }));
    let j = await pedir('POST');
    const mostrar = (j) => {
      if (j.fase === 'ok') { fim(esc(j.info)); setTimeout(carregar, 1500); return true; }
      if (j.fase === 'erro') { fim('⚠️ ' + esc(j.info)); return true; }
      saida.innerHTML = `${esc(j.info || '')} <small>(${j.segundos || 0}s)</small>` +
        (j.link ? ` · <a href="${esc(j.link)}" target="_blank" rel="noopener">o navegador não abriu? clique aqui</a>` : '') +
        ` · <a href="#" class="cancelarAuto">cancelar</a>`;
      saida.querySelector('.cancelarAuto').onclick = (e) => { e.preventDefault(); pedir('DELETE'); fim('Cancelado — nada foi mudado.'); };
      return false;
    };
    if (mostrar(j)) return;
    clearInterval(timerAuto);
    timerAuto = setInterval(async () => { if (mostrar(await pedir('GET'))) clearInterval(timerAuto); }, 1500);
  }

  async function carregar() {
    const box = $('#loginCorpo');
    box.textContent = 'Conferindo…';
    const j = await api('/api/login').catch((e) => ({ erro: e.message }));
    marcarBotao(j);
    box.innerHTML = '';
    if (j.erro) { box.append(el('p', 'avisoConta', esc(j.erro))); return; }

    if (j.ultimoErro) box.append(el('p', 'avisoConta', `⚠️ Último erro de login (${new Date(j.ultimoErro.quando).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}): ${esc(j.ultimoErro.texto)}`));

    const n = el('div', 'skill');
    n.innerHTML = `<div class="topo"><b>${bolinha(j.normal.ok)} Login normal (principal)</b><span class="info">${esc(j.normal.info || '')}</span></div>
      <p class="desc" style="-webkit-line-clamp:unset">É a conta deste computador. É sempre o primeiro a ser usado.<br>
      Se caiu: clique no botão, e no Terminal digite ${cmd('/login')} → escolha a <b>assinatura</b> (Claude account with subscription) → autorize no navegador → digite ${cmd('/exit')}.<br>
      <small>Pelo Terminal, sem o botão: ${cmd('claude')} e depois ${cmd('/login')}</small></p>
      <div class="acoesLogin"><button class="chip">🔓 Entrar de novo (login normal)</button><span class="resLogin"></span></div>`;
    n.querySelector('button').onclick = (e) => abrirTerminal('normal', e.target);
    box.append(n);

    const r = el('div', 'skill');
    r.innerHTML = `<div class="topo"><b>${bolinha(j.reserva.ok)} Login reserva (token de 1 ano)</b><span class="info">${esc(j.reserva.info || '')}</span></div>
      <p class="desc" style="-webkit-line-clamp:unset">Só entra quando o login normal cai. Vale ~1 ano.<br>
      <b>Jeito automático:</b> clique em <b>✨ Gerar e salvar sozinho</b> → clique em <b>Authorize</b> no navegador → ${NO_WINDOWS ? 'copie o código <b>sk-ant-oat01-</b> que aparece na janela preta (selecione e Ctrl+C) → ' : ''}pronto (a Claudete pega o código, testa e salva; o token atual só é trocado se o novo funcionar).<br>
      <small>Jeito manual: <b>Gerar token novo</b> → autorize → copie o código <b>sk-ant-oat01-</b> do Terminal → cole abaixo. Pelo Terminal: ${cmd('claude setup-token')}</small></p>
      <div class="acoesLogin"><button class="chip on" id="tokenAuto">✨ Gerar e salvar sozinho</button><span class="resLogin" id="tokenAutoRes"></span></div>
      <div class="acoesLogin"><button class="chip">🧾 Gerar token novo (manual)</button><span class="resLogin"></span></div>
      <div class="acoesLogin"><input type="password" placeholder="Colar o token reserva aqui (sk-ant-oat01-…)" autocomplete="off">
      <button class="chip">💾 Salvar e testar</button><span class="resLogin"></span></div>`;
    const [bAuto, bGerar, bSalvar] = r.querySelectorAll('button');
    bGerar.onclick = (e) => abrirTerminal('token', e.target);
    bAuto.onclick = () => tokenAutomatico(bAuto, r.querySelector('#tokenAutoRes'));
    bSalvar.onclick = async () => {
      const inp = r.querySelector('input'), res = bSalvar.nextElementSibling;
      bSalvar.disabled = true; res.textContent = 'Testando…';
      const x = await fetch('/api/login/reserva', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: inp.value }) });
      const k = await x.json().catch(() => ({}));
      bSalvar.disabled = false;
      if (x.ok) { inp.value = ''; res.textContent = k.testado ? '✅ Salvo e funcionando!' : '✅ Salvo (sem internet pra testar agora).'; setTimeout(carregar, 1500); }
      else res.textContent = '⚠️ ' + (k.erro || 'Não salvou');
    };
    box.append(r);

    box.append(el('p', 'avisoConta', 'Os dois logins são da MESMA assinatura. Se o erro for de limite (5 horas ou semana), nenhum dos dois resolve: é esperar renovar (veja 📊 Uso). Se o Claude cair, pode perguntar no chat — o cérebro offline sabe o passo a passo.'));
    box.querySelectorAll('.cmdLogin').forEach((c) => (c.onclick = () => { navigator.clipboard?.writeText(c.textContent); c.classList.add('copiado'); setTimeout(() => c.classList.remove('copiado'), 900); }));
  }

  function marcarBotao(j) {
    const b = $('#abrirLogin'); if (!b || !j?.normal) return;
    const ruim = j.normal.ok === false || j.reserva.ok === false;
    b.innerHTML = `🔐 Login${ruim ? ` <span class="usoMini" style="color:#d64545">${j.normal.ok === false ? 'caiu' : 'reserva ✕'}</span>` : ''}`;
  }

  $('#abrirLogin').onclick = () => { p.hidden = false; carregar(); };
  $('#loginAtualizar').onclick = carregar;
  // confere sozinho ao abrir a Claudete e 1x por dia (avisa no botão se algum login parou)
  setTimeout(() => api('/api/login').then(marcarBotao).catch(() => {}), 4000);
  setInterval(() => api('/api/login').then(marcarBotao).catch(() => {}), 864e5);
})();
