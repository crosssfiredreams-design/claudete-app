@echo off
rem MODELO para Windows. Troque: NOME_ZIP, PASTA_PROJ, COMP, PASTA_SAIDA, NOME_VIDEO. Fica ao lado do zip; dois cliques.
chcp 65001 >nul
setlocal
set "SRC=%~dp0"
set "ZIP=%SRC%NOME_ZIP.zip"
set "PROJ=%USERPROFILE%\PASTA_PROJ"
set "OUTDIR=%USERPROFILE%\Downloads\PASTA_SAIDA"
set "LOG=%SRC%render-NOME_ZIP.log"
echo == NOME_VIDEO: %DATE% %TIME% > "%LOG%"
if not exist "%PROJ%" mkdir "%PROJ%"
if exist "%PROJ%\src" rmdir /s /q "%PROJ%\src"
if exist "%PROJ%\public" rmdir /s /q "%PROJ%\public"
if exist "%PROJ%\audio" rmdir /s /q "%PROJ%\audio"
tar -xf "%ZIP%" -C "%PROJ%" || goto :erro
cd /d "%PROJ%"
where node >nul 2>&1
if errorlevel 1 (
  if not exist "%PROJ%\.node\node.exe" (
    echo Baixando Node portatil...
    curl -fsSL "https://nodejs.org/dist/v22.12.0/node-v22.12.0-win-x64.zip" -o "%TEMP%\node.zip" || goto :erro
    tar -xf "%TEMP%\node.zip" -C "%PROJ%" || goto :erro
    move "%PROJ%\node-v22.12.0-win-x64" "%PROJ%\.node" >nul
  )
  set "PATH=%PROJ%\.node;%PATH%"
)
call npm install --no-audit --no-fund >> "%LOG%" 2>&1 || goto :erro
set "TMP=%PROJ%\.tmp" & set "TEMP=%PROJ%\.tmp"
if not exist "%PROJ%\.tmp" mkdir "%PROJ%\.tmp"
if not exist out mkdir out
set "BX="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set BX=--browser-executable="%ProgramFiles%\Google\Chrome\Application\chrome.exe"
rem --gl=angle usa a placa de video (Direct3D) no Windows
call npx remotion render src/index.ts COMP out/video_mudo.mp4 --codec h264 --crf 16 --scale 1.3333333333333333 --gl=angle %BX% || goto :erro
if not exist "%OUTDIR%" mkdir "%OUTDIR%"
call npx remotion ffmpeg -y -i out/video_mudo.mp4 -i audio/mix.m4a -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -shortest "%OUTDIR%\NOME_VIDEO.mp4" || goto :erro
rmdir /s /q "%PROJ%\.tmp"
echo == PRONTO: %OUTDIR%\NOME_VIDEO.mp4 >> "%LOG%"
echo PRONTO: %OUTDIR%\NOME_VIDEO.mp4
explorer /select,"%OUTDIR%\NOME_VIDEO.mp4"
pause
exit /b 0
:erro
echo DEU ERRO - veja o log: %LOG%
echo == ERRO >> "%LOG%"
pause
exit /b 1
