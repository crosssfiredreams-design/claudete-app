// 🔊 Voz do ElevenLabs (opcional). Sem chave, sem crédito ou sem internet, tts() falha rápido e quem chamou usa a voz grátis.
let voz = null, chaveUsada = null, pausadoAte = 0, motivo = '';
const curtas = new Map(); // frases curtas repetidas ("Terminei!") gastam crédito uma vez só

export const elevenConectado = () => !!process.env.ELEVENLABS_API_KEY;

// depois de uma falha descansa um pouco: senão cada frase da leitura esperaria a mesma falha de novo
function falhou(texto, segundos) { pausadoAte = Date.now() + segundos * 1000; motivo = texto; return new Error(texto); }
async function pedir(url, opcoes, prazo) {
  let r;
  try { r = await fetch(url, { ...opcoes, signal: AbortSignal.timeout(prazo) }); }
  catch (e) { throw falhou(e.name === 'TimeoutError' ? 'o ElevenLabs demorou demais' : 'sem conexão com o ElevenLabs', 60); }
  if (r.ok) return r;
  const corpo = await r.text().catch(() => '');
  if (/quota|credit/i.test(corpo) || r.status === 402) throw falhou('os créditos do ElevenLabs acabaram', 600);
  if (r.status === 401 || r.status === 403) throw falhou('o ElevenLabs recusou a chave', 600);
  if (r.status === 429) throw falhou('o ElevenLabs está ocupado', 30);
  throw falhou(`o ElevenLabs respondeu com erro ${r.status}`, 60);
}

export async function tts(texto) {
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) throw new Error('ElevenLabs não conectado');
  if (key !== chaveUsada) { chaveUsada = key; voz = process.env.ELEVENLABS_VOICE_ID || null; pausadoAte = 0; curtas.clear(); } // trocou de conta: as vozes são outras
  if (curtas.has(texto)) return curtas.get(texto);
  if (Date.now() < pausadoAte) throw new Error(motivo);
  if (!voz) {
    const vs = (await (await pedir('https://api.elevenlabs.io/v1/voices', { headers: { 'xi-api-key': key } }, 8000)).json()).voices || [];
    voz = (vs.find((v) => /portug|brazil|brasil|pt-br/i.test(JSON.stringify(v.labels || {}) + ' ' + v.name)) || vs[0])?.voice_id || null;
    if (!voz) throw falhou('nenhuma voz encontrada na conta ElevenLabs', 600);
  }
  const r = await pedir(`https://api.elevenlabs.io/v1/text-to-speech/${voz}?output_format=mp3_44100_128`, {
    method: 'POST', headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: texto.slice(0, 4000), model_id: 'eleven_multilingual_v2' }), // multilíngue: fala português com sotaque certo
  }, 30000);
  const audio = Buffer.from(await r.arrayBuffer());
  if (texto.length <= 40) { if (curtas.size > 20) curtas.clear(); curtas.set(texto, audio); }
  return audio;
}
