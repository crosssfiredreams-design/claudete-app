// Conexão robusta com o Opera da Claudete (porta 9333), usada por todos os scripts do YouTube.
// Resolve sozinho o que antes travava e exigia o usuário clicar/atualizar:
//  1) aviso "Recarregar site? / Sair do site? (alterações podem não ser salvas)" → aceita sozinho
//     (antes de conectar, pelo CDP cru, porque com o aviso aberto o playwright nem conecta; e depois, a cada aviso novo);
//  2) aba travada ou em branco → recarrega sozinha e espera o Studio voltar;
//  3) conexão que não responde → tenta de novo (até 3 vezes).
// a peça que controla o navegador: a desta pasta ou a que já vem com a Claudete em ferramentas/
const { chromium } = await import('playwright-core').catch(() => import('../ferramentas/node_modules/playwright-core/index.mjs')).catch(() => { throw new Error('falta a peça que controla o navegador (playwright-core)'); });

export const PORTA_PADRAO = 9333;
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

async function cdpCru(wsUrl, comandos, ms = 8000) {
  // manda comandos CDP direto para uma aba (funciona mesmo com aviso aberto)
  const ws = new WebSocket(wsUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; setTimeout(j, ms); });
  const resp = [];
  let id = 0;
  for (const [method, params] of comandos) {
    const meu = ++id;
    resp.push(await new Promise((res) => {
      const t = setTimeout(() => res({ timeout: true }), ms);
      ws.addEventListener('message', function h(m) { const d = JSON.parse(m.data); if (d.id === meu) { clearTimeout(t); ws.removeEventListener('message', h); res(d); } });
      ws.send(JSON.stringify({ id: meu, method, params: params || {} }));
    }));
  }
  ws.close();
  return resp;
}

// Fecha avisos do navegador presos em qualquer aba (aceita = sai/recarrega). Devolve quantos fechou.
export async function destravarAvisos(porta = PORTA_PADRAO) {
  let fechados = 0;
  const abas = await (await fetch(`http://127.0.0.1:${porta}/json/list`)).json().catch(() => []);
  for (const a of abas.filter((t) => t.type === 'page' && t.webSocketDebuggerUrl)) {
    const [r] = await cdpCru(a.webSocketDebuggerUrl, [['Page.handleJavaScriptDialog', { accept: true }]]).catch(() => [{}]);
    if (r && r.result) { fechados++; console.log('   🔓 fechei um aviso do navegador ("Recarregar/Sair do site?") em ' + a.url.slice(0, 60)); }
  }
  return fechados;
}

// A aba responde? Se não (travada/branca), recarrega pelo CDP cru.
export async function garantirAbaViva(porta = PORTA_PADRAO, filtro = 'studio.youtube.com') {
  const abas = await (await fetch(`http://127.0.0.1:${porta}/json/list`)).json().catch(() => []);
  const a = abas.find((t) => t.type === 'page' && t.url.includes(filtro));
  if (!a) return;
  const [r] = await cdpCru(a.webSocketDebuggerUrl, [['Runtime.evaluate', { expression: '!!document.body && document.body.innerText.length', returnByValue: true }]], 15000).catch(() => [{ timeout: true }]);
  const viva = r && r.result && r.result.result && r.result.result.value > 50;
  if (!viva) {
    console.log('   ♻️ a aba do Studio estava travada/em branco — recarregando sozinho');
    await destravarAvisos(porta);
    await cdpCru(a.webSocketDebuggerUrl, [['Page.reload', { ignoreCache: true }]], 15000).catch(() => {});
    await esperar(8000);
    await destravarAvisos(porta);
    if (!(await abaResponde(a.webSocketDebuggerUrl))) {
      // aviso "nativo" preso (aberto quando nenhum script estava ligado) não aceita comando → troca a aba
      console.log('   🔁 a aba continuou presa num aviso — fechando ela e abrindo uma nova do Studio');
      await fetch(`http://127.0.0.1:${porta}/json/new?https://studio.youtube.com`, { method: 'PUT' }).catch(() => {});
      await fetch(`http://127.0.0.1:${porta}/json/close/${a.id}`).catch(() => {});
      await esperar(6000);
    }
  }
}

async function abaResponde(wsUrl) {
  const [r] = await cdpCru(wsUrl, [['Runtime.evaluate', { expression: '1', returnByValue: true }]], 5000).catch(() => [{ timeout: true }]);
  return !!(r && r.result);
}

// Fecha abas que ficaram presas num aviso nativo (qualquer site). Usado no teste.
export async function trocarAbasPresas(porta = PORTA_PADRAO) {
  let n = 0;
  const abas = await (await fetch(`http://127.0.0.1:${porta}/json/list`)).json().catch(() => []);
  for (const a of abas.filter((t) => t.type === 'page' && t.webSocketDebuggerUrl)) {
    if (await abaResponde(a.webSocketDebuggerUrl)) continue;
    await fetch(`http://127.0.0.1:${porta}/json/close/${a.id}`).catch(() => {});
    n++;
  }
  return n;
}

// Conecta com o playwright já preparado: avisos aceitos sozinhos, reconexão se travar.
export async function conectarOpera(porta = PORTA_PADRAO) {
  let ultimoErro;
  for (let tentativa = 1; tentativa <= 3; tentativa++) {
    await destravarAvisos(porta);
    await garantirAbaViva(porta).catch(() => {});
    try {
      const navegador = await chromium.connectOverCDP(`http://127.0.0.1:${porta}`, { isLocal: true, timeout: 25000 });
      for (const ctx of navegador.contexts()) {
        const prender = (pg) => pg.on('dialog', (d) => { console.log('   🔓 aviso do navegador aceito sozinho: ' + (d.message() || d.type())); d.accept().catch(() => {}); });
        ctx.pages().forEach(prender);
        ctx.on('page', prender);
      }
      return navegador;
    } catch (e) {
      ultimoErro = e;
      console.log(`   ⏳ o Opera não respondeu (tentativa ${tentativa}/3) — destravando e tentando de novo`);
      await esperar(5000);
    }
  }
  throw new Error('O Opera da Claudete não respondeu nem depois de destravar: ' + (ultimoErro?.message || '').split('\n')[0]);
}

// Fecha a janela de envio de vídeo do Studio do jeito certo: espera terminar de subir e de salvar e clica no ✕ (fica como rascunho).
// Sair da página com ela aberta perde o rascunho e prende a aba no aviso "Sair do site?". Devolve true se não sobrou janela aberta.
export async function sairDoEnvio(pagina, ms = 300000) {
  const janela = pagina.locator('ytcp-uploads-dialog').filter({ visible: true }).first();
  const aberta = () => pagina.evaluate(() => [...document.querySelectorAll('ytcp-uploads-dialog tp-yt-paper-dialog, ytcp-uploads-dialog #dialog')].some((e) => e.getClientRects().length)).catch(() => false);
  if (!(await aberta())) return true;
  const fim = Date.now() + ms;
  for (let calmo = 0; calmo < 3 && Date.now() < fim;) { // 3 leituras seguidas sem "Salvando"/"Enviando 40%"
    const t = await janela.innerText({ timeout: 3000 }).catch(() => '');
    calmo = /Salvando|Enviando\s+\d+\s*%|Envio em \d+\s*%|\d+\s*%\s+enviad/i.test(t) ? 0 : calmo + 1;
    await esperar(1000);
  }
  for (let i = 0; i < 3 && (await aberta()); i++) {
    await pagina.locator('#ytcp-uploads-dialog-close-button, ytcp-uploads-dialog button[aria-label="Salvar e fechar"], ytcp-uploads-dialog #close-button').filter({ visible: true }).first().click({ timeout: 5000 }).catch(() => {});
    await esperar(2500);
  }
  return !(await aberta());
}

// page.goto que tolera o "ERR_ABORTED" do Studio e confere se chegou
export async function irPara(pagina, url, esperarSeletor, ms = 60000) {
  for (let i = 0; i < 3; i++) {
    await pagina.goto(url, { waitUntil: 'domcontentloaded' }).catch(() => {});
    if (!esperarSeletor) return;
    const ok = await pagina.locator(esperarSeletor).first().waitFor({ timeout: ms }).then(() => true, () => false);
    if (ok) return;
    console.log('   ♻️ a página não carregou — tentando de novo');
    await destravarAvisos();
    await pagina.reload({ waitUntil: 'domcontentloaded' }).catch(() => {});
    await esperar(4000);
  }
  throw new Error('não consegui abrir ' + url);
}
