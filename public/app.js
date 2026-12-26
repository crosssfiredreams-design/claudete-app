// ---------- estado ----------
const $ = (s) => document.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const pref = JSON.parse(localStorage.getItem('estudio') || '{}');
const guardar = () => localStorage.setItem('estudio', JSON.stringify(pref));
let atual = null, conversas = [], enviando = false, info = {};

// ---------- markdown simples e seguro ----------
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const MIDIA = /(?:^|[\s(`'"])((?:[A-Za-z]:[\\/]|\/|\.\/)?[\p{L}\p{N}_\-./\\ ]*?\.(png|jpe?g|gif|webp|mp4|mov|webm))(?=$|[\s)`'",.])/giu;
function inl(s) {
  return s
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
    .replace(/(^|\s)(https?:\/\/[^\s<]+)/g, '$1<a href="$2" target="_blank" rel="noopener">$2</a>');
}
function md(src) {
  const blocos = [];
  src = src.replace(/```[\w+-]*\n?([\s\S]*?)(?:```|$)/g, (_, c) => {
    blocos.push(`<pre><button class="copiar">copiar</button><code>${esc(c.replace(/\n$/, ''))}</code></pre>`);
    return `\n\u0000${blocos.length - 1}\u0000\n`;
  });
  const L = esc(src).split('\n'), out = [];
  let para = [], lista = null;
  const fp = () => { if (para.length) { out.push('<p>' + para.join('<br>') + '</p>'); para = []; } };
  const fl = () => { if (lista) { out.push(`<${lista.t}>${lista.i.map((x) => `<li>${x}</li>`).join('')}</${lista.t}>`); lista = null; } };
  const celulas = (l) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => inl(c.trim()));
  for (let k = 0; k < L.length; k++) {
    const l = L[k]; let m;
    if ((m = l.match(/^\u0000(\d+)\u0000$/))) { fp(); fl(); out.push(blocos[m[1]]); continue; }
    if (/^\s*\|.*\|\s*$/.test(l) && /^\s*\|?[\s:|-]+\|?\s*$/.test(L[k + 1] || '') && (L[k + 1] || '').includes('-')) {
      fp(); fl();
      let t = '<table><thead><tr>' + celulas(l).map((c) => `<th>${c}</th>`).join('') + '</tr></thead><tbody>';
      k += 2;
      while (k < L.length && /^\s*\|.*\|\s*$/.test(L[k])) { t += '<tr>' + celulas(L[k]).map((c) => `<td>${c}</td>`).join('') + '</tr>'; k++; }
      k--; out.push(t + '</tbody></table>'); continue;
    }
    if ((m = l.match(/^(#{1,4})\s+(.*)/))) { fp(); fl(); const n = m[1].length + 1; out.push(`<h${n}>${inl(m[2])}</h${n}>`); continue; }
    if ((m = l.match(/^&gt;\s?(.*)/))) { fp(); fl(); out.push(`<blockquote>${inl(m[1])}</blockquote>`); continue; }
    if (/^\s*(-{3,}|\*{3,})\s*$/.test(l)) { fp(); fl(); out.push('<hr>'); continue; }
    if ((m = l.match(/^\s*[-*•]\s+(.*)/))) { fp(); if (lista?.t !== 'ul') { fl(); lista = { t: 'ul', i: [] }; } lista.i.push(inl(m[1])); continue; }
    if ((m = l.match(/^\s*\d+[.)]\s+(.*)/))) { fp(); if (lista?.t !== 'ol') { fl(); lista = { t: 'ol', i: [] }; } lista.i.push(inl(m[1])); continue; }
    if (!l.trim()) { fp(); fl(); continue; }
    fl(); para.push(inl(l));
  }
  fp(); fl();
  return out.join('');
}
// pré-visualiza imagens/vídeos citados na resposta (arquivos da pasta de trabalho)
function midias(texto) {
  const vistos = new Set(); let h = '';
  for (const m of texto.matchAll(MIDIA)) {
    const p = m[1].trim(); if (vistos.has(p)) continue; vistos.add(p);
    const src = '/arquivo?p=' + encodeURIComponent(p);
    h += /\.(mp4|mov|webm)$/i.test(p) ? `<video class="preview" src="${src}" controls onerror="this.remove()"></video>`
      : `<img class="preview" src="${src}" alt="" onerror="this.remove()">`;
  }
  return h;
}

// ---------- api ----------
const api = async (url, opt = {}) => {
  const r = await fetch(url, { headers: { 'Content-Type': 'application/json' }, ...opt, body: opt.body ? JSON.stringify(opt.body) : undefined });
  return r.json();
};

// ---------- lateral ----------
function grupoData(t) {
  const d = (Date.now() - t) / 864e5;
  return d < 1 && new Date(t).getDate() === new Date().getDate() ? 'Hoje' : d < 2 ? 'Ontem' : d < 7 ? 'Últimos 7 dias' : d < 30 ? 'Últimos 30 dias' : 'Mais antigas';
}
const mandadas = new Map(); // chats que esta tela pôs para trabalhar: id -> quando. Terminou fora da tela? avisa
let relogioLista = null;
async function carregarLista() {
  clearTimeout(relogioLista);
  const l = await api('/api/conversas').catch(() => null);
  if (l) { conversas = Array.isArray(l) ? l : []; desenharLista(); } // na primeira vez ainda não há pasta nem conversas
  for (const [id, desde] of l ? mandadas : []) {
    const c = conversas.find((c) => c.id === id); if (c?.rodando) continue;
    if (vezAqui?.id === id || Date.now() - desde < 3000) continue; mandadas.delete(id); // ainda chegando na tela, ou acabou de sair daqui
    if (c && atual?.id !== id) { status(`✅ Terminei em “${c.titulo.slice(0, 50)}”`); avisarFim({ segundos: (Date.now() - desde) / 1000 }); }
  }
  if (conversas.some((c) => c.rodando) || mandadas.size) relogioLista = setTimeout(carregarLista, 4000);
}
// ---------- renomear: 2 cliques no chat da lista ou no título lá de cima ----------
// conta os cliques aqui porque o 1º já abre o chat e redesenha a lista (o "dblclick" do navegador se perde)
let editando = null, ultimoClique = {}, caraLista = '';
const emEdicao = (onde) => !!editando?.isConnected && onde.contains(editando);
function doisCliques(id) { const t = Date.now(), dois = ultimoClique.id === id && t - ultimoClique.t < 500; ultimoClique = dois ? {} : { id, t }; return dois; }
function porTitulo(t) { if (!emEdicao($('#titulo'))) $('#titulo').textContent = t; }
function renomear(id, onde) {
  if (editando?.isConnected) return;
  const conv = () => conversas.find((c) => c.id === id), antes = conv()?.titulo || atual?.titulo || '';
  const campo = editando = el('input', 'renomear'); campo.value = antes; campo.maxLength = 120; campo.setAttribute('aria-label', 'Novo nome do chat');
  const mostrar = (t, minha) => { if (conv()) conv().titulo = t; if (atual?.id === id) { atual.titulo = t; if (minha) atual.renomeada = true; }
    porTitulo(atual?.titulo || 'Nova conversa');
    for (const i of $('#lista').querySelectorAll('.item')) if (i.dataset.id === id) i.querySelector('.nome').textContent = t;
    setTimeout(desenharLista, 400); }; // depois: refazer a lista agora engoliria o clique que a pessoa está dando em outro chat
  let fim = false;
  const acabar = async (vale) => {
    if (fim) return; fim = true; editando = null;
    const t = campo.value.replace(/\s+/g, ' ').trim();
    if (!vale || !t || t === antes) { campo.remove(); return mostrar(antes); }
    campo.remove(); mostrar(t, true);
    const r = await api('/api/conversas/' + id, { method: 'PATCH', body: { titulo: t } }).catch(() => null);
    if (!r || r.erro) { mostrar(antes); status('⚠️ Não consegui trocar o nome do chat. Tente de novo.'); }
  };
  campo.onkeydown = (e) => { e.stopPropagation(); if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); acabar(true); } else if (e.key === 'Escape') { e.preventDefault(); acabar(false); } };
  campo.onclick = (e) => e.stopPropagation(); campo.onblur = () => acabar(true); // clicou fora: salva
  onde.replaceChildren(campo); campo.focus(); campo.select();
}
function desenharLista() {
  const q = $('#busca').value.toLowerCase(), lista = $('#lista');
  // refazer a lista apagaria o que a pessoa está escrevendo e engoliria o 2º clique: se nada mudou, só marca o chat aberto
  const cara = JSON.stringify([q, conversas.map((c) => [c.id, c.titulo, !!c.rodando, grupoData(c.atualizado)])]);
  if (emEdicao(lista) || cara === caraLista) { for (const i of lista.querySelectorAll('.item')) i.classList.toggle('ativo', i.dataset.id === atual?.id); return; }
  caraLista = cara; lista.innerHTML = '';
  let grupo = '';
  for (const c of conversas.filter((c) => c.titulo.toLowerCase().includes(q))) {
    const g = grupoData(c.atualizado);
    if (g !== grupo) { lista.append(el('div', 'grupo', g)); grupo = g; }
    const it = el('div', 'item' + (atual?.id === c.id ? ' ativo' : ''));
    it.dataset.id = c.id; it.title = c.titulo + '\n(clique duas vezes para renomear)';
    if (c.rodando) it.append(el('span', 'ponto'));
    it.append(el('span', 'nome', esc(c.titulo)));
    const del = el('button', 'del', '✕'); del.title = 'Apagar';
    del.onclick = async (e) => { e.stopPropagation(); if (!confirm(`Apagar "${c.titulo}"?`)) return;
      await api('/api/conversas/' + c.id, { method: 'DELETE' }); if (atual?.id === c.id) novaConversa(); else carregarLista(); };
    it.append(del);
    it.onclick = () => (doisCliques(c.id) ? renomear(c.id, it.querySelector('.nome')) : abrir(c.id));
    lista.append(it);
  }
}
$('#busca').oninput = desenharLista;
$('#nova').onclick = () => novaConversa();
$('#menu').onclick = () => document.body.classList.toggle('semLateral');

// resposta que esta tela acompanha de longe (a conexão caiu ou a conversa foi aberta no meio): { id, desde }
let acompanhando = null;
// a resposta que está chegando NESTA tela. Trocou de chat: ela continua no computador e a tela fica livre para o outro chat
let vezAqui = null, abrindo = 0;
function soltarVez() { if (!vezAqui) return; vezAqui = null; modoEnviando(false); pararFala(); }
const avisarFim = (d) => window.dispatchEvent(new CustomEvent('claudete:terminou', { detail: d })); // quem toca o som é o aviso.js
function novaConversa() {
  abrindo++; soltarVez(); atual = null; acompanhando = null; history.replaceState(null, '', '/'); dispatchEvent(new Event('claudete:chat'));
  porTitulo('Nova conversa');
  $('#mensagens').innerHTML = ''; $('#mensagens').append(vazioEl); desenhado = ''; seguir(true);
  carregarLista(); $('#entrada').focus();
}
async function abrir(id) {
  const minha = ++abrindo, c = await api('/api/conversas/' + id); if (minha !== abrindo) return; // já foi para outro chat
  if (c.erro) return novaConversa();
  conferirRolagem(); const mesmo = atual?.id === id, igual = JSON.stringify(c.mensagens) + !!c.rodando;
  soltarVez(); atual = c; history.replaceState(null, '', '#' + id); dispatchEvent(new Event('claudete:chat'));
  porTitulo(c.titulo);
  if (!mesmo || desenhado !== igual) { // nada mudou desde a última olhada: a tela fica quieta
  const box = $('#mensagens'), lendoAcima = mesmo && !seguindo ? box.scrollTop : null, antes = mesmo ? guardarTela(box) : null; box.innerHTML = '';
  c.mensagens.forEach((m, i) => { // o que foi falado no papo rápido (papo.js) aparece marcado
    if (m.papo && !c.mensagens[i - 1]?.papo) box.append(el('div', 'papoMarca', '🗣️ Papo por voz com o mascote'));
    const e = m.retomada ? el('div', 'papoMarca', '📡 A internet voltou: continuando de onde parou') : m.papel === 'usuario' ? bolhaUsuario(m.texto) : blocoAssistente(m, c.mensagens[i - 1]?.texto); if (m.papo) e.classList.add('doPapo'); box.append(e);
    if (m.papo && c.mensagens[i + 1] && !c.mensagens[i + 1].papo) box.append(el('div', 'papoMarca', '✍️ Continuou por texto'));
  });
  if (c.rodando) { const d = el('div', 'msg assistente', '<div class="aviso">Ainda trabalhando… <button class="chip pararDaqui">■ Parar</button></div>'); d.querySelector('button').onclick = (e) => { e.target.disabled = true; api(`/api/conversas/${id}/parar`, { method: 'POST' }); }; box.append(d); }
  if (antes) devolverTela(box, antes); desenhado = igual;
  if (lendoAcima === null) rolar(true); else { box.scrollTop = lendoAcima; ultimoTopo = box.scrollTop; mostrarIrFim(); }
  }
  desenharLista();
  if (acompanhando?.id !== id) acompanhando = null;
  if (c.rodando) { acompanhando ||= { id, desde: Date.now() }; setTimeout(() => atual?.id === id && !enviando && abrir(id), 2500); }
  else if (acompanhando) { const { desde } = acompanhando; acompanhando = null; mandadas.delete(id); carregarLista(); avisarFim({ segundos: (Date.now() - desde) / 1000, erro: c.mensagens.at(-1)?.partes?.at(-1)?.tipo === 'aviso' }); }
}
$('#titulo').onclick = () => { if (atual && doisCliques('titulo')) renomear(atual.id, $('#titulo')); };

// ---------- mensagens ----------
const vazioEl = $('#vazio');
// O chat só desce sozinho enquanto a pessoa está no fim. Subiu um pouquinho ou abriu um cartão: para de seguir, até ela voltar ao fim.
let seguindo = true, ultimoTopo = 0, desenhado = '';
const irFim = el('button', 'irFim', '↓ Ir para o fim'); irFim.type = 'button'; irFim.hidden = true; irFim.onclick = () => rolar(true);
const faixaIrFim = el('div', 'faixaIrFim'); faixaIrFim.append(irFim); $('#mensagens').after(faixaIrFim);
const faltaFim = () => { const b = $('#mensagens'); return b.scrollHeight - b.scrollTop - b.clientHeight; };
const mostrarIrFim = () => { irFim.hidden = seguindo || faltaFim() < 40; };
function seguir(on) { seguindo = on; mostrarIrFim(); }
function conferirRolagem() { // descobre pela posição se foi a pessoa que subiu ou voltou ao fim
  const topo = $('#mensagens').scrollTop, falta = faltaFim();
  if (topo < ultimoTopo - 1 && falta > 2) seguindo = false; else if (topo > ultimoTopo && falta <= 24) seguindo = true;
  ultimoTopo = topo; mostrarIrFim();
}
$('#mensagens').addEventListener('scroll', conferirRolagem, { passive: true });
$('#mensagens').addEventListener('wheel', (e) => { const b = $('#mensagens'); if (e.deltaY < 0 && b.scrollHeight > b.clientHeight) seguir(false); }, { passive: true });
$('#mensagens').addEventListener('click', (e) => { if (e.target.closest('summary, .mais')) seguir(false); }); // abriu um cartão para ler
function rolar(forcar) {
  const b = $('#mensagens'); conferirRolagem(); if (forcar) seguindo = true;
  if (seguindo) { b.scrollTop = b.scrollHeight; ultimoTopo = b.scrollTop; }
  mostrarIrFim();
}
// redesenhar a mesma conversa sem fechar o que está aberto nem recarregar imagem (senão o texto pula)
function guardarTela(box) {
  const midia = new Map();
  for (const m of box.querySelectorAll('.preview')) { const s = m.getAttribute('src'); midia.set(s, [...(midia.get(s) || []), m]); }
  return { midia, abertos: new Set([...box.querySelectorAll('details[open][data-id]')].map((d) => d.dataset.id)), galerias: new Set([...box.querySelectorAll('.galeria.aberta .mini')].map((m) => m.dataset.id)) };
}
function devolverTela(box, { midia, abertos, galerias }) {
  for (const d of box.querySelectorAll('details[data-id]')) if (abertos.has(d.dataset.id)) d.open = true;
  for (const g of box.querySelectorAll('.galeria')) if (galerias.has(g.querySelector('.mini')?.dataset.id)) { g.classList.add('aberta'); atualizarGaleria(g); }
  for (const m of box.querySelectorAll('.preview')) { const velha = midia.get(m.getAttribute('src'))?.shift(); if (velha) m.replaceWith(velha); }
}
function bolhaUsuario(t) { const m = el('div', 'msg usuario'); m.append(el('div', 'bolha', esc(t) + midias(t))); return m; }

function resumoFerramenta(nome, e = {}) {
  const r = e.command || e.file_path || e.pattern || e.url || e.query || e.description || e.prompt || e.path || '';
  return String(r).split('\n')[0].slice(0, 160);
}
function cartaoFerramenta(p) {
  const d = el('details', 'ferr' + (p.resultado != null ? (p.erro ? ' falha' : ' ok') : ''));
  d.dataset.id = p.id;
  d.innerHTML = `<summary><span class="estado"></span><b>${esc(p.nome)}</b><span class="resumo">${esc(resumoFerramenta(p.nome, p.entrada))}</span></summary>`
    + `<pre class="entrada">${esc(JSON.stringify(p.entrada, null, 2))}</pre>`
    + (p.resultado != null ? `<pre class="saida">${esc(p.resultado)}</pre>` : '');
  return d;
}
function preencherTexto(div, texto) { div.innerHTML = md(texto) + midias(texto); }

// ---------- miniaturas: imagens que o Claude abre aparecem no chat ----------
const IMG_EXT = /\.(png|jpe?g|gif|webp|bmp)$/i;
const VISIVEIS = 6;
const ehImagemLida = (p) => p.nome === 'Read' && IMG_EXT.test(p.entrada?.file_path || '');
function miniatura(p) {
  const caminho = p.entrada.file_path;
  const b = el('button', 'mini' + (p.erro ? ' falha' : ''));
  b.dataset.id = p.id; b.title = caminho.split(/[\\/]/).pop();
  const img = el('img'); img.src = '/arquivo?p=' + encodeURIComponent(caminho); img.loading = 'lazy'; img.alt = b.title;
  img.onerror = () => b.classList.add('falha');
  b.append(img); b.onclick = () => abrirVisor(img);
  return b;
}
function atualizarGaleria(g) {
  const minis = [...g.querySelectorAll('.mini')], ocultas = g.classList.contains('aberta') ? 0 : Math.max(0, minis.length - VISIVEIS);
  minis.forEach((m, i) => (m.hidden = i < ocultas));
  let mais = g.querySelector('.mais');
  if (!ocultas) { mais?.remove(); return; }
  if (!mais) { mais = el('button', 'mais'); mais.onclick = () => { g.classList.add('aberta'); atualizarGaleria(g); }; g.prepend(mais); }
  mais.textContent = '+' + ocultas; mais.title = 'Mostrar todas';
}
// coloca uma ferramenta no corpo da mensagem: imagem lida vira miniatura (agrupada), o resto vira cartão
function colocarFerramenta(corpo, p, antes = null) {
  if (ehImagemLida(p)) {
    let g = antes ? antes.previousElementSibling : corpo.lastElementChild;
    if (!g?.classList.contains('galeria')) { g = el('div', 'galeria'); corpo.insertBefore(g, antes); }
    const m = miniatura(p); g.append(m); atualizarGaleria(g); return m;
  }
  const c = cartaoFerramenta(p); corpo.insertBefore(c, antes); return c;
}

// visor em tela cheia (clique numa miniatura ou numa imagem da conversa)
const visor = el('div', 'visor'); visor.hidden = true;
visor.innerHTML = '<button class="vfechar" title="Fechar (Esc)">✕</button><button class="vant" title="Anterior (←)">‹</button>'
  + '<figure><img alt=""><figcaption></figcaption></figure><button class="vprox" title="Próxima (→)">›</button>';
document.body.append(visor);
let visorLista = [], visorI = 0;
function mostrarVisor() {
  const img = visorLista[visorI]; if (!img) return;
  visor.querySelector('img').src = img.src;
  const nome = decodeURIComponent(img.src.split('p=')[1] || '').split(/[\\/]/).pop();
  visor.querySelector('figcaption').textContent = `${nome}  ·  ${visorI + 1} / ${visorLista.length}`;
}
function abrirVisor(img) {
  visorLista = [...document.querySelectorAll('#mensagens .mini:not(.falha) img, #mensagens img.preview')];
  visorI = Math.max(0, visorLista.indexOf(img)); visor.hidden = false; mostrarVisor();
}
const passar = (d) => { if (!visorLista.length) return; visorI = (visorI + d + visorLista.length) % visorLista.length; mostrarVisor(); };
visor.querySelector('.vfechar').onclick = () => (visor.hidden = true);
visor.querySelector('.vant').onclick = (e) => { e.stopPropagation(); passar(-1); };
visor.querySelector('.vprox').onclick = (e) => { e.stopPropagation(); passar(1); };
visor.onclick = (e) => { if (e.target === visor) visor.hidden = true; };
document.addEventListener('keydown', (e) => {
  if (visor.hidden) return;
  if (e.key === 'Escape') visor.hidden = true; else if (e.key === 'ArrowLeft') passar(-1); else if (e.key === 'ArrowRight') passar(1);
});
document.addEventListener('click', (e) => { if (e.target.matches?.('#mensagens img.preview')) abrirVisor(e.target); });

function blocoAssistente(m, pedido) {
  const box = el('div', 'msg assistente'), corpo = el('div', 'corpo');
  for (const p of m.partes) {
    if (p.tipo === 'texto') { const t = el('div'); preencherTexto(t, p.texto); corpo.append(t); }
    else if (p.tipo === 'ferramenta') colocarFerramenta(corpo, p);
    else if (p.tipo === 'aviso') corpo.append(el('div', 'aviso', esc(ptErro(p.texto))));
  }
  box.append(corpo); box.append(rodapeMsg(m, pedido));
  return box;
}
function textoFalado(m) { return m.partes.filter((p) => p.tipo === 'texto').map((p) => p.texto).join('\n\n'); }
function rodapeMsg(m, pedido) {
  const meta = el('div', 'meta');
  if (m.duracao) meta.append(el('span', '', `${(m.duracao / 1000).toFixed(1)}s`));
  if (m.custo) meta.append(el('span', '', `US$ ${m.custo.toFixed(4)}`));
  const cp = el('button', '', 'copiar'); cp.onclick = () => navigator.clipboard.writeText(textoFalado(m));
  const ou = el('button', 'ouvirMsg', '🔊 Ouvir'); ou.onclick = () => falar(textoFalado(m));
  meta.append(cp, ou);
  return meta;
}
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('copiar') && e.target.parentElement.tagName === 'PRE') {
    navigator.clipboard.writeText(e.target.nextElementSibling.textContent);
    e.target.textContent = 'copiado!'; setTimeout(() => (e.target.textContent = 'copiar'), 1200);
  }
});

// ---------- anexos ----------
let anexos = []; // { nome, tipo, caminho|null, envio: Promise }
const tipoDe = (f) => (f.type.split('/')[0] || 'arquivo');
const ICONE = { image: '🖼️', video: '🎬', audio: '🎧' };
function desenharAnexos() {
  const box = $('#anexos'); box.innerHTML = '';
  for (const a of anexos) {
    const c = el('span', 'anexo' + (a.caminho ? '' : ' subindo'), `${ICONE[a.tipo] || '📄'} ${esc(a.nome)}${a.caminho ? '' : ' …'}`);
    const x = el('button', '', '✕'); x.title = 'Remover'; x.onclick = () => { anexos = anexos.filter((b) => b !== a); desenharAnexos(); };
    c.append(x); box.append(c);
  }
  botaoEnviar();
}
function anexar(files) {
  for (const f of files) {
    const nome = f.name && f.name !== 'image.png' ? f.name : `print-${Date.now()}.${(f.type.split('/')[1] || 'png').replace('jpeg', 'jpg')}`;
    const a = { nome, tipo: tipoDe(f), caminho: null };
    a.envio = fetch('/api/anexo?nome=' + encodeURIComponent(nome), { method: 'POST', body: f })
      .then((r) => r.json()).then((j) => { if (j.erro) throw new Error(j.erro); a.caminho = j.caminho; desenharAnexos(); })
      .catch((e) => { status('Falhou ao anexar ' + nome + ': ' + ptErro(e.message)); anexos = anexos.filter((b) => b !== a); desenharAnexos(); });
    anexos.push(a);
  }
  desenharAnexos(); $('#entrada').focus();
}
$('#clipe').onclick = () => $('#arquivoAnexo').click();
$('#arquivoAnexo').onchange = (e) => { anexar([...e.target.files]); e.target.value = ''; };
document.addEventListener('dragover', (e) => { e.preventDefault(); document.body.classList.add('arrastando'); });
document.addEventListener('dragleave', (e) => { if (!e.relatedTarget) document.body.classList.remove('arrastando'); });
document.addEventListener('drop', (e) => { e.preventDefault(); document.body.classList.remove('arrastando'); if (e.dataTransfer.files.length) anexar([...e.dataTransfer.files]); });
$('#entrada').addEventListener('paste', (e) => {
  const fs = [...(e.clipboardData?.files || [])]; if (fs.length) { e.preventDefault(); anexar(fs); }
});
async function textoComAnexos(texto) {
  if (!anexos.length) return texto;
  await Promise.all(anexos.map((a) => a.envio));
  const ok = anexos.filter((a) => a.caminho); anexos = []; desenharAnexos();
  if (!ok.length) return texto;
  const temMidia = ok.some((a) => a.tipo === 'video' || a.tipo === 'audio');
  return (texto || 'Analise os anexos.') + '\n\nAnexos:\n' + ok.map((a) => `- ${a.caminho}`).join('\n')
    + (temMidia ? '\n(vídeo/áudio: use a skill ver-ouvir para assistir/ouvir)' : '');
}

// ---------- enviar ----------
let foiDitado = false; // foiDitado: o que está na caixa veio do microfone
// mensagem ditada: acentos, palavras repetidas/grudadas… Qualquer problema (sem internet, demora) = vai como foi falada
async function corrigirDitado(texto) {
  if (texto.split(/\s+/).length < 3 || /^local:/.test($('#modelo').value) || navigator.onLine === false) return texto;
  try {
    const r = await fetch('/api/voz/corrigir', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, envio: true }), signal: AbortSignal.timeout(16000) });
    const j = await r.json();
    return r.ok && j.texto?.trim() ? j.texto.trim() : texto;
  } catch { return texto; }
}
let esperandoDitado = false;
async function enviar(texto) {
  if (esperandoDitado) return; // Enter duas vezes: manda uma só
  if (texto === undefined && rec?.esperar && rec.ocupado()) { // ditado offline: espera a última frase virar texto
    esperandoDitado = true; if (ouvindo) pararOuvir(); await rec.esperar(); esperandoDitado = false; status('');
  }
  const ditada = texto === undefined && foiDitado;
  texto = (texto ?? $('#entrada').value).trim();
  if (!texto && !anexos.length) return;
  if (enviando || acompanhando) { // este chat ainda trabalha: entra na fila dele, sem perder o texto
    const conv = atual?.id; if (!conv) return;
    foiDitado = false; $('#entrada').value = ''; ajustar(); const inteiro = await textoComAnexos(ditada && !pref.semCorrecao ? await corrigirDitado(texto) : texto), r = inteiro ? await FILA.criar(inteiro, conv) : { erro: 'vazio' };
    if (r.erro) { const c = $('#entrada'); c.value = c.value ? texto + ' ' + c.value : texto; ajustar(); }
    return status(r.erro ? '⚠️ Não consegui pôr na fila: ' + ptErro(r.erro) : '⏳ Está na fila. Começo assim que terminar aqui.');
  }
  const falado = texto; foiDitado = false;
  texto = await textoComAnexos(texto);
  if (!texto) return;
  pararFala();
  if (!atual) { atual = await api('/api/conversas', { method: 'POST' }); history.replaceState(null, '', '#' + atual.id); atual.mensagens = []; }
  $('#entrada').value = ''; ajustar();
  vazioEl.remove(); desenhado = '';
  const box = $('#mensagens');
  let bolha = bolhaUsuario(texto); box.append(bolha);
  const msgEl = el('div', 'msg assistente'), corpo = el('div', 'corpo');
  const pens = el('div', 'pensando', '<i></i><i></i><i></i>');
  corpo.append(pens); msgEl.append(corpo); box.append(msgEl); rolar(true);
  abrindo++; const vez = vezAqui = { id: atual.id, parar: false }, aqui = () => vezAqui === vez, acabou = () => { if (aqui()) { vezAqui = null; modoEnviando(false); } }; mandadas.set(vez.id, Date.now());
  modoEnviando(true); dispatchEvent(new Event('claudete:chat'));
  const inicio = Date.now(); let deuErro = false;
  if (ditada && falado && !pref.semCorrecao) {
    status('✍️ Corrigindo o que você falou…');
    const certo = await corrigirDitado(falado); if (aqui()) status('');
    if (vez.parar) { // apertou ■ antes de ir: a mensagem volta para a caixa
      bolha.remove(); msgEl.remove(); acabou(); mandadas.delete(vez.id); foiDitado = true;
      const c = $('#entrada'); c.value = c.value ? texto + ' ' + c.value : texto; ajustar(); return;
    }
    if (certo !== falado) { texto = certo + texto.slice(falado.length); const nova = bolhaUsuario(texto); bolha.replaceWith(nova); bolha = nova; rolar(); }
  }
  if (aqui() && atual.mensagens.length === 0) { porTitulo(atual.renomeada ? atual.titulo : texto.slice(0, 60)); }

  const msg = { papel: 'assistente', partes: [] };
  let textoAtual = null, divAtual = null;
  const cartoes = {};
  const r = await fetch(`/api/conversas/${vez.id}/enviar`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ texto, modo: $('#modo').value, modelo: $('#modelo').value, ditado: ditada && !texto.startsWith(falado) ? falado : undefined }) });
  if (r.status === 409) { const f = await FILA.criar(texto, vez.id); if (!aqui()) return; acabou(); if (f.erro) { $('#entrada').value = texto; ajustar(); } else status('⏳ Está na fila. Começo assim que terminar aqui.'); return abrir(vez.id); } // ainda trabalhando (ex.: pedido feito no celular): entra na fila e acompanha
  if (!r.ok) { corpo.innerHTML = `<div class="aviso">${esc(ptErro((await r.json()).erro) || 'Deu erro.')}</div>`; mandadas.delete(vez.id); acabou(); window.dispatchEvent(new Event('claudete:erro')); return; }
  carregarLista();

  const lendo = aqui() && (pref.lerResp || modoConversa) ? novaLeitura() : null; // começa a falar já nas primeiras frases
  const leitor = r.body.getReader(), dec = new TextDecoder();
  let buf = '';
  const evento = (o) => {
    if (!aqui()) return; // a pessoa foi para outro chat: a resposta fica guardada na conversa
    if (o.t === 'delta') {
      if (!textoAtual) { textoAtual = { tipo: 'texto', texto: '' }; msg.partes.push(textoAtual); divAtual = el('div'); corpo.insertBefore(divAtual, pens); }
      textoAtual.texto += o.texto; preencherTexto(divAtual, textoAtual.texto);
      lendo?.ver(textoAtual);
    } else if (o.t === 'ferramenta') {
      lendo?.fecharParte();
      textoAtual = null;
      const p = { tipo: 'ferramenta', id: o.id, nome: o.nome, entrada: o.entrada }; msg.partes.push(p);
      cartoes[o.id] = colocarFerramenta(corpo, p, pens);
      window.dispatchEvent(new CustomEvent('claudete:ferramenta', { detail: { nome: o.nome } })); // o mascote mostra o que está usando
    } else if (o.t === 'resultado') {
      const c = cartoes[o.id]; if (!c) return;
      if (c.classList.contains('mini')) { if (o.erro) c.classList.add('falha'); return; }
      c.classList.add(o.erro ? 'falha' : 'ok');
      c.append(el('pre', 'saida', esc(o.conteudo)));
    } else if (o.t === 'aviso') { // ex.: "🏠 Modo reserva: respondendo com o modelo local…"
      lendo?.fecharParte(); textoAtual = null;
      msg.partes.push({ tipo: 'aviso', texto: o.texto });
      corpo.insertBefore(el('div', 'aviso', esc(o.texto)), pens);
    } else if (o.t === 'fim') {
      pens.remove();
      if (o.erro) { deuErro = true; corpo.append(el('div', 'aviso', esc(ptErro(o.erro)))); window.dispatchEvent(new Event('claudete:erro')); }
      msg.custo = o.custo; msg.duracao = o.duracao;
      msgEl.append(rodapeMsg(msg, texto));
    }
    rolar();
  };
  try {
    while (true) {
      const { done, value } = await leitor.read(); if (done) break;
      buf += dec.decode(value, { stream: true });
      let i; while ((i = buf.indexOf('\n\n')) >= 0) { const bl = buf.slice(0, i); buf = buf.slice(i + 2);
        if (bl.startsWith('data: ')) evento(JSON.parse(bl.slice(6))); }
    }
  } catch (e) {
    // a conexão com a página caiu, mas o Claude continua trabalhando no servidor:
    // reabre a conversa, que mostra "Ainda rodando…" e se atualiza sozinha até terminar
    if (!aqui()) return void carregarLista();
    lendo?.terminar(() => {});
    acabou();
    acompanhando = { id: vez.id, desde: inicio };
    return abrir(vez.id);
  }
  pens.remove();
  if (!aqui()) { window.dispatchEvent(new Event('claudete:resposta')); return void carregarLista(); } // quem avisa que terminou é a lista
  acabou(); mandadas.delete(vez.id);
  const salva = await api('/api/conversas/' + vez.id); if (atual?.id === vez.id && !salva.erro) { atual = salva; porTitulo(atual.titulo); }
  carregarLista();
  window.dispatchEvent(new Event('claudete:resposta')); // ex.: o 📊 Uso se atualiza
  if (atual?.id === vez.id && !salva.rodando) acompanhando = null;
  if (!vez.parar) avisarFim({ segundos: (Date.now() - inicio) / 1000, erro: deuErro, lido: !!lendo });
  if (lendo) lendo.terminar(() => modoConversa && ouvir());
  else if (modoConversa && atual?.id === vez.id) ouvir();
}
function modoEnviando(on) {
  enviando = on; botaoEnviar();
}
// trabalhando e com a caixa vazia: ■ para. Com algo escrito: ↑ põe na fila deste chat
const vaiParar = () => enviando && !$('#entrada').value.trim() && !anexos.length;
function botaoEnviar() { const b = $('#enviar'), p = vaiParar(); b.classList.toggle('parar', p); b.textContent = p ? '■' : '↑'; b.title = p ? 'Parar' : enviando ? 'Pôr na fila deste chat (Enter)' : 'Enviar (Enter)'; }
$('#enviar').onclick = () => { if (!vaiParar()) return enviar(); if (vezAqui) { vezAqui.parar = true; api(`/api/conversas/${vezAqui.id}/parar`, { method: 'POST' }); } };
const ajustar = () => { const t = $('#entrada'); t.style.height = 'auto'; t.style.height = t.scrollHeight + 'px'; botaoEnviar(); };
$('#entrada').oninput = ajustar;
$('#entrada').onkeydown = (e) => { if (e.key === 'Enter' && !NO_CELULAR && !e.shiftKey && !e.isComposing) { e.preventDefault(); enviar(); } };

// ---------- voz: ouvir (reconhecimento do sistema) ----------
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let rec = null, ouvindo = false, modoConversa = false, timerSilencio = null, baseTexto = '';
const status = (t) => ($('#statusVoz').textContent = t || '');
// junta dois trechos garantindo UM espaço entre eles (o Safari manda cada frase nova sem espaço)
// o Safari também emenda frases DENTRO do mesmo trecho após uma pausa ("agoraUm belo dia"): separa minúscula+Maiúscula e pontuação+Maiúscula
const desgrudar = (t) => t.replace(/([a-zà-ÿ]{2})([A-ZÀ-Ý])/g, '$1 $2').replace(/([.!?])([A-ZÀ-Ý])/g, '$1 $2');
let timerComando = null, timerAviso = null;
const normalizarComando = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[.,!?;:"]/g, '').replace(/\s+/g, ' ').trim();
const CMD_DESFAZ = /^(desfaz|desfazer|desfaca|volta como estava)( isso| o ultimo)?$/;
const avisar = (t) => { if (!t) return; status(t); clearTimeout(timerAviso); timerAviso = setTimeout(() => ouvindo && marcarOuvindo(true), 3000); };
const juntarFala = (a, b) => { b = (b || '').trim(); if (!b) return a; if (!a || /\s$/.test(a)) return a + b; return a + ' ' + b; };
// O reconhecimento de voz do Safari ignora o "Allow" de Settings → Websites → Microphone e pergunta a cada
// vez que a página abre. O acesso comum ao microfone (getUserMedia) respeita o "Allow" sem perguntar, e a
// página fica com a permissão: então pegamos o microfone por ele primeiro (e soltamos na hora).
let micLiberado = null;
function liberarMic() {
  if (!micLiberado) {
    micLiberado = navigator.mediaDevices?.getUserMedia
      ? navigator.mediaDevices.getUserMedia({ audio: true }).then((s) => { s.getTracks().forEach((t) => t.stop()); return true; }).catch(() => false)
      : Promise.resolve(false);
  }
  return micLiberado;
}
// ---- vírgula automática: cada pausa na fala vira uma vírgula. Ela só existe no texto MOSTRADO; os comandos de voz
// trabalham no texto sem ela, e por isso "apaga" ou "pode enviar" depois de uma pausa não deixam vírgula sobrando.
const PAUSA_MS = 700; // pausa que separa as frases para os comandos de voz: não muda
const PAUSAS = { curta: 500, media: PAUSA_MS, longa: 1200 }; // pausa que vira vírgula: a pessoa escolhe em ⚙️ Configurações
const pausaVirgula = () => PAUSAS[pref.pausaVirgula] || PAUSA_MS;
// o Safari põe maiúscula depois de cada pausa: com a vírgula, estas palavras voltam para minúscula (nomes próprios ficam)
const COMUNS = new Set(('a o as os um uma uns umas e ou mas porém então aí daí que se quando como onde porque pois por para pra pro com sem de do da dos das no na nos nas em ao à até ' +
  'eu você vocês ele ela eles elas nós a gente me te lhe isso isto aquilo esse essa esses essas este esta aquele aquela meu minha seu sua nosso nossa ' +
  'não sim já só também agora depois antes hoje amanhã ontem aqui ali lá talvez tipo né tá ok bom beleza certo inclusive porque sempre nunca mais menos muito tudo todo toda cada qual quem ' +
  'é era foi está estava vai vou vamos tem tinha ter ser fazer faz pode queria quero acho sei deixa coloca').split(' '));
const semAcento = (t) => t.normalize('NFD').replace(/[^\p{L}\p{N}\s]/gu, '').toLowerCase().replace(/\s+/g, ' ').trim();
// fixo = até onde o texto já estava na caixa (digitado ou editado): ali não se mexe
function comVirgulas(t, marcos, fixo) {
  for (let m of [...marcos].sort((a, b) => b - a)) {
    if (t[m - 1] === ',') m--; // vírgula pedida por voz bem na pausa
    if (m <= fixo || !/[\p{L}\p{N}%)"”']$/u.test(t.slice(0, m)) || !/^,? +[\p{L}\p{N}"“(]/u.test(t.slice(m))) continue; // já tem pontuação, linha nova ou nada depois
    const resto = t.slice(m).replace(/^,/, '').replace(/^( +)(\p{Lu}\p{Ll}*)(?!\p{L})/u, (x, e, p) => (COMUNS.has(p.toLowerCase()) ? e + p.toLowerCase() : x));
    t = t.slice(0, m) + ',' + resto;
  }
  return t;
}
// o navegador às vezes reescreve o que já tinha mandado: acha onde a pausa foi parar (null = não dá para saber)
function novoLugar(velho, novo, m) {
  if (novo.startsWith(velho.slice(0, m))) return m;
  const v = velho.slice(0, m).match(/\S+/g) || [], n = [...novo.matchAll(/\S+/g)], alvo = semAcento(v.at(-1) || '');
  for (const d of [0, 1, -1, 2, -2]) { const w = n[v.length - 1 + d]; if (alvo && w && semAcento(w[0]) === alvo) return w.index + w[0].length; }
  return null;
}
const ajudaMic = (erro) => (erro === 'offline' ? 'não consegui escrever o que você falou. Tente de novo.' : (NO_CELULAR ? AJUDA_MIC_CELULAR : NO_WINDOWS ? AJUDA_MIC_WINDOWS : {
  'not-allowed': 'o Safari bloqueou o microfone. Vá em Safari → Settings → Websites → Microphone e escolha "Allow" para localhost. Depois recarregue a página.',
  'service-not-allowed': 'o Ditado do Mac está desligado. Ligue em System Settings → Keyboard → Dictation, depois recarregue a página.',
  'audio-capture': 'nenhum microfone encontrado. Confira em System Settings → Sound → Input.',
  'network': 'o reconhecimento de voz precisa de internet. Confira a conexão.',
  'language-not-supported': 'português (Brasil) não está no Ditado. Adicione em System Settings → Keyboard → Dictation → Languages → Edit.',
})[erro] || erro);
let ultimoDitado = '';
let preparandoMic = false;
// ditado do navegador; sem ele (ou sem internet, quando ele depende dela), o que a pessoa baixou em ⚙️ Configurações
let ditadoCaiu = false;
const qualDitado = () => (info.ouvirOffline && navigator.mediaDevices?.getUserMedia && (!SR || NO_CELULAR || ditadoCaiu || (NO_WINDOWS && !navigator.onLine)) ? DitadoOffline : SR);
function ouvir() {
  const Ditado = qualDitado();
  if (rec && Ditado && !ouvindo && !(rec instanceof Ditado)) rec = Ditado === DitadoOffline ? new DitadoOffline() : null;
  if (!Ditado && NO_CELULAR) { $('#entrada').focus(); status('🎤 Toque no microfone do teclado do celular e fale. Para o botão 🎤 funcionar aqui, baixe no computador: ⚙️ Configurações → Sem internet.'); return; }
  if (!Ditado) { // sem o reconhecimento do navegador, o ditado do próprio sistema escreve na caixa
    $('#entrada').focus(); status('🎤 Este navegador não tem ditado. Use o do computador: ' + (NO_WINDOWS ? 'aperte Windows + H' : 'aperte a tecla do microfone (F5)') + ' e fale. Ou abra a Claudete no ' + NAVEGADOR + '.'); return;
  }
  if (ouvindo || (enviando && modoConversa) || preparandoMic) return;
  if (rec?.ocupado?.()) { preparandoMic = true; rec.esperar().then(() => { preparandoMic = false; ouvir(); }); return; } // ainda escrevendo a frase anterior
  if (!rec) { preparandoMic = true; (NO_CELULAR ? Promise.resolve() : liberarMic()).then(() => { preparandoMic = false; rec = new Ditado(); ouvir(); }); return; }
  // reaproveita o mesmo reconhecedor: criar um novo a cada clique faz o Safari pedir permissão de novo
  rec.lang = 'pt-BR'; rec.continuous = true; rec.interimResults = true;
  // baseTexto = o que já está na caixa; corte = a partir de qual resultado (e de qual pedaço dele) a fala é nova
  // marcos = onde começa cada frase (cada pausa sua abre uma frase nova) — é o que os comandos de voz usam
  let corte = { i: 0, prefixo: '' }, ultimo = { total: 0, final: true, texto: '' }, escrito = null, marcos = [], ultimaFala = 0;
  let virgulas = []; // onde entram as vírgulas quando a pausa escolhida não é a média (na média, são os próprios marcos)
  let fixo = 0, mostrado = ''; // escrito = texto sem as vírgulas automáticas; mostrado = o que está na caixa
  const mostrar = () => { mostrado = ultimoDitado = $('#entrada').value = comVirgulas(escrito, pausaVirgula() === PAUSA_MS ? marcos : virgulas, fixo); foiDitado = !!mostrado; ajustar(); };
  const historico = [];
  const recomecar = () => { baseTexto = $('#entrada').value; corte = { i: 0, prefixo: '' }; ultimo = { total: 0, final: true, texto: '' }; escrito = mostrado = baseTexto; marcos = [baseTexto.length]; virgulas = [baseTexto.length];
    fixo = baseTexto.length - (baseTexto && baseTexto === ultimoDitado ? 1 : 0); }; // religou o microfone no meio do ditado: também é pausa
  // tudo o que o Safari mandou até agora fica "para trás": só conta fala nova daqui em diante
  const cortarAqui = () => { corte = ultimo.final ? { i: ultimo.total, prefixo: '' } : { i: ultimo.total - 1, prefixo: ultimo.texto }; };
  recomecar();
  rec.onresult = (e) => {
    const caixa = $('#entrada');
    if (caixa.value !== mostrado) {
      // você editou/apagou a caixa enquanto o mic estava ligado: o que já foi dito antes não volta
      escrito = mostrado = baseTexto = caixa.value; cortarAqui(); marcos = [baseTexto.length]; virgulas = [baseTexto.length]; fixo = baseTexto.length;
    }
    let fala = '';
    for (let i = corte.i; i < e.results.length; i++) {
      let t = e.results[i][0].transcript;
      if (i === corte.i && corte.prefixo) {
        if (t.startsWith(corte.prefixo)) t = t.slice(corte.prefixo.length);
        else { const n = desgrudar(corte.prefixo).trim().split(/\s+/).length; t = desgrudar(t).trim().split(/\s+/).slice(n).join(' '); }
      }
      fala = juntarFala(fala, desgrudar(t));
    }
    const n = e.results.length;
    ultimo = { total: n, final: n ? e.results[n - 1].isFinal : true, texto: n ? e.results[n - 1][0].transcript : '' };
    const novo = juntarFala(baseTexto, fala), agora = Date.now();
    // O Safari pode mandar eventos repetidos (mesmo texto) enquanto você está calado: esses NÃO contam como fala,
    // senão a pausa nunca é percebida e os comandos nunca são conferidos.
    const mudou = novo !== escrito;
    if (mudou) {
      const fim = novo.startsWith(escrito.trimEnd()) ? escrito.length : novoLugar(escrito, novo, escrito.trimEnd().length);
      const levar = (l) => [...new Set(l.map((m) => novoLugar(escrito, novo, m)).filter((m) => m !== null))];
      marcos = levar(marcos); virgulas = levar(virgulas);
      if (agora - ultimaFala > PAUSA_MS && fim !== null && novo.slice(fim).trim() && marcos.at(-1) !== fim) marcos.push(fim);
      if (agora - ultimaFala > pausaVirgula() && fim !== null && novo.slice(fim).trim() && !virgulas.includes(fim)) virgulas.push(fim);
      if (semAcento(novo) !== semAcento(escrito)) ultimaFala = agora; // só acertou acento/pontuação: não é fala nova
      escrito = novo; mostrar();
    }
    if (mudou || !timerComando) { clearTimeout(timerComando); timerComando = setTimeout(verComando, 900); }
    if (modoConversa && mudou) { clearTimeout(timerSilencio); const mandar = () => { if (rec.ocupado?.()) timerSilencio = setTimeout(mandar, 400); else { pararOuvir(); enviar(); } }; timerSilencio = setTimeout(mandar, 1600); }
  };
  // comandos: ditos SOZINHOS, depois de uma pausa (a lista e a interpretação ficam em comandos.js)
  // Onde pode começar o comando: a última pausa que detectei (marco) e, como reserva, as palavras com
  // inicial maiúscula perto do fim — o Safari põe maiúscula depois de cada pausa, mesmo quando reescreve o
  // texto inteiro e a pausa se perde (foi o que aconteceu com "…teste de texto Pode enviar texto").
  function iniciosPossiveis() {
    const lista = marcos.length ? [marcos.at(-1)] : [];
    const palavras = [...escrito.matchAll(/\S+/g)].slice(-16).reverse();
    for (const w of palavras) if (/^\p{Lu}/u.test(w[0]) && !lista.includes(w.index)) lista.push(w.index);
    return lista;
  }
  function verComando() {
    timerComando = null;
    if (!window.comandosVoz) return avisar('⚠️ Os comandos de voz não carregaram — aperte ' + RECARREGAR + '');
    if ($('#entrada').value !== mostrado) return;
    let r = null, antes = '', ms = [];
    for (const [n, ini] of iniciosPossiveis().entries()) {
      const frase = escrito.slice(ini).trim(); if (!frase) continue;
      antes = escrito.slice(0, ini).replace(/\s+$/, '');
      ms = marcos.filter((m) => m < ini);
      const principal = n === 0 && ini === marcos.at(-1);
      if (CMD_DESFAZ.test(normalizarComando(frase))) {
        const h = historico.pop();
        r = h ? { ...h, aviso: '↩️ Desfeito', desfaz: true } : { texto: antes, marcos: ms, aviso: 'Nada para desfazer', desfaz: true };
        break;
      }
      try { r = window.comandosVoz?.interpretar(frase, antes, ms); } catch (e) { console.error(e); r = null; }
      if (r?.deixar && !principal) r = null; // na reserva, só vale comando que dá para aplicar
      if (r) break;
    }
    if (!r) return;
    if (r.deixar) return avisar(r.deixar); // parecia comando mas não deu para aplicar: fica como texto
    if (!r.desfaz) historico.push({ texto: antes, marcos: ms, fixo, virgulas: virgulas.filter((m) => m < antes.length) });
    clearTimeout(timerSilencio);
    aplicar(r.texto, r.marcos, r.fixo ?? fixoDepois(antes, r.texto), r.virgulas ?? virgulasDepois(antes, r.texto)); avisar(r.aviso);
    if (r.remoto) corrigirRemoto(r.remoto, r.texto);
    if (r.acao === 'enviar') { pararOuvir(); enviar(); }
    else if (r.acao === 'parar') pararOuvir();
    else if (r.acao === 'ler') falar(mostrado || 'A caixa está vazia.');
    else if (r.acao === 'lerResposta') { const u = [...(atual?.mensagens || [])].reverse().find((x) => x.papel !== 'usuario'); falar(u ? textoFalado(u) : 'Ainda não tem resposta nesta conversa.'); }
    else if (r.acao === 'pararLeitura') pararFala();
    else if (r.acao === 'pausarLeitura') pausarFala(true);
    else if (r.acao === 'continuarLeitura') pausarFala(false);
    else if (r.acao === 'maisRapido' || r.acao === 'maisDevagar') mudarVelocidade(r.acao === 'maisRapido' ? 1 : -1);
    else if (r.acao === 'maisAlto' || r.acao === 'maisBaixo') aplicarVolume(vol() + (r.acao === 'maisAlto' ? 0.2 : -0.2));
  }
  function fixoDepois(antes, depois) { // o comando mexeu antes do limite? o limite anda junto
    let i = 0; while (i < antes.length && antes[i] === depois[i]) i++;
    return i < fixo ? Math.max(0, fixo + depois.length - antes.length) : fixo;
  }
  function virgulasDepois(antes, depois) { // o que vem antes do trecho mexido fica; o que vem depois anda junto
    const a = antes.toLowerCase(), b = depois.toLowerCase(), max = Math.min(a.length, b.length), d = b.length - a.length;
    let ini = 0; while (ini < max && a[ini] === b[ini]) ini++;
    let fim = 0; while (fim < max - ini && a.at(-1 - fim) === b.at(-1 - fim)) fim++;
    return virgulas.filter((m) => m < a.length && (m <= ini || m >= a.length - fim)).map((m) => (m <= ini ? m : m + d));
  }
  function aplicar(texto, ms, novoFixo, vs) {
    virgulas = vs.filter((m) => m <= texto.length);
    escrito = baseTexto = texto; cortarAqui();
    marcos = ms.filter((m) => m <= texto.length); fixo = Math.min(novoFixo, texto.length); mostrar();
  }
  // acentuação, ortografia, "reescreve o texto…": quem faz é o Claude (modelo rápido), pelo servidor
  async function corrigirRemoto(pedido, bruto) {
    const base = mostrado; // vai com as vírgulas das pausas
    try {
      const resp = await fetch('/api/voz/corrigir', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto: base, pedido }) });
      const j = await resp.json().catch(() => ({}));
      if (!resp.ok || typeof j.texto !== 'string' || !j.texto.trim()) throw new Error(j.erro || 'sem resposta');
      const agora = $('#entrada').value, novo = j.texto.trim();
      if (agora !== mostrado || !agora.startsWith(base) || !escrito.startsWith(bruto)) return avisar('O texto mudou enquanto eu corrigia — deixei como estava');
      const d = novo.length - bruto.length;
      escrito = novo + escrito.slice(bruto.length);
      baseTexto = novo + baseTexto.slice(bruto.length);
      marcos = [novo.length, ...marcos.filter((m) => m > bruto.length).map((m) => m + d)]; fixo = novo.length - 1;
      virgulas = [novo.length, ...virgulas.filter((m) => m > bruto.length).map((m) => m + d)];
      mostrar(); avisar('✍️ Corrigido (diga "desfaz" para voltar)');
    } catch (e) { avisar('Não consegui corrigir: ' + ptErro(e.message)); }
  }
  rec.onerror = (e) => {
    if (e.error === 'no-speech' || e.error === 'aborted') return;
    // o ditado do navegador precisa de internet e ela caiu: passa para o offline sem a pessoa fazer nada
    if (!(rec instanceof DitadoOffline) && ['network', 'service-not-allowed', 'language-not-supported'].includes(e.error)) {
      ditadoCaiu = true;
      if (qualDitado() === DitadoOffline) { try { rec.abort?.(); } catch {} rec.onend = rec.onresult = null; ouvindo = false; rec = new DitadoOffline(); return ouvir(); }
    }
    ouvindo = false; marcarOuvindo(false);
    status('Microfone: ' + ajudaMic(e.error));
  };
  rec.onend = () => { if (ouvindo && modoConversa && !enviando) { recomecar(); try { rec.start(); } catch {} } else if (ouvindo) marcarOuvindo(false); };
  rec.start(); marcarOuvindo(true);
}
function pararOuvir() { clearTimeout(timerSilencio); clearTimeout(timerComando); ouvindo = false; try { rec?.stop(); } catch {} marcarOuvindo(false);
  if (rec?.ocupado?.()) { status('✍️ Escrevendo o que você falou…'); rec.esperar().then(() => { if (!ouvindo && !enviando) status(''); }); } }
function marcarOuvindo(on) { ouvindo = on; $('#mic').classList.toggle('ouvindo', on); status(on ? (modoConversa ? '🎙️ Ouvindo… pode falar (envia sozinho quando você parar)' : '🎙️ Ditando… pause e diga "apaga", "apaga palavra", "troca X por Y" ou "desfaz"') : (modoConversa ? 'Modo conversa ligado' : '')); }
$('#mic').onclick = () => (ouvindo ? pararOuvir() : ouvir());
document.addEventListener('keydown', (e) => { if ((NO_WINDOWS ? e.ctrlKey : e.altKey) && e.code === 'Space') { e.preventDefault(); ouvindo ? pararOuvir() : ouvir(); } });
$('#conversaVoz').onclick = () => {
  modoConversa = !modoConversa; $('#conversaVoz').classList.toggle('on', modoConversa);
  if (modoConversa) ouvir(); else { pararOuvir(); pararFala(); status(''); }
};

// ---------- voz: falar ----------
// Fila de frases: a leitura começa enquanto a resposta ainda está chegando.
// Controles no tocador (⏸ ⏭ ⏹, velocidade, voz) e por voz ("para de ler", "repete", "mais rápido").
let audioEl = null, uttAtual = null;
let filaFala = [], falaAtual = null, pausadoFala = false, esperandoMais = false, aoAcabarFala = null, geracaoFala = 0, leituraAtual = null, elevenFalhou = false;
const VELOCIDADES = [0.8, 0.9, 1, 1.15, 1.3, 1.5, 1.75, 2];
let noPapo = false; // o papo rápido tem velocidade, voz e tom próprios (papo.js liga e desliga)
let papoVozMac = '', papoVozLocal = '', papoTom = 1;
// 🧸 voz de boneco animado: a frase chega com uma marca ("[bravo] …") que muda tom, velocidade e volume; vale até a próxima marca
let papoBoneco = false, emocaoFala = 'normal';
const EMOCOES = { normal: [1.35, 1, 1], animado: [1.6, 1.12, 1], bravo: [0.8, 1.1, 1], triste: [1.05, 0.85, 0.85], segredo: [1.2, 0.88, 0.5], narrador: [1, 1, 1], fininho: [1.95, 1.08, 1], grosso: [0.55, 0.95, 1], monstro: [0.1, 0.85, 1] };
const MARCA_VOZ = /\[([a-z]+)\]\s*/g, semMarcas = (t) => t.replace(MARCA_VOZ, '');
const vel = () => (noPapo ? pref.velPapo : pref.velFala) || 1;
// O Safari exagera: pedir 1,5× fala a 2,6×. Tabela medida com testes/medir-velocidade.mjs: [velocidade real, o que pedir a ele]
const SAFARI = /AppleWebKit/.test(navigator.userAgent) && !/Chrome|Chromium|Edg/.test(navigator.userAgent);
const REAL_SAFARI = [[0.8, 0.6], [0.87, 0.7], [0.95, 0.85], [1, 1], [1.48, 1.15], [1.89, 1.3], [2.57, 1.5]];
function taxaVoz(v) {
  if (!SAFARI) return v;
  const i = REAL_SAFARI.findIndex(([r]) => r >= v); if (i <= 0) return REAL_SAFARI.at(i)[1];
  const [r0, p0] = REAL_SAFARI[i - 1], [r1, p1] = REAL_SAFARI[i]; return p0 + (p1 - p0) * (v - r0) / (r1 - r0);
}
// volume da narração (0 a 1), barrinha no topo; vale pra voz do Mac, ElevenLabs e voz local
const vol = () => (typeof pref.volFala === 'number' ? pref.volFala : 1);
function aplicarVolume(v) {
  pref.volFala = Math.max(0, Math.min(1, Math.round(v * 20) / 20)); guardar();
  const pct = Math.round(vol() * 100);
  $('#volFala').value = pct; $('#volNum').textContent = pct + '%';
  $('#volIcone').textContent = pct === 0 ? '🔇' : pct < 40 ? '🔈' : pct < 75 ? '🔉' : '🔊';
  $('#volFala').style.setProperty('--pct', pct + '%');
  if (audioEl) audioEl.volume = vol(); // ElevenLabs / voz local: muda na hora
  else if (falaAtual && !pausadoFala && !usaEleven()) { calar(); tocarItem(falaAtual); } // voz do Mac só muda recomeçando a frase
}
// "eleven" = ElevenLabs (se cair, o servidor já responde com a voz local); "local" = Kokoro no próprio Mac, offline
const usaEleven = () => $('#motorVoz').value !== 'mac' && !elevenFalhou;
// a voz pedida, se estiver pronta neste computador; senão a melhor grátis: a offline, e por último a do próprio computador
function motorFala(pedido) {
  if (pedido === 'mac' || (pedido === 'eleven' && info.elevenlabs)) return pedido;
  return info.vozLocal ? 'local' : 'mac';
}
// deixa os seletores do topo de acordo com o que existe neste computador (roda ao abrir e quando uma chave muda)
async function verFerramentas() {
  info = await api('/api/info');
  const marcar = (o, tem, falta) => { o.dataset.nome ??= o.textContent; o.disabled = !tem; o.textContent = o.dataset.nome + (tem ? '' : falta); };
  const s = $('#motorVoz');
  marcar(s.querySelector('[value=eleven]'), info.elevenlabs, ' (não conectado)');
  marcar(s.querySelector('[value=local]'), info.vozLocal !== false, ' (não instalada)');
  s.value = motorFala(pref.motorVoz || 'eleven'); // a escolha da pessoa fica guardada: conectou de novo, volta sozinha
  if (info.modelosLocais) {
    const g = $('#modelo optgroup');
    for (const o of g.children) marcar(o, info.modelosLocais.includes(o.value.slice(6)), ' (não instalado)');
    for (const m of info.modelosLocais) if (![...g.children].some((o) => o.value === 'local:' + m)) { const o = el('option'); o.value = 'local:' + m; o.textContent = m + ' (local)'; g.append(o); }
    if (pref.modelo && $('#modelo').value !== pref.modelo) $('#modelo').value = pref.modelo;
  }
  dispatchEvent(new Event('claudete:ferramentas'));
}

function limparParaFala(t) {
  return t.replace(/```[\s\S]*?```/g, ' (código na tela). ').replace(/```[\s\S]*$/, ' ')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/^\s*\|?[\s:|-]*-{3,}[\s:|-]*$/gm, ' ') // linha separadora de tabela
    .replace(/\|/g, ', ')
    .replace(/!\[[^\]]*\]\([^)]+\)/g, ' ').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/https?:\/\/\S+/g, 'link')
    .replace(/\b[A-Za-z]:(?:\\[^\\\n:*?"<>|]+)*\\([\w.\-]+)/g, '$1').replace(/~?(?:\/[\w.\-]+){2,}\/([\w.\-]+)/g, '$1') // caminho de arquivo: só o nome
    .replace(/\p{Extended_Pictographic}\uFE0F?/gu, '')
    .replace(/[*_#>~]+/g, '').replace(/^\s*(?:[-•]|\d+\.)\s+/gm, '')
    .replace(/\n+/g, '. ').replace(/([.!?:;,])(\s*[.,])+/g, '$1').replace(/^[\s.,]+/, '').replace(/\s{2,}/g, ' ').replace(/\s+([.,!?;:])/g, '$1').trim();
}
function enfileirarFala(texto) {
  const t = limparParaFala(texto || ''), boneco = noPapo && papoBoneco;
  if (!/[\p{L}\p{N}]/u.test(boneco ? semMarcas(t) : t)) { if (boneco) for (const m of t.matchAll(MARCA_VOZ)) emocaoFala = m[1]; return; }
  let frases = t.split(boneco ? /(?<=[.!?…])\s+|(?=\[[a-z]+\])/ : /(?<=[.!?…])\s+/); // só corta em pontuação seguida de espaço ("video.mp4" fica inteiro)
  if (usaEleven() && !noPapo) { // (no papo vai frase a frase, para responder logo) ElevenLabs: blocos maiores = menos pedidos e entonação melhor
    const blocos = []; for (const f of frases) { if (blocos.length && (blocos.at(-1) + f).length < 320) blocos[blocos.length - 1] += ' ' + f; else blocos.push(f); }
    frases = blocos;
  }
  if (boneco) frases = frases.map((f) => { for (const m of f.matchAll(MARCA_VOZ)) emocaoFala = m[1]; f = semMarcas(f); return /[\p{L}\p{N}]/u.test(f) ? `[${emocaoFala}] ${f}` : ''; });
  filaFala.push(...frases.map((f) => f.trim()).filter(Boolean));
  if (!falaAtual && !pausadoFala) tocarProxima();
  mostrarPlayer();
}
function tocarProxima() {
  falaAtual = filaFala.shift() || null;
  if (falaAtual) tocarItem(falaAtual);
  else if (!esperandoMais) { const f = aoAcabarFala; aoAcabarFala = null; f?.(); }
  mostrarPlayer();
}
const cacheEleven = new Map();
let avisouVozGratis = false;
function pedirEleven(t, motor = $('#motorVoz').value) {
  const vozLocal = noPapo && motor === 'local' && papoVozLocal || undefined, chave = motor + '|' + (vozLocal || '') + '|' + t;
  if (!cacheEleven.has(chave)) {
    const p = fetch('/api/tts', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto: t, motor, vozLocal }) })
      .then(async (r) => { if (!r.ok) throw new Error((await r.json().catch(() => ({}))).erro || 'erro ' + r.status);
        if (motor === 'eleven' && r.headers.get('X-Voz') === 'local') { // o servidor já trocou pela voz offline
          cacheEleven.delete(chave);
          if (!avisouVozGratis) { avisouVozGratis = true; status('🔊 O ElevenLabs não respondeu: lendo com a voz offline, grátis.'); }
        }
        return URL.createObjectURL(await r.blob()); });
    p.catch(() => cacheEleven.delete(chave));
    cacheEleven.set(chave, p);
    if (cacheEleven.size > 40) cacheEleven.delete(cacheEleven.keys().next().value);
  }
  return cacheEleven.get(chave);
}
function vozMac() {
  const vs = speechSynthesis.getVoices().filter((v) => /^pt/i.test(v.lang || ''));
  const br = vs.filter((v) => /BR/i.test(v.lang));
  return (noPapo && vs.find((v) => v.voiceURI === papoVozMac)) || vs.find((v) => v.voiceURI === pref.vozMac) || br.find((v) => /premium|enhanced|aprimorad|melhorad|natural/i.test(v.voiceURI + v.name))
    || br.find((v) => /Francisca|Antonio|Luciana|Felipe/.test(v.name)) || br[0] || vs[0] || null;
}
function tocarItem(t) {
  const g = ++geracaoFala;
  const seguir = () => { if (g === geracaoFala && !pausadoFala) tocarProxima(); };
  $('#pTexto').textContent = t;
  if (usaEleven()) {
    pedirEleven(t).then((url) => {
      if (g !== geracaoFala) return;
      audioEl = novoAudio(url); audioEl.playbackRate = vel(); audioEl.volume = vol(); audioEl.onended = seguir;
      audioEl.play().catch((e) => {
        if (g !== geracaoFala || pausadoFala || e.name === 'AbortError') return; // só foi interrompido
        audioEl = null; elevenFalhou = true; // o navegador bloqueou o som: segue com a voz do computador, sem ficar mudo
        if (!noPapo) status('🔊 O navegador bloqueou esta voz: lendo com a do computador. Clique na página e ela volta na próxima leitura.');
        falarMac(t, seguir);
      });
      if (filaFala[0]) pedirEleven(filaFala[0]).catch(() => {}); // já prepara a próxima
    }, (e) => {
      if (g !== geracaoFala) return;
      elevenFalhou = true; status('🔊 Lendo com a voz do computador, grátis (a outra voz não respondeu: ' + ptErro(e.message) + ')');
      falarMac(t, seguir);
    });
  } else falarMac(t, seguir);
}
function falarMac(t, fim) {
  if (!speechSynthesis.getVoices().length && !falarMac.esperou) { // o Safari carrega as vozes atrasado: espera antes de cair numa voz em inglês
    falarMac.esperou = true; const g = geracaoFala;
    return setTimeout(() => g === geracaoFala && falarMac(t, fim), 600);
  }
  const emocao = noPapo && papoBoneco && /^\[([a-z]+)\]/.exec(t)?.[1], [tom, ritmo, forca] = emocao ? EMOCOES[emocao] || EMOCOES.normal : [1, 1, 1];
  if (emocao) { t = semMarcas(t); dispatchEvent(new CustomEvent('claudete:emocao', { detail: emocao })); }
  const u = new SpeechSynthesisUtterance(t); u.lang = 'pt-BR';
  const v = vozMac(); if (v) u.voice = v;
  else if (!falarMac.avisou) { falarMac.avisou = true; status('⚠️ Não achei voz em português — escolha ElevenLabs em "Voz" ou ' + (NO_WINDOWS ? 'abra a Claudete no Edge.' : 'baixe a Luciana (ver dica).')); }
  if (noPapo) u.pitch = Math.max(0.1, Math.min(2, papoTom * tom)); u.rate = taxaVoz(vel() * ritmo); u.volume = vol() * forca; u.onend = fim; u.onerror = fim;
  uttAtual = u; // o Safari perde o "onend" se a fala não estiver guardada em algum lugar
  speechSynthesis.speak(u);
}
function calar() { geracaoFala++; speechSynthesis.cancel(); if (audioEl) { audioEl.onended = null; audioEl.pause(); } }
function pararFala() {
  calar(); audioEl = null; filaFala = []; falaAtual = null; pausadoFala = false; esperandoMais = false; aoAcabarFala = null; leituraAtual = null; emocaoFala = 'normal';
  mostrarPlayer();
}
function pausarFala(pausar = !pausadoFala) {
  if (pausar === pausadoFala) return;
  pausadoFala = pausar;
  if (pausar) { if (audioEl) audioEl.pause(); else { geracaoFala++; speechSynthesis.cancel(); } }
  else if (audioEl && falaAtual && !audioEl.ended) { const g = ++geracaoFala; audioEl.onended = () => g === geracaoFala && !pausadoFala && tocarProxima(); audioEl.play(); }
  else if (falaAtual) tocarItem(falaAtual); // voz do Mac: recomeça a frase
  else tocarProxima();
  mostrarPlayer();
}
function pularFala() { calar(); audioEl = null; pausadoFala = false; tocarProxima(); }
function mudarVelocidade(passo) {
  const i = VELOCIDADES.findIndex((v) => v >= vel());
  pref[noPapo ? 'velPapo' : 'velFala'] = VELOCIDADES[Math.max(0, Math.min(VELOCIDADES.length - 1, (i < 0 ? 1 : i) + passo))]; guardar(); aplicarVelocidade();
}
function aplicarVelocidade() {
  if (!noPapo) $('#pVel').value = String(vel());
  if (audioEl) audioEl.playbackRate = vel();
  else if (falaAtual && !pausadoFala) { calar(); tocarItem(falaAtual); } // a voz do Mac só muda recomeçando a frase
}
function mostrarPlayer() {
  const p = $('#player'); if (!p) return;
  p.hidden = !(falaAtual || filaFala.length || esperandoMais);
  $('#pPausa').textContent = pausadoFala ? '▶︎' : '⏸';
  $('#pPausa').title = pausadoFala ? 'Continuar' : 'Pausar';
  p.classList.toggle('pausado', pausadoFala);
  if (!falaAtual) $('#pTexto').textContent = esperandoMais ? 'esperando a resposta…' : '';
  $('#pVoz').hidden = usaEleven();
}
// lê uma resposta inteira de uma vez (botão "ouvir", "repete", "lê o texto")
function falar(texto, depois) { pararFala(); elevenFalhou = false; aoAcabarFala = depois || null; enfileirarFala(texto); if (!falaAtual && !filaFala.length) tocarProxima(); }

// lê a resposta enquanto ela chega: manda para a fila cada frase que já terminou
function novaLeitura() {
  pararFala(); elevenFalhou = false;
  const L = { parte: null, ate: 0 };
  leituraAtual = L; esperandoMais = true; mostrarPlayer();
  const viva = () => leituraAtual === L;
  L.ver = (p) => {
    if (!viva()) return;
    if (p !== L.parte) { L.fecharParte(); L.parte = p; L.ate = 0; }
    let resto = p.texto.slice(L.ate);
    if (((p.texto.match(/```/g) || []).length) % 2) resto = resto.slice(0, Math.max(0, resto.lastIndexOf('```'))); // bloco de código ainda aberto
    let fim = -1, fimPar = -1;
    for (const m of resto.matchAll(/[.!?…:](?=\s)|\n/g)) { fim = m.index + m[0].length; if (m[0] === '\n' && resto[m.index - 1] === '\n') fimPar = fim; }
    if (usaEleven() && !noPapo && fim < 280) fim = fimPar; // ElevenLabs: espera fechar o parágrafo (ou juntar um bom pedaço)
    if (fim > 0) { enfileirarFala(resto.slice(0, fim)); L.ate += fim; }
  };
  L.fecharParte = () => { if (viva() && L.parte) { enfileirarFala(L.parte.texto.slice(L.ate)); L.ate = L.parte.texto.length; } };
  L.terminar = (depois) => {
    if (!viva()) return;
    L.fecharParte(); esperandoMais = false; leituraAtual = null; aoAcabarFala = depois || null;
    if (!falaAtual && !filaFala.length) tocarProxima(); else mostrarPlayer();
  };
  return L;
}

$('#mic').addEventListener('click', pararFala, true);
$('#pPausa').onclick = () => pausarFala();
$('#pPular').onclick = pularFala;
$('#pParar').onclick = pararFala;
$('#pVel').onchange = (e) => { pref.velFala = Number(e.target.value); guardar(); aplicarVelocidade(); };
// barrinha de volume: enquanto arrasta muda o áudio na hora; a voz do Mac recomeça a frase só ao soltar
$('#volFala').oninput = (e) => { const v = Number(e.target.value) / 100; if (audioEl || usaEleven()) aplicarVolume(v); else { pref.volFala = v; $('#volNum').textContent = e.target.value + '%'; } };
$('#volFala').onchange = (e) => aplicarVolume(Number(e.target.value) / 100);
$('#volIcone').onclick = (e) => { e.preventDefault(); if (vol() > 0) { pref.volAntes = vol(); aplicarVolume(0); } else aplicarVolume(pref.volAntes || 1); }; // clique no alto-falante: muta/desmuta
aplicarVolume(vol());
$('#pVoz').onchange = (e) => { pref.vozMac = e.target.value; guardar(); if (falaAtual && !audioEl && !pausadoFala) { calar(); tocarItem(falaAtual); } };
function listarVozes() {
  const vs = speechSynthesis.getVoices().filter((v) => /^pt/i.test(v.lang || ''));
  const s = $('#pVoz'), escolhida = vozMac();
  s.innerHTML = '';
  for (const v of vs) { const o = document.createElement('option'); o.value = v.voiceURI; o.textContent = `${v.name} (${v.lang.replace('_', '-')})`; s.append(o); }
  if (escolhida) s.value = escolhida.voiceURI;
}
speechSynthesis.addEventListener?.('voiceschanged', listarVozes);
$('#pVel').value = String(vel());
document.addEventListener('keydown', (e) => {
  if ($('#player').hidden || e.target.matches?.('textarea, input, select')) return;
  if (e.key === 'Escape') pararFala();
  else if (e.key === ' ') { e.preventDefault(); pausarFala(); }
});

// ---------- preferências ----------
for (const id of ['modo', 'modelo', 'motorVoz']) { const s = $('#' + id); if (pref[id] != null) s.value = pref[id]; s.onchange = () => { pref[id] = s.value; guardar(); }; }
const lerBtn = $('#lerResp');
lerBtn.classList.toggle('on', !!pref.lerResp);
lerBtn.onclick = () => { pref.lerResp = !pref.lerResp; guardar(); lerBtn.classList.toggle('on', pref.lerResp); if (!pref.lerResp) pararFala(); };

// ---------- início ----------
addEventListener('online', () => { ditadoCaiu = false; }); // a internet voltou: tenta de novo o ditado do navegador
addEventListener('claudete:chaves', () => verFerramentas().catch(() => {}));
(async () => {
  await verFerramentas();
  $('#pasta').textContent = '📁 ' + (info.workdir || 'pasta ainda não escolhida');
  await carregarLista();
  if (location.hash.length > 1) abrir(location.hash.slice(1)); else if (!NO_CELULAR) $('#entrada').focus();
  speechSynthesis.getVoices();
})();
