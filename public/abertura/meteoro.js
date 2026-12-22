// 5) METEORO — o mascote cai do céu pegando fogo, bate no chão (tremor, poeira, rachaduras), se sacode e pula. O nome desaba.
(() => {
  const { ctx, clamp, lerp, fase, ease, rng, mascote, silhueta, titulo, subtitulo, vinheta, brilho, granulado, saida } = AB;
  const DUR = 6.5;
  const r = rng(41);
  const ESTRELAS = Array.from({ length: 320 }, () => ({ x: r(), y: r() * .75, b: r(), f: r() * 6 }));
  const DETRITOS = Array.from({ length: 90 }, () => ({ vx: (r() - .5) * 900, vy: 300 + r() * 700, tam: 3 + r() * 9, giro: (r() - .5) * 20, cor: ['#3a2a20', '#5a3a26', '#8a4a26', '#ff8a3a'][(r() * 4) | 0] }));
  const NUVENS = Array.from({ length: 34 }, () => ({ a: r() * Math.PI, v: 120 + r() * 380, tam: 60 + r() * 120, sobe: 20 + r() * 90 }));
  const RACHAS = Array.from({ length: 11 }, (_, i) => { const a = i / 11 * Math.PI * 2 + r() * .3; const pts = []; let d = 0, aa = a; for (let k = 0; k < 7; k++) { d += 30 + r() * 45; aa += (r() - .5) * .5; pts.push([Math.cos(aa) * d, Math.sin(aa) * d]); } return pts; });
  const FAISCAS = Array.from({ length: 160 }, () => ({ k: r(), dx: (r() - .5), dy: (r() - .5), v: 60 + r() * 200 }));
  const T_IMPACTO = 2.35;

  function quadro(t) {
    const W = AB.W, H = AB.H, cx = W / 2, S = Math.min(W, H) / 900;
    const chao = H * .72;
    const s = 3 * S;
    // tremor
    const tremor = Math.max(0, 1 - (t - T_IMPACTO) / .7) * (t > T_IMPACTO ? 1 : 0) * 22 * S + (t > 4.9 && t < 5.2 ? (1 - fase(t, 4.9, 5.2)) * 10 * S : 0);
    ctx.save();
    if (tremor > 0) ctx.translate(Math.sin(t * 97) * tremor, Math.cos(t * 83) * tremor);

    // céu
    const g = ctx.createLinearGradient(0, 0, 0, chao);
    g.addColorStop(0, '#05060d'); g.addColorStop(1, '#1a1220'); ctx.fillStyle = g; ctx.fillRect(-50, -50, W + 100, chao + 50);
    for (const e of ESTRELAS) { ctx.fillStyle = `rgba(255,245,235,${(.2 + .6 * e.b) * (.6 + .4 * Math.sin(t * 2.5 + e.f))})`; ctx.fillRect(e.x * W, e.y * H, 1.2 * S + e.b * 1.2, 1.2 * S + e.b * 1.2); }
    // morros ao longe
    ctx.fillStyle = '#100c10'; ctx.beginPath(); ctx.moveTo(-50, chao);
    for (let x = -50; x <= W + 50; x += 20) ctx.lineTo(x, chao - 40 * S - Math.sin(x * .004) * 30 * S - Math.sin(x * .011 + 2) * 14 * S);
    ctx.lineTo(W + 50, chao); ctx.fill();
    // chão
    const gc = ctx.createLinearGradient(0, chao, 0, H); gc.addColorStop(0, '#1d1512'); gc.addColorStop(1, '#0a0807'); ctx.fillStyle = gc; ctx.fillRect(-50, chao, W + 100, H - chao + 50);

    // trajetória do meteoro
    const voo = ease.in(fase(t, .15, T_IMPACTO));
    const pos = (q) => [lerp(W * 1.15, cx, q), lerp(-H * .25, chao - 35 * s, q)];
    const [px, py] = pos(voo);
    const aproxima = fase(t, .15, T_IMPACTO);
    // luz no chão chegando
    if (t < T_IMPACTO + 2) brilho(cx, chao, (200 + aproxima * 500) * S, 'rgba(255,120,50,.6)', aproxima * aproxima * (1 - fase(t, T_IMPACTO, T_IMPACTO + 2)));

    if (t < T_IMPACTO) {
      // rastro de fogo
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (let k = 60; k >= 0; k--) {
        const q = ease.in(fase(t - k * .014, .15, T_IMPACTO));
        if (q <= 0) continue;
        const [x, y] = pos(q); const f = k / 60;
        const tam = (1 - f) * (40 + 90 * aproxima) * S;
        const cor = f < .1 ? 'rgba(255,250,235,.9)' : f < .3 ? 'rgba(255,210,120,.6)' : f < .6 ? 'rgba(255,120,50,.45)' : 'rgba(170,60,30,.3)';
        brilho(x + Math.sin(k * 2.3 + t * 20) * 6 * S, y + Math.cos(k * 1.7 + t * 18) * 6 * S, tam, cor, 1 - f * .7);
      }
      // faíscas soltando
      for (const f of FAISCAS) {
        const idade = (t * 1.6 + f.k) % 1, q = ease.in(fase(t - idade * .6, .15, T_IMPACTO));
        if (q <= 0) continue;
        const [x, y] = pos(q);
        ctx.fillStyle = `rgba(255,${180 + f.k * 70 | 0},120,${(1 - idade)})`;
        ctx.fillRect(x + f.dx * f.v * idade * S, y + f.dy * f.v * idade * S + idade * idade * 80 * S, 2.5 * S, 2.5 * S);
      }
      ctx.restore();
      // o mascote em chamas, girando
      const esc = lerp(.35, 1, aproxima * aproxima);
      ctx.save(); ctx.translate(px, py); ctx.rotate(t * 7); ctx.scale(esc, esc); ctx.translate(-41 * s, -35 * s);
      mascote(0, 0, s, { pisca: 1, sombra: false, brilho: 1 });
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .45; silhueta(0, 0, s, '#ff9a40');
      ctx.restore();
      brilho(px, py, 170 * esc * S, 'rgba(255,230,190,.8)', .9);
    } else {
      const dt = t - T_IMPACTO;
      // rachaduras brilhando
      ctx.save(); ctx.lineCap = 'round';
      const cresce = ease.out(fase(dt, 0, .35)), esfria = fase(dt, .3, 3.2);
      for (const pts of RACHAS) {
        ctx.strokeStyle = `rgba(255,${lerp(170, 60, esfria) | 0},60,${lerp(.95, .25, esfria)})`; ctx.lineWidth = lerp(4, 1.5, esfria) * S;
        ctx.shadowColor = 'rgba(255,120,40,.9)'; ctx.shadowBlur = 14 * (1 - esfria);
        ctx.beginPath(); ctx.moveTo(cx, chao + 6 * S);
        const n = Math.ceil(pts.length * cresce);
        for (let k = 0; k < n; k++) ctx.lineTo(cx + pts[k][0] * 1.6 * S, chao + 6 * S + pts[k][1] * .28 * S);
        ctx.stroke();
      }
      ctx.restore();
      brilho(cx, chao + 4 * S, 220 * S, 'rgba(255,110,40,.7)', 1 - esfria * .8);
      // onda de choque no chão
      const o = fase(dt, 0, .9);
      if (o < 1) { ctx.strokeStyle = `rgba(255,190,130,${(1 - o) * .9})`; ctx.lineWidth = (10 * (1 - o) + 1) * S; ctx.beginPath(); ctx.ellipse(cx, chao + 4 * S, ease.out(o) * 1100 * S, ease.out(o) * 120 * S, 0, 0, 7); ctx.stroke(); }

      // mascote no buraco → acorda → sacode → pula
      const acorda = fase(t, 3.75, 3.95);
      const sacode = t > 4.0 && t < 4.45 ? Math.sin((t - 4.0) * 55) * (1 - fase(t, 4.0, 4.45)) : 0;
      const pulo = fase(t, 4.5, 5.0), alto = Math.sin(pulo * Math.PI) * 110 * S;
      const amassa = t > 5.0 && t < 5.2 ? Math.sin(fase(t, 5.0, 5.2) * Math.PI) * .14 : (t > 4.42 && t < 4.52 ? Math.sin(fase(t, 4.42, 4.52) * Math.PI) * .1 : 0);
      ctx.save(); ctx.translate(cx, chao - alto); ctx.rotate(sacode * .09); ctx.scale(1 + amassa, 1 - amassa); ctx.translate(-41 * s, -70 * s);
      mascote(0, 0, s, { pisca: 1 - acorda, olhar: sacode * 3, pernas: pulo > 0 && pulo < 1 ? [-4, -2, -4, -2] : undefined, reflexo: fase(t, 5.2, 5.8), sombra: alto < 2 });
      const sujo = 1 - fase(t, 4.0, 4.4);   // fuligem que sai quando sacode
      if (sujo > 0) { ctx.globalAlpha = .55 * sujo; silhueta(0, 0, s, '#2a1c14'); }
      ctx.restore();
      // poeira saindo do sacode
      if (t > 4.0 && t < 4.9) {
        ctx.save();
        for (let i = 0; i < 26; i++) { const f = fase(t, 4.0 + i * .012, 4.6 + i * .012), a = i * 2.4; if (f <= 0 || f >= 1) continue; ctx.fillStyle = `rgba(90,70,55,${.6 * (1 - f)})`; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * (60 + f * 160) * S, chao - 35 * s + Math.sin(a) * (40 + f * 110) * S, (4 + f * 10) * S, 0, 7); ctx.fill(); }
        ctx.restore();
      }
      // nuvens de poeira
      for (const n of NUVENS) {
        const f = ease.out(fase(dt, 0, 1.6)), some = fase(dt, .8, 2.6);
        const x = cx + Math.cos(n.a) * n.v * f * S * 2.2 * (Math.cos(n.a) > 0 ? 1 : 1), y = chao - n.sobe * f * S - Math.sin(n.a) * 20 * S;
        const gr = ctx.createRadialGradient(x, y, 0, x, y, n.tam * (1 + f) * S);
        gr.addColorStop(0, `rgba(110,85,65,${.55 * (1 - some)})`); gr.addColorStop(1, 'rgba(110,85,65,0)');
        ctx.fillStyle = gr; ctx.fillRect(x - 300 * S, y - 300 * S, 600 * S, 600 * S);
      }
      // detritos em parábola
      for (const d of DETRITOS) {
        const q = dt * 1.1;
        let x = cx + d.vx * q * S, y = chao - (d.vy * q - 900 * q * q) * S;
        if (y > chao + 10 * S) continue;
        ctx.save(); ctx.translate(x, y); ctx.rotate(d.giro * q); ctx.fillStyle = d.cor; ctx.globalAlpha = 1 - fase(dt, 1.2, 1.6); ctx.fillRect(-d.tam * S / 2, -d.tam * S / 2, d.tam * S, d.tam * S); ctx.restore();
      }
      // clarão
      const cl = 1 - fase(dt, 0, .3);
      if (cl > 0) { ctx.fillStyle = `rgba(255,244,228,${cl})`; ctx.fillRect(-50, -50, W + 100, H + 100); }
    }
    ctx.restore();

    // nome desaba e treme a tela
    const tn = fase(t, 4.75, 4.92);
    if (tn > 0) {
      const y = chao + 105 * S, k = lerp(3.2, 1, ease.in(tn));
      ctx.save(); ctx.translate(cx, y); ctx.scale(k, k); ctx.translate(-cx, -y);
      const quente = 1 - fase(t, 4.9, 5.8);
      titulo('Claudete', cx, y, 80 * S, { alfa: tn, brilho: 30 * quente + 8, cor: quente > .05 ? `rgb(255,${lerp(237, 190, quente) | 0},${lerp(228, 120, quente) | 0})` : '#f4ede4' });
      ctx.restore();
      if (tn >= 1) { const p = fase(t, 4.92, 5.4); ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 14; i++) { const a = Math.PI + i / 13 * Math.PI; ctx.fillStyle = `rgba(255,180,110,${1 - p})`; ctx.fillRect(cx + Math.cos(i * 1.7) * 200 * S + Math.cos(a) * p * 60 * S, y + 30 * S - Math.abs(Math.sin(a)) * p * 50 * S + p * p * 40 * S, 3 * S, 3 * S); } ctx.restore(); }
      subtitulo('seu estúdio particular', cx, y + 64 * S, 15 * S, fase(t, 5.2, 5.7));
    }
    vinheta(.6); granulado(.06, t); saida(t, DUR, .45);
  }
  AB.rodar(quadro, DUR);
})();
