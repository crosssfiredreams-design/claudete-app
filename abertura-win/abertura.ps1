# Abertura da Claudete por cima da área de trabalho (Windows): a MESMA animação do Mac.
# Janela do tamanho da tela, sem fundo, que não rouba o foco; toca os quadros + som e fecha sozinha no fim.
# Os quadros são gerados no Mac por ferramentas/empacotar-abertura.mjs. Usa só o que já vem no Windows.
# (este arquivo precisa ficar em UTF-8 com BOM, senão o PowerShell do Windows troca os acentos)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase
$info = [IO.File]::ReadAllText("$PSScriptRoot\quadros.json") | ConvertFrom-Json
$dados = [IO.File]::ReadAllBytes("$PSScriptRoot\quadros.bin")
$inicio = New-Object 'int[]' $info.tamanhos.Count
$soma = 0
for ($i = 0; $i -lt $inicio.Length; $i++) { $inicio[$i] = $soma; $soma += $info.tamanhos[$i] }

$L = [Windows.SystemParameters]::PrimaryScreenWidth
$A = [Windows.SystemParameters]::PrimaryScreenHeight
$janela = New-Object Windows.Window
$janela.WindowStyle = 'None'; $janela.ResizeMode = 'NoResize'
$janela.AllowsTransparency = $true; $janela.Background = [Windows.Media.Brushes]::Transparent
$janela.Topmost = $true; $janela.ShowInTaskbar = $false; $janela.ShowActivated = $false; $janela.IsHitTestVisible = $false
$janela.Left = 0; $janela.Top = 0; $janela.Width = $L; $janela.Height = $A
$tela = New-Object Windows.Controls.Canvas
$tela.ClipToBounds = $true
$janela.Content = $tela

# luz redonda atrás do mascote (medidas em "alturas de tela", iguais às da animação original)
function Nova-Luz($luz, $pontos) {
  $e = New-Object Windows.Shapes.Ellipse
  $e.Width = 2 * $luz.rx * $A; $e.Height = 2 * $luz.ry * $A
  $p = New-Object Windows.Media.RadialGradientBrush
  foreach ($q in $pontos) { $p.GradientStops.Add([Windows.Media.GradientStop]::new([Windows.Media.Color]::FromArgb($q[0], $q[1], $q[2], $q[3]), $q[4])) }
  $e.Fill = $p; $e.Opacity = 0
  [Windows.Controls.Canvas]::SetLeft($e, $luz.x * $L - $luz.rx * $A)
  [Windows.Controls.Canvas]::SetTop($e, $luz.y * $A - $luz.ry * $A)
  [void]$tela.Children.Add($e)
  $e
}
$halo = Nova-Luz $info.halo @(@(255, 10, 8, 6, 0), @(153, 10, 8, 6, 0.5), @(0, 10, 8, 6, 1))
$brilho = Nova-Luz $info.brilho @(@(89, 255, 140, 70, 0), @(0, 255, 140, 70, 1))

$foto = New-Object Windows.Controls.Image
$foto.Stretch = 'Fill'; $foto.Height = $A; $foto.Width = $A * $info.largura / $info.altura
[Windows.Controls.Canvas]::SetLeft($foto, ($L - $foto.Width) / 2)
[void]$tela.Children.Add($foto)

$som = $null
if (Test-Path "$PSScriptRoot\som.wav") { $som = New-Object Media.SoundPlayer "$PSScriptRoot\som.wav"; try { $som.Load() } catch { $som = $null } }

$script:ultimo = -1
$relogio = New-Object Diagnostics.Stopwatch
$tempo = [Windows.Threading.DispatcherTimer]::new([Windows.Threading.DispatcherPriority]::Render)
$tempo.Interval = [TimeSpan]::FromMilliseconds(15)
$tempo.Add_Tick({
  try {
    $t = $relogio.Elapsed.TotalSeconds
    if ($t -gt $info.duracao + 0.8) { $tempo.Stop(); $janela.Close(); return }
    # sempre o quadro da hora certa: se o computador for lento, pula quadros em vez de atrasar
    $n = [Math]::Min([int][Math]::Floor($t * $info.fps), $inicio.Length - 1)
    if ($n -eq $script:ultimo) { return }
    $script:ultimo = $n
    $b = New-Object Windows.Media.Imaging.BitmapImage
    $b.BeginInit()
    $b.CacheOption = 'OnLoad'
    $b.StreamSource = [IO.MemoryStream]::new($dados, $inicio[$n], $info.tamanhos[$n])
    $b.EndInit(); $b.Freeze()
    $foto.Source = $b
    $halo.Opacity = $info.halo.forca[$n]
    $brilho.Opacity = $info.brilho.forca[$n]
  } catch { $tempo.Stop(); $janela.Close() }
})
$janela.Add_ContentRendered({ if ($som) { $som.Play() }; $relogio.Start(); $tempo.Start() })
[void]$janela.ShowDialog()
