// 4) TERMINAL — chuva de código laranja, comandos sendo digitados, os caracteres congelam no formato do mascote, glitch e revelação.
(() => {
  const { ctx, clamp, lerp, fase, ease, rng, mascote, corEm, silhueta, subtitulo, vinheta, brilho, granulado, saida } = AB;
  const DUR = 6.5;
  const GLIFOS = 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン0123456789{}[]<>/*+=$#&;:'.split('');
  const hash = (a, b, c = 0) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) >>> 0; h = (h ^ (h >>> 13)) * 1274126177 >>> 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const LINHAS = [
    [.25, '$ claude --iniciar'],
    [.85, '▸ carregando cérebro ............ ok'],
    [1.35, '▸ acordando a Claudete .......... ok'],
    [1.85, '▸ montando o rosto  ████████████ 100%'],
  ];

  function quadro(t) {
    const W = AB.W, H = AB.H, cx = W / 2, cy = H * .44, S = Math.min(W, H) / 900;
    ctx.fillStyle = '#070605'; ctx.fillRect(0, 0, W, H);
    const cw = 17 * S, colunas = Math.ceil(W / cw), linhas = Math.ceil(H / cw);
    const s = 3.9 * S, mx = cx - 41 * s, my = cy - 35 * s;
    const congela = (row) => fase(t, 2.3 + row * .012, 2.55 + row * .012);   // cada linha da grade congela em sequência
    const revela = fase(t, 3.75, 4.35);                                     // mascote liso descendo como scanline
    const scanY = my + revela * 72 * s;
    const apaga = fase(t, 2.4, 3.1);

    ctx.save();
    ctx.font = `600 ${cw * .95}px "SF Mono", Menlo, monospace`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for (let c = 0; c < colunas; c++) {
      const vel = 9 + hash(c, 1) * 16, comp = 8 + hash(c, 2) * 22, off = hash(c, 3) * linhas * 2;
      const cabeca = (t * vel + off) % (linhas + comp);
      const x = c * cw + cw / 2;
      for (let l = 0; l < linhas; l++) {
        const y = l * cw + cw / 2;
        const ux = (x - mx) / s, uy = (y - my) / s;
        const cor = corEm(ux, uy);
        const g = GLIFOS[(hash(c, l, Math.floor(t * 9 + hash(c, l) * 9)) * GLIFOS.length) | 0];
        const k = congela(l);
        if (cor && k > 0) {
          if (y > scanY - 2 && cor !== AB.COR.olho) { // parte do mascote feita de letras
            ctx.globalAlpha = k * (.85 + .15 * Math.sin(t * 20 + c));
            ctx.fillStyle = k < 1 ? '#fff3e6' : cor;
            ctx.fillText(GLIFOS[(hash(c, l) * GLIFOS.length) | 0], x, y);
          }
          continue;
        }
        const d = cabeca - l;
        if (d < 0 || d > comp) continue;
        const a = (1 - d / comp) * (1 - apaga * .75) * clamp(t * 2);
        if (a < .03) continue;
        ctx.globalAlpha = a;
        ctx.fillStyle = d < 1 ? '#fff1e0' : d < 3 ? '#ffb27a' : '#d97757';
        ctx.fillText(g, x, y);
      }
    }
    ctx.restore();

    // caixa do terminal
    const caixa = 1 - fase(t, 2.3, 2.7);
    if (caixa > 0) {
      ctx.save(); ctx.globalAlpha = caixa;
      const bx = 60 * S, by = 60 * S, bw = 520 * S, bh = 170 * S;
      ctx.fillStyle = 'rgba(12,10,9,.88)'; ctx.strokeStyle = 'rgba(217,119,87,.6)'; ctx.lineWidth = 1.2 * S;
      ctx.fillRect(bx, by, bw, bh); ctx.strokeRect(bx, by, bw, bh);
      ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(bx + 18 * S + i * 18 * S, by + 16 * S, 5 * S, 0, 7); ctx.fill(); });
      ctx.font = `500 ${15 * S}px "SF Mono", Menlo, monospace`; ctx.textBaseline = 'middle';
      LINHAS.forEach(([ini, txt], i) => {
        const n = Math.floor(clamp((t - ini) * 40, 0, txt.length));
        if (n <= 0) return;
        let mostra = txt.slice(0, n);
        if (i === 3) { const p = Math.round(clamp((t - ini - .2) / .3) * 12); mostra = mostra.replace(/█+/, '█'.repeat(p) + '░'.repeat(12 - p)).replace('100%', Math.round(p / 12 * 100) + '%'); }
        ctx.fillStyle = i === 0 ? '#f4ede4' : mostra.endsWith('ok') || mostra.endsWith('100%') ? '#ffb27a' : '#b9b2a8';
        ctx.fillText(mostra, bx + 18 * S, by + 48 * S + i * 30 * S);
        const cursor = (i === LINHAS.length - 1 || t < LINHAS[i + 1][0]) && Math.floor(t * 3) % 2 === 0;
        if (cursor) { ctx.fillStyle = '#ffb27a'; ctx.fillRect(bx + 20 * S + ctx.measureText(mostra).width, by + 40 * S + i * 30 * S, 9 * S, 17 * S); }
      });
      ctx.restore();
    }

    // brilho por trás do mascote quando congela
    brilho(cx, cy, 320 * S, 'rgba(255,130,60,.35)', fase(t, 2.4, 3.2));

    // glitch: cópias RGB deslocadas + fatias
    const gl = fase(t, 3.2, 3.8);
    if (gl > 0 && gl < 1) {
      const forca = Math.sin(gl * Math.PI);
      const dx = (hash(Math.floor(t * 30), 7) - .5) * 30 * S * forca;
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .45 * forca;
      silhueta(mx + dx - 8 * S, my, s, '#ff2850'); silhueta(mx - dx + 8 * S, my, s, '#20e0ff'); ctx.restore();
      const cv = ctx.canvas, k = cv.width / W;
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
      for (let i = 0; i < 9; i++) {
        if (hash(Math.floor(t * 24), i) > .55 * forca + .2) continue;
        const y0 = hash(i, Math.floor(t * 24), 3) * cv.height, h = (4 + hash(i, 9, Math.floor(t * 24)) * 40) * S * k;
        const des = (hash(i, Math.floor(t * 24), 5) - .5) * 90 * S * k * forca;
        ctx.drawImage(cv, 0, y0, cv.width, h, des, y0, cv.width, h);
      }
      ctx.restore();
    }
    // revelação por scanline
    if (revela > 0) {
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, scanY); ctx.clip();
      brilho(cx, cy, 300 * S, 'rgba(255,140,70,.4)', 1);
      mascote(mx, my, s, { sombra: false, pisca: Math.sin(fase(t, 4.9, 5.05) * Math.PI), reflexo: fase(t, 4.4, 5) });
      ctx.restore();
      if (revela < 1) {
        const g = ctx.createLinearGradient(0, scanY - 30 * S, 0, scanY + 2 * S);
        g.addColorStop(0, 'rgba(255,180,120,0)'); g.addColorStop(1, 'rgba(255,230,200,.9)');
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(mx - 60 * S, scanY - 30 * S, 82 * s + 120 * S, 32 * S); ctx.restore();
      }
    }
    // linhas de TV por cima
    ctx.fillStyle = 'rgba(0,0,0,.18)';
    for (let y = 0; y < H; y += 3 * S) ctx.fillRect(0, y, W, 1);

    // nome digitado com letras embaralhando
    const nome = 'Claudete', ini = 4.35;
    if (t > ini) {
      const y = cy + 180 * S;
      let txt = '';
      for (let i = 0; i < nome.length; i++) {
        const fixa = ini + i * .07 + .18;
        if (t < ini + i * .07) break;
        txt += t >= fixa ? nome[i] : GLIFOS[(hash(i, Math.floor(t * 30)) * GLIFOS.length) | 0];
      }
      ctx.save();
      ctx.font = `500 ${78 * S}px "New York", "Iowan Old Style", Georgia, serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const sacode = t < ini + .9 ? (hash(Math.floor(t * 40), 2) - .5) * 6 * S : 0;
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .5;
      ctx.fillStyle = '#ff2850'; ctx.fillText(txt, cx - 3 * S + sacode, y);
      ctx.fillStyle = '#20e0ff'; ctx.fillText(txt, cx + 3 * S - sacode, y);
      ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      ctx.shadowColor = 'rgba(255,140,80,.8)'; ctx.shadowBlur = 14; ctx.fillStyle = '#f4ede4'; ctx.fillText(txt, cx, y);
      ctx.restore();
      subtitulo('seu estúdio particular', cx, y + 64 * S, 15 * S, fase(t, 5.0, 5.5));
    }
    vinheta(.6); granulado(.06, t); saida(t, DUR, .45);
  }
  AB.rodar(quadro, DUR);
})();
