// Lista título → id dos Shorts mais recentes. node ids_shorts.mjs [quantos]
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const n = Number(process.argv[2] || 12);
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
await p.goto('https://studio.youtube.com/channel/UCH-qVrV6GPTISGAe05tNY3g/videos/short', { waitUntil: 'domcontentloaded' });
await p.locator('ytcp-video-row').first().waitFor({ timeout: 60000 });
await p.waitForTimeout(3000);
const linhas = await p.locator('ytcp-video-row').evaluateAll((rs, n) => rs.slice(0, n).map((r) => {
  const a = r.querySelector('a[href*="/video/"]');
  const id = (a?.getAttribute('href') || '').match(/video\/([^/]+)/)?.[1];
  return { id, titulo: (r.querySelector('#video-title')?.textContent || '').trim() };
}), n);
console.log(JSON.stringify(linhas, null, 1));
await b.close();
