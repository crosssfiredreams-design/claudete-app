// 💎 Gemini GRÁTIS como degrau do meio do modo reserva: Claude → Gemini (nuvem) → modelo local (Ollama).
// A chave (GEMINI_API_KEY, no chaves.json) está no "Nível gratuito" do Google AI Studio, sem faturamento:
// o Google NÃO cobra — quando a cota grátis acaba ele responde 429 e a Claudete cai pro modelo local.
// Trava extra: no máximo LIMITE_DIA chamadas por dia (se um dia alguém ligar o faturamento, não sai gastando).
// Desligar: CLAUDETE_GEMINI=0 no ambiente.
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';

const BASE = 'https://generativelanguage.googleapis.com/v1beta/models/';
export const MODELOS_GEMINI = (process.env.CLAUDETE_GEMINI_MODELOS || 'gemini-flash-latest,gemini-flash-lite-latest,gemini-3.5-flash-lite').split(',').map((s) => s.trim()).filter(Boolean);
const LIMITE_DIA = Number(process.env.CLAUDETE_GEMINI_LIMITE || 200);
const ARQ_USO = path.join(path.dirname(fileURLToPath(import.meta.url)), 'data', 'gemini-uso.json');

let pausadoAte = 0; // depois de "cota esgotada", descansa um pouco antes de tentar de novo
const chave = () => process.env.GEMINI_API_KEY || '';

function uso() {
  const hoje = new Date().toLocaleDateString('pt-BR');
  try { const u = JSON.parse(fs.readFileSync(ARQ_USO, 'utf8')); if (u.dia === hoje) return u; } catch {}
  return { dia: hoje, chamadas: 0 };
}
function contar() {
  const u = uso(); u.chamadas++;
  try { fs.mkdirSync(path.dirname(ARQ_USO), { recursive: true }); fs.writeFileSync(ARQ_USO, JSON.stringify(u)); } catch {}
}

export function geminiDisponivel() {
  if (process.env.CLAUDETE_GEMINI === '0' || !chave()) return false;
  if (Date.now() < pausadoAte) return false;
  return uso().chamadas < LIMITE_DIA;
}

// msgs no formato do Ollama ({role: system|user|assistant, content, images?}) → formato do Gemini
function converter(msgs) {
  const sistema = msgs.filter((m) => m.role === 'system').map((m) => m.content).join('\n\n');
  const contents = [];
  for (const m of msgs) {
    if (m.role === 'system') continue;
    const role = m.role === 'assistant' ? 'model' : 'user';
    const parts = [{ text: String(m.content || ' ') }];
    for (const b of m.images || []) parts.push({ inline_data: { mime_type: b.startsWith('iVBOR') ? 'image/png' : 'image/jpeg', data: b } });
    const ult = contents[contents.length - 1];
    if (ult && ult.role === role) ult.parts.push(...parts); else contents.push({ role, parts });
  }
  return { ...(sistema ? { systemInstruction: { parts: [{ text: sistema }] } } : {}), contents };
}

function erroDe(status, j) {
  const msg = String(j?.error?.message || '').split('\n')[0];
  if (status === 429) { pausadoAte = Date.now() + 10 * 60 * 1000; return new Error('cota grátis do Gemini acabou por agora'); }
  if (status === 503) return new Error('o Gemini está sobrecarregado agora');
  if (status === 404) return new Error('esse modelo do Gemini não existe mais — o Google trocou o nome');
  if (status === 400 && /location|region|country/i.test(msg)) return new Error('o Gemini não está liberado nesta região');
  if (status === 400 || status === 401 || status === 403) return new Error('o Google recusou a chave do Gemini (pode ter sido apagada ou trocada)');
  if (status >= 500) return new Error('o Gemini está com problema no servidor do Google');
  return new Error(`o Gemini respondeu com erro ${status}`);
}

// pergunta curta, sem streaming (usada pra decidir a pesquisa)
export async function perguntarGemini(texto, { maxTokens = 60 } = {}) {
  let ultimo;
  for (const modelo of MODELOS_GEMINI) {
    if (!geminiDisponivel()) break;
    contar();
    try {
      const r = await fetch(BASE + modelo + ':generateContent', {
        method: 'POST', headers: { 'x-goog-api-key': chave(), 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(15000),
        body: JSON.stringify({ contents: [{ role: 'user', parts: [{ text: texto }] }], generationConfig: { temperature: 0, maxOutputTokens: maxTokens } }),
      });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) { ultimo = erroDe(r.status, j); if (r.status === 400 || r.status === 403) break; continue; }
      return (j.candidates?.[0]?.content?.parts || []).map((p) => p.text || '').join('').trim();
    } catch (e) { ultimo = e.name === 'TimeoutError' ? new Error('Gemini demorou demais') : e; }
  }
  throw ultimo || new Error('Gemini indisponível');
}

// conversa com streaming: chama aoEscrever(pedaço) a cada trecho. Devolve { texto, modelo }.
// Se falhar ANTES de escrever qualquer coisa, tenta o próximo modelo; se já escreveu, para e avisa.
export async function conversarGemini(msgs, aoEscrever, { temperatura = 0.5 } = {}) {
  const corpo = { ...converter(msgs), generationConfig: { temperature: temperatura, maxOutputTokens: 4096 } };
  let ultimo;
  for (const modelo of MODELOS_GEMINI) {
    if (!geminiDisponivel()) break;
    contar();
    let texto = '';
    try {
      const ctl = new AbortController();
      let vigia = setTimeout(() => ctl.abort(), 20000); // 20 s sem nenhum pedaço = desiste
      const r = await fetch(BASE + modelo + ':streamGenerateContent?alt=sse', {
        method: 'POST', headers: { 'x-goog-api-key': chave(), 'Content-Type': 'application/json' }, signal: ctl.signal, body: JSON.stringify(corpo),
      });
      if (!r.ok) { clearTimeout(vigia); ultimo = erroDe(r.status, await r.json().catch(() => ({}))); if (r.status === 400 || r.status === 403) break; continue; }
      const dec = new TextDecoder(); let buf = '', fim = '', usoTokens = null;
      const linha = (l) => {
        l = l.trim(); if (!l.startsWith('data:')) return;
        let o; try { o = JSON.parse(l.slice(5)); } catch { return; }
        if (o.candidates?.[0]?.finishReason) fim = o.candidates[0].finishReason;
        if (o.usageMetadata) usoTokens = o.usageMetadata;
        const d = (o.candidates?.[0]?.content?.parts || []).filter((p) => !p.thought).map((p) => p.text || '').join('');
        if (d) { texto += d; aoEscrever(d); }
      };
      for await (const pedaco of r.body) {
        clearTimeout(vigia); vigia = setTimeout(() => ctl.abort(), 20000);
        buf += dec.decode(pedaco, { stream: true });
        let i; while ((i = buf.indexOf('\n')) >= 0) { linha(buf.slice(0, i)); buf = buf.slice(i + 1); }
      }
      linha(buf + dec.decode()); // último pedaço (pode vir sem quebra de linha no fim)
      clearTimeout(vigia);
      if (process.env.CLAUDETE_GEMINI_DEBUG) console.error('[gemini]', modelo, 'fim:', fim, JSON.stringify(usoTokens));
      if (texto.trim() && fim && fim !== 'STOP') { // o Gemini cortou a resposta por conta dele (tamanho, filtro…)
        const av = `\n\n_(💎 O Gemini cortou a resposta aqui — motivo: ${fim}. Peça "continua" que eu sigo.)_`;
        texto += av; aoEscrever(av);
      }
      if (texto.trim()) return { texto, modelo, fim };
      ultimo = new Error('Gemini respondeu vazio');
    } catch (e) {
      ultimo = e.name === 'AbortError' ? new Error('Gemini parou de responder') : e;
      if (texto) { ultimo.parcial = texto; throw ultimo; } // já escreveu parte: não repete em outro modelo
    }
  }
  throw ultimo || new Error('Gemini indisponível');
}
