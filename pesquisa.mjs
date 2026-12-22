// 🔎 Pesquisa na internet para o cérebro reserva (Ollama), sem conta e sem chave.
// 1º: navegador invisível (ferramentas/pesquisa-navegador.mjs) no Bing → DuckDuckGo.
// Reserva (instalação sem o navegador invisível): pedido simples no Bing → DuckDuckGo Lite → Wikipédia. Sem navegador o Bing
// às vezes responde só à primeira palavra da pergunta: por isso resultado que não combina com ela é jogado fora.
// O Google pede captcha até no navegador invisível, por isso não é usado.
// Só a PERGUNTA vai pro buscador: e-mails, telefones e números longos são apagados antes.

const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15';
const CAB = { 'User-Agent': UA, 'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.6' };

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', '#39': "'", '#x27': "'", hellip: '…', ndash: '–', mdash: '—' };
const desfazer = (s) => String(s || '')
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
  .replace(/&([a-z0-9#]+);/gi, (m, n) => ENT[n.toLowerCase()] ?? m);
const semTags = (s) => desfazer(String(s || '').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim();

// tira dados pessoais da busca
export const limparBusca = (q) => String(q || '')
  .replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, ' ')
  .replace(/sk-ant-[\w-]+/g, ' ')
  .replace(/\+?\(?\d[\d\s().-]{8,}\d/g, ' ')
  .replace(/\s+/g, ' ').trim().slice(0, 200);

// ---------- buscadores ----------
function linkBing(h) {
  // links do Bing às vezes vêm "embrulhados": bing.com/ck/a?...&u=a1<base64>
  try {
    const u = new URL(desfazer(h));
    if (u.hostname.endsWith('bing.com') && u.searchParams.get('u')) {
      const b = u.searchParams.get('u').replace(/^a1/, '').replace(/-/g, '+').replace(/_/g, '/');
      return Buffer.from(b, 'base64').toString('utf8');
    }
    return u.href;
  } catch { return null; }
}

async function bing(q) {
  const r = await fetch('https://www.bing.com/search?setlang=pt-BR&cc=BR&q=' + encodeURIComponent(q), { headers: CAB, signal: AbortSignal.timeout(10000) });
  if (!r.ok) throw new Error('Bing respondeu ' + r.status);
  const h = await r.text();
  const out = [];
  for (const bloco of h.split('<li class="b_algo"').slice(1)) {
    const a = bloco.match(/<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/);
    if (!a) continue;
    const url = linkBing(a[1]);
    if (!url || !/^https?:/.test(url)) continue;
    const p = bloco.match(/<p[^>]*>([\s\S]*?)<\/p>/) || bloco.match(/class="b_lineclamp\d*"[^>]*>([\s\S]*?)<\/(?:p|div)>/);
    out.push({ titulo: semTags(a[2]), url, resumo: semTags(p?.[1] || '').slice(0, 300) });
  }
  return out;
}

async function ddgLite(q) {
  const r = await fetch('https://lite.duckduckgo.com/lite/?kl=br-pt&q=' + encodeURIComponent(q), { headers: CAB, signal: AbortSignal.timeout(10000) });
  if (!r.ok) throw new Error('DuckDuckGo respondeu ' + r.status);
  const h = await r.text();
  const links = [...h.matchAll(/<a[^>]+href="([^"]+)"[^>]*class=['"]result-link['"][^>]*>([\s\S]*?)<\/a>/g)];
  const resumos = [...h.matchAll(/class=['"]result-snippet['"][^>]*>([\s\S]*?)<\/td>/g)].map((m) => semTags(m[1]));
  return links.map((m, i) => {
    let url = desfazer(m[1]);
    const ud = url.match(/[?&]uddg=([^&]+)/); if (ud) url = decodeURIComponent(ud[1]);
    if (url.startsWith('//')) url = 'https:' + url;
    return { titulo: semTags(m[2]), url, resumo: (resumos[i] || '').slice(0, 300) };
  }).filter((x) => /^https?:/.test(x.url) && !/duckduckgo\.com\/y\.js|\/\/duckduckgo\.com\/l/.test(x.url));
}

// Wikipédia: acesso oficial, sem chave
async function wikipedia(q) {
  const r = await fetch('https://pt.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch=' + encodeURIComponent(q), { headers: { 'User-Agent': 'app-de-conversa/1.0' }, signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error('Wikipédia respondeu ' + r.status);
  return ((await r.json()).query?.search || []).map((x) => ({ titulo: x.title + ' – Wikipédia', url: 'https://pt.wikipedia.org/wiki/' + encodeURIComponent(x.title.replace(/ /g, '_')), resumo: semTags(x.snippet).slice(0, 300) }));
}

// o resultado fala mesmo do que foi perguntado? (60% das palavras importantes)
const simples = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const COMUNS = new Set('que qual quais como para por com sem dos das nos nas uma uns umas seu sua foi sao ser tem ter the and for how what'.split(' '));
export function combina(q, x) {
  const ps = [...new Set(simples(q).match(/[a-z0-9]+/g) || [])].filter((p) => (p.length > 2 || /\d/.test(p)) && !COMUNS.has(p));
  const t = simples(`${x.titulo} ${x.resumo} ${x.url}`);
  return ps.filter((p) => t.includes(p.length > 5 ? p.slice(0, -1) : p)).length >= Math.ceil(ps.length * 0.6);
}

export { bing as _bing, ddgLite as _ddgLite }; // usados pelos testes

export async function buscar(q) {
  const erros = [];
  for (const [nome, f] of [['Bing', bing], ['DuckDuckGo', ddgLite], ['Wikipédia', wikipedia]]) {
    try {
      const r = (await f(q)).filter((x, i, a) => a.findIndex((y) => y.url === x.url) === i && combina(q, x));
      if (r.length >= (nome === 'Wikipédia' ? 1 : 2)) return { buscador: nome, resultados: r.slice(0, 8) };
      erros.push(nome + ': nada sobre isso');
    } catch (e) { erros.push(nome + ': ' + e.message); }
  }
  throw new Error('a pesquisa não funcionou (' + erros.join('; ') + ')');
}

// ---------- ler o texto de uma página ----------
export async function lerPagina(url, max = 2500) {
  const r = await fetch(url, { headers: CAB, signal: AbortSignal.timeout(8000), redirect: 'follow' });
  if (!r.ok) throw new Error('página respondeu ' + r.status);
  if (!/text\/html|text\/plain/.test(r.headers.get('content-type') || '')) throw new Error('não é página de texto');
  let h = '';
  const dec = new TextDecoder();
  for await (const p of r.body) { h += dec.decode(p, { stream: true }); if (h.length > 1_500_000) break; }
  h = h.replace(/<(script|style|noscript|svg|nav|header|footer|aside|form|iframe)[\s\S]*?<\/\1>/gi, ' ')
       .replace(/<!--[\s\S]*?-->/g, ' ');
  const corpo = h.match(/<(article|main)[\s\S]*?<\/\1>/i)?.[0] || h;
  const txt = semTags(corpo.replace(/<\/(p|div|li|h\d|br|tr|pre)>/gi, '\n'));
  return txt.slice(0, max);
}

const montar = (q, buscador, fontes) => ({
  busca: q, buscador, fontes,
  contexto: fontes.map((f, i) => `[${i + 1}] ${f.titulo}\n${f.url}\nResumo: ${f.resumo}${f.texto ? '\nTrecho da página: ' + f.texto : ''}`).join('\n\n'),
});

// ---------- tudo junto: busca + lê as 3 melhores páginas ----------
// 1º pelo navegador invisível (não leva desafio de robô); se ele falhar, pelo pedido simples.
export async function pesquisar(pergunta, { paginas = 3 } = {}) {
  const q = limparBusca(pergunta);
  if (!q) throw new Error('nada pra pesquisar');
  let erroNav = '';
  try {
    const { pesquisarNavegador } = await import('./ferramentas/pesquisa-navegador.mjs');
    const r = await pesquisarNavegador(q, { paginas });
    return montar(q, r.buscador + ' (navegador)', r.fontes);
  } catch (e) { erroNav = e.message; }
  let buscador, resultados;
  try { ({ buscador, resultados } = await buscar(q)); }
  catch (e) { console.log('[pesquisa] navegador:', erroNav.split('\n')[0]); throw e; }
  const lidas = await Promise.all(resultados.slice(0, paginas + 2).map((r) => lerPagina(r.url).then((t) => t, () => '')));
  const fontes = [];
  for (let i = 0; i < resultados.length && fontes.length < 6; i++) {
    const texto = lidas[i] && fontes.filter((f) => f.texto).length < paginas ? lidas[i] : '';
    fontes.push({ ...resultados[i], texto });
  }
  return montar(q, buscador, fontes);
}
