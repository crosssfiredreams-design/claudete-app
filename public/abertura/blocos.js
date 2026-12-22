// 2) BLOCOS — centenas de cubinhos voam de todos os lados em 3D e montam o mascote, de baixo pra cima.
(() => {
  const { ctx, clamp, lerp, fase, ease, rng, mascote, pontos, titulo, subtitulo, fundo, vinheta, brilho, granulado, saida } = AB;
  const DUR = 6;
  const r = rng(23);
  const PASSO = 4;
  const C = pontos(PASSO).map((c) => {
    const ang = r() * Math.PI * 2;
    return {
      ...c,
      ta: .35 + (1 - c.y / 70) * 2.1 + r() * .35,   // hora que sai (pernas primeiro)
      dur: .75 + r() * .3,
      dx: Math.cos(ang) * (900 + r() * 700), dy: Math.sin(ang) * (600 + r() * 500) - 200,
      k0: r() < .5 ? .15 + r() * .3 : 2 + r() * 2.5,   // vem de longe (pequeno) ou passa perto da câmera (grande)
      giro: (r() - .5) * 14, arco: (r() - .5) * 500,
    };
  });
  const ULTIMO = Math.max(...C.map((c) => c.ta + c.dur));
  // sons: bolhinhas quando os cubos encaixam (subindo de tom), uma bolha maior quando ela fica pronta
  { const NOTAS = [392, 440, 523, 587, 659, 784, 880, 1046, 1174];
    const chegadas = C.map((c) => c.ta + c.dur * .92).sort((a, b) => a - b); let ult = -1;
    chegadas.forEach((tc, i) => { if (tc - ult < .085) return; ult = tc; const p = i / chegadas.length; AB.som('bolha', tc, { f: NOTAS[Math.min(NOTAS.length - 1, (p * NOTAS.length) | 0)], vol: .045 + p * .03 }); });
    AB.som('bolha', ULTIMO + .05, { f: 360, vol: .38 }); AB.som('sino', ULTIMO + .08, { f: 784, vol: .12, dur: 1.4 });
    AB.som('bolha', ULTIMO + .86, { f: 260, vol: .16 });
    AB.som('bolha', 4.55, { f: 1300, vol: .05 });
    for (let i = 0; i < 8; i++) AB.som('bolha', 4.0 + i * .06 + .3, { f: 700 + i * 70, vol: .035 }); }

  function shade(hex, f) {
    const n = parseInt(hex.slice(1), 16);
    const ch = (v) => Math.round(clamp(v * f, 0, 255));
    return `rgb(${ch(n >> 16)},${ch((n >> 8) & 255)},${ch(n & 255)})`;
  }
  function cubo(x, y, tam, cor, rot, prof) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    const h = tam / 2, d = tam * prof;
    ctx.fillStyle = shade(cor, 1.25);           // tampa
    ctx.beginPath(); ctx.moveTo(-h, -h); ctx.lineTo(-h + d, -h - d); ctx.lineTo(h + d, -h - d); ctx.lineTo(h, -h); ctx.fill();
    ctx.fillStyle = shade(cor, .7);             // lado
    ctx.beginPath(); ctx.moveTo(h, -h); ctx.lineTo(h + d, -h - d); ctx.lineTo(h + d, h - d); ctx.lineTo(h, h); ctx.fill();
    ctx.fillStyle = cor; ctx.fillRect(-h, -h, tam, tam);
    ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.fillRect(-h, -h, tam, tam * .18);
    ctx.restore();
  }

  function quadro(t) {
    const W = AB.W, H = AB.H, cx = W / 2, S = Math.min(W, H) / 900;
    fundo('#1b1612', '#070605');
    const s = 3.7 * S;
    const mx = cx - 41 * s, my = H * .43 - 35 * s;
    const chao = my + 70 * s;

    // chão de grade em perspectiva (não aparece por cima da área de trabalho)
    if (!AB.transparente) {
    ctx.save(); ctx.globalAlpha = .55 * ease.out(fase(t, 0, 1));
    ctx.strokeStyle = 'rgba(217,119,87,.35)'; ctx.lineWidth = 1;
    for (let i = -14; i <= 14; i++) { ctx.beginPath(); ctx.moveTo(cx + i * 40 * S, chao); ctx.lineTo(cx + i * 260 * S, H); ctx.stroke(); }
    for (let j = 0; j < 9; j++) { const yy = chao + Math.pow(j / 8, 1.8) * (H - chao) + ((t * 30 * S) % 1); ctx.globalAlpha = .4 * (1 - j / 10); ctx.beginPath(); ctx.moveTo(0, yy); ctx.lineTo(W, yy); ctx.stroke(); }
    ctx.restore();
    const gch = ctx.createLinearGradient(0, chao - 40 * S, 0, H); gch.addColorStop(0, 'rgba(7,6,5,0)'); gch.addColorStop(.25, 'rgba(7,6,5,0)'); gch.addColorStop(1, 'rgba(7,6,5,.85)');
    ctx.fillStyle = gch; ctx.fillRect(0, chao - 40 * S, W, H);
    }

    const pronto = fase(t, ULTIMO, ULTIMO + .35);
    AB.halo(cx, H * .5, 430 * S, 330 * S, .5 * ease.inOut(fase(t, 1, ULTIMO)) * .45);       // cubos viram o mascote liso
    brilho(cx, H * .43, 380 * S, 'rgba(255,140,70,.35)', .3 + fase(t, .5, ULTIMO) * .7);

    // pulinho depois de montado
    const pulo = fase(t, ULTIMO + .35, ULTIMO + .85);
    const salto = Math.sin(pulo * Math.PI) * 38 * S;
    const amassa = t > ULTIMO + .85 && t < ULTIMO + 1.05 ? Math.sin(fase(t, ULTIMO + .85, ULTIMO + 1.05) * Math.PI) * .1 : 0;

    if (pronto < 1) {
      // rastros primeiro (atrás)
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (const c of C) {
        const e = fase(t, c.ta, c.ta + c.dur);
        if (e <= 0 || e >= 1) continue;
        const pos = (q) => {
          const ee = ease.out(q);
          const k = lerp(c.k0, 1, ee);
          return [mx + (c.x + PASSO / 2) * s + c.dx * (1 - ee) * S + Math.sin(ee * Math.PI) * c.arco * S, my + (c.y + PASSO / 2) * s + c.dy * (1 - ee) * S, k];
        };
        const [x1, y1] = pos(e), [x0, y0] = pos(Math.max(0, e - .12));
        const g = ctx.createLinearGradient(x0, y0, x1, y1);
        g.addColorStop(0, 'rgba(255,150,80,0)'); g.addColorStop(1, 'rgba(255,170,100,.55)');
        ctx.strokeStyle = g; ctx.lineWidth = PASSO * s * .5 * pos(e)[2]; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
      }
      ctx.restore();
      // cubos (os grandes, perto da câmera, por último)
      const ordem = C.map((c) => { const e = fase(t, c.ta, c.ta + c.dur); return { c, e, k: lerp(c.k0, 1, ease.out(e)) }; }).filter((o) => o.e > 0).sort((a, b) => a.k - b.k);
      ctx.save(); ctx.globalAlpha = 1 - pronto;
      for (const { c, e, k } of ordem) {
        const ee = ease.out(e);
        const x = mx + (c.x + PASSO / 2) * s + c.dx * (1 - ee) * S + Math.sin(ee * Math.PI) * c.arco * S;
        const y = my + (c.y + PASSO / 2) * s + c.dy * (1 - ee) * S - salto;
        ctx.globalAlpha = (1 - pronto) * clamp(e * 4);
        cubo(x, y, PASSO * s * k * .98, c.cor, c.giro * (1 - ee), .35 * (1 - ee) + .08);
      }
      ctx.restore();
      // faíscas quando encaixa
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (const c of C) {
        const f = fase(t, c.ta + c.dur * .92, c.ta + c.dur * .92 + .3);
        if (f <= 0 || f >= 1) continue;
        const x = mx + (c.x + PASSO / 2) * s, y = my + (c.y + PASSO / 2) * s;
        brilho(x, y, 26 * S, 'rgba(255,200,140,.9)', 1 - f);
        ctx.strokeStyle = `rgba(255,220,170,${1 - f})`; ctx.lineWidth = 1.5 * S;
        for (let q = 0; q < 4; q++) { const a = q * 1.57 + c.giro; const d1 = f * 22 * S, d2 = f * 34 * S; ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * d1, y + Math.sin(a) * d1); ctx.lineTo(x + Math.cos(a) * d2, y + Math.sin(a) * d2); ctx.stroke(); }
      }
      ctx.restore();
    }
    if (pronto > 0) {
      ctx.save(); ctx.translate(cx, chao - salto); ctx.scale(1 + amassa, 1 - amassa); ctx.translate(-cx, -chao);
      const pisca = Math.sin(fase(t, 4.55, 4.7) * Math.PI);
      const orelhas = Math.sin(fase(t, ULTIMO + .9, ULTIMO + 1.6) * Math.PI * 3) * 3;
      mascote(mx, my, s, { alfa: pronto, pisca, orelhas, reflexo: fase(t, ULTIMO + .5, ULTIMO + 1.2), brilho: 1 - pronto, sombra: false });
      ctx.restore();
      // reflexo no chão
      if (!AB.transparente) {
      ctx.save(); ctx.globalAlpha = .09 * pronto; ctx.translate(0, chao * 2 + salto * 2); ctx.scale(1, -1);
      mascote(mx, my, s, { sombra: false }); ctx.restore();
      }
    }
    // nome: letras caem uma a uma como blocos
    const nome = 'Claudete', tam = 76 * S, ny = chao + 95 * S;
    ctx.save(); ctx.font = `500 ${tam}px "New York", "Iowan Old Style", Georgia, serif`; ctx.textBaseline = 'middle';
    const larg = ctx.measureText(nome).width; let lx = cx - larg / 2;
    for (let i = 0; i < nome.length; i++) {
      const ch = nome[i], w = ctx.measureText(ch).width;
      const f = fase(t, 4.0 + i * .06, 4.0 + i * .06 + .45);
      if (f > 0) {
        ctx.globalAlpha = clamp(f * 3);
        ctx.fillStyle = '#f4ede4'; ctx.shadowColor = 'rgba(255,140,80,.8)'; ctx.shadowBlur = 14 * (1 - f) + 6;
        ctx.fillText(ch, lx, ny - (1 - ease.outBack(f)) * 70 * S);
      }
      lx += w;
    }
    ctx.restore();
    subtitulo('seu estúdio particular', cx, ny + 58 * S, 15 * S, fase(t, 4.6, 5.1));
    vinheta(.6); granulado(.05, t); saida(t, DUR, .4);
  }
  AB.rodar(quadro, DUR);
})();
