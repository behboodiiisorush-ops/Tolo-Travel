#!/bin/bash
# build hs.blend once (scene_hs.py), then render frames A..B; restarts Blender if it dies.  ./chain_hs.sh A B
cd "$(dirname "$0")"
A=${1:-1}; B=${2:-778}
LOG=${LOG:-/tmp/nc_hs_render.log}
[ -x ../cast/vendor/venv/bin/python ] || bash ../cast/setup.sh
[ -f hs.blend ] || ../cast/bpy.sh scene_hs.py --save > /tmp/nc_hs_build.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 100); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_hs.py $A-$B >> $LOG 2>&1
done
echo CHAIN_DONE $A $B >> $LOG
