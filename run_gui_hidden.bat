@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0Faithful Remaster.exe" (
  start "Faithful Remaster" "%~dp0Faithful Remaster.exe"
  exit /b 0
)
set "SCRIPT=%~dp0faithful_remaster.py"

where pyw >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" pyw -3 "%SCRIPT%"
  exit /b 0
)
where pythonw >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" pythonw "%SCRIPT%"
  exit /b 0
)
where py >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" py -3 "%SCRIPT%"
  exit /b 0
)
where python >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" python "%SCRIPT%"
  exit /b 0
)

echo Python was not found. Install Python and enable Add Python to PATH. > "%~dp0launcher_error.txt"
exit /b 1
