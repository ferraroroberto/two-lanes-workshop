@echo off
cd /d "%~dp0"
rem Use the nearest virtual environment: this folder's, then the parent's, then PATH.
set "PY=python"
if exist "..\.venv\Scripts\python.exe" set "PY=..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" -m app.main %*
