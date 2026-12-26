// 🖼️ Banco de imagens do papo rápido: a foto que ele mostra enquanto explica. Primeiro procura no banco (funciona sem internet);
// se não tiver, busca na Wikipédia e depois no Openverse (grátis) e guarda para a próxima. Para a internet vai SÓ o tema ("caravela"), nada da pessoa.
// O banco é da pessoa: fica fora da pasta do programa e não entra nas atualizações.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { CONFIG_DIR } from './sistema.mjs';
import { resolver } from './pasta.mjs';

const LIMITE = Number(process.env.CLAUDETE_TESTE_BANCO) || 300e6, MAIOR = 4e6, PRAZO = 8000; // cheio: sai a imagem menos usada
const QUEM = { 'User-Agent': 'app-de-conversa/1.0' };
const TIPOS = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };
export const FOTO = /^[a-f0-9]{16}\.(jpg|png|webp)$/;

// onde guardar (a 1ª é a principal) e onde mais procurar
function pastas() {
  const reserva = path.join(CONFIG_DIR, 'banco-imagens'); if (process.env.CLAUDETE_CONFIG_DIR) return [reserva]; // testes não mexem no banco de verdade
  const lista = [], r = resolver();
  if (r.escolhida && r.pronta) lista.push(path.join(r.workdir, 'banco-imagens'));
  return [...lista, reserva];
}
const ler = (dir) => { try { const c = JSON.parse(fs.readFileSync(path.join(dir, 'catalogo.json'), 'utf8')); return { itens: c.itens || [], ruins: c.ruins || [] }; } catch { return { itens: [], ruins: [] }; } };
function gravar(dir, c) {
  fs.mkdirSync(dir, { recursive: true }); const f = path.join(dir, 'catalogo.json');
  fs.writeFileSync(f + '.novo', JSON.stringify(c, null, 1)); fs.renameSync(f + '.novo', f);
}

const VAZIAS = new Set('a o as os um uma de da do das dos e em na no nas nos com para por foto imagem'.split(' '));
const palavras = (t) => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter((p) => p && !VAZIAS.has(p)).map((p) => (p.length > 3 ? p.replace(/s$/, '') : p));
export const chave = (t) => palavras(t).join(' ');

// nomes do dia a dia que na Wikipédia caem em outro assunto
// (a chave vai sem acento e sem o "s" do fim, como em palavras())
export const APELIDOS = { moto: 'Motocicleta', celular: 'Telefone celular', raio: 'Relâmpago', panda: 'Panda-gigante', foguete: 'Foguete espacial', motor: 'Motor V8',
  marte: 'Marte (planeta)', jupiter: 'Júpiter (planeta)', saturno: 'Saturno (planeta)', venu: 'Vénus (planeta)', mercurio: 'Mercúrio (planeta)', netuno: 'Neptuno (planeta)', satelite: 'Satélite artificial', lampada: 'Lâmpada incandescente',
  bateria: 'Bateria (instrumento musical)', coroa: 'Coroa (monarquia)', teclado: 'Teclado (informática)', 'dom pedro ii': 'Pedro II do Brasil', 'dom pedro i': 'Pedro I do Brasil', guitarra: 'Guitarra elétrica', esqueleto: 'Esqueleto humano', cerebro: 'Cérebro humano', raposa: 'Raposa-vermelha' };
export function noBanco(tema, solto) {
  const k = chave(tema), ps = palavras(tema); if (!k) return null;
  for (const dir of pastas()) {
    const c = ler(dir), existe = (i) => fs.existsSync(path.join(dir, i.arquivo));
    const i = c.itens.find((i) => (i.temas.includes(k) || chave(i.titulo) === k) && existe(i))
      || (solto && c.itens.find((i) => { const tem = new Set([...i.temas.join(' ').split(' '), ...palavras(i.titulo)]); return ps.every((p) => tem.has(p)) && existe(i); }));
    if (!i) continue;
    i.usos++; i.ultimo = Date.now(); try { gravar(dir, c); } catch {}
    return i;
  }
  return null;
}

// servidor ocupado ou pedidos demais (429): se ele pede pouco tempo, espera e tenta de novo; se pede muito, para de pedir até lá (o limite é de uns 10 por minuto)
const pausas = new Map();
export async function pedir(u, paciencia = 4000) {
  const casa = new URL(u).host;
  for (let i = 0; ; i++) {
    const falta = (pausas.get(casa) || 0) - Date.now(); if (falta > paciencia) throw new Error(`${casa} pediu para esperar ${Math.ceil(falta / 1000)} s`);
    if (falta > 0) await new Promise((ok) => setTimeout(ok, falta));
    const r = await fetch(u, { headers: QUEM, signal: AbortSignal.timeout(PRAZO) });
    if (r.ok || i === 2 || ![429, 502, 503].includes(r.status)) return r;
    r.body?.cancel().catch(() => {}); pausas.set(casa, Date.now() + (Number(r.headers.get('retry-after')) * 1000 || 1000 * (i + 1)));
  }
}
export async function baixar(u, resto) {
  const f = await pedir(u, resto.paciencia), ext = TIPOS[(f.headers.get('content-type') || '').split(';')[0]];
  if (!f.ok || !ext || Number(f.headers.get('content-length')) > MAIOR) { f.body?.cancel().catch(() => {}); return null; }
  const dados = Buffer.from(await f.arrayBuffer()); return dados.length && dados.length <= MAIOR ? { dados, ext, ...resto } : null;
}
export const maiuscula = (t) => t.replace(/(^|\s)(\S)(\S*)/g, (x, a, b, c) => (a && VAZIAS.has((b + c).toLowerCase()) ? x : a + b.toUpperCase() + c));
const NOME_DE_OBRA = /^(o|a|os|as) /i; // "O Carro" é uma carta de tarô, não um carro
async function naWikipedia(tema, ruins) {
  const pedidas = palavras(tema), api = async (q) => {
    const r = await pedir('https://pt.wikipedia.org/w/api.php?' + new URLSearchParams({ action: 'query', format: 'json', prop: 'pageimages|pageprops', ppprop: 'disambiguation|wikibase_item', piprop: 'thumbnail|name', pithumbsize: 960, ...q }));
    if (!r.ok) throw new Error('a Wikipédia respondeu ' + r.status);
    return Object.values((await r.json()).query?.pages || {}).filter((p) => p.thumbnail && !(p.pageprops && 'disambiguation' in p.pageprops)).sort((a, b) => (a.index || 0) - (b.index || 0));
  };
  // 1º a página com esse nome, seguindo os apelidos dela: "carro" → Automóvel, "cachorro" → Cão
  let p = (await api({ titles: APELIDOS[pedidas.join(' ')] || [...new Set([tema, maiuscula(tema)])].join('|'), redirects: 1 }))[0];
  if (!p) {
    const achadas = (await api({ generator: 'search', gsrlimit: 5, gsrsearch: tema })).filter((p) => !NOME_DE_OBRA.test(p.title));
    // só mostra se o título combina com o tema: imagem errada atrapalha mais do que nenhuma
    // palavra a mais no título muda o assunto ("Instituto Cristóvão Colombo", "Caravela-portuguesa", que é um bicho)
    const combina = (p) => { const t = palavras(p.title); return t.length && t.every((x) => pedidas.includes(x)) ? new Set(t).size / new Set(pedidas).size : 0; };
    p = achadas.find((p) => chave(p.title) === pedidas.join(' ')) || achadas.find((p) => combina(p) >= 0.6);
  }
  if (!p) return null;
  // a foto do Wikidata é escolhida a dedo para representar o assunto; a da página às vezes é uma placa ou um desenho
  const dedo = await escolhida(p.pageprops?.wikibase_item, ruins).catch(() => null), resto = { titulo: p.title, de: 'Wikipédia', fonte: paginaDe(p.title) };
  if (dedo) { const a = await baixar('https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(dedo) + '?width=960', { ...resto, original: dedo }).catch(() => null); if (a) return a; }
  if (ruins.has(p.pageimage) || !/^https:\/\/([\w-]+\.)*wikimedia\.org\//.test(p.thumbnail.source)) return null;
  return baixar(p.thumbnail.source, { ...resto, original: p.pageimage });
}
export const paginaDe = (titulo) => 'https://pt.wikipedia.org/wiki/' + encodeURIComponent(titulo.replace(/ /g, '_'));
export const ehFoto = (nome) => /\.(jpe?g|webp)$/i.test(nome);
async function escolhida(q, ruins) {
  if (!/^Q\d+$/.test(q || '')) return null;
  const r = await pedir('https://www.wikidata.org/w/api.php?' + new URLSearchParams({ action: 'wbgetclaims', format: 'json', entity: q, property: 'P18' }), 1500); if (!r.ok) return null;
  const c = (await r.json()).claims?.P18 || [], nomes = c.filter((x) => x.rank !== 'deprecated').sort((a, b) => (b.rank === 'preferred') - (a.rank === 'preferred')).map((x) => String(x.mainsnak?.datavalue?.value || '').replace(/ /g, '_'));
  return nomes.find((n) => ehFoto(n) && !ruins.has(n)) || null;
}
// 2ª fonte, também grátis: Openverse (fotos livres). Só vale se TODAS as palavras do tema estiverem no título da foto,
// e nunca para palavra solta: o título é de quem postou ("Lobo" era uma praia, "Vaca" uma pessoa com uma placa)
async function naOpenverse(tema, ruins) {
  const pedidas = palavras(tema); if (pedidas.length < 2) return null;
  const r = await pedir('https://api.openverse.org/v1/images/?' + new URLSearchParams({ q: tema, page_size: 20, mature: false, category: 'photograph' })); if (!r.ok) throw new Error('o Openverse respondeu ' + r.status);
  const f = ((await r.json()).results || []).find((x) => { const t = palavras(x.title || ''); return /^[\w-]{30,40}$/.test(x.id) && !ruins.has(x.id) && t.length <= pedidas.length + 2 && pedidas.every((p) => t.includes(p)); });
  return f ? baixar(`https://api.openverse.org/v1/images/${f.id}/thumb/`, { titulo: tema[0].toUpperCase() + tema.slice(1), original: f.id, de: [f.creator, 'Openverse'].filter(Boolean).join(', ').slice(0, 60), fonte: String(f.foreign_landing_url || ''), licenca: f.license }) : null;
}

export function guardar(tema, a) {
  const arquivo = crypto.createHash('sha256').update(a.dados).digest('hex').slice(0, 16) + '.' + a.ext, k = chave(tema);
  for (const dir of pastas()) try { // disco cheio ou desligado: usa a próxima pasta
    const c = ler(dir); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, arquivo), a.dados);
    let i = c.itens.find((x) => x.arquivo === arquivo);
    if (i) { if (!i.temas.includes(k)) i.temas.push(k); i.usos++; i.ultimo = Date.now(); }
    else c.itens.push(i = { arquivo, temas: [k], titulo: a.titulo, original: a.original, de: a.de, fonte: a.fonte, licenca: a.licenca, quando: Date.now(), ultimo: Date.now(), usos: 1, tam: a.dados.length });
    let total = c.itens.reduce((s, x) => s + x.tam, 0);
    for (const v of c.itens.filter((x) => x !== i).sort((x, y) => x.usos - y.usos || x.ultimo - y.ultimo)) { if (total <= LIMITE) break; total -= v.tam; c.itens.splice(c.itens.indexOf(v), 1); fs.rmSync(path.join(dir, v.arquivo), { force: true }); }
    gravar(dir, c); return i;
  } catch (e) { console.log('[imagens] não guardei em', dir, '-', e.message); }
  return null;
}

// { arquivo, titulo, fonte } ou null (nesse caso a conversa segue sem foto)
export async function imagemDoTema(bruto, temNet) {
  const tema = String(bruto || '').replace(/\S*[@/\\]\S*|\d{5,}/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 60); // nada de e-mail, link, caminho ou número comprido
  if (!palavras(tema).length) return null;
  const pronta = noBanco(tema, !temNet); if (pronta) return { ...pronta, doBanco: true };
  if (!temNet) return null;
  const ruins = new Set(pastas().flatMap((d) => ler(d).ruins));
  for (const buscar of [naWikipedia, naOpenverse]) try { const a = await buscar(tema, ruins); if (a) return guardar(tema, a); } catch (e) { console.log('[imagens]', String(e.message).slice(0, 120)); }
  return noBanco(tema, true);
}
export const catalogo = () => pastas().flatMap((d) => ler(d).itens.map((i) => ({ ...i, caminho: path.join(d, i.arquivo) })));
catalogo.ruins = () => pastas().flatMap((d) => ler(d).ruins);
export function arquivoDaFoto(nome) { return FOTO.test(nome) ? pastas().map((d) => path.join(d, nome)).find((f) => fs.existsSync(f)) || null : null; }
// "essa imagem está errada": apaga e não usa de novo
export function imagemErrada(nome) {
  if (!FOTO.test(nome)) return false; let tirou = false;
  for (const dir of pastas()) {
    const c = ler(dir), i = c.itens.find((x) => x.arquivo === nome); if (!i) continue;
    c.itens = c.itens.filter((x) => x !== i); if (i.original) c.ruins.push(i.original); gravar(dir, c); fs.rmSync(path.join(dir, nome), { force: true }); tirou = true;
  }
  return tirou;
}
