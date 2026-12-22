// Chaves de API (ElevenLabs, Magnific, OpenAI…): guardadas FORA da Claudete, só neste usuário do computador,
// na pasta de configuração do sistema (CONFIG_DIR do sistema.mjs), em chaves.json (permissão só do dono). Nunca vão junto com o app.
// O servidor coloca as chaves no ambiente (process.env): a Claudete, as skills e os scripts já enxergam na hora.
// O navegador só recebe a chave mascarada (••••1234), nunca a chave inteira.
import fs from 'node:fs';
import path from 'node:path';
import { CONFIG_DIR, WIN } from './sistema.mjs';

const PASTA = CONFIG_DIR;
const ARQ = path.join(PASTA, 'chaves.json');
const ORIGINAL = { ...process.env }; // o que veio do ~/.zshrc quando o servidor ligou

// teste: função que devolve { ok, info } usando a chave
const T = (url, cab, ler) => async (k) => {
  const r = await fetch(typeof url === 'function' ? url(k) : url, { headers: cab ? cab(k) : {}, signal: AbortSignal.timeout(15000) });
  if (!r.ok) return { ok: false, info: `recusada (${r.status})` };
  return { ok: true, info: ler ? ler(await r.json().catch(() => ({}))) : 'funcionando' };
};
const bearer = (k) => ({ Authorization: 'Bearer ' + k });

export const SERVICOS = [
  { env: 'ELEVENLABS_API_KEY', nome: 'ElevenLabs', ic: '🔊', uso: 'vozes, leitura das respostas, música e efeitos', link: 'https://elevenlabs.io/app/settings/api-keys',
    teste: T('https://api.elevenlabs.io/v1/user/subscription', (k) => ({ 'xi-api-key': k }),
      (j) => `plano ${j.tier || '?'} · ${Number(j.character_count || 0).toLocaleString('pt-BR')} de ${Number(j.character_limit || 0).toLocaleString('pt-BR')} caracteres usados no mês`) },
  { env: 'MAGNIFIC_API_KEY', nome: 'Magnific / Freepik', ic: '✨', uso: 'imagens, vídeos, upscale (skill animado)', link: 'https://www.freepik.com/developers/dashboard/api-key',
    teste: T('https://api.freepik.com/v1/resources?limit=1', (k) => ({ 'x-freepik-api-key': k })) },
  { env: 'UPLOAD_POST_API_KEY', nome: 'Upload-Post (YouTube)', ic: '📺', uso: 'postar e agendar os vídeos no seu canal do YouTube', link: 'https://app.upload-post.com/api-keys',
    teste: T('https://api.upload-post.com/api/uploadposts/me', (k) => ({ Authorization: 'Apikey ' + k }),
      (j) => `plano ${j.plan || '?'} · ${j.api_usage?.used ?? '?'} de ${j.api_usage?.limit ?? '?'} envios usados no mês`) },
  { env: 'OPENAI_API_KEY', nome: 'OpenAI', ic: '🤖', uso: 'GPT, imagens, Whisper (cérebro reserva)', link: 'https://platform.openai.com/api-keys',
    teste: T('https://api.openai.com/v1/models', bearer) },
  { env: 'GEMINI_API_KEY', nome: 'Google Gemini', ic: '💎', uso: 'modelo do Google com cota grátis (cérebro reserva)', link: 'https://aistudio.google.com/apikey', gratis: true,
    teste: T((k) => 'https://generativelanguage.googleapis.com/v1beta/models?key=' + encodeURIComponent(k)) },
  { env: 'GROQ_API_KEY', nome: 'Groq', ic: '⚡', uso: 'modelos abertos muito rápidos com cota grátis (cérebro reserva)', link: 'https://console.groq.com/keys', gratis: true,
    teste: T('https://api.groq.com/openai/v1/models', bearer) },
  { env: 'OPENROUTER_API_KEY', nome: 'OpenRouter', ic: '🔀', uso: 'centenas de modelos, vários grátis, numa chave só', link: 'https://openrouter.ai/settings/keys', gratis: true,
    teste: T('https://openrouter.ai/api/v1/key', bearer, (j) => (j.data ? `usado US$ ${(j.data.usage || 0).toFixed(2)}${j.data.limit ? ' de ' + j.data.limit : ''}` : 'funcionando')) },
  { env: 'HF_TOKEN', nome: 'Hugging Face', ic: '🤗', uso: 'modelos abertos (imagem, voz, transcrição) com cota grátis', link: 'https://huggingface.co/settings/tokens', gratis: true,
    teste: T('https://huggingface.co/api/whoami-v2', bearer, (j) => 'conta ' + (j.name || '?')) },
  { env: 'REPLICATE_API_TOKEN', nome: 'Replicate', ic: '🧬', uso: 'rodar modelos de imagem/vídeo na nuvem (pago por uso)', link: 'https://replicate.com/account/api-tokens',
    teste: T('https://api.replicate.com/v1/account', bearer, (j) => 'conta ' + (j.username || '?')) },
  { env: 'FAL_KEY', nome: 'fal.ai', ic: '🎞️', uso: 'geração de imagem e vídeo rápida (pago por uso)', link: 'https://fal.ai/dashboard/keys' },
];

const lerArq = () => { try { return JSON.parse(fs.readFileSync(ARQ, 'utf8')); } catch { return {}; } };
function salvarArq(o) { fs.mkdirSync(PASTA, { recursive: true, mode: 0o700 }); fs.writeFileSync(ARQ, JSON.stringify(o, null, 2), { mode: 0o600 }); fs.chmodSync(ARQ, 0o600); }
const mascara = (v) => (v ? '••••' + String(v).slice(-4) : '');
const nomeOk = (n) => /^[A-Z][A-Z0-9_]{2,60}$/.test(n);

// chamado quando o servidor liga: as chaves salvas aqui valem mais que as do ~/.zshrc
export function aplicarChaves() { for (const [k, v] of Object.entries(lerArq())) if (nomeOk(k) && v) process.env[k] = v; }

// chaves que chegaram trancadas no instalador pessoal: entram sem apagar as que já existem aqui
export function juntarChaves(novas) {
  const boas = Object.fromEntries(Object.entries(novas).filter(([k, v]) => nomeOk(k) && v));
  salvarArq({ ...boas, ...lerArq() }); aplicarChaves();
}

function listar() {
  const arq = lerArq();
  const item = (env, extra = {}) => {
    const v = arq[env] || ORIGINAL[env];
    return { env, ...extra, tem: !!v, mascara: mascara(v), origem: arq[env] ? 'claudete' : ORIGINAL[env] ? 'zshrc' : null };
  };
  const conhecidas = SERVICOS.map(({ teste, ...s }) => item(s.env, { ...s, testavel: !!teste }));
  const outras = Object.keys(arq).filter((k) => !SERVICOS.some((s) => s.env === k)).map((k) => item(k, { nome: k, ic: '🔑', uso: 'chave adicionada por você', outra: true }));
  return [...conhecidas, ...outras];
}

export async function rotaChaves(req, res, url, json, corpo) {
  const p = url.pathname;
  if (p === '/api/chaves' && req.method === 'GET') return json(res, 200, { lista: listar(), pasta: ARQ });
  if (p === '/api/chaves/salvar' && req.method === 'POST') {
    const b = await corpo(req), env = String(b.env || '').trim().toUpperCase(), valor = String(b.valor || '').trim();
    if (!nomeOk(env)) return json(res, 400, { erro: 'nome inválido (use letras maiúsculas, números e _ , ex.: MINHA_API_KEY)' });
    if (!valor || /\s/.test(valor)) return json(res, 400, { erro: 'chave vazia ou com espaços' });
    const s = SERVICOS.find((x) => x.env === env);
    let teste = null;
    if (s?.teste) { try { teste = await s.teste(valor); } catch (e) { teste = { ok: false, info: 'sem conexão para testar (' + e.message + ')' }; } }
    if (teste && !teste.ok && !b.forcar) return json(res, 400, { erro: `O ${s.nome} ${teste.info}. Confira se copiou a chave inteira.`, podeForcar: true });
    const arq = lerArq(); arq[env] = valor; salvarArq(arq); process.env[env] = valor;
    return json(res, 200, { ok: true, teste });
  }
  if (p === '/api/chaves/testar' && req.method === 'POST') {
    const b = await corpo(req), s = SERVICOS.find((x) => x.env === b.env), v = process.env[b.env];
    if (!v) return json(res, 400, { erro: 'chave não configurada' });
    if (!s?.teste) return json(res, 200, { ok: true, info: 'sem teste automático para este serviço' });
    try { return json(res, 200, await s.teste(v)); } catch (e) { return json(res, 200, { ok: false, info: 'sem conexão (' + e.message + ')' }); }
  }
  if (p === '/api/chaves/remover' && req.method === 'POST') {
    const b = await corpo(req), arq = lerArq();
    if (!(b.env in arq)) return json(res, 400, { erro: ORIGINAL[b.env] ? (WIN ? 'Esta chave vem das variáveis de ambiente do Windows; ela não é guardada pela Claudete. Para tirar, procure "variáveis de ambiente" no menu Iniciar e apague ela lá.' : 'Esta chave vem do arquivo ~/.zshrc do Mac; ela não é guardada pela Claudete. Para tirar, apague a linha dela nesse arquivo.') : 'chave não encontrada' });
    delete arq[b.env]; salvarArq(arq);
    if (ORIGINAL[b.env]) process.env[b.env] = ORIGINAL[b.env]; else delete process.env[b.env];
    return json(res, 200, { ok: true });
  }
  return json(res, 404, { erro: 'rota de chaves desconhecida' });
}
