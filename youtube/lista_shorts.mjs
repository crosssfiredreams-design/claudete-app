// Lista os Shorts mais recentes do canal (título + status/visibilidade) e tira print. node lista_shorts.mjs
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
await p.goto('https://studio.youtube.com/channel/UCH-qVrV6GPTISGAe05tNY3g/videos/short', { waitUntil: 'domcontentloaded' });
await p.locator('ytcp-video-row').first().waitFor({ timeout: 60000 });
await p.waitForTimeout(3000);
const linhas = await p.locator('ytcp-video-row').evaluateAll((rs) => rs.slice(0, 10).map((r) => {
  const t = (s) => (r.querySelector(s)?.textContent || '').replace(/\s+/g, ' ').trim();
  return `${t('#video-title')} | ${t('.tablecell-visibility')} | ${t('.tablecell-date')}`;
}));
console.log(linhas.join('\n'));
await p.screenshot({ path: fileURLToPath(new URL('./lista.png', import.meta.url)) });
await b.close();
