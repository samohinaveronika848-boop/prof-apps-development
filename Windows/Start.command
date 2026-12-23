#!/bin/sh
set -eu
cd "$(dirname "$0")"
if python3 -c 'import PySide6.QtWidgets' 2>/dev/null || python3 -c 'import PySide2.QtWidgets' 2>/dev/null; then
    exec python3 app/main.py
fi
test -x .venv/bin/python || python3 -m venv .venv
.venv/bin/python -c 'import PySide6.QtWidgets' 2>/dev/null || .venv/bin/python -m pip install -r requirements.txt
exec .venv/bin/python app/main.py
