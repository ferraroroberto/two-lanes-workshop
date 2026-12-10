@echo off
rem Lane B's gate: lint, tests, then the app starts and answers. The last line is GATE PASS or GATE FAIL.
setlocal
cd /d "%~dp0"
rem Use the nearest virtual environment: this folder's, then the parent's, then PATH.
set "PY=python"
if exist "..\.venv\Scripts\python.exe" set "PY=..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo == ruff
"%PY%" -m ruff check . || goto fail
echo == ratchet
"%PY%" ratchet.py || goto fail
echo == pytest
"%PY%" -m pytest -q --ignore=tests\test_app_starts.py || goto fail
echo == app start
"%PY%" -m pytest -q tests\test_app_starts.py || goto fail

echo GATE PASS
exit /b 0

:fail
echo GATE FAIL
exit /b 1
