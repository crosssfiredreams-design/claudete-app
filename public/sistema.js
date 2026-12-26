// 🖥️ Diferenças entre Mac e Windows na TELA (carrega antes de todos). No servidor, quem cuida disso é o sistema.mjs.
const NO_WINDOWS = /Windows/i.test(navigator.userAgent);
const NAVEGADOR = NO_WINDOWS ? 'Edge' : 'Safari';
const RECARREGAR = NO_WINDOWS ? 'Ctrl+R' : '⌘R';
const AJUDA_MIC_WINDOWS = {
  'not-allowed': 'o navegador bloqueou o microfone. Clique no cadeado ao lado do endereço, libere o Microfone e recarregue a página (Ctrl+R).',
  'service-not-allowed': 'o ditado está bloqueado. No Windows, abra Configurações → Privacidade e segurança → Fala, ligue o reconhecimento de fala e recarregue a página.',
  'audio-capture': 'nenhum microfone encontrado. Confira em Configurações → Sistema → Som → Entrada.',
  'network': 'o reconhecimento de voz precisa de internet. Confira a conexão.',
  'language-not-supported': 'este navegador não tem ditado em português. Abra a Claudete no Edge.',
};
if (NO_WINDOWS) { // atalhos escritos na página: ⌥ Espaço no Mac = Ctrl + Espaço no Windows (Alt + Espaço abre um menu do Windows)
  const trocar = (t) => t.replace(/⌥ Espaço/g, 'Ctrl + Espaço').replace(/⌘V/g, 'Ctrl+V').replace(/⌘R/g, 'Ctrl+R');
  document.querySelectorAll('[title]').forEach((e) => { e.title = trocar(e.title); });
  document.querySelectorAll('.dica').forEach((e) => { e.textContent = trocar(e.textContent); });
}

// ---------- 📱 aberta no celular (quem marca window.CELULAR é o celular.mjs) ----------
const NO_CELULAR = !!window.CELULAR;
const AJUDA_MIC_CELULAR = {
  'not-allowed': 'o celular bloqueou o microfone. Feche a Claudete, abra de novo e toque em Permitir quando ele perguntar.',
  'audio-capture': 'não consegui usar o microfone do celular.',
  'network': 'o ditado precisa de internet. Confira a conexão.',
};
let tocador = null;
// o Safari (Mac e celular) só deixa tocar sozinho o tocador que já tocou uma vez num clique: libera um no primeiro clique e usa sempre ele
function novoAudio(url) { if (!tocador) return new Audio(url); tocador.pause(); tocador.src = url; return tocador; }
{
  const liberar = () => {
    if (tocador) return;
    const v = new DataView(new ArrayBuffer(844)), t = (i, s) => [...s].forEach((c, k) => v.setUint8(i + k, c.charCodeAt(0))); // 0,1 s de silêncio
    t(0, 'RIFF'); v.setUint32(4, 836, true); t(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); t(36, 'data'); v.setUint32(40, 800, true);
    for (let i = 44; i < 844; i++) v.setUint8(i, 128);
    const a = (tocador = new Audio(URL.createObjectURL(new Blob([v.buffer], { type: 'audio/wav' })))); a.play().catch((e) => { if (e.name === 'NotAllowedError' && tocador === a) tocador = null; }); // este clique não valeu: tenta no próximo
    if (NO_CELULAR && window.speechSynthesis) speechSynthesis.speak(new SpeechSynthesisUtterance(' '));
  };
  for (const q of NO_CELULAR ? ['touchend'] : ['click', 'keydown']) addEventListener(q, liberar, { capture: true });
}
if (NO_CELULAR) {
  const buscar = window.fetch.bind(window); // desconectado no computador: volta para a tela de entrar
  window.fetch = async (...a) => { const r = await buscar(...a); if (r.status === 401 && String(a[0]).startsWith('/api/')) location.replace('/entrar'); return r; };
}
