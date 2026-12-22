# Liga a Claudete no Windows (o iniciar.sh faz o mesmo no Mac). Quem chama é "Abrir Claudete.cmd".
#   iniciar.ps1             abre
#   iniciar.ps1 reiniciar   reinicia o servidor e abre
#   iniciar.ps1 atalho      cria o atalho "Claudete" na Área de Trabalho
# (este arquivo precisa ficar em UTF-8 com BOM, senão o PowerShell do Windows troca os acentos)
param([string]$acao = '')
$pasta = $PSScriptRoot
$endereco = 'http://localhost:4545'
$registro = Join-Path $pasta 'data\servidor.log'
New-Item -ItemType Directory -Force -Path (Join-Path $pasta 'data') | Out-Null
Add-Type -AssemblyName System.Windows.Forms
function Avisar($texto) { [void][Windows.Forms.MessageBox]::Show($texto, 'Claudete') }
function No-Ar { try { [void](Invoke-WebRequest "http://127.0.0.1:4545/api/vivo" -UseBasicParsing -TimeoutSec 3); $true } catch { $false } }

if ($acao -eq 'atalho') {
  $a = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Claudete.lnk'))
  $a.TargetPath = "$PSHOME\powershell.exe"
  $a.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$pasta\iniciar.ps1`""
  $a.WorkingDirectory = $pasta; $a.WindowStyle = 7
  if (Test-Path "$pasta\instalador-win\claudete.ico") { $a.IconLocation = "$pasta\instalador-win\claudete.ico" }
  $a.Save()
  Avisar 'Pronto! O atalho "Claudete" está na Área de Trabalho.'
  exit
}

# programas instalados há pouco só aparecem no PATH novo
$env:Path = @([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'), "$env:USERPROFILE\.local\bin", "$env:APPDATA\npm", $env:Path) -join ';'
# programas que vieram com o instalador (ficam ao lado do app e valem só para a Claudete)
$prog = Join-Path (Split-Path $pasta -Parent) 'programas'
if (Test-Path "$prog\node\node.exe") { $env:Path = "$prog\node;$env:Path" }
if (Test-Path "$prog\git\cmd\git.exe") { $env:Path = "$prog\git\cmd;$env:Path"; $env:CLAUDE_CODE_GIT_BASH_PATH = "$prog\git\bin\bash.exe" }
if (Test-Path "$prog\navegador") { $env:PLAYWRIGHT_BROWSERS_PATH = "$prog\navegador" }
$node = (Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1).Source
$falta = @()
if (-not $node) { $falta += '• Node.js: baixe em nodejs.org (botão LTS) e instale' }
if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { $falta += '• Git: baixe em git-scm.com e instale (pode deixar tudo como vem)' }
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { $falta += "• Claude Code: abra o PowerShell e rode:`n   irm https://claude.ai/install.ps1 | iex" }
if ($falta.Count) {
  Avisar ("Para a Claudete funcionar, falta instalar:`n`n" + ($falta -join "`n`n") + "`n`nDepois abra a Claudete de novo.")
  if (-not $node) { exit 1 }
}

if ($acao -eq 'reiniciar') {
  Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -like '*vigia.mjs*' } | ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null }
  Start-Sleep 1
}

# abertura: o mascote se monta com blocos por cima da área de trabalho (com som). Pra desligar: crie o arquivo data\sem-abertura
$abertura = $null
$tocar = Join-Path $pasta 'abertura-win\abertura.ps1'
if ((Test-Path $tocar) -and -not (Test-Path (Join-Path $pasta 'data\sem-abertura'))) {
  $abertura = Start-Process "$PSHOME\powershell.exe" -ArgumentList "-NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$tocar`"" -WindowStyle Hidden -PassThru
}

if (-not (No-Ar)) {
  $env:ABRIR = '0'
  Start-Process $node -ArgumentList 'vigia.mjs' -WorkingDirectory $pasta -WindowStyle Hidden -RedirectStandardOutput $registro -RedirectStandardError (Join-Path $pasta 'data\servidor-erros.log')
  for ($i = 0; $i -lt 80 -and -not (No-Ar); $i++) { Start-Sleep -Milliseconds 250 }
}

if ($abertura) { [void]$abertura.WaitForExit(20000) }   # deixa a animação terminar antes de abrir o navegador

if (No-Ar) {
  # Edge: já vem no Windows e tem ditado por voz e vozes naturais em português
  $edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
  # janela propria: sem abas e sem barra de endereco
  if ($edge) {
    Start-Process $edge "--app=$endereco"
    # na barra de tarefas: o mascote no lugar do ícone do Edge
    $barra = Join-Path $pasta 'instalador-win\icone-barra.ps1'
    if (Test-Path $barra) { Start-Process "$PSHOME\powershell.exe" -ArgumentList "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$barra`"" -WindowStyle Hidden }
  } else { Start-Process $endereco }
} else {
  Avisar "A Claudete não iniciou.`n`nVeja o registro em:`n$registro"
}
