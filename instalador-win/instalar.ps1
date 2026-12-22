# Última parte da instalação no Windows: baixa o Claude Code do site oficial e, se a pessoa quis, os programas das skills de vídeo.
# Quem chama é o instalador (claudete.nsi). O que acontecer fica em %APPDATA%\Claudete\instalacao.log.
# (este arquivo precisa ficar em UTF-8 com BOM, senão o PowerShell do Windows troca os acentos)
param([switch]$skills)
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch {}
$Host.UI.RawUI.WindowTitle = 'Instalando a Claudete'
$cfg = Join-Path $env:APPDATA 'Claudete'; New-Item -ItemType Directory -Force -Path $cfg | Out-Null
try { Start-Transcript -Path (Join-Path $cfg 'instalacao.log') -Force | Out-Null } catch {}
$ps = "$PSHOME\powershell.exe"
$prog = Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'programas'
$problemas = @()
function Atualizar-Path { $env:Path = @("$prog\node", "$prog\git\cmd", "$env:USERPROFILE\.local\bin", [Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User')) -join ';' }
function Tem($nome) { Atualizar-Path; [bool](Get-Command $nome -ErrorAction SilentlyContinue) }
Atualizar-Path
Write-Host "`n  Preparando a Claudete. Pode deixar esta janela aberta: ela fecha sozinha.`n"
Write-Host "  Windows: $([Environment]::OSVersion.Version)  PowerShell: $($PSVersionTable.PSVersion)"
Write-Host "  Node: $(try { & "$prog\node\node.exe" --version } catch { 'ERRO ' + $_ })  Git: $(try { & "$prog\git\cmd\git.exe" --version } catch { 'ERRO ' + $_ })"

# atalhos na Área de Trabalho e no menu Iniciar
$app = Split-Path $PSScriptRoot -Parent
foreach ($onde in 'Desktop', 'Programs') {
  try {
    $a = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath($onde)) 'Claudete.lnk'))
    $a.TargetPath = $ps; $a.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$app\iniciar.ps1`""
    $a.WorkingDirectory = $app; $a.WindowStyle = 7; $a.IconLocation = "$PSScriptRoot\claudete.ico"; $a.Save()
  } catch { $problemas += "O atalho não foi criado ($onde): $_" }
}

Write-Host "`n  [1/2] Claude Code"
if (Tem 'claude') { Write-Host '  já estava instalado' } else {
  foreach ($vez in 1..3) {
    Write-Host '  baixando do site oficial (uns 250 MB)...'
    & $ps -NoProfile -ExecutionPolicy Bypass -Command 'irm https://claude.ai/install.ps1 | iex' 2>&1 | ForEach-Object { Write-Host "  $_" }
    if (Tem 'claude') { break }
    Start-Sleep 5
  }
  if (-not (Tem 'claude')) { $problemas += 'O Claude Code não foi instalado (precisa de internet).' }
}

Write-Host "`n  [2/2] Programas das skills de vídeo"
if (-not $skills) { Write-Host '  você escolheu não instalar' }
elseif (-not (Get-Command winget -ErrorAction SilentlyContinue)) { $problemas += 'O Windows não tem o winget: Python, FFmpeg e yt-dlp ficaram de fora.' }
else {
  # "python" sem estar instalado é um atalho da loja da Microsoft: por isso confere se ele responde de verdade
  function Python-Ok { Atualizar-Path; try { $v = & python --version 2>&1; return ("$v" -match '^Python 3') } catch { return $false } }
  $lista = @(@('Python.Python.3.13', { Python-Ok }), @('Gyan.FFmpeg', { Tem 'ffmpeg' }), @('yt-dlp.yt-dlp', { Tem 'yt-dlp' }))
  foreach ($p in $lista) {
    if (& $p[1]) { Write-Host "  $($p[0]): já estava instalado"; continue }
    Write-Host "  instalando $($p[0])..."
    & winget install --id $p[0] -e --silent --scope user --accept-package-agreements --accept-source-agreements --disable-interactivity 2>&1 | Out-Null
    if (-not (& $p[1])) { & winget install --id $p[0] -e --silent --accept-package-agreements --accept-source-agreements --disable-interactivity 2>&1 | Select-Object -Last 3 | ForEach-Object { Write-Host "  $_" } }
    if (-not (& $p[1])) { $problemas += "$($p[0]) não foi instalado." }
  }
  if (Python-Ok) {
    Write-Host '  instalando as bibliotecas de desenho...'
    & python -m pip install --user --disable-pip-version-check --only-binary ':all:' numpy opencv-python-headless pillow scipy moderngl pycairo 2>&1 | Select-Object -Last 3 | ForEach-Object { Write-Host "  $_" }
    if ($LASTEXITCODE) { $problemas += 'As bibliotecas de desenho do Python não foram instaladas.' }
  }
}

if ($problemas.Count) {
  Write-Host "`n  ATENÇÃO:"; $problemas | ForEach-Object { Write-Host "  - $_" }
  Add-Type -AssemblyName System.Windows.Forms
  [void][Windows.Forms.MessageBox]::Show("A Claudete foi instalada, mas faltou:`n`n- " + ($problemas -join "`n- ") + "`n`nDá para abrir mesmo assim. Em Configurações > Ajuda, copie o relatório e mande para o Claude.", 'Claudete')
} else { Write-Host "`n  Tudo pronto!" }
try { Stop-Transcript | Out-Null } catch {}
Start-Sleep 2
