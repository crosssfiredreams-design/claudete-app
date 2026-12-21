// Teste: provoca o aviso "Sair/Recarregar site?" numa aba vazia e confere se o navegador.mjs fecha sozinho.
import { chromium } from 'playwright-core';
import { conectarOpera, destravarAvisos } from './navegador.mjs';

const ARMAR = `<button onclick="window.onbeforeunload=e=>{e.preventDefault();e.returnValue='x'}">armar</button><p>teste aviso</p>`;
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

// 1) sem tratador (como era antes): o aviso fica aberto e trava a aba
let b = await chromium.connectOverCDP('http://127.0.0.1:9333', { isLocal: true });
let pg = await b.contexts()[0].newPage();
await pg.setContent(ARMAR);
await pg.click('button');
pg.evaluate(() => location.reload()).catch(() => {});
await esperar(2000);
const preso = await Promise.race([pg.evaluate(() => 1).then(() => false), esperar(3000).then(() => true)]);
console.log('1) aviso aberto e aba travada?', preso);
await b.close().catch(() => {});

// 2) o CDP cru fecha o aviso preso
console.log('2) avisos fechados sozinhos:', await destravarAvisos());

// 3) com conectarOpera: aviso novo é aceito na hora
b = await conectarOpera();
pg = b.contexts()[0].pages().find((p) => !p.url().includes('youtube'));
await pg.setContent(ARMAR);
await pg.click('button');
const t = Date.now();
await pg.reload({ timeout: 15000 }).then(() => console.log('3) recarregou sem travar em', Date.now() - t, 'ms'), (e) => console.log('3) TRAVOU:', e.message.split('\n')[0]));
await pg.close({ runBeforeUnload: false });
await b.close().catch(() => {});
