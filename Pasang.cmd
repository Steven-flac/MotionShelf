@echo off
setlocal
title Instalasi MotionShelf
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python -c "import sys; assert sys.version_info[:2] == (3,12)" || goto gagal
  python -m venv .venv || goto gagal
) else (
  py -3.12 -m venv .venv || goto gagal
)
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto gagal
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt || goto gagal
".venv\Scripts\python.exe" -B -X utf8 install.py %* || goto gagal
echo Berhasil. Jalankan Mulai.cmd.
if not defined CI pause
exit /b 0
:gagal
echo Instalasi gagal. Periksa koneksi dan Python 3.12 x64.
if not defined CI pause
exit /b 1
