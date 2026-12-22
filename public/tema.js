// Tema claro/escuro e tamanho da letra. Carregado no <head>, antes do desenho da página, para não piscar na cor errada.
// O style.css só olha para <html data-tema="claro|escuro"> e para --letra. A escolha fica guardada neste navegador.
window.TEMA = (() => {
  const doComputador = matchMedia('(prefers-color-scheme: dark)');
  const guardado = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const LETRAS = { pequena: 0.9, normal: 1, grande: 1.25 };
  const ler = () => { const t = guardado('tema'); return ['claro', 'escuro'].includes(t) ? t : 'auto'; };
  const lerLetra = () => { const t = guardado('letra'); return Object.hasOwn(LETRAS, t ?? '') ? t : 'normal'; };
  let escolha = ler(), letra = lerLetra();
  const aplicar = () => {
    const raiz = document.documentElement;
    raiz.dataset.tema = escolha === 'auto' ? (doComputador.matches ? 'escuro' : 'claro') : escolha;
    raiz.style.setProperty('--letra', LETRAS[letra]);
  };
  aplicar();
  doComputador.addEventListener('change', aplicar); // no automático, acompanha o computador na hora
  addEventListener('storage', (e) => { if (['tema', 'letra', null].includes(e.key)) { escolha = ler(); letra = lerLetra(); aplicar(); } }); // outra janela aberta
  return {
    get escolha() { return escolha; },
    definir(t) { escolha = t; guardar('tema', t); aplicar(); },
    get letra() { return letra; },
    definirLetra(t) { letra = t; guardar('letra', t); aplicar(); },
  };
})();
