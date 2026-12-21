// ---------- comandos de voz do ditado ----------
// Interpretação pura (sem tela): recebe a frase dita SOZINHA depois de uma pausa, o texto antes dela e onde começa
// cada frase ditada (marcos). Devolve { texto, marcos, aviso } | { remoto } (correção pelo Claude) | { acao } | { deixar } | null.
// Funciona com QUALQUER palavra: "troca X por Y", "apague a terceira palavra", "coloque uma vírgula depois da palavra X"…
(() => {
  // ---- normalização: c = sem acento/minúsculo (para reconhecer); r = mesma frase com acentos (para copiar palavras)
  const limparFrase = (f) => f.normalize('NFC').replace(/[.,!?;:"“”]/g, ' ').replace(/\s+/g, ' ').trim();
  const baseLetra = (s) => [...s].map((ch) => (ch.length === 1 ? ch.normalize('NFD')[0] : ch)).join('').toLowerCase();
  const re = (s) => new RegExp(s, 'd');

  // ---- vocabulário
  const V_APAGAR = '(?:apaga|apague|apagar|deleta|delete|deletar|remove|remova|remover|tira|tire|tirar|exclui|exclua|excluir)';
  const V_MUDAR = '(?:troca|troque|trocar|muda|mude|mudar|substitui|substitua|substituir|altera|altere|alterar|corrige|corrija|corrigir|transforma|transforme|transformar)';
  const V_POR = '(?:coloca|coloque|colocar|poe|ponha|por|bota|bote|botar|adiciona|adicione|adicionar|insere|insira|inserir|acrescenta|acrescente|acrescentar|da|de|dar|deixa|deixe|faz|faca|fazer|pula|pule|pular)';
  const V_CORRIGIR = '(?:corrige|corrija|corrigir|ajusta|ajuste|ajustar|arruma|arrume|arrumar|conserta|conserte|consertar|revisa|revise|revisar|melhora|melhore|melhorar|verifica|verifique)';
  const V_REESCREVER = '(?:reescreve|reescreva|reescrever|edita|edite|editar|deixa|deixe|torna|torne|transforma|transforme|resume|resuma|melhora|melhore|formata|formate|traduz|traduza|organiza|organize)';
  const ORD = { primeira: 1, primeiro: 1, segunda: 2, segundo: 2, terceira: 3, terceiro: 3, quarta: 4, quarto: 4, quinta: 5, quinto: 5,
    sexta: 6, sexto: 6, setima: 7, setimo: 7, oitava: 8, oitavo: 8, nona: 9, nono: 9, decima: 10, decimo: 10,
    ultima: -1, ultimo: -1, penultima: -2, penultimo: -2, antepenultima: -3, antepenultimo: -3 };
  const NUM = { um: 1, uma: 1, dois: 2, duas: 2, tres: 3, quatro: 4, cinco: 5, seis: 6, sete: 7, oito: 8, nove: 9, dez: 10 };
  const R_ORD = '(' + Object.keys(ORD).join('|') + '|\\d+(?:a|o|ª|º)?)';
  const R_NUM = '(' + Object.keys(NUM).join('|') + '|\\d+)';
  const R_FIM = '(?: (?:do|no|em todo o|de todo o|em todo|o) texto(?: inteiro| todo)?| (?:da|na) mensagem(?: toda| inteira)?)?';
  const ordinal = (s) => ORD[s] ?? parseInt(s, 10);
  const numero = (s) => NUM[s] ?? parseInt(s, 10);
  const SINAIS = [['ponto de interrogacao', '?'], ['interrogacao', '?'], ['ponto de exclamacao', '!'], ['exclamacao', '!'],
    ['ponto e virgula', ';'], ['ponto final', '.'], ['dois pontos', ':'], ['reticencias', '...'], ['virgula', ','], ['ponto', '.'],
    ['espaco', ' '], ['quebra de linha', '\n'], ['nova linha', '\n'], ['linha', '\n'], ['paragrafo', '\n\n'], ['travessao', ' —'], ['hifen', '-']];
  const R_SINAL = '(' + SINAIS.map((s) => s[0]).join('|') + ')';
  const sinal = (s) => SINAIS.find((x) => x[0] === s)[1];
  const ALVOS = '(?:acentuacao|acentos?|ortografia|pontuacao|gramatica|virgulas|concordancia|portugues|situacao|erros? de (?:digitacao|portugues|escrita|ortografia|acentuacao))';

  // ---- leitura do texto
  function palavras(t) { // cada palavra com a posição do "miolo" (sem pontuação colada)
    const out = [];
    for (const m of t.matchAll(/\S+/g)) {
      const mm = m[0].match(/^([^\p{L}\p{N}]*)(.*?)([^\p{L}\p{N}]*)$/u);
      const ini = m.index + mm[1].length;
      if (mm[2]) out.push({ ini, fim: ini + mm[2].length });
    }
    return out;
  }
  function frases(t, ms) { // frase = pausa sua (marco) ou pontuação final ou quebra de linha
    const cortes = new Set([0]);
    for (const m of ms) if (m > 0 && m < t.length) cortes.add(m);
    for (const m of t.matchAll(/[.!?…]+(?=\s)|\n/g)) cortes.add(m.index + m[0].length);
    const ini = [...new Set([...cortes].sort((a, b) => a - b).map((p) => { while (p < t.length && /\s/.test(t[p])) p++; return p; }))].filter((p) => p < t.length);
    return ini.map((s, i) => ({ ini: s, fim: i + 1 < ini.length ? ini[i + 1] : t.length }));
  }
  function ocorrencias(t, x) { // onde aparece a palavra/expressão x (palavra inteira, sem ligar para acento/maiúscula)
    const alvo = baseLetra(limparFrase(x)); if (!alvo) return [];
    const esc = alvo.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/ /g, '\\s+');
    return [...baseLetra(t).matchAll(new RegExp('(?<![\\p{L}\\p{N}])' + esc + '(?![\\p{L}\\p{N}])', 'gu'))].map((m) => ({ ini: m.index, fim: m.index + m[0].length }));
  }
  const tirarPalavraDe = (x) => x.replace(/^(?:(?:a|o|as|os) )?(?:palavras?|termos?|express(?:ao|ão)) /i, '');
  function acharAlvo(t, xn, xr, todas) { // "a terceira palavra" | "a palavra casa" | "casa"
    const m = xn.match(new RegExp('^(?:a |o )?' + R_ORD + ' palavra' + R_FIM + '$'));
    if (m) { const ws = palavras(t), n = ordinal(m[1]), w = ws[n > 0 ? n - 1 : ws.length + n]; return w ? [w] : []; }
    const oc = ocorrencias(t, tirarPalavraDe(xr.replace(new RegExp(R_FIM.slice(0, -1) + '$', 'i'), '')));
    return todas ? oc : oc.slice(-1);
  }

  // ---- edição do texto mantendo os marcos de frase no lugar
  function editar(t, ms, a, b, ins = '') {
    const d = ins.length - (b - a), texto = t.slice(0, a) + ins + t.slice(b);
    const marcos = ms.filter((m) => m <= a || m >= b).map((m) => (m > a || (a === b && m === a && m > 0) ? m + d : m));
    return { texto, marcos: [...new Set(marcos)].filter((m) => m <= texto.length) };
  }
  const maiusculaInicio = (antes, depois) => (/^\p{Lu}/u.test(antes) && /^\p{Ll}/u.test(depois) ? depois[0].toUpperCase() + depois.slice(1) : depois);
  function apagarTrecho(t, ms, a, b) { // apaga e leva junto UM espaço vizinho
    let fim = b, ini = a;
    const dep = t.slice(b).match(/^\s+/);
    if (dep && (a === 0 || /\s/.test(t[a - 1]))) fim += dep[0].length; else { const ant = t.slice(0, a).match(/\s+$/); if (ant) ini -= ant[0].length; }
    const r = editar(t, ms, ini, fim);
    if (ini === 0) r.texto = maiusculaInicio(t, r.texto);
    return r;
  }
  function apagarFrase(t, ms, fs, k) {
    const f = fs[k]; if (!f) return null;
    if (k + 1 < fs.length) return { ...editar(t, ms, f.ini, fs[k + 1].ini), primeira: k === 0 };
    let ini = f.ini; while (ini > 0 && /\s/.test(t[ini - 1])) ini--;
    return editar(t, ms, ini, t.length);
  }
  const casarCaixa = (orig, novo) => (/^\p{Lu}/u.test(orig) && /^\p{Ll}/u.test(novo) ? novo[0].toUpperCase() + novo.slice(1) : novo);
  const pos = (n, total) => (n > 0 ? n - 1 : total + n);

  function interpretar(frase, antes, ms) {
    const r0 = limparFrase(frase), c = baseLetra(r0), r = c.length === r0.length ? r0 : c;
    if (!c || c.split(' ').length > 16) return null;
    const t = antes;
    const g = (m, i) => (m.indices[i] ? r.slice(m.indices[i][0], m.indices[i][1]) : undefined); // pedaço com acentos
    const ok = (x, aviso) => (x ? { texto: x.texto, marcos: x.marcos, aviso } : null);
    let m;

    // ---- ações
    if (/^(?:(?:pode|ja pode|agora pode|entao) )?(?:envia|enviar|envie|manda|mandar|mande|envia ai|manda ai)(?: isso| essa| a mensagem| mensagem| essa mensagem| o texto| texto| esse texto| meu texto| o meu texto| o texto todo| pra claudete| para claudete| pra mim| ai)?(?: agora| ja| por favor)?$|^(?:pronto )?(?:pode )?(?:enviar|mandar|envia|manda)(?: (?:enviar|mandar|envia|manda))*(?: texto)?$|^manda ver$/.test(c)) return { acao: 'enviar', texto: t, marcos: ms, aviso: '📨 Enviando' };
    if (/^(?:le|leia|ler) (?:o texto|a mensagem|pra mim|para mim|o que eu (?:escrevi|falei))$/.test(c)) return { acao: 'ler', texto: t, marcos: ms, aviso: '🔊 Lendo o texto' };
    if (/^(?:le|leia|ler|repete|repita|repetir|fala|fale)(?: de novo| a (?:sua |tua )?(?:ultima )?resposta| sua resposta| tua resposta| o que voce (?:disse|falou|respondeu|escreveu))$|^(?:repete|repita)$/.test(c)) return { acao: 'lerResposta', texto: t, marcos: ms, aviso: '🔊 Lendo a resposta' };
    if (/^(?:para|pare|parar) de (?:ler|falar)$|^silencio$|^(?:pausa|pausar|pausa a leitura)$/.test(c)) return { acao: /^pausa/.test(c) ? 'pausarLeitura' : 'pararLeitura', texto: t, marcos: ms, aviso: '🔇 Leitura parada' };
    if (/^(?:continua|continue|continuar)(?: a leitura| lendo)?$/.test(c)) return { acao: 'continuarLeitura', texto: t, marcos: ms, aviso: '🔊 Continuando' };
    if ((m = /^(?:(?:le|leia|fala|fale) )?mais (alto|baixo)$/.exec(c))) return { acao: m[1] === 'alto' ? 'maisAlto' : 'maisBaixo', texto: t, marcos: ms, aviso: m[1] === 'alto' ? '🔊 Mais alto' : '🔉 Mais baixo' };
    if ((m = /^(?:(?:le|leia|fala|fale) )?mais (rapido|devagar)$/.exec(c))) return { acao: m[1] === 'rapido' ? 'maisRapido' : 'maisDevagar', texto: t, marcos: ms, aviso: m[1] === 'rapido' ? '⏩ Mais rápido' : '⏪ Mais devagar' };
    if (/^(?:para|pare|parar) (?:de ouvir|de ditar|o ditado|o microfone)$|^(?:desliga|desligue|desligar) o microfone$/.test(c)) return { acao: 'parar', texto: t, marcos: ms, aviso: '🎙️ Microfone desligado' };

    // ---- correções feitas pelo Claude (acentuação, ortografia, reescrever…)
    if (re(`^${V_CORRIGIR}(?: \\S+){0,5} ${ALVOS}(?: d[aoe]s? (?:\\S+ ){0,2}(?:palavras?|frases?)(?: \\S+)?)?${R_FIM}$`).test(c)
      || re(`^${V_REESCREVER} (?:o texto|a mensagem|tudo)(?: .*)?$`).test(c)) {
      if (!t.trim()) return { deixar: 'Não há texto para corrigir' };
      return { remoto: frase.trim(), texto: t, marcos: ms, aviso: '✍️ Corrigindo com o Claude…' };
    }

    // ---- apagar
    if (re(`^(?:${V_APAGAR} (?:tudo|o texto(?: todo| inteiro)?|a mensagem(?: toda| inteira)?)|limpa(?:r)?(?: tudo| o texto| a mensagem)?)$`).test(c)) return { texto: '', marcos: [], aviso: '🗑 Apaguei tudo' };
    if (re(`^${V_APAGAR}(?: isso| essa| essa frase| a frase| a ultima frase| ultima frase| a ultima| o ultimo| a ultima parte)?$`).test(c)) {
      if (ms.length && ms.at(-1) < t.length) return { texto: t.slice(0, ms.at(-1)).replace(/\s+$/, ''), marcos: ms.slice(0, -1), aviso: '🗑 Apaguei a última frase' };
      const fs = frases(t, ms); if (!fs.length) return { deixar: 'Nada para apagar' };
      return ok(apagarFrase(t, ms, fs, fs.length - 1), '🗑 Apaguei a última frase');
    }
    if (re(`^${V_APAGAR}(?: a| o)?(?: ultima)? palavra$`).test(c)) {
      const ws = palavras(t); if (!ws.length) return { deixar: 'Nada para apagar' };
      return ok(apagarTrecho(t, ms, ws.at(-1).ini, ws.at(-1).fim), '🗑 Apaguei a última palavra');
    }
    if ((m = re(`^${V_APAGAR} (?:a |o )?${R_ORD} (palavra|frase)${R_FIM}$`).exec(c)) || (m = re(`^${V_APAGAR} (?:a |o )?(palavra|frase) (?:numero )?${R_NUM}${R_FIM}$`).exec(c))) {
      const [n, tipo] = /^(palavra|frase)$/.test(m[1]) ? [numero(m[2]), m[1]] : [ordinal(m[1]), m[2]];
      if (tipo === 'palavra') { const ws = palavras(t), w = ws[pos(n, ws.length)]; if (!w) return { deixar: `O texto não tem a ${m[1]} palavra` }; return ok(apagarTrecho(t, ms, w.ini, w.fim), `🗑 Apaguei a ${n > 0 ? n + 'ª' : n === -1 ? 'última' : 'penúltima'} palavra`); }
      const fs = frases(t, ms), k = pos(n, fs.length); if (!fs[k]) return { deixar: 'O texto não tem essa frase' };
      const x = apagarFrase(t, ms, fs, k); if (x.primeira) x.texto = maiusculaInicio(t, x.texto);
      return ok(x, `🗑 Apaguei a ${n > 0 ? n + 'ª' : n === -1 ? 'última' : 'penúltima'} frase`);
    }
    if ((m = re(`^${V_APAGAR} (?:as |os )?(ultimas |ultimos |primeiras |primeiros )?${R_NUM} (?:ultimas |ultimos |primeiras |primeiros )?(palavras|frases)$`).exec(c))) {
      const n = numero(m[2]), inicio = /^primeir/.test(m[1] || '') || /primeir/.test(c.split(m[2])[1] || '');
      let x = { texto: t, marcos: ms };
      for (let i = 0; i < n; i++) {
        if (m[3] === 'palavras') { const ws = palavras(x.texto), w = inicio ? ws[0] : ws.at(-1); if (!w) break; x = apagarTrecho(x.texto, x.marcos, w.ini, w.fim); }
        else { const fs = frases(x.texto, x.marcos); if (!fs.length) break; const y = apagarFrase(x.texto, x.marcos, fs, inicio ? 0 : fs.length - 1); if (y.primeira) y.texto = maiusculaInicio(x.texto, y.texto); x = y; }
      }
      return ok(x, `🗑 Apaguei ${inicio ? 'as primeiras' : 'as últimas'} ${n} ${m[3]}`);
    }
    if ((m = re(`^${V_APAGAR} (todas as |todos os )?(?:a |as |o |os )?(?:palavras?|termos?|expressao) (.+?)${R_FIM}$`).exec(c))) {
      const oc = ocorrencias(t, g(m, 2)), alvo = m[1] ? oc : oc.slice(-1);
      if (!alvo.length) return { deixar: `Não achei "${g(m, 2)}" no texto` };
      let x = { texto: t, marcos: ms }; for (const o of alvo.reverse()) x = apagarTrecho(x.texto, x.marcos, o.ini, o.fim);
      return ok(x, `🗑 Apaguei "${g(m, 2)}"${alvo.length > 1 ? ` (${alvo.length}x)` : ''}`);
    }

    // ---- colocar pontuação / espaço / linha
    if ((m = re(`^${V_POR} (?:um |uma |o |a )?${R_SINAL}(?: no final| no fim| ao final| aqui)?(?: do texto| da frase| da mensagem)?(?: e (?:continu|segu)\\S*(?: .*)?)?$`).exec(c))) {
      let s = sinal(m[1]);
      if (s === ' ' && /^(?:da|de|dar|deixa|deixe|pula|pule|pular|faz|faca|fazer) /.test(c)) s = '\n\n'; // "dê espaço e continue…" = novo parágrafo
      const base = /^[ \n]/.test(s) ? t : t.replace(/\s+$/, '');
      const nomes = { '.': 'ponto final', ',': 'vírgula', '?': 'interrogação', '!': 'exclamação', ':': 'dois pontos', ';': 'ponto e vírgula', '...': 'reticências', ' ': 'espaço', '\n': 'nova linha', '\n\n': 'novo parágrafo', ' —': 'travessão', '-': 'hífen' };
      return { texto: base + s, marcos: ms.filter((x) => x <= base.length), aviso: `✏️ Coloquei ${nomes[s] || s}` };
    }
    if ((m = re(`^${V_POR} (?:um |uma |o |a )?${R_SINAL} (depois|antes|apos) (?:da |do |de )?(.+)$`).exec(c))) {
      const s = sinal(m[1]), [o] = acharAlvo(t, c.slice(m.indices[3][0]), g(m, 3), false);
      if (!o) return { deixar: `Não achei "${tirarPalavraDe(g(m, 3))}" no texto` };
      if (m[2] === 'antes') {
        if (/^[ \n]/.test(s)) return ok(editar(t, ms, o.ini, o.ini, s), `✏️ Coloquei antes de "${t.slice(o.ini, o.fim)}"`);
        let a = o.ini; while (a > 0 && /\s/.test(t[a - 1])) a--;
        return ok(editar(t, ms, a, o.ini, s + ' '), `✏️ Coloquei "${s.trim()}" antes de "${t.slice(o.ini, o.fim)}"`);
      }
      return ok(editar(t, ms, o.fim, o.fim, s), `✏️ Coloquei "${s.trim() || 'espaço'}" depois de "${t.slice(o.ini, o.fim)}"`);
    }
    // colocar uma palavra antes/depois de outra, ou no começo/final
    if ((m = re(`^${V_POR} (?:a palavra |o termo |a expressao )?(.+?) (depois|antes|apos) (?:da |do |de )?((?:a )?palavra .+|o termo .+|(?:a )?${R_ORD} palavra)$`).exec(c))) {
      const y = tirarPalavraDe(g(m, 1)), [o] = acharAlvo(t, c.slice(m.indices[3][0]), g(m, 3), false);
      if (!o) return { deixar: `Não achei "${tirarPalavraDe(g(m, 3))}" no texto` };
      return m[2] === 'antes' ? ok(editar(t, ms, o.ini, o.ini, y + ' '), `✏️ Coloquei "${y}"`) : ok(editar(t, ms, o.fim, o.fim, ' ' + y), `✏️ Coloquei "${y}"`);
    }
    if ((m = re(`^${V_POR} (?:a palavra |o termo |a expressao )?(.+?) no (comeco|inicio|final|fim) (?:do texto|da mensagem)$`).exec(c))) {
      const y = tirarPalavraDe(g(m, 1));
      if (/comeco|inicio/.test(m[2])) { const x = editar(t, ms, 0, 0, y + (t ? ' ' : '')); return ok(x, `✏️ Coloquei "${y}" no começo`); }
      return { texto: t.replace(/\s+$/, '') + (t.trim() ? ' ' : '') + y, marcos: ms, aviso: `✏️ Coloquei "${y}" no final` };
    }

    // ---- trocar (qualquer palavra, ou por posição: "a terceira palavra")
    if ((m = re(`^${V_MUDAR} (todas as |todos os )?(.+?) (?:por|para|pra|pelo|pela|pelos|pelas) (.+?)( em todo o texto| no texto inteiro| no texto todo| em tudo| em todo lugar| em todos os lugares)?$`).exec(c))) {
      const todas = !!(m[1] || m[4]), y = tirarPalavraDe(g(m, 3));
      const alvos = acharAlvo(t, c.slice(m.indices[2][0], m.indices[2][1]), g(m, 2), todas);
      if (!alvos.length) return { deixar: `Não achei "${tirarPalavraDe(g(m, 2))}" no texto` };
      let x = { texto: t, marcos: ms }; const orig = t.slice(alvos.at(-1).ini, alvos.at(-1).fim);
      for (const o of [...alvos].reverse()) x = editar(x.texto, x.marcos, o.ini, o.fim, casarCaixa(x.texto.slice(o.ini, o.fim), y));
      return ok(x, `✏️ Troquei "${orig}" por "${y}"${alvos.length > 1 ? ` (${alvos.length}x)` : ''}`);
    }

    // ---- juntar duas palavras
    if ((m = re(`^(?:junta|junte|juntar|cola|cole|colar|une|una) (?:as palavras )?(.+?) (?:e|com) (.+)$`).exec(c))) {
      const [o] = ocorrencias(t, g(m, 1) + ' ' + g(m, 2)).slice(-1);
      if (!o) return { deixar: `Não achei "${g(m, 1)} ${g(m, 2)}" no texto` };
      return ok(editar(t, ms, o.ini, o.fim, t.slice(o.ini, o.fim).replace(/\s+/g, '')), `✏️ Juntei "${g(m, 1)}${g(m, 2)}"`);
    }

    // ---- maiúscula / minúscula
    if ((m = re(`^(?:(?:coloca|coloque|deixa|deixe|poe|ponha|bota|bote|escreve|escreva|muda|mude) )?(?:a |o )?(.+?) (?:em|com) (?:letra |inicial )?(maiusculas?|maiusculo|minusculas?|minusculo|caixa alta|caixa baixa)$`).exec(c))) {
      const alto = /maiusc|alta/.test(m[2]), tudo = /^(?:tudo|todo o texto|o texto(?: todo| inteiro)?|texto todo|a mensagem(?: toda)?)$/.test(m[1]);
      if (tudo) return { texto: alto ? t.toUpperCase() : t.toLowerCase(), marcos: ms, aviso: alto ? '🔠 Tudo em maiúsculas' : '🔡 Tudo em minúsculas' };
      const [o] = acharAlvo(t, m[1], g(m, 1), false);
      if (!o) return null; // não parece comando: fica como texto
      const w = t.slice(o.ini, o.fim);
      const novo = /caixa alta/.test(m[2]) ? w.toUpperCase() : alto ? w[0].toUpperCase() + w.slice(1) : w.toLowerCase();
      return ok(editar(t, ms, o.ini, o.fim, novo), `✏️ "${novo}"`);
    }
    return null;
  }

  const api = { interpretar, palavras, frases, ocorrencias };
  if (typeof window !== 'undefined') window.comandosVoz = api;
  if (typeof globalThis !== 'undefined') globalThis.comandosVoz = api;
})();
