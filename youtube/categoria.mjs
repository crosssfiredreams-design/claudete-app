// Categoria do vídeo (Mostrar mais → Categoria).
//   node categoria.mjs ver @arroba <id>                      mostra a categoria e a foto (não salva)
//   node categoria.mjs por @arroba "Educação" <id> [<id>…]   troca SÓ a categoria, salva e confere reabrindo cada vídeo
//   node categoria.mjs por @arroba "Educação" programados    idem, em todos os Shorts programados da última lista guardada
// O studio.mjs usa porCategoria() no envio.
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { conectarOpera } from './navegador.mjs';
import { trocarCanal } from './trocar_canal.mjs';
import { canalPadrao, lerListas, travar } from './lista_de_canais.mjs';

const limpo = (s) => String(s || '').replace(/\s+/g, ' ').trim();
const caixa = (p, dentro) => p.locator(`${dentro} ytcp-form-select#category`).first();
const lerCategoria = async (p, dentro) => limpo(await caixa(p, dentro).locator('ytcp-dropdown-trigger, ytcp-text-dropdown-trigger').first().innerText());

// escolhe a categoria na tela aberta (não salva); dentro = a janela de envio ou a página do vídeo
export async function porCategoria(p, nome, dentro = 'ytcp-uploads-dialog') {
  await caixa(p, dentro).scrollIntoViewIfNeeded({ timeout: 10000 });
  if (!(await lerCategoria(p, dentro)).endsWith(nome)) {
    await caixa(p, dentro).locator('ytcp-dropdown-trigger, ytcp-text-dropdown-trigger').first().click({ timeout: 8000 });
    await p.locator('tp-yt-paper-item').filter({ visible: true }).filter({ hasText: new RegExp(`^\\s*${nome}\\s*$`) }).first().click({ timeout: 8000 });
    await p.waitForTimeout(500);
  }
  const ficou = await lerCategoria(p, dentro);
  if (!ficou.endsWith(nome)) throw new Error(`a categoria ficou "${ficou}", não "${nome}"`);
}

const PAG = 'ytcp-video-metadata-editor';
async function abrir(p, id) {
  await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'domcontentloaded' });
  await p.locator('#title-textarea #textbox').first().waitFor({ timeout: 40000 });
  const mais = p.locator('ytcp-button#toggle-button').first();
  await mais.waitFor({ timeout: 15000 });
  await p.waitForTimeout(1500);
  if (/Mostrar mais/i.test(await mais.textContent())) await mais.click();
  await caixa(p, PAG).waitFor({ state: 'visible', timeout: 10000 });
  await p.waitForTimeout(700);
}
// tudo o que NÃO pode mudar
const resto = async (p) => JSON.stringify({
  titulo: limpo(await p.locator('#title-textarea #textbox').first().textContent()),
  descricao: limpo(await p.locator('#description-textarea #textbox').first().textContent()),
  tags: (await p.locator('#tags-container ytcp-chip').allTextContents()).map(limpo),
  publico: await p.locator('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').first().getAttribute('aria-checked'),
  quando: limpo(await p.locator('ytcp-video-metadata-visibility').first().innerText()),
});

async function principal([cmd, arroba, ...r]) {
  if (!['ver', 'por'].includes(cmd) || !r.length || (cmd === 'por' && !r[1])) throw new Error('Uso: ver @arroba <id> | por @arroba "Categoria" <ids…|programados>');
  const nome = cmd === 'por' ? r.shift() : '';
  const ids = r[0] === 'programados' ? (lerListas()[arroba]?.videos || []).filter((v) => v.tipo === 'short' && v.vis === 'Programado').map((v) => v.id).reverse() : r;
  travar('ajustando a categoria');
  const b = await conectarOpera();
  let p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com')) || await b.contexts()[0].newPage(), ruins = 0;
  try {
    const c = await trocarCanal(p, arroba); p = c.pagina;
    console.log(`📺 ${c.nome}: ${ids.length} vídeo(s)`);
    for (const [i, id] of ids.entries()) {
      try {
        await abrir(p, id);
        const antes = await resto(p), era = await lerCategoria(p, PAG);
        if (cmd === 'por' && !era.endsWith(nome)) {
          await porCategoria(p, nome, PAG);
          // só sai da página depois que o YouTube responder que gravou
          const gravou = p.waitForResponse((x) => /metadata_update/.test(x.url()), { timeout: 30000 });
          gravou.catch(() => {});
          await p.locator('ytcp-button#save').first().click({ timeout: 8000 });
          const resp = await gravou, corpo = await resp.text().catch(() => '');
          if (!resp.ok() || /UPDATE_FAILED|"error"/.test(corpo)) throw new Error('o YouTube recusou: ' + resp.status());
          await p.waitForTimeout(2000);
          await abrir(p, id);
        }
        const agora = await lerCategoria(p, PAG), depois = await resto(p);
        if (cmd === 'por' && !agora.endsWith(nome)) throw new Error('não salvou: ' + agora);
        if (antes !== depois) throw new Error(`mudou outra coisa!\n   antes:  ${antes}\n   depois: ${depois}`);
        const d = JSON.parse(depois);
        console.log(`✅ ${i + 1}/${ids.length} ${id} ${era} → ${agora} · ${d.quando} · ${d.tags.length} tags · ${d.titulo}`);
      } catch (e) {
        ruins++; console.log(`❌ ${id} ${e.message.split('\n').slice(0, 3).join('\n')}`);
        if (ruins >= 3 || /mudou outra coisa/.test(e.message)) throw new Error('parei para não estragar nada');
      }
    }
    await caixa(p, PAG).scrollIntoViewIfNeeded().catch(() => {});
    await p.screenshot({ path: fileURLToPath(new URL('./categoria.png', import.meta.url)) });
  } catch (e) { ruins++; console.log('❌ ' + e.message.split('\n')[0]); } finally {
    if (canalPadrao()) await trocarCanal(p, canalPadrao()).catch(() => {});
    await b.close().catch(() => {});
  }
  console.log(ruins ? `⚠️ ${ruins} problema(s)` : '🏁 tudo certo');
  process.exit(ruins ? 1 : 0);
}
if (path.resolve(process.argv[1] || '') === fileURLToPath(import.meta.url)) await principal(process.argv.slice(2)).catch((e) => { console.log('❌ ' + e.message); process.exit(1); });
