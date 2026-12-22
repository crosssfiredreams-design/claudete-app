// Ajusta vídeos já enviados: playlist + tags, e salva. Confere depois.
// node ajustar.mjs <ajustes.json>   ajustes.json = [{ id, titulo, playlist, tags: [..] }]
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const lista = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
p.setDefaultTimeout(30000);

async function abrir(id) {
  // o Studio às vezes troca a navegação no meio (ERR_ABORTED); tolera e espera o formulário
  await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'domcontentloaded' }).catch(async (e) => {
    console.log('   (aviso ao abrir: ' + e.message.split('\n')[0] + ' — tentando de novo)');
    await esperar(3000);
    await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'commit' }).catch(() => {});
  });
  await p.locator('#title-textarea').first().waitFor({ timeout: 60000 });
  if (!p.url().includes(id)) throw new Error('abriu outra página: ' + p.url());
  await esperar(2500);
  const mais = p.locator('ytcp-button#toggle-button').first();
  if (/Mostrar mais/i.test((await mais.textContent().catch(() => '')) || '')) { await mais.click(); await esperar(1500); }
}
const lerTags = () => p.locator('#tags-container ytcp-chip').evaluateAll((cs) => cs.map((c) => c.textContent.trim()));
const lerPlaylist = async () => ((await p.locator('ytcp-video-metadata-playlists ytcp-dropdown-trigger').first().textContent()) || '').replace(/\s+/g, ' ').trim();

let erros = 0;
for (const v of lista) {
  try {
    await abrir(v.id);
    // playlist
    if (!(await lerPlaylist()).includes(v.playlist)) {
      await p.locator('ytcp-video-metadata-playlists ytcp-dropdown-trigger').first().click();
      const item = p.locator('label.ytcp-checkbox-label:visible', { hasText: v.playlist }).first();
      await item.waitFor({ state: 'visible' });
      await item.click();
      await esperar(800);
      await p.locator('ytcp-button.done-button:visible', { hasText: 'Concluir' }).first().click();
      await esperar(1500);
      if (!(await lerPlaylist()).includes(v.playlist)) throw new Error('não consegui marcar a playlist (campo: ' + (await lerPlaylist()) + ')');
    }
    // tags (só as que faltam)
    const ja = (await lerTags()).map((t) => t.toLowerCase());
    const novas = v.tags.filter((t) => !ja.includes(t.toLowerCase()));
    if (novas.length) {
      const campo = p.locator('#tags-container input').first();
      await campo.click();
      await p.keyboard.type(novas.join(',') + ',', { delay: 15 });
      await esperar(1000);
    }
    // salvar (se houve mudança)
    const salvar = p.locator('ytcp-button#save').first();
    const ativo = await salvar.evaluate((e) => !(e.hasAttribute('disabled') || e.getAttribute('aria-disabled') === 'true')).catch(() => false);
    if (ativo) {
      await salvar.click();
      for (let i = 0; i < 30; i++) {
        await esperar(1000);
        const off = await salvar.evaluate((e) => e.hasAttribute('disabled') || e.getAttribute('aria-disabled') === 'true').catch(() => false);
        if (off) break;
      }
      await esperar(2000);
    }
    // confere recarregando a página
    await abrir(v.id);
    const pl = await lerPlaylist(), tg = await lerTags();
    const faltam = v.tags.filter((t) => !tg.map((x) => x.toLowerCase()).includes(t.toLowerCase()));
    const ok = pl.includes(v.playlist) && !faltam.length;
    if (!ok) erros++;
    console.log(`${ok ? '✅' : '❌'} ${v.titulo} → playlist: ${pl} · tags (${tg.length}): ${tg.join(', ')}${faltam.length ? ' · FALTAM: ' + faltam.join(', ') : ''}`);
  } catch (e) {
    erros++;
    await p.screenshot({ path: fileURLToPath(new URL(`./erro-ajuste-${v.id}.png`, import.meta.url)) }).catch(() => {});
    console.log(`❌ ${v.titulo}: ${e.message.split('\n')[0]}`);
  }
}
await b.close();
process.exit(erros ? 1 : 0);
