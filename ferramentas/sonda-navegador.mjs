// Sonda: Bing e DuckDuckGo num WebKit invisível com perfil próprio (guarda cookies como um Safari normal)
import { fileURLToPath } from 'node:url';
import { webkit } from 'playwright';
import path from 'node:path';
const perfil = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data', 'navegador-pesquisa');
const qs = process.argv.slice(2).length ? process.argv.slice(2) : ['claude code erro 401 OAuth token has expired como resolver', 'ollama qwen3 out of memory mac', 'previsão do tempo são paulo amanhã'];
const ctx = await webkit.launchPersistentContext(perfil, { headless: true, locale: 'pt-BR', viewport: { width: 1280, height: 900 } });
const p = await ctx.newPage();
for (const q of qs) {
  console.log('\n=== ' + q);
  for (const [nome, url, sel] of [
    ['bing', 'https://www.bing.com/search?setlang=pt-BR&q=' + encodeURIComponent(q), 'li.b_algo h2 a'],
    ['ddg', 'https://duckduckgo.com/?kl=br-pt&q=' + encodeURIComponent(q), 'a[data-testid="result-title-a"]'],
  ]) {
    const t0 = Date.now();
    try {
      await p.goto(url, { timeout: 15000, waitUntil: 'domcontentloaded' });
      await p.waitForSelector(sel, { timeout: 8000 }).catch(() => {});
      const r = await p.$$eval(sel, (as) => as.slice(0, 4).map((a) => a.innerText.trim().slice(0, 60) + ' | ' + a.href.slice(0, 60)));
      const txt = await p.evaluate(() => document.body.innerText.slice(0, 3000));
      console.log(' ' + nome, Date.now() - t0, 'ms', /captcha|bots use|challenge|robô|unusual/i.test(txt) ? '⚠️ desafio' : '', r.length, 'resultados');
      for (const x of r) console.log('   -', x);
    } catch (e) { console.log(' ' + nome, 'ERRO', e.message.split('\n')[0]); }
  }
}
await ctx.close();
