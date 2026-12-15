#!/bin/bash
# Render frames A..B of film.blend through camera CAM, restarting Blender if it dies.   ./chain.sh CAM A B
cd "$(dirname "$0")"
PY=../cast/vendor/venv/bin/python
if [ ! -x "$PY" ]; then
  [ -x ~/bpyvenv/bin/python ] || { python3 -m venv ~/bpyvenv && ~/bpyvenv/bin/pip install -q bpy==5.3.0; }
  PY=~/bpyvenv/bin/python
fi
[ -f film.blend ] || cat film.blend.part_* > film.blend   # GitHub: the packed scene is stored in pieces
mkdir -p frames/$1
for i in $(seq 1 60); do
  left=$(python3 -c "import os;print(sum(1 for f in range($2,$3+1) if not (os.path.exists(f'frames/$1/f_{f:04d}.png') and os.path.getsize(f'frames/$1/f_{f:04d}.png')>0)))")
  [ "$left" = 0 ] && break
  find frames/$1 -size 0 -delete 2>/dev/null
  $PY render_range.py $1 $2 $3 >> /tmp/wedding_render_$1_$2.log 2>&1
done
echo CHAIN_DONE $1 $2 $3
