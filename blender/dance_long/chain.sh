#!/bin/bash
# build dance_long.blend once, then render odd frames A..B; restarts the renderer whenever Blender crashes
cd "$(dirname "$0")"
PY=../cast/vendor/venv/bin/python
if [ ! -x $PY ]; then python3 -m venv ../cast/vendor/venv && ../cast/vendor/venv/bin/pip install -q bpy==5.3.0 numpy; fi
mkdir -p /tmp/claude-0 frames
[ -f dance_long.blend ] || $PY film.py --save > /tmp/claude-0/dance_long_build.log 2>&1
A=${1:-1}; B=${2:-9999}
for i in $(seq 1 300); do
  missing=0
  last=$(python3 -c "import sys; sys.path.insert(0,'.'); from times import END; print(min($B, int(END*24)+1))")
  for f in $(seq $((A | 1)) 2 $last); do [ -s frames/$(printf 'f_%04d.png' $f) ] || { missing=1; break; }; done
  [ $missing = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  $PY render.py $A-$B >> /tmp/claude-0/dance_long_render_$A.log 2>&1
done
echo CHAIN_DONE $A $B >> /tmp/claude-0/dance_long_render.log
