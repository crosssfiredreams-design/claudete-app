// ---------- 📱 Celular (usa $, el, esc, api, atual, abrir e enviando do app.js) ----------
// No computador: painel com os passos e o QR code. No celular: pequenos ajustes de uso. Quem cuida da trava é o celular.mjs.
(() => {
  // ===== tela pequena: escolheu a conversa ou uma opção, a lateral some =====
  const estreita = matchMedia('(max-width: 720px)');
  const guardar = () => estreita.matches && document.body.classList.add('semLateral');
  guardar(); estreita.addEventListener('change', () => document.body.classList.toggle('semLateral', estreita.matches)); // alargou a janela: a lateral volta
  document.querySelector('#lateral').addEventListener('click', (e) => { if (e.target.closest('.del')) return; if (e.target.closest('.item, #nova, .atalhos button, .offlineBarra')) guardar(); });
  document.querySelector('main').addEventListener('click', (e) => { if (estreita.matches && !document.body.classList.contains('semLateral') && !e.target.closest('#menu')) guardar(); }, true);

  if (NO_CELULAR) return celular();

  // ===== painel do computador =====
  const p = el('div', 'painel'); p.hidden = true;
  p.innerHTML = `<div class="caixaPainel"><header class="celCab"><h2>📱 Claudete no celular</h2><button class="fecharPainel" title="Fechar (Esc)">✕</button></header>
    <div class="listaSkills" id="celCorpo">Conferindo…</div></div>`;
  document.body.append(p);
  const corpo = p.querySelector('#celCorpo');
  let relogio = null, ultimo = '', qrTs = '', conhecidos = null, chegou = '';
  const fechar = () => { p.hidden = true; clearTimeout(relogio); }; // o QR code continua valendo até o fim dos 5 minutos
  p.querySelector('.fecharPainel').onclick = fechar;
  p.onclick = (e) => { if (e.target === p) fechar(); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !p.hidden) fechar(); });
  const pedir = (acao, body = {}) => api('/api/celular/' + acao, { method: 'POST', body }).catch(() => ({ erro: 'não consegui falar com a Claudete' }));

  function botao(texto, acao, { forte, corpo: c, pergunta } = {}) {
    const b = el('button', 'chip' + (forte ? ' on' : ''), texto); b.dataset.acao = acao;
    b.onclick = async () => { if (pergunta && !confirm(pergunta)) return; b.disabled = true; if (acao === 'codigo') chegou = ''; await pedir(acao, c); ultimo = ''; await ver(); };
    return b;
  }
  const NO_MAC_CLIQUES = 'No instalador, clique em <b>Continue</b> (continuar) e <b>Install</b> (instalar). Se o Mac pedir, digite a senha dele.';
  const PASSOS = [
    { fases: ['instalar'], nome: 'Instalar o Tailscale neste computador', texto: `É grátis e liga o computador ao celular com segurança. Eu baixo e abro o instalador. ${NO_WINDOWS ? 'Clique em <b>Sim</b> quando o Windows perguntar.' : NO_MAC_CLIQUES}`, botoes: () => [botao('⬇️ Baixar e instalar', 'instalar', { forte: true })] },
    { fases: ['abrir', 'entrar', 'aprovar'], nome: 'Entrar no Tailscale', texto: `Abra o Tailscale, aceite as permissões e clique em <b>Log in</b> (entrar). Pode usar qualquer conta sua. <b>Guarde qual foi</b>: no celular tem que ser a mesma.`, botoes: () => [botao('Abrir o Tailscale', 'abrir', { forte: true })] },
    { fases: ['ligar', 'https'], nome: 'Ligar o acesso', texto: 'Só os seus aparelhos, na sua conta do Tailscale, enxergam este computador.', botoes: () => [botao('Ligar', 'ligar', { forte: true })] },
    { fases: ['pronto'], nome: 'Conectar o celular' },
  ];

  function desenhar(j) {
    const partes = [], i = Math.max(0, PASSOS.findIndex((x) => x.fases.includes(j.fase)));
    if (chegou) partes.push(el('p', 'avisoConta', `✅ <b>${esc(chegou)} conectado!</b> Agora é só usar.`));
    if (j.trabalho?.erro) partes.push(el('div', 'celErro', '⚠️ ' + esc(j.trabalho.erro)));
    PASSOS.forEach((x, n) => {
      const agora = n === i, d = el('div', 'celPasso ' + (agora ? 'agora' : n < i ? 'feito' : 'depois'), `<span class="num">${n < i ? '✓' : n + 1}</span><div><b>${x.nome}</b></div>`), c = d.lastElementChild;
      partes.push(d); if (!agora) return;
      if (j.fase === 'pronto') return conectar(c, j);
      if (j.trabalho && !j.trabalho.erro) {
        c.append(el('p', '', j.trabalho.link ? 'Abri uma página do Tailscale no navegador. Nela, clique no botão para <b>permitir</b> (Enable). Eu continuo sozinha.' : '⏳ ' + esc(j.trabalho.texto)));
        if (j.trabalho.link) c.append(el('p', '', `<a href="${esc(j.trabalho.link)}" target="_blank" rel="noopener">A página não abriu? Clique aqui</a>`));
        return;
      }
      if (j.fase === 'https') { c.append(el('p', '', 'Falta ligar a conexão segura. Na página que abrir, desça até o fim e clique em <b>Enable HTTPS</b> (ligar HTTPS).'), botao('Abrir a página', 'https', { forte: true })); return; }
      if (j.fase === 'aprovar') { c.append(el('p', '', 'A sua conta do Tailscale pede para aprovar este computador. Aprove no site do Tailscale.')); return; }
      c.append(el('p', '', x.texto), ...x.botoes());
    });
    if (j.aparelhos.length) {
      const s = el('div', 'skill', '<b>Celulares conectados</b>');
      for (const a of j.aparelhos) {
        const l = el('div', 'celAparelho', `<div><b>${esc(a.nome)}</b><br><small>Usado por último: ${new Date(a.visto).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })}</small></div>`);
        l.append(botao('Desconectar', 'desconectar', { corpo: { id: a.id }, pergunta: `Desconectar este ${a.nome}? Para usar de novo, é só escanear outro QR code.` })); s.append(l);
      }
      partes.push(s);
    }
    if (j.ligado) {
      const s = el('div', 'skill'), l = el('div', 'ajuste', '<div><b>Não deixar o computador dormir</b><small>Vale quando ele está na tomada. No notebook, deixe a tampa aberta.</small></div>'), b = el('button', 'liga', '<i></i>');
      b.setAttribute('role', 'switch'); b.setAttribute('aria-label', 'Não deixar o computador dormir'); b.setAttribute('aria-checked', !!j.acordado);
      b.onclick = async () => { await pedir('acordado', { ligado: !j.acordado }); ver(); };
      l.append(b); s.append(l);
      const l2 = el('div', 'ajuste', '<div><b>Desligar o acesso</b><small>Nenhum celular entra até você ligar de novo</small></div>');
      l2.append(botao('Desligar', 'desligar', { pergunta: 'Desligar o acesso pelo celular?' })); s.append(l2); partes.push(s);
    }
    const rolagem = corpo.scrollTop; corpo.replaceChildren(...partes); corpo.scrollTop = rolagem;
  }
  // um QR code de cada vez, para a câmera não pegar o errado
  function conectar(c, j) {
    const q = el('div', 'celQrs');
    if (!j.codigo) {
      q.append(el('div', 'celQr', qrTs), el('div', 'celTexto', '<p><b>Primeiro, no celular:</b></p><p>1. Aponte a câmera para este QR code e instale o <b>Tailscale</b>.</p><p>2. Abra o Tailscale, entre com a <b>mesma conta</b> do computador e aceite a permissão de <b>VPN</b>.</p>'));
      q.lastElementChild.append(botao('Já fiz. Mostrar o próximo', 'codigo', { forte: true }));
    } else {
      q.append(el('div', 'celQr celPrincipal', j.codigo.qr), el('div', 'celTexto', `<p><b>Agora, aponte a câmera aqui</b> e toque no link que aparecer: a Claudete abre no celular.</p><p>Se o celular pedir um código, digite:</p><code>${esc(j.codigo.texto)}</code><p class="celTempo"></p>`));
      q.lastElementChild.append(botao('Gerar outro', 'codigo'));
    }
    c.append(q);
  }

  async function ver() {
    clearTimeout(relogio); if (p.hidden) return;
    let j; try { j = await api('/api/celular'); } catch { j = null; }
    if (p.hidden) return;
    if (j?.aparelhos) {
      const novo = conhecidos && j.aparelhos.find((a) => !conhecidos.has(a.id)); if (novo) chegou = novo.nome;
      conhecidos = new Set(j.aparelhos.map((a) => a.id));
      if (j.fase === 'pronto' && !qrTs) qrTs = (await api('/api/celular/qr-tailscale')).qr;
      const chave = JSON.stringify([j.fase, j.trabalho, j.ligado, j.acordado, j.aparelhos, j.codigo?.texto, chegou]); // só redesenha quando muda, para não atrapalhar o clique
      if (chave !== ultimo) { ultimo = chave; desenhar(j); }
      const t = corpo.querySelector('.celTempo'), s = j.codigo?.segundos;
      if (t) t.textContent = s > 60 ? `Vale por mais ${Math.ceil(s / 60)} minutos` : `Vale por mais ${s} segundos`;
    } else corpo.textContent = '⚠️ Não consegui conferir. Tentando de novo…';
    relogio = setTimeout(ver, 2500);
  }
  $('#abrirCelular').onclick = () => { p.hidden = false; ultimo = ''; chegou = ''; conhecidos = null; ver(); };

  // ===== dentro do celular =====
  function celular() {
    $('#entrada').placeholder = 'Escreva ou fale…';
    $('#motorVoz [value=mac]').textContent = 'Do celular (nativa)'; $('#pVoz').title = 'Voz do celular';
    const m = document.querySelector('#vazio p'); if (m) m.textContent = 'O que você pedir aqui é feito no seu computador.';
    // a tela apagou ou trocou de aplicativo: na volta, busca o que o computador fez nesse tempo
    let saiu = 0;
    async function voltar() {
      for (const espera of [200, 1500, 4000, 8000]) {
        await new Promise((r) => setTimeout(r, espera));
        if (document.hidden || enviando || !atual) return;
        try { const c = await api('/api/conversas/' + atual.id); if (c.rodando || c.atualizado !== atual.atualizado) await abrir(c.id); carregarLista(); return; } catch {} // a ligação ainda está voltando
      }
    }
    document.addEventListener('visibilitychange', () => { if (document.hidden) saiu = Date.now(); else if (Date.now() - saiu > 3000) voltar(); });
    addEventListener('online', voltar);
    // dica para virar ícone (some depois de fechada ou quando já é ícone)
    const icone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
    if (icone || localStorage.getItem('celInstalar') === 'nao') return;
    const iphone = /iPhone|iPad|Macintosh/.test(navigator.userAgent);
    const d = el('div', 'celInstalar', `<span>📌 <b>Deixe como aplicativo:</b> ${iphone ? 'toque em Compartilhar (quadrado com a seta) e em <b>Adicionar à Tela de Início</b>' : 'toque nos três pontinhos e em <b>Adicionar à tela inicial</b>'}.</span><button aria-label="Fechar">✕</button>`);
    d.querySelector('button').onclick = () => { localStorage.setItem('celInstalar', 'nao'); d.remove(); };
    document.querySelector('main > header').after(d);
  }
})();
