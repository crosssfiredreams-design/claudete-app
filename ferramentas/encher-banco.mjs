// 🖼️ Deixa o banco de fotos do papo rápido abastecido com temas comuns. Uso: node encher-banco.mjs   (rodar de novo só busca o que falta)
// Pede tudo em lotes (25 temas por pedido), como a Wikipédia recomenda, e respeita o tempo que ela manda esperar.
import { chave, pedir, baixar, guardar, noBanco, catalogo, imagemErrada, maiuscula, APELIDOS, paginaDe, ehFoto } from '../imagens.mjs';
const TEMAS = `gato, cachorro, cavalo, vaca, porco, galinha, pato, coelho, rato, leão, tigre, elefante, girafa, zebra, macaco, urso, lobo, raposa, cobra, jacaré, tartaruga, sapo, tubarão, baleia, golfinho, polvo, peixe, borboleta, abelha, formiga, aranha, coruja, águia, papagaio, arara, pinguim, camelo, canguru, panda, onça-pintada, capivara, dinossauro, tiranossauro,
carro, moto, caminhão, ônibus, trem, metrô, avião, helicóptero, foguete, bicicleta, navio, barco, submarino, caravela, trator, ambulância, motor, roda,
casa, castelo, prédio, ponte, igreja, paróquia, farol, escola, hospital, estádio, fazenda, praia, montanha, vulcão, floresta, deserto, rio, cachoeira, ilha, caverna, oceano, neve, arco-íris, tempestade, raio, furacão, terremoto,
sol, lua, Terra, Marte, Júpiter, Saturno, estrela, galáxia, buraco negro, Via Láctea, Sistema Solar, astronauta, telescópio, satélite,
coração humano, cérebro, pulmão, estômago, esqueleto, olho humano, DNA, célula, bactéria, vírus,
maçã, banana, laranja, morango, uva, abacaxi, melancia, tomate, cenoura, batata, milho, arroz, feijão, pão, queijo, pizza, hambúrguer, sushi, bolo, chocolate, café, sorvete, ovo, leite, mel, açúcar,
árvore, flor, rosa, girassol, cacto, cogumelo,
computador, celular, televisão, câmera fotográfica, microfone, fone de ouvido, relógio, livro, robô, lâmpada, guitarra, violão, piano, bateria, violino, bola de futebol, espada, coroa, moeda, chave, telefone, teclado, impressora 3D, drone,
Torre Eiffel, Cristo Redentor, Pão de Açúcar, Estátua da Liberdade, Coliseu, Muralha da China, pirâmide, Machu Picchu, Taj Mahal, Big Ben, Amazônia, Cataratas do Iguaçu, Brasília, Rio de Janeiro, São Paulo, Nova Iorque, Paris, Tóquio,
Pedro Álvares Cabral, Cristóvão Colombo, Leonardo da Vinci, Albert Einstein, Santos Dumont, Dom Pedro II, Napoleão Bonaparte, Cleópatra, Isaac Newton, Mona Lisa,
pirata, cavaleiro, múmia, samurai, dragão, bruxa, vampiro, palhaço, futebol, basquete, surfe, xadrez`.split(',').map((t) => t.trim()).filter(Boolean);
// quando a foto padrão não serve: a página certa ou o arquivo certo (conferido no olho com testes/folha-banco.mjs)
const PAGINA = { flor: 'Tulipa', cacto: 'Carnegiea gigantea', pirata: 'Barba Negra', 'pirâmide': 'Pirâmide de Quéops', moeda: 'Moedas de euro', aranha: 'Araneus diadematus' };
const ARQUIVO = { porco: 'Sow_with_piglet.jpg', barco: 'Fishing_boat_ORL-3_Gdynia_Poland_2003_ubt.JPG', 'violão': 'Classical_Guitar_two_views.jpg', abacaxi: 'Pineapple_and_cross_section.jpg', batata: 'Patates.jpg' };
if (process.argv[2] === 'limpar') { for (const i of catalogo()) if (/^(o|a|os|as) /i.test(i.titulo)) { imagemErrada(i.arquivo); console.log('tirei:', i.titulo); } process.exit(); }
const CALMA = 65000, faltam = TEMAS.filter((t) => !noBanco(t)), nao = [], sob = (n) => String(n).replace(/ /g, '_');
console.log(TEMAS.length - faltam.length, 'já tinha; buscando', faltam.length);
async function json(u) { const r = await pedir(u, CALMA); if (!r.ok) throw new Error(new URL(u).host + ' respondeu ' + r.status); return r.json(); }
const nomeDe = (t) => PAGINA[t] || APELIDOS[chave(t)] || null;
for (let n = 0; n < faltam.length; n += 25) {
  const lote = faltam.slice(n, n + 25), titulos = [...new Set(lote.flatMap((t) => (nomeDe(t) ? [nomeDe(t)] : [t, maiuscula(t)])))];
  const { query } = await json('https://pt.wikipedia.org/w/api.php?' + new URLSearchParams({ action: 'query', format: 'json', prop: 'pageimages|pageprops', ppprop: 'disambiguation|wikibase_item', piprop: 'name', pilimit: 50, titles: titulos.slice(0, 50).join('|'), redirects: 1 }));
  const para = new Map([...(query.normalized || []), ...(query.redirects || [])].map((x) => [x.from, x.to])), paginas = new Map(Object.values(query.pages).map((p) => [p.title, p]));
  const pagina = (t) => { for (let k = nomeDe(t) || t, v = 0; v < 2; k = maiuscula(t), v++) { for (let i = 0; i < 4 && para.has(k); i++) k = para.get(k); const p = paginas.get(k); if (p && !('missing' in p) && !(p.pageprops && 'disambiguation' in p.pageprops)) return p; } return null; };
  const itens = lote.map((t) => ({ t, p: pagina(t) })), ids = [...new Set(itens.map((x) => x.p?.pageprops?.wikibase_item).filter(Boolean))], dedo = new Map();
  if (ids.length) try { // a foto escolhida a dedo de cada assunto, todas num pedido só
    const d = await json('https://query.wikidata.org/sparql?' + new URLSearchParams({ format: 'json', query: `SELECT ?i ?f WHERE { VALUES ?i { ${ids.map((q) => 'wd:' + q).join(' ')} } ?i wdt:P18 ?f }` }));
    for (const b of d.results.bindings) { const q = b.i.value.split('/').pop(), f = sob(decodeURIComponent(b.f.value.split('/').pop())); if (ehFoto(f)) dedo.set(q, [...(dedo.get(q) || []), f]); }
  } catch (e) { console.log('sem Wikidata neste lote:', e.message); }
  const ruins = new Set(catalogo.ruins());
  for (const x of itens) x.f = ARQUIVO[x.t] || [...(dedo.get(x.p?.pageprops?.wikibase_item) || []), x.p?.pageimage].find((f) => f && !ruins.has(sob(f)));
  const com = itens.filter((x) => x.f), fotos = com.length ? (await json('https://commons.wikimedia.org/w/api.php?' + new URLSearchParams({ action: 'query', format: 'json', prop: 'imageinfo', iiprop: 'url', iiurlwidth: 960, titles: com.map((x) => 'File:' + x.f).join('|') }))).query.pages : {};
  const url = new Map(Object.values(fotos).map((p) => [sob(p.title.replace(/^[^:]+:/, '')), p.imageinfo?.[0]?.thumburl]));
  for (const x of itens) {
    const u = x.f && url.get(sob(x.f)); let i = null;
    if (u) try { const a = await baixar(u, { titulo: ARQUIVO[x.t] || !x.p ? maiuscula(x.t) : x.p.title, original: sob(x.f), de: 'Wikipédia', fonte: paginaDe(x.p?.title || x.t), paciencia: CALMA }); i = a && guardar(x.t, a); } catch (e) { console.log(x.t, e.message); }
    if (!i) nao.push(x.t); console.log(i ? `${x.t} → ${i.titulo} · ${x.f}` : `${x.t} → NADA (${x.p?.title || 'sem página'}, ${x.f || 'sem foto'})`);
    await new Promise((r) => setTimeout(r, 700));
  }
}
console.log(`\n${TEMAS.length - nao.length} de ${TEMAS.length}. Faltou: ${nao.join(', ') || 'nada'}`);
