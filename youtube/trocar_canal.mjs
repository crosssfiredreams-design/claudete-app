#!/usr/bin/env node
// Troca o canal aberto no YouTube Studio (Opera da Claudete), escolhendo pelo @ do canal, que é único.
// Não posta nem altera nada nos canais. Rode antes: node studio.mjs conferir (deixa o Opera aberto)
//   node trocar_canal.mjs lista        mostra os canais da conta
//   node trocar_canal.mjs @arroba      troca para esse canal e confere
//   node trocar_canal.mjs teste @a @b  vai e volta entre os dois (3 vezes) e termina no @b
// Por que não clicar no menu "Mudar de conta" (lido no código do Studio em 23/12/2026, "identity stickiness"):
//  1) cada ABA guarda (sessionStorage.session_logininfo) o canal em que nasceu e, se a conta muda, recarrega para voltar a ele;
//  2) ao recarregar, ela deixa um cookie de poucos segundos preso ao ENDEREÇO, que faz esse endereço abrir no canal antigo.
// Por isso: aba NOVA, endereço inédito (?claudete=hora), abas antigas do Studio fechadas antes e conferência sem recarregar.
// trocarCanal devolve { nome, id, arroba, pagina }: depois da troca use SEMPRE essa "pagina" (a antiga não existe mais).
import { fileURLToPath } from 'node:url';
import { conectarOpera, irPara, sairDoEnvio } from './navegador.mjs';
import { travar } from './lista_de_canais.mjs';

const PAINEL = 'https://studio.youtube.com';
const norm = (s) => String(s).normalize('NFC').toLowerCase().trim();
const idDaUrl = (u) => (String(u).match(/\/channel\/(UC[\w-]+)/) || [])[1] || '';
const texto = (o) => !o ? '' : typeof o === 'string' ? o : o.simpleText || (o.runs || []).map((r) => r.text).join('') || o.content || '';

// canais da conta: [{ nome, arroba, link }]. O link é da sessão do usuário: nunca mostrar nem guardar.
export async function listarCanais(pagina) {
  await irPara(pagina, PAINEL, '#entity-name', 25000); // sempre de uma tela já parada (o Studio às vezes recarrega sozinho)
  await pagina.waitForURL(/\/channel\/UC/, { timeout: 15000 }).catch(() => {});
  const bruto = await pagina.evaluate(async () => (await fetch('/getAccountSwitcherEndpoint', { credentials: 'include' })).text());
  const dados = JSON.parse(bruto.slice(bruto.indexOf('{')));
  const canais = [];
  (function andar(o) {
    if (!o || typeof o !== 'object') return;
    if (o.accountItem) {
      const s = JSON.stringify(o.accountItem);
      const arroba = (s.match(/"(@[^"\s]+)"/) || [])[1] || '';
      let link = (s.match(/"([^"]*\/signin\?[^"]*)"/) || [])[1] || '';
      if (link) {
        const u = new URL(JSON.parse(`"${link}"`), 'https://www.youtube.com');
        // o "next" original é o painel do canal ATUAL; e o endereço tem que ser inédito (ver o topo do arquivo)
        u.searchParams.set('next', `${PAINEL}/?claudete=${Date.now()}`);
        link = u.href;
      }
      canais.push({ nome: texto(o.accountItem.accountName), arroba, link, foto: o.accountItem.accountPhoto?.thumbnails?.at(-1)?.url || '' });
    }
    Object.values(o).forEach(andar);
  })(dados);
  return canais;
}

// canal aberto agora, lido do painel E da conta logada (menu da foto): { nome, id, arroba }
export async function canalAberto(pagina, { recarregar = true } = {}) {
  if (recarregar) await irPara(pagina, PAINEL, '#entity-name', 25000);
  else await pagina.locator('#entity-name').first().waitFor({ timeout: 25000 });
  await pagina.waitForURL(/\/channel\/UC/, { timeout: 15000 }).catch(() => {});
  await pagina.locator('#avatar-btn').first().click({ timeout: 10000 });
  const conta = await pagina.locator('ytd-active-account-header-renderer').first().innerText({ timeout: 10000 });
  await pagina.keyboard.press('Escape');
  const nome = ((await pagina.locator('#entity-name').first().textContent({ timeout: 10000 })) || '').trim();
  return { nome, id: idDaUrl(pagina.url()), arroba: (conta.match(/@\S+/) || [''])[0] };
}

export async function trocarCanal(pagina, arroba, tentativas = 3) {
  let erro;
  // a aba atual pode estar com um envio aberto: fecha direito e segue numa aba LIMPA (nunca navega numa aba que pode estar presa)
  if (!(await sairDoEnvio(pagina))) console.log('   ⚠️ a janela de envio não fechou; sigo numa aba nova');
  pagina = await pagina.context().newPage();
  for (let n = 1; n <= tentativas; n++) {
    const achados = (await listarCanais(pagina)).filter((c) => norm(c.arroba) === norm(arroba));
    if (achados.length !== 1) throw new Error(`achei ${achados.length} canais com ${arroba}; não troquei nada`);
    if (!achados[0].link) throw new Error(`o YouTube não deu o link de troca para ${arroba}`);
    const ctx = pagina.context(), nova = await ctx.newPage();
    await nova.bringToFront();
    // fecha TODAS as abas do Studio antes: uma aba aberta no canal antigo percebe a troca e puxa a conta de volta
    for (const a of ctx.pages()) if (a !== nova && a.url().startsWith(PAINEL)) await a.close().catch(() => {});
    pagina = nova;
    await nova.goto(achados[0].link, { waitUntil: 'domcontentloaded', timeout: 30000 }).catch(() => {});
    await nova.waitForTimeout(3000); // o Studio pode se recarregar uma vez; não atropelar
    const agora = await canalAberto(nova, { recarregar: false }).catch((e) => ({ falha: e.message.split('\n')[0] }));
    if (norm(agora.arroba || '') === norm(arroba) && agora.id) return { ...agora, pagina: nova };
    erro = `pedi ${arroba}, mas o Studio abriu ${agora.arroba || agora.falha || 'outra tela'}`;
    if (n < tentativas) console.log(`   ⏳ ${erro} — tentativa ${n + 1}/${tentativas}`);
  }
  throw new Error(erro);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [arg, A, B] = process.argv.slice(2);
  if (!arg) { console.log('Diga: lista, o @ do canal, ou teste'); process.exit(1); }
  travar('trocando de canal');
  const navegador = await conectarOpera();
  try {
    const ctx = navegador.contexts()[0];
    let pagina = ctx.pages().find((p) => p.url().includes('studio.youtube.com')) || await ctx.newPage();
    await pagina.bringToFront();
    if (arg === 'lista') {
      for (const c of await listarCanais(pagina)) console.log(`${c.link ? '•' : '⚠️ sem link'} ${c.nome}  ${c.arroba}`);
    } else {
      if (arg === 'teste' && !(A && B)) throw new Error('diga os dois canais: teste @a @b');
      const vistos = {};
      for (const p of arg === 'teste' ? [A, B, A, B, A, B] : [arg]) {
        const t = Date.now();
        const c = await trocarCanal(pagina, p);
        pagina = c.pagina;
        if (vistos[p] && vistos[p] !== c.id) throw new Error('o id do canal mudou de uma vez para outra: ' + p);
        vistos[p] = c.id;
        console.log(`✅ ${p} → painel "${c.nome}" · conta ${c.arroba} · ${c.id} · ${((Date.now() - t) / 1000).toFixed(0)}s`);
      }
    }
  } catch (e) { console.log('❌ ' + e.message.split('\n')[0]); process.exitCode = 1; } finally { await navegador.close().catch(() => {}); }
}
