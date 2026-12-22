// Sonda a página atual do Studio: lista botões/ids visíveis e tira print. node sondar.mjs [clicar-seletor] [print.png]
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const [sel, foto = fileURLToPath(new URL('./sonda.png', import.meta.url))] = process.argv.slice(2);
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
if (sel) { await p.locator(sel).first().click({ timeout: 15000 }); await p.waitForTimeout(2500); }
const itens = await p.evaluate(() => {
  const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  return [...document.querySelectorAll('button, [role=button], [role=menuitem], tp-yt-paper-item, ytcp-button, ytcp-icon-button, input[type=file], [id]')]
    .filter((e) => e.tagName === 'INPUT' || vis(e))
    .map((e) => `${e.tagName.toLowerCase()}#${e.id} [${e.getAttribute('aria-label') || ''}] ${(e.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 50)}`)
    .filter((s, i, a) => a.indexOf(s) === i && !/^(div|span|path|svg)#/.test(s)).slice(0, 120);
});
console.log(itens.join('\n'));
await p.screenshot({ path: foto });
await b.close();
