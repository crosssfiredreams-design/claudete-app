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
