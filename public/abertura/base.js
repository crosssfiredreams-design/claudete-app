// Base das aberturas da Claudete: tela (canvas), mascote desenhado em blocos, pontos do mascote, efeitos e relógio.
// Cada abertura define DUR (segundos) e quadro(t). Normal: roda em tempo real. Com ?gravar: quem grava chama quadro(t).
const AB = (() => {
  const cv = document.createElement('canvas');
  document.body.append(cv);
  const ctx = cv.getContext('2d');
  let W = 0, H = 0, DPR = 1;
  const TRANSP = /[?&]transparente/.test(location.search); // por cima da área de trabalho, sem fundo
  // só pra gravar a versão do Windows: as luzes grandes (halo e brilho) não são desenhadas, viram números (lá o Windows desenha)
  const SEMLUZ = /[?&]semluz/.test(location.search), LUZES = [];
  if (SEMLUZ) window.LUZES = LUZES;
  function medir() {
    DPR = Math.min(2, window.devicePixelRatio || 1);
    W = innerWidth; H = innerHeight;
    cv.width = W * DPR; cv.height = H * DPR; cv.style.width = W + 'px'; cv.style.height = H + 'px';
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }
  medir(); addEventListener('resize', medir);

  // ---- matemática ----
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const fase = (t, a, b) => clamp((t - a) / (b - a)); // 0→1 entre a e b
  const ease = {
    inOut: (x) => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    out: (x) => 1 - Math.pow(1 - x, 3),
    in: (x) => x * x * x,
    outBack: (x) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
    outElastic: (x) => (x === 0 || x === 1 ? x : Math.pow(2, -10 * x) * Math.sin((x * 10 - .75) * (2 * Math.PI) / 3) + 1),
    outExpo: (x) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  };
  function rng(seed = 7) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  // ---- mascote (medidas iguais às do mascote.css: 82 x 70 unidades) ----
  const COR = { corpo1: '#f0904f', corpo2: '#e47d3a', orelha: '#e8823e', escuro: '#c96a2c', perna: '#e07836', olho: '#1b1a19', laranja: '#d97757' };
  const PARTES = [ // [x, y, w, h, cor]  (y medido de cima)
    [0, 21, 7, 16, COR.orelha], [75, 21, 7, 16, COR.escuro],
    [14, 51, 7, 19, COR.perna], [27, 51, 8, 19, COR.perna], [48, 51, 7, 19, COR.perna], [61, 51, 8, 19, COR.escuro],
    [7, 5, 68, 48, 'corpo'],
  ];
  // desenha o mascote com o canto de cima/esquerda em (x, y) e escala s. o = { pisca 0..1, olhar dx, feliz, pernas[4] dy, brilho 0..1, alfa }
  function mascote(x, y, s, o = {}) {
    ctx.save();
    ctx.globalAlpha *= o.alfa ?? 1;
    ctx.translate(x, y); ctx.scale(s, s);
    const pernas = o.pernas || [0, 0, 0, 0];
    // sombra
    if (o.sombra !== false) {
      const g = ctx.createRadialGradient(41, 72, 2, 41, 72, 38);
      g.addColorStop(0, 'rgba(0,0,0,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 64, 82, 14);
    }
    let pi = 0;
    for (const [px, py, pw, ph, cor] of PARTES) {
      if (cor === 'corpo') {
        const g = ctx.createLinearGradient(0, py, 0, py + ph);
        g.addColorStop(0, COR.corpo1); g.addColorStop(1, COR.corpo2);
        ctx.fillStyle = g; ctx.fillRect(px, py, pw, ph);
        ctx.fillStyle = 'rgba(0,0,0,.13)'; ctx.fillRect(px + pw - 6, py, 6, ph);        // lado escuro
        ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.fillRect(px, py, pw, 3);              // luz em cima
        ctx.fillStyle = 'rgba(0,0,0,.08)'; ctx.fillRect(px, py + ph - 3, pw, 3);
      } else {
        const dy = py >= 50 ? pernas[pi++] || 0 : (o.orelhas || 0);
        ctx.fillStyle = cor; ctx.fillRect(px, py + dy, pw, ph - (py >= 50 ? dy : 0));
        ctx.fillStyle = 'rgba(0,0,0,.14)'; ctx.fillRect(px + pw - 2, py + dy, 2, ph - (py >= 50 ? dy : 0));
      }
    }
    // brilho que passa (faixa de luz)
    if (o.reflexo != null) {
      ctx.save(); ctx.beginPath(); ctx.rect(7, 5, 68, 48); ctx.clip();
      const rx = -30 + o.reflexo * 140;
      const g = ctx.createLinearGradient(rx - 14, 0, rx + 14, 0);
      g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.transform(1, 0, -.4, 1, 0, 0); ctx.fillRect(rx - 14, 0, 28 + 30, 70);
      ctx.restore();
    }
    // rosto
    const ox = 7 + (o.olhar || 0), oy = 5 + (o.olharY || 0);
    ctx.fillStyle = COR.olho;
    const pisca = clamp(o.pisca || 0);
    if (o.feliz) {
      ctx.strokeStyle = COR.olho; ctx.lineWidth = 3; ctx.lineCap = 'square';
      for (const ex of [6, 47]) { ctx.beginPath(); ctx.moveTo(ox + ex, oy + 24); ctx.lineTo(ox + ex + 4, oy + 18); ctx.lineTo(ox + ex + 8, oy + 24); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(ox + 23, oy + 30); ctx.lineTo(ox + 41, oy + 30); ctx.arc(ox + 32, oy + 30, 9, 0, Math.PI); ctx.fill();
    } else {
      const h = lerp(8, 1.5, pisca);
      ctx.fillRect(ox + 6, oy + 16 + (8 - h) / 2, 8, h);
      ctx.fillRect(ox + 47, oy + 16 + (8 - h) / 2, 8, h);
      ctx.fillRect(ox + 24, oy + 32, 16, 4);
    }
    if (o.brilho) { // contorno brilhante
      ctx.globalCompositeOperation = 'lighter';
      ctx.globalAlpha = clamp(o.brilho) * .8;
      ctx.shadowColor = '#ffb37a'; ctx.shadowBlur = 30;
      ctx.fillStyle = 'rgba(255,160,90,.35)'; ctx.fillRect(7, 5, 68, 48);
    }
    ctx.restore();
  }
  // pontos (células) que formam o mascote, em unidades: [{x, y, cor, olho}]
  function pontos(passo = 2) {
    const out = [];
    for (let y = 0; y < 70; y += passo) for (let x = 0; x < 82; x += passo) {
      const cx = x + passo / 2, cy = y + passo / 2;
      const parte = PARTES.find(([px, py, pw, ph]) => cx >= px && cx < px + pw && cy >= py && cy < py + ph);
      if (!parte) continue;
      let cor = parte[4] === 'corpo' ? (cx > 69 ? COR.corpo2 : cy < 9 ? '#f6a36a' : COR.corpo1) : parte[4];
      const ex = cx - 7, ey = cy - 5;
      const olho = ((ex >= 6 && ex < 14) || (ex >= 47 && ex < 55)) && ey >= 16 && ey < 24;
      const boca = ex >= 24 && ex < 40 && ey >= 32 && ey < 36;
      if (olho || boca) cor = COR.olho;
      out.push({ x, y, cor, olho: olho || boca });
    }
    return out;
  }
  // cor do mascote num ponto (em unidades), ou null se ali é vazio
  function corEm(cx, cy) {
    const parte = PARTES.find(([px, py, pw, ph]) => cx >= px && cx < px + pw && cy >= py && cy < py + ph);
    if (!parte) return null;
    const ex = cx - 7, ey = cy - 5;
    if ((((ex >= 6 && ex < 14) || (ex >= 47 && ex < 55)) && ey >= 16 && ey < 24) || (ex >= 24 && ex < 40 && ey >= 32 && ey < 36)) return COR.olho;
    return parte[4] === 'corpo' ? (cx > 69 ? COR.corpo2 : cy < 9 ? '#f6a36a' : COR.corpo1) : parte[4];
  }
  // só o contorno cheio do mascote, numa cor (pra brilhos e glitch)
  function silhueta(x, y, s, cor) {
    ctx.fillStyle = cor;
    for (const [px, py, pw, ph] of PARTES) ctx.fillRect(x + px * s, y + py * s, pw * s, ph * s);
  }
  // texto do nome
  function titulo(txt, x, y, tam, o = {}) {
    if (!((o.alfa ?? 1) > .01)) return;
    ctx.save();
    ctx.globalAlpha *= o.alfa ?? 1;
    ctx.font = `${o.peso || 500} ${tam}px "New York", "Iowan Old Style", Georgia, serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    if (TRANSP) { ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.7)'; ctx.shadowBlur = tam * .25; ctx.shadowOffsetY = tam * .03; ctx.fillStyle = 'rgba(30,22,16,.9)'; ctx.fillText(txt, x, y); ctx.restore(); }
    if (o.brilho) { ctx.shadowColor = o.corBrilho || 'rgba(255,140,80,.9)'; ctx.shadowBlur = o.brilho; }
    ctx.fillStyle = o.cor || '#f4ede4';
    ctx.fillText(txt, x, y);
    ctx.restore();
  }
  function subtitulo(txt, x, y, tam, alfa) {
    if (!(alfa > .01)) return;   // invisível: não desenha nada (no Safari a sombra aparecia mesmo com alfa 0)
    ctx.save(); ctx.globalAlpha *= alfa;
    ctx.font = `400 ${tam}px -apple-system, "SF Pro Text", "Helvetica Neue", sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#b9b2a8';
    if (TRANSP) { ctx.fillStyle = '#f4ede4'; ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = tam * .6; }
    if (ctx.letterSpacing !== undefined) ctx.letterSpacing = `${tam * .25}px`;
    ctx.fillText(txt.toUpperCase(), x, y); ctx.restore();
  }
  function fundo(c1 = '#16130f', c2 = '#070605') {
    if (TRANSP) { ctx.clearRect(0, 0, W, H); return; }
    const g = ctx.createRadialGradient(W / 2, H * .45, 0, W / 2, H * .45, Math.max(W, H) * .75);
    g.addColorStop(0, c1); g.addColorStop(1, c2);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  function vinheta(forca = .55) {
    if (TRANSP) return;
    const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * .35, W / 2, H / 2, Math.max(W, H) * .78);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${forca})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  function brilho(x, y, r, cor, alfa = 1) {
    if (SEMLUZ && r > H * .25) { LUZES.push({ tipo: 'brilho', x: x / W, y: y / H, rx: r / H, ry: r / H, a: alfa }); return; }
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= alfa;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, cor); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore();
  }
  // granulado de filme (fixo por quadro)
  let grao = null;
  function granulado(alfa = .05, t = 0) {
    if (TRANSP) return;
    if (!grao) { grao = document.createElement('canvas'); grao.width = grao.height = 256; const g = grao.getContext('2d'); const d = g.createImageData(256, 256); const r = rng(3); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }
    ctx.save(); ctx.globalAlpha = alfa; ctx.globalCompositeOperation = 'overlay';
    const ox = (t * 977) % 256, oy = (t * 613) % 256;
    ctx.translate(-ox, -oy); ctx.fillStyle = ctx.createPattern(grao, 'repeat'); ctx.fillRect(0, 0, W + 256, H + 256); ctx.restore();
  }
  // fim: escurece tudo nos últimos segundos (no app vira transparente)
  function saida(t, DUR, dur = .55) {
    const a = fase(t, DUR - dur, DUR);
    if (a <= 0) return;
    if (TRANSP) { ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.fillStyle = `rgba(0,0,0,${ease.inOut(a)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); return; }
    ctx.fillStyle = `rgba(8,7,6,${ease.inOut(a)})`; ctx.fillRect(0, 0, W, H);
  }

  // sombra suave por trás (só no modo transparente, pra ler em cima de qualquer papel de parede)
  function halo(x, y, rx, ry, alfa = .4) {
    if (!TRANSP || alfa <= 0) return;
    if (SEMLUZ) { LUZES.push({ tipo: 'halo', x: x / W, y: y / H, rx: rx / H, ry: ry / H, a: alfa }); return; }
    ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / rx);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx);
    g.addColorStop(0, `rgba(10,8,6,${alfa})`); g.addColorStop(.5, `rgba(10,8,6,${alfa * .6})`); g.addColorStop(1, 'rgba(10,8,6,0)');
    ctx.fillStyle = g; ctx.fillRect(-rx, -rx, rx * 2, rx * 2); ctx.restore();
  }

  // ---- sons (feitos na hora, sem arquivo): cada abertura chama som(tipo, segundo, {f, vol, dur}) ----
  const SONS = [];
  function som(tipo, t, o = {}) { SONS.push({ tipo, t, f: 440, vol: .2, dur: .6, ...o }); }
  function eco(ac) { // sala pequena: deixa as bolhas macias
    const n = ac.sampleRate * 1.4, b = ac.createBuffer(2, n, ac.sampleRate), r = rng(9);
    for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (r() * 2 - 1) * Math.pow(1 - i / n, 3.2); }
    const cv = ac.createConvolver(); cv.buffer = b; return cv;
  }
  function tocar(ac, saidaSeca, saidaEco, ev) {
    const w = ev.t, g = ac.createGain(); g.connect(saidaSeca); g.connect(saidaEco);
    const osc = (tipo, f) => { const o = ac.createOscillator(); o.type = tipo; o.frequency.setValueAtTime(f, w); return o; };
    if (ev.tipo === 'bolha') {            // "blup": tom sobe rapidinho e some
      const o = osc('sine', ev.f * .6); o.frequency.exponentialRampToValueAtTime(ev.f * 1.5, w + .07);
      g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(ev.vol, w + .006); g.gain.exponentialRampToValueAtTime(.0005, w + .17);
      o.connect(g); o.start(w); o.stop(w + .2);
    } else if (ev.tipo === 'sino') {      // brilho suave (3 harmônicos)
      g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(ev.vol, w + .008); g.gain.exponentialRampToValueAtTime(.0005, w + ev.dur);
      [[1, 1], [2, .35], [3.01, .12]].forEach(([m, v]) => { const o = osc('sine', ev.f * m), gg = ac.createGain(); gg.gain.value = v; o.connect(gg).connect(g); o.start(w); o.stop(w + ev.dur + .05); });
    } else if (ev.tipo === 'grave') {     // estouro abafado
      const o = osc('sine', 90); o.frequency.exponentialRampToValueAtTime(38, w + .7);
      g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(ev.vol, w + .01); g.gain.exponentialRampToValueAtTime(.0005, w + 1.1);
      o.connect(g); o.start(w); o.stop(w + 1.2);
    } else if (ev.tipo === 'sopro') {     // vento subindo (ruído filtrado)
      const n = ac.sampleRate * ev.dur, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0), r = rng(4);
      for (let i = 0; i < n; i++) d[i] = r() * 2 - 1;
      const src = ac.createBufferSource(); src.buffer = b;
      const fl = ac.createBiquadFilter(); fl.type = 'bandpass'; fl.Q.value = 1.2;
      fl.frequency.setValueAtTime(ev.de || 250, w); fl.frequency.exponentialRampToValueAtTime(ev.ate || 2400, w + ev.dur);
      g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(ev.vol, w + ev.dur * .92); g.gain.linearRampToValueAtTime(0, w + ev.dur);
      src.connect(fl).connect(g); src.start(w);
    }
  }
  async function renderSom(DUR) {
    if (!SONS.length || typeof OfflineAudioContext === 'undefined') return null;
    const ac = new OfflineAudioContext(2, Math.ceil(44100 * (DUR + 1.2)), 44100);
    const mestre = ac.createGain(); mestre.gain.value = .9; mestre.connect(ac.destination);
    const ev = eco(ac), molhado = ac.createGain(); molhado.gain.value = .22; ev.connect(molhado).connect(mestre);
    for (const e of SONS) tocar(ac, mestre, ev, e);
    return ac.startRendering();
  }
  function wav(buf) { // AudioBuffer → arquivo .wav
    const n = buf.length, c = buf.numberOfChannels, dv = new DataView(new ArrayBuffer(44 + n * c * 2));
    const str = (o, s) => [...s].forEach((ch, i) => dv.setUint8(o + i, ch.charCodeAt(0)));
    str(0, 'RIFF'); dv.setUint32(4, 36 + n * c * 2, true); str(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, c, true);
    dv.setUint32(24, buf.sampleRate, true); dv.setUint32(28, buf.sampleRate * c * 2, true); dv.setUint16(32, c * 2, true); dv.setUint16(34, 16, true); str(36, 'data'); dv.setUint32(40, n * c * 2, true);
    const ch = [...Array(c)].map((_, i) => buf.getChannelData(i));
    let o = 44; for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) { dv.setInt16(o, clamp(ch[k][i], -1, 1) * 32767, true); o += 2; }
    return dv.buffer;
  }

  // ---- relógio: tempo real, ou controlado por quem grava ----
  const Q = location.search;
  const gravando = /[?&]gravar/.test(Q), umaVez = /[?&]umavez/.test(Q), mudo = /[?&]mudo/.test(Q);
  function avisarFim() { try { window.webkit?.messageHandlers?.abertura?.postMessage('fim'); } catch {} window.parent?.postMessage?.('abertura-fim', '*'); }
  function rodar(quadro, DUR) {
    window.quadro = quadro; window.DUR = DUR;
    window.somWav = async () => { const b = await renderSom(DUR); if (!b) return null; const u8 = new Uint8Array(wav(b)); let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode(...u8.subarray(i, i + 32768)); return btoa(s); };
    if (gravando) return;
    quadro(0);
    let audio = null;
    const comecar = () => {
      let t0 = performance.now();
      if (audio) audio.play().catch(() => {});
      (function loop(agora) {
        let t = (agora - t0) / 1000;
        if (t > DUR + .8) {
          if (umaVez) { avisarFim(); return; }
          t0 = agora; t = 0; if (audio) { audio.currentTime = 0; audio.play().catch(() => {}); } // repete pra ver de novo
        }
        quadro(Math.min(t, DUR));
        requestAnimationFrame(loop);
      })(t0);
    };
    if (mudo) return comecar();
    renderSom(DUR).then((b) => {
      if (b) { audio = new Audio(URL.createObjectURL(new Blob([wav(b)], { type: 'audio/wav' }))); audio.preload = 'auto'; }
      comecar();
    }, comecar);
  }
  return { ctx, transparente: TRANSP, get W() { return W; }, get H() { return H; }, clamp, lerp, fase, ease, rng, COR, mascote, pontos, corEm, silhueta, halo, som, titulo, subtitulo, fundo, vinheta, brilho, granulado, saida, rodar };
})();
