#!/usr/bin/env node
// Posta e agenda vídeos no YouTube CONTROLANDO O NAVEGADOR (Opera GX) (YouTube Studio), sem serviço de terceiro.
// Usa um Opera GX separado só da Claudete (perfil em ~/Library/Application Support/Claudete/chrome-youtube),
// onde o usuário faz o login do Google UMA vez. Nada de senha passa por aqui.
//
// Uso:
//   node studio.mjs entrar                       abre o Opera da Claudete no YouTube Studio para você fazer login
//   node studio.mjs conferir                     mostra em qual canal o Studio está (trava: canal.json)
//   node studio.mjs planejar <pasta-do-lote>     monta a agenda (não envia nada) → <pasta>/plano.json
//   node studio.mjs enviar <pasta-do-lote> [N]   sobe e agenda o plano, um por um (retoma de onde parou; N = só os N primeiros)
//   node studio.mjs olhar                        tira um print da tela atual do Studio (para conferir/depurar)
//
// VÁRIOS CANAIS: lote.json pode ter "canal": { nome, arroba, id } e "voltarPara": "@arroba". O enviar troca para esse canal,
// confere o @ e o id antes de CADA vídeo, e a agenda é separada por canal. Sem "canal", vale o do canal.json.
// Cada item aceita: video, capa, titulo, descricao, tags: [..], playlist, categoria, formato, ia, classificacao ("nenhuma"; só com o ok da pessoa).
// Mesmo lote.json do uploadpost.mjs. Agenda: shorts 1/dia às 9h; longos quarta 9h (Brasília).
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { CONFIG_DIR } from '../sistema.mjs';
import { conectarOpera, sairDoEnvio } from './navegador.mjs';
import { proximosHorarios } from './youtube.mjs';
import { trocarCanal } from './trocar_canal.mjs';
import { travar, lerCadastro } from './lista_de_canais.mjs';
import { porCategoria } from './categoria.mjs';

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
// desde 26/12/2026 cada tag vem com o texto repetido por dentro ("história história"): fica só uma vez
const umaVez = (t) => (/^(.+) \1$/.exec(t) || [0, t])[1];
const lerJson = (f, padrao) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return padrao; } };
const canalCombinado = () => lerJson(new URL('./canal.json', import.meta.url), {}).canal || '';

// ---------- Chrome
async function chromeLigado() { try { return (await fetch(`http://127.0.0.1:${PORTA}/json/version`)).ok; } catch { return false; } }
async function conectar() {
  if (!(await chromeLigado())) {
    if (!CHROME) throw new Error('Instale o Opera GX ou o Google Chrome para usar os canais.');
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
// só os do MESMO canal; registro antigo sem "canal" é do canal.json
function ocupados(extra = [], canal = canalCombinado()) {
  const doCanal = registro().filter((v) => norm(v.canal || canalCombinado()) === norm(canal));
  const s = new Set([...doCanal, ...extra].map((v) => dataLocal(new Date(v.publishAt)) + '|' + v.formato));
  const ate = norm(canal) === norm(canalCombinado()) ? lerJson(new URL('./canal.json', import.meta.url), {}).ocupadoAte || {} : {};
  for (const [formato, fim] of Object.entries(ate)) {
    for (let d = new Date(); dataLocal(d) <= fim; d.setDate(d.getDate() + 1)) s.add(dataLocal(d) + '|' + formato);
  }
  return s;
}

function planejar(pasta) {
  const lote = lerJson(path.join(pasta, 'lote.json'), null);
  if (!lote) throw new Error('Não achei o lote.json em ' + pasta);
  const nomeCanal = lote.canal?.nome || canalCombinado();
  const enviados = lerEnviados(pasta);
  const faltam = lote.itens.filter((it) => !enviados[it.video]);
  for (const it of faltam) {
    if (!fs.existsSync(path.resolve(pasta, it.video))) throw new Error('vídeo não encontrado: ' + it.video);
    if (it.capa && !fs.existsSync(path.resolve(pasta, it.capa))) throw new Error('capa não encontrada: ' + it.capa);
    if (!it.titulo || it.titulo.length > 100) throw new Error('título vazio ou com mais de 100 letras: ' + it.video);
    if ((it.descricao || '').length > 5000) throw new Error('descrição com mais de 5000 letras: ' + it.video);
    if ((it.tags || []).join(',').length > 480) throw new Error('tags passam de 480 letras: ' + it.video);
    if (/[<>]/.test(it.titulo + (it.descricao || ''))) throw new Error('o YouTube não aceita < ou > no título/descrição: ' + it.video);
    it.formato = it.formato || formatoDoVideo(path.resolve(pasta, it.video));
    if (!it.formato) throw new Error(`não consegui descobrir se ${it.video} é short ou longo — coloque "formato" no lote.json`);
  }
  const tomados = ocupados(Object.values(enviados), nomeCanal);
  // "comecarEm": "AAAA-MM-DD" no lote.json = nada antes desse dia
  if (lote.comecarEm) for (let d = new Date(); dataLocal(d) < lote.comecarEm; d.setDate(d.getDate() + 1)) for (const f of ['short', 'longo']) tomados.add(dataLocal(d) + '|' + f);
  const horarios = proximosHorarios(faltam.map((it) => it.formato), tomados);
  const plano = faltam.map((it, i) => ({ ...it, publishAt: horarios[i] }));
  fs.writeFileSync(path.join(pasta, 'plano.json'), JSON.stringify({ criado: new Date().toISOString(), plano }, null, 2));
  console.log(`🗓️ Plano do canal ${nomeCanal} (${plano.length} vídeos; ${Object.keys(enviados).length} já enviados antes):`);
  for (const p of plano) console.log(`   ${mostrarData(p.publishAt)}  [${p.formato}]  ${p.titulo}`);
  console.log(`\nNada foi enviado. Para enviar: node studio.mjs enviar "${pasta}"`);
}

// ---------- um envio pelo Studio
async function escrever(pagina, seletor, texto) {
  const caixa = pagina.locator(seletor).first();
  await caixa.click();
  await pagina.keyboard.press('ControlOrMeta+A'); await pagina.keyboard.press('Backspace');
  await caixa.fill(texto).catch(async () => { await pagina.keyboard.insertText(texto); });
}
async function clicar(pagina, seletor, ms = 20000) { const b = pagina.locator(seletor).first(); await b.waitFor({ state: 'visible', timeout: ms }); await b.click(); }

async function porPlaylist(pagina, nome) {
  const lista = pagina.locator('ytcp-uploads-dialog ytcp-video-metadata-playlists ytcp-dropdown-trigger').first();
  await lista.click({ timeout: 15000 });
  await pagina.locator('label.ytcp-checkbox-label:visible', { hasText: nome }).first().click({ timeout: 15000 });
  await esperar(800);
  await pagina.locator('ytcp-button.done-button:visible', { hasText: 'Concluir' }).first().click({ timeout: 8000 });
  await esperar(1000);
  if (!((await lista.textContent()) || '').includes(nome)) throw new Error('não consegui marcar a playlist ' + nome);
  console.log('   playlist ✔︎');
}

async function porTags(pagina, tags) {
  const campo = pagina.locator('ytcp-uploads-dialog #tags-container input').first();
  if (!(await campo.isVisible().catch(() => false))) await clicar(pagina, 'ytcp-uploads-dialog ytcp-button#toggle-button'); // "Mostrar mais"
  await campo.waitFor({ state: 'visible', timeout: 15000 });
  // tira as tags que o canal põe sozinho (Configurações → Padrões de envio)
  const chips = pagina.locator('ytcp-uploads-dialog #tags-container ytcp-chip');
  // a tela pode se mexer enquanto o YouTube salva e o texto cair fora do campo: confere o foco e tenta até 3 vezes, sempre do zero
  for (let vez = 1; vez <= 3; vez++) {
    for (let i = 0; i < 100 && (await chips.count()); i++) { await chips.last().locator('#delete-icon').first().click({ timeout: 5000 }); await esperar(100); }
    await campo.scrollIntoViewIfNeeded().catch(() => {});
    await esperar(vez * 1000);
    await campo.click();
    if (await campo.evaluate((e) => e.getRootNode().activeElement === e || document.activeElement === e).catch(() => false)) {
      await pagina.keyboard.type(tags.join(',') + ',', { delay: 15 });
      await esperar(1000);
    }
    if ((await chips.count()) === tags.length) break;
    if (vez < 3) console.log('   ⏳ as tags não entraram; tentando de novo');
  }
  const postas = (await pagina.locator('ytcp-uploads-dialog #tags-container ytcp-chip').allTextContents()).map((t) => umaVez(norm(t)));
  const faltam = tags.filter((t) => !postas.includes(norm(t)));
  if (faltam.length) throw new Error('tags que não entraram: ' + faltam.join(', '));
  if (postas.length !== tags.length) throw new Error('tem tag a mais: ' + postas.filter((t) => !tags.map(norm).includes(t)).join(', '));
  console.log(`   tags ✔︎ (${postas.length})`);
}

// canal monetizado: etapa "Adequação para publicidade". É uma declaração da pessoa e NÃO dá para mudar depois:
// só responde o que estiver no lote ("classificacao": "nenhuma"), que tem que vir com o ok dela. Sem isso, para.
async function classificar(pagina, pasta, p) {
  const form = pagina.locator('ytcp-uploads-dialog ytpp-self-certification-questionnaire').filter({ visible: true }).first();
  if (!(await form.isVisible().catch(() => false))) return;
  const enviar = pagina.locator('ytcp-uploads-dialog #submit-questionnaire-button').first();
  if (!(await enviar.isVisible().catch(() => false))) return; // já classificado antes
  if (p.classificacao !== 'nenhuma') throw new Error('o YouTube pede a classificação para anúncios e o lote não diz a resposta (falta o ok da pessoa)');
  const caixa = pagina.locator('ytcp-uploads-dialog ytcp-checkbox-lit.all-none-checkbox').first(), marca = caixa.locator('#checkbox, [role="checkbox"]').first();
  const marcada = async () => (await marca.getAttribute('aria-checked').catch(() => '')) === 'true';
  await caixa.scrollIntoViewIfNeeded();
  if (!(await marcada())) { await caixa.locator('#checkbox-container').first().click({ timeout: 8000 }); await esperar(1500); }
  if (!(await marcada())) throw new Error('não consegui marcar "Nenhuma das opções"');
  const nota = ((await pagina.locator('ytcp-uploads-dialog ytpp-self-certification-predictor').first().innerText()) || '').replace(/\s+/g, ' ').trim();
  await pagina.screenshot({ path: path.join(pasta, `classificacao-${p.n || ''}.png`) }).catch(() => {});
  console.log('   classificação: ' + nota);
  if (!/adequado (para|à)|maioria dos anunciantes/i.test(nota) || /limitad|pouco adequado|não adequado|inadequado/i.test(nota)) throw new Error('a classificação deu outro resultado; não enviei: ' + nota);
  await enviar.click({ timeout: 8000 });
  for (let i = 0; i < 30; i++) { // o Avançar só libera depois que o YouTube aceita
    const off = await pagina.locator('#next-button').first().evaluate((b) => b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true').catch(() => true);
    if (!off) { console.log('   classificação enviada ✔︎ (nenhuma das opções)'); return; }
    await esperar(1000);
  }
  throw new Error('enviei a classificação, mas o Avançar não liberou');
}

// depois de subir, o vídeo fica "Pendente" enquanto o YouTube processa e só então vira "Programado". Confere também a data (até 30 min)
async function esperarProgramado(pagina, canal, p, quando) {
  const d = new Date(quando), mes = norm(d.toLocaleDateString('pt-BR', { month: 'short' })).replace('.', '');
  const data = new RegExp(`(^|\\D)0?${d.getDate()} de ${mes}.*${d.getFullYear()}`);
  let t = '';
  for (let i = 0; i < 60; i++) {
    await pagina.goto(`https://studio.youtube.com/channel/${canal.id}/videos/${p.formato === 'longo' ? 'upload' : 'short'}`, { waitUntil: 'domcontentloaded' });
    const linha = pagina.locator('ytcp-video-row').filter({ hasText: p.titulo }).first();
    await linha.waitFor({ timeout: 30000 });
    await esperar(4000);
    t = (await linha.innerText()).replace(/\s+/g, ' ').trim();
    if (/interrompido|Retomar o envio/i.test(t)) throw new Error('o envio do arquivo foi interrompido');
    if (/Programado/i.test(t)) {
      if (!data.test(norm(t))) throw new Error('está programado, mas em outra data: ' + t.slice(-160));
      console.log('   na lista: ' + t.slice(-160));
      return;
    }
    if (!/Pendente|Processando/i.test(t)) break;
    if (i === 0) console.log('   o YouTube ainda está processando; esperando virar Programado');
    await esperar(26000);
  }
  throw new Error('o vídeo não aparece como programado: ' + t.slice(-160));
}

// se o vídeo já está no canal como rascunho (envio que parou no meio), continua dele. Se já está lá sem ser rascunho, não envia de novo.
async function abrirRascunho(pagina, canal, p, pasta, quando) {
  await pagina.goto(`https://studio.youtube.com/channel/${canal.id}/videos/${p.formato === 'longo' ? 'upload' : 'short'}`, { waitUntil: 'domcontentloaded' });
  if (!(await pagina.locator('ytcp-video-row').first().waitFor({ timeout: 25000 }).then(() => true, () => false))) return false;
  await esperar(2000);
  const titulos = await pagina.locator('ytcp-video-row #video-title').allTextContents(), iguais = titulos.map((x, i) => [norm(x), i]).filter(([x]) => x === norm(p.titulo));
  if (!iguais.length) return false;
  if (iguais.length > 1) throw new Error('tem mais de um vídeo com este título no canal; não mexi');
  const linha = pagina.locator('ytcp-video-row').nth(iguais[0][1]), editar = linha.locator('ytcp-button, button', { hasText: /rascunho/i }).first();
  // "Envio interrompido": retoma com o mesmo arquivo, sem apagar nem duplicar
  const retomar = linha.locator('ytcp-button', { hasText: /Retomar o envio/i }).filter({ visible: true }).first(); // o YouTube deixa este botão escondido na linha de todo rascunho
  if (await retomar.count()) {
    const [janela] = await Promise.all([pagina.waitForEvent('filechooser', { timeout: 20000 }), retomar.click({ timeout: 10000 })]);
    await janela.setFiles(path.resolve(pasta, p.video));
    console.log('   retomando o envio interrompido');
    const titulo = pagina.locator('ytcp-uploads-dialog #title-textarea #textbox').first();
    const abriu = await Promise.any([titulo.waitFor({ timeout: 60000 }), editar.waitFor({ timeout: 60000 })]).then(() => true, () => false);
    if (!abriu) { // já estava programado: só faltava o arquivo. O YouTube abre a página "Detalhes do vídeo" e mostra "83% concluído" num quadrinho no canto
      await esperarArquivo(() => pagina.locator('body').innerText({ timeout: 15000 }).catch(() => ''), 100);
      await esperarProgramado(pagina, canal, p, quando); // só agora pode sair da página
      return 'programado';
    }
    if (await titulo.isVisible().catch(() => false)) { await esperar(1500); return true; }
  }
  if (!(await editar.count()) && /Programado|Pendente/i.test(await linha.innerText())) { await esperarProgramado(pagina, canal, p, quando); return 'programado'; }
  if (!(await editar.count())) throw new Error('este vídeo já está no canal e não é rascunho; não enviei de novo');
  // a lista se redesenha enquanto o vídeo processa e o clique normal pode não pegar (26/12/2026): tenta o botão de dentro e depois o clique direto
  const campoTitulo = pagina.locator('#title-textarea #textbox').first();
  for (let i = 0; i < 4 && !(await campoTitulo.isVisible().catch(() => false)); i++) {
    const b = linha.locator('button', { hasText: /rascunho/i }).filter({ visible: true }).first(), alvo = (await b.count()) ? b : editar;
    if (i % 2 === 0) await alvo.click({ timeout: 8000 }).catch(() => {});
    else await alvo.evaluate((x) => x.click()).catch(() => {});
    await campoTitulo.waitFor({ timeout: 12000 }).catch(() => {});
  }
  await campoTitulo.waitFor({ timeout: 30000 });
  await esperar(1500);
  console.log('   continuando do rascunho que já estava no canal');
  return true;
}

// espera o ARQUIVO subir inteiro. O botão "Programar" libera antes disso em vídeo pesado: sair cedo deixa "Envio interrompido" (26/12/2026)
async function esperarArquivo(ler, minutos) {
  const fim = Date.now() + minutos * 60000;
  let calmo = 0, ultimo = -10, vazio = 0;
  while (Date.now() < fim) {
    const t = await ler();
    if (/Envio interrompido|Falha no envio|Retomar o envio/i.test(t)) throw new Error('o envio do arquivo foi interrompido');
    const n = Number((t.match(/(\d+)\s*% conclu/i) || t.match(/(?:Envio em|Enviando|Enviado)\D{0,12}(\d+)\s*%/i) || [])[1] ?? NaN);
    if (n >= ultimo + 10) { ultimo = n; console.log(`   subindo: ${n}%`); }
    vazio = t ? 0 : vazio + 1;
    if (vazio > 40) throw new Error('perdi a tela do envio; não sei se o arquivo subiu inteiro');
    calmo = !t || n < 100 || /Envio em \d+|Enviando/i.test(t) ? 0 : calmo + 1;
    if (calmo >= 4) { console.log('   o YouTube não mostra mais envio em andamento'); return; }
    await esperar(3000);
  }
  throw new Error(`o envio do arquivo não terminou em ${minutos} minutos`);
}

async function subirUm(pagina, pasta, p, quando, ia, canal) {
  await sairDoEnvio(pagina); // nada de sair da página com o envio anterior aberto
  await pagina.goto('https://studio.youtube.com' + (canal?.id ? '/channel/' + canal.id : ''), { waitUntil: 'domcontentloaded' });
  if (canal) { // trava: nome e id do canal certos antes de CADA vídeo
    await pagina.locator('#entity-name').first().waitFor({ timeout: 30000 });
    const nome = await nomeDoCanal(pagina);
    if (norm(nome) !== norm(canal.nome) || !pagina.url().includes(canal.id)) throw new Error(`canal errado na tela ("${nome}"); não enviei`);
  }
  const rascunho = canal ? await abrirRascunho(pagina, canal, p, pasta, quando) : false;
  if (rascunho === 'programado') return '';
  if (canal && !rascunho) await pagina.goto('https://studio.youtube.com/channel/' + canal.id, { waitUntil: 'domcontentloaded' });
  if (!rascunho) {
  // botão "Enviar vídeos" do painel (#upload-icon); se não tiver, Criar → Enviar vídeos
  const atalho = pagina.locator('#upload-icon').first();
  if (await atalho.waitFor({ state: 'visible', timeout: 20000 }).then(() => true, () => false)) await atalho.click();
  else { await clicar(pagina, 'button[aria-label="Criar"], #create-icon'); await clicar(pagina, 'tp-yt-paper-item:has-text("Enviar vídeos"), #text-item-0'); }
  const arquivo = pagina.locator('input[type="file"]').first();
  await arquivo.waitFor({ state: 'attached', timeout: 20000 });
  await arquivo.setInputFiles(path.resolve(pasta, p.video));

  // limite diário do YouTube aparece aqui
  const titulo = pagina.locator('#title-textarea #textbox');
  const limite = pagina.getByText(/limite diário|daily upload limit/i);
  await Promise.race([titulo.waitFor({ timeout: 120000 }), limite.waitFor({ timeout: 120000 })]);
  if (await limite.isVisible().catch(() => false)) { const e = new Error('O YouTube avisou que o limite diário de envios foi atingido.'); e.limite = true; throw e; }
  }

  await escrever(pagina, '#title-textarea #textbox', p.titulo);
  await escrever(pagina, '#description-textarea #textbox', p.descricao || '');
  if (p.capa) {
    const capa = pagina.locator('input#file-loader').first();
    if (await capa.count()) await capa.setInputFiles(path.resolve(pasta, p.capa)).catch(() => console.log('   ⚠️ não consegui pôr a capa (o canal precisa estar verificado para capas personalizadas)'));
  }
  await clicar(pagina, 'tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
  // confere: "não é conteúdo para crianças" marcado e descrição preenchida
  const naoKids = await pagina.locator('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').first().getAttribute('aria-checked');
  if (naoKids !== 'true') throw new Error('não consegui marcar "não é conteúdo para crianças"');
  const descNaTela = (await pagina.locator('#description-textarea #textbox').first().textContent()) || '';
  if (p.descricao && descNaTela.trim().length < p.descricao.trim().length * 0.9) throw new Error('a descrição não entrou inteira');
  // conteúdo alterado/sintético (IA realista): pergunta em "Mostrar mais" — marca conforme o lote
  const sint = pagina.locator(`tp-yt-paper-radio-button[name="${ia ? 'VIDEO_HAS_ALTERED_CONTENT_YES' : 'VIDEO_HAS_ALTERED_CONTENT_NO'}"]`).first();
  if (await sint.count()) await sint.click({ timeout: 4000 }).catch(() => {});

  if (p.playlist) await porPlaylist(pagina, p.playlist);
  if (p.tags?.length) await porTags(pagina, p.tags);
  // categoria: a do vídeo ou a da ficha do canal (📺 Canais); sem nenhuma, fica a do YouTube
  const categoria = p.categoria || lerCadastro().canais.find((c) => c.id && c.id === canal?.id)?.categoria;
  if (categoria) {
    if (!(await pagina.locator('ytcp-uploads-dialog ytcp-form-select#category').first().isVisible().catch(() => false))) await clicar(pagina, 'ytcp-uploads-dialog ytcp-button#toggle-button'); // "Mostrar mais"
    await porCategoria(pagina, categoria);
    console.log(`   categoria ✔︎ (${categoria})`);
  }
  await pagina.screenshot({ path: path.join(pasta, 'ultimo-detalhes.png') }).catch(() => {});

  // avança até a Visibilidade (canal monetizado tem etapas a mais)
  const programar = pagina.locator('#second-container-expand-button').filter({ visible: true }).first();
  for (let i = 0; i < 8 && !(await programar.isVisible().catch(() => false)); i++) {
    await classificar(pagina, pasta, p);
    await clicar(pagina, '#next-button');
    await esperar(1500);
  }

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
  if (!new RegExp(`(^|\\D)0?${d.getDate()} de ${mes}.*${d.getFullYear()}`).test(dataTela) || horaTela !== d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }))
    throw new Error(`a data na tela ficou "${dataTela} ${horaTela}", diferente do combinado`);
  console.log(`   data na tela: ${dataTela} ${horaTela} ✔︎ · não é para crianças ✔︎ · descrição ✔︎`);

  // espera o arquivo terminar de subir: o botão "Programar" só fica ativo depois (até 40 min; vídeo longo pesado, até 100 min)
  const minutos = p.formato === 'longo' ? 100 : 40;
  const botao = pagina.locator('#done-button').first();
  for (let i = 0; ; i++) {
    const off = await botao.evaluate((b) => b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true').catch(() => true);
    if (!off) break;
    if (i > minutos * 12) throw new Error(`o envio do arquivo não terminou em ${minutos} minutos`);
    await esperar(5000);
  }
  // a caixa ytcp-uploads-dialog às vezes tem tamanho zero e parece "invisível" (26/12/2026): lê a janela de dentro e, se vier vazia, a página toda
  await esperarArquivo(async () => {
    for (const s of ['ytcp-uploads-dialog tp-yt-paper-dialog', 'ytcp-uploads-dialog', 'body']) {
      const t = await pagina.locator(s).first().innerText({ timeout: 5000 }).catch(() => '');
      if (t.trim()) return t;
    }
    return '';
  }, minutos);
  if (process.env.TESTE_ENVIO) { // modo teste: para antes de confirmar, com a janela aberta
    await pagina.screenshot({ path: path.join(pasta, 'teste-antes-de-salvar.png') });
    const e = new Error('modo teste: parei antes de salvar (veja teste-antes-de-salvar.png)'); e.teste = true; throw e;
  }
  await clicar(pagina, '#done-button');
  // confirmação: aparece a janela "Vídeo programado"/"ainda processando"; se não aparecer, NÃO conta como agendado
  // (o aviso "Ainda estamos verificando seu conteúdo… Volte antes da publicação em <data>" também é confirmação)
  const aviso = pagina.getByText(/Ainda estamos verificando seu conteúdo|Vídeo programado|Video scheduled|Processando vídeo|ficará público em|vai se tornar público/i).filter({ visible: true }).first();
  const ok = await Promise.race([
    pagina.locator('ytcp-uploads-still-processing-dialog, ytcp-video-share-dialog').filter({ visible: true }).first().waitFor({ state: 'visible', timeout: 90000 }),
    aviso.waitFor({ state: 'visible', timeout: 90000 }),
  ]).then(() => true, () => false);
  if (!ok) throw new Error('cliquei em Programar mas o YouTube não confirmou o agendamento');
  await esperar(1500);
  await pagina.getByRole('button', { name: /^(Ok|Fechar)$/ }).last().click({ timeout: 5000 }).catch(() => {});
  const link = (await pagina.locator('a.ytcp-video-info, .video-url-fadeable a').first().getAttribute('href').catch(() => null)) || '';
  await pagina.locator('#close-button, ytcp-button#close-button').first().click().catch(() => {});
  return link;
}

async function enviar(pasta, maximo = Infinity) {
  const arqPlano = path.join(pasta, 'plano.json');
  if (!fs.existsSync(arqPlano)) throw new Error('Faça o plano antes: node studio.mjs planejar "' + pasta + '"');
  const { plano } = lerJson(arqPlano, { plano: [] });
  const lote = lerJson(path.join(pasta, 'lote.json'), {});
  const enviados = lerEnviados(pasta);
  const canal = lote.canal || null, nomeCanal = canal?.nome || canalCombinado();
  if (canal && !(canal.nome && canal.arroba && canal.id)) throw new Error('no lote.json, "canal" precisa de nome, arroba e id');
  travar('enviando vídeos para ' + nomeCanal);
  let { navegador, pagina } = await conectar();
  let feitos = 0;
  try {
    if (canal) {
      const c = await trocarCanal(pagina, canal.arroba);
      pagina = c.pagina;
      if (c.id !== canal.id) throw new Error(`o id do canal aberto não é o de ${canal.nome}; nada foi enviado`);
      console.log(`📺 Canal no Studio: ${c.nome} (${c.arroba})`);
    } else console.log('📺 Canal no Studio: ' + await garantirCanal(pagina));
    for (const p of plano) {
      if (enviados[p.video]) continue;
      if (feitos >= maximo) { console.log(`\n⏸️ Parei em ${feitos}, como pedido.`); return; }
      let quando = p.publishAt;
      if (new Date(quando) < new Date(Date.now() + 60 * 60000)) quando = proximosHorarios([p.formato], ocupados(Object.values(enviados), nomeCanal))[0];
      console.log(`▶︎ ${p.titulo}  →  ${mostrarData(quando)} [${p.formato}]`);
      try {
        const link = await subirUm(pagina, pasta, p, quando, !!(p.ia ?? lote.ia), canal);
        feitos++;
        enviados[p.video] = { publishAt: quando, formato: p.formato, titulo: p.titulo, link, canal: nomeCanal };
        fs.writeFileSync(path.join(pasta, 'enviados.json'), JSON.stringify(enviados, null, 2));
        fs.writeFileSync(REGISTRO, JSON.stringify([...registro().filter((v) => !(v.titulo === p.titulo && norm(v.canal || canalCombinado()) === norm(nomeCanal))), enviados[p.video]], null, 2));
        console.log('   ✅ agendado' + (link ? ' · ' + link : ''));
      } catch (e) {
        if (e.teste) { console.log('🧪 ' + e.message); return; }
        await pagina.screenshot({ path: path.join(pasta, 'erro-envio.png') }).catch(() => {});
        if (!(await sairDoEnvio(pagina).catch(() => false))) console.log('   ⚠️ a janela de envio não fechou; confira se o rascunho ficou salvo');
        if (e.limite) { console.log(`\n⏸️ ${e.message} ${Object.keys(enviados).length} já foram. Amanhã rode o mesmo comando que ele continua daqui.`); return; }
        throw new Error(`Travou em "${p.titulo}": ${e.message.split('\n')[0]} (print salvo em erro-envio.png)`);
      }
    }
    console.log('\n🎉 Lote concluído. Confira em studio.youtube.com → Conteúdo.');
  } finally {
    if (canal && lote.voltarPara && !process.env.TESTE_ENVIO) await trocarCanal(pagina, lote.voltarPara).then((c) => console.log('↩️ Opera de volta em ' + c.nome), (e) => console.log('⚠️ não voltei de canal: ' + e.message.split('\n')[0]));
    await navegador.close().catch(() => {}); // só desconecta; o Chrome continua aberto
  }
}

// ---------- comandos
const [cmd, arg] = process.argv.slice(2);
if (path.resolve(process.argv[1] || '') === fileURLToPath(import.meta.url)) {
  try {
    if (cmd === 'entrar') {
      const { navegador, pagina } = await conectar();
      await pagina.goto('https://studio.youtube.com', { waitUntil: 'domcontentloaded' });
      console.log('🔐 Abri o Opera da Claudete. Faça login com o seu e-mail e escolha o canal ' + (canalCombinado() || 'certo') + '. Depois rode: node studio.mjs conferir');
      await navegador.close();
    } else if (cmd === 'conferir') {
      const { navegador, pagina } = await conectar();
      try {
        if (!(await abrirStudio(pagina))) console.log('❌ Ainda não está logado. Clique em 🔐 Entrar na conta e entre na janela que abrir.');
        else {
          const atual = await nomeDoCanal(pagina), quer = canalCombinado();
          console.log(`📺 Studio aberto no canal: ${atual || '(não consegui ler)'}`);
          console.log(!quer || norm(atual) === norm(quer) ? '✅ Canal certo, pronto para postar.' : `⚠️ CANAL ERRADO: o combinado é "${quer}". Troque pela foto no canto de cima → Trocar de conta.`);
          const ag = registro();
          console.log(ag.length ? `🗓️ Agendados pela Claudete (${ag.length}):\n` + ag.map((v) => `   ${mostrarData(v.publishAt)}  [${v.formato}]  ${v.titulo}  (${v.canal || canalCombinado()})`).join('\n') : '🗓️ Nenhum vídeo agendado pela Claudete.');
        }
      } finally { await navegador.close(); }
    } else if (cmd === 'olhar') {
      const { navegador, pagina } = await conectar();
      const f = path.resolve(arg || 'studio-tela.png'); await pagina.screenshot({ path: f }); console.log('📸 ' + f); await navegador.close();
    } else if (cmd === 'planejar') planejar(path.resolve(arg || '.'));
    else if (cmd === 'enviar') await enviar(path.resolve(arg || '.'), Number(process.argv[4]) || Infinity);
    else console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 17).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  } catch (e) { console.error('❌ ' + e.message); process.exit(1); }
}
