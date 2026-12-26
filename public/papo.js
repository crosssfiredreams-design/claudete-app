// ---------- 🗣️ Papo rápido: conversa por voz, em tela cheia, com o mascote ----------
// Fala → percebe que você terminou → responde em ~1 s → lê em voz alta → volta a ouvir. O texto fica na conversa normal.
// Usa do app.js: rec/qualDitado/liberarMic (microfone), novaLeitura/pararFala (voz), atual/abrir/enviar (conversa).
(() => {
  const ESPERAS = { rapido: 800, normal: 1300, calmo: 2200 }; // silêncio que quer dizer "terminei"
  const PENDURADA = /(^|\s)(e|é|mas|que|porque|pra|para|com|de|do|da|no|na|o|a|os|as|um|uma|ou|se|tipo|então|aí|né|assim|quando|como|por|exemplo|hum|é que)$/i; // a frase não acabou: espera mais
  const FECHAR = /^(pode |vamos |quero )?((fechar?|encerrar?|finalizar?|sair)( agora| por favor)?|(fechar?|encerrar?|finalizar?|terminar?|acabar?|sair)( com| d[aeo])?( o| a| esse| este| essa| esta)? (papo|bate papo|chat\w*|conversa|tela)( rapid[ao]| por voz)?( agora| por favor)?|(voltar?|continuar?) (pro|pra|para o|para|por|no) (chat\w* de texto|chat\w*|texto))$/, FAZER = /^(pode )?manda(r)?( pra| para)?( a)? claudete fazer( isso)?$/;
  // "…, fechar o papo" no fim de uma frase maior também fecha, menos quando a pessoa está falando SOBRE fechar ("como faço pra fechar o papo")
  const FIM_FECHAR = /^(.+?)[\s,.!?]+((?:pode )?(?:fechar?|encerrar?|finalizar?)(?: o| a| esse| este| essa| esta)? (?:papo|bate[ -]papo|chat|conversa))[.!?]*$/i, SOBRE = /(^|\s)(como|pra|para|de|do|vou|vai|quero|quer|queria|posso|ao|sem|não|nao|dizer|diga|digo|disse|dizendo|falar|falei|fala|falando|pedi|mandei|quando|se|que|ou|e|botão|botao|comando)$/i;
  const JEITO = '^(pode )?(fal[ae]r?|vai|le|leia)?( um pouco| um pouquinho)?( bem)? ?mais ', DEVAGAR = new RegExp(JEITO + '(devagar|lento)$'), RAPIDO = new RegExp(JEITO + '(rapido|depressa)$');
  const FAZ = 'Pode fazer o que a gente combinou no papo por voz.';

  const tela = el('div', ''); tela.id = 'papo'; tela.hidden = true; tela.setAttribute('role', 'dialog'); tela.setAttribute('aria-label', 'Papo rápido com o mascote');
  tela.innerHTML = `
    <div class="papoTopo"><b>🗣️ Papo rápido</b>
      <button class="papoAjustar" title="Voz, tom, velocidade e tempo de resposta">🎛️ Voz</button>
      <div class="papoAjustes">
      <label>Voz <select id="papoVoz"></select></label>
      <label title="Muda o tom da voz do computador">Tom <select id="papoTom"><option value="1.6">Fininho</option><option value="1.25">Mais fino</option><option value="1">Normal</option><option value="0.7">Mais grosso</option><option value="0.3">Grandalhão</option></select></label>
      <label title="Velocidade da voz dele">Velocidade <select id="papoVel"><option value="0.8">0,8× bem devagar</option><option value="0.9">0,9× devagar</option><option value="1">1× normal</option><option value="1.15">1,15×</option><option value="1.3">1,3× rápida</option><option value="1.5">1,5× bem rápida</option></select></label>
      <label title="Quanto tempo em silêncio até ele responder">Resposta <select id="papoEspera"><option value="rapido">Rápida</option><option value="normal">Normal</option><option value="calmo">Me espera pensar</option></select></label></div>
      <button class="papoX" title="Fechar (Esc)">✕</button></div>
    <div class="papoCena"><button class="papoPalco" title="Toque para interromper"><span class="papoOnda"></span><span class="papoBoneco"></span></button>
      <div class="papoQuadro" hidden><div class="papoFolha"><figure hidden><img alt=""><figcaption></figcaption></figure><div class="papoPontos" hidden><b></b><ul></ul></div></div>
        <div class="papoQuadroBotoes"><button class="papoErrada" hidden title="Apaga esta imagem e não usa mais">🚫 Imagem errada</button><button class="papoTirar">Tirar da tela</button></div></div></div>
    <div class="papoNota" role="status" hidden><span></span><button>Desfazer</button></div>
    <div class="papoEstado" aria-live="polite"></div>
    <div class="papoLegenda"><p class="papoVoce"></p><p class="papoEle"></p></div>
    <div class="papoBotoes"><button class="papoMudo">🎤 Microfone ligado</button><button class="papoTexto">✍️ Continuar por texto</button><button class="papoFazer" disabled>🛠️ Mandar a Claudete fazer</button></div>`;
  document.body.append(tela);
  const t$ = (s) => tela.querySelector(s);

  // ---------- o mascote grande: mesmo desenho e mesmo css, isolado para não brigar com o da caixa de texto ----------
  const sombra = t$('.papoBoneco').attachShadow({ mode: 'open' });
  let boneco = null, piscar = null;
  function desenharBoneco() {
    const original = document.querySelector('#mascote .m-boneco'); if (!original || boneco) return;
    sombra.innerHTML = '<link rel="stylesheet" href="/mascote.css"><style>#mascote{position:absolute;left:0;top:0;bottom:auto;will-change:auto;pointer-events:none;transform:scale(var(--papoTam,3.4));transform-origin:0 0}#mascote .m-boneco{cursor:pointer;pointer-events:none}#mascote.triste .m-olho{height:4px;top:20px}#mascote.triste .m-rosto{--olharY:3px}#mascote.triste .m-orelha{transform:translateY(5px)}</style><div id="mascote"></div>';
    boneco = sombra.querySelector('#mascote'); boneco.append(original.cloneNode(true));
  }
  const CARA = { ligando: 'livre', ouvindo: 'ouvindo', pensando: 'trabalhando', falando: 'falando', mudo: 'dormindo', erro: 'tonto' };
  const FRASE = { ligando: 'Já vou…', ouvindo: 'Pode falar, tô ouvindo', pensando: 'Pensando…', falando: 'Toque em mim para interromper', mudo: 'Microfone desligado' };
  let estado = '', aberto = false, conv = null, vez = 0, mudo = false, trocas = 0, vozAntes = null, relogio = null, pedido = null;
  function mudar(novo, aviso) {
    estado = novo; tela.dataset.estado = novo; t$('.papoEstado').textContent = aviso || FRASE[novo] || '';
    delete t$('.papoBoneco').dataset.voz;
    if (boneco) boneco.className = CARA[novo] + (document.querySelector('#mascote')?.classList.contains('contente') ? ' contente' : '');
  }

  // 🧸 a cara acompanha a voz de boneco
  const CARA_VOZ = { animado: 'feliz', bravo: 'bravo', triste: 'triste', segredo: 'olhando', fininho: 'contente', grosso: 'bravo', monstro: 'bravo' };
  addEventListener('claudete:emocao', (e) => { if (!aberto || estado !== 'falando' || !boneco) return; boneco.className = ('falando ' + (CARA_VOZ[e.detail] || '')).trim(); t$('.papoBoneco').dataset.voz = e.detail; });

  // ---------- 🖼️ quadro: foto e pontos enquanto ele explica. A fala nunca espera por isto ----------
  let folha = 0, fotoAtual = '', fotoTitulo = '', falhou = '', errada = '', chegando = null; // folha: número da folha na tela; foto que chega atrasada, de outra folha, é ignorada
  function limparQuadro() { folha++; fotoAtual = ''; tela.classList.remove('comQuadro'); for (const s of ['.papoQuadro', '.papoQuadro figure', '.papoPontos', '.papoErrada']) t$(s).hidden = true; t$('.papoQuadro img').removeAttribute('src'); }
  function mostrarQuadro() { t$('.papoQuadro').hidden = false; tela.classList.add('comQuadro'); }
  function porPontos(titulo, itens) {
    t$('.papoPontos b').textContent = titulo; const ul = t$('.papoPontos ul'); ul.innerHTML = '';
    itens.forEach((t, i) => { const li = el('li'); li.textContent = t; li.style.animationDelay = i * 0.6 + 's'; ul.append(li); });
    t$('.papoPontos').hidden = false; mostrarQuadro();
  }
  // o que vai junto da próxima fala, para ele saber o que você está vendo
  function telaAgora() {
    const pontos = !t$('.papoPontos').hidden && [t$('.papoPontos b').textContent, ...[...t$('.papoPontos ul').children].map((l) => l.textContent)].join(' / ');
    const r = { foto: fotoAtual && fotoTitulo, arquivo: fotoAtual, quadro: pontos || '', falhou, errada }; falhou = errada = ''; return r;
  }
  function porFoto(tema, pedido) { chegando = buscarFoto(tema, pedido).then((ok) => { if (!ok) falhou = pedido || tema; }); }
  async function buscarFoto(tema, pedido) {
    const minha = folha; let r; try { r = await api(`/api/papo/${conv.id}/imagem`, { method: 'POST', body: { tema, pedido } }); } catch { return false; }
    if (!r?.arquivo) return false; // não achou uma que combine: segue sem foto
    const src = '/api/papo/foto/' + r.arquivo, pronta = new Image(); pronta.src = src; try { await pronta.decode(); } catch { return false; }
    if (minha !== folha || !aberto) return true; // já mudou de assunto
    fotoAtual = r.arquivo; fotoTitulo = r.titulo; const img = t$('.papoQuadro img'); img.src = src; img.alt = r.titulo; t$('.papoQuadro figcaption').textContent = r.titulo + ' · ' + (r.de || 'Wikipédia');
    t$('.papoQuadro figure').hidden = t$('.papoErrada').hidden = false; mostrarQuadro(); return true;
  }
  function fotoErrada() {
    if (!fotoAtual) return; errada = fotoTitulo; api(`/api/papo/${conv.id}/imagem-errada`, { method: 'POST', body: { arquivo: fotoAtual } }).catch(() => {});
    if (t$('.papoPontos').hidden) return limparQuadro();
    fotoAtual = ''; t$('.papoQuadro figure').hidden = t$('.papoErrada').hidden = true;
  }
  // 📝 anotou na memória: mostra o que ficou escrito, com desfazer
  let notaAtual = null, relogioNota = null;
  function mostrarNota(n) {
    notaAtual = n.ok ? n.id : null; const d = t$('.papoNota'); d.firstElementChild.textContent = n.ok ? '📝 Anotado: ' + n.texto : '⚠️ Não anotei: ' + n.texto; d.lastElementChild.hidden = !n.ok; d.hidden = false;
    clearTimeout(relogioNota); relogioNota = setTimeout(() => (d.hidden = true), 20000);
  }
  async function desfazerNota() {
    const id = notaAtual; if (!id) return false; notaAtual = null; await pedido; // a conversa ainda pode estar sendo guardada
    const r = await api(`/api/papo/${conv.id}/desfazer-nota`, { method: 'POST', body: { nota: id } }).catch(() => ({}));
    const d = t$('.papoNota'); d.firstElementChild.textContent = r.ok ? '↩️ Pronto, tirei' : '⚠️ Não consegui tirar a anotação'; d.lastElementChild.hidden = true; d.hidden = false; clearTimeout(relogioNota); relogioNota = setTimeout(() => (d.hidden = true), 5000); return !!r.ok;
  }
  const DESFAZ_NOTA = /^(pode )?(desfaz|desfazer|apaga|apagar|tira|tirar|cancela|cancelar) (ess[ae]|a|est[ae]) (ultima )?(anotacao|nota)( da memoria)?$/;
  const FOTO_ERRADA = /^((ess[ae]|est[ae]|a) )?((imagem|foto) )?((ai|que voce mostrou) )?((esta|ta|e|nao tem) )?(errad[ao]|nada a ver)$|^nao e ess[ae] (imagem|foto)$/, TIRAR = /^(pode )?(tira|tirar|fecha|fechar|limpa|limpar) (ess[ae]|est[ae]|o|a) (imagem|foto|quadro)( da tela)?$/;

  // ---------- microfone ----------
  let querOuvir = false, ligado = false, parouEm = 0, base = '', agora = '', timer = null;
  const mostrarFala = (t) => { t$('.papoVoce').textContent = t; };
  function religar() {
    if (!aberto || !querOuvir || ligado) return;
    try { rec.lang = 'pt-BR'; rec.continuous = true; rec.interimResults = true; ligado = true; const r = rec.start(); r?.catch?.(() => {}); }
    catch { ligado = false; } // ainda fechando a vez anterior: o relógio tenta de novo
  }
  function prenderMic() { // o app.js usa o mesmo reconhecedor (criar outro faz o Safari pedir permissão de novo): aqui os avisos dele vêm para o papo
    rec.onresult = (e) => {
      if (!querOuvir || parouEm) return; // parouEm: ainda está desligando a vez anterior, o que chegar é fala velha
      let t = ''; for (let i = 0; i < e.results.length; i++) t = juntarFala(t, desgrudar(e.results[i][0].transcript));
      const novo = juntarFala(base, t); if (semAcento(novo) === semAcento(agora)) return; // evento repetido em silêncio não conta como fala
      agora = novo; mostrarFala(agora); tela.classList.add('temVoz'); esperarFim();
    };
    rec.onend = () => { ligado = false; parouEm = 0; base = agora; if (querOuvir) setTimeout(religar, 60); };
    rec.onerror = (e) => {
      if (e.error === 'no-speech' || e.error === 'aborted') return;
      if (!(rec instanceof DitadoOffline) && ['network', 'service-not-allowed', 'language-not-supported'].includes(e.error)) {
        ditadoCaiu = true;
        if (qualDitado() === DitadoOffline) { rec.onend = rec.onresult = rec.onerror = null; try { rec.abort?.(); } catch {} ligado = false; rec = new DitadoOffline(); prenderMic(); return religar(); }
      }
      querOuvir = false; ligado = false; clearTimeout(timer); mudo = true; botaoMudo(); mudar('erro', 'Microfone: ' + ajudaMic(e.error));
    };
  }
  function esperarFim() {
    clearTimeout(timer);
    const falta = PENDURADA.test(agora.trim()) ? 1400 : 0;
    const ver = () => { if (!querOuvir) return; if (rec.ocupado?.()) timer = setTimeout(ver, 250); else terminou(); };
    timer = setTimeout(ver, (ESPERAS[pref.papoEspera] || ESPERAS.normal) + falta);
  }
  function ouvirVoce() {
    if (!aberto) return;
    base = agora = ''; tela.classList.remove('temVoz');
    if (mudo) return mudar('mudo');
    mudar('ouvindo'); querOuvir = true; religar();
  }
  function soltarMic() { querOuvir = false; clearTimeout(timer); tela.classList.remove('temVoz'); if (ligado) { parouEm = Date.now(); try { rec.stop(); } catch { ligado = false; } } }
  function vigiar() { // o Safari às vezes perde um aviso ("parei de ouvir", "terminei de falar"): sem isto o papo travaria
    if (ligado && parouEm && Date.now() - parouEm > 2500 && !rec.ocupado?.()) { ligado = false; parouEm = 0; }
    religar();
    if (estado === 'falando' && falaAtual && !usaEleven() && !pausadoFala && !speechSynthesis.speaking && !speechSynthesis.pending) { if (++vigiar.calado >= 3) { vigiar.calado = 0; pularFala(); } }
    else vigiar.calado = 0;
  }
  vigiar.calado = 0;

  // ---------- uma vez de conversa ----------
  function terminou() {
    const texto = agora.trim(); if (!texto) return;
    soltarMic();
    const cmd = normalizarComando(texto);
    if (FECHAR.test(cmd)) return fechar();
    if (FAZER.test(cmd) && trocas) return mandarFazer();
    if (notaAtual && DESFAZ_NOTA.test(cmd)) { mostrarFala(texto); mudar('pensando'); const minha = ++vez; desfazerNota().then((ok) => { if (aberto && minha === vez) dizer(ok ? 'Pronto, tirei essa anotação da memória.' : 'Não consegui tirar a anotação.'); }); return; }
    if (TIRAR.test(cmd) && !t$('.papoQuadro').hidden) { limparQuadro(); mostrarFala(texto); return dizer('Pronto, tirei.'); }
    if (fotoAtual && FOTO_ERRADA.test(cmd)) { fotoErrada(); mostrarFala(texto); return dizer('Opa, foi mal! Tirei essa imagem e não uso mais.'); }
    const fim = texto.match(FIM_FECHAR);
    if (fim && !SOBRE.test(fim[1])) { (async () => { await pedido; responder(fim[1]); setTimeout(fechar, 40); })(); return; } // o que veio antes ainda é guardado (e respondido por escrito)
    if (DEVAGAR.test(cmd) || RAPIDO.test(cmd)) { // "fala mais devagar": muda e já mostra como ficou
      const s = t$('#papoVel');
      s.selectedIndex = Math.max(0, Math.min(s.options.length - 1, s.selectedIndex + (RAPIDO.test(cmd) ? 1 : -1))); pref.velPapo = Number(s.value); guardar();
      mostrarFala(texto); return dizer('Pronto, agora eu falo assim.');
    }
    responder(texto);
  }
  function dizer(frase) { // frase pronta: não gasta resposta
    const minha = ++vez, valendo = () => aberto && minha === vez;
    soltarMic(); t$('.papoEle').textContent = semMarcas(frase); mudar('falando');
    falar(frase, () => { if (valendo()) setTimeout(() => valendo() && ouvirVoce(), 200); });
  }
  const PEDE_FOTO = /(^|\s)(fotos?|imagem|imagens|mostr\S*|ver|aparec\S*|desenho)(?![\wà-ú])/i;
  async function responder(texto) {
    const minha = ++vez, valendo = () => aberto && minha === vez;
    mudar('pensando'); mostrarFala(texto); t$('.papoEle').textContent = '';
    await pedido; if (!valendo()) return; // interrompeu a resposta anterior: ela ainda está sendo guardada no servidor
    let pronto; pedido = new Promise((ok) => (pronto = ok));
    const parte = { tipo: 'texto', texto: '' }; let leitura = null, erro = null, buscando = false, novaFolha = false, naoAnotou = ''; chegando = null;
    const virar = () => { if (!novaFolha) { novaFolha = true; limparQuadro(); } };
    try {
      const r = await fetch(`/api/papo/${conv.id}/falar`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, boneco: papoBoneco, tela: telaAgora() }) });
      if (!r.ok) throw new Error((await r.json().catch(() => ({}))).erro || 'erro ' + r.status);
      const leitor = r.body.getReader(), dec = new TextDecoder(); let buf = '';
      while (true) {
        const { done, value } = await leitor.read(); if (done) break;
        buf += dec.decode(value, { stream: true });
        let i; while ((i = buf.indexOf('\n\n')) >= 0) {
          const l = buf.slice(0, i); buf = buf.slice(i + 2); if (!l.startsWith('data: ')) continue;
          const o = JSON.parse(l.slice(6));
          if (o.t === 'fim') { erro = o.erro; continue; }
          if (o.t === 'busca') { if (valendo()) { buscando = true; t$('.papoEstado').textContent = '🔎 Pesquisando na internet…'; } continue; }
          if (o.t === 'foto') { if (valendo()) { virar(); porFoto(o.tema, o.pedido); } continue; }
          if (o.t === 'nota') { if (valendo()) { mostrarNota(o); if (!o.ok) naoAnotou = o.texto; } continue; }
          if (o.t === 'quadro') { if (valendo()) { virar(); porPontos(o.titulo, o.itens); } continue; }
          parte.texto += o.texto; if (!valendo()) continue;
          if (!leitura) leitura = novaLeitura();
          if (estado !== 'falando' || buscando) { buscando = false; mudar('falando'); }
          t$('.papoEle').textContent = semMarcas(parte.texto); leitura.ver(parte);
        }
      }
    } catch (e) { erro = e.message || 'a conexão caiu'; }
    pronto();
    if (parte.texto) { trocas++; t$('.papoFazer').disabled = false; }
    if (!valendo()) return;
    if (!novaFolha) limparQuadro(); // mudou de assunto: o mascote volta para o meio
    if (leitura) return leitura.terminar(async () => {
      if (!valendo()) return;
      if (naoAnotou) return dizer('Opa, essa eu não consegui salvar: ' + naoAnotou + '.');
      if (chegando && PEDE_FOTO.test(texto)) { await Promise.race([chegando, new Promise((ok) => setTimeout(ok, 5000))]); if (!valendo()) return; if (falhou) return dizer(`Ih, não achei uma foto boa de ${falhou}. Quer que eu tente outra?`); }
      setTimeout(() => valendo() && ouvirVoce(), 200); }); // folga para o microfone não pegar o fim da voz dele
    mudar('erro', 'Não consegui responder: ' + ptErro(erro || 'veio vazio') + ' Fale de novo.');
    setTimeout(() => valendo() && ouvirVoce(), 3500);
  }
  function interromper() {
    if (!aberto) return;
    if (estado === 'mudo' || estado === 'erro') { mudo = false; botaoMudo(); return ouvirVoce(); }
    if (estado === 'ouvindo') { if (agora.trim() && !rec.ocupado?.()) terminou(); return; } // tocou enquanto fala = "terminei"
    if (estado === 'falando' || estado === 'pensando') { vez++; pararFala(); ouvirVoce(); }
  }
  const botaoMudo = () => { const b = t$('.papoMudo'); b.textContent = mudo ? '🔇 Microfone desligado' : '🎤 Microfone ligado'; b.classList.toggle('mudo', mudo); };

  // ---------- abrir e fechar ----------
  function listarVozes() {
    const s = t$('#papoVoz'); s.innerHTML = '';
    const grupo = (nome, lista) => { if (!lista.length) return; const g = el('optgroup'); g.label = nome; for (const [v, n] of lista) { const o = el('option'); o.value = v; o.textContent = n; g.append(o); } s.append(g); };
    const nomeVoz = (v) => v.name.replace(/^(Microsoft|Google)\s+/i, '').replace(/\s*[(-].*$/, '').trim() || v.name;
    papoVozMac = ''; const padrao = window.speechSynthesis ? vozMac() : null;
    const vs = (window.speechSynthesis?.getVoices() || []).filter((v) => /^pt/i.test(v.lang || '') && v.voiceURI !== padrao?.voiceURI);
    grupo('Do computador (grátis, sem internet)', [['mac', padrao ? nomeVoz(padrao) + ' (padrão)' : 'Do computador'], ...(padrao ? [['boneco', '🧸 Boneco animado']] : []), ...vs.map((v) => ['mac:' + v.voiceURI, nomeVoz(v) + (/PT$/i.test(v.lang) ? ' (de Portugal)' : '')])]);
    if (info.vozLocal) grupo('Mais naturais (grátis, sem internet)', [['local:pf_dora', 'Dora'], ['local:pm_santa', 'Santa (masculina)'], ['local:pm_alex', 'Alex (masculina)']]);
    if (info.elevenlabs) grupo('ElevenLabs (gasta créditos)', [['eleven', 'ElevenLabs']]);
    s.value = pref.papoVoz === 'local' ? 'local:pf_dora' : pref.papoVoz || 'mac'; if (s.selectedIndex < 0) s.value = 'mac'; // a voz escolhida não existe mais aqui: volta para a grátis
    usarVoz();
  }
  function usarVoz() { // só enquanto o papo está aberto; a escolha do topo volta ao fechar
    const v = t$('#papoVoz').value, [tipo] = v.split(':'), qual = v.slice(tipo.length + 1), motor = tipo === 'boneco' ? 'mac' : tipo;
    papoBoneco = tipo === 'boneco';
    $('#motorVoz').value = motor; papoVozMac = motor === 'mac' ? qual : ''; papoVozLocal = motor === 'local' ? qual : ''; papoTom = Number(t$('#papoTom').value) || 1;
    t$('#papoTom').disabled = motor !== 'mac'; // só a voz do computador muda de tom
  }
  function provarVoz() { usarVoz(); if (['ouvindo', 'falando', 'mudo'].includes(estado) && !agora.trim()) dizer(papoBoneco ? '[animado] Oi! Agora eu sou um boneco animado! [segredo] Eu sei cochichar… [bravo] ficar bravo… [monstro] e até virar um monstro! [normal] Gostou?' : 'Oi! Agora eu falo assim. Gostou?'); }
  const prepararPapo = () => api(`/api/papo/${conv.id}/abrir`, { method: 'POST', body: { boneco: papoBoneco } }).catch(() => {});
  async function abrirPapo() {
    if (aberto) return;
    if (enviando || acompanhando) return status('🗣️ Neste chat eu ainda estou trabalhando. Toque em ＋ Nova conversa e abra o papo lá.');
    const Ditado = qualDitado();
    if (!Ditado) return status(NO_CELULAR ? '🗣️ Para conversar por voz no celular, baixe no computador: ⚙️ Configurações → Sem internet.' : '🗣️ Este navegador não escuta a sua voz. Abra a Claudete no ' + NAVEGADOR + '.');
    if (modoConversa) $('#conversaVoz').click();
    if (ouvindo) pararOuvir();
    pararFala(); aberto = true; mudo = false; trocas = 0; vez++; const minha = vez;
    if (!NO_CELULAR && window.speechSynthesis) { const u = new SpeechSynthesisUtterance(' '); u.volume = 0; speechSynthesis.speak(u); } // o navegador só libera a voz dentro de um clique
    vozAntes = $('#motorVoz').value; t$('#papoTom').value = String(pref.papoTom || 1); listarVozes(); noPapo = true; t$('#papoVel').value = String(vel()); t$('#papoEspera').value = pref.papoEspera || 'normal';
    desenharBoneco(); boneco?.style.setProperty('--peso', document.querySelector('#mascote')?.style.getPropertyValue('--peso') || 0);
    mostrarFala(''); t$('.papoEle').textContent = ''; limparQuadro(); falhou = errada = ''; notaAtual = null; t$('.papoNota').hidden = true; botaoMudo(); tela.hidden = false; document.activeElement?.blur?.();
    mudar('ligando'); clearInterval(piscar); piscar = setInterval(() => { boneco?.classList.add('pisca'); setTimeout(() => boneco?.classList.remove('pisca'), 130); }, 3800);
    try {
      const mic = (async () => {
        await rec?.esperar?.();
        if (!rec || !(rec instanceof Ditado)) { if (!NO_CELULAR) await liberarMic(); rec = new Ditado(); }
      })();
      if (!atual) { const c = await api('/api/conversas', { method: 'POST' }); if (c.erro) throw new Error(c.erro); atual = c; atual.nova = true; history.replaceState(null, '', '#' + c.id); }
      conv = atual; t$('.papoFazer').disabled = !conv.mensagens?.some((m) => m.papo && !m.entregue); trocas = t$('.papoFazer').disabled ? 0 : 1;
      prepararPapo(); // já vai ligando enquanto você começa a falar
      await mic; if (minha !== vez || !aberto) return;
      if (!parouEm) ligado = false; // reabriu na hora: espera o microfone terminar de desligar
      prenderMic(); relogio = setInterval(vigiar, 500); ouvirVoce();
    } catch (e) { mudar('erro', 'Não consegui abrir o papo: ' + ptErro(e.message)); }
  }
  async function fechar(depois) {
    if (!aberto) return;
    soltarMic(); aberto = false; vez++; pararFala(); clearInterval(relogio); clearInterval(piscar);
    if (rec) rec.onresult = rec.onerror = null;
    tela.hidden = true; $('#motorVoz').value = vozAntes; noPapo = papoBoneco = false; limparQuadro();
    const c = conv; conv = null; if (!c) return;
    await pedido; // a última resposta termina de ser guardada
    api(`/api/papo/${c.id}/fechar`, { method: 'POST' }).catch(() => {});
    if (atual?.id !== c.id) return;
    const salva = await api('/api/conversas/' + c.id).catch(() => null);
    if (c.nova && salva && !salva.mensagens?.length) { await api('/api/conversas/' + c.id, { method: 'DELETE' }); return novaConversa(); } // abriu e não falou nada: não deixa conversa vazia
    await abrir(c.id); carregarLista(); if (!NO_CELULAR) $('#entrada').focus();
    if (depois) depois();
  }
  const mandarFazer = () => fechar(() => enviar(FAZ));

  $('#papoAbrir').onclick = abrirPapo;
  t$('.papoX').onclick = t$('.papoTexto').onclick = () => fechar();
  t$('.papoFazer').onclick = mandarFazer;
  t$('.papoPalco').onclick = interromper;
  t$('.papoTirar').onclick = limparQuadro; t$('.papoErrada').onclick = fotoErrada; t$('.papoNota button').onclick = desfazerNota;
  t$('.papoMudo').onclick = () => { mudo = !mudo; botaoMudo(); if (mudo) { if (estado === 'ouvindo') { soltarMic(); mudar('mudo'); } } else if (estado === 'mudo' || estado === 'erro') ouvirVoce(); };
  t$('#papoVoz').onchange = (e) => { const antes = papoBoneco; pref.papoVoz = e.target.value; guardar(); provarVoz(); if (conv && papoBoneco !== antes && estado !== 'pensando') prepararPapo(); };
  t$('#papoTom').onchange = (e) => { pref.papoTom = Number(e.target.value); guardar(); provarVoz(); };
  t$('.papoAjustar').onclick = () => t$('.papoAjustes').classList.toggle('aberto');
  t$('#papoVel').onchange = (e) => { pref.velPapo = Number(e.target.value); guardar(); aplicarVelocidade(); }; // no meio da fala: recomeça a frase já na nova velocidade
  t$('#papoEspera').onchange = (e) => { pref.papoEspera = e.target.value; guardar(); };
  // com o papo aberto, os atalhos do resto da tela (⌥ Espaço, Esc da leitura…) não valem
  addEventListener('keydown', (e) => {
    if (!aberto) return; e.stopPropagation();
    if (e.key === 'Escape') { e.preventDefault(); fechar(); }
    else if (e.key === ' ' && !e.target.matches?.('select, button')) { e.preventDefault(); interromper(); }
  }, true);
  addEventListener('pagehide', () => { if (aberto && conv) navigator.sendBeacon?.(`/api/papo/${conv.id}/fechar`); });
})();
