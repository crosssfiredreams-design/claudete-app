// ---------- atalho: Skills (usa $, el, esc, api, ajustar do app.js) ----------
(() => {
  const painel = el('div', 'painel'); painel.hidden = true;
  painel.innerHTML = `<div class="caixaPainel">
    <header><h2>🧩 Skills</h2><input id="buscaSkill" placeholder="Buscar skill…"><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div class="secoes">
      <button data-secao="ferramenta"><span class="ic">🛠️</span><span><b>Ferramentas da Claudete</b><small>o que faz a Claudete funcionar: ver, ouvir, apoio</small></span><em></em></button>
      <button data-secao="criacao"><span class="ic">🎨</span><span><b>Minhas skills de criação</b><small>vídeos, criativos, copy, edição…</small></span><em></em></button>
      <button data-secao="conta"><span class="ic">☁️</span><span><b>Da conta claude.ai</b><small>sincronizadas; só se apagam no site</small></span><em></em></button>
    </div>
    <div id="listaSkills" class="listaSkills">Carregando…</div>
    <div id="verSkill" class="verSkill" hidden><div class="barra"><button class="voltar">‹ Voltar</button><b></b></div><pre></pre></div>
  </div>`;
  document.body.append(painel);
  let skills = [];
  const ORIGEM = { Projeto: 'Deste projeto (meu-ambiente)', Pessoal: 'Pessoais (valem em todas as pastas)', Conta: 'Da sua conta Claude (plugins)' };
  const tam = (b) => (b > 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' KB');

  // seção de cada skill: ferramentas (infraestrutura da Claudete) x criação. Padrão abaixo; o usuário pode mover e fica salvo.
  const FERRAMENTAS_PADRAO = ['ver-ouvir'];
  const CHAVE = 'claudete-secoes-skills';
  const escolhas = JSON.parse(localStorage.getItem(CHAVE) || '{}');
  const chaveDe = (s) => `${s.origem}:${s.plugin || ''}:${s.nome}`;
  const secaoDe = (s) => (s.origem === 'Conta' ? 'conta'
    : escolhas[chaveDe(s)] || (FERRAMENTAS_PADRAO.includes(s.nome) ? 'ferramenta' : 'criacao'));
  let secao = localStorage.getItem(CHAVE + '-aba') || 'criacao';
  const nomeSecao = { ferramenta: 'Ferramentas', criacao: 'Criação' };
  function trocarAba(nova) {
    secao = nova; localStorage.setItem(CHAVE + '-aba', nova);
    painel.querySelectorAll('.secoes button').forEach((b) => b.classList.toggle('ativa', b.dataset.secao === nova));
    desenhar();
  }
  painel.querySelectorAll('.secoes button').forEach((b) => (b.onclick = () => trocarAba(b.dataset.secao)));

  function desenhar() {
    const q = $('#buscaSkill').value.toLowerCase(), box = $('#listaSkills'); box.innerHTML = '';
    for (const b of painel.querySelectorAll('.secoes button'))
      b.querySelector('em').textContent = skills.filter((s) => secaoDe(s) === b.dataset.secao).length;
    const lista = skills.filter((s) => secaoDe(s) === secao && (s.nome + ' ' + s.descricao + ' ' + (s.plugin || '')).toLowerCase().includes(q));
    if (!lista.length) {
      box.innerHTML = `<p class="nada">${q ? 'Nenhuma skill encontrada nesta seção.' : 'Nenhuma skill nesta seção ainda.<br>Use o botão ⇄ numa skill da outra seção para trazê-la para cá.'}</p>`;
      return;
    }
    const contagem = {};
    for (const s of skills) contagem[s.nome] = (contagem[s.nome] || 0) + 1;
    let grupo = '';
    for (const s of lista) {
      if (secao === 'conta' && !grupo) {
        grupo = 'Conta';
        box.append(el('p', 'avisoConta', 'Estas vêm da sua conta e se sincronizam sozinhas. Para apagar de vez: claude.ai → Settings → Capabilities → Skills. Aqui dá para usar, ver e baixar.'));
      } else if (secao !== 'conta' && s.origem !== grupo) { grupo = s.origem; box.append(el('div', 'grupoSkill', ORIGEM[grupo] || grupo)); }
      const plug = s.plugin && s.plugin !== s.nome ? s.plugin : '';
      const c = el('div', 'skill');
      const outras = skills.filter((x) => x.nome === s.nome && x !== s).map((x) => x.origem).join(', ');
      c.innerHTML = `<div class="topo"><b>${esc(s.nome)}</b>${plug ? `<span class="tag">${esc(plug)}</span>` : ''}
        ${contagem[s.nome] > 1 ? `<span class="tag dup" title="Existe outra skill com este nome em: ${esc(outras)}. As duas podem estar diferentes.">duplicada</span>` : ''}
        <span class="info">${s.arquivos} arquivo${s.arquivos > 1 ? 's' : ''} · ${tam(s.bytes)}</span></div>
        <p class="desc" title="Clique para ler tudo">${esc(s.descricao || 'Sem descrição.')}</p>
        <div class="botoes"><button class="usar">Usar</button><button class="ver">Ver instruções</button>
        <a class="baixar" href="/api/skills/baixar?id=${s.id}" download>⬇ Baixar .zip</a>
        ${s.origem === 'Conta' ? '' : `<button class="mover" title="Mover para ${secaoDe(s) === 'ferramenta' ? nomeSecao.criacao : nomeSecao.ferramenta}">⇄ ${secaoDe(s) === 'ferramenta' ? nomeSecao.criacao : nomeSecao.ferramenta}</button>`}
        <button class="apagar" title="${s.origem === 'Conta' ? 'Skill da sua conta: se apaga em claude.ai' : 'Mover para a Lixeira do Mac'}">🗑</button>
        <span class="pasta" title="${esc(s.pasta)}">${esc(s.pasta)}</span></div>`;
      c.querySelector('.desc').onclick = (e) => e.currentTarget.classList.toggle('aberta');
      c.querySelector('.usar').onclick = () => {
        fechar(); const t = $('#entrada');
        t.value = `Use a skill ${plug ? plug + ':' : ''}${s.nome}: ` + t.value; ajustar(); t.focus();
      };
      if (c.querySelector('.mover')) c.querySelector('.mover').onclick = () => {
        escolhas[chaveDe(s)] = secaoDe(s) === 'ferramenta' ? 'criacao' : 'ferramenta';
        localStorage.setItem(CHAVE, JSON.stringify(escolhas)); desenhar();
      };
      c.querySelector('.apagar').onclick = async () => {
        if (s.origem === 'Conta') {
          alert(`"${s.nome}" vem da sua conta Claude (claude.ai). Se eu apagar só daqui do Mac, ela volta sozinha na próxima sincronização.\n\n`
            + 'Para apagar de vez: claude.ai → Settings → Capabilities → Skills → nos três pontinhos da skill, Delete.\n\n'
            + 'Dica: baixe o .zip antes, se quiser guardar uma cópia.');
          return;
        }
        if (!confirm(`Apagar a skill "${s.nome}"?\n\nEla vai para a Lixeira do Mac (dá para recuperar de lá).\nPasta: ${s.pasta}`)) return;
        const r = await fetch('/api/skills/apagar?id=' + s.id, { method: 'POST' });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) return alert('Não consegui apagar: ' + (j.erro || r.status));
        skills = skills.filter((x) => x !== s); desenhar();
      };
      c.querySelector('.ver').onclick = async () => {
        const v = $('#verSkill'); v.querySelector('b').textContent = s.nome; v.querySelector('pre').textContent = 'Carregando…';
        $('#listaSkills').hidden = true; v.hidden = false;
        v.querySelector('pre').textContent = await (await fetch('/api/skills/ver?id=' + s.id)).text();
      };
      box.append(c);
    }
  }
  async function abrir() {
    painel.hidden = false; $('#verSkill').hidden = true; $('#listaSkills').hidden = false; $('#buscaSkill').focus();
    try {
      skills = await api('/api/skills');
      if (!Array.isArray(skills)) throw new Error(skills.erro || 'resposta inválida');
      trocarAba(secao);
    } catch (e) {
      $('#listaSkills').innerHTML = `<p class="nada">Não consegui listar as skills (${esc(e.message)}).<br>Reinicie a Claudete para carregar a parte nova do servidor.</p>`;
    }
  }
  const fechar = () => (painel.hidden = true);
  $('#abrirSkills').onclick = abrir;
  $('#buscaSkill').oninput = desenhar;
  painel.querySelector('.fecharPainel').onclick = fechar;
  painel.querySelector('.voltar').onclick = () => { $('#verSkill').hidden = true; $('#listaSkills').hidden = false; };
  painel.onclick = (e) => { if (e.target === painel) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !painel.hidden) fechar(); });
})();
