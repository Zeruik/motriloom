#!/bin/sh
base=$(dirname "$(readlink -f "$0")")
if ! command -v python3.12 >/dev/null 2>&1; then
    echo '需要 Python 3.12 和 Tk，请查看 START-HERE.txt。 / Python 3.12 and Tk required. See START-HERE.txt.' >&2
    exit 2
fi
exec python3.12 -I -S -B "$base/core.py" inbox
