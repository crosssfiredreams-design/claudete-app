// Clica num botão pelo texto (opcional) e tira print da aba do Studio. node acao.mjs ["Texto do botão"] [print.png]
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const [texto, foto = fileURLToPath(new URL('./acao.png', import.meta.url))] = process.argv.slice(2);
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
if (texto) {
  const btn = p.getByRole('button', { name: texto, exact: true }).last();
  await btn.click({ timeout: 15000 });
  console.log('cliquei em', texto);
  await p.waitForTimeout(5000);
}
await p.screenshot({ path: foto });
console.log('print', foto);
await b.close();
