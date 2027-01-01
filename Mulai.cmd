@echo off
setlocal
title MotionShelf
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto run
python -B -c "import yt_dlp,vision,models,runtime; assert models.ready(); runtime.setup_ffmpeg()" >nul 2>&1
if not errorlevel 1 (
  python -B -X utf8 app.py %*
  exit /b
)
call Pasang.cmd || exit /b 1
:run
".venv\Scripts\python.exe" -B -X utf8 app.py %*
if errorlevel 1 if not defined CI pause
