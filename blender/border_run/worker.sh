#!/bin/bash
# Render helper for «شبِ مرز» on a fresh cloud machine (the permanent cast needs blender/cast/setup.sh once).
# usage: blender/border_run/worker.sh A B   (renders odd frames A..B into frames/, restarting on crashes)
cd "$(dirname "$0")"
if [ ! -x ../cast/vendor/venv/bin/python ] || [ ! -d ../cast/vendor/assets ]; then bash ../cast/setup.sh; fi
./chain.sh "$1" "$2"
echo WORKER_DONE
