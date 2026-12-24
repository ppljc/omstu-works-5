@echo off
setlocal
set "KICAD_CONFIG_HOME=%~dp0compat_profile"
start "" "C:\Program Files\KiCad\10.0\bin\kicad.exe" "%~dp0A4_Amplifier.kicad_pro"
endlocal
