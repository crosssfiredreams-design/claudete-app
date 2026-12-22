// Vigia da Claudete: roda o server.mjs e o reinicia quando algum .mjs muda —
// mas só DEPOIS que nenhuma conversa estiver rodando (assim a resposta não é cortada no meio).
// Se o arquivo novo tiver erro de sintaxe, não reinicia: mantém o servidor antigo e avisa no log.
import { fileURLToPath } from 'node:url';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { WIN, encerrar } from './sistema.mjs';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const URL_BASE = `http://127.0.0.1:${process.env.PORT || 4545}`;
const PENDENTE = path.join(DIR, 'data', 'atualizacao-pendente.json'); // existe logo depois de uma atualização
const hora = () => new Date().toLocaleTimeString('pt-BR');
const log = (m) => console.log(`[vigia ${hora()}] ${m}`);
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

async function ocupado() {
  try {
    const r = await fetch(URL_BASE + '/api/conversas', { signal: AbortSignal.timeout(3000) });
    const j = await r.json();
    const lista = Array.isArray(j) ? j : j.conversas || [];
    return lista.some((c) => c?.rodando);
  } catch { return false; } // servidor fora do ar = nada rodando
}
async function no_ar() {
  try { await fetch(URL_BASE + '/api/vivo', { signal: AbortSignal.timeout(1500) }); return true; } catch { return false; }
}
async function esperarLivre(motivo) {
  let avisou = false;
  while (await ocupado()) {
    if (!avisou) { log(`${motivo}: esperando a conversa em andamento terminar…`); avisou = true; }
    await espera(1500);
  }
}

let filho = null, parando = false, reiniciando = false, falhasSeguidas = 0;
function iniciar() {
  filho = spawn(process.execPath, ['server.mjs'], { cwd: DIR, stdio: 'inherit', windowsHide: true, env: { ...process.env, CLAUDETE_VIGIA: '1' } });
  const inicio = Date.now();
  filho.on('exit', async (cod, sinal) => {
    filho = null;
    if (parando || reiniciando) return;
    // 🔄 saída limpa logo depois de clicar em "Atualizar"/"Voltar" → religa já com o código novo
    if (cod === 0 && !sinal) { log('religando com a versão nova'); return iniciar(); }
    // 🔄 caiu nos primeiros 30 s depois de uma atualização → a versão nova não liga: volta sozinho pra anterior
    if (fs.existsSync(PENDENTE) && Date.now() - inicio < 30000) {
      try {
        const { desfazerSozinho } = await import(`./atualizar.mjs?t=${Date.now()}`);
        const d = desfazerSozinho(`servidor caiu (${sinal || 'código ' + cod})`);
        log(d?.erro ? `❌ não consegui voltar sozinho: ${d.erro}` : `↩️ a versão ${d?.versaoRuim} não ligou — voltei sozinho para a ${d?.voltouPara}`);
      } catch (e) { log('❌ erro ao desfazer a atualização: ' + e.message); }
      return iniciar();
    }
    falhasSeguidas = Date.now() - inicio < 5000 ? falhasSeguidas + 1 : 0;
    const atraso = Math.min(30000, 1000 * 2 ** falhasSeguidas);
    log(`servidor caiu (${sinal || 'código ' + cod}); volto em ${atraso / 1000}s`);
    setTimeout(() => !filho && !parando && iniciar(), atraso);
  });
}
async function parar() {
  if (!filho) return;
  const f = filho;
  await new Promise((r) => { f.once('exit', r); encerrar(f, 'SIGTERM'); setTimeout(() => f.kill('SIGKILL'), 4000); });
}

// ---- reinício quando um .mjs muda
const mudados = new Set();
let timer = null;
fs.watch(DIR, (ev, nome) => {
  if (!nome || !nome.endsWith('.mjs') || nome === 'vigia.mjs') return;
  mudados.add(nome);
  clearTimeout(timer); timer = setTimeout(reiniciar, 600);
});
async function reiniciar() {
  if (reiniciando) { timer = setTimeout(reiniciar, 1000); return; }
  const arquivos = [...mudados]; mudados.clear();
  for (const a of arquivos) {
    if (!fs.existsSync(path.join(DIR, a))) continue;
    try { execFileSync(process.execPath, ['--check', a], { cwd: DIR, stdio: 'pipe', windowsHide: true }); }
    catch (e) { log(`❌ ${a} tem erro — não reiniciei, o servidor antigo continua:\n${e.stderr}`); return; }
  }
  reiniciando = true;
  await esperarLivre(`${arquivos.join(', ')} mudou`);
  log(`reiniciando (${arquivos.join(', ')})`);
  await parar(); iniciar();
  reiniciando = false;
}

for (const s of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(s, async () => { parando = true; await parar(); process.exit(0); });

// ---- início: se já houver um servidor antigo (node --watch) no ar, assume o lugar dele sem cortar conversa
if (await no_ar()) {
  await esperarLivre('trocando o servidor antigo pelo vigia');
  if (!WIN) try { execFileSync('pkill', ['-f', 'node --watch server.mjs']); } catch {}
  for (let i = 0; i < 40 && (await no_ar()); i++) await espera(250);
}
log('iniciando o servidor');
iniciar();
