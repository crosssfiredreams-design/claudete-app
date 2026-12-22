// 🔎 Pesquisa por um WebKit invisível (igual a um Safari), com perfil próprio que guarda cookies.
// Pedidos "secos" (fetch) levam desafio de robô do Bing/DuckDuckGo/Google; pelo navegador passa.
// Fica em ferramentas/ porque o Playwright está instalado aqui.
import { fileURLToPath } from 'node:url';
import { webkit } from 'playwright';
import path from 'node:path';

const PERFIL = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data', 'navegador-pesquisa');
const DESAFIO = /captcha|bots use duckduckgo|unusual traffic|tráfego incomum|confirm this search was made by a human|não sou um robô/i;

let fila = Promise.resolve(); // um uso por vez (o perfil não pode ser aberto duas vezes)
function umPorVez(f) { const p = fila.then(f, f); fila = p.catch(() => {}); return p; }

function linkBing(h) {
  try {
    const u = new URL(h);
    if (u.hostname.endsWith('bing.com') && u.searchParams.get('u')) {
      const b = u.searchParams.get('u').replace(/^a1/, '').replace(/-/g, '+').replace(/_/g, '/');
      return Buffer.from(b, 'base64').toString('utf8');
    }
    return u.href;
  } catch { return null; }
}

const BUSCADORES = [
  {
    nome: 'Bing', url: (q) => 'https://www.bing.com/search?setlang=pt-BR&cc=BR&q=' + encodeURIComponent(q), sel: 'li.b_algo h2 a',
    ler: () => [...document.querySelectorAll('li.b_algo')].map((li) => {
      const a = li.querySelector('h2 a'); const p = li.querySelector('.b_caption p, p');
      return a && { titulo: a.innerText.trim(), url: a.href, resumo: (p?.innerText || '').trim() };
    }).filter(Boolean),
  },
  {
    nome: 'DuckDuckGo', url: (q) => 'https://duckduckgo.com/?kl=br-pt&q=' + encodeURIComponent(q), sel: 'a[data-testid="result-title-a"]',
    ler: () => [...document.querySelectorAll('article[data-testid="result"]')].map((r) => {
      const a = r.querySelector('a[data-testid="result-title-a"]'); const s = r.querySelector('[data-result="snippet"]');
      return a && { titulo: a.innerText.trim(), url: a.href, resumo: (s?.innerText || '').trim() };
    }).filter(Boolean),
  },
];

// lê o texto principal de uma página já aberta
const textoDaPagina = () => {
  for (const s of ['script', 'style', 'noscript', 'nav', 'header', 'footer', 'aside', 'form', 'iframe']) document.querySelectorAll(s).forEach((e) => e.remove());
  const el = document.querySelector('article') || document.querySelector('main') || document.body;
  return (el?.innerText || '').replace(/\n{3,}/g, '\n\n').trim();
};

// busca + lê as melhores páginas, tudo no mesmo navegador
export function pesquisarNavegador(q, { paginas = 3, maxTexto = 2500 } = {}) {
  return umPorVez(async () => {
    const ctx = await webkit.launchPersistentContext(PERFIL, { headless: true, locale: 'pt-BR', viewport: { width: 1280, height: 900 } });
    try {
      const p = await ctx.newPage();
      let buscador = '', resultados = [];
      const erros = [];
      for (const b of BUSCADORES) {
        try {
          await p.goto(b.url(q), { timeout: 15000, waitUntil: 'domcontentloaded' });
          await p.waitForSelector(b.sel, { timeout: 8000 }).catch(() => {});
          const lista = (await p.evaluate(b.ler)).map((x) => ({ ...x, url: b.nome === 'Bing' ? linkBing(x.url) : x.url, resumo: x.resumo.slice(0, 300) }))
            .filter((x) => x.url && /^https?:/.test(x.url));
          if (lista.length) { buscador = b.nome; resultados = lista.filter((x, i, a) => a.findIndex((y) => y.url === x.url) === i).slice(0, 8); break; }
          const txt = await p.evaluate(() => document.body.innerText.slice(0, 3000));
          erros.push(b.nome + (DESAFIO.test(txt) ? ': pediu prova de humano' : ': nenhum resultado'));
        } catch (e) { erros.push(b.nome + ': ' + e.message.split('\n')[0]); }
      }
      if (!resultados.length) throw new Error(erros.join('; '));

      // abre as primeiras páginas em paralelo e pega o texto (para em `paginas` boas)
      const abrir = async (r) => {
        const pg = await ctx.newPage();
        try {
          await pg.goto(r.url, { timeout: 12000, waitUntil: 'domcontentloaded' });
          await pg.waitForTimeout(800);
          const t = await pg.evaluate(textoDaPagina);
          return DESAFIO.test(t.slice(0, 2000)) ? '' : t.slice(0, maxTexto);
        } catch { return ''; } finally { await pg.close().catch(() => {}); }
      };
      const textos = await Promise.all(resultados.slice(0, paginas + 2).map(abrir));
      let boas = 0;
      const fontes = resultados.map((r, i) => {
        const texto = textos[i] && textos[i].length > 200 && boas < paginas ? (boas++, textos[i]) : '';
        return { ...r, texto };
      });
      return { buscador, fontes };
    } finally { await ctx.close().catch(() => {}); }
  });
}
