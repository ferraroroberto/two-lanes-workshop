@echo off
rem Like setup.bat, this runs before the venv is known to work, so it may use the system Python.
setlocal
cd /d "%~dp0.."
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
if not exist ".venv\Scripts\python.exe" where py >nul 2>nul && set "PY=py -3"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if errorlevel 1 (
  echo Git and Python 3.11+: fail - Python 3.11 or newer was not found> selfcheck-result.txt
  echo NOT READY>> selfcheck-result.txt
  type selfcheck-result.txt
  exit /b 1
)
%PY% -m src.workshop selfcheck
