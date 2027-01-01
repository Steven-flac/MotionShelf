@echo off
setlocal
title MotionShelf setup
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python -c "import sys; assert sys.version_info[:2] == (3,12)" || goto failed
  python -m venv .venv || goto failed
) else (
  py -3.12 -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto failed
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt || goto failed
".venv\Scripts\python.exe" -B -X utf8 install.py %* || goto failed
echo Setup complete. Run Launch.cmd.
if not defined CI pause
exit /b 0
:failed
echo Setup failed. Check your connection and Python 3.12 x64 installation.
if not defined CI pause
exit /b 1
