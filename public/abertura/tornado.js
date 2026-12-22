// 1) TORNADO — um redemoinho de poeira laranja se forma, aperta, explode e solta o mascote girando.
(() => {
  const { ctx, clamp, lerp, fase, ease, rng, mascote, titulo, subtitulo, fundo, vinheta, brilho, granulado, saida } = AB;
  const DUR = 6;
  const r = rng(11);
  const N = 3200;
  const P = Array.from({ length: N }, () => ({
    h: r(),                    // altura no funil (0 = chão, 1 = topo)
    a: r() * Math.PI * 2,      // ângulo
    v: .6 + r() * .8,          // velocidade
    j: (r() - .5) * .18,       // espalhado
    tam: .6 + r() * 1.8,
    tipo: r() < .06 ? 'bloco' : r() < .25 ? 'faisca' : 'poeira',
    ex: (r() - .5), ey: (r() - .5), // direção de explosão
    vr: r() * 6,
  }));
  const CORES = ['#ff9a52', '#e47d3a', '#ffc38a', '#d97757', '#8a4a26', '#ffe2c4'];

  function quadro(t) {
    const W = AB.W, H = AB.H, cx = W / 2, chao = H * .78, topo = H * .08, S = Math.min(W, H) / 900;
    fundo('#1a1410', '#060504');
    // céu: nuvens escuras girando no topo
    const nuvem = fase(t, 0, 1.2);
    for (let i = 0; i < 14; i++) {
      const ang = i / 14 * Math.PI * 2 + t * .5;
      brilho(cx + Math.cos(ang) * 420 * S, topo + Math.sin(ang) * 60 * S, 260 * S, 'rgba(70,45,30,.5)', nuvem * .6);
    }
    // relâmpagos rápidos
    const flash = [1.1, 1.75, 2.35].some((f) => t > f && t < f + .07);
    if (flash) { ctx.fillStyle = 'rgba(255,220,190,.08)'; ctx.fillRect(0, 0, W, H); }

    const forma = ease.out(fase(t, .1, 1.4));        // funil aparecendo
    const aperta = ease.in(fase(t, 2.5, 3.35));      // funil fechando no centro
    const explode = fase(t, 3.35, 4.6);              // estouro
    const e = ease.out(explode);

    // brilho do olho do tornado
    brilho(cx, lerp(chao, H * .5, aperta), (180 + aperta * 260) * S, `rgba(255,140,70,${.25 + aperta * .6})`, forma);

    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const p of P) {
      const h = p.h;
      const raio = (lerp(14, 300, Math.pow(h, 1.35)) + Math.sin(t * 3 + h * 12) * 18) * S * lerp(1, .08, aperta) * (1 + p.j);
      const ang = p.a + t * p.v * (3.4 - h * 1.8) * (1 + aperta * 2.5);
      const balanco = Math.sin(t * 1.7 + h * 4) * 40 * S * (1 - aperta);
      let x = cx + Math.cos(ang) * raio + balanco * h;
      let y = lerp(chao, topo + 40 * S, h) - Math.sin(ang) * raio * .18;
      const z = Math.sin(ang);                          // frente/trás
      let alfa = (.25 + (z + 1) * .35) * forma * (p.tipo === 'poeira' ? .55 : 1);
      if (explode > 0) {                                 // voa pra fora
        const d = e * (700 + p.vr * 160) * S;
        x = lerp(x, cx + p.ex * d * 2.2, e); y = lerp(y, H * .52 + p.ey * d * 1.4, e);
        alfa *= 1 - ease.in(explode);
      }
      if (alfa < .02) continue;
      ctx.globalAlpha = alfa;
      const cor = CORES[(p.vr * 10 | 0) % CORES.length];
      if (p.tipo === 'bloco') {                          // pedacinhos girando
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * 5 + p.vr);
        ctx.fillStyle = cor; const s = (3 + p.tam * 2.5) * S * (1 + z * .3); ctx.fillRect(-s / 2, -s / 2, s, s); ctx.restore();
      } else if (p.tipo === 'faisca') {                  // risquinhos acompanhando o giro
        ctx.strokeStyle = cor; ctx.lineWidth = p.tam * S * 1.2;
        const dx = -Math.sin(ang) * 14 * S, dy = Math.cos(ang) * 3 * S;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - dx, y - dy); ctx.stroke();
      } else {
        ctx.fillStyle = cor; ctx.beginPath(); ctx.arc(x, y, p.tam * S * (1.2 + z * .5), 0, 7); ctx.fill();
      }
    }
    ctx.restore();

    // poeira no chão
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 40; i++) {
      const a = i / 40 * Math.PI * 2 + t * 2.2;
      const rr = (160 + Math.sin(i * 3.1 + t * 2) * 40) * S * (1 - aperta * .8);
      brilho(cx + Math.cos(a) * rr, chao + Math.sin(a) * rr * .12, 46 * S, 'rgba(150,90,50,.35)', forma * (1 - e));
    }
    ctx.restore();

    // clarão + onda de choque
    if (explode > 0) {
      const f = 1 - fase(t, 3.35, 3.8);
      ctx.fillStyle = `rgba(255,236,214,${f * .9})`; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = `rgba(255,170,110,${(1 - e) * .8})`; ctx.lineWidth = 6 * S * (1 - e) + 1;
      ctx.beginPath(); ctx.ellipse(cx, H * .52, e * 900 * S, e * 520 * S, 0, 0, 7); ctx.stroke();
    }

    // mascote: sai girando do centro, desacelera e aterrissa
    if (t > 3.35) {
      const m = fase(t, 3.35, 4.5);
      const giro = (1 - ease.out(m)) * 9 * Math.PI;           // voltas
      const sx = Math.cos(giro);                               // virada (gira no eixo)
      const s = lerp(.2, 3.2, ease.outBack(fase(t, 3.35, 4.1))) * S;
      const sobe = Math.sin(fase(t, 3.35, 4.5) * Math.PI) * 60 * S;
      const pouso = fase(t, 4.5, 4.75), amassa = Math.sin(pouso * Math.PI) * .12;
      const mx = cx, my = H * .5 - sobe;
      brilho(mx, my, 260 * S, 'rgba(255,140,70,.55)', 1 - fase(t, 4.2, 5));
      ctx.save(); ctx.translate(mx, my + 35 * s); ctx.scale(sx * (1 + amassa) || .001, 1 - amassa); ctx.translate(-41 * s, -70 * s);
      const pisca = t > 5.05 && t < 5.2 ? Math.sin(fase(t, 5.05, 5.2) * Math.PI) : 0;
      mascote(0, 0, s, { pisca, reflexo: fase(t, 4.7, 5.3), brilho: 1 - fase(t, 3.4, 4.4) });
      ctx.restore();
    }
    // nome
    const tt = fase(t, 4.55, 5.2);
    if (tt > 0) {
      const y = H * .5 + 165 * S;
      ctx.save(); ctx.translate(AB.W / 2, y); ctx.scale(lerp(1.25, 1, ease.out(tt)), lerp(1.25, 1, ease.out(tt))); ctx.translate(-AB.W / 2, -y);
      titulo('Claudete', AB.W / 2, y, 74 * S, { alfa: ease.out(tt), brilho: 26 * (1 - tt) + 10 });
      ctx.restore();
      subtitulo('seu estúdio particular', AB.W / 2, y + 62 * S, 15 * S, fase(t, 4.9, 5.4));
    }
    vinheta(.6); granulado(.06, t); saida(t, DUR, .4);
  }
  AB.rodar(quadro, DUR);
})();
