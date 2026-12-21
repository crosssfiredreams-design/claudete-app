// ---------- 📁 Pasta da Claudete (usa $, el, esc do app.js e o visual dos painéis) ----------
// 1ª vez: tela de boas-vindas pra escolher a pasta · disco desligado: aviso e espera · botão 📁 Pasta: trocar depois.
(() => {
  const post = async (url, corpo) => {
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo || {}) });
    return { status: r.status, ...(await r.json().catch(() => ({}))) };
  };
  const tamanho = (b) => (b > 1e9 ? (b / 1e9).toFixed(1) + ' GB' : b > 1e6 ? (b / 1e6).toFixed(0) + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' KB');
  const espera = (ms) => new Promise((r) => setTimeout(r, ms));
  async function esperarVoltar(saida) {
    saida.textContent = '⏳ Preparando a Claudete…';
    await espera(2500);
    for (let i = 0; i < 60; i++) {
      try { const r = await fetch('/api/pasta', { cache: 'no-store' }); if (r.ok) { saida.textContent = '✅ Pronto!'; return setTimeout(() => location.reload(), 700); } } catch {}
      await espera(1000);
    }
    saida.textContent = '⚠️ Está demorando. Feche e abra a Claudete de novo.';
  }

  // campo "caminho" + botão que abre a janela do sistema
  function escolhedor(valorInicial) {
    const box = el('div', 'pastaEscolher');
    box.innerHTML = `<div class="acoesLogin"><button class="chip" type="button">📁 Escolher pasta…</button>
      <input type="text" spellcheck="false" placeholder="ou cole aqui o caminho da pasta"></div>`;
    const [b, inp] = [box.querySelector('button'), box.querySelector('input')];
    inp.value = valorInicial || '';
    b.onclick = async () => {
      b.disabled = true; b.textContent = '⏳ Escolha na janela que abriu…';
      const r = await post('/api/pasta/janela');
      b.disabled = false; b.textContent = '📁 Escolher pasta…';
      if (r.ok) inp.value = r.caminho;
      else if (!r.cancelou) alert(r.erro || 'Não abriu a janela — cole o caminho no campo.');
    };
    return { box, valor: () => inp.value.trim() };
  }

  // ---- tela cheia: 1ª vez ou pasta indisponível ----
  function telaBloqueio(j) {
    const t = el('div', 'painel pastaTela');
    const primeira = j.motivo === 'primeira vez';
    t.innerHTML = `<div class="caixaPainel"><header><h2>${primeira ? '👋 Bem-vindo(a) à Claudete' : '🔌 A pasta da Claudete não está disponível'}</h2></header>
      <div class="listaSkills"><div class="skill">
      ${primeira
        ? `<p class="desc" style="-webkit-line-clamp:unset">Antes de começar, escolha <b>onde guardar as suas coisas</b>: conversas, skills, arquivos que você anexar e tudo o que o Claude criar.<br>
           Pode ser uma pasta no computador ou num <b>HD/SSD externo</b>. Dá pra trocar depois no botão <b>📁 Pasta</b>.</p>`
        : `<p class="desc" style="-webkit-line-clamp:unset">A pasta escolhida é <b>${esc(j.configurada || '')}</b> e ela ${j.motivo === 'disco desligado' ? '<b>está num disco que não está ligado</b>' : '<b>não foi encontrada</b>'}.<br>
           Ligue o disco e clique em <b>🔁 Tentar de novo</b>. Nada foi apagado — eu só não crio uma pasta vazia no lugar.</p>
           <div class="acoesLogin"><button class="chip on" id="pastaTentar">🔁 Tentar de novo</button><span class="resLogin" id="pastaTentarRes"></span></div>
           <p class="desc" style="-webkit-line-clamp:unset;margin-top:14px">Ou escolha <b>outra pasta</b> (começa vazia; o que está no disco continua lá):</p>`}
      <div id="pastaCampo"></div>
      <div class="acoesLogin"><button class="chip${primeira ? ' on' : ''}" id="pastaUsar">✅ Usar esta pasta</button><span class="resLogin" id="pastaRes"></span></div>
      </div></div></div>`;
    document.body.append(t);
    const esc_ = escolhedor(primeira ? j.sugestao : '');
    t.querySelector('#pastaCampo').append(esc_.box);
    const res = t.querySelector('#pastaRes'), bUsar = t.querySelector('#pastaUsar');
    bUsar.onclick = async () => {
      bUsar.disabled = true; res.textContent = '⏳ Conferindo a pasta…';
      const r = await post('/api/pasta/usar', { caminho: esc_.valor() });
      bUsar.disabled = false;
      if (r.ok) return esperarVoltar(res);
      res.textContent = '⚠️ ' + (r.erro || 'Não deu certo');
    };
    const bT = t.querySelector('#pastaTentar');
    if (bT) bT.onclick = async () => { bT.disabled = true; await post('/api/pasta/religar'); esperarVoltar(t.querySelector('#pastaTentarRes')); };
  }

  // ---- painel 📁 Pasta: ver e trocar ----
  const p = el('div', 'painel'); p.hidden = true;
  p.innerHTML = `<div class="caixaPainel"><header><h2>📁 Pasta da Claudete</h2><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div id="pastaCorpo" class="listaSkills">Conferindo…</div></div>`;
  document.body.append(p);
  const fechar = () => (p.hidden = true);
  p.querySelector('.fecharPainel').onclick = fechar;
  p.onclick = (e) => { if (e.target === p) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });

  async function carregar() {
    const box = $('#pastaCorpo'); box.textContent = 'Conferindo…';
    const j = await api('/api/pasta').catch(() => null);
    if (!j) { box.textContent = '⚠️ Não consegui ler a pasta.'; return; }
    box.innerHTML = '';
    const a = el('div', 'skill');
    a.innerHTML = `<div class="topo"><b>📂 Pasta atual</b><span class="info">${j.externo ? 'disco externo' : ''}</span></div>
      <p class="desc" style="-webkit-line-clamp:unset"><code>${esc(j.workdir || '')}</code><br>
      ${j.escolhida ? 'Conversas em <code>conversas/</code>, skills em <code>.claude/skills/</code>, anexos em <code>entrada/</code>.'
        : 'Ainda no lugar de sempre (conversas ficam dentro do programa). Escolher uma pasta organiza tudo num lugar só.'}</p>`;
    box.append(a);
    const c = el('div', 'skill');
    c.innerHTML = `<div class="topo"><b>🚚 Trocar de pasta</b></div>
      <p class="desc" style="-webkit-line-clamp:unset">Eu <b>copio tudo</b> para a pasta nova, <b>confiro arquivo por arquivo</b> e só então passo a usar a nova. A pasta antiga <b>não é apagada</b> — depois de conferir, você apaga se quiser.</p>
      <div id="pastaCampo2"></div>
      <div class="acoesLogin"><button class="chip" id="pastaVer">🔎 Ver o que vai ser copiado</button><button class="chip on" id="pastaTrocar" hidden>🚚 Copiar e trocar</button><span class="resLogin" id="pastaRes2"></span></div>`;
    box.append(c);
    const campo = escolhedor('');
    c.querySelector('#pastaCampo2').append(campo.box);
    const res = c.querySelector('#pastaRes2'), bVer = c.querySelector('#pastaVer'), bTrocar = c.querySelector('#pastaTrocar');
    bVer.onclick = async () => {
      const v = await post('/api/pasta/validar', { caminho: campo.valor() });
      if (!v.ok) { res.textContent = '⚠️ ' + v.erro; bTrocar.hidden = true; return; }
      res.textContent = '⏳ Calculando…';
      const pr = await api('/api/pasta/previa').catch(() => null);
      if (!pr?.ok) { res.textContent = '⚠️ ' + (pr?.erro || 'não consegui calcular'); return; }
      res.innerHTML = `Vou copiar <b>${pr.arquivos}</b> arquivos (<b>${tamanho(pr.bytes)}</b>) para <code>${esc(v.caminho)}</code>${v.externo ? ' (disco externo)' : ''}.`;
      bTrocar.hidden = false;
    };
    bTrocar.onclick = async () => {
      if (!confirm('Copiar tudo para a pasta nova e passar a usar ela?')) return;
      bTrocar.disabled = bVer.disabled = true;
      const r = await post('/api/pasta/trocar', { caminho: campo.valor() });
      if (!r.ok) { bTrocar.disabled = bVer.disabled = false; res.textContent = '⚠️ ' + (r.erro || 'não começou'); return; }
      for (;;) {
        await espera(800);
        const s = (await api('/api/pasta').catch(() => ({}))).troca;
        if (!s) continue;
        if (s.fase === 'copiando') res.textContent = `⏳ Copiando… ${s.copiados} de ${s.total}`;
        else if (s.fase === 'conferindo') res.textContent = '⏳ Conferindo se copiou tudo…';
        else if (s.fase === 'erro') { res.textContent = '⚠️ ' + s.erro; bTrocar.disabled = bVer.disabled = false; return; }
        else if (s.fase === 'pronto') { res.textContent = '✅ Copiado e conferido! Religando na pasta nova…'; await post('/api/pasta/religar'); return esperarVoltar(res); }
      }
    };
  }

  // botão na barra lateral
  const nav = document.querySelector('nav.atalhos');
  if (nav) {
    const b = el('button'); b.id = 'abrirPasta'; b.title = 'Onde ficam as conversas, skills e arquivos da Claudete'; b.textContent = '📁 Pasta';
    nav.append(b);
    b.onclick = () => { p.hidden = false; carregar(); };
  }

  // ao abrir: se a pasta não estiver pronta, mostra a tela de bloqueio
  api('/api/pasta').then((j) => { if (j && !j.pronta) telaBloqueio(j); }).catch(() => {});
})();
