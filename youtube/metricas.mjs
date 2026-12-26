// 📊 Lê no YouTube Studio (SÓ LEITURA) os números dos vídeos públicos de um canal e guarda em youtube-metricas.json (fora do app).
//   node metricas.mjs @canal [quantos] [tudo]     padrão: os 40 mais novos; "tudo" relê até os recém-lidos. Vídeo antigo lido há pouco não é lido de novo.
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { lerListas, lerMetricas, gravarMetricas, canalPadrao, dataDoVideo, travar } from './lista_de_canais.mjs';

const num = (s) => { // "1,3 mil" → 1300 · "1.368" → 1368 · "39,6" → 39.6
  const m = /^[+]?([\d.]+(?:,\d+)?)\s*(mil|mi)?$/.exec(String(s || '').replace(/\u00a0/g, ' ').trim());
  return m ? Math.round(parseFloat(m[1].replace(/\./g, '').replace(',', '.')) * ({ mil: 1e3, mi: 1e6 }[m[2]] || 1) * 10) / 10 : null;
};
const seg = (s) => (s ? s.split(':').reduce((a, x) => a * 60 + Number(x), 0) : null);
// texto das abas "Visão geral" e "Engajamento" → números (o que o YouTube ainda não mostra fica null)
export function lerNumeros(geral, engaja) {
  const limpa = (t) => String(t || '').replace(/[\u200e\u2066-\u2069]/g, '').split('\n').map((x) => x.trim()).filter(Boolean).join('\n');
  const g = limpa(geral), e = limpa(engaja), pega = (t, r) => r.exec(t)?.[1];
  const fim = [...(pega(g, /Retenção de público\nDesde a publicação\n((?:\d+:[\d:]+\n)+)/) || '').matchAll(/\d+:[\d:]+/g)].at(-1)?.[0];
  return {
    views: num(pega(g, /(?:^|\n)Visualizações\n([\d.,]+(?:[ \u00a0]mil|[ \u00a0]mi)?)\n/)),
    ficaram: num(pega(g + '\n' + e, /([\d.,]+)%\nContinuaram assistindo/)),
    assistido: num(pega(e + '\n' + g, /([\d.,]+)%\nPorcentagem média de visualização/)),
    media: seg(pega(e, /(\d+:[\d:]+)\nDuração média da visualização\n[\d.,]+%\nPorcentagem/)), duracao: seg(fim),
    gostei: num(pega(g, /Marcações Gostei\nDesde a publicação\n([\d.,]+(?: mil)?)/)), inscritos: num(pega(g, /(?:^|\n)Inscritos\n\+?([\d.,]+(?: mil)?)/)),
  };
}

async function principal([arroba, max, tudo]) {
  if (!arroba) throw new Error('diga o @ do canal');
  const lista = lerListas()[arroba]; if (!lista) throw new Error('confira o canal no YouTube primeiro');
  const agora = Date.now(), DIA = 864e5, ja = lerMetricas()[arroba]?.videos || {};
  const publicos = lista.videos.filter((v) => v.id && /^Público/i.test(v.vis)).map((v) => ({ ...v, dia: dataDoVideo(v.data) || 0 })).sort((a, b) => b.dia - a.dia).slice(0, Number(max) || 40);
  if (!publicos.length) throw new Error('este canal ainda não tem vídeo público');
  // vídeo com mais de 30 dias quase não muda: basta ler de novo depois de uma semana
  const ler = publicos.filter((v) => tudo || !(ja[v.id]?.views != null && !(ja[v.id].views >= 300 && ja[v.id].assistido == null) && (agora - ja[v.id].quando < 10 * 6e4 || (agora - v.dia > 30 * DIA && agora - ja[v.id].quando < 7 * DIA))));
  if (!ler.length) { gravarMetricas(arroba, {}); return console.log('✅ os números já estavam atualizados'); }
  travar('lendo os números dos vídeos');
  const { conectarOpera } = await import('./navegador.mjs'), { trocarCanal } = await import('./trocar_canal.mjs');
  const vivo = await fetch('http://127.0.0.1:9333/json/version').then((r) => r.ok, () => false);
  if (!vivo) spawnSync(process.execPath, [fileURLToPath(new URL('./studio.mjs', import.meta.url)), 'conferir'], { stdio: 'ignore', timeout: 90000, windowsHide: true });
  const b = await conectarOpera();
  let p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com')) || await b.contexts()[0].newPage();
  const textos = {}, novos = {};
  try {
    p = (await trocarCanal(p, arroba)).pagina;
    const ctx = p.context(), fila = ler.flatMap((v) => [[v.id, 'overview'], [v.id, 'interest_viewers']]);
    await Promise.all(Array.from({ length: 5 }, async () => {
      const t = await ctx.newPage();
      try {
        await t.setViewportSize({ width: 1500, height: 1800 });
        for (let x; (x = fila.shift());) {
          const [id, aba, vez = 1] = x;
          try {
            await t.goto(`https://studio.youtube.com/video/${id}/analytics/tab-${aba}/period-default`, { waitUntil: 'domcontentloaded', timeout: 40000 });
// pronta = o número já apareceu, e não só o rótulo dele
            const pronta = (s) => (aba === 'overview' ? lerNumeros(s, '').views != null : lerNumeros('', s).assistido != null || /Momentos importantes(?:(?!Remixes)[\s\S])*dados suficientes/.test(s));
            let txt = '', igual = 0; // pronta quando o texto certo fica 1,5 s sem mudar
            for (let i = 0; i < 30 && igual < 3; i++) {
              await t.waitForTimeout(500);
              const novo = t.url().includes(id) ? await t.evaluate(() => (document.querySelector('#main') || document.body).innerText).catch(() => '') : '';
              igual = novo === txt && pronta(novo) ? igual + 1 : 0; txt = novo;
            }
            (textos[id] ||= {})[aba] = txt;
            if (igual < 3 && vez < 3) fila.push([id, aba, vez + 1]); // demorou: tenta de novo no fim da fila
          } catch { if (vez < 3) fila.push([id, aba, vez + 1]); }
        }
      } finally { await t.close().catch(() => {}); }
    }));
    for (const v of ler) {
      const n = lerNumeros(textos[v.id]?.overview, textos[v.id]?.interest_viewers);
      if (n.views == null) continue; // página não carregou ou vídeo sem dado: não apaga o número que já tinha
      // número que não veio desta vez não apaga o que já se sabia
      novos[v.id] = { ...ja[v.id], ...Object.fromEntries(Object.entries(n).filter(([, x]) => x != null)), quando: agora };
    }
    gravarMetricas(arroba, novos);
    const faltou = ler.length - Object.keys(novos).length;
    console.log(`✅ números de ${Object.keys(novos).length} vídeos atualizados${faltou ? ` (${faltou} ainda sem dados no YouTube)` : ''}`);
  } finally {
    if (canalPadrao()) await trocarCanal(p, canalPadrao()).catch(() => {});
    await b.close().catch(() => {});
  }
}
if (path.resolve(process.argv[1] || '') === fileURLToPath(import.meta.url)) await principal(process.argv.slice(2)).then(() => process.exit(0), (e) => { console.log('❌ ' + e.message.split('\n')[0]); process.exit(1); });
