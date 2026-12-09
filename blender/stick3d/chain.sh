#!/bin/bash
# Render frames A..B of «یخ‌زدگی» (freeze_film.py), restarting if Blender dies.   ./chain.sh A B
# python: blender/cast/vendor/venv/bin/python if there, else a venv with `pip install bpy==5.3.0` in ~/bpyvenv
cd "$(dirname "$0")"
PY=../cast/vendor/venv/bin/python
if [ ! -x "$PY" ]; then
  [ -x ~/bpyvenv/bin/python ] || { python3 -m venv ~/bpyvenv && ~/bpyvenv/bin/pip install -q bpy==5.3.0; }
  PY=~/bpyvenv/bin/python
fi
mkdir -p frames/freeze
for i in $(seq 1 60); do
  left=$(python3 -c "import os;print(sum(1 for f in range($1,$2+1) if not (os.path.exists(f'frames/freeze/f_{f:04d}.png') and os.path.getsize(f'frames/freeze/f_{f:04d}.png')>0)))")
  [ "$left" = 0 ] && break
  find frames/freeze -size 0 -delete 2>/dev/null
  $PY freeze_film.py anim $1 $2 >> /tmp/freeze_render_$1.log 2>&1
done
echo CHAIN_DONE $1 $2
