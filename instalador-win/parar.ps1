# fecha a Claudete que estiver aberta (o instalador chama antes de trocar os arquivos)
Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -like '*vigia.mjs*' } | ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null }
Start-Sleep 1
