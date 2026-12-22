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
  function escolhedor(valorInicial, aoEscolher) {
    const box = el('div', 'pastaEscolher');
    box.innerHTML = `<div class="acoesLogin"><button class="chip" type="button">📁 Escolher pasta…</button>
      <input type="text" spellcheck="false" placeholder="ou cole aqui o caminho da pasta"></div>`;
    const [b, inp] = [box.querySelector('button'), box.querySelector('input')];
    inp.value = valorInicial || '';
    b.onclick = async () => {
      b.disabled = true; b.textContent = '⏳ Escolha na janela que abriu…';
      const r = await post('/api/pasta/janela');
      b.disabled = false; b.textContent = '📁 Escolher pasta…';
      if (r.ok) { inp.value = r.caminho; aoEscolher?.(); }
      else if (!r.cancelou) alert(r.erro || 'Não abriu a janela — cole o caminho no campo.');
    };
    if (aoEscolher) inp.onchange = () => aoEscolher();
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
      ${j.trancadas ? '<label class="offlineEscolha codigoChaves"><span><b>🔑 Código das suas chaves</b><small>É o código que veio com o seu instalador. Você digita só agora: depois as chaves e o login do Claude já ficam funcionando.</small><input type="text" placeholder="XXXX-XXXX-XXXX" autocomplete="off" spellcheck="false"></span></label>' : ''}
      ${primeira ? '<label class="offlineEscolha" hidden><input type="checkbox" checked><span><b>📴 Baixar as ferramentas para usar sem internet</b><small></small></span></label>' : ''}
      <div class="acoesLogin"><button class="chip${primeira ? ' on' : ''}" id="pastaUsar">✅ Usar esta pasta</button><span class="resLogin" id="pastaRes"></span></div>
      </div></div></div>`;
    document.body.append(t);
    const esc_ = escolhedor(primeira ? j.sugestao : '');
    t.querySelector('#pastaCampo').append(esc_.box);
    const res = t.querySelector('#pastaRes'), bUsar = t.querySelector('#pastaUsar');
    const codigo = t.querySelector('.codigoChaves input');
    const caixa = t.querySelector('.offlineEscolha:not(.codigoChaves)'), marca = caixa?.querySelector('input');
    if (caixa) OFFLINE.ver().then((s) => { // só aparece se existir para este computador
      if (!s?.suporta) return;
      caixa.querySelector('small').textContent = `${OFFLINE.EXPLICA} São uns ${OFFLINE.gb(s.total)}, baixados uma vez só, enquanto você já usa a Claudete. Se preferir, desmarque e baixe depois em ⚙️ Configurações.`;
      const nome = () => (bUsar.textContent = marca.checked ? '✅ Usar esta pasta e baixar' : '✅ Usar esta pasta');
      marca.onchange = nome; caixa.hidden = false; nome();
    });
    bUsar.onclick = async () => {
      bUsar.disabled = true;
      if (codigo && !codigo.disabled && codigo.value.trim()) { // em branco: entra sem as chaves e o app pede de novo depois
        res.textContent = '⏳ Abrindo as suas chaves…';
        const k = await post('/api/trancadas', { codigo: codigo.value });
        if (!k.ok) { bUsar.disabled = false; res.textContent = '⚠️ ' + (k.erro || 'Não consegui abrir as chaves'); codigo.focus(); return; }
        codigo.disabled = true; codigo.value = '✅ Chaves e login prontos';
      }
      res.textContent = '⏳ Conferindo a pasta…';
      const r = await post('/api/pasta/usar', { caminho: esc_.valor(), offline: !!caixa && !caixa.hidden && marca.checked });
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
        : 'Ainda no lugar de sempre (conversas ficam dentro do programa). Escolher uma pasta organiza tudo num lugar só.'}</p>
      ${j.ultimaTroca?.para === j.workdir ? `<p class="desc pastaMudou" style="-webkit-line-clamp:unset">✅ <b>Mudou de verdade</b> em ${new Date(j.ultimaTroca.quando).toLocaleString('pt-BR')}: ${j.ultimaTroca.arquivos} arquivos (${tamanho(j.ultimaTroca.bytes)}) copiados e conferidos.<br>A pasta antiga continua em <code>${esc(j.ultimaTroca.de)}</code>. Depois de conferir, pode apagar se quiser.</p>` : ''}
      <div class="acoesLogin"><button class="chip" id="pastaAbrir">📂 Abrir a pasta</button></div>`;
    box.append(a);
    a.querySelector('#pastaAbrir').onclick = () => post('/api/pasta/abrir');
    const c = el('div', 'skill');
    c.innerHTML = `<div class="topo"><b>🚚 Trocar de pasta</b></div>
      <p class="desc" style="-webkit-line-clamp:unset">Escolha o disco ou a pasta. Se for um disco inteiro, eu <b>crio a pasta Claudete</b> dentro dele. Depois clique no botão laranja: eu copio tudo, confiro arquivo por arquivo e passo a usar a nova. A antiga <b>não é apagada</b>.</p>
      <div id="pastaCampo2"></div>
      <div class="acoesLogin"><button class="chip on" id="pastaTrocar" hidden></button><span class="resLogin" id="pastaRes2"></span></div>`;
    box.append(c);
    let escolha = 0; const campo = escolhedor('', () => ver());
    c.querySelector('#pastaCampo2').append(campo.box);
    const res = c.querySelector('#pastaRes2'), bTrocar = c.querySelector('#pastaTrocar');
    async function ver() {
      const vez = ++escolha; bTrocar.hidden = true;
      if (!campo.valor()) { res.textContent = ''; return; }
      const v = await post('/api/pasta/validar', { caminho: campo.valor() });
      if (vez !== escolha) return;
      if (!v.ok) { res.textContent = '⚠️ ' + v.erro; return; }
      res.textContent = '⏳ Calculando…';
      const pr = await api('/api/pasta/previa').catch(() => null);
      if (vez !== escolha) return;
      if (!pr?.ok) { res.textContent = '⚠️ ' + (pr?.erro || 'não consegui calcular'); return; }
      res.innerHTML = `<b>Ainda não mudou.</b> Clique no botão para levar ${pr.arquivos} arquivos (${tamanho(pr.bytes)}).`;
      destino = v.caminho; bTrocar.textContent = '🚚 Mudar para ' + v.caminho; bTrocar.hidden = false;
    }
    let destino = '';
    bTrocar.onclick = async () => {
      bTrocar.disabled = true; res.textContent = '⏳ Começando…';
      const r = await post('/api/pasta/trocar', { caminho: destino });
      if (!r.ok) { bTrocar.disabled = false; res.textContent = '⚠️ ' + (r.erro || 'não começou'); return; }
      for (;;) {
        await espera(800);
        const s = (await api('/api/pasta').catch(() => ({}))).troca;
        if (!s) continue;
        if (s.fase === 'copiando') res.textContent = `⏳ Copiando… ${s.copiados} de ${s.total}`;
        else if (s.fase === 'conferindo') res.textContent = '⏳ Conferindo se copiou tudo…';
        else if (s.fase === 'erro') { res.textContent = '⚠️ ' + s.erro; bTrocar.disabled = false; return; }
        else if (s.fase === 'pronto') { res.textContent = '✅ Copiado e conferido! Religando na pasta nova…'; sessionStorage.pastaMudou = '1'; await post('/api/pasta/religar'); return esperarVoltar(res); }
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

  // instalador pessoal por cima de uma Claudete que já tinha pasta: pede só o código
  function pedirCodigo() {
    const t = el('div', 'painel');
    t.innerHTML = `<div class="caixaPainel" style="height:auto"><header><h2>🔑 Código das suas chaves</h2><button class="fecharPainel" title="Deixar para depois">✕</button></header><div class="listaSkills"><div class="skill">
      <p class="desc" style="-webkit-line-clamp:unset">Digite o código que veio com o seu instalador. É só uma vez.</p>
      <div class="acoesLogin"><input type="text" placeholder="XXXX-XXXX-XXXX" autocomplete="off" spellcheck="false"><button class="chip on">✅ Abrir as chaves</button><span class="resLogin"></span></div></div></div></div>`;
    document.body.append(t); t.querySelector('.fecharPainel').onclick = () => t.remove();
    const b = t.querySelector('.chip'), i = t.querySelector('input'), s = t.querySelector('.resLogin'); i.focus();
    i.onkeydown = (e) => { if (e.key === 'Enter') b.click(); };
    b.onclick = async () => { b.disabled = true; s.textContent = '⏳ Abrindo…'; const k = await post('/api/trancadas', { codigo: i.value }); b.disabled = false; s.textContent = k.ok ? '✅ Pronto!' : '⚠️ ' + (k.erro || 'Não abriu'); if (k.ok) setTimeout(() => location.reload(), 900); };
  }
  // ao abrir: se a pasta não estiver pronta, mostra a tela de bloqueio
  api('/api/pasta').then((j) => { if (j && !j.pronta) telaBloqueio(j); else if (j?.trancadas) pedirCodigo(); else if (sessionStorage.pastaMudou) { p.hidden = false; carregar(); } delete sessionStorage.pastaMudou; }).catch(() => {});
})();
