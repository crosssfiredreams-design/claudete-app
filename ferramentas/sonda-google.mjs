// Sonda: o Google responde num navegador invisível (WebKit/Chromium do Playwright)?
import { webkit, chromium } from 'playwright';
const q = process.argv[2] || 'como instalar ollama no mac';
for (const [nome, motor] of [['webkit', webkit], ['chromium', chromium]]) {
  let nav;
  try {
    const t0 = Date.now();
    nav = await motor.launch({ headless: true });
    const p = await nav.newPage({ locale: 'pt-BR' });
    await p.goto('https://www.google.com/search?hl=pt-BR&q=' + encodeURIComponent(q), { timeout: 15000 });
    const txt = await p.evaluate(() => document.body.innerText);
    const res = await p.$$eval('a h3', (hs) => hs.map((h) => h.innerText).slice(0, 5));
    console.log(nome, Date.now() - t0, 'ms', /unusual traffic|tráfego incomum|captcha|não sou um robô/i.test(txt) ? '⚠️ captcha' : 'ok', res);
  } catch (e) { console.log(nome, 'ERRO', e.message.split('\n')[0]); }
  finally { await nav?.close(); }
}
