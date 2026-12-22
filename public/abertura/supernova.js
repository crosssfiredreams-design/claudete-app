// 3) SUPERNOVA — um ponto de luz explode, vira uma galáxia girando e colapsa formando o mascote, com raios de luz.
(() => {
  const { ctx, clamp, lerp, fase, ease, rng, mascote, pontos, titulo, subtitulo, vinheta, brilho, granulado, saida } = AB;
  const DUR = 6.5;
  const r = rng(5);
  const ALVO = pontos(2);
  const N = 2600;
  const P = Array.from({ length: N }, (_, i) => ({
    a: r() * Math.PI * 2, v: .3 + Math.pow(r(), .6) * 1.1,
    raio: 60 + Math.pow(r(), .7) * 420, braco: (i % 3) * 2.094,
    tam: .5 + r() * 1.6, cor: ['#ffd6a8', '#ff9a52', '#ffffff', '#e47d3a', '#ffb88a', '#c7a8ff'][(r() * 6) | 0],
    alvo: ALVO[i % ALVO.length], atraso: r() * .45,
  }));
  // sons: vento subindo → estouro abafado → brilhinhos da galáxia → BOLHA quando ela aparece
  { const t0 = .75, t2 = t0 + 2.5;
    AB.som('sopro', 0, { dur: t0, vol: .12, de: 200, ate: 2600 });
    AB.som('grave', t0, { vol: .5 }); AB.som('sino', t0 + .02, { f: 196, vol: .08, dur: 2 });
    const rs = rng(77); for (let i = 0; i < 14; i++) AB.som('sino', t0 + .5 + rs() * 2.4, { f: [1568, 1760, 2093, 2349, 2637][(rs() * 5) | 0], vol: .018, dur: .7 });
    AB.som('sopro', t2 - .1, { dur: 1.2, vol: .07, de: 3000, ate: 500 });
    AB.som('bolha', t2 + 1.1, { f: 380, vol: .42 }); AB.som('sino', t2 + 1.13, { f: 659, vol: .13, dur: 1.6 }); AB.som('sino', t2 + 1.13, { f: 988, vol: .05, dur: 1.6 });
    AB.som('bolha', t2 + 2.3, { f: 1300, vol: .05 }); }
  const ESTRELAS = Array.from({ length: 260 }, () => ({ x: r(), y: r(), t: r() * 6, b: r() }));

  function quadro(t) {
    const W = AB.W, H = AB.H, cx = W / 2, cy = H * .44, S = Math.min(W, H) / 900;
    // espaço
    if (AB.transparente) ctx.clearRect(0, 0, W, H); else {
    ctx.fillStyle = '#05040a'; ctx.fillRect(0, 0, W, H);
    brilho(cx - 300 * S, cy - 120 * S, 520 * S, 'rgba(90,40,110,.35)', .8);
    brilho(cx + 360 * S, cy + 160 * S, 480 * S, 'rgba(120,60,30,.35)', .8);
    for (const e of ESTRELAS) { ctx.fillStyle = `rgba(255,240,225,${(.25 + .5 * e.b) * (.6 + .4 * Math.sin(t * 3 + e.t))})`; ctx.fillRect(e.x * W, e.y * H, 1.4 * S + e.b, 1.4 * S + e.b); }
    }

    const s = 3.6 * S, mx = cx - 41 * s, my = cy - 35 * s;
    const t0 = .75;                                         // estouro
    AB.halo(cx, cy + 40 * S, 520 * S, 380 * S, .25 * ease.inOut(fase(t, 0, 1.2)));
    // 1) ponto de luz crescendo com risco anamórfico
    if (t < t0 + .2) {
      const c = ease.in(fase(t, 0, t0)), pulso = 1 + Math.sin(t * 30) * .08 * c;
      brilho(cx, cy, (20 + c * 120) * S * pulso, 'rgba(255,245,230,1)', .4 + c * .6);
      brilho(cx, cy, (60 + c * 260) * S, 'rgba(255,140,70,.6)', c);
      const g = ctx.createLinearGradient(cx - W * .5 * c, 0, cx + W * .5 * c, 0);
      g.addColorStop(0, 'rgba(120,180,255,0)'); g.addColorStop(.5, `rgba(255,240,220,${.8 * c})`); g.addColorStop(1, 'rgba(120,180,255,0)');
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(0, cy - 2 * S, W, 4 * S); ctx.restore();
    }
    // 2) clarão e anéis cromáticos
    const bum = fase(t, t0, t0 + 1.2);
    if (bum > 0 && bum < 1) {
      ctx.fillStyle = `rgba(255,246,236,${Math.pow(1 - fase(t, t0, t0 + .35), 2) * (AB.transparente ? .45 : 1)})`; ctx.fillRect(0, 0, W, H);
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const e = ease.outExpo(bum);
      [['255,70,70', 0], ['90,255,140', 8], ['80,140,255', 16]].forEach(([c, d]) => {
        ctx.strokeStyle = `rgba(${c},${.75 * (1 - bum)})`; ctx.lineWidth = (14 * (1 - bum) + 1) * S;
        ctx.beginPath(); ctx.ellipse(cx, cy, e * 900 * S + d * S, e * 900 * S * .62 + d * S, 0, 0, 7); ctx.stroke();
      });
      ctx.restore();
    }
    // 3) partículas: estouro → galáxia → mascote
    const t1 = t0 + 1.4, t2 = t1 + 1.1;                    // vira galáxia / começa a juntar
    if (t > t0) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const inclina = .38;
      for (const p of P) {
        const dt = t - t0;
        // estouro em linha reta
        const d = (1 - Math.exp(-dt * 3.2)) * p.raio * 1.5 * S;
        const xb = cx + Math.cos(p.a) * d, yb = cy + Math.sin(p.a) * d * .85;
        // galáxia em espiral (braços)
        const ang = p.braco + p.raio * .012 + (t - t1) * p.v * 1.6 * (300 / p.raio + .4);
        const rg = p.raio * .9 * S;
        const xg = cx + Math.cos(ang) * rg, yg = cy + Math.sin(ang) * rg * inclina;
        const vira = ease.inOut(fase(t, t0 + .5, t1 + .2));
        let x = lerp(xb, xg, vira), y = lerp(yb, yg, vira);
        // colapso no mascote
        const j = ease.inOut(fase(t, t2 + p.atraso, t2 + p.atraso + .9));
        const tx = mx + (p.alvo.x + 1) * s, ty = my + (p.alvo.y + 1) * s;
        x = lerp(x, tx, j); y = lerp(y, ty, j);
        const alfa = clamp(dt * 3) * (1 - fase(t, t2 + 1.35, t2 + 1.7)) * (.45 + .55 * (j > .9 ? 1 : .6));
        if (alfa <= .01) continue;
        ctx.globalAlpha = alfa;
        ctx.fillStyle = j > .95 ? (p.alvo.olho ? '#3a2a20' : p.alvo.cor) : p.cor;
        const tm = lerp(p.tam * 1.3, 2.2, j) * S;
        ctx.fillRect(x - tm / 2, y - tm / 2, tm, tm);
      }
      ctx.restore();
      // núcleo da galáxia
      brilho(cx, cy, 200 * S, 'rgba(255,190,130,.7)', fase(t, t0 + .3, t1) * (1 - fase(t, t2, t2 + 1)));
    }
    // 4) mascote sólido com raios de deus girando
    const surge = fase(t, t2 + 1.1, t2 + 1.6);
    if (surge > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.translate(cx, cy); ctx.rotate(t * .25);
      for (let i = 0; i < 18; i++) {
        const a = i / 18 * Math.PI * 2, larg = (i % 2 ? .05 : .09);
        const g = ctx.createRadialGradient(0, 0, 40 * S, 0, 0, 760 * S);
        g.addColorStop(0, `rgba(255,170,100,${.22 * surge})`); g.addColorStop(1, 'rgba(255,170,100,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 760 * S, a - larg, a + larg); ctx.fill();
      }
      ctx.restore();
      brilho(cx, cy, 340 * S, 'rgba(255,140,70,.5)', surge);
      const bate = 1 + Math.sin(fase(t, t2 + 1.1, t2 + 1.5) * Math.PI) * .06;
      ctx.save(); ctx.translate(cx, cy); ctx.scale(bate, bate); ctx.translate(-cx, -cy);
      mascote(mx, my, s, { alfa: surge, brilho: 1 - fase(t, t2 + 1.3, t2 + 2.2), reflexo: fase(t, t2 + 1.6, t2 + 2.2), pisca: Math.sin(fase(t, t2 + 2.25, t2 + 2.4) * Math.PI), sombra: false });
      ctx.restore();
    }
    // nome com brilho
    const tt = fase(t, t2 + 1.5, t2 + 2.2);
    if (tt > 0) {
      const y = cy + 175 * S;
      titulo('Claudete', cx, y, 78 * S, { alfa: ease.out(tt), brilho: 40 * (1 - tt) + 16, corBrilho: 'rgba(255,170,110,.95)' });
      ctx.save(); ctx.globalAlpha = .5 * tt; const g = ctx.createLinearGradient(cx - 220 * S, 0, cx + 220 * S, 0);
      g.addColorStop(0, 'rgba(255,170,110,0)'); g.addColorStop(.5, 'rgba(255,200,150,.9)'); g.addColorStop(1, 'rgba(255,170,110,0)');
      ctx.fillStyle = g; ctx.fillRect(cx - 220 * S * ease.out(tt), y + 38 * S, 440 * S * ease.out(tt), 1.5 * S); ctx.restore();
      subtitulo('seu estúdio particular', cx, y + 64 * S, 15 * S, fase(t, t2 + 1.9, t2 + 2.4));
    }
    vinheta(.65); granulado(.05, t); saida(t, DUR, .45);
  }
  AB.rodar(quadro, DUR);
})();
