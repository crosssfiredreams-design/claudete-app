// Plano B da Claudete, tudo local e offline:
//  - cérebro reserva: modelo do Ollama (qwen3:14b / gemma3:12b) quando o Claude ou a internet caem
//  - voz reserva: servidor de voz local (Kokoro / Piper / vozes do Mac) quando o ElevenLabs cai
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { WIN, LIGAR_OLLAMA } from './sistema.mjs';
import dns from 'node:dns/promises';
import path from 'node:path';
import fs from 'node:fs';
import { imagensDoTexto, lerTexto, base64 } from './ver-imagem.mjs'; // 👁️ ler prints offline
import { pesquisar } from './pesquisa.mjs'; // 🔎 pesquisa na internet (Bing/DuckDuckGo, sem conta)
import * as offline from './offline.mjs'; // 📴 ferramentas que a pessoa baixou para usar sem internet
import { geminiDisponivel, perguntarGemini, conversarGemini } from './gemini.mjs'; // 💎 Gemini grátis antes do modelo local

const LOCAL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'local');
const OLLAMA_PROPRIO = 'http://127.0.0.1:11434';
let OLLAMA = OLLAMA_PROPRIO; // muda sozinho para o motor baixado pela Claudete, se a pessoa baixou as ferramentas offline
const VOZ = 'http://127.0.0.1:4546';
export const MODELO_RESERVA = process.env.CLAUDETE_MODELO_LOCAL || 'qwen3:14b';

// ---------- detectar problema de rede / do Claude ----------
export async function online() {
  try { await Promise.race([dns.lookup('api.anthropic.com'), new Promise((_, r) => setTimeout(() => r(new Error('timeout')), 1500))]); return true; }
  catch { return false; }
}
export const pareceFalha = (t = '') =>
  /ENOTFOUND|ECONNREFUSED|ECONNRESET|ETIMEDOUT|EAI_AGAIN|network|fetch failed|connection|offline|overloaded|529|503|502|500|rate.?limit|usage limit|limit reached|(hit|reached) your .{0,30}limit|Credit balance|API Error|unable to connect|socket hang up/i.test(String(t));

// modelo local que enxerga imagens: o escolhido, se ele enxergar; senão o primeiro instalado que enxergue (ex.: gemma3)
async function modeloComVisao(preferido) {
  try {
    const r = await fetch(OLLAMA + '/api/tags', { signal: AbortSignal.timeout(2000) });
    const ms = (await r.json()).models || [];
    const ve = (m) => (m.capabilities || []).includes('vision') || (m.details?.families || []).includes('clip');
    return (ms.find((m) => m.name === preferido && ve(m)) || ms.find(ve))?.name || null;
  } catch { return null; }
}

// modelos de conversa instalados no Ollama; null = o Ollama não está rodando
export async function modelosLocais() {
  if (offline.cerebroPronto()) { // o modelo baixado pela Claudete vem primeiro: foi testado e enxerga imagens
    const u = await offline.ligarOllama().catch((e) => { console.log('[offline]', e.message); return null; }), ms = u && await listarModelos(u);
    if (ms?.length) { OLLAMA = u; return ms; }
  }
  OLLAMA = OLLAMA_PROPRIO; return listarModelos(OLLAMA);
}
// o mesmo, só para mostrar na tela: não liga o motor à toa
export const modelosNaTela = async () => (offline.cerebroPronto() ? [offline.MODELO] : listarModelos(OLLAMA_PROPRIO));
async function listarModelos(url) {
  try {
    const r = await fetch(url + '/api/tags', { signal: AbortSignal.timeout(1500) });
    if (!r.ok) return null;
    return ((await r.json()).models || []).filter((m) => !m.capabilities || m.capabilities.includes('completion')).map((m) => m.name);
  } catch { return null; }
}
export async function ollamaOk() { return !!(await modelosLocais()); }
// cada computador tem os seus modelos: usa o preferido se existir; senão, o primeiro instalado
export const escolherModelo = (preferido, instalados) => (instalados?.includes(preferido) ? preferido : instalados?.[0] || null);
const semCerebro = () => 'Para conversar mesmo quando o Claude não responde, tenha um cérebro reserva de graça: cole a chave grátis do Google Gemini em 🔑 APIs'
  + ', ou baixe as ferramentas em ⚙️ Configurações → Sem internet.';
// texto curto sem o Claude (corrigir o ditado): Gemini grátis → modelo local
export async function perguntarReserva(prompt, prazo = 40000) {
  const fim = Date.now() + prazo;
  if (geminiDisponivel()) {
    const r = await Promise.race([perguntarGemini(prompt, { maxTokens: 4096 }).catch(() => ''), new Promise((ok) => setTimeout(ok, prazo, '').unref())]);
    if (r) return r;
  }
  const modelo = escolherModelo(MODELO_RESERVA, await modelosLocais()), resta = fim - Date.now();
  if (!modelo || resta < 1000) throw new Error('nenhum cérebro reserva disponível');
  const r = await fetch(OLLAMA + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(resta),
    body: JSON.stringify({ model: modelo, messages: [{ role: 'user', content: prompt }], stream: false, options: { temperature: 0 }, ...(/^qwen3/.test(modelo) ? { think: false } : {}) }) });
  if (!r.ok) throw new Error(`o modelo local respondeu com erro ${r.status}`);
  return ((await r.json()).message?.content || '').trim();
}

// ---------- cérebro reserva ----------
const SISTEMA = `Você é a Claudete, assistente pessoal do usuário, em modo RESERVA (rodando no Gemini grátis ou num modelo local do computador,
porque o Claude está indisponível). Responda sempre em português do Brasil, de forma direta e amigável.
Você NÃO consegue executar comandos, abrir arquivos nem mexer no computador neste modo: só conversar,
escrever textos, roteiros, ideias, legendas, descrições e explicar. Se pedirem algo que precise disso, diga com
naturalidade que isso fica para quando o Claude voltar e ofereça o que dá para adiantar em texto.
PROBLEMAS NO COMPUTADOR: comece pelo mais simples e seguro (reiniciar, fechar programas, liberar espaço apagando o que a pessoa
reconhece). NUNCA sugira formatar ou reinstalar o sistema, desligar antivírus ou atualizações, mexer no registro, apagar pastas do
sistema, nem comando de terminal que apaga coisas. Se só isso resolver, diga para procurar um técnico de confiança e salvar os arquivos antes.
Não invente nomes de programas ou comandos: se não tiver certeza, diga que não sabe.`;

// só entra quando houve pesquisa: sem isso o modelo pequeno copiava o bloco na resposta
const COM_PESQUISA = `\n\nPESQUISA NA INTERNET: a Claudete pesquisou, e os resultados estão no fim da mensagem do usuário.
Baseie a resposta NELES (não na sua memória), cite as fontes com [1], [2]… logo depois da informação, e se os resultados
não responderem a pergunta, diga isso com sinceridade. Nunca invente links, números, preços ou datas. Não liste as fontes
no final (a Claudete já mostra a lista).`;

// só quando o assunto é roteiro: em outros assuntos o modelo pequeno misturava estas regras na resposta
const ROTEIRO = `\n\nRoteiros de vídeo do canal: desenhos 3D curtos (Reels 9:16, 30–40 s), humor de meme brasileiro, narrador com frases curtas,
falas dos personagens, gancho nos 2 primeiros segundos e virada engraçada no final; palavrão vira "piii".`;

// manual de login (ajuda-login.md): o cérebro offline usa pra guiar o usuário quando o login do Claude cai
function manualLogin() {
  try { return fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), 'ajuda-login.md'), 'utf8'); } catch { return ''; }
}

function historico(conv, texto, motivo = '') {
  let sistema = SISTEMA + (/roteiro|reels?\b|shorts?\b/i.test(texto) ? ROTEIRO : '');
  const manual = manualLogin();
  if (manual && WIN) sistema += '\n\nATENÇÃO: este computador é WINDOWS. No manual abaixo, siga sempre as partes marcadas como Windows.';
  if (manual) sistema += `\n\nIMPORTANTE: só fale do Claude ter caído, de login ou deste manual se o usuário PERGUNTAR disso (login, erro do Claude,
"não conecta", print de erro). Em qualquer outro assunto, responda só o que ele pediu, sem avisos sobre o Claude (a Claudete já mostra esse aviso).
Se o usuário falar de login, de erro, de "não conecta", ou mandar um print/erro, siga ESTE manual e passe os passos
numerados e os comandos exatos (cada comando sozinho numa linha, entre crases). Não invente comandos que não estão no manual.
Quando ele mandar um print, você recebe o TEXTO LIDO DO PRINT (e, no modelo que enxerga, a própria imagem):
use isso pra dizer exatamente o que o erro significa e qual passo do manual resolve.\n\n${manual}`;
  if (motivo) sistema += `\n\nO ERRO QUE FEZ O CLAUDE CAIR AGORA FOI: ${String(motivo).slice(0, 400)}\nUse esse erro pra dizer qual passo do manual resolve — MAS só se ele perguntar de login/erro; senão não comente.`;
  const msgs = [{ role: 'system', content: sistema }];
  for (const m of conv.mensagens.slice(-21, -1)) {
    if (m.papel === 'usuario') msgs.push({ role: 'user', content: m.texto });
    else {
      const t = (m.partes || []).filter((p) => p.tipo === 'texto').map((p) => p.texto).join('\n').trim();
      if (t) msgs.push({ role: 'assistant', content: t.slice(0, 6000) });
    }
  }
  msgs.push({ role: 'user', content: texto });
  return msgs;
}

// ---------- 🔎 decidir se precisa pesquisar (e o quê) ----------
const PEDIU_PESQUISA = /\b(pesquis\w*|procur\w*|busc\w*|googl\w*|na internet|na net|na web)\b/i;
const ATUAL = /\b(hoje|agora|atual\w*|últim\w*|ultim\w*|novo|nova|preço|preco|quanto custa|cotação|notícia|noticia|previsão|resultado|placar|lançamento|versão|versao|20\d\d)\b/i;

export async function decidirBusca(modelo, msgs, usarGemini = false) {
  const usuario = msgs[msgs.length - 1].content;
  const antes = msgs.slice(1, -1).slice(-4).map((m) => `${m.role === 'user' ? 'Usuário' : 'Claudete'}: ${String(m.content).slice(0, 400)}`).join('\n');
  const pediu = PEDIU_PESQUISA.test(usuario);
  const prompt = `Hoje é ${new Date().toLocaleDateString('pt-BR')}. Você decide se a Claudete precisa PESQUISAR NA INTERNET para responder bem a ÚLTIMA mensagem do usuário.
PESQUISE quando precisar de fatos que podem ter mudado ou que um modelo pequeno pode errar: erros e mensagens de programas, como instalar/configurar/consertar algo,
preços, notícias, datas, versões, regras de sites (YouTube, Instagram…), clima, pessoas, lugares, produtos, qualquer pergunta factual específica.
NÃO pesquise para: conversa, cumprimento, opinião, escrever roteiro/texto/legenda/ideia criativa, traduzir, resumir o que ele mandou, ou login do Claude (já tem manual).
${pediu ? 'O usuário PEDIU para pesquisar: pesquise.\n' : ''}Responda SÓ com uma linha:
- a busca para o buscador (até 10 palavras, sem nomes de pessoas da família, sem e-mail, sem dados pessoais; termos técnicos e mensagens de erro podem ficar em inglês)
- ou a palavra NAO
${antes ? '\nConversa recente:\n' + antes + '\n' : ''}
ÚLTIMA mensagem do usuário: ${String(usuario).slice(0, 1500)}`;
  try {
    let resposta = null;
    if (usarGemini) resposta = await perguntarGemini(prompt).catch(() => null); // 💎 mais rápido e esperto; se falhar, o local decide
    if (resposta === null) {
      const r = await fetch(OLLAMA + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(40000),
        body: JSON.stringify({ model: modelo, messages: [{ role: 'user', content: prompt }], stream: false, think: false, options: { temperature: 0, num_predict: 40, num_ctx: 4096 } }) });
      resposta = (await r.json()).message?.content || '';
    }
    let q = resposta.split('\n').map((l) => l.trim()).find(Boolean) || '';
    q = q.replace(/^[-*•\s]*(busca|pesquisa|query)\s*:\s*/i, '').replace(/^["'“”`]+|["'“”`]+$/g, '').trim();
    // "NA" sozinho é um "NAO" que veio cortado
    if (!q || /^n[aã]o\b|^n[aã]?\W*$/i.test(q)) return pediu ? String(usuario).replace(PEDIU_PESQUISA, ' ').slice(0, 150) : null;
    return q.slice(0, 150);
  } catch { return pediu || ATUAL.test(usuario) ? String(usuario).slice(0, 150) : null; }
}

export async function executarLocal(conv, texto, res, { motivo = '', modelo = MODELO_RESERVA, soLocal = false, salvar, msg } = {}) {
  const ev = (o) => { if (!res.writableEnded) res.write(`data: ${JSON.stringify(o)}\n\n`); };
  if (!msg) { msg = { papel: 'assistente', partes: [], inicio: Date.now() }; conv.mensagens.push(msg); }
  const temNet = await online();
  // 💎 Gemini grátis (nuvem) primeiro, se tiver internet e chave; senão / se falhar, modelo local
  // soLocal: a pessoa escolheu "🏠 Local" no seletor, então a conversa não vai para o Gemini
  const usarGemini = !soLocal && temNet && geminiDisponivel();
  const instalados = await modelosLocais(), temModelo = escolherModelo(modelo, instalados);
  if (temModelo) modelo = temModelo;
  if (!usarGemini && !temModelo) {
    // sem login, o aviso 🔑 já explicou; nos outros casos o motivo vem primeiro, porque é ele que a pessoa precisa resolver
    const porque = motivo && !/log ?in|401|oauth/i.test(motivo) ? `O Claude não respondeu: ${String(motivo).slice(0, 250)}\n\n` : '';
    const e = porque + semCerebro();
    msg.partes.push({ tipo: 'aviso', texto: e }); salvar?.(conv); ev({ t: 'fim', erro: e }); return res.end();
  }
  msg.cerebro = usarGemini ? 'gemini' : 'local:' + modelo;
  const quem = usarGemini ? `o Gemini grátis${temModelo ? ` (se ele falhar, o modelo local ${modelo})` : ''}` : `o modelo local ${modelo}`;
  const aviso = `🏠 Modo reserva: respondendo com ${quem} — pesquisa na internet quando precisar; sem mexer no computador${motivo ? ' — motivo: ' + String(motivo).slice(0, 160) : ''}.`;
  msg.partes.push({ tipo: 'aviso', texto: aviso });
  ev({ t: 'aviso', texto: aviso });
  ev({ t: 'inicio', modelo: usarGemini ? 'gemini' : modelo });
  const t0 = Date.now();
  let out = '';
  try {
    const msgs = historico(conv, texto, motivo);
    // 👁️ prints/imagens anexados: lê o texto com o leitor da Apple e, se der, manda a imagem pro modelo que enxerga
    const imgs = imagensDoTexto(texto);
    if (imgs.length) {
      const av = `👁️ Lendo ${imgs.length > 1 ? imgs.length + ' imagens' : 'o print'} (offline)…`;
      msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
      const lidos = await lerTexto(imgs).catch(() => []);
      const ultima = msgs[msgs.length - 1];
      for (const l of lidos) if (l.texto) ultima.content += `\n\n[TEXTO LIDO DO PRINT ${path.basename(l.caminho)}]:\n${l.texto.slice(0, 4000)}`;
    }
    // 🎤 áudios anexados: viram texto aqui mesmo
    const audios = offline.ouvirPronto() ? offline.audiosDoTexto(texto) : [];
    for (const a of audios) {
      const av = `🎤 Ouvindo ${path.basename(a)} (offline)…`; msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
      const dito = await offline.ouvirAudio(await fs.promises.readFile(a), 15 * 60e3).catch(() => null);
      msgs[msgs.length - 1].content += `\n\n[ÁUDIO ${path.basename(a)}, já transcrito para você]:\n${dito === null ? '(não consegui abrir este áudio)' : dito.slice(0, 12000) || '(sem fala)'}`;
    }
    // 🔎 pesquisa na internet: o modelo decide se precisa (ou o usuário pediu "pesquisa…")
    let fontes = [];
    const ultimaMsg = msgs[msgs.length - 1];
    if (temNet && !audios.length) {
      const busca = await decidirBusca(modelo, msgs, usarGemini);
      if (busca) {
        const av = `🔎 Pesquisando na internet: “${busca}”…`;
        msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
        try {
          const p = await pesquisar(busca);
          fontes = p.fontes;
          if (fontes.length) msgs[0].content += COM_PESQUISA;
          ultimaMsg.content += `\n\n[RESULTADOS DA PESQUISA NA INTERNET — busca: "${p.busca}" — hoje é ${new Date().toLocaleDateString('pt-BR')}]\n${p.contexto}\n[FIM DOS RESULTADOS]`;
          const ok = `🔎 Li ${fontes.filter((f) => f.texto).length} páginas de ${fontes.length} resultados (${p.buscador}).`;
          msg.partes.push({ tipo: 'aviso', texto: ok }); ev({ t: 'aviso', texto: ok });
        } catch (e) {
          const er = `🔎 Não consegui pesquisar (${String(e.message).slice(0, 160)}). Vou responder com o que eu já sei.`;
          msg.partes.push({ tipo: 'aviso', texto: er }); ev({ t: 'aviso', texto: er });
        }
      }
    }
    const fotos = imgs.length ? (await Promise.all(imgs.map((c) => base64(c).catch(() => null)))).filter(Boolean) : [];

    // 💎 1º: Gemini grátis (enxerga prints também)
    let feito = false;
    if (usarGemini) {
      try {
        const g = await conversarGemini(fotos.length ? [...msgs.slice(0, -1), { ...ultimaMsg, images: fotos }] : msgs,
          (d) => { out += d; ev({ t: 'delta', texto: d }); }, { temperatura: fontes.length ? 0.3 : 0.7 });
        msg.cerebro = 'gemini:' + g.modelo; feito = true;
      } catch (e) {
        if (e.parcial) { // já tinha escrito parte da resposta: guarda o que veio e avisa
          const av = `💎 O Gemini parou no meio (${e.message}). Pergunte de novo que eu completo.`;
          out += '\n\n' + av; ev({ t: 'delta', texto: '\n\n' + av }); feito = true;
        } else {
          if (!temModelo) throw new Error(`${e.message}. ${semCerebro()}`);
          const av = `💎 Gemini indisponível (${e.message}) — respondendo com o modelo local ${modelo}.`;
          msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
          msg.cerebro = 'local:' + modelo;
          if (!(await ollamaOk())) throw new Error('o Ollama (modelo local) também não está rodando. ' + LIGAR_OLLAMA);
        }
      }
    }

    // 🏠 2º: modelo local (Ollama)
    if (!feito) {
    if (fotos.length) {
      const visao = await modeloComVisao(modelo);
      if (visao) {
        ultimaMsg.images = fotos;
        if (visao !== modelo) { modelo = visao; msg.cerebro = 'local:' + modelo; ev({ t: 'aviso', texto: `👁️ Usando o ${modelo}, que enxerga imagens.` }); }
      }
    }
    const r = await fetch(OLLAMA + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: modelo, messages: msgs, stream: true, think: false, options: { temperature: fontes.length ? 0.3 : 0.7, num_ctx: fontes.length ? 16384 : 8192, num_predict: 3000 } }) });
    if (!r.ok) throw new Error(`Ollama ${r.status}: ${await r.text()}`);
    const dec = new TextDecoder(); let buf = '';
    for await (const pedaco of r.body) {
      buf += dec.decode(pedaco, { stream: true });
      let i; while ((i = buf.indexOf('\n')) >= 0) {
        const l = buf.slice(0, i); buf = buf.slice(i + 1); if (!l.trim()) continue;
        const o = JSON.parse(l); const d = o.message?.content || '';
        if (d) { out += d; ev({ t: 'delta', texto: d }); }
      }
    }
    } // fim do modelo local
    if (fontes.length) { // lista das fontes da pesquisa, numeradas igual às citações [1], [2]…
      const lista = '\n\n**🔎 Fontes:**\n' + fontes.slice(0, 6).map((f, i) => `${i + 1}. [${f.titulo.replace(/[[\]]/g, '')}](${f.url})`).join('\n');
      out += lista; ev({ t: 'delta', texto: lista });
    }
    msg.partes.push({ tipo: 'texto', texto: out });
    msg.duracao = Date.now() - t0; msg.custo = 0;
    salvar?.(conv);
    ev({ t: 'fim', custo: 0, duracao: msg.duracao });
  } catch (e) {
    if (out) msg.partes.push({ tipo: 'texto', texto: out });
    msg.partes.push({ tipo: 'aviso', texto: 'Cérebro reserva falhou: ' + e.message }); salvar?.(conv);
    ev({ t: 'fim', erro: 'Cérebro reserva falhou: ' + e.message });
  }
  res.end();
}

// este computador já tem voz e cérebro offline próprios? (ex.: o Mac mestre) então não precisa baixar nada
export const ouvirOffline = () => offline.ouvirPronto();
export const jaTemOffline = async () => vozAntiga() && !!(await listarModelos(OLLAMA_PROPRIO))?.length;

// ---------- voz reserva ----------
let procVoz = null, subindo = null;
const PY_VOZ = path.join(LOCAL, 'vozes-env', ...(WIN ? ['Scripts', 'python.exe'] : ['bin', 'python']));
// quem não baixou a voz offline usa a voz do próprio computador
const vozAntiga = () => fs.existsSync(PY_VOZ) && fs.existsSync(path.join(LOCAL, 'voz_servidor.py'));
export const vozLocalInstalada = () => vozAntiga() || offline.vozPronta();
async function vozOk() { try { return (await fetch(VOZ, { signal: AbortSignal.timeout(800) })).ok; } catch { return false; } }
async function garantirVoz() {
  if (await vozOk()) return;
  if (!subindo) subindo = (async () => {
    if (!vozAntiga()) throw new Error('a voz offline não está instalada');
    procVoz = spawn(PY_VOZ, [path.join(LOCAL, 'voz_servidor.py')], { stdio: 'ignore', detached: false, windowsHide: true });
    procVoz.on('error', () => { procVoz = null; }); procVoz.on('exit', () => { procVoz = null; });
    for (let i = 0; i < 60; i++) { if (await vozOk()) return; await new Promise((r) => setTimeout(r, 500)); }
    throw new Error('servidor de voz local não respondeu');
  })().finally(() => { subindo = null; });
  return subindo;
}
export async function ttsLocal(texto, { motor = process.env.CLAUDETE_VOZ_LOCAL_MOTOR || 'kokoro', voz = process.env.CLAUDETE_VOZ_LOCAL || 'pf_dora', vel = 1.0 } = {}) {
  let url = VOZ;
  if (!vozAntiga() && offline.vozPronta()) url = await offline.ligarVoz(); else await garantirVoz();
  const r = await fetch(url + '/falar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, motor, voz, vel }), signal: AbortSignal.timeout(60000) });
  if (!r.ok) throw new Error('voz local: ' + (await r.text()));
  return Buffer.from(await r.arrayBuffer());
}
process.on('exit', () => procVoz?.kill());
