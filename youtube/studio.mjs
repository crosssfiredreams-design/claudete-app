#!/usr/bin/env node
// Posta e agenda vídeos no YouTube CONTROLANDO O NAVEGADOR (Opera GX) (YouTube Studio), sem serviço de terceiro.
// Usa um Opera GX separado só da Claudete (perfil em ~/Library/Application Support/Claudete/chrome-youtube),
// onde o usuário faz o login do Google UMA vez. Nada de senha passa por aqui.
//
// Uso:
//   node studio.mjs entrar                       abre o Opera da Claudete no YouTube Studio para você fazer login
//   node studio.mjs conferir                     mostra em qual canal o Studio está (trava: canal.json)
//   node studio.mjs planejar <pasta-do-lote>     monta a agenda (não envia nada) → <pasta>/plano.json
//   node studio.mjs enviar <pasta-do-lote>       sobe e agenda tudo do plano, um por um (retoma de onde parou)
//   node studio.mjs olhar                        tira um print da tela atual do Studio (para conferir/depurar)
//
// Mesmo lote.json do uploadpost.mjs. Agenda: shorts 1/dia às 9h; longos quarta 9h (Brasília).
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, execFileSync } from 'node:child_process';
import { chromium } from 'playwright-core';
import { CONFIG_DIR } from '../sistema.mjs';
import { conectarOpera } from './navegador.mjs';
import { proximosHorarios } from './youtube.mjs';

const PORTA = 9333;
// Navegador: Opera GX (o preferido do usuário), numa janela/perfil SEPARADO só da Claudete —
// assim não mexe nas abas e logins do Opera normal dele. Se não tiver Opera GX, usa o Chrome.
const PERFIL = path.join(CONFIG_DIR, 'opera-youtube');
const CHROME = [process.env.CLAUDETE_NAVEGADOR, '/Applications/Opera GX.app/Contents/MacOS/Opera', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ...(process.env.LOCALAPPDATA ? ['opera.exe', 'launcher.exe'].map((n) => path.join(process.env.LOCALAPPDATA, 'Programs', 'Opera GX', n)) : []), // Windows
  ...[process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LOCALAPPDATA].filter(Boolean).map((d) => path.join(d, 'Google', 'Chrome', 'Application', 'chrome.exe'))]
  .find((f) => f && fs.existsSync(f));
const REGISTRO = path.join(CONFIG_DIR, 'youtube-agendados.json'); // agenda de todos os lotes
const DIAS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
const mostrarData = (iso) => { const d = new Date(iso); return `${DIAS[d.getDay()]} ${d.toLocaleDateString('pt-BR')} ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`; };
const dataLocal = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const norm = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
const lerJson = (f, padrao) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return padrao; } };
const canalCombinado = () => lerJson(new URL('./canal.json', import.meta.url), {}).canal || '';

// ---------- Chrome
async function chromeLigado() { try { return (await fetch(`http://127.0.0.1:${PORTA}/json/version`)).ok; } catch { return false; } }
async function conectar() {
  if (!(await chromeLigado())) {
    fs.mkdirSync(PERFIL, { recursive: true });
    spawn(CHROME, [`--remote-debugging-port=${PORTA}`, `--user-data-dir=${PERFIL}`, '--no-first-run', '--no-default-browser-check', 'about:blank'],
      { detached: true, stdio: 'ignore' }).unref();
    for (let i = 0; i < 40 && !(await chromeLigado()); i++) await esperar(250);
    if (!(await chromeLigado())) throw new Error('Não consegui abrir o Opera da Claudete.');
  }
  // isLocal: o Opera está neste Mac → manda só o caminho do arquivo (sem isso trava em vídeos > 50 MB)
  const navegador = await conectarOpera(PORTA);
  const ctx = navegador.contexts()[0];
  const pagina = ctx.pages().find((p) => p.url().includes('studio.youtube.com')) || ctx.pages()[0] || (await ctx.newPage());
  await pagina.bringToFront();
  return { navegador, pagina };
}

async function abrirStudio(pagina) {
  // sempre o painel do canal: numa página de vídeo, #entity-name é o título do vídeo, não o nome do canal
  if (!/studio\.youtube\.com\/channel\/[^/]+\/?$/.test(pagina.url())) await pagina.goto('https://studio.youtube.com', { waitUntil: 'domcontentloaded' });
  await pagina.waitForLoadState('domcontentloaded');
  if (/accounts\.google\.com|ServiceLogin/.test(pagina.url())) return false;
  await pagina.locator('#entity-name, ytcp-navigation-drawer').first().waitFor({ timeout: 30000 }).catch(() => {});
  return !/accounts\.google\.com/.test(pagina.url());
}
async function nomeDoCanal(pagina) {
  return (await pagina.locator('#entity-name').first().textContent({ timeout: 15000 }).catch(() => '') || '').trim();
}
async function garantirCanal(pagina) {
  if (!(await abrirStudio(pagina))) throw new Error('O Opera da Claudete não está logado no Google. Rode: node studio.mjs entrar');
  const atual = await nomeDoCanal(pagina), quer = canalCombinado();
  if (!atual) throw new Error('Não consegui ler o nome do canal no Studio. Rode: node studio.mjs olhar');
  if (quer && norm(atual) !== norm(quer))
    throw new Error(`O Studio está no canal "${atual}", mas o combinado é "${quer}". Nada foi enviado. No Opera da Claudete, clique na foto (canto de cima) → Trocar de conta → ${quer}.`);
  return atual;
}

// ---------- agenda
function formatoDoVideo(arq) {
  try {
    const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', arq], { encoding: 'utf8' }).trim().split(',').map(Number);
    return h > w ? 'short' : 'longo';
  } catch { return null; }
}
const lerEnviados = (pasta) => lerJson(path.join(pasta, 'enviados.json'), {});
const registro = () => lerJson(REGISTRO, []).filter((v) => new Date(v.publishAt) > new Date());
// dias já tomados: os agendados pela Claudete + tudo até "ocupadoAte" do canal.json (vídeos que o usuário agendou por fora)
function ocupados(extra = []) {
  const s = new Set([...registro(), ...extra].map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato));
  const ate = lerJson(new URL('./canal.json', import.meta.url), {}).ocupadoAte || {};
  for (const [formato, fim] of Object.entries(ate)) {
    for (let d = new Date(); dataLocal(d) <= fim; d.setDate(d.getDate() + 1)) s.add(dataLocal(d) + '|' + formato);
  }
  return s;
}

function planejar(pasta) {
  const lote = lerJson(path.join(pasta, 'lote.json'), null);
  if (!lote) throw new Error('Não achei o lote.json em ' + pasta);
  const enviados = lerEnviados(pasta);
  const faltam = lote.itens.filter((it) => !enviados[it.video]);
  for (const it of faltam) {
    if (!fs.existsSync(path.join(pasta, it.video))) throw new Error('vídeo não encontrado: ' + it.video);
    if (it.capa && !fs.existsSync(path.join(pasta, it.capa))) throw new Error('capa não encontrada: ' + it.capa);
    if (!it.titulo || it.titulo.length > 100) throw new Error('título vazio ou com mais de 100 letras: ' + it.video);
    if ((it.descricao || '').length > 5000) throw new Error('descrição com mais de 5000 letras: ' + it.video);
    if (/[<>]/.test(it.titulo + (it.descricao || ''))) throw new Error('o YouTube não aceita < ou > no título/descrição: ' + it.video);
    it.formato = it.formato || formatoDoVideo(path.join(pasta, it.video));
    if (!it.formato) throw new Error(`não consegui descobrir se ${it.video} é short ou longo — coloque "formato" no lote.json`);
  }
  const horarios = proximosHorarios(faltam.map((it) => it.formato), ocupados(Object.values(enviados)));
  const plano = faltam.map((it, i) => ({ ...it, publishAt: horarios[i] }));
  fs.writeFileSync(path.join(pasta, 'plano.json'), JSON.stringify({ criado: new Date().toISOString(), plano }, null, 2));
  console.log(`🗓️ Plano (${plano.length} vídeos; ${Object.keys(enviados).length} já enviados antes):`);
  for (const p of plano) console.log(`   ${mostrarData(p.publishAt)}  [${p.formato}]  ${p.titulo}`);
  console.log(`\nNada foi enviado. Para enviar: node studio.mjs enviar "${pasta}"`);
}

// ---------- um envio pelo Studio
async function escrever(pagina, seletor, texto) {
  const caixa = pagina.locator(seletor).first();
  await caixa.click();
  await pagina.keyboard.press('Meta+A'); await pagina.keyboard.press('Backspace');
  await caixa.fill(texto).catch(async () => { await pagina.keyboard.insertText(texto); });
}
async function clicar(pagina, seletor, ms = 20000) { const b = pagina.locator(seletor).first(); await b.waitFor({ state: 'visible', timeout: ms }); await b.click(); }

async function subirUm(pagina, pasta, p, quando, ia) {
  await pagina.goto('https://studio.youtube.com', { waitUntil: 'domcontentloaded' });
  // botão "Enviar vídeos" do painel (#upload-icon); se não tiver, Criar → Enviar vídeos
  const atalho = pagina.locator('#upload-icon').first();
  if (await atalho.waitFor({ state: 'visible', timeout: 20000 }).then(() => true, () => false)) await atalho.click();
  else { await clicar(pagina, 'button[aria-label="Criar"], #create-icon'); await clicar(pagina, 'tp-yt-paper-item:has-text("Enviar vídeos"), #text-item-0'); }
  const arquivo = pagina.locator('input[type="file"]').first();
  await arquivo.waitFor({ state: 'attached', timeout: 20000 });
  await arquivo.setInputFiles(path.join(pasta, p.video));

  // limite diário do YouTube aparece aqui
  const titulo = pagina.locator('#title-textarea #textbox');
  const limite = pagina.getByText(/limite diário|daily upload limit/i);
  await Promise.race([titulo.waitFor({ timeout: 120000 }), limite.waitFor({ timeout: 120000 })]);
  if (await limite.isVisible().catch(() => false)) { const e = new Error('O YouTube avisou que o limite diário de envios foi atingido.'); e.limite = true; throw e; }

  await escrever(pagina, '#title-textarea #textbox', p.titulo);
  await escrever(pagina, '#description-textarea #textbox', p.descricao || '');
  if (p.capa) {
    const capa = pagina.locator('input#file-loader').first();
    if (await capa.count()) await capa.setInputFiles(path.join(pasta, p.capa)).catch(() => console.log('   ⚠️ não consegui pôr a capa (o canal precisa estar verificado para capas personalizadas)'));
  }
  await clicar(pagina, 'tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
  // confere: "não é conteúdo para crianças" marcado e descrição preenchida
  const naoKids = await pagina.locator('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').first().getAttribute('aria-checked');
  if (naoKids !== 'true') throw new Error('não consegui marcar "não é conteúdo para crianças"');
  const descNaTela = (await pagina.locator('#description-textarea #textbox').first().textContent()) || '';
  if (p.descricao && descNaTela.trim().length < p.descricao.trim().length * 0.9) throw new Error('a descrição não entrou inteira');
  // conteúdo alterado/sintético (IA realista): pergunta em "Mostrar mais" — marca conforme o lote
  const sint = pagina.locator(`tp-yt-paper-radio-button[name="${ia ? 'VIDEO_HAS_ALTERED_CONTENT_YES' : 'VIDEO_HAS_ALTERED_CONTENT_NO'}"]`).first();
  if (await sint.count()) await sint.click().catch(() => {});

  for (let i = 0; i < 3; i++) await clicar(pagina, '#next-button');

  // Visibilidade → Programar
  await clicar(pagina, '#second-container-expand-button');
  const d = new Date(quando);
  await clicar(pagina, '#datepicker-trigger');
  const campoData = pagina.locator('ytcp-date-picker tp-yt-paper-input input, #dialog ytcp-date-picker input').first();
  await campoData.waitFor({ timeout: 10000 });
  await campoData.fill(d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit', year: 'numeric' }));
  await campoData.press('Enter');
  const campoHora = pagina.locator('#time-of-day-container input, ytcp-form-input-container#time-of-day-container input').first();
  await campoHora.fill(d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }));
  await campoHora.press('Enter');
  // confere a data e a hora que ficaram na tela (ex.: "24 de dez. de 2026" e "09:00")
  const dataTela = norm(await pagina.locator('#datepicker-trigger').first().textContent().catch(() => ''));
  const horaTela = await campoHora.inputValue().catch(() => '');
  const mes = norm(d.toLocaleDateString('pt-BR', { month: 'short' })).replace('.', '');
  if (!dataTela.includes(String(d.getDate())) || !dataTela.includes(mes) || horaTela !== d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }))
    throw new Error(`a data na tela ficou "${dataTela} ${horaTela}", diferente do combinado`);
  console.log(`   data na tela: ${dataTela} ${horaTela} ✔︎ · não é para crianças ✔︎ · descrição ✔︎`);

  // espera o arquivo terminar de subir: o botão "Programar" só fica ativo depois (até 40 min)
  const botao = pagina.locator('#done-button').first();
  for (let i = 0; ; i++) {
    const off = await botao.evaluate((b) => b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true').catch(() => true);
    if (!off) break;
    if (i > 480) throw new Error('o envio do arquivo não terminou em 40 minutos');
    await esperar(5000);
  }
  if (process.env.TESTE_ENVIO) { // modo teste: para antes de confirmar, com a janela aberta
    await pagina.screenshot({ path: path.join(pasta, 'teste-antes-de-salvar.png') });
    const e = new Error('modo teste: parei antes de salvar (veja teste-antes-de-salvar.png)'); e.teste = true; throw e;
  }
  await clicar(pagina, '#done-button');
  // confirmação: aparece a janela "Vídeo programado"/"ainda processando"; se não aparecer, NÃO conta como agendado
  // (o aviso "Ainda estamos verificando seu conteúdo… Volte antes da publicação em <data>" também é confirmação)
  const aviso = pagina.getByText(/Ainda estamos verificando seu conteúdo|Vídeo programado|Video scheduled|Processando vídeo|ficará público em/i).first();
  const ok = await Promise.race([
    pagina.locator('ytcp-uploads-still-processing-dialog, ytcp-video-share-dialog').first().waitFor({ state: 'visible', timeout: 90000 }),
    aviso.waitFor({ state: 'visible', timeout: 90000 }),
  ]).then(() => true, () => false);
  if (!ok) throw new Error('cliquei em Programar mas o YouTube não confirmou o agendamento');
  await esperar(1500);
  await pagina.getByRole('button', { name: /^(Ok|Fechar)$/ }).last().click({ timeout: 5000 }).catch(() => {});
  const link = (await pagina.locator('a.ytcp-video-info, .video-url-fadeable a').first().getAttribute('href').catch(() => null)) || '';
  await pagina.locator('#close-button, ytcp-button#close-button').first().click().catch(() => {});
  return link;
}

async function enviar(pasta) {
  const arqPlano = path.join(pasta, 'plano.json');
  if (!fs.existsSync(arqPlano)) throw new Error('Faça o plano antes: node studio.mjs planejar "' + pasta + '"');
  const { plano } = lerJson(arqPlano, { plano: [] });
  const lote = lerJson(path.join(pasta, 'lote.json'), {});
  const enviados = lerEnviados(pasta);
  const { navegador, pagina } = await conectar();
  try {
    console.log('📺 Canal no Studio: ' + await garantirCanal(pagina));
    for (const p of plano) {
      if (enviados[p.video]) continue;
      let quando = p.publishAt;
      if (new Date(quando) < new Date(Date.now() + 60 * 60000)) quando = proximosHorarios([p.formato], ocupados(Object.values(enviados)))[0];
      console.log(`▶︎ ${p.titulo}  →  ${mostrarData(quando)} [${p.formato}]`);
      try {
        const link = await subirUm(pagina, pasta, p, quando, !!(p.ia ?? lote.ia));
        enviados[p.video] = { publishAt: quando, formato: p.formato, titulo: p.titulo, link };
        fs.writeFileSync(path.join(pasta, 'enviados.json'), JSON.stringify(enviados, null, 2));
        fs.writeFileSync(REGISTRO, JSON.stringify([...registro(), enviados[p.video]], null, 2));
        console.log('   ✅ agendado' + (link ? ' · ' + link : ''));
      } catch (e) {
        if (e.teste) { console.log('🧪 ' + e.message); return; }
        await pagina.screenshot({ path: path.join(pasta, 'erro-envio.png') }).catch(() => {});
        if (e.limite) { console.log(`\n⏸️ ${e.message} ${Object.keys(enviados).length} já foram. Amanhã rode o mesmo comando que ele continua daqui.`); return; }
        throw new Error(`Travou em "${p.titulo}": ${e.message.split('\n')[0]} (print salvo em erro-envio.png)`);
      }
    }
    console.log('\n🎉 Lote concluído. Confira em studio.youtube.com → Conteúdo.');
  } finally { await navegador.close().catch(() => {}); } // só desconecta; o Chrome continua aberto
}

// ---------- comandos
const [cmd, arg] = process.argv.slice(2);
if (import.meta.url === `file://${process.argv[1]}`) {
  try {
    if (cmd === 'entrar') {
      const { navegador, pagina } = await conectar();
      await pagina.goto('https://studio.youtube.com', { waitUntil: 'domcontentloaded' });
      console.log('🔐 Abri o Opera da Claudete. Faça login com o seu e-mail e escolha o canal ' + (canalCombinado() || 'certo') + '. Depois rode: node studio.mjs conferir');
      await navegador.close();
    } else if (cmd === 'conferir') {
      const { navegador, pagina } = await conectar();
      try {
        if (!(await abrirStudio(pagina))) console.log('❌ Ainda não está logado. Faça o login na janela do Chrome que abriu.');
        else {
          const atual = await nomeDoCanal(pagina), quer = canalCombinado();
          console.log(`📺 Studio aberto no canal: ${atual || '(não consegui ler)'}`);
          console.log(!quer || norm(atual) === norm(quer) ? '✅ Canal certo, pronto para postar.' : `⚠️ CANAL ERRADO: o combinado é "${quer}". Troque pela foto no canto de cima → Trocar de conta.`);
          const ag = registro();
          console.log(ag.length ? `🗓️ Agendados pela Claudete (${ag.length}):\n` + ag.map((v) => `   ${mostrarData(v.publishAt)}  [${v.formato}]  ${v.titulo}`).join('\n') : '🗓️ Nenhum vídeo agendado pela Claudete.');
        }
      } finally { await navegador.close(); }
    } else if (cmd === 'olhar') {
      const { navegador, pagina } = await conectar();
      const f = path.resolve(arg || 'studio-tela.png'); await pagina.screenshot({ path: f }); console.log('📸 ' + f); await navegador.close();
    } else if (cmd === 'planejar') planejar(path.resolve(arg || '.'));
    else if (cmd === 'enviar') await enviar(path.resolve(arg || '.'));
    else console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 14).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  } catch (e) { console.error('❌ ' + e.message); process.exit(1); }
}
