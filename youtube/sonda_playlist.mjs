// Abre o seletor de playlist de um vídeo e mostra a estrutura das opções (não salva nada). node sonda_playlist.mjs <id>
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const id = process.argv[2];
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'domcontentloaded' });
await p.locator('#title-textarea').first().waitFor({ timeout: 60000 });
await p.waitForTimeout(2500);
await p.locator('ytcp-video-metadata-playlists ytcp-dropdown-trigger').first().click();
await p.waitForTimeout(2000);
const info = await p.evaluate(() => {
  const vis = [...document.querySelectorAll('ytcp-checkbox-lit')].filter((e) => e.getBoundingClientRect().width > 0);
  const c = vis[0];
  if (!c) return { total: document.querySelectorAll('ytcp-checkbox-lit').length, vis: 0 };
  const par = c.parentElement;
  return {
    total: document.querySelectorAll('ytcp-checkbox-lit').length, vis: vis.length,
    self: c.outerHTML.slice(0, 400),
    parent: par.tagName + '#' + par.id + '.' + par.className, parentText: par.textContent.replace(/\s+/g, ' ').trim().slice(0, 80),
    gp: par.parentElement.tagName + '#' + par.parentElement.id + '.' + par.parentElement.className,
    done: [...document.querySelectorAll('ytcp-button')].filter((e) => e.getBoundingClientRect().width > 0 && /Concluir/.test(e.textContent)).map((e) => e.id + '.' + e.className.slice(0, 50)),
  };
});
console.log(JSON.stringify(info, null, 1));
await p.keyboard.press('Escape');
await b.close();
