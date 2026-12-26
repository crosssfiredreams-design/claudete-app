// ---------- atalho: 🔴 Lives 24 h (usa $, el, esc do app.js) ----------
(() => {
  const botao = $('#abrirLives'), painel = el('div', 'painel'); painel.hidden = true;
  painel.innerHTML = `<div class="caixaPainel lvCaixa"><header><h2>🔴 Lives</h2><button class="lvNova">＋ Nova live</button><button class="fecharPainel" title="Fechar (Esc)">✕</button></header><div class="lvCorpo"></div></div>`;
  document.body.append(painel);
  const q = (s) => painel.querySelector(s), corpo = q('.lvCorpo');
  let dados = null, ficha = null, ultimo = '';
  const pedir = async (u, b) => {
    const r = await fetch(u, b ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) } : undefined), j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.erro || 'Reinicie a Claudete para carregar esta parte nova.');
    return j;
  };
  const FASE = { parada: '⚪ Parada', fila: '⏳ Na fila para preparar', preparando: '⏳ Preparando o vídeo', conectando: '🟡 Conectando…', 'no-ar': '🔴 Transmitindo', reconectando: '🟠 Religando…' };
  const tempo = (ms) => { const m = Math.max(0, Math.floor(ms / 60000)), d = Math.floor(m / 1440), h = Math.floor(m / 60) % 24; return d ? `${d} d ${h} h` : h ? `${h} h ${m % 60} min` : `${m} min`; };
  const hora = (t) => new Date(t).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
  const foto = (l) => (l.foto ? `<img src="${esc(l.foto)}" referrerpolicy="no-referrer" alt="">` : `<i>${esc(l.nome[0] || '?')}</i>`);

  function noBotao() {
    const ligadas = dados.lives.filter((l) => l.ligada), ar = ligadas.filter((l) => l.estado.fase === 'no-ar').length, ruim = ligadas.some((l) => l.estado.erro);
    botao.textContent = '🔴 Lives' + (ligadas.length ? ` · ${ar} de ${ligadas.length} no ar${ruim ? ' ⚠️' : ''}` : '');
  }
  function publico(p) {
    if (!p) return '👀 <b>…</b>';
    if (!p.aberta) return '👀 Não aparece para o público (fechada, não listada ou ainda não começou no YouTube)';
    return `👀 <b>${p.vendo == null ? '—' : p.vendo.toLocaleString('pt-BR')}</b> assistindo às ${new Date(p.quando).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`;
  }
  function desenhar() {
    if (ficha) return;
    const igual = JSON.stringify([dados.lives, Math.floor(Date.now() / 60000)]); if (igual === ultimo) return; ultimo = igual;
    const abertos = new Set([...corpo.querySelectorAll('details[open]')].map((d) => d.dataset.id)), rolagem = corpo.scrollTop;
    if (!dados.lives.length) { corpo.innerHTML = `<p class="nada">Nenhuma live ainda.<br>${window.CELULAR ? 'Crie a primeira no computador.' : 'Clique em “＋ Nova live”, escolha o canal e o vídeo que vai ficar repetindo.'}</p>`; return; }
    const ar = dados.lives.filter((l) => l.estado.fase === 'no-ar'), vendo = ar.reduce((s, l) => s + (l.estado.publico?.vendo || 0), 0);
    const mbps = dados.lives.filter((l) => l.ligada).reduce((s, l) => s + dados.qualidades[l.qualidade].mbps, 0);
    corpo.innerHTML = `<p class="lvResumo"><b>${ar.length}</b> no ar${ar.some((l) => l.estado.publico?.vendo != null) ? ` · <b>${vendo.toLocaleString('pt-BR')}</b> assistindo no total` : ''}${mbps ? ` · usando cerca de <b>${mbps} Mbps</b> de envio` : ''}</p>` + dados.lives.map((l) => {
      const e = l.estado, viva = e.fase === 'no-ar';
      return `<article class="lvCartao${viva ? ' noAr' : ''}" data-id="${esc(l.id)}"><div class="lvLinha">${foto(l)}<div class="lvNome"><b>${esc(l.nome)}</b><small title="${esc(l.nomeVideo)}">🎬 ${esc(l.nomeVideo)} · ${esc(dados.qualidades[l.qualidade].nome)}</small></div>
        <span class="lvFase${viva ? ' viva' : ''}">${e.fase === 'parada' && e.pronto ? '⚪ Pronta para iniciar' : FASE[e.fase] || ''}${e.fase === 'preparando' ? ` ${e.pct || 0}%` : ''}</span></div>
        ${e.fase === 'preparando' ? `<div class="lvTrilho"><i style="width:${e.pct || 0}%"></i></div>` : ''}
        ${e.noAr ? `<div class="lvDados"><span>⏱️ No ar há <b>${tempo(Date.now() - e.noAr)}</b></span><span>${publico(e.publico)}</span><span>🔁 Quedas: <b>${e.quedas || 0}</b></span></div>` : ''}
        ${e.erro ? `<p class="lvErro">⚠️ ${esc(e.erro)}</p>` : ''}
        <div class="lvAcoes">${l.ligada ? '<button class="lvBotao lvParar">⏹ Parar</button>' : '<button class="lvBotao lvForte lvIniciar">▶ Iniciar live</button>'}<button class="lvBotao lvMudar">⚙️ Mudar</button>${l.ligada ? '' : '<button class="lvBotao lvApagar">Tirar da lista</button>'}${e.publico?.video ? `<a href="https://www.youtube.com/watch?v=${esc(e.publico.video)}" target="_blank" rel="noopener">Ver no YouTube</a>` : ''}</div>
        ${e.historico?.length ? `<details data-id="${esc(l.id)}"${abertos.has(l.id) ? ' open' : ''}><summary>O que aconteceu</summary>${e.historico.map((h) => `<p>${hora(h.quando)} · ${esc(h.texto)}</p>`).join('')}</details>` : ''}</article>`;
    }).join('');
    corpo.scrollTop = rolagem;
  }
  corpo.addEventListener('click', async (ev) => {
    const b = ev.target.closest('.lvCartao .lvAcoes button'); if (!b) return;
    const l = dados.lives.find((x) => x.id === b.closest('.lvCartao').dataset.id);
    if (b.matches('.lvMudar')) return abrirFicha(l);
    const [rota, pergunta] = b.matches('.lvIniciar') ? ['ligar', `Iniciar a live no canal ${l.nome}?\n\nEla aparece para o público do jeito que estiver no YouTube Studio (pública, não listada ou privada).`]
      : b.matches('.lvParar') ? ['desligar', `Parar a live do canal ${l.nome}?`] : ['apagar', `Tirar ${l.nome} da lista de lives?\n\nO vídeo não é apagado.`];
    if (!confirm(pergunta)) return;
    b.disabled = true;
    try { await pedir('/api/lives/' + rota, { id: l.id }); } catch (e) { alert(e.message); }
    ultimo = ''; atualizar();
  });

  function abrirFicha(l) {
    ficha = l || {}; const canais = dados.canais, nova = !l; let video = l?.video || '';
    q('.lvNova').hidden = true;
    corpo.innerHTML = `<form class="lvForm">
      <label>📺 Canal<select name="arroba"><option value="">Escolha…</option>${canais.map((c) => `<option value="${esc(c.arroba)}">${esc(c.nome)}</option>`).join('')}<option value="outro">Outro canal (escrever o @)…</option></select></label>
      <label class="lvOutro" hidden>🔎 @ do canal<input name="outro" autocomplete="off" autocapitalize="off" placeholder="ex.: @meucanal"></label>
      <div class="lvCampo">🎬 Vídeo que fica repetindo<br><button type="button" class="lvBotao lvVideo">📁 Escolher vídeo…</button><small class="lvQual"></small></div>
      <label>✨ Qualidade<select name="qualidade">${Object.entries(dados.qualidades).map(([k, x]) => `<option value="${k}">${esc(x.nome)} (${x.mbps} Mbps de envio)</option>`).join('')}</select><small>A Claudete faz uma cópia do vídeo pronta para live, ao lado do original. Ela ocupa de 3 a 6 GB por hora de vídeo.</small></label>
      <label>🔑 Chave de transmissão<input name="chave" type="password" autocomplete="off" placeholder="${nova ? 'cole aqui' : 'já está guardada (cole outra só para trocar)'}"><small>No YouTube Studio, já no canal certo: Criar → Transmitir ao vivo → Transmissão → copiar “Chave de transmissão”. Lá também ficam o título, a capa e se a live é pública. Deixe ligado “Iniciar automaticamente” e desligado “Parar automaticamente”. A chave fica só neste computador: não mande para ninguém.</small></label>
      <p class="lvErro" hidden></p><div class="lvAcoes"><button class="lvBotao lvForte">Salvar</button><button type="button" class="lvBotao lvVoltar">Voltar</button></div>${l?.ligada ? '<small>Esta live está ligada: trocar o vídeo ou a chave faz ela religar.</small>' : ''}</form>`;
    const f = q('.lvForm'), falha = (t) => { const p = f.querySelector('.lvErro'); p.hidden = !t; p.textContent = '⚠️ ' + t; };
    const qual = () => (q('.lvQual').textContent = video || 'Nenhum vídeo escolhido.'); qual();
    f.arroba.value = l?.arroba || (canais.length ? '' : 'outro');
    const outro = () => (q('.lvOutro').hidden = f.arroba.value !== 'outro'); f.arroba.onchange = outro; outro();
    f.qualidade.value = l?.qualidade || 'boa';
    q('.lvVoltar').onclick = voltar;
    q('.lvVideo').onclick = async (e) => {
      const b = e.target, t = b.textContent; b.disabled = true; b.textContent = '⏳ Escolha na janela que abriu…'; falha('');
      try { const r = await pedir('/api/lives/janela', {}); if (r.ok) { video = r.caminho; if (b.isConnected) qual(); } else if (!r.cancelou) falha(r.erro); } catch (x) { falha(x.message); }
      b.disabled = false; b.textContent = t;
    };
    f.onsubmit = async (e) => {
      e.preventDefault();
      try { await pedir('/api/lives/salvar', { id: l?.id, arroba: f.arroba.value, outro: f.outro.value, video, qualidade: f.qualidade.value, chave: f.chave.value }); voltar(); } catch (x) { falha(x.message); }
    };
  }
  function voltar() { ficha = null; ultimo = ''; q('.lvNova').hidden = false; atualizar(); }

  async function atualizar() {
    try { dados = await pedir('/api/lives'); noBotao(); if (!painel.hidden) desenhar(); }
    catch (e) { if (!painel.hidden && !ficha) { ultimo = ''; corpo.innerHTML = `<p class="nada">Não consegui abrir as lives.<br>${esc(e.message)}</p>`; } }
  }
  const fechar = () => { painel.hidden = true; ficha = null; };
  botao.onclick = () => { painel.hidden = false; voltar(); };
  q('.lvNova').onclick = () => dados && abrirFicha(); q('.fecharPainel').onclick = fechar;
  painel.onclick = (e) => { if (e.target === painel && !ficha) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !painel.hidden) fechar(); });
  setInterval(() => { if (!painel.hidden && !document.hidden) atualizar(); }, 2000);
  setInterval(() => { if (painel.hidden && !document.hidden) atualizar(); }, 20000); atualizar(); // o botão da lateral mostra quantas estão no ar
})();
