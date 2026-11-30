@echo off
setlocal
cd /d "%~dp0"

set "APPVER=unknown"
if exist "VERSION" set /p APPVER=<"VERSION"
echo Starting Faithful Remaster DEBUG v%APPVER%...
echo.

set "SCRIPT=%~dp0faithful_remaster.py"

REM Prefer console launchers first so dependency errors stay visible.
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%SCRIPT%"
  set "ERR=%ERRORLEVEL%"
  echo.
  if not "%ERR%"=="0" echo Faithful Remaster exited with code %ERR%.
  pause
  exit /b %ERR%
)

where python >nul 2>nul
if not errorlevel 1 (
  python "%SCRIPT%"
  set "ERR=%ERRORLEVEL%"
  echo.
  if not "%ERR%"=="0" echo Faithful Remaster exited with code %ERR%.
  pause
  exit /b %ERR%
)

REM Some systems expose only pythonw.exe on PATH. Use it as a GUI fallback.
where pythonw >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" pythonw "%SCRIPT%"
  exit /b 0
)

where pyw >nul 2>nul
if not errorlevel 1 (
  start "Faithful Remaster" pyw -3 "%SCRIPT%"
  exit /b 0
)

echo Python was not found by Windows.
echo.
echo Install Python for Windows and enable "Add Python to PATH":
echo https://www.python.org/downloads/windows/
echo.
echo After installing, run:
echo   py -3 -m pip install -r requirements.txt
echo.
echo Alternative: run the VBS launcher if pythonw.exe is available.
echo.
pause
exit /b 1
