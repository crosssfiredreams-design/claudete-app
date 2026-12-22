#!/usr/bin/env node
// Lê as métricas dos Shorts no YouTube Studio (pelo Opera da Claudete, só leitura — não muda nada no canal).
// Uso: node analise.mjs lista            → todos os Shorts com views/curtidas/comentários → analise/shorts.json
//      node analise.mjs detalhe <id...>  → página de análise de cada vídeo (texto + print) → analise/<id>.txt/.png
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';

const PORTA = 9333;
const PASTA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'analise');
fs.mkdirSync(PASTA, { recursive: true });
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

const nav = await conectarOpera(PORTA).catch(() => null);
if (!nav) { console.error('❌ O Opera da Claudete não está aberto. Rode: node studio.mjs entrar'); process.exit(1); }
const ctx = nav.contexts()[0];
const pg = await ctx.newPage();
await pg.setViewportSize({ width: 1500, height: 1000 });
try {
  await pg.goto('https://studio.youtube.com', { waitUntil: 'domcontentloaded' });
  await pg.waitForURL(/\/channel\/UC/, { timeout: 30000 });
  const canal = pg.url().match(/channel\/(UC[\w-]+)/)[1];
  const [cmd, ...ids] = process.argv.slice(2);

  if (cmd === 'lista') {
    await pg.goto(`https://studio.youtube.com/channel/${canal}/videos/short`, { waitUntil: 'domcontentloaded' });
    await pg.locator('ytcp-video-row').first().waitFor({ timeout: 30000 });
    // tenta 50 por página
    try {
      await pg.locator('ytcp-select#page-size, #page-size').first().click({ timeout: 5000 });
      await pg.locator('tp-yt-paper-item:has-text("50")').first().click({ timeout: 5000 });
      await esperar(2500);
    } catch {}
    const todos = [];
    for (let pag = 0; pag < 10; pag++) {
      await esperar(1500);
      const linhas = await pg.$$eval('ytcp-video-row', (rows) => rows.map((r) => {
        const t = (s) => (r.querySelector(s)?.innerText || '').trim();
        const a = r.querySelector('a#thumbnail-anchor, a[href*="/video/"]');
        return {
          id: (a?.getAttribute('href') || '').match(/video\/([\w-]{11})/)?.[1] || '',
          titulo: t('#video-title'),
          visibilidade: t('.tablecell-visibility'),
          data: t('.tablecell-date'),
          views: t('.tablecell-views'),
          comentarios: t('.tablecell-comments'),
          curtidas: t('.tablecell-likes'),
        };
      }));
      todos.push(...linhas);
      const prox = pg.locator('#navigate-after');
      if (!(await prox.isEnabled().catch(() => false))) break;
      await prox.click();
    }
    fs.writeFileSync(path.join(PASTA, 'shorts.json'), JSON.stringify(todos, null, 2));
    console.log(`✅ ${todos.length} Shorts lidos → analise/shorts.json`);
  } else if (cmd === 'detalhe') {
    for (const id of ids) {
      for (const aba of ['tab-overview', 'tab-content']) {
        await pg.goto(`https://studio.youtube.com/video/${id}/analytics/${aba}/period-default`, { waitUntil: 'domcontentloaded' });
        await esperar(7000);
        const txt = await pg.evaluate(() => document.querySelector('ytcp-app, body').innerText);
        fs.writeFileSync(path.join(PASTA, `${id}-${aba}.txt`), txt);
        await pg.screenshot({ path: path.join(PASTA, `${id}-${aba}.png`), fullPage: true });
      }
      console.log('✅ ' + id);
    }
  } else console.log('Uso: node analise.mjs lista | detalhe <id...>');
} finally { await pg.close().catch(() => {}); await nav.close().catch(() => {}); }
