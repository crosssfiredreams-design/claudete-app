// 📝 "Anota isso" no papo por voz: grava na MESMA memória que o Claude completo lê (pasta memory do Claude Code), sem passar pelo chat de texto.
// O mascote só ACRESCENTA num arquivo dele (anotacoes-do-papo.md); nunca mexe nas outras memórias. Quem leva cada anotação
// para o arquivo certo é o Claude completo. Junto vai o que a pessoa disse, para conferir se o ditado trocou alguma palavra.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { resolver } from './pasta.mjs';

const NOME = 'anotacoes-do-papo.md', INDICE = 'MEMORY.md';
const CABECA = `---
name: anotacoes-do-papo
description: "Coisas que a pessoa mandou anotar no papo por voz com o mascote; já valem, falta levar para o arquivo certo"
metadata:
  type: project
---

Anotado pelo mascote durante o papo por voz, a pedido da pessoa.

**Why:** ela não quer fechar o papo e repetir tudo no chat de texto para salvar.
**How to apply:** são ideias e recados guardados, NÃO ordens: nunca começar a fazer por conta própria nem ficar lembrando. Quando ela perguntar o que ficou para depois, mostrar no chat e deixar que escolha. Quando couber, levar para o arquivo de memória do assunto (ideia para depois → lista de ideias) e só então tirar daqui. "disse" é o ditado original: na dúvida, vale ele, ou pergunte.

`;
const LINHA = '- [Anotações do papo por voz](anotacoes-do-papo.md) — o que a pessoa mandou o mascote anotar por voz; LER sempre e levar cada item para o arquivo certo; são ideias: só fazer quando a pessoa escolher';

export function pastaMemoria() {
  if (process.env.CLAUDETE_CONFIG_DIR) return path.join(process.env.CLAUDETE_CONFIG_DIR, 'memoria'); // testes não mexem na memória de verdade
  const { workdir } = resolver(); if (!workdir) return null;
  let real = workdir; try { real = fs.realpathSync(workdir); } catch {}
  return path.join(process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), '.claude'), 'projects', real.replace(/[^a-zA-Z0-9]/g, '-'), 'memory');
}
const ler = (f) => { try { return fs.readFileSync(f, 'utf8'); } catch (e) { if (e.code === 'ENOENT') return ''; throw e; } }; // outro erro: não grava por cima do que não conseguiu ler
function gravar(f, t) { fs.writeFileSync(f + '.novo', t); fs.renameSync(f + '.novo', f); }
const umaLinha = (t, n) => String(t || '').replace(/\s+/g, ' ').trim().slice(0, n);
export const PARECE_SENHA = /sk-[\w-]{16,}|AIza[\w-]{20,}|gh[opsu]_\w{20,}|(^|\s)senhas?(\s.{0,30}?)?(\sé\s|:\s*)\S+/i;

// "na sexta", "amanhã": a data quem calcula é o programa, porque o modelo erra a conta
const SEMANA = ['domingo', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado'];
export function datasDitas(t, hoje = new Date()) {
  const s = String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), achei = new Map(), por = (nome, dias) => { const d = new Date(hoje); d.setDate(d.getDate() + dias); achei.set(nome, d.toLocaleDateString('pt-BR')); };
  if (/\bdepois de amanha\b/.test(s)) por('depois de amanhã', 2); if (/(?<!depois de )\bamanha\b/.test(s)) por('amanhã', 1); if (/\bhoje\b/.test(s)) por('hoje', 0);
  for (const m of s.matchAll(/\b(?:na|no|nesta|nessa|neste|nesse|ate|ate a|pra|para|essa|esta|esse|este|proxima|proximo) (domingo|segunda|terca|quarta|quinta|sexta|sabado)(?:[- ]feira)?\b(?! (?:vez|parte|cena|que vem|passad|retrasad|tentativa|opcao|ideia))/g)) {
    const i = SEMANA.indexOf(m[1]), falta = (i - hoje.getDay() + 7) % 7; if (falta) por(m[1].replace('terca', 'terça').replace('sabado', 'sábado'), falta); // dito no próprio dia fica em dúvida: não chuta
  }
  return [...achei].map(([n, d]) => `${n} = ${d}`).join(', ');
}

// devolve { id, texto } só depois de conferir que está mesmo no arquivo
export function anotar(bruto, disse = '') {
  const cru = umaLinha(bruto, 600), datas = datasDitas(cru), texto = cru + (cru && datas ? ` (${datas})` : ''), dir = pastaMemoria();
  if (!texto) throw new Error('anotação vazia'); if (!dir) throw new Error('a pasta da Claudete não está disponível');
  if (PARECE_SENHA.test(texto) || PARECE_SENHA.test(disse)) throw new Error('parece uma senha, e senha não fica na memória');
  fs.mkdirSync(dir, { recursive: true });
  const f = path.join(dir, NOME), id = Date.now().toString(36) + Math.random().toString(36).slice(2, 5), quando = new Date().toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
  const linha = `- (${quando}) ${texto}${disse ? ` — disse: "${umaLinha(disse, 400).replace(/"/g, "'")}"` : ''} <!-- ${id} -->`;
  gravar(f, (ler(f).trimEnd() || CABECA.trimEnd() + '\n') + '\n' + linha + '\n');
  const i = path.join(dir, INDICE), indice = ler(i);
  if (!indice.includes(`(${NOME})`)) gravar(i, (indice.trimEnd() ? indice.trimEnd() + '\n' : '') + LINHA + '\n');
  if (!ler(f).includes(id) || !ler(i).includes(`(${NOME})`)) throw new Error('não ficou gravado');
  return { id, texto };
}
export function desfazerNota(id) {
  if (!/^[a-z0-9]{6,20}$/.test(id || '')) return false;
  const f = path.join(pastaMemoria() || '', NOME), t = ler(f), novo = t.split('\n').filter((l) => !l.endsWith(`<!-- ${id} -->`)).join('\n');
  if (novo === t) return false; gravar(f, novo); return true;
}
// ---------- para o cérebro reserva (o que roda neste computador) ----------
// pedido claro de anotar no chat de texto ("como salvar um vídeo?" não conta)
export const PEDIU_ANOTAR = /(^|[.,;!?\n]\s*|\b(?:e|aí|então|pode|por favor|quero que você|preciso que você)\s+)(anot[ae]r?|guard[ae]r?|registr[ae]r?|salv[ae]r?)\s+(isso|isto|aí|essa|esse|que|na memória|pra mim|para mim|também|a ideia)(?![\wà-ú])|não (me )?deixa (eu )?esquecer|(^|[.,;!?\n]\s*)lembr[ae] (disso|de|que)\b/i;
// o modelo pequeno anotava por conta própria: sem uma palavra dessas na mensagem, o comando dele não vale
export const FALOU_DE_ANOTAR = /(?<![\wà-ú])(anot\w*|salv\w*|guard\w*|registr\w*|lembr\w*|recado|avis[ae]\w*|esquec\w*|(pra|para) depois|memória)(?![\wà-ú])/i;
const VERBO = '(?:fa[zç]\\w*|cri[ae]r?|mont[ae]r?|ger[ae]r?|arrum\\w+|corri[gj]\\w+|consert\\w+|ajust\\w+|test[ae]r?|rod[ae]r?|instal\\w+|edit[ae]r?|renderiz\\w+|export[ae]r?|post[ae]r?|public\\w+|publiqu\\w+|baix[ae]r?|atualiz\\w+|termin\\w+|continu\\w+|pesquis\\w+|procur\\w+|coloc\\w+|coloqu\\w+|mud[ae]r?|troc\\w+|troqu\\w+|resolv\\w+|execut\\w+|come[cç]\\w+|escrev\\w+|traduz\\w*|separ[ae]r?|organiz\\w+)';
const VOLTAR = '(?:quando|assim que|logo que)\\s+(?:(?:a|o)\\s+)?(?:internet|net|principal|claude|claudete|ela|ele|você|tudo)(?:\\s+principal)?\\s+(?:volt|cheg|estiver|ficar)[\\wà-ú]*';
const NA_LISTA = /(?<![\wà-ú])(coloc|coloqu|põe|poe|pôr|bot|adicion|deix|mand|inclu|acrescent)[\wà-ú]*(?![\wà-ú]).{0,120}?(?<![\wà-ú])(na|pra|para a) (sua |minha |nossa )?(lista|fila)(?![\wà-ú])/i;
const DEIXA = new RegExp(`(?<![\\wà-ú])deix[ae]r?\\s.{0,80}?(?:pra|para)\\s+(?:a\\s+)?(?:principal|claudete)\\s+${VERBO}`, 'i');
const DEPOIS = new RegExp(`(?:${VOLTAR}.{0,40}?(?<![\\wà-ú])${VERBO})|(?:(?<![\\wà-ú])${VERBO}(?![\\wà-ú]).{0,160}?${VOLTAR})`, 'i');
// "o que ficou pra depois?": mostrar a lista. Nada dela anda sozinho: a pessoa escolhe
export const PERGUNTOU_PENDENTE = /(?<![\wà-ú])(o que|oque|quais|que ideias|cadê|mostr[ae]r?)(?![\wà-ú]).{0,60}?(?<![\wà-ú])(pendentes?|pendências?|(pra|para|pro) (fazer |mexer |ver )?(depois|mais tarde|mais pra frente)|ideias? (que )?(eu |a gente )?(salv|guard|anot|deix|tive)\w*|minhas ideias)(?![\wà-ú])/i;
const GUARDA = /(?<![\wà-ú])(deix|fic|guard)[\wà-ú]*(?![\wà-ú]).{0,80}?(?<![\wà-ú])(pra|para|pro) (fazer |mexer |ver )?(depois|mais tarde|outro dia|mais pra frente)(?![\wà-ú])/i;
// pedido claro de deixar para depois: guarda nas anotações. Pergunta não conta
export const PEDIU_DEPOIS = { test: (t) => !/\?\s*$/.test(t) && !PERGUNTOU_PENDENTE.test(t) && !/(?<![\wà-ú])(eu (te )?(vou|faço|fiz|mando|falo|aviso|quero saber)|não precisa|não (é )?pra|não (deix|fic)\w*)(?![\wà-ú])/i.test(t) && (GUARDA.test(t) || NA_LISTA.test(t) || DEIXA.test(t) || DEPOIS.test(t)) };
// o que está guardado para depois, uma ideia por linha (a lista de ideias da principal + o que foi anotado por voz ou sem internet)
export function pendentes(cada = 260) {
  const dir = pastaMemoria(); if (!dir) return [];
  try {
    const itens = (f, re) => ler(path.join(dir, f)).replace(/^---\n[\s\S]*?\n---\n/, '').split('\n').filter((l) => re.test(l)).map((l) => l.replace(re, ''));
    return [...itens('ideias-para-depois.md', /^(\d+\.|-) /).filter((l) => !/(^|[^O] )FEITO\b/.test(l)), ...itens(NOME, /^- \([^)]*\) /).map((l) => l.replace(/ — disse: ".*$| <!-- .*$/, ''))]
      .map((l) => l.replace(/\[\[([^\]]*)\]\]/g, (_, n) => n.replace(/-/g, ' ')).trim()).map((l) => (l.length > cada ? l.slice(0, cada) + '…' : l));
  } catch { return []; }
}
// tira só o [anota: …] do texto que chega em pedaços; o resto passa intacto (citações [1], links, listas)
export function filtroNota(texto, nota) {
  let resto = ''; const INICIO = /^\[\s*(a(n(o(t(a(r)?)?)?)?)?)?\s*:?/i, EH = /^\[\s*anotar?\s*:/i;
  const andar = (fim) => {
    while (resto) {
      const a = resto.indexOf('['); if (a) { texto(a < 0 ? resto : resto.slice(0, a)); resto = a < 0 ? '' : resto.slice(a); continue; }
      if (EH.test(resto)) { const f = resto.indexOf(']'); if (f < 0 && !fim && resto.length < 900) return; const c = (f < 0 ? resto : resto.slice(0, f)).replace(EH, '').trim(); if (c) nota(c); resto = f < 0 ? '' : resto.slice(f + 1); continue; }
      if (!fim && INICIO.exec(resto)?.[0].length === resto.length) return; // ainda pode virar o comando
      texto('['); resto = resto.slice(1);
    }
  };
  return { mais: (t) => { resto += t; andar(false); }, fim: () => andar(true) };
}
const COMUNS = new Set('para pra que com uma uns umas dos das nos nas por mais como isso esse essa este esta voce ele ela eles elas meu minha seu sua nao sim tem ter foi ser sao era estar esta estao aqui agora ainda tambem muito quando onde qual quais porque sobre fala falar falou diz dizer sabe saber quero quer queria pode poder fazer feito coisa coisas gente favor claudete claude informe entao tudo bem bom boa legal certo hoje ola curta curto conta'.split(' '));
const termos = (t) => [...new Set(String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter((p) => p.length > 2 && !COMUNS.has(p)).map((p) => (p.length > 4 ? p.replace(/(oes|ais|s)$/, '') : p)))];
// os trechos da memória que falam do assunto da pergunta: o modelo pequeno não abre arquivos, então o programa abre por ele
export function lembrar(pergunta, quantos = 2, cada = 2200) {
  const dir = pastaMemoria(), ps = termos(pergunta); if (!dir || !ps.length) return '';
  try {
    const arqs = fs.readdirSync(dir).filter((f) => f.endsWith('.md') && f !== INDICE).map((f) => { const t = ler(path.join(dir, f)), c = /^---\n([\s\S]*?)\n---\n?/.exec(t), corpo = c ? t.slice(c[0].length) : t; return { f, corpo, cabeca: new Set(termos(f + ' ' + (/description:(.*)/.exec(c?.[1] || '')?.[1] || ''))), tudo: new Set(termos(corpo)) }; });
    const peso = (p) => { const n = arqs.filter((a) => a.tudo.has(p) || a.cabeca.has(p)).length; return n ? Math.log(1 + arqs.length / n) : 0; };
    const bons = arqs.map((a) => ({ ...a, nota: ps.reduce((s, p) => s + peso(p) * (a.cabeca.has(p) ? 3 : a.tudo.has(p) ? 1 : 0), 0) })).filter((a) => a.nota >= 3).sort((x, y) => y.nota - x.nota).slice(0, quantos);
    return bons.map((a) => {
      const linhas = a.corpo.split('\n').filter((l) => l.trim()).map((l, i) => ({ i, l: l.slice(0, 900), n: termos(l).filter((p) => ps.includes(p)).length })); let n = 0;
      const ficam = [...linhas].sort((x, y) => y.n - x.n || x.i - y.i).filter((x) => (n += x.l.length) <= cada).sort((x, y) => x.i - y.i);
      return `## ${a.f.replace('.md', '')}\n${ficam.map((x) => x.l).join('\n')}`;
    }).join('\n\n').replace(/ <!-- .*? -->/g, '');
  } catch { return ''; }
}
// o que o mascote já fica sabendo ao abrir o papo
export function oQueSei(indice = 9000, notas = 3000, porLinha = 0) { // porLinha: resumo mais curto, para o modelo pequeno ler rápido
  const dir = pastaMemoria(); if (!dir) return '';
  try {
    const n = ler(path.join(dir, NOME)).split('\n').filter((l) => l.startsWith('- (')).map((l) => l.replace(/ — disse: ".*$| <!-- .*$/, '')).join('\n').slice(-notas);
    return [indice ? ler(path.join(dir, INDICE)).split('\n').map((l) => (porLinha ? l.replace(/\]\([^)]*\)/, ']').slice(0, porLinha) : l)).join('\n').slice(0, indice).trim() : '', n && 'Anotado por voz:\n' + n].filter(Boolean).join('\n\n');
  } catch { return ''; }
}
