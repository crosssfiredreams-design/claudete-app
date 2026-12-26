// ---------- atalho: 📺 Canais do YouTube (usa $, el, esc, ajustar do app.js) ----------
(() => {
  const painel = el('div', 'painel'); painel.hidden = true;
  painel.innerHTML = `<div class="caixaPainel ytCaixa">
    <header><h2>📺 Canais</h2><span class="ytEstado"></span><button class="ytLer ytEntrar" title="Abrir o navegador da Claudete para entrar na sua conta do YouTube">🔐 Entrar na conta</button><button class="ytLer ytBuscar" title="Buscar no YouTube os canais da conta">↻ Buscar canais</button><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div class="ytCorpo"><nav class="ytLista"></nav><section class="ytCanal"></section></div></div>`;
  document.body.append(painel);
  const q = (s) => painel.querySelector(s), box = q('.ytCanal');
  const TIPO = { pronto: '🟢 Pronto', falta: '🟡 Falta', programado: '📅 Programado', publicado: '✅ Postado', atrasado: '⚠️ Devia ter saído, confira', oculto: '🔒 No canal, fechado ao público', rascunho: '📝 Rascunho no YouTube', parecido: '⚠️ Pode já estar no canal', conferir: '❔ Conferir no YouTube' };
  const CATEGORIAS = ['Animais', 'Automóveis', 'Ciência e tecnologia', 'Comédia', 'Educação', 'Entretenimento', 'Esportes', 'Filme e animação', 'Instruções e estilo', 'Jogos', 'Música', 'Notícias e política', 'Pessoas e blogs', 'Sem fins lucrativos e ativismo', 'Viagens e eventos']; // nomes iguais aos do YouTube
  let dados = { canais: [] }, atual = localStorage.getItem('claudete-canal') || '', filtro = 'todos', vigia = null, ficha = false, vez = 0, vista = 'videos', medida = 'ficaram', formato = 'short', ultimo = '';
  const pedir = async (u, corpo) => {
    const r = await fetch(u, corpo ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) } : undefined), j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.erro || 'Reinicie a Claudete para carregar esta parte nova.');
    return j;
  };
  const canal = () => dados.canais.find((c) => c.arroba === atual);
  const foto = (c) => (c.foto ? `<img src="${esc(c.foto)}" referrerpolicy="no-referrer" alt="">` : `<i>${esc(c.nome[0] || '?')}</i>`);

  function desenharLista() {
    const t = dados.trabalho, lendo = t?.rodando || dados.ocupado;
    q('.ytEstado').textContent = t?.rodando ? '⏳ ' + t.texto : dados.ocupado ? '⏳ Opera ocupado: ' + dados.ocupado : t?.erro ? '⚠️ ' + t.erro : t?.aviso ? '👉 ' + t.aviso : '';
    painel.querySelectorAll('.ytLer, .ytConferir').forEach((b) => (b.disabled = !!lendo));
    const nav = q('.ytLista'); nav.innerHTML = '';
    for (const c of [...dados.canais].sort((a, b) => !!b.pasta - !!a.pasta)) {
      const b = el('button', c.arroba === atual ? 'ativo' : '');
      b.innerHTML = `${foto(c)}<span><b>${esc(c.nome)}</b><small>${c.pasta ? '📁 pasta ligada' : 'sem pasta ainda'}</small></span>`;
      b.onclick = () => { atual = c.arroba; localStorage.setItem('claudete-canal', atual); ficha = false; filtro = 'todos'; formato = 'short'; desenharLista(); abrirCanal(); };
      nav.append(b);
    }
  }

  const abas = () => `<div class="ytAbas" role="tablist">${[['videos', '🎬 Vídeos'], ['numeros', '📊 Desempenho']].map(([k, n]) => `<button role="tab" data-vista="${k}" aria-selected="${vista === k}">${n}</button>`).join('')}</div>`;
  const ligarAbas = () => box.querySelectorAll('.ytAbas button').forEach((b) => (b.onclick = () => { vista = b.dataset.vista; abrirCanal(); }));

  async function abrirCanal(quieto) { // quieto = conferência automática: só redesenha se algo mudou
    const c = canal(), minha = quieto ? vez : ++vez;
    if (!c) { box.innerHTML = `<p class="nada">${dados.canais.length ? 'Escolha um canal.' : 'Para começar:<br>1. Clique em “🔐 Entrar na conta” e entre na sua conta do Google.<br>2. Volte aqui e clique em “↻ Buscar canais”.<br><br>Precisa do Opera GX ou do Google Chrome instalado. A senha fica só no Google: a Claudete não vê.'}</p>`; return; }
    if (ficha) return desenharFicha(c);
    if (vista === 'numeros') return desenharNumeros(c, minha);
    let r; try { r = await pedir('/api/canais/videos?canal=' + encodeURIComponent(c.arroba)); } catch (e) { if (quieto) return; r = { videos: [], aviso: e.message }; }
    if (minha !== vez) return;
    const igual = JSON.stringify(r); if (quieto && igual === ultimo) return; ultimo = igual;
    const rolagem = quieto ? box.scrollTop : 0;
    const conta = (t) => r.videos.filter((v) => v.situacao.tipo === t).length, prontos = r.videos.filter((v) => v.situacao.tipo === 'pronto');
    box.innerHTML = `<div class="ytTopo">${foto(c)}<div><b>${esc(c.nome)}</b><small>${esc(c.arroba)} · ${r.conferido ? 'conferido no YouTube em ' + new Date(r.conferido).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : 'ainda não conferido no YouTube'}</small></div>
      <span class="ytBotoes"><button class="ytConferir">↻ Conferir no YouTube</button><button class="ytFicha">⚙️ Ficha</button></span></div>
      ${r.aviso ? `<p class="avisoConta">${esc(r.aviso)}</p>` : ''}${abas()}${c.pasta ? '' : '<div class="ytBotoes"><button class="ytEscolher">📁 Escolher pasta…</button><span></span></div>'}
      <div class="ytFiltros"></div>
      ${prontos.length ? `<div class="ytProgramar"><span><b>${prontos.length}</b> ${prontos.length > 1 ? 'vídeos prontos' : 'vídeo pronto'} para programar</span><button>📅 Programar</button></div>` : ''}
      <div class="ytVideos"></div>`;
    ligarAbas();
    q('.ytConferir').onclick = () => sincronizar(c.arroba); q('.ytConferir').disabled = !!(dados.trabalho?.rodando || dados.ocupado);
    if (!c.pasta) q('.ytEscolher').onclick = (e) => escolherPasta(c, e.target, async (pasta) => {
      Object.assign(c, await pedir('/api/canais/ficha?canal=' + encodeURIComponent(c.arroba), { pasta, playlist: c.playlist, tags: (c.tags || []).join(', '), categoria: c.categoria })); desenharLista(); abrirCanal();
    }, (erro) => (e.target.nextElementSibling.textContent = '⚠️ ' + erro));
    q('.ytFicha').onclick = () => { ficha = true; abrirCanal(); };
    if (prontos.length) q('.ytProgramar button').onclick = () => { // só escreve o pedido: a pessoa lê e envia
      const n = prontos.map((v) => '#' + v.n).reverse(), t = $('#entrada');
      fechar(); t.value = `Programe no canal ${c.nome} (${c.arroba}) os vídeos prontos: ${n.join(', ')}. Antes de enviar, me mostre os títulos e as datas.\n(Pasta: ${c.pasta} · id do canal: ${c.id || "confira no YouTube"} · ferramenta: ${dados.ferramenta}, as instruções estão no começo do arquivo.)`; ajustar(); t.focus();
    };
    if (filtro !== 'todos' && !conta(filtro)) filtro = 'todos'; // o último “Programado” pode ter acabado de sair
    const fs = q('.ytFiltros');
    for (const t of ['todos', ...Object.keys(TIPO)]) {
      const n = t === 'todos' ? r.videos.length : conta(t); if (!n) continue;
      const b = el('button', t === filtro ? 'ativo' : '', `${t === 'todos' ? 'Todos' : TIPO[t]} (${n})`);
      b.onclick = () => { filtro = t; [...fs.children].forEach((x) => x.classList.toggle('ativo', x === b)); mostrar(); }; fs.append(b);
    }
    const mostrar = () => {
      const l = q('.ytVideos'); l.innerHTML = '';
      for (const v of r.videos.filter((x) => filtro === 'todos' || x.situacao.tipo === filtro)) {
        const s = v.situacao, d = el('details', 'ytVideo');
        d.innerHTML = `<summary><img loading="lazy" src="/api/canais/capa?canal=${encodeURIComponent(c.arroba)}&n=${v.n}" alt=""><span class="ytTexto"><b>${esc(v.titulo || v.nome)}</b>
          <small>#${v.n} · ${esc(v.nome)}</small></span><em class="yt-${s.tipo}">${TIPO[s.tipo]}${s.tipo === 'falta' ? ': ' + esc(v.falta.join(', ')) : s.quando ? '<br>' + esc(s.quando) : ''}</em></summary><pre>${esc(v.descricao || 'Sem descrição.')}</pre>`;
        d.querySelector('img').onerror = (e) => (e.target.style.visibility = 'hidden');
        l.append(d);
      }
    };
    mostrar(); box.scrollTop = rolagem;
  }

  // ---------- 📊 desempenho ----------
  const CEDO = 300; // com menos visualizações que isso a porcentagem ainda balança muito
  const MEDIDA = {
    ficaram: { nome: 'Ficaram assistindo', meta: 74, sub: 'De cada 100 pessoas que viram o Short aparecer, quantas ficaram em vez de passar para o próximo.' },
    assistido: { nome: 'Quanto assistiram', sub: 'Parte do vídeo que as pessoas assistem, em média. Passa de 100% quando elas veem de novo.' },
    views: { nome: 'Visualizações', sub: 'Total desde a publicação.' },
  };
  const br = (n) => n.toLocaleString('pt-BR'), tempo = (s) => (s == null ? '—' : `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`), pct = (n) => (n == null ? '—' : br(n) + '%');
  const semTags = (t) => t.replace(/(\s+#(?!\d+(\s|$))[^\s#]+)+$/u, '');
  async function desenharNumeros(c, minha) {
    let r; try { r = await pedir('/api/canais/numeros?canal=' + encodeURIComponent(c.arroba)); } catch (e) { r = { videos: [], aviso: e.message }; }
    if (minha !== vez) return;
    box.innerHTML = `<div class="ytTopo">${foto(c)}<div><b>${esc(c.nome)}</b><small>${esc(c.arroba)} · ${r.quando ? 'números lidos em ' + new Date(r.quando).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : 'números ainda não lidos'}</small></div>
      <span class="ytBotoes"><button class="ytConferir ytNumeros">↻ Atualizar números</button></span></div>${r.aviso ? `<p class="avisoConta">${esc(r.aviso)}</p>` : ''}${abas()}<div class="ytGrafico"></div>`;
    ligarAbas();
    q('.ytNumeros').onclick = () => sincronizar(c.arroba, true); q('.ytNumeros').disabled = !!(dados.trabalho?.rodando || dados.ocupado);
    const g = q('.ytGrafico');
    if (!r.videos.length) { g.innerHTML = `<p class="nada">${r.publicos ? 'Clique em “↻ Atualizar números” para buscar a retenção dos vídeos no YouTube.<br>Leva de 1 a 3 minutos.' : 'Este canal ainda não tem vídeo postado na última conferência.<br>Os números aparecem aqui depois que os vídeos forem ao ar.'}</p>`; return; }
    if (!r.videos.some((v) => v.tipo === formato)) formato = r.videos[0].tipo;
    const desenhar = () => {
      const tipos = ['short', 'longo'].filter((t) => r.videos.some((v) => v.tipo === t)), opcoes = Object.keys(MEDIDA).filter((k) => k !== 'ficaram' || formato === 'short');
      const qual = opcoes.includes(medida) ? medida : 'assistido', m = MEDIDA[qual], meta = formato === 'short' ? m.meta : null;
      const todos = r.videos.filter((v) => v.tipo === formato), ordem = (l) => l.sort((a, b) => (b[qual] ?? -1) - (a[qual] ?? -1));
      const cedo = (v) => qual !== 'views' && ((v.views ?? 0) < CEDO || v[qual] == null), firmes = ordem(todos.filter((v) => !cedo(v))), novos = ordem(todos.filter(cedo));
      const max = qual === 'views' ? Math.max(1, ...todos.map((v) => v.views || 0)) : Math.max(100, ...todos.map((v) => v[qual] || 0));
      const bateu = firmes.filter((v) => meta && v[qual] >= meta).length, valor = (v) => (qual === 'views' ? (v.views == null ? '—' : br(v.views)) : pct(v[qual]));
      const linha = (v, novo) => `<button class="ytBarra${novo ? ' cedo' : meta && v[qual] < meta ? ' abaixo' : ''}" data-id="${esc(v.id)}"><span class="ytNome">${esc(semTags(v.titulo))}</span><span class="ytTrilho">${meta ? `<i class="ytMeta" style="left:${(meta / max) * 100}%"></i>` : ''}<i class="ytCheia" style="width:${((v[qual] || 0) / max) * 100}%"></i></span><span class="ytValor">${valor(v)}</span></button>`;
      g.innerHTML = `<div class="ytFiltros">${tipos.length > 1 ? tipos.map((t) => `<button data-formato="${t}" class="${t === formato ? 'ativo' : ''}">${t === 'short' ? 'Shorts' : 'Longos'}</button>`).join('') + '<span class="ytRisco"></span>' : ''}${opcoes.map((k) => `<button data-medida="${k}" class="${k === qual ? 'ativo' : ''}">${MEDIDA[k].nome}</button>`).join('')}</div>
        <p class="ytSub">${m.sub}${meta && firmes.length ? `<br><b>${bateu} de ${firmes.length}</b> ${bateu === 1 ? 'chegou' : 'chegaram'} à meta de ${meta}% (o risco em cada barra).` : ''}</p>
        <div class="ytBarras">${firmes.map((v) => linha(v)).join('')}</div>
        ${novos.length ? `<p class="ytSub ytCedo"><b>Ainda é cedo</b>: o YouTube não mostra o número ou o vídeo tem menos de ${CEDO} visualizações, e a porcentagem pode mudar muito.</p><div class="ytBarras">${novos.map((v) => linha(v, true)).join('')}</div>` : ''}
        <details class="ytTabela"><summary>Ver em tabela</summary><div><table><thead><tr><th>Vídeo</th><th>Visualizações</th>${formato === 'short' ? '<th>Ficaram</th>' : ''}<th>Assistido</th><th>Duração</th><th>Gostei</th><th>Inscritos</th></tr></thead><tbody>${[...firmes, ...novos].map((v) => `<tr><td>${esc(semTags(v.titulo))}</td><td>${v.views == null ? '—' : br(v.views)}</td>${formato === 'short' ? `<td>${pct(v.ficaram)}</td>` : ''}<td>${pct(v.assistido)}</td><td>${tempo(v.duracao)}</td><td>${v.gostei == null ? '—' : br(v.gostei)}</td><td>${v.inscritos == null ? '—' : br(v.inscritos)}</td></tr>`).join('')}</tbody></table></div></details><div class="ytDica" hidden></div>`;
      g.querySelectorAll('[data-formato]').forEach((b) => (b.onclick = () => { formato = b.dataset.formato; desenhar(); }));
      g.querySelectorAll('[data-medida]').forEach((b) => (b.onclick = () => { medida = b.dataset.medida; desenhar(); }));
      const dica = g.querySelector('.ytDica');
      g.querySelectorAll('.ytBarra').forEach((b) => {
        const v = todos.find((x) => x.id === b.dataset.id);
        const ver = () => {
          const campos = [v.dia && ['Postado em', new Date(v.dia).toLocaleDateString('pt-BR')], ['Visualizações', v.views == null ? '—' : br(v.views)], formato === 'short' && ['Ficaram assistindo', pct(v.ficaram)], ['Quanto assistiram', pct(v.assistido) + (v.media ? ` (${tempo(v.media)}${v.duracao ? ' de ' + tempo(v.duracao) : ''})` : '')], v.inscritos != null && ['Inscritos', br(v.inscritos)]];
          dica.innerHTML = `<b>${esc(semTags(v.titulo))}</b>` + campos.filter(Boolean).map(([k, x]) => `<span>${k}<em>${x}</em></span>`).join('');
          dica.hidden = false; const a = b.getBoundingClientRect(), p = g.getBoundingClientRect(), alto = dica.offsetHeight, cabe = a.bottom + alto + 8 < box.getBoundingClientRect().bottom;
          dica.style.top = (cabe ? a.bottom - p.top + 4 : a.top - p.top - alto - 4) + 'px';
        };
        b.onmouseenter = b.onfocus = b.onclick = ver; b.onmouseleave = b.onblur = () => (dica.hidden = true);
      });
    };
    desenhar();
  }

  // abre a janela do computador para escolher ou criar a pasta
  async function escolherPasta(c, b, pronto, falhou) {
    const nome = b.textContent; b.disabled = true; b.textContent = '⏳ Escolha na janela que abriu…';
    try { const r = await pedir('/api/canais/janela?canal=' + encodeURIComponent(c.arroba), {}); if (r.ok) { if (b.isConnected) await pronto(r.caminho); } else if (!r.cancelou) falhou(r.erro); }
    catch (e) { falhou(e.message); }
    b.disabled = false; b.textContent = nome;
  }

  function desenharFicha(c) {
    box.innerHTML = `<div class="ytTopo">${foto(c)}<div><b>${esc(c.nome)}</b><small>${esc(c.arroba)}</small></div></div>
      <form class="ytForm"><label for="ytPasta">📁 Pasta dos vídeos prontos</label><div class="ytPasta"><button type="button" class="ytEscolher">📁 Escolher pasta…</button><input id="ytPasta" name="pasta" placeholder="nenhuma pasta escolhida"><small>A janela também cria pasta nova. Uma pasta por vídeo: “33 - Nome”, com o vídeo, a descrição (.txt) e a capa.</small></div>
      <label>🎞️ Playlist<input name="playlist" placeholder="Nome igual ao do YouTube (pode ficar vazio)"></label>
      <label>🏷️ Tags que entram em todo vídeo<input name="tags" placeholder="separadas por vírgula"></label>
      <label>🗂️ Categoria<select name="categoria"><option value="">A do YouTube (Pessoas e blogs)</option>${CATEGORIAS.map((x) => `<option>${x}</option>`).join('')}</select></label>
      <p class="avisoConta">🕘 Igual em todos os canais: Shorts todo dia às 9h, vídeo longo na quarta às 9h, sempre “não é conteúdo para crianças”.</p>
      <div class="ytBotoes"><button class="ytSalvar">Salvar</button><button type="button" class="ytVoltar">Voltar</button><span></span></div></form>`;
    const f = q('.ytForm'); f.pasta.value = c.pasta || ''; f.playlist.value = c.playlist || ''; f.tags.value = (c.tags || []).join(', '); f.categoria.value = c.categoria || '';
    q('.ytEscolher').onclick = (e) => escolherPasta(c, e.target, (pasta) => { f.pasta.value = pasta; f.requestSubmit(); }, (erro) => (f.querySelector('.ytBotoes span').textContent = '⚠️ ' + erro)); // confirmou na janela = já salva
    q('.ytVoltar').onclick = () => { ficha = false; abrirCanal(); };
    f.onsubmit = async (e) => {
      e.preventDefault();
      try { Object.assign(c, await pedir('/api/canais/ficha?canal=' + encodeURIComponent(c.arroba), { pasta: f.pasta.value, playlist: f.playlist.value, tags: f.tags.value, categoria: f.categoria.value })); ficha = false; desenharLista(); abrirCanal(); }
      catch (x) { f.querySelector('.ytBotoes span').textContent = '⚠️ ' + x.message; }
    };
  }

  async function sincronizar(arroba, numeros) {
    try { await pedir('/api/canais/sincronizar', { canal: arroba, numeros }); await carregar(); vigiar(); } catch (e) { q('.ytEstado').textContent = '⚠️ ' + e.message; }
  }
  async function carregar() {
    dados = await pedir('/api/canais');
    if (!canal()) atual = (dados.canais.find((c) => c.pasta) || dados.canais[0] || {}).arroba || '';
    desenharLista();
  }
  function vigiar() { // acompanha a leitura até terminar
    clearInterval(vigia);
    vigia = setInterval(async () => { if (painel.hidden) return clearInterval(vigia); try { await carregar(); } catch {} if (!dados.trabalho?.rodando && !dados.ocupado) { clearInterval(vigia); if (!ficha) abrirCanal(); } }, 2500);
  }
  async function abrir() {
    painel.hidden = false; ficha = false;
    try { await carregar(); await abrirCanal(); if (dados.trabalho?.rodando || dados.ocupado) vigiar(); }
    catch (e) { box.innerHTML = `<p class="nada">Não consegui abrir os canais.<br>${esc(e.message)}</p>`; }
  }
  const fechar = () => { painel.hidden = true; clearInterval(vigia); };
  // com a tela aberta, confere sozinho a cada 2 minutos se algum programado já foi ao ar
  setInterval(() => { if (!painel.hidden && !document.hidden && !ficha && vista === 'videos' && canal() && !box.querySelector('details[open]')) abrirCanal(true); }, 120000);
  $('#abrirCanais').onclick = abrir;
  q('.ytBuscar').onclick = () => sincronizar();
  q('.ytEntrar').onclick = async () => { try { await pedir('/api/canais/entrar', {}); await carregar(); vigiar(); } catch (e) { q('.ytEstado').textContent = '⚠️ ' + e.message; } };
  q('.fecharPainel').onclick = fechar;
  painel.onclick = (e) => { if (e.target === painel) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !painel.hidden) fechar(); });
})();
