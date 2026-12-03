#!/bin/bash
# Alter Aufruf, bleibt fuer Gewohnheit und alte Projekte. Der Build steht in tools/build.py (macOS, Windows, Linux).
#   bash tools/build.sh          -> python3 tools/build.py
#   FINAL=1 bash tools/build.sh  -> python3 tools/build.py --final
cd "$(dirname "$0")/.." || exit 1
exec python3 tools/build.py "$@"
