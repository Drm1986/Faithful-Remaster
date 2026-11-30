@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0Faithful Remaster.exe" (
  start "Faithful Remaster" "%~dp0Faithful Remaster.exe"
  exit /b 0
)
set "FR_RUNTIME=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%FR_RUNTIME%" (
  "%FR_RUNTIME%" "%~dp0faithful_remaster.py"
) else (
  py -3 "%~dp0faithful_remaster.py"
)
if errorlevel 1 pause
