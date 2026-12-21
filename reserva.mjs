// Plano B da Claudete, tudo local e offline:
//  - cérebro reserva: modelo do Ollama (qwen3:14b / gemma3:12b) quando o Claude ou a internet caem
//  - voz reserva: servidor de voz local (Kokoro / Piper / vozes do Mac) quando o ElevenLabs cai
import { spawn } from 'node:child_process';
import dns from 'node:dns/promises';
import path from 'node:path';
import fs from 'node:fs';
import { imagensDoTexto, lerTexto, base64 } from './ver-imagem.mjs'; // 👁️ ler prints offline
import { pesquisar } from './pesquisa.mjs'; // 🔎 pesquisa na internet (Bing/DuckDuckGo, sem conta)
import { geminiDisponivel, perguntarGemini, conversarGemini } from './gemini.mjs'; // 💎 Gemini grátis antes do modelo local

const LOCAL = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'local');
const OLLAMA = 'http://127.0.0.1:11434';
const VOZ = 'http://127.0.0.1:4546';
export const MODELO_RESERVA = process.env.CLAUDETE_MODELO_LOCAL || 'qwen3:14b';

// ---------- detectar problema de rede / do Claude ----------
export async function online() {
  try { await Promise.race([dns.lookup('api.anthropic.com'), new Promise((_, r) => setTimeout(() => r(new Error('timeout')), 1500))]); return true; }
  catch { return false; }
}
export const pareceFalha = (t = '') =>
  /ENOTFOUND|ECONNREFUSED|ECONNRESET|ETIMEDOUT|EAI_AGAIN|network|fetch failed|connection|offline|overloaded|529|503|502|500|rate.?limit|usage limit|limit reached|Credit balance|API Error|unable to connect|socket hang up/i.test(String(t));

// modelo local que enxerga imagens: o escolhido, se ele enxergar; senão o primeiro instalado que enxergue (ex.: gemma3)
async function modeloComVisao(preferido) {
  try {
    const r = await fetch(OLLAMA + '/api/tags', { signal: AbortSignal.timeout(2000) });
    const ms = (await r.json()).models || [];
    const ve = (m) => (m.capabilities || []).includes('vision') || (m.details?.families || []).includes('clip');
    return (ms.find((m) => m.name === preferido && ve(m)) || ms.find(ve))?.name || null;
  } catch { return null; }
}

export async function ollamaOk() {
  try { const r = await fetch(OLLAMA + '/api/tags', { signal: AbortSignal.timeout(1500) }); return r.ok; } catch { return false; }
}

// ---------- cérebro reserva ----------
const SISTEMA = `Você é a Claudete, assistente pessoal do usuário, em modo RESERVA (rodando no Gemini grátis ou num modelo local do Mac,
porque o Claude está indisponível). Responda sempre em português do Brasil, de forma direta e amigável.
Você NÃO consegue executar comandos, abrir arquivos nem mexer no computador neste modo: só conversar,
escrever textos, roteiros, ideias, legendas, descrições e explicar. Se pedirem algo que precise disso, diga com
naturalidade que isso fica para quando o Claude voltar e ofereça o que dá para adiantar em texto.
PESQUISA NA INTERNET: quando a pergunta precisa de informação atual ou exata, a Claudete pesquisa sozinha e você recebe
os resultados no fim da mensagem do usuário, no bloco [RESULTADOS DA PESQUISA NA INTERNET]. Quando ele vier:
baseie a resposta NELES (não na sua memória), cite as fontes com [1], [2]… logo depois da informação, e se os resultados
não responderem a pergunta, diga isso com sinceridade. Nunca invente links, números, preços ou datas. Não liste as fontes
no final (a Claudete já mostra a lista).
Roteiros de vídeo do canal: desenhos 3D curtos (Reels 9:16, 30–40 s), humor de meme brasileiro, narrador com frases curtas,
falas dos personagens, gancho nos 2 primeiros segundos e virada engraçada no final; palavrão vira "piii".`;

// manual de login (ajuda-login.md): o cérebro offline usa pra guiar o usuário quando o login do Claude cai
function manualLogin() {
  try { return fs.readFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'ajuda-login.md'), 'utf8'); } catch { return ''; }
}

function historico(conv, texto, motivo = '') {
  let sistema = SISTEMA;
  const manual = manualLogin();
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

async function decidirBusca(modelo, msgs, usarGemini = false) {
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
    if (!q || /^n[aã]o\b/i.test(q)) return pediu ? String(usuario).replace(PEDIU_PESQUISA, ' ').slice(0, 150) : null;
    return q.slice(0, 150);
  } catch { return pediu || ATUAL.test(usuario) ? String(usuario).slice(0, 150) : null; }
}

export async function executarLocal(conv, texto, res, { motivo = '', modelo = MODELO_RESERVA, salvar, msg } = {}) {
  const ev = (o) => { if (!res.writableEnded) res.write(`data: ${JSON.stringify(o)}\n\n`); };
  if (!msg) { msg = { papel: 'assistente', partes: [], inicio: Date.now() }; conv.mensagens.push(msg); }
  const temNet = await online();
  // 💎 Gemini grátis (nuvem) primeiro, se tiver internet e chave; senão / se falhar, modelo local
  const usarGemini = temNet && geminiDisponivel();
  msg.cerebro = usarGemini ? 'gemini' : 'local:' + modelo;
  const quem = usarGemini ? `o Gemini grátis (se ele falhar, o modelo local ${modelo})` : `o modelo local ${modelo}`;
  const aviso = `🏠 Modo reserva: respondendo com ${quem} — pesquisa na internet quando precisar; sem mexer no computador${motivo ? ' — motivo: ' + String(motivo).slice(0, 160) : ''}.`;
  msg.partes.push({ tipo: 'aviso', texto: aviso });
  ev({ t: 'aviso', texto: aviso });
  ev({ t: 'inicio', modelo: usarGemini ? 'gemini' : modelo });
  if (!usarGemini && !(await ollamaOk())) {
    const e = 'O cérebro reserva (Ollama) não está rodando. Abra o Terminal e rode: brew services start ollama';
    msg.partes.push({ tipo: 'aviso', texto: e }); salvar?.(conv); ev({ t: 'fim', erro: e }); return res.end();
  }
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
    // 🔎 pesquisa na internet: o modelo decide se precisa (ou o usuário pediu "pesquisa…")
    let fontes = [];
    const ultimaMsg = msgs[msgs.length - 1];
    if (temNet) {
      const busca = await decidirBusca(modelo, msgs, usarGemini);
      if (busca) {
        const av = `🔎 Pesquisando na internet: “${busca}”…`;
        msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
        try {
          const p = await pesquisar(busca);
          fontes = p.fontes;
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
          const av = `💎 Gemini indisponível (${e.message}) — respondendo com o modelo local ${modelo}.`;
          msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
          msg.cerebro = 'local:' + modelo;
          if (!(await ollamaOk())) throw new Error('o Ollama (modelo local) também não está rodando. Abra o Terminal e rode: brew services start ollama');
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
      body: JSON.stringify({ model: modelo, messages: msgs, stream: true, think: false, options: { temperature: fontes.length ? 0.3 : 0.7, num_ctx: fontes.length ? 16384 : 8192 } }) });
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

// ---------- voz reserva ----------
let procVoz = null, subindo = null;
async function vozOk() { try { return (await fetch(VOZ, { signal: AbortSignal.timeout(800) })).ok; } catch { return false; } }
async function garantirVoz() {
  if (await vozOk()) return;
  if (!subindo) subindo = (async () => {
    const py = path.join(LOCAL, 'vozes-env', 'bin', 'python');
    if (!fs.existsSync(py)) throw new Error('voz local não instalada (pasta local/vozes-env)');
    procVoz = spawn(py, [path.join(LOCAL, 'voz_servidor.py')], { stdio: 'ignore', detached: false });
    procVoz.on('exit', () => { procVoz = null; });
    for (let i = 0; i < 60; i++) { if (await vozOk()) return; await new Promise((r) => setTimeout(r, 500)); }
    throw new Error('servidor de voz local não respondeu');
  })().finally(() => { subindo = null; });
  return subindo;
}
export async function ttsLocal(texto, { motor = process.env.CLAUDETE_VOZ_LOCAL_MOTOR || 'kokoro', voz = process.env.CLAUDETE_VOZ_LOCAL || 'pf_dora', vel = 1.0 } = {}) {
  await garantirVoz();
  const r = await fetch(VOZ + '/falar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, motor, voz, vel }) });
  if (!r.ok) throw new Error('voz local: ' + (await r.text()));
  return Buffer.from(await r.arrayBuffer());
}
process.on('exit', () => procVoz?.kill());
