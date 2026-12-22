@echo off
rem Windows: actualiza desde el repo y abre el simulador en el navegador.
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY (
  where python >nul 2>nul && python -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo Se necesita Python 3.8 o superior.
  echo Instalalo con:  winget install Python.Python.3.12
  echo o desde https://www.python.org/downloads/  y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
%PY% actualizar.py --silencioso
%PY% server.py --abrir %*
pause
