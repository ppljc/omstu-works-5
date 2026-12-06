@echo off
REM Двойной клик: запускает start.ps1 без ограничений ExecutionPolicy только для этого процесса.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
if errorlevel 1 pause
