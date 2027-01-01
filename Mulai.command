#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! test -x .venv/bin/python || ! .venv/bin/python -B -c 'import models, vision; assert models.ready()' 2>/dev/null; then
  /bin/bash ./Pasang.command
fi
exec .venv/bin/python -B -X utf8 app.py "$@"
