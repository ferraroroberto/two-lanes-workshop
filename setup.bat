@echo off
rem The one wrapper that cannot use the venv: it may be the run that creates it.
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
if not exist ".venv\Scripts\python.exe" where py >nul 2>nul && set "PY=py -3"
%PY% -m src.workshop setup %*
