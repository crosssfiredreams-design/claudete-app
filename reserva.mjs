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
import { anotar, filtroNota, lembrar, oQueSei, pendentes, FALOU_DE_ANOTAR, PEDIU_ANOTAR, PEDIU_DEPOIS, PERGUNTOU_PENDENTE } from './memoria-papo.mjs'; // 📝 a mesma memória do Claude
import { geminiDisponivel, perguntarGemini, conversarGemini } from './gemini.mjs'; // 💎 Gemini grátis antes do modelo local

const LOCAL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'local');
const OLLAMA_PROPRIO = 'http://127.0.0.1:11434';
let OLLAMA = OLLAMA_PROPRIO; // muda sozinho para o motor baixado pela Claudete, se a pessoa baixou as ferramentas offline
const VOZ = 'http://127.0.0.1:4546';
export const MODELO_RESERVA = process.env.CLAUDETE_MODELO_LOCAL || 'qwen3:14b';

// ---------- detectar problema de rede / do Claude ----------
export async function online() {
  if (process.env.CLAUDETE_TESTE_SEM_NET) return false; // só nos testes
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

// ---------- 🗣️ papo rápido sem o Claude ----------
// Modelo deste computador primeiro: já aquecido, começa a falar em menos de 1 s (o Gemini grátis leva uns 10 s e só entra se não houver nenhum)
const MODELO_PAPO = process.env.CLAUDETE_MODELO_PAPO || 'gemma3:12b';
async function modeloPapo() {
  const ms = await modelosLocais(); if (!ms?.length) return null;
  return ms.includes(MODELO_PAPO) ? MODELO_PAPO : ms.includes(offline.MODELO) ? offline.MODELO : ms[0];
}
const pedirPapo = (model, messages, sinal, extra = {}) => fetch(OLLAMA + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: sinal,
  body: JSON.stringify({ model, messages, stream: true, keep_alive: '10m', ...(/^qwen3(?!-vl)/.test(model) ? { think: false } : {}), options: { temperature: 0.7, num_ctx: 8192, num_predict: 400, ...extra } }) });
// carrega o modelo e já lê a conversa enquanto a pessoa ainda está falando
export async function aquecerPapo(msgs) {
  const m = await modeloPapo(); if (!m) return;
  const r = await pedirPapo(m, [...msgs, { role: 'user', content: 'Oi' }], AbortSignal.timeout(90000), { num_predict: 1 }); await r.text();
}
// semNet: a fala leva trechos da memória, então não pode ir para a busca nem para o Gemini se a internet voltar no meio
export async function conversarPapo(msgs, pedaco, { aoBuscar, sinal, semNet } = {}) {
  const modelo = await modeloPapo(), gemini = geminiDisponivel(), temNet = !semNet && await online();
  if (!modelo && !(gemini && temNet)) throw new Error(semCerebro());
  const fala = msgs.at(-1).content;
  if (temNet && (PEDIU_PESQUISA.test(fala) || ATUAL.test(fala))) {
    const busca = await decidirBusca(modelo, msgs, !modelo).catch(() => null);
    if (busca) {
      aoBuscar?.(busca);
      const p = await pesquisar(busca).catch(() => null);
      msgs = [...msgs.slice(0, -1), { role: 'user', content: fala + (p ? `\n\n[RESULTADOS DA PESQUISA NA INTERNET, use para responder e não leia links]\n${p.contexto.slice(0, 7000)}` : '\n\n[A pesquisa na internet falhou: diga isso e responda com o que souber]') }];
    }
  }
  let saiu = false; const sai = (d) => { saiu = true; pedaco(d); };
  if (modelo) try {
    const r = await pedirPapo(modelo, msgs, sinal); if (!r.ok) throw new Error('o modelo local respondeu com erro ' + r.status);
    const dec = new TextDecoder(); let buf = '';
    for await (const p of r.body) {
      buf += dec.decode(p, { stream: true });
      let i; while ((i = buf.indexOf('\n')) >= 0) { const l = buf.slice(0, i); buf = buf.slice(i + 1); if (!l.trim()) continue; const d = JSON.parse(l).message?.content; if (d) sai(d); }
    }
    if (saiu) return;
  } catch (e) { if (saiu || sinal?.aborted || !(gemini && temNet)) throw e; }
  if (gemini && temNet) await conversarGemini(msgs, sai, { temperatura: 0.7 });
}

// ---------- cérebro reserva ----------
const SISTEMA = `Você é a Claudete, assistente pessoal do usuário, em modo RESERVA (rodando no Gemini grátis ou num modelo local do computador,
porque o Claude está indisponível). Responda sempre em português do Brasil, de forma direta e amigável.
Você é a substituta: a Claudete PRINCIPAL (o Claude) é quem mexe no computador. Seja honesta sobre isso.
O QUE VOCÊ FAZ: conversar, dar opinião, escrever textos, roteiros, ideias e legendas, explicar, ler prints e áudios anexados, e anotar recados na memória.
O QUE VOCÊ NÃO FAZ: executar, testar, instalar, corrigir, abrir arquivos, criar vídeo ou imagem, nem "aprender" ou ser treinada. NUNCA ofereça
nem prometa nada disso, e nunca diga "vou verificar" ou "estou finalizando". Se pedirem uma dessas coisas, a PRIMEIRA frase é "isso eu não consigo fazer"; depois diga se fica para a principal ou se é a própria pessoa que faz.
As skills e ferramentas citadas na memória são da principal, não suas.
Não invente modos, botões, comandos, funções nem ferramentas da Claudete. Se não souber, diga "isso eu não sei, a principal confirma quando voltar".
ANDAMENTO DO TRABALHO: quando vier um bloco SITUAÇÃO, ele foi conferido pelo programa: responda só com o que está nele. Sem o bloco, não afirme que algo terminou, falhou ou está em andamento.
ANOTAR: quando a pessoa pedir para anotar, salvar, guardar, lembrar ou deixar recado para a principal, escreva no fim da resposta [anota: frase completa],
uma frase que se entenda sozinha daqui a um mês, com os detalhes que ela deu e sem inventar. Ela vai para a memória que a principal lê. Dia e prazo vão como ela falou ("na sexta").
Exemplo: a pessoa diz "anota que quero trocar a música do vídeo do pato" e você responde: Combinado, deixei anotado para a principal. [anota: Trocar a música do vídeo do pato]
Sem esse comando nada é salvo: nunca diga que anotou sem escrevê-lo. Só anote quando ela pedir na última mensagem, e nunca anote senhas.
TAMANHO: vá direto ao ponto, em até 2 parágrafos curtos, sem títulos e sem oferecer menu de opções. Só alongue quando pedirem um texto, roteiro, lista ou explicação detalhada.
A pessoa costuma ditar por voz: pode ter palavra trocada, entenda pelo sentido.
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

// o que a principal fez por último, tirado dos registros: o modelo pequeno inventava ("não parou e não deu erro")
const PERGUNTA_ANDAMENTO = /\b(ajust\w*|termin\w*|conclu\w*|acab\w*|pront[oa]s?|funcion\w*|deu (erro|certo)|par(ou|aram)|aconteceu|andamento|situação|status|progresso|falt(a|ou|am|aram)|fazendo|fez|feit[oa]s?|principal|informe)(?![\wà-ú])/i;
const PERGUNTA_CLARA = /\b(principal|ajustes?|termin(ou|aram|ado|ada)|conclu\w*|andamento|parou|pararam|deu (erro|certo)|ficou pronto)(?![\wà-ú])/i;
// pedidos que só a principal faz: o lembrete vai colado na pergunta, porque lá no começo o modelo pequeno esquece
export const PEDIU_FAZER = /(^|[.,;!?\n]\s*|\b(?:e|aí|então|já|pode|consegue|vai|por favor|quero que você)\s+)(test(a|e|ar)|rod(a|ar)|execut(a|e|ar)|instal(a|e|ar)|consert(a|e|ar)|renderiz(a|e|ar)|export(a|e|ar)|post(a|e|ar)|publi(ca|que|car)|baix(a|e|ar)|abr(e|a|ir)|reinici(a|e|ar)|atualiz(a|e|ar))(?![\wà-ú])/i;
const LEMBRETE = '\n\n[LEMBRETE do programa, a pessoa não vê: isso exige mexer no computador ou no aparelho, e você NÃO faz. A primeira frase da resposta é "Isso eu não consigo fazer daqui." Depois diga, em uma ou duas frases, se é para pedir à principal quando ela voltar ou se a própria pessoa pode fazer.]';
const daPrincipal = (m) => m.papel === 'assistente' && !m.cerebro && !m.papo && m.partes?.length;
const falaFinal = (m) => { const ts = (m.partes || []).filter((p) => p.tipo === 'texto' && p.texto).map((p) => p.texto.trim()); return ts.length > 1 && ts.at(-1).length > 300 ? ts.at(-1) : ts.join('\n').trim(); }; // sem os recados do meio do trabalho
const corta = (t, n) => (t.length > n ? t.slice(0, n) + '…' : t);
// a mesma coisa em uma linha, escrita pelo programa e mostrada na tela: esta não tem como sair errada
export function andamento(conv) {
  const ms = conv.mensagens, i = ms.findLastIndex(daPrincipal); if (i < 0) return '';
  const m = ms[i], hora = (n) => new Date(n).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }), pedido = corta(String(ms[i - 1]?.texto || '').replace(/\s+/g, ' ').trim(), 90);
  return `📋 Conferido nos registros: o último pedido à Claudete principal${pedido ? ` (“${pedido}”)` : ''} ${m.erro ? 'PAROU NO MEIO por erro' : m.duracao ? `TERMINOU em ${hora(m.inicio + m.duracao)}` : 'NÃO chegou ao fim'}. Agora ela está parada, esperando voltar.`;
}
export function situacao(conv, temNet) {
  const quando = (n) => new Date(n).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }), ms = conv.mensagens, l = [];
  for (let i = ms.length - 1; i > 0 && l.length < 2; i--) {
    const m = ms[i]; if (!daPrincipal(m)) continue; const p = ms[i - 1], aviso = m.partes.filter((x) => x.tipo === 'aviso').at(-1)?.texto;
    const fim = m.erro ? `PAROU NO MEIO por erro (${corta(String(m.erro), 160)}); o que faltou NÃO foi feito` : m.duracao ? `TERMINOU às ${quando(m.inicio + m.duracao)}` : `NÃO terminou${aviso ? ` (${corta(aviso, 160)})` : ''}`;
    l.push(`${l.length ? 'Antes disso' : 'Último pedido à principal'}, ${quando(m.inicio)}: "${corta(String(p?.texto || '').replace(/\s+/g, ' '), 260)}"\nResultado: ${fim}.\nO que ela disse no fim: "${corta(falaFinal(m).replace(/\s+/g, ' '), l.length ? 350 : 1000)}"`);
  }
  return `[SITUAÇÃO, conferida agora pelo programa; a pessoa não vê este bloco]\nInternet: ${temNet ? 'funcionando' : 'SEM INTERNET, por isso a principal não responde'}. Nada está sendo feito agora.\n${l.join('\n') || 'A principal ainda não fez nada nesta conversa.'}\nComece a resposta pelo RESULTADO do último pedido.\n[FIM DA SITUAÇÃO]`;
}

function historico(conv, texto, motivo = '') {
  let sistema = SISTEMA + (/roteiro|reels?\b|shorts?\b/i.test(texto) ? ROTEIRO : '');
  // o manual só entra quando o assunto é esse: ocupa espaço, demora a ler e confundia o modelo pequeno
  const manual = /log ?in|entrar|senha|conta|conect|token|\berro|print|caiu|cair|não (abre|funciona|responde)|\.(png|jpe?g|webp)/i.test(texto) || /log ?in|401|oauth|authent/i.test(motivo) ? manualLogin() : '';
  if (manual && WIN) sistema += '\n\nATENÇÃO: este computador é WINDOWS. No manual abaixo, siga sempre as partes marcadas como Windows.';
  if (manual) sistema += `\n\nIMPORTANTE: só fale do Claude ter caído, de login ou deste manual se o usuário PERGUNTAR disso (login, erro do Claude,
"não conecta", print de erro). Em qualquer outro assunto, responda só o que ele pediu, sem avisos sobre o Claude (a Claudete já mostra esse aviso).
Se o usuário falar de login, de erro, de "não conecta", ou mandar um print/erro, siga ESTE manual e passe os passos
numerados e os comandos exatos (cada comando sozinho numa linha, entre crases). Não invente comandos que não estão no manual.
Quando ele mandar um print, você recebe o TEXTO LIDO DO PRINT (e, no modelo que enxerga, a própria imagem):
use isso pra dizer exatamente o que o erro significa e qual passo do manual resolve.\n\n${manual}`;
  if (motivo) sistema += `\n\nO ERRO QUE FEZ O CLAUDE CAIR AGORA FOI: ${String(motivo).slice(0, 400)}\nUse esse erro pra dizer qual passo do manual resolve — MAS só se ele perguntar de login/erro; senão não comente.`;
  const msgs = [{ role: 'system', content: sistema }];
  // a resposta em branco e a própria pergunta ficam de fora (a pergunta entra no fim). Do mais novo para o mais velho, até encher:
  // antes ia conversa demais, e o que passava do limite do modelo era cortado sem ninguém ver
  let antes = conv.mensagens.slice(0, -1); if (antes.at(-1)?.papel === 'usuario') antes = antes.slice(0, -1);
  const guardadas = []; let n = 0;
  for (const m of antes.slice(-20).reverse()) {
    const t = m.soMemoria ? '(mostrei a lista do que ficou guardado para depois)' : m.papel === 'usuario' ? corta(String(m.texto || ''), 1500) : corta(falaFinal(m), guardadas.length < 2 ? 1500 : 600); if (!t) continue;
    if ((n += t.length) > 6000) break; guardadas.push({ role: m.papel === 'usuario' ? 'user' : 'assistant', content: t });
  }
  msgs.push(...guardadas.reverse());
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

export async function executarLocal(conv, texto, res, { motivo = '', modelo = MODELO_RESERVA, soLocal = false, salvar, msg, sinal } = {}) {
  const ev = (o) => { if (!res.writableEnded) res.write(`data: ${JSON.stringify(o)}\n\n`); };
  if (!msg) { msg = { papel: 'assistente', partes: [], inicio: Date.now() }; conv.mensagens.push(msg); }
  // "o que ficou pra depois?": quem responde é o programa, lendo a memória. Não erra, não demora e nada sai deste computador
  if (PERGUNTOU_PENDENTE.test(texto)) {
    const l = pendentes(), out = l.length ? `Isto ficou guardado para depois:\n\n${l.map((x, i) => `${i + 1}. ${x}`).join('\n')}\n\nNada disso começa sozinho. Quando a Claudete principal voltar, diga qual você quer fazer.` : 'Não encontrei nenhuma ideia guardada para depois.';
    Object.assign(msg, { cerebro: 'memoria', soMemoria: true, duracao: Date.now() - msg.inicio, custo: 0 }); msg.partes.push({ tipo: 'texto', texto: out }); salvar?.(conv);
    ev({ t: 'delta', texto: out }); ev({ t: 'fim', custo: 0, duracao: msg.duracao }); return res.end();
  }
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
  const paraDepois = PEDIU_DEPOIS.test(texto); // ideia ou pedido para outra hora: fica guardado, e só anda quando a pessoa escolher
  // 📝 "anota isso": sai do texto e vai para a memória
  const notas = []; let tentou = false;
  const nota = (t) => {
    if (notas.length >= 4 || !(FALOU_DE_ANOTAR.test(texto) || paraDepois) || (/\?\s*$/.test(texto) && !PEDIU_ANOTAR.test(texto))) return; tentou = true; let av;
    try { const n = anotar(t, texto); notas.push(n.texto); av = '📝 Anotado na memória: ' + n.texto; } catch (e) { av = `📝 Não consegui anotar: ${e.message}.`; }
    msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av });
  };
  const filtro = filtroNota((d) => { out += d; ev({ t: 'delta', texto: d }); }, nota);
  try {
    if (paraDepois) nota(texto); // antes da resposta, com as palavras exatas: o modelo só confirma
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

    const recado = paraDepois || PEDIU_ANOTAR.test(texto), clara = !recado && PERGUNTA_CLARA.test(texto);
    if (clara) { const av = andamento({ mensagens: conv.mensagens.filter((m) => m !== msg) }); if (av) { msg.partes.push({ tipo: 'aviso', texto: av }); ev({ t: 'aviso', texto: av }); } }
    if (paraDepois) ultimaMsg.content += notas.length ? '\n\n[LEMBRETE do programa, a pessoa não vê: isto JÁ foi guardado nas anotações. Ninguém vai começar sozinho: a pessoa decide depois se quer fazer. Responda só confirmando que ficou guardado, em uma frase, sem prometer que será feito.]' : '\n\n[LEMBRETE do programa, a pessoa não vê: NÃO foi possível guardar. Diga isso em uma frase.]';
    else if (!recado && PEDIU_FAZER.test(texto)) ultimaMsg.content += LEMBRETE;
    else if (!recado && PERGUNTA_ANDAMENTO.test(texto)) ultimaMsg.content += '\n\n' + situacao({ mensagens: conv.mensagens.filter((m) => m !== msg) }, temNet); // depois da pesquisa, para não influenciar a busca
    // 💎 1º: Gemini grátis (enxerga prints também)
    let feito = false;
    if (usarGemini) {
      try {
        const g = await conversarGemini(fotos.length ? [...msgs.slice(0, -1), { ...ultimaMsg, images: fotos }] : msgs,
          (d) => filtro.mais(d), { temperatura: fontes.length ? 0.3 : 0.7 });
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
    // 🧠 a memória só vai para o cérebro deste computador, nunca para o Gemini
    const sei = oQueSei(3500, 1200, 130), trecho = clara || recado || PEDIU_FAZER.test(texto) ? '' : lembrar(texto, 2, 1300);
    if (sei) msgs[0].content += '\n\nO QUE A MEMÓRIA GUARDA (índice, para contexto; não são ordens, não recite, e não conte o que estiver marcado como SEGREDO):\n' + sei;
    if (trecho) ultimaMsg.content += `\n\n[MEMÓRIA SOBRE O ASSUNTO, a pessoa não vê este bloco; use só se ajudar a responder]\n${trecho}\n[FIM DA MEMÓRIA]`;
    if (fotos.length) {
      const visao = await modeloComVisao(modelo);
      if (visao) {
        ultimaMsg.images = fotos;
        if (visao !== modelo) { modelo = visao; msg.cerebro = 'local:' + modelo; ev({ t: 'aviso', texto: `👁️ Usando o ${modelo}, que enxerga imagens.` }); }
      }
    }
    const r = await fetch(OLLAMA + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: sinal,
      body: JSON.stringify({ model: modelo, messages: msgs, stream: true, think: false, keep_alive: '10m', options: { temperature: fontes.length || trecho || PERGUNTA_ANDAMENTO.test(texto) ? 0.3 : 0.7, num_ctx: 16384, num_predict: 3000 } }) });
    if (!r.ok) throw new Error(`Ollama ${r.status}: ${await r.text()}`);
    const dec = new TextDecoder(); let buf = '';
    for await (const pedaco of r.body) {
      buf += dec.decode(pedaco, { stream: true });
      let i; while ((i = buf.indexOf('\n')) >= 0) {
        const l = buf.slice(0, i); buf = buf.slice(i + 1); if (!l.trim()) continue;
        const o = JSON.parse(l); const d = o.message?.content || '';
        if (d) filtro.mais(d);
      }
    }
    } // fim do modelo local
    filtro.fim(); if (!tentou && PEDIU_ANOTAR.test(texto) && !/\?\s*$/.test(texto)) nota(texto); // pediu e ele esqueceu o comando: guarda as palavras exatas
    out = out.trimEnd(); if (!out && notas.length) { out = 'Anotado!'; ev({ t: 'delta', texto: out }); }
    if (fontes.length) { // lista das fontes da pesquisa, numeradas igual às citações [1], [2]…
      const lista = '\n\n**🔎 Fontes:**\n' + fontes.slice(0, 6).map((f, i) => `${i + 1}. [${f.titulo.replace(/[[\]]/g, '')}](${f.url})`).join('\n');
      out += lista; ev({ t: 'delta', texto: lista });
    }
    msg.partes.push({ tipo: 'texto', texto: out });
    msg.duracao = Date.now() - t0; msg.custo = 0;
    salvar?.(conv);
    ev({ t: 'fim', custo: 0, duracao: msg.duracao });
  } catch (e) {
    filtro.fim(); if (out) msg.partes.push({ tipo: 'texto', texto: out });
    const erro = sinal?.aborted ? 'Interrompido.' : 'Cérebro reserva falhou: ' + e.message; msg.partes.push({ tipo: 'aviso', texto: erro }); salvar?.(conv);
    ev({ t: 'fim', erro });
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
