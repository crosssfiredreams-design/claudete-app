// Setinha no topo: esconde (subindo) ou mostra (descendo) as opções de permissões, modelo, voz, mascote…
(() => {
  const header = document.querySelector('main > header'), controles = header?.querySelector('.controles');
  if (!header || !controles) return;
  const seta = document.createElement('button');
  seta.id = 'seta';
  seta.innerHTML = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6l4.5 4.5L12.5 6"/></svg>';
  header.insertBefore(seta, controles);
  const aplicar = (recolher) => {
    header.classList.toggle('recolhido', recolher);
    seta.title = recolher ? 'Mostrar opções (permissões, modelo, voz…)' : 'Esconder opções';
    localStorage.setItem('opcoesAbertas', recolher ? '0' : '1');
  };
  aplicar(localStorage.getItem('opcoesAbertas') !== '1'); // começa escondido
  seta.onclick = () => aplicar(!header.classList.contains('recolhido'));
})();
