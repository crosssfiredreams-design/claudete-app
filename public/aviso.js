// ---------- 🔔 Aviso quando a resposta termina (usa pref, vol, ouvindo e falarMac do app.js) ----------
// Só avisa se valer a pena: a resposta demorou ou a pessoa está em outra janela.
// Os sons são feitos na hora (Web Audio), sem arquivo: funcionam igual no Mac e no Windows.
window.AVISO = (() => {
  const DEMOROU = 15; // segundos
  // cada nota: [frequência, quando começa, quanto dura]
  const SONS = {
    sino: { onda: 'sine', notas: [[880, 0, 0.9], [1318.5, 0.16, 1.2]] },
    bolhas: { onda: 'sine', sobe: 1.7, notas: [[420, 0, 0.12], [560, 0.13, 0.12], [760, 0.26, 0.16]] },
    suave: { onda: 'triangle', notas: [[523.3, 0, 0.5], [659.3, 0.18, 0.5], [784, 0.36, 0.9]] },
  };
  const som = () => (pref.avisoSom === 'nenhum' || SONS[pref.avisoSom] ? pref.avisoSom : 'sino');
  let ctx = null;
  const ligar = () => { const C = window.AudioContext || window.webkitAudioContext; if (C) ctx ||= new C(); if (ctx && ctx.state !== 'running') return ctx.resume().catch(() => {}); };
  // o navegador só libera som depois de um clique ou tecla: deixa pronto no primeiro
  for (const ev of ['pointerdown', 'keydown']) addEventListener(ev, ligar, { once: true, capture: true });

  async function tocar(qual = som()) {
    const s = SONS[qual]; if (!s) return;
    await ligar(); if (!ctx) return;
    const t0 = ctx.currentTime + 0.03;
    for (const [f, ini, dura] of s.notas) {
      const o = ctx.createOscillator(), g = ctx.createGain(), t = t0 + ini;
      o.type = s.onda; o.frequency.setValueAtTime(f, t);
      if (s.sobe) o.frequency.exponentialRampToValueAtTime(f * s.sobe, t + dura);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.28, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + dura);
      o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dura + 0.05);
    }
  }
  // voz escolhida em ⚙️ (ElevenLabs só se estiver conectado); qualquer problema ou demora = voz do computador, grátis
  const voz = () => motorFala(pref.avisoVoz || 'eleven');
  const podeFalar = () => !ouvindo && !falaAtual; // com o microfone ligado a frase entraria no ditado
  async function dizer(erro) {
    if (!podeFalar()) return;
    const t = erro ? 'Parei, deu um erro.' : 'Terminei!';
    try {
      if (voz() === 'mac') throw 0;
      const url = await Promise.race([pedirEleven(t, voz()), new Promise((_, nao) => setTimeout(nao, 8000))]);
      await ligar();
      const som = await ctx.decodeAudioData(await (await fetch(url)).arrayBuffer());
      if (!podeFalar()) return;
      const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = som; g.gain.value = vol();
      s.connect(g).connect(ctx.destination); s.start();
    } catch { if (podeFalar()) falarMac(t, () => {}); }
  }

  addEventListener('claudete:terminou', (e) => {
    const { segundos = 0, erro, lido } = e.detail || {};
    if (lido) return; // já está lendo a resposta em voz alta
    if (segundos < DEMOROU && !document.hidden && document.hasFocus()) return;
    tocar();
    if (pref.avisoFala) setTimeout(() => dizer(erro), som() === 'nenhum' ? 0 : 1100);
  });
  return { tocar, dizer, get som() { return som(); }, get voz() { return voz(); } };
})();
