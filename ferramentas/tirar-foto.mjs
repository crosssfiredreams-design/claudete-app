// Tira do banco as fotos erradas (e não usa mais). Uso: node tirar-foto.mjs "título" "outro título"
import { imagemErrada, catalogo } from '../imagens.mjs';
for (const t of process.argv.slice(2)) {
  const achadas = catalogo().filter((i) => i.titulo === t); if (!achadas.length) console.log('não achei:', t);
  for (const i of achadas) console.log(imagemErrada(i.arquivo) ? 'tirei:' : 'não consegui:', i.titulo, '·', i.temas.join(', '));
}
