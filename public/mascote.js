// ---------- Mascote: bonequinho laranja que anda em cima da caixa de texto e reage ao que acontece ----------
// Estados: livre (passeia), bravo (mouse em cima), trabalhando (Claudete rodando), feliz (terminou),
// tonto (erro / cutucadas demais), dormindo (muito tempo parado), falando (lendo em voz alta),
// ouvindo (microfone ligado), olhando (você digitando).
// Chocolate (barrinha no canto da caixa): querendo → comendo → feliz. Quanto mais come, mais feliz e mais gordo;
// emagrece sozinho em 5 minutos. Bem alimentado (contente), aceita carinho e demora mais para se irritar.
// Segredo: 50 cliques seguidos → vira monstro e quebra a tela (monstro/monstro.js, carregado só perto do clique 50).
// Segurar e puxar: arrastado (na mão) → caindo → amassado (bateu na caixa) → volta ao normal.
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
        <div class="m-corpo"><div class="m-barriga"></div><div class="m-rosto">
          <div class="m-bochecha e"></div><div class="m-bochecha d"></div>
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
  const largura = () => Math.max(0, caixa.clientWidth - LARG - 44); // os 44 são o cantinho do chocolate

  let x = 40, dir = 1, alvo = null, pausaAte = 0, fugindo = false;
  let temp = null, tempAte = 0, estado = '', hover = false, hoverDesde = 0;
  let ultimaAtividade = agora(), digitandoAte = 0, erroEm = 0, cliques = [], ferramenta = null;
  let oculto = localStorage.getItem('mascoteOculto') === '1';

  // ---------- o que ele diz quando está irritado ----------
  // Cada clique ou puxão irrita um pouco mais; sem ninguém mexer, ele se acalma. Calmo = CALMO; irritado = BRAVO.
  const CALMO = {
    mouse: ['Ei! 😤', 'Hmpf! 😠', 'Tira essa mão daí! 😤', 'Que foi?! 😠', 'Grrr… 😾'],
    clique: ['Ai! 😣', 'Ei! 😠', 'Para de me cutucar! 😤', 'Tô aqui! 👋', 'Oi? 😑'],
    puxado: ['Ei, me solta! 😠', 'Me põe no chão! 😨', 'Eu tenho medo de altura! 😱'],
    caiu: ['Ai, minhas costas! 🤕', 'Essa doeu… 😵', 'Virei panqueca! 🥞'],
    foge: ['Me deixa! 💨', 'Fui! 💨'],
    tonto: ['Para! Fiquei tonto… 😵‍💫', 'Tá tudo girando… 😵‍💫'],
  };
  const BRAVO = {
    mouse: ['De novo você?! 😡', 'Sai daqui! 😡', 'Some! 😤'],
    clique: ['Chega! 😡', 'Já deu, né?! 😡', 'Vou te morder! 😾', 'Que saco! 😤'],
    puxado: ['Para de ficar me puxando! 😡', 'ME SOLTA! 😡', 'Eu não sou brinquedo! 😤'],
    caiu: ['Isso vai ter volta! 😡', 'Você me paga! 😤', 'De novo não… 🤕'],
    foge: ['Me esquece! 💨', 'Tchau pra você! 💨'],
    tonto: ['Para com isso! 😵‍💫', 'Vou passar mal… 🤢'],
  };
  // palavrões: vão nas duas versões (o dono pediu)
  Object.assign(BRAVO, {
    mouse: ['Desgraçado! 😡', 'Que porra é essa? 😡', 'Eu te odeio, cara! 😤', 'Vaza daqui, caralho! 😡', 'Lá vem esse merda… 🙄', 'Tira a mão, seu escroto! 😡'],
    clique: ['Vai se foder, seu merda! 🖕', 'Para de me empurrar, porra! 😡', 'Filho da puta! 🤬', 'Vai tomar no cu! 🖕', 'Cutuca a tua mãe! 😡', 'Seu escroto! 🤬',
      'Puta que pariu! 🤬', 'Para, caralho! 😡', 'Vai encher outro, porra! 😤', 'Não tem o que fazer, não, desgraça? 😒', 'Eu te odeio, cara! 😤', 'Vai à merda! 🤬'],
    puxado: ['Para de ficar me puxando, porra! 😡', 'Me solta, desgraçado! 🤬', 'Me larga, filho da puta! 🤬', 'Me põe no chão, caralho! 😱', 'Tá achando que eu sou o quê, porra? 😡', 'Se me soltar, eu te mato! 😨', 'Tira essa mão, seu escroto! 😡', 'Que merda, me larga! 😤'],
    caiu: ['Puta que pariu, minhas costas! 🤕', 'Ai, caralho! 🤕', 'Seu filho da puta… 😵', 'Desgraçado, me quebrou todo! 🤕', 'Vai se foder, isso doeu! 🤬', 'Virei panqueca, seu merda! 🥞', 'Eu te odeio, cara… 🤕'],
    foge: ['Vai se foder, fui! 💨', 'Me deixa, porra! 💨', 'Vai pra puta que pariu! 💨'],
    tonto: ['Para, porra! Tô tonto… 😵‍💫', 'Vou vomitar em você, desgraçado… 🤢', 'Tá tudo girando, caralho… 😵‍💫'],
  });
  // bem alimentado de chocolate
  const FELIZ = {
    mouse: ['Oi, meu amor! 🥰', 'Faz carinho, faz! 😊', 'Você é foda, cara! 😍', 'Tem mais chocolate aí? 👀'],
    clique: ['Hihihi, faz cócegas! 😆', 'Para, seu bobo! 😄', 'Assim eu derreto! 🥰', 'Hoje eu deixo! 😌'],
    puxado: ['Uhuuul! Tô voando! 🤩', 'Me leva pro chocolate! 🍫', 'Cuidado, tô de barriga cheia! 😅'],
    caiu: ['Ai! Mas eu te perdoo… 🥲', 'A barriga amorteceu! 😅', 'Boing! De novo! 😆'],
    foge: ['Já volto, amor! 💨', 'Vou ali fazer a digestão! 💨'],
    tonto: ['Eita, vou devolver o chocolate… 🤢', 'Tá tudo girando… 😵‍💫'],
  };
  // alegria perde 1 a cada 40 s; o peso (0 = magro, 1 = barrigudo) some em 5 min. Guardados para não sumirem ao recarregar.
  const EMAGRECE_MS = 5 * 60 * 1000;
  let doce = null, mimoAte = 0, timerComer = null, foiGordo = false;
  let guloso = { alegria: 0, peso: 0, em: 0 };
  try { const g = JSON.parse(localStorage.getItem('mascoteChocolate')); if (g && [g.alegria, g.peso, g.em].every(Number.isFinite)) guloso = g; } catch {}
  const nivelAlegria = () => Math.max(0, guloso.alegria - Math.max(0, agora() - guloso.em) / 40000);
  const nivelPeso = () => Math.max(0, guloso.peso - Math.max(0, agora() - guloso.em) / EMAGRECE_MS);
  function guardar(alegria, peso) {
    guloso = { alegria: Math.max(0, Math.min(8, alegria)), peso: Math.min(1, peso), em: agora() };
    try { localStorage.setItem('mascoteChocolate', JSON.stringify(guloso)); } catch {}
  }
  const contente = () => nivelAlegria() >= 1.5 && nivelRaiva() < 1.5;

  let raiva = 0, raivaEm = 0, ultimaFala = '';
  const nivelRaiva = () => Math.max(0, raiva - (agora() - raivaEm) / 12000); // perde 1 a cada 12 s
  function irritar(n = 1) {
    if (contente()) return guardar(nivelAlegria() - n, nivelPeso()); // primeiro gasta a paciência que o chocolate deu
    raiva = Math.min(6, nivelRaiva() + n); raivaEm = agora();
  }
  function reclama(tipo, ms) { // nunca repete a frase que acabou de dizer
    const lista = (nivelRaiva() >= 1.5 ? BRAVO : contente() ? FELIZ : CALMO)[tipo].filter((f) => f !== ultimaFala);
    diz(ultimaFala = sorteia(lista), ms);
  }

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
    if (cena) return 'cena';
    if (mao) return 'arrastado';
    if (queda) return 'caindo';
    if (temp && t < tempAte && (!doce || temp === 'comendo' || temp === 'amassado')) return temp;
    temp = null;
    if (doce) return 'querendo';
    if (hover) return contente() ? 'carinho' : 'bravo';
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
      feliz: nivelAlegria() >= 3 ? '<span>💖</span>' : '<span>✨</span>',
      carinho: '<span>💖</span>',
      amassado: '<span>💥</span>',
      assobiando: '<span>♪</span><span>♫</span>',
      ouvindo: '<span>👂</span>',
    }[estado] || '';
  }

  function avaliar() {
    if (oculto) return;
    const peso = nivelPeso();
    const degrau = (Math.ceil(peso * 20) / 20).toFixed(2); // emagrece em degraus de 15 s: mudar sem parar obrigava a tela a redesenhar o tempo todo
    if (raiz.style.getPropertyValue('--peso') !== degrau) raiz.style.setProperty('--peso', degrau);
 raiz.classList.toggle('contente', contente());
    if (peso >= 0.35) foiGordo = true;
    else if (!peso && foiGordo && estado === 'livre') { foiGordo = false; diz(sorteia(['Voltei a ser magrinho! 💪', 'Queimei tudo! Cadê o chocolate? 🍫']), 2800); }
    if (seguidos && !cena && agora() - ultimoClique > 3000) acalmarFuria(); // parou de clicar: a conta do segredo volta do zero
    const novo = calcular();
    if (novo === estado) return;
    const antes = estado; estado = novo;
    raiz.classList.remove('livre', 'bravo', 'trabalhando', 'feliz', 'tonto', 'dormindo', 'falando', 'ouvindo', 'olhando', 'arrastado', 'caindo', 'amassado', 'querendo', 'comendo', 'carinho', 'cena', 'assobiando');
    raiz.classList.add(novo);
    // falas ao trocar de estado
    if (antes === 'dormindo' && !['bravo', 'carinho', 'arrastado', 'querendo', 'comendo'].includes(novo)) diz(sorteia(['Hã? Acordei! 😳', 'Opa, cochilei… 😅', 'Tô aqui, tô aqui! 👀']));
    if (novo === 'trabalhando' && antes !== 'trabalhando') { ferramenta = null; diz(sorteia(['Deixa comigo! 💪', 'Bora trabalhar! 🔨', 'Já tô fazendo…', 'Hmm, deixa eu ver… 🤔'])); }
    if (novo === 'dormindo') diz('Vou tirar um cochilo… 😴', 2500);
    if (novo === 'ouvindo') diz('Tô ouvindo! 👂', 1800);
    if (!['livre', 'falando', 'assobiando'].includes(novo) && !(novo === 'bravo' && fugindo)) { alvo = null; fugindo = false; } // sem destino, não pode continuar "fugindo"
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

  // ---------- segurar, arrastar e soltar ----------
  // y = altura acima da caixa de texto (o "chão" dele). mao = quem segura; queda = velocidade depois de soltar.
  let y = 0, mao = null, queda = null, aperto = null, giro = 0, arrastou = false;
  const lugar = () => caixa.getBoundingClientRect();
  function limites() { // a janela inteira, deixando espaço para o balão em cima
    const r = lugar(); return { esq: -r.left, dir: innerWidth - r.left - LARG, alto: Math.max(0, r.top - 70 * TAM - 36) };
  }
  const entre = (v, a, b) => Math.max(a, Math.min(b, v));
  const GRAVIDADE = 2600;
  function embalo() { // velocidade da mão no último décimo de segundo; parou antes de soltar = sem embalo
    const t = performance.now(), r = mao.rastro.filter((p) => t - p.t < 110), a = r[0], b = r[r.length - 1];
    if (r.length < 2 || t - b.t > 80) return { vx: 0, vy: 0 };
    const dt = Math.max(16, b.t - a.t) / 1000;
    return { vx: entre((b.x - a.x) / dt, -900, 900), vy: entre((a.y - b.y) / dt, -1150, 900) }; // vy negativo = subindo (no máximo uns 250 px a mais)
  }
  boneco.addEventListener('pointerdown', (e) => {
    if (e.button || queda || cena) return;
    e.preventDefault(); // não seleciona o texto da página enquanto puxa
    aperto = { id: e.pointerId, px: e.clientX, py: e.clientY, x, y }; arrastou = false;
    try { boneco.setPointerCapture(e.pointerId); } catch {}
  });
  boneco.addEventListener('pointermove', (e) => {
    if (!aperto || e.pointerId !== aperto.id) return;
    const dx = e.clientX - aperto.px, dy = e.clientY - aperto.py;
    if (!mao) {
      if (Math.hypot(dx, dy) < 6) return; // ainda é só um clique
      mao = { vx: 0, rastro: [], t: performance.now(), falaEm: agora() + 2600 }; arrastou = true; alvo = null; fugindo = false; temp = null;
      irritar(); reclama('puxado'); avaliar();
    }
    const l = limites(), nx = entre(aperto.x + dx, l.esq, l.dir), t = performance.now(), dt = Math.max(8, t - mao.t) / 1000;
    mao.vx = mao.vx * 0.6 + ((nx - x) / dt) * 0.4; mao.t = t;
    if (Math.abs(nx - x) > 1) dir = nx > x ? 1 : -1;
    x = nx; y = entre(aperto.y - dy, 0, l.alto); atividade();
    mao.rastro.push({ x, y, t }); if (mao.rastro.length > 40) mao.rastro.shift();
  });
  function largar(e) {
    if (!aperto || (e && e.pointerId !== aperto.id)) return;
    aperto = null; if (e && e.pointerType !== 'mouse') hover = false;
    if (!mao) return;
    const { vx, vy } = embalo(); // jogado para cima: continua subindo, perde força e só então cai
    mao = null; hover = false; queda = { vx, vy, de: y };
    if (y + (vy < 0 ? vy * vy / (2 * GRAVIDADE) : 0) > 90) diz(sorteia(['AAAAAH! 😱', 'Nãããão! 😱', 'Socorrooo! 😱']), 900);
    avaliar();
  }
  boneco.addEventListener('pointerup', largar);
  boneco.addEventListener('pointercancel', largar);
  boneco.addEventListener('lostpointercapture', largar);
  addEventListener('blur', () => largar());
  boneco.addEventListener('dragstart', (e) => e.preventDefault());

  function cair(dt) {
    const L = largura();
    const teto = limites().alto; queda.vy += GRAVIDADE * dt; y -= queda.vy * dt;
    if (y > teto) { y = teto; queda.vy = Math.max(0, queda.vy); } // bateu no alto da janela
    queda.de = Math.max(queda.de, y); x += queda.vx * dt; queda.vx *= 1 - 1.5 * dt;
    if (x < 0 || x > L) { // fora da caixa de texto não tem chão: vai voltando para cima dela
      queda.vx *= 0.8; x += (entre(x, 0, L) - x) * Math.min(1, 9 * dt);
    }
    if (y > 0) return;
    y = 0; x = entre(x, 0, L);
    const forca = Math.min(1, queda.de / 260); queda = null; pausaAte = agora() + 1500;
    if (forca < 0.04) return avaliar(); // foi só um tiquinho: pousa em pé
    raiz.style.setProperty('--ax', (1.12 + 0.43 * forca).toFixed(2)); raiz.style.setProperty('--ay', (0.75 - 0.57 * forca).toFixed(2)); // mais alto = mais amassado
    irritar(0.6); tempo('amassado', 1500); setTimeout(() => !mao && !queda && reclama('caiu', 2600), 650);
  }

  let ultimoQuadro = performance.now();
  function quadro(t) {
    const dt = Math.min(0.05, (t - ultimoQuadro) / 1000); ultimoQuadro = t;
    if (!oculto) {
      const L = largura(); let andou = false;
      if (queda) cair(dt);
      if (mao && agora() > mao.falaEm) { mao.falaEm = agora() + 2600; irritar(0.5); reclama('puxado'); }
      if (mao && performance.now() - mao.t > 60) mao.vx *= 0.8; // mão parada: para de balançar
      giro += ((mao ? entre(mao.vx / 18, -38, 38) : queda ? entre(queda.vx / 14, -45, 45) : raiz.classList.contains('andando') ? Math.sin(t / 130) * 7 * nivelPeso() : 0) - giro) * Math.min(1, 12 * dt);
      if (!mao && !queda && x > L) x = L;
      if (fugindo && alvo == null) fugindo = false; // trava de segurança: nunca fica "fugindo" sem ter para onde ir
      const podeAndar = !['arrastado', 'caindo', 'amassado', 'cena', 'trabalhando', 'dormindo', 'tonto', 'feliz', 'olhando', 'ouvindo', 'querendo', 'comendo', 'carinho'].includes(estado);
      if (podeAndar && (fugindo || ['livre', 'falando', 'assobiando'].includes(estado))) {
        if (alvo == null && !fugindo && agora() > pausaAte) escolherProximo();
        if (alvo != null) {
          const vel = (fugindo ? 190 : estado === 'falando' ? 16 : estado === 'assobiando' ? 48 : 30) * (1 - 0.45 * nivelPeso()); // gordinho anda devagar
          const d = alvo - x, passo = vel * dt;
          dir = d >= 0 ? 1 : -1;
          if (Math.abs(d) <= passo) { x = alvo; alvo = null; pausaAte = agora() + 600 + Math.random() * 1800; if (fugindo) { fugindo = false; diz('Ufa… 😮‍💨', 1500); } }
          else { x += Math.sign(d) * passo; andou = true; }
        }
      } else if (estado === 'querendo' && doce) { // corre atrás do chocolate que está na sua mão
        const r = lugar(), d = entre(doce.px - r.left - LARG / 2, 0, L) - x;
        if (Math.abs(d) > 4) dir = d > 0 ? 1 : -1;
        if (Math.abs(d) > 12) { x += Math.sign(d) * Math.min(Math.abs(d), 95 * (1 - 0.45 * nivelPeso()) * dt); andou = true; }
        olhar(Math.abs(d) > 12 ? 3 : 0, doce.py < r.top - 45 ? -3 : 0);
      } else if (estado === 'olhando') { // vira para o meio da caixa, onde você está digitando
        dir = x + LARG / 2 < caixa.clientWidth / 2 ? 1 : -1;
      }
      raiz.classList.toggle('andando', andou);
      raiz.classList.toggle('correndo', andou && fugindo);
      raiz.style.transform = `translate(${x.toFixed(1)}px, ${(-y).toFixed(1)}px)`;
      salto.style.setProperty('--giro', giro.toFixed(1) + 'deg');
      if (balao.classList.contains('on')) { // o balão nunca sai da janela
        const meio = lugar().left + x + LARG / 2, m = balao.offsetWidth / 2 + 6;
        raiz.style.setProperty('--desvio', (m * 2 > innerWidth ? innerWidth / 2 - meio : entre(meio, m, innerWidth - m) - meio).toFixed(1) + 'px');
      }
      vira.style.transform = `scale(${dir * TAM}, ${TAM})`;
      // ficou com o mouse em cima muito tempo: sai correndo
      if (hover && !aperto && !fugindo && estado === 'bravo' && agora() - hoverDesde > 2300 && !trabalhando()) {
        fugindo = true; alvo = x < L / 2 ? L : 0; reclama('foge', 1600);
      }
    }
    requestAnimationFrame(quadro);
  }

  // ---------- piscar ----------
  (function piscar() {
    if (!oculto && !['dormindo', 'feliz', 'tonto', 'amassado'].includes(estado)) {
      raiz.classList.add('pisca'); setTimeout(() => raiz.classList.remove('pisca'), 130);
      if (Math.random() < 0.25) setTimeout(() => { raiz.classList.add('pisca'); setTimeout(() => raiz.classList.remove('pisca'), 120); }, 260);
    }
    setTimeout(piscar, 2500 + Math.random() * 3500);
  })();

  // ---------- reações ao mouse ----------
  boneco.addEventListener('pointerenter', () => { // no celular, só enquanto o dedo está nele
    if (mao || queda || doce || estado === 'amassado' || agora() < mimoAte) return; // acabou de ganhar chocolate: não reclama da mão
    const dormia = estado === 'dormindo';
    hover = true; hoverDesde = agora(); atividade();
    if (dormia) diz('Ei! Me acordou! 😠');
    else if (trabalhando()) diz(sorteia(['Shh… tô trabalhando! 😤', 'Agora não, tô ocupado! 😤']));
    else reclama('mouse');
    avaliar();
  });
  boneco.addEventListener('pointerleave', () => { hover = false; avaliar(); });
  boneco.addEventListener('click', () => {
    if (arrastou) { arrastou = false; return; } // soltou depois de arrastar: não é clique
    if (cena || queda || estado === 'amassado') return;
    hoverDesde = agora(); // enquanto está sendo clicado, não foge
    if (contarFuria()) return;
    atividade(); irritar(); pula();
    if (estado === 'tonto') { diz(sorteia(['Para… 😵‍💫', 'Tô tonto ainda… 😵', 'Calma! 😵‍💫'])); return; } // não fica tonto pra sempre
    cliques = cliques.filter((c) => agora() - c < 3000); cliques.push(agora());
    if (cliques.length >= 4) { cliques = []; tempo('tonto', 2600); reclama('tonto', 2600); }
    else reclama('clique');
  });

  // ---------- 👹 segredo dos 50 cliques ----------
  const FURIA = 50, PISTAS = { 30: 'Para… eu tô avisando… 😠', 36: 'Você não faz ideia do que tem aqui dentro… 😡', 42: 'Eu… não tô… conseguindo… segurar… 🥵', 47: 'Você não vai querer ver isso… 👹' };
  let seguidos = 0, ultimoClique = 0, cena = false, monstro = null, som = null;
  function acalmarFuria() { seguidos = 0; raiz.classList.remove('furia'); raiz.style.removeProperty('--furia'); }
  function contarFuria() { // devolve true quando este clique já é do segredo
    if (agora() - ultimoClique > 3000) acalmarFuria();
    ultimoClique = agora(); seguidos++;
    if (seguidos === 25) { // só aqui o 3D e os sons são lidos do disco
      monstro ||= import('/monstro/monstro.js'); monstro.then((m) => m.preparar()).catch(() => { monstro = null; });
    }
    if (seguidos < 30) return false;
    raiz.classList.add('furia'); raiz.style.setProperty('--furia', ((seguidos - 28) / (FURIA - 28)).toFixed(2));
    atividade(); temp = null; cliques = []; avaliar();
    if (PISTAS[seguidos]) diz(PISTAS[seguidos], 2600);
    if (seguidos >= FURIA) virarMonstro();
    return true;
  }
  async function virarMonstro() {
    cena = true; hover = false; fugindo = false; alvo = null; tirarDoce(); balao.classList.remove('on'); avaliar();
    try { som ||= new (window.AudioContext || window.webkitAudioContext)(); som.resume().catch(() => {}); } catch {} // nasce dentro do clique: o navegador só libera som assim
    let deu = false;
    try {
      const m = await (monstro ||= import('/monstro/monstro.js')), r = q('.m-corpo').getBoundingClientRect();
      await m.encenar({ ctx: som, alvo: { x: r.x + r.width / 2, y: r.y + r.height / 2, larg: r.width }, mostrarMascote: (v) => {
        raiz.style.visibility = v ? '' : 'hidden'; if (!v) acalmarFuria(); // quando reaparece, já é o bonzinho de sempre
      } });
      deu = true; m.assobiar(som);
    } catch (e) { console.warn('monstro:', e); monstro = null; } // computador sem 3D: fica só no susto
    raiz.style.visibility = ''; acalmarFuria(); cena = false; raiva = 0; cliques = []; mimoAte = agora() + 5000; atividade();
    if (!deu) { avaliar(); return diz('Ufa… quase! 😮‍💨'); }
    tempo('assobiando', 4600); alvo = x < largura() / 2 ? Math.min(largura(), x + 230) : Math.max(0, x - 230); // sai de fininho
    setTimeout(() => { if (som && !cena) som.suspend().catch(() => {}); }, 6000);
  }

  // ---------- chocolate ----------
  // Arrastar um pedacinho até ele, ou só clicar na barrinha (o pedaço voa até a boca).
  const barra = document.createElement('button');
  barra.id = 'chocolate'; barra.type = 'button'; barra.title = 'Dar chocolate para o mascote (clique ou arraste até ele)'; barra.setAttribute('aria-label', 'Dar chocolate para o mascote');
  barra.innerHTML = '<span class="c-barra">' + '<i></i>'.repeat(6) + '<b></b></span>';
  caixa.append(barra);
  const quadradinhos = [...barra.querySelectorAll('i')];
  let restam = 6, pegando = null;
  function desenharBarra() { quadradinhos.forEach((el, i) => el.classList.toggle('foi', i < 6 - restam)); }
  function tirarPedaco() { // acabou a barrinha: aparece outra
    restam--; desenharBarra();
    if (restam <= 0) setTimeout(() => { restam = 6; desenharBarra(); barra.classList.remove('nova'); void barra.offsetWidth; barra.classList.add('nova'); }, 700);
  }
  const boca = () => { const r = lugar(); return { px: r.left + x + LARG / 2, py: r.top - y - 33 * TAM }; };
  const livreParaComer = () => !mao && !queda && estado !== 'amassado';
  function criarDoce(px, py) {
    const el = document.createElement('div'); el.className = 'pedacoChocolate'; document.body.append(el);
    doce = { el }; moverDoce(px, py); hover = false; fugindo = false; alvo = null; atividade();
    diz(sorteia(nivelRaiva() >= 1.5 ? ['Isso é… chocolate? 😒', 'Não vai me comprar com… é ao leite? 👀', 'Tô puto, mas tô com fome… 😤']
      : nivelPeso() > 0.8 ? ['Só mais unzinho… 🤤', 'Eu não devia… mas dá aqui! 🤤'] : ['Chocolate! 🤤', 'Dá, dá, dá! 😍', 'É pra mim?! 🥹']), 2400);
    avaliar();
  }
  function moverDoce(px, py) {
    doce.px = px; doce.py = py; doce.el.style.transform = `translate(${px}px, ${py}px)`;
    const b = boca(); doce.perto = Math.hypot(px - b.px, py - b.py) < 46; raiz.classList.toggle('bocao', doce.perto);
  }
  function tirarDoce() { doce?.el.remove(); doce = null; raiz.classList.remove('bocao'); olhar(0); }
  function voar(destino, ms, fim) { // leva o pedaço até a boca ou de volta para a barrinha
    const d = doce, de = { px: d.px, py: d.py }, ini = performance.now();
    (function passo() {
      if (doce !== d) return;
      const k = Math.min(1, (performance.now() - ini) / ms), a = destino();
      moverDoce(de.px + (a.px - de.px) * k, de.py + (a.py - de.py) * k - Math.sin(Math.PI * k) * 40);
      if (k < 1) requestAnimationFrame(passo); else fim();
    })();
  }
  const naBarra = () => { const r = barra.getBoundingClientRect(); return { px: r.left + r.width / 2, py: r.top + 10 }; };
  const devolver = () => voar(naBarra, 260, () => { tirarDoce(); avaliar(); });
  function comer() {
    tirarDoce(); tirarPedaco(); atividade();
    const estavaBravo = nivelRaiva() >= 1.5, antes = nivelPeso();
    raiva = Math.max(0, nivelRaiva() - 2); raivaEm = agora();
    guardar(nivelAlegria() + 1, antes + 0.13);
    const depois = nivelPeso();
    hover = false; cliques = []; mimoAte = agora() + 3500;
    diz(sorteia(['Nhac! 😋', 'Nham nham… 😋', 'Croc croc… 😋']), 1000);
    tempo('comendo', 1300); clearTimeout(timerComer);
    timerComer = setTimeout(() => {
      if (mao || queda || doce || temp !== 'comendo') return;
      const a = nivelAlegria();
      tempo('feliz', 1400 + a * 300); pula(); if (a >= 3 && depois < 0.8) setTimeout(pula, 550);
      diz(sorteia(
        nivelRaiva() >= 1.5 ? ['Ainda tô puto. Dá outro. 😤', 'Hmpf… tá bom, mas quero mais! 😒']
          : estavaBravo ? ['Tá bom, porra, te perdoo! 😌', 'Assim não dá pra ficar bravo… 🥹']
          : depois > 0.95 ? ['Vou explodir, caralho! 🫃', 'Não cabe mais nada… tá, só mais um! 🤤', 'Buuurp! Foi mal… 😳']
          : antes < 0.5 && depois >= 0.5 ? ['Eita, olha a minha barriga! 😳', 'Segunda eu começo a dieta! 😅']
          : a >= 4 ? ['EU TE AMO, CARA! 😍', 'Melhor dia da minha vida! 🤩', 'Puta que pariu, que delícia! 😍', 'Casa comigo? 💍']
          : ['Que delícia! 😋', 'Quero mais! 🤤', 'Você é gente boa! 😊', 'Hmmm, ao leite! 😍']), 2600);
    }, 1000);
  }
  barra.addEventListener('pointerdown', (e) => {
    if (e.button || doce || pegando || restam <= 0) return;
    e.preventDefault(); pegando = { id: e.pointerId, px: e.clientX, py: e.clientY };
    try { barra.setPointerCapture(e.pointerId); } catch {}
  });
  barra.addEventListener('pointermove', (e) => {
    if (!pegando || e.pointerId !== pegando.id) return;
    if (!pegando.puxou) {
      if (Math.hypot(e.clientX - pegando.px, e.clientY - pegando.py) < 6) return; // ainda é só um clique
      pegando.puxou = true; criarDoce(e.clientX, e.clientY);
    }
    if (doce) moverDoce(e.clientX, e.clientY);
    atividade();
  });
  let puxouAgora = false; // o clique que o navegador manda depois de arrastar não conta
  function soltarDoce(e) {
    if (!pegando || (e && e.pointerId !== pegando.id)) return;
    const puxou = pegando.puxou; pegando = null;
    if (!puxou || !doce) return;
    puxouAgora = true; setTimeout(() => { puxouAgora = false; }, 50);
    moverDoce(doce.px, doce.py); // ele pode ter andado desde o último movimento da mão
    if (e?.type === 'pointerup' && doce.perto && livreParaComer()) comer(); else devolver();
  }
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) barra.addEventListener(n, soltarDoce);
  addEventListener('blur', () => soltarDoce());
  barra.addEventListener('click', () => {
    if (cena || puxouAgora || doce || restam <= 0 || !livreParaComer()) return;
    const n = naBarra(); criarDoce(n.px, n.py);
    voar(boca, 480, () => livreParaComer() ? comer() : devolver());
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
    if (oculto) tirarDoce();
    raiz.hidden = barra.hidden = oculto; botao.classList.toggle('on', !oculto);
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
