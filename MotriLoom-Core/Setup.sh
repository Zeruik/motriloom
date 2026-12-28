#!/bin/sh
base=$(dirname "$(readlink -f "$0")")
exec python3.12 -I -S -B "$base/core.py" setup
