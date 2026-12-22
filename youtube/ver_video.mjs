// Abre a edição de um vídeo e mostra playlist, tags e campos. node ver_video.mjs <id>
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import { conectarOpera } from './navegador.mjs';
const id = process.argv[2];
const b = await conectarOpera();
const p = b.contexts()[0].pages().find((x) => x.url().includes('studio.youtube.com'));
await p.goto(`https://studio.youtube.com/video/${id}/edit`, { waitUntil: 'domcontentloaded' });
await p.locator('#title-textarea').first().waitFor({ timeout: 60000 });
await p.waitForTimeout(3000);
const mais = p.locator('#toggle-button:has-text("Mostrar mais"), ytcp-button#toggle-button').first();
if (await mais.isVisible().catch(() => false)) { await mais.click(); await p.waitForTimeout(2000); }
const info = await p.evaluate(() => {
  const t = (s) => (document.querySelector(s)?.textContent || '').replace(/\s+/g, ' ').trim();
  const chips = [...document.querySelectorAll('ytcp-chip-bar ytcp-chip, #tags-container ytcp-chip, ytcp-form-input-container#tags-container ytcp-chip')].map((c) => c.textContent.trim());
  return {
    playlist: t('ytcp-video-metadata-playlists, #playlists-dropdown, ytcp-text-dropdown-trigger[aria-label*="layl"]'),
    tags: chips,
    tagsBox: t('#tags-container'),
    temPlaylistTrigger: !!document.querySelector('ytcp-video-metadata-playlists ytcp-dropdown-trigger, ytcp-video-metadata-playlists #basics'),
  };
});
console.log(JSON.stringify(info, null, 1));
await p.screenshot({ path: fileURLToPath(new URL('./video.png', import.meta.url)), fullPage: false });
await b.close();
