@echo off
setlocal
set "APPDATA=%~dp0compat_appdata"
set "KICAD_CONFIG_HOME=%~dp0compat_appdata\kicad\10.0"
"C:\Program Files\KiCad\10.0\bin\eeschema.exe" "%~dp0A4_Amplifier.kicad_sch"
endlocal
