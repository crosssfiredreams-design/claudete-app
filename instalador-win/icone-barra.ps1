# Faz a janela da Claudete aparecer na barra de tarefas com o mascote, também depois de fixada (sem isto, vira o ícone do Edge).
# Quem chama é o iniciar.ps1, escondido, logo depois de abrir a janela. Se der erro, só o ícone fica errado: a Claudete abre igual.
# (este arquivo precisa ficar em UTF-8 com BOM, senão o PowerShell do Windows troca os acentos)
$app = Split-Path $PSScriptRoot -Parent
$registro = Join-Path $app 'data\icone-barra.log'
try {
  # -IgnoreWarnings: sem isto o PowerShell trata simples avisos do compilador como erro
  Add-Type -Path (Join-Path $PSScriptRoot 'BarraClaudete.cs') -IgnoreWarnings -ErrorAction Stop
  $id = 'Claudete.App'
  $icone = "$PSScriptRoot\claudete.ico,0"
  $comando = "`"$PSHOME\powershell.exe`" -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$app\iniciar.ps1`""
  $erros = @()
  foreach ($onde in 'Desktop', 'Programs') {
    $atalho = Join-Path ([Environment]::GetFolderPath($onde)) 'Claudete.lnk'
    if (Test-Path $atalho) { try { [BarraClaudete]::MarcarAtalho($atalho, $id) } catch { $erros += "atalho ($onde): $_" } }
  }
  # espera a janela aparecer (até 30 s) e confere por mais 10 s, porque o Edge pode trocar o ícone enquanto carrega
  $vistas = 0; $ultimoErro = ''
  for ($i = 0; $i -lt 60 -and $vistas -lt 20; $i++) {
    try { if ([BarraClaudete]::MarcarJanelas('Claudete', $id, $comando, $icone) -gt 0) { $vistas++ } } catch { $ultimoErro = "$_" }
    Start-Sleep -Milliseconds 500
  }
  if ($ultimoErro) { $erros += "janela: $ultimoErro" }
  "$(Get-Date -Format s) janela marcada: $($vistas -gt 0) $($erros -join ' | ')" | Set-Content -Encoding UTF8 $registro
} catch { "$(Get-Date -Format s) erro: $_" | Set-Content -Encoding UTF8 $registro }
