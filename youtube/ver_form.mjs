// Lê o estado do formulário de envio aberto no Studio (depuração)
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
const r = await p.evaluate(() => {
  const q = (s) => document.querySelector(s);
  const radios = [...document.querySelectorAll('tp-yt-paper-radio-button')].map((e) => e.getAttribute('name') + '=' + e.getAttribute('aria-checked'));
  const foot = [...document.querySelectorAll('ytcp-uploads-dialog *')]
    .filter((e) => /Envio|Upload|Processamento|concluído|Verifica/i.test(e.innerText || '') && e.children.length < 3)
    .map((e) => e.tagName.toLowerCase() + '.' + e.className + ': ' + e.innerText.trim().slice(0, 60));
  return { desc: (q('#description-textarea #textbox') || {}).innerText, radios, foot: [...new Set(foot)].slice(0, 15), done: (q('#done-button') || {}).outerHTML?.slice(0, 250) };
});
console.log(JSON.stringify(r, null, 1));
await b.close();
