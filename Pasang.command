#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/3.12/bin:$PATH"
if ! command -v python3.12 >/dev/null; then
  echo "Pasang Python 3.12 dari python.org, lalu jalankan ulang Pasang.command."
  exit 1
fi
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -B -X utf8 install.py "$@"
echo "Buka Mulai.command untuk menjalankan MotionShelf."
