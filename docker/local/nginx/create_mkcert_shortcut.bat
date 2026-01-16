@echo off
REM --- Create shortcut to run the PowerShell script in the same folder ---

REM Get current folder
set "FOLDER=%~dp0"
set "SCRIPT=%FOLDER%mkcert_commands.ps1"
set "SHORTCUT=%FOLDER%mkcert_shortcut.lnk"

REM Create the shortcut using PowerShell
powershell -Command ^
  "$WshShell = New-Object -ComObject WScript.Shell; " ^
  "$Shortcut = $WshShell.CreateShortcut('%SHORTCUT%'); " ^
  "$Shortcut.TargetPath = 'powershell.exe'; " ^
  "$Shortcut.Arguments = '-ExecutionPolicy Bypass -File \"%SCRIPT%\"'; " ^
  "$Shortcut.WorkingDirectory = '%FOLDER%'; " ^
  "$Shortcut.IconLocation = 'powershell.exe'; " ^
  "$Shortcut.Save()"

echo Shortcut created: %SHORTCUT%
pause