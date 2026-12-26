// 🖥️ Tudo o que é diferente entre Mac e Windows fica AQUI. O resto da Claudete chama estas funções e não precisa saber
// em qual computador está. Regra do projeto: nada novo pode chamar osascript, security, open, /tmp, pkill… direto.
import { spawn, execFile, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export const WIN = process.platform === 'win32';
export const MAC = process.platform === 'darwin';
export const TEMP = os.tmpdir();
export const COFRE = MAC ? 'Keychain' : 'cofre do Windows';

// pasta de configuração (chaves, endereço da pasta…): fora do programa, só deste usuário
export const CONFIG_DIR = process.env.CLAUDETE_CONFIG_DIR ? process.env.CLAUDETE_CONFIG_DIR // só nos testes
  : MAC ? path.join(os.homedir(), 'Library/Application Support/Claudete')
  : WIN ? path.join(process.env.APPDATA || path.join(os.homedir(), 'AppData', 'Roaming'), 'Claudete')
  : path.join(os.homedir(), '.config/claudete');

// ---------- PowerShell (só Windows) ----------
const POWERSHELL = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'WindowsPowerShell', 'v1.0', 'powershell.exe');
const argsPS = (script) => ['-NoProfile', '-NonInteractive', '-STA', '-ExecutionPolicy', 'Bypass', '-EncodedCommand',
  // UTF-8 na saída: sem isso os acentos dos caminhos chegam trocados
  Buffer.from("$ProgressPreference='SilentlyContinue'; $ErrorActionPreference='Stop'; [Console]::OutputEncoding=New-Object Text.UTF8Encoding $false; " + script, 'utf16le').toString('base64')];
function ambientePS(extra) {
  const env = { ...process.env, ...extra };
  for (const k of Object.keys(env)) if (k.toLowerCase() === 'psmodulepath') delete env[k]; // herdado do PowerShell 7 atrapalha o 5.1
  return env;
}
const limpar = (s) => String(s || '').replace(/^\uFEFF/, '').trim();
// valores (caminhos, textos) vão por `env`, nunca colados no script: assim aspas e espaços não quebram nada
export const powershell = (script, { env = {}, timeout = 60000 } = {}) => new Promise((ok, falha) =>
  execFile(POWERSHELL, argsPS(script), { env: ambientePS(env), timeout, windowsHide: true, maxBuffer: 8e6 },
    (e, out, err) => (e ? falha(new Error(limpar(err).slice(0, 300) || e.message)) : ok(limpar(out)))));
const powershellJa = (script, { env = {}, entrada = '', timeout = 20000 } = {}) =>
  limpar(execFileSync(POWERSHELL, argsPS(script), { env: ambientePS(env), input: entrada, timeout, windowsHide: true, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] }));
export const powershellVivo = (script, { env = {} } = {}) => spawn(POWERSHELL, argsPS(script), { env: ambientePS(env), windowsHide: true });

// ---------- achar o Claude Code ----------
// No Windows ele pode ser claude.exe (instalador oficial) ou claude.cmd (npm); o Node não consegue rodar .cmd direto,
// então achamos o programa de verdade por trás dele. Devolve [programa, argumentos que vêm antes].
let achado = null;
function porTrasDoCmd(dir) {
  const base = path.join(dir, 'node_modules', '@anthropic-ai', 'claude-code');
  const exe = path.join(base, 'bin', 'claude.exe'), js = path.join(base, 'cli.js');
  return fs.existsSync(exe) ? [exe, []] : fs.existsSync(js) ? [process.execPath, [js]] : null;
}
export function comandoClaude(bin = process.env.CLAUDE_BIN || 'claude') {
  if (!WIN) return [bin, []];
  if (/\.(cmd|bat|ps1)$/i.test(bin)) return porTrasDoCmd(path.dirname(bin)) || [bin, []];
  if (bin !== 'claude') return [bin, []];
  if (achado && fs.existsSync(achado[1][0] || achado[0])) return achado;
  const pastas = [...(process.env.PATH || '').split(';').map((d) => d.replace(/"/g, '').trim()), path.join(os.homedir(), '.local', 'bin'),
    path.join(process.env.APPDATA || '', 'npm')].filter(Boolean);
  for (const d of pastas) {
    const exe = path.join(d, 'claude.exe');
    if (fs.existsSync(exe)) return (achado = [exe, []]);
    if (fs.existsSync(path.join(d, 'claude.cmd'))) { const r = porTrasDoCmd(d); if (r) return (achado = r); }
  }
  return ['claude.exe', []]; // não achou: o erro "não encontrado" aparece normalmente
}
// ambiente limpo para o Claude Code: sem restos de outra sessão e sem as chaves que cobram por uso (vale o login da assinatura)
export function ambienteClaude(token) {
  const env = { ...process.env };
  for (const k of Object.keys(env)) if (k === 'CLAUDECODE' || (k.startsWith('CLAUDE_CODE_') && k !== 'CLAUDE_CODE_GIT_BASH_PATH')) delete env[k];
  delete env.ANTHROPIC_API_KEY; delete env.ANTHROPIC_AUTH_TOKEN;
  if (token) env.CLAUDE_CODE_OAUTH_TOKEN = token;
  return env;
}
export function rodarClaude(args, opcoes = {}, bin) { // = spawn
  const [prog, antes] = comandoClaude(bin);
  return spawn(prog, [...antes, ...args], { windowsHide: true, ...opcoes });
}
export function executarClaude(args, opcoes, cb, bin) { // = execFile
  const [prog, antes] = comandoClaude(bin);
  return execFile(prog, [...antes, ...args], { windowsHide: true, ...opcoes }, cb);
}

// parar um programa E tudo o que ele abriu (no Windows, parar só o pai deixa os filhos rodando escondidos)
export function encerrar(proc, sinal) {
  if (!proc) return;
  if (WIN && proc.pid && proc.exitCode === null) {
    try { execFileSync('taskkill', ['/PID', String(proc.pid), '/T', '/F'], { stdio: 'ignore', windowsHide: true, timeout: 8000 }); proc.killed = true; return; } catch {}
  }
  proc.kill(sinal);
}

// linha de comando de um programa aberto ('' se já fechou): serve para ter certeza de quem é antes de encerrar
export const linhaDoPrograma = (pid) => (WIN
  ? powershell('$p=Get-CimInstance Win32_Process -Filter "ProcessId=$([int]$env:CLAUDETE_PID)"; if($p){[Console]::Write($p.CommandLine)}', { env: { CLAUDETE_PID: String(pid) }, timeout: 15000 }).catch(() => '')
  : new Promise((ok) => execFile('ps', ['-p', String(Number(pid)), '-o', 'command='], { timeout: 5000 }, (e, out) => ok(e ? '' : String(out)))));

// ---------- login do Claude Code ----------
// Mac: Keychain · Windows/Linux: arquivo ~/.claude/.credentials.json
export const credencialClaude = () => new Promise((ok) => {
  const ler = (t) => { try { return JSON.parse(t).claudeAiOauth || null; } catch { return null; } };
  const doArquivo = () => { try { return ler(fs.readFileSync(path.join(process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), '.claude'), '.credentials.json'), 'utf8')); } catch { return null; } };
  if (!MAC) return ok(doArquivo());
  execFile('security', ['find-generic-password', '-s', 'Claude Code-credentials', '-w'], { timeout: 10000 }, (e, out) => ok(e ? null : ler(out)));
});

// ---------- cofre do token reserva ----------
// Mac: Keychain · Windows: arquivo trancado com a proteção do próprio Windows (DPAPI): só este usuário, neste PC, consegue abrir
const ITEM = ['-a', 'claudete', '-s', 'claudete-windows-claude-token'];
const ARQ_TOKEN = path.join(CONFIG_DIR, 'token-reserva.dpapi');
let tokenLido; // no Windows cada leitura abre o PowerShell (~0,5 s): guarda na memória
export function lerToken() {
  if (MAC) return execFileSync('security', ['find-generic-password', ...ITEM, '-w'], { encoding: 'utf8', timeout: 5000 }).trim();
  if (!WIN) return '';
  if (tokenLido === undefined) {
    if (!fs.existsSync(ARQ_TOKEN)) return '';
    tokenLido = powershellJa("Add-Type -AssemblyName System.Security; $b=[Convert]::FromBase64String([IO.File]::ReadAllText($env:CLAUDETE_ARQ)); [Console]::Write([Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect($b,$null,'CurrentUser')))", { env: { CLAUDETE_ARQ: ARQ_TOKEN } });
  }
  return tokenLido;
}
export function guardarToken(token) {
  if (MAC) { execFileSync('security', ['add-generic-password', '-U', ...ITEM, '-w', token], { timeout: 10000, stdio: 'pipe' }); return; }
  if (!WIN) throw new Error('cofre disponível só no Mac e no Windows');
  fs.mkdirSync(CONFIG_DIR, { recursive: true });
  powershellJa("Add-Type -AssemblyName System.Security; $t=[Console]::In.ReadToEnd().Trim(); $b=[Security.Cryptography.ProtectedData]::Protect([Text.Encoding]::UTF8.GetBytes($t),$null,'CurrentUser'); [IO.File]::WriteAllText($env:CLAUDETE_ARQ,[Convert]::ToBase64String($b))", { env: { CLAUDETE_ARQ: ARQ_TOKEN }, entrada: token });
  tokenLido = token;
}

// ---------- abrir coisas na tela ----------
export function abrirPasta(pasta) { // no Finder / Explorador de Arquivos
  const p = spawn(MAC ? 'open' : WIN ? 'explorer.exe' : 'xdg-open', [pasta], { detached: true, stdio: 'ignore' });
  p.on('error', () => {}); p.unref?.();
}
export function abrirLink(url) {
  if (!/^https?:\/\//.test(url)) throw new Error('link inválido');
  const calado = (p) => { p.on('error', () => {}); p.unref?.(); };
  if (MAC) return calado(execFile('open', ['-a', 'Safari', url], (e) => { if (e) calado(execFile('open', [url], () => {})); }));
  if (!WIN) return calado(execFile('xdg-open', [url], () => {}));
  // Edge primeiro: já vem no Windows e tem ditado por voz e vozes naturais em português
  const edge = [process.env['ProgramFiles(x86)'], process.env.ProgramFiles].filter(Boolean).map((d) => path.join(d, 'Microsoft', 'Edge', 'Application', 'msedge.exe')).find((f) => fs.existsSync(f));
  const propria = /^http:\/\/(localhost|127\.0\.0\.1):/.test(url); // a Claudete abre em janela própria, sem abas nem endereço
  calado(edge ? spawn(edge, [propria ? '--app=' + url : url], { detached: true, stdio: 'ignore' }) : spawn('rundll32', ['url.dll,FileProtocolHandler', url], { detached: true, stdio: 'ignore' }));
}

// abre um Terminal de verdade mostrando `avisos` e rodando o Claude com `args` (sem as chaves de cobrança por uso)
export function abrirTerminalClaude(avisos, args = []) {
  if (WIN) {
    const [prog, antes] = comandoClaude();
    const arq = path.join(TEMP, `claudete-login-${args[0] || 'normal'}.cmd`);
    const linhas = ['@echo off', 'chcp 65001 >nul', 'title Claudete - login do Claude', 'set "ANTHROPIC_API_KEY="', 'set "ANTHROPIC_AUTH_TOKEN="', 'set "CLAUDE_CODE_OAUTH_TOKEN="', 'cls', 'echo.',
      ...avisos.map((a) => 'echo   ' + a.replace(/%/g, '%%').replace(/[&|<>^()]/g, '^$&')), 'echo.', `cd /d "%USERPROFILE%"`, [prog, ...antes, ...args].map((x) => `"${x}"`).join(' ')];
    fs.writeFileSync(arq, linhas.join('\r\n') + '\r\n');
    return new Promise((ok, falha) => {
      const p = spawn('cmd.exe', ['/d', '/s', '/c', `"start "Claudete" cmd /k "${arq}""`], { windowsVerbatimArguments: true, windowsHide: true, stdio: 'ignore' });
      p.on('error', falha); p.on('close', (c) => (c ? falha(new Error('código ' + c)) : ok()));
    });
  }
  const aspas = (t) => `"${t.replace(/["\\$`]/g, '\\$&')}"`;
  const comando = ['export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"', 'clear', 'echo', ...avisos.map((a) => 'echo ' + aspas('  👉 ' + a)), 'echo', ['env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN claude', ...args].join(' ')].join('; ');
  const script = `tell application "Terminal"\nactivate\ndo script ${JSON.stringify(comando)}\nend tell`;
  return new Promise((ok, falha) => execFile('osascript', ['-e', script], { timeout: 15000 }, (e) => (e ? falha(e) : ok())));
}

// ---------- lixeira (dá pra recuperar) ----------
export async function mandarPraLixeira(pasta) {
  if (WIN) {
    await powershell("Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($env:CLAUDETE_ALVO,'OnlyErrorDialogs','SendToRecycleBin')", { env: { CLAUDETE_ALVO: pasta } });
    return 'Lixeira do Windows';
  }
  let destino = path.join(os.homedir(), '.Trash', path.basename(pasta));
  if (fs.existsSync(destino)) destino += ' ' + new Date().toISOString().replace(/[:.]/g, '-');
  fs.renameSync(pasta, destino);
  return destino;
}

// ---------- imagens ----------
// qualquer imagem → JPEG (HEIC/WebP dependem do que o sistema sabe abrir)
export async function paraJpeg(origem, destino) {
  if (MAC) return new Promise((ok, falha) => execFile('sips', ['-s', 'format', 'jpeg', origem, '--out', destino], { timeout: 30000 }, (e, o, err) => (e ? falha(new Error(String(err || e.message))) : ok())));
  if (!WIN) throw new Error('conversão de imagem indisponível neste sistema');
  await powershell("Add-Type -AssemblyName PresentationCore,WindowsBase; $e=[IO.File]::OpenRead($env:CLAUDETE_DE); $d=[Windows.Media.Imaging.BitmapDecoder]::Create($e,'None','OnLoad'); $j=New-Object Windows.Media.Imaging.JpegBitmapEncoder; $j.QualityLevel=92; $j.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($d.Frames[0])); $s=[IO.File]::Create($env:CLAUDETE_PARA); $j.Save($s); $s.Close(); $e.Close()", { env: { CLAUDETE_DE: origem, CLAUDETE_PARA: destino } });
}
// lê o texto de uma imagem com o leitor que já vem no Windows 10/11
export const lerTextoWindows = (imagem) => powershell(`Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]; $null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]; $null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]; $null=[Windows.Globalization.Language,Windows.Foundation,ContentType=WindowsRuntime]
$m=([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation\`1' })[0]
function Esperar($op,$tipo){ $t=$m.MakeGenericMethod($tipo).Invoke($null,@($op)); $t.Wait(); $t.Result }
$a=Esperar ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:CLAUDETE_IMG)) ([Windows.Storage.StorageFile])
$s=Esperar ($a.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$d=Esperar ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
$b=Esperar ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$l=New-Object Windows.Globalization.Language 'pt-BR'
$o=if([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($l)){[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($l)}else{[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()}
$r=Esperar ($o.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
[Console]::Write(($r.Lines | ForEach-Object { $_.Text }) -join [Environment]::NewLine)`, { env: { CLAUDETE_IMG: imagem } });

// ---------- .zip ----------
// o "tar" que já vem no Mac e no Windows 10/11 também faz .zip; o do Git (que às vezes vem antes no PATH) não faz
export const TAR = WIN ? path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'tar.exe') : MAC ? '/usr/bin/tar' : 'bsdtar';
export const ziparPasta = (pasta, pular = []) => spawn(TAR, ['--format=zip', '-cLf', '-', ...pular.flatMap((p) => ['--exclude', p]), path.basename(pasta)], { cwd: path.dirname(pasta), windowsHide: true });

// ---------- conectores ----------
// no Windows o npx é um .cmd: o Claude Code só consegue ligar por meio do "cmd /c"
export const cfgConector = (c) => (WIN && c.command === 'npx' ? { ...c, command: 'cmd', args: ['/c', 'npx', ...(c.args || [])] } : c);

// frase de ajuda pra ligar o Ollama
export const LIGAR_OLLAMA = WIN ? 'Abra o Ollama pelo menu Iniciar, ou baixe as ferramentas em ⚙️ Configurações → Sem internet.' : 'Abra o programa Ollama, ou baixe as ferramentas em ⚙️ Configurações → Sem internet.';

// ---------- 📱 Tailscale: a ligação particular entre o computador e o celular (usado pelo celular.mjs) ----------
const LUGARES_TS = MAC ? ['/Applications/Tailscale.app/Contents/MacOS/Tailscale', '/usr/local/bin/tailscale', '/opt/homebrew/bin/tailscale']
  : WIN ? [path.join(process.env.ProgramFiles || 'C:\\Program Files', 'Tailscale', 'tailscale.exe')] : ['/usr/bin/tailscale'];
export const programaTailscale = () => (process.env.TAILSCALE_BIN ? process.env.TAILSCALE_BIN : LUGARES_TS.find((f) => fs.existsSync(f)) || null); // variável só nos testes
export const rodarTailscale = (args, opcoes = {}) => spawn(programaTailscale(), args, { windowsHide: true, ...opcoes, env: { ...process.env, TAILSCALE_BE_CLI: '1' } }); // no Mac, sem isto ele abre a janela em vez de obedecer
export function abrirTailscale() {
  if (process.env.TAILSCALE_BIN) return;
  const p = MAC ? spawn('open', ['-a', 'Tailscale'], { stdio: 'ignore' }) : WIN ? spawn(path.join(path.dirname(programaTailscale()), 'tailscale-ipn.exe'), [], { detached: true, stdio: 'ignore' }) : null;
  p?.on('error', () => {}); p?.unref?.();
}
export const SITE_TAILSCALE = 'https://tailscale.com/download';
// baixa do site oficial, confere a assinatura do fabricante e abre o instalador (quem clica e autoriza é a pessoa)
export async function instalarTailscale() {
  if (!MAC && !WIN) throw new Error('instale pelo site do Tailscale');
  const r = await fetch('https://pkgs.tailscale.com/stable/' + (MAC ? 'Tailscale-latest-macos.pkg' : 'tailscale-setup-latest.exe'), { signal: AbortSignal.timeout(300000) });
  if (!r.ok) throw new Error('o site do Tailscale não respondeu (' + r.status + ')');
  const arq = path.join(fs.mkdtempSync(path.join(TEMP, 'claudete-tailscale-')), MAC ? 'Tailscale.pkg' : 'tailscale-setup.exe');
  fs.writeFileSync(arq, Buffer.from(await r.arrayBuffer()));
  if (MAC) {
    const quem = await new Promise((ok) => execFile('pkgutil', ['--check-signature', arq], { timeout: 30000 }, (e, out) => ok(e ? '' : String(out))));
    if (!quem.includes('W5364U7YZB')) { fs.rmSync(path.dirname(arq), { recursive: true, force: true }); throw new Error('não reconheci a assinatura do instalador'); }
    const p = spawn('open', [arq], { stdio: 'ignore' }); p.on('error', () => {});
  } else {
    const quem = await powershell("$a=Get-AuthenticodeSignature -LiteralPath $env:CLAUDETE_ARQ; [Console]::Write($a.Status.ToString()+'|'+$a.SignerCertificate.Subject)", { env: { CLAUDETE_ARQ: arq } });
    if (!/^Valid\|.*Tailscale/i.test(quem)) { fs.rmSync(path.dirname(arq), { recursive: true, force: true }); throw new Error('não reconheci a assinatura do instalador'); }
    await powershell('Start-Process -FilePath $env:CLAUDETE_ARQ', { env: { CLAUDETE_ARQ: arq } });
  }
  return path.dirname(arq); // o celular.mjs apaga quando o Tailscale estiver instalado
}
// não deixa o computador dormir enquanto estiver NA TOMADA; para sozinho se a Claudete fechar. A tela pode apagar normalmente.
export function manterAcordado() {
  const p = MAC ? spawn('caffeinate', ['-s', '-w', String(process.pid)], { stdio: 'ignore' }) : WIN ? powershellVivo(`Add-Type -AssemblyName System.Windows.Forms
Add-Type -Namespace Claudete -Name Energia -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
while (Get-Process -Id ([int]$env:CLAUDETE_PID) -ErrorAction SilentlyContinue) {
  $f = if ([System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Online') { [uint32]2147483649 } else { [uint32]2147483648 }
  [void][Claudete.Energia]::SetThreadExecutionState($f); Start-Sleep -Seconds 30
}`, { env: { CLAUDETE_PID: String(process.pid) } }) : null;
  p?.on('error', () => {}); p?.unref?.();
  return p;
}
