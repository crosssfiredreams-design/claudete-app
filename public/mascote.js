// ---------- Mascote: bonequinho laranja que anda em cima da caixa de texto e reage ao que acontece ----------
// Estados: livre (passeia), bravo (mouse em cima), trabalhando (Claudete rodando), feliz (terminou),
// tonto (erro / cutucadas demais), dormindo (muito tempo parado), falando (lendo em voz alta),
// ouvindo (microfone ligado), olhando (você digitando).
(() => {
  const caixa = document.querySelector('footer .caixa'); if (!caixa) return;
  const LARG = 82, DORME_MS = 3 * 60 * 1000;

  const raiz = document.createElement('div'); raiz.id = 'mascote';
  raiz.innerHTML = `
    <div class="m-salto"><div class="m-vira"><div class="m-boneco" title="">
      <div class="m-sombra"></div>
      <div class="m-perna p1"></div><div class="m-perna p2"></div><div class="m-perna p3"></div><div class="m-perna p4"></div>
      <div class="m-cima">
        <div class="m-orelha e"></div><div class="m-orelha d"></div>
        <div class="m-corpo"><div class="m-rosto">
          <div class="m-sobr e"></div><div class="m-sobr d"></div>
          <div class="m-olho e"></div><div class="m-olho d"></div>
          <div class="m-boca"></div><div class="m-gota"></div>
        </div></div>
      </div>
    </div></div></div>
    <div class="m-extra"></div>
    <div class="m-balao"></div>`;
  caixa.append(raiz);
  const q = (s) => raiz.querySelector(s);
  const TAM = parseFloat(getComputedStyle(raiz).getPropertyValue('--tam')) || 1; // tamanho definido no mascote.css
  const salto = q('.m-salto'), vira = q('.m-vira'), boneco = q('.m-boneco'), rosto = q('.m-rosto'), balao = q('.m-balao'), extra = q('.m-extra');

  // lê as variáveis do app.js (enviando, falaAtual, pausadoFala, ouvindo) sem precisar mexer nele
  const G = (nome) => { try { return (0, eval)(nome); } catch { return undefined; } };
  const sorteia = (lista) => lista[Math.floor(Math.random() * lista.length)];
  const agora = () => Date.now();
  const largura = () => Math.max(0, caixa.clientWidth - LARG);

  let x = 40, dir = 1, alvo = null, pausaAte = 0, fugindo = false;
  let temp = null, tempAte = 0, estado = '', hover = false, hoverDesde = 0;
  let ultimaAtividade = agora(), digitandoAte = 0, erroEm = 0, cliques = [], ferramenta = null;
  let oculto = localStorage.getItem('mascoteOculto') === '1';

  // ---------- balão de fala ----------
  let timerBalao = null;
  function diz(texto, ms = 2200) {
    balao.textContent = texto; balao.classList.add('on');
    clearTimeout(timerBalao); timerBalao = setTimeout(() => balao.classList.remove('on'), ms);
  }
  function pula() { salto.classList.remove('pula'); void salto.offsetWidth; salto.classList.add('pula'); }
  function tempo(nome, ms) { temp = nome; tempAte = agora() + ms; avaliar(); }
  function olhar(px, py = 0) { rosto.style.setProperty('--olhar', px + 'px'); rosto.style.setProperty('--olharY', py + 'px'); }

  // ---------- o que a Claudete está fazendo ----------
  function trabalhando() {
    if (G('enviando')) return true;
    if (document.querySelector('#mensagens .pensando')) return true;
    return [...document.querySelectorAll('#mensagens .aviso')].some((a) => /Ainda rodando/.test(a.textContent));
  }
  const falandoVoz = () => !!G('falaAtual') && !G('pausadoFala');

  function calcular() {
    const t = agora();
    if (temp && t < tempAte) return temp;
    temp = null;
    if (hover) return 'bravo';
    if (trabalhando()) return 'trabalhando';
    if (falandoVoz()) return 'falando';
    if (t - ultimaAtividade > DORME_MS) return 'dormindo';
    if (G('ouvindo')) return 'ouvindo';
    if (t < digitandoAte) return 'olhando';
    return 'livre';
  }

  const ICONES = [[/^Bash/, '💻'], [/^Read/, '📖'], [/^(Write|NotebookEdit)/, '✍️'], [/^Edit/, '✏️'], [/^(Grep|Glob)/, '🔍'],
    [/^Web/, '🌐'], [/^(Task|Agent)/, '🤝'], [/^mcp__/, '🔌'], [/^Skill/, '🧩'], [/^TodoWrite/, '📝']];
  function iconeFerramenta() {
    if (!ferramenta) return '<span class="m-gira">⚙️</span>';
    const i = ICONES.find(([r]) => r.test(ferramenta));
    return `<span class="m-pula">${i ? i[1] : '🔨'}</span>`;
  }
  function desenharExtra() {
    extra.innerHTML = {
      trabalhando: iconeFerramenta(),
      dormindo: '<span>z</span><span>Z</span><span>z</span>',
      tonto: '<span>💫</span>',
      feliz: '<span>✨</span>',
      ouvindo: '<span>👂</span>',
    }[estado] || '';
  }

  function avaliar() {
    if (oculto) return;
    const novo = calcular();
    if (novo === estado) return;
    const antes = estado; estado = novo;
    raiz.classList.remove('livre', 'bravo', 'trabalhando', 'feliz', 'tonto', 'dormindo', 'falando', 'ouvindo', 'olhando');
    raiz.classList.add(novo);
    // falas ao trocar de estado
    if (antes === 'dormindo' && novo !== 'bravo') diz(sorteia(['Hã? Acordei! 😳', 'Opa, cochilei… 😅', 'Tô aqui, tô aqui! 👀']));
    if (novo === 'trabalhando' && antes !== 'trabalhando') { ferramenta = null; diz(sorteia(['Deixa comigo! 💪', 'Bora trabalhar! 🔨', 'Já tô fazendo…', 'Hmm, deixa eu ver… 🤔'])); }
    if (novo === 'dormindo') diz('Vou tirar um cochilo… 😴', 2500);
    if (novo === 'ouvindo') diz('Tô ouvindo! 👂', 1800);
    if (novo !== 'livre' && novo !== 'falando' && !(novo === 'bravo' && fugindo)) { alvo = null; fugindo = false; } // sem destino, não pode continuar "fugindo"
    if (novo === 'livre' || novo === 'falando') olhar(0);
    desenharExtra();
  }

  // ---------- passeio ----------
  function escolherProximo() {
    const r = Math.random(), L = largura();
    if (r < 0.58 && L > 60) {
      let a; do { a = Math.random() * L; } while (Math.abs(a - x) < 40 && L > 100);
      alvo = a;
    } else if (r < 0.88) { // para e olha em volta
      pausaAte = agora() + 1500 + Math.random() * 2500;
      olhar(sorteia([-3, 0, 3]), sorteia([0, 0, -1]));
      setTimeout(() => estado === 'livre' && olhar(sorteia([-3, 3, 0])), 900);
    } else { pula(); pausaAte = agora() + 1000; }
  }

  let ultimoQuadro = performance.now();
  function quadro(t) {
    const dt = Math.min(0.05, (t - ultimoQuadro) / 1000); ultimoQuadro = t;
    if (!oculto) {
      const L = largura(); let andou = false;
      if (x > L) x = L;
      if (fugindo && alvo == null) fugindo = false; // trava de segurança: nunca fica "fugindo" sem ter para onde ir
      const podeAndar = !['trabalhando', 'dormindo', 'tonto', 'feliz', 'olhando', 'ouvindo'].includes(estado);
      if (podeAndar && (fugindo || estado === 'livre' || estado === 'falando')) {
        if (alvo == null && !fugindo && agora() > pausaAte) escolherProximo();
        if (alvo != null) {
          const vel = fugindo ? 190 : estado === 'falando' ? 16 : 30;
          const d = alvo - x, passo = vel * dt;
          dir = d >= 0 ? 1 : -1;
          if (Math.abs(d) <= passo) { x = alvo; alvo = null; pausaAte = agora() + 600 + Math.random() * 1800; if (fugindo) { fugindo = false; diz('Ufa… 😮‍💨', 1500); } }
          else { x += Math.sign(d) * passo; andou = true; }
        }
      } else if (estado === 'olhando') { // vira para o meio da caixa, onde você está digitando
        dir = x + LARG / 2 < caixa.clientWidth / 2 ? 1 : -1;
      }
      raiz.classList.toggle('andando', andou);
      raiz.classList.toggle('correndo', andou && fugindo);
      raiz.style.transform = `translateX(${x.toFixed(1)}px)`;
      vira.style.transform = `scale(${dir * TAM}, ${TAM})`;
      // ficou com o mouse em cima muito tempo: sai correndo
      if (hover && !fugindo && estado === 'bravo' && agora() - hoverDesde > 2300 && !trabalhando()) {
        fugindo = true; alvo = x < L / 2 ? L : 0; diz('Me deixa! 💨', 1600);
      }
    }
    requestAnimationFrame(quadro);
  }

  // ---------- piscar ----------
  (function piscar() {
    if (!oculto && !['dormindo', 'feliz', 'tonto'].includes(estado)) {
      raiz.classList.add('pisca'); setTimeout(() => raiz.classList.remove('pisca'), 130);
      if (Math.random() < 0.25) setTimeout(() => { raiz.classList.add('pisca'); setTimeout(() => raiz.classList.remove('pisca'), 120); }, 260);
    }
    setTimeout(piscar, 2500 + Math.random() * 3500);
  })();

  // ---------- reações ao mouse ----------
  boneco.addEventListener('mouseenter', () => {
    const dormia = estado === 'dormindo';
    hover = true; hoverDesde = agora(); atividade();
    if (dormia) diz('Ei! Me acordou! 😠');
    else if (trabalhando()) diz(sorteia(['Shh… tô trabalhando! 😤', 'Agora não, tô ocupado! 😤']));
    else diz(sorteia(['Ei! 😤', 'Hmpf! 😠', 'Tira essa mão daí! 😤', 'Que foi?! 😠', 'Grrr… 😾']));
    avaliar();
  });
  boneco.addEventListener('mouseleave', () => { hover = false; avaliar(); });
  boneco.addEventListener('click', () => {
    atividade(); pula();
    if (estado === 'tonto') { diz(sorteia(['Para… 😵‍💫', 'Tô tonto ainda… 😵', 'Calma! 😵‍💫'])); return; } // não fica tonto pra sempre
    cliques = cliques.filter((c) => agora() - c < 3000); cliques.push(agora());
    if (cliques.length >= 4) { cliques = []; tempo('tonto', 2600); diz('Para! Fiquei tonto… 😵‍💫'); }
    else diz(sorteia(['Ai! 😣', 'Ei! 😠', 'Para de me cutucar! 😤', 'Tô aqui! 👋', 'Oi? 😑']));
  });

  // ---------- atividade (para saber quando dormir) ----------
  function atividade() { ultimaAtividade = agora(); if (estado === 'dormindo') avaliar(); }
  let ultimoMov = 0;
  document.addEventListener('mousemove', () => { if (agora() - ultimoMov > 500) { ultimoMov = agora(); atividade(); } });
  document.addEventListener('keydown', atividade);
  document.querySelector('#entrada')?.addEventListener('input', () => { atividade(); digitandoAte = agora() + 1500; avaliar(); });

  // ---------- avisos do app.js ----------
  window.addEventListener('claudete:ferramenta', (e) => { ferramenta = e.detail?.nome || null; if (estado === 'trabalhando') desenharExtra(); });
  window.addEventListener('claudete:erro', () => {
    erroEm = agora(); atividade();
    tempo('tonto', 3500); diz(sorteia(['Ops… deu erro 😵‍💫', 'Xiii, algo deu errado… 😵', 'Deu ruim… 😵‍💫']), 3000);
  });
  window.addEventListener('claudete:resposta', () => {
    if (agora() - erroEm < 4000) return; // a resposta terminou com erro: continua tonto
    atividade(); tempo('feliz', 3000); pula(); setTimeout(pula, 550);
    diz(sorteia(['Pronto! 🎉', 'Feito! ✨', 'Terminei! 😄', 'Prontinho! 🥳']), 2600);
  });

  // ---------- botão para mostrar/esconder ----------
  const botao = document.createElement('button');
  botao.className = 'chip'; botao.title = 'Mostrar ou esconder o mascote';
  function aplicarOculto() {
    raiz.hidden = oculto; botao.classList.toggle('on', !oculto);
    botao.textContent = oculto ? '🐾 Mascote' : '🐾 Mascote';
    if (!oculto) { estado = ''; avaliar(); }
  }
  botao.onclick = () => {
    oculto = !oculto; localStorage.setItem('mascoteOculto', oculto ? '1' : '0'); aplicarOculto();
    if (!oculto) { pula(); diz('Voltei! 👋'); }
  };
  document.querySelector('header .controles')?.append(botao);
  aplicarOculto();

  setInterval(avaliar, 200);
  requestAnimationFrame(quadro);
  setTimeout(() => !oculto && diz('Oi! 👋', 2000), 800);
})();
