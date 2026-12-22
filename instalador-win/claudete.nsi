; Instalador da Claudete para Windows. Quem monta é ferramentas/montar-instalador.mjs (passa CARGA, GIT, SAIDA e, na versão pessoal, CHAVES).
; Instala só para o usuário atual, sem pedir senha de administrador.
Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
!include "LogicLib.nsh"
Name "Claudete"
OutFile "${SAIDA}"
InstallDir "$LOCALAPPDATA\Programs\Claudete"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 32
BrandingText "Claudete"
ShowInstDetails show
!define REG "Software\Microsoft\Windows\CurrentVersion\Uninstall\Claudete"
; o instalador é 32 bits: Sysnative leva ao PowerShell de 64 bits, que o Claude Code exige
!define PS '"$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass'

!define MUI_ICON "claudete.ico"
!define MUI_UNICON "claudete.ico"
!define MUI_WELCOMEPAGE_TITLE "Instalar a Claudete"
!define MUI_WELCOMEPAGE_TEXT "Clique em Próximo para instalar.$\r$\n$\r$\nDeixe a internet ligada: no final, o instalador baixa o Claude Code do site oficial. Leva alguns minutos.$\r$\n$\r$\nSe a Claudete estiver aberta, ela será fechada. Suas conversas e arquivos não são apagados."
!define MUI_FINISHPAGE_TITLE "A Claudete está instalada"
!define MUI_FINISHPAGE_TEXT "O atalho está na Área de Trabalho e no menu Iniciar."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Abrir a Claudete agora"
!define MUI_FINISHPAGE_RUN_FUNCTION Abrir
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Var ComSkills

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "A Claudete precisa de um Windows de 64 bits."
    Abort
  ${EndIf}
  InitPluginsDir
FunctionEnd

Function Abrir
  Exec '"$WINDIR\explorer.exe" "$DESKTOP\Claudete.lnk"'
FunctionEnd

Section "Claudete" S1
  SectionIn RO
  File "/oname=$PLUGINSDIR\parar.ps1" "parar.ps1"
  DetailPrint "Fechando a Claudete, se estiver aberta..."
  nsExec::Exec '${PS} -File "$PLUGINSDIR\parar.ps1"'
  Pop $0
  ; programa novo no lugar do antigo (conversas, chaves e arquivos ficam em outras pastas)
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\programas"
  SetOutPath "$INSTDIR"
  File /r "${CARGA}/*"
  DetailPrint "Abrindo o Git..."
  SetOutPath "$PLUGINSDIR"
  File "/oname=$PLUGINSDIR\git.exe" "${GIT}"
  ExecWait '"$PLUGINSDIR\git.exe" -y -o"$INSTDIR\programas\git"' $0
  DetailPrint "Git: $0"
!ifdef CHAVES
  SetOutPath "$APPDATA\Claudete"
  File "/oname=chaves-trancadas.json" "${CHAVES}"
!endif
  ; os atalhos quem cria é o instalar.ps1 (64 bits): daqui o Windows trocaria o PowerShell pelo de 32 bits
  SetOutPath "$INSTDIR"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  WriteRegStr HKCU "${REG}" "DisplayName" "Claudete"
  WriteRegStr HKCU "${REG}" "DisplayVersion" "${VERSAO}"
  WriteRegStr HKCU "${REG}" "Publisher" "Claudete"
  WriteRegStr HKCU "${REG}" "DisplayIcon" "$INSTDIR\app\instalador-win\claudete.ico"
  WriteRegStr HKCU "${REG}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegDWORD HKCU "${REG}" "NoModify" 1
  WriteRegDWORD HKCU "${REG}" "NoRepair" 1
SectionEnd

Section "Programas das skills de vídeo (Python, FFmpeg, yt-dlp)" S2
  StrCpy $ComSkills "-skills"
SectionEnd

Section "-Terminar"
  DetailPrint "Baixando o que falta. Acompanhe na janela que abriu..."
  ExecWait '${PS} -File "$INSTDIR\app\instalador-win\instalar.ps1" $ComSkills' $0
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${S1} "O programa e tudo o que ele precisa para abrir."
  !insertmacro MUI_DESCRIPTION_TEXT ${S2} "Baixados da internet. Só servem para as skills que fazem e analisam vídeos."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

Section "Uninstall"
  InitPluginsDir
  File "/oname=$PLUGINSDIR\parar.ps1" "parar.ps1"
  nsExec::Exec '${PS} -File "$PLUGINSDIR\parar.ps1"'
  Pop $0
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\programas"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Claudete.lnk"
  Delete "$SMPROGRAMS\Claudete.lnk"
  DeleteRegKey HKCU "${REG}"
  MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "Apagar também as chaves e o login guardados neste computador?$\r$\n$\r$\nSuas conversas e arquivos não são apagados." /SD IDNO IDNO fica
  RMDir /r "$APPDATA\Claudete"
  fica:
SectionEnd
